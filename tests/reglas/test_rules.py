from pathlib import Path

import pytest

from uns_demo.compartido import uns
from uns_demo.compartido.uns import Message
from uns_demo.reglas.rules import (
    DEFAULT_ORDERS,
    RuleEngine,
    RuleError,
    RulesService,
    dump_rules,
    load_rules,
    parse_orders,
    parse_rules,
)

RULES_FILE = Path(__file__).resolve().parents[2] / "config" / "rules.yaml"
ALARM = f"{uns.RULES}/sobrepresion-linea-104"
EXT_12 = "planta1/exterior/ext-12/estado"


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture
def engine():
    clock = Clock()
    return RuleEngine(load_rules(RULES_FILE), clock=clock), clock


def vision(value, quality="good"):
    return Message(value, unit="bar", source="vision", quality=quality)


def plc(value):
    return Message(value, unit="bar")


def topics(outputs):
    return [t for t, _, _ in outputs]


def test_the_shipped_rules_file_is_valid():
    rules = load_rules(RULES_FILE)
    assert [r.id for r in rules] == [
        "sobrepresion-linea-104",
        "nivel-alto-t-101",
        "extintor-ext-12",
        "extintor-ext-14",
    ]
    assert [r.mode for r in rules] == ["act", "notify", "notify", "notify"]


def test_fires_only_when_vision_and_plc_agree(engine):
    eng, _ = engine
    assert eng.on_message(uns.PT_104, plc(6.7)) == []  # the PLC alone is not enough
    out = eng.on_message(uns.PI_104, vision(6.8))
    assert topics(out) == [ALARM, uns.XV_104_ORDER]
    alarm, order = out[0][1], out[1][1]
    assert alarm.value == "activa" and alarm.extra["inputs"] == {uns.PI_104: 6.8, uns.PT_104: 6.7}
    assert order.value == "cerrar" and out[1][2] is False  # orders are never retained


def test_one_high_reading_and_one_normal_does_not_fire(engine):
    eng, _ = engine
    eng.on_message(uns.PT_104, plc(4.3))
    assert eng.on_message(uns.PI_104, vision(6.8)) == []


def test_stale_values_do_not_count(engine):
    eng, clock = engine
    eng.on_message(uns.PI_104, vision(6.8))
    clock.t += 60  # older than max_age_s: 45
    assert eng.on_message(uns.PT_104, plc(6.7)) == []


def test_uncertain_photos_do_not_count(engine):
    eng, _ = engine
    eng.on_message(uns.PT_104, plc(6.7))
    assert eng.on_message(uns.PI_104, vision(6.8, quality="uncertain")) == []


def test_fires_once_until_cleared_with_hysteresis(engine):
    eng, _ = engine
    eng.on_message(uns.PT_104, plc(6.7))
    assert eng.on_message(uns.PI_104, vision(6.8))
    assert eng.on_message(uns.PI_104, vision(6.9)) == []  # still active: no second order
    assert eng.on_message(uns.PT_104, plc(5.8)) == []  # below 6.0 but above 5.5: still active
    out = eng.on_message(uns.PT_104, plc(5.2))
    assert topics(out) == [ALARM] and out[0][1].value == "normal"
    # the vision reading is still recent, so the next high PLC value is enough to fire again
    assert topics(eng.on_message(uns.PT_104, plc(6.6))) == [ALARM, uns.XV_104_ORDER]


def test_notify_mode_raises_the_alarm_without_orders():
    rules = parse_rules(
        {
            "rules": [
                {
                    "id": "aviso",
                    "mode": "notify",
                    "when": [{"topic": "a/b", "above": 1}],
                    "clear_when": [{"topic": "a/b", "below": 0}],
                    "on_trigger": [{"topic": "a/orden", "value": "cerrar"}],
                }
            ]
        }
    )
    out = RuleEngine(rules, clock=Clock()).on_message("a/b", Message(2))
    assert topics(out) == [f"{uns.RULES}/aviso"]


def test_extinguisher_not_ok_raises_a_notice_and_ok_clears_it(engine):
    eng, _ = engine
    out = eng.on_message(EXT_12, Message("NOK", source="inspector"))
    assert topics(out) == [f"{uns.RULES}/extintor-ext-12"] and out[0][1].value == "activa"
    assert eng.on_message(EXT_12, Message("NOK", source="inspector")) == []  # once until cleared
    out = eng.on_message(EXT_12, Message("OK", source="inspector"))
    assert out[0][1].value == "normal"


def test_an_uncertain_extinguisher_photo_does_not_raise_the_notice(engine):
    eng, _ = engine
    assert eng.on_message(EXT_12, Message("NOK", quality="uncertain")) == []


def test_an_uncertain_ok_does_not_clear_an_extinguisher_notice(engine):
    eng, _ = engine
    assert eng.on_message(EXT_12, Message("NOK", source="inspector"))
    assert eng.on_message(EXT_12, Message("OK", quality="uncertain", source="inspector")) == []
    out = eng.on_message(EXT_12, Message("OK", quality="good", source="inspector"))
    assert out[0][1].value == "normal"


def test_shipped_extinguisher_rules_require_good_quality_to_clear():
    rules = load_rules(RULES_FILE)
    for rule in rules:
        if rule.id.startswith("extintor-"):
            assert all(condition.quality == "good" for condition in rule.clear_when)


def test_text_values_never_satisfy_numeric_conditions(engine):
    eng, _ = engine
    eng.on_message(uns.PT_104, plc(6.7))
    assert eng.on_message(uns.PI_104, Message("error")) == []


def test_subscribes_only_to_the_topics_it_needs(engine):
    eng, _ = engine
    assert {uns.PI_104, uns.PT_104, EXT_12} <= eng.topics
    assert not any(t.endswith("/posicion") or "/servicios/" in t for t in eng.topics)


@pytest.mark.parametrize(
    "rule, message",
    [
        ({"when": [{"topic": "a", "above": 1}], "clear_when": [{"topic": "a", "below": 0}]}, "id"),
        ({"id": "Mala Regla", "when": [], "clear_when": []}, "lowercase"),
        ({"id": "r", "mode": "maybe", "when": [{"topic": "a", "above": 1}], "clear_when": []}, "mode"),
        ({"id": "r", "when": [{"topic": "a", "above": 1}]}, "clear_when"),
        ({"id": "r", "when": [{"topic": "a", "above": 1, "below": 2}], "clear_when": []}, "exactly one"),
        ({"id": "r", "when": [{"topic": "a", "equals": "x", "above": 2}], "clear_when": []}, "exactly one"),
        ({"id": "r", "when": [{"topic": "a", "abov": 1}], "clear_when": []}, "exactly one"),
        ({"id": "r", "when": [{"topic": "a", "above": 1, "age": 3}], "clear_when": []}, "unknown keys"),
    ],
)
def test_invalid_rules_are_refused_at_start(rule, message):
    with pytest.raises(RuleError, match=message):
        parse_rules({"rules": [rule]})


def test_duplicated_ids_are_refused():
    rule = {"id": "r", "when": [{"topic": "a", "above": 1}], "clear_when": [{"topic": "a", "below": 0}]}
    with pytest.raises(RuleError, match="unique"):
        parse_rules({"rules": [rule, dict(rule)]})


def test_reloading_the_rules_keeps_an_active_rule_active(engine):
    eng, _ = engine
    eng.on_message(uns.PT_104, plc(6.7))
    assert topics(eng.on_message(uns.PI_104, vision(6.8))) == [ALARM, uns.XV_104_ORDER]
    eng.replace(load_rules(RULES_FILE))  # the console saved the file
    assert eng.on_message(uns.PI_104, vision(6.9)) == []  # no second order
    assert topics(eng.on_message(uns.PT_104, plc(5.0))) == [ALARM]  # and it still clears


def test_orders_outside_the_whitelist_are_refused():
    rule = {
        "id": "abre-todo",
        "mode": "act",
        "when": [{"topic": "a", "above": 1}],
        "clear_when": [{"topic": "a", "below": 0}],
        "on_trigger": [{"topic": "planta1/exterior/xv-104/orden", "value": "abrir"}],
    }
    with pytest.raises(RuleError, match="not in the allowed list"):
        parse_rules({"rules": [rule]}, DEFAULT_ORDERS)
    rule["on_trigger"][0]["value"] = "cerrar"
    assert parse_rules({"rules": [rule]}, DEFAULT_ORDERS)[0].on_trigger[0].value == "cerrar"


def test_act_without_orders_is_refused():
    rule = {
        "id": "r",
        "mode": "act",
        "when": [{"topic": "a", "above": 1}],
        "clear_when": [{"topic": "a", "below": 0}],
    }
    with pytest.raises(RuleError, match="at least one order"):
        parse_rules({"rules": [rule]})


def test_the_whitelist_comes_from_topic_value_pairs():
    assert parse_orders("a/orden=cerrar, b/orden=parar") == {("a/orden", "cerrar"), ("b/orden", "parar")}
    with pytest.raises(RuleError):
        parse_orders("a/orden")


def test_rules_written_back_are_read_the_same():
    import yaml

    raw = yaml.safe_load(RULES_FILE.read_text(encoding="utf-8"))["rules"]
    again = yaml.safe_load(dump_rules(raw))["rules"]
    assert again == raw
    assert len(parse_rules({"rules": again}, DEFAULT_ORDERS)) == len(raw)


def test_every_rule_has_a_state_from_the_start(engine):
    eng, _ = engine
    states = eng.states()
    assert {t for t, _, _ in states} == {f"{uns.RULES}/{r.id}" for r in eng.rules}
    assert {m.value for _, m, _ in states} == {"normal"}


# -- validation: what the console sends is untrusted ----------------------------------------


def one_rule(**condition):
    cond = {"topic": "planta1/a/b", "above": 1, **condition}
    return {"rules": [{"id": "r", "when": [cond], "clear_when": [{"topic": "planta1/a/b", "below": 1}]}]}


@pytest.mark.parametrize("threshold", ["abc", None, float("nan"), float("inf"), float("-inf"), True, [1]])
@pytest.mark.parametrize("compare", ["above", "below"])
def test_non_finite_or_non_numeric_threshold_is_a_rule_error(compare, threshold):
    raw = one_rule()
    raw["rules"][0]["when"] = [{"topic": "planta1/a/b", compare: threshold}]
    with pytest.raises(RuleError, match="number"):
        parse_rules(raw)


@pytest.mark.parametrize("max_age", ["abc", None, float("nan"), float("inf"), -5, True])
def test_bad_max_age_is_a_rule_error(max_age):
    with pytest.raises(RuleError, match="max_age_s"):
        parse_rules(one_rule(max_age_s=max_age))


@pytest.mark.parametrize("topic", ["", "   ", None, 5, "planta1/+/presion", "planta1/#", "#"])
def test_empty_or_wildcard_topic_is_a_rule_error(topic):
    with pytest.raises(RuleError, match="topic"):
        parse_rules(one_rule(topic=topic))


@pytest.mark.parametrize("key", ["when", "clear_when", "on_trigger"])
def test_sections_that_are_not_lists_are_a_rule_error(key):
    raw = one_rule()
    raw["rules"][0][key] = "oops"
    with pytest.raises(RuleError, match=key):
        parse_rules(raw)


def test_wildcard_in_action_topic_is_a_rule_error():
    raw = one_rule()
    raw["rules"][0]["on_trigger"] = [{"topic": "planta1/+/orden", "value": "cerrar"}]
    with pytest.raises(RuleError, match="topic"):
        parse_rules(raw)


def test_valid_numbers_still_parse():
    rules = parse_rules(one_rule(above=6, max_age_s=30))
    assert rules[0].when[0].threshold == 6.0 and rules[0].when[0].max_age_s == 30.0


# -- the MQTT side: the engine always answers -------------------------------------------------


class FakeBus:
    def __init__(self):
        self.published = []
        self.cleared = []

    def publish(self, topic, message, retain=True):
        self.published.append((topic, message, retain))

    def clear(self, topic):
        self.cleared.append(topic)

    def answer(self):
        return next(m for t, m, _ in reversed(self.published) if t == f"{uns.SERVICES}/rules/config")


@pytest.fixture
def service(tmp_path):
    path = tmp_path / "rules.yaml"
    path.write_text(RULES_FILE.read_text(encoding="utf-8"), encoding="utf-8")
    bus = FakeBus()
    svc = RulesService(bus, RuleEngine(load_rules(path, DEFAULT_ORDERS)), path, DEFAULT_ORDERS)
    return svc, bus, path


def request(rules, token="q1"):
    return Message("set", source="console", extra={"rules": rules, "request": token})


@pytest.mark.parametrize("bad", ["abc", None, float("nan")])
def test_on_set_answers_error_for_bad_threshold(service, bad):
    svc, bus, path = service
    before = path.read_text(encoding="utf-8")
    raw = one_rule()
    raw["rules"][0]["when"] = [{"topic": "planta1/a/b", "above": bad}]
    svc.on_set("t", request(raw["rules"]))
    answer = bus.answer()
    assert answer.value == "error"
    assert "number" in answer.extra["detail"]
    assert answer.extra["request"] == "q1"
    assert path.read_text(encoding="utf-8") == before  # nothing half applied


def test_on_set_answers_error_when_rules_is_not_a_list(service):
    svc, bus, _ = service
    svc.on_set("t", Message("set", extra={"rules": "nope", "request": "q2"}))
    assert bus.answer().value == "error" and bus.answer().extra["request"] == "q2"


def test_on_set_answers_error_for_a_malformed_condition(service):
    svc, bus, _ = service
    svc.on_set("t", request([{"id": "r", "when": ["x"], "clear_when": [{"topic": "a", "below": 1}]}]))
    assert bus.answer().value == "error"


def test_on_set_applies_valid_rules_and_answers(service):
    svc, bus, path = service
    candidate = one_rule()["rules"]
    svc.on_set("t", request(candidate))
    answer = bus.answer()
    assert answer.value == "recargadas" and answer.extra["request"] == "q1"
    assert [r.id for r in svc.engine.rules] == ["r"]
    assert "id: r" in path.read_text(encoding="utf-8")
    assert f"{uns.RULES}/r" in [t for t, _, _ in bus.published]
    assert f"{uns.RULES}/sobrepresion-linea-104" in bus.cleared


def test_on_set_refuses_an_order_outside_the_whitelist(service):
    svc, bus, _ = service
    candidate = one_rule()["rules"]
    candidate[0]["mode"] = "act"
    candidate[0]["on_trigger"] = [{"topic": "planta1/exterior/xv-104/orden", "value": "abrir"}]
    svc.on_set("t", request(candidate))
    assert bus.answer().value == "error"
    assert "r" not in [r.id for r in svc.engine.rules]


def test_shipped_rule_texts_are_short():
    # They are shown as they are in the console: a label, not a sentence from a leaflet.
    for rule in load_rules(RULES_FILE):
        assert 0 < len(rule.description) <= 40, rule.description


def test_shipped_extinguisher_rules_only_warn():
    # The console paints "mode: notify" as a warning and "mode: act" as an alarm.
    by_id = {r.id: r for r in load_rules(RULES_FILE)}
    for rule_id in ("extintor-ext-12", "extintor-ext-14"):
        assert by_id[rule_id].mode == "notify" and not by_id[rule_id].on_trigger
    assert by_id["sobrepresion-linea-104"].mode == "act"
