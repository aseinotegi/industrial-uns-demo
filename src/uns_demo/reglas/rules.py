"""Rule engine: cross-checks values from the UNS and decides.

Rules live in a YAML file, readable by whoever runs the plant::

    - id: sobrepresion-linea-104
      mode: act                 # notify: raise the alarm only · act: also send the order
      when:                     # all of them, each one recent enough
        - { topic: planta1/exterior/pi-104/presion, above: 6.0, max_age_s: 45, quality: good }
        - { topic: planta1/exterior/pt-104/presion, above: 6.0, max_age_s: 30 }
      clear_when:               # any of them (hysteresis: below 5.5, not 6.0)
        - { topic: planta1/exterior/pt-104/presion, below: 5.5 }
      on_trigger:
        - { topic: planta1/exterior/xv-104/orden, value: cerrar }

Design choices:

* Two independent sources must agree. One bad photo or one noisy transmitter is not
  enough to send a robot.
* A value too old does not count: ``max_age_s`` is measured with the engine's clock
  when the value arrived, so a device with a wrong clock cannot fake freshness.
* Once active, a rule does not fire again until it clears. No order storms.
* ``notify`` first, ``act`` once the rule has earned trust. Same file, one word.
* A rule can only send the orders of a whitelist (``RULES_ORDERS``), kept outside the
  rules: whoever edits the rules cannot invent a new command for the plant.
* The engine is pure (messages in, messages out), so it is tested without a broker.

The rules also travel through the UNS. The engine publishes the rules it is running
on ``planta1/servicios/rules/config`` (retained), and takes new ones on
``.../config/set`` (only the console may publish there, see config/mosquitto/acl):
it validates them, saves them to its file and answers on the same state topic. The
file is also watched, so editing it by hand works too.
"""

from __future__ import annotations

import logging
import math
import operator
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from ..compartido import uns
from ..compartido.uns import Message

log = logging.getLogger("rules")


class RuleError(ValueError):
    pass


def _number(value: object, what: str, where: str) -> float:
    """A finite number or a RuleError: a bool, text, null, NaN or infinity never compares."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RuleError(f"{where}: {what} must be a number, not {value!r}")
    if not math.isfinite(value):
        raise RuleError(f"{where}: {what} must be a finite number, not {value!r}")
    return float(value)


def _topic(value: object, where: str) -> str:
    """A concrete topic: text, not empty, no MQTT wildcards (those would match more than asked)."""
    if not isinstance(value, str) or not value.strip():
        raise RuleError(f"{where}: 'topic' must be a non-empty text")
    if "+" in value or "#" in value:
        raise RuleError(f"{where}: topic {value!r} cannot contain the wildcards + or #")
    return value


COMPARISONS = ("above", "below", "equals", "not_equals")


@dataclass(frozen=True)
class Condition:
    topic: str
    threshold: object  # a number for above/below, any value for equals/not_equals
    compare: str  # one of COMPARISONS
    max_age_s: float | None = None
    quality: str | None = None

    def holds(self, value: Message | None, received_at: float | None, now: float) -> bool:
        if value is None or received_at is None:
            return False
        if self.max_age_s is not None and now - received_at > self.max_age_s:
            return False
        if self.quality is not None and value.quality != self.quality:
            return False
        if self.compare == "equals":
            return value.value == self.threshold
        if self.compare == "not_equals":
            return value.value != self.threshold
        if value.number is None:
            return False
        compare = operator.gt if self.compare == "above" else operator.lt
        return compare(value.number, self.threshold)

    @classmethod
    def parse(cls, raw: dict, where: str) -> Condition:
        if not isinstance(raw, dict) or "topic" not in raw:
            raise RuleError(f"{where}: each condition needs a 'topic'")
        limits = [k for k in COMPARISONS if k in raw]
        if len(limits) != 1:
            raise RuleError(f"{where}: use exactly one of {', '.join(COMPARISONS)}")
        unknown = set(raw) - {"topic", "max_age_s", "quality", *COMPARISONS}
        if unknown:
            raise RuleError(f"{where}: unknown keys {sorted(unknown)}")
        compare = limits[0]
        threshold = raw[compare]
        topic = _topic(raw["topic"], where)
        if compare in ("above", "below"):
            threshold = _number(threshold, f"'{compare}'", where)
        max_age_s = None
        if "max_age_s" in raw:
            max_age_s = _number(raw["max_age_s"], "'max_age_s'", where)
            if max_age_s < 0:
                raise RuleError(f"{where}: 'max_age_s' cannot be negative")
        quality = raw.get("quality")
        if quality is not None and not isinstance(quality, str):
            raise RuleError(f"{where}: 'quality' must be text")
        return cls(topic=topic, threshold=threshold, compare=compare, max_age_s=max_age_s, quality=quality)


@dataclass(frozen=True)
class Action:
    topic: str
    value: object


@dataclass
class Rule:
    id: str
    description: str
    mode: str
    when: list[Condition]
    clear_when: list[Condition]
    on_trigger: list[Action] = field(default_factory=list)
    active: bool = False

    @property
    def topics(self) -> set[str]:
        return {c.topic for c in self.when + self.clear_when}


Order = tuple[str, str]  # topic, value: one order a rule may send

DEFAULT_ORDERS: frozenset[Order] = frozenset({(f"{uns.SITE}/exterior/xv-104/orden", "cerrar")})


def parse_orders(text: str) -> frozenset[Order]:
    """``topic=value,topic=value`` (RULES_ORDERS) into the whitelist of orders."""
    orders = set()
    for item in filter(None, (part.strip() for part in text.split(","))):
        topic, sep, value = item.partition("=")
        if not sep or not topic or not value:
            raise RuleError(f"RULES_ORDERS: '{item}' is not topic=value")
        orders.add((topic, value))
    return frozenset(orders)


def parse_rules(raw: object, allowed_orders: frozenset[Order] | None = None) -> list[Rule]:
    if not isinstance(raw, dict) or not isinstance(raw.get("rules"), list) or not raw["rules"]:
        raise RuleError("the file needs a non-empty 'rules' list")
    rules: list[Rule] = []
    for i, item in enumerate(raw["rules"]):
        where = f"rule #{i + 1}"
        if not isinstance(item, dict) or "id" not in item:
            raise RuleError(f"{where}: missing 'id'")
        rule_id = str(item["id"])
        where = f"rule '{rule_id}'"
        try:
            uns.path(rule_id)
        except ValueError:
            raise RuleError(f"{where}: id must be lowercase letters, digits and '-'") from None
        mode = item.get("mode", "notify")
        if mode not in ("notify", "act"):
            raise RuleError(f"{where}: mode must be 'notify' or 'act'")
        for key in ("when", "clear_when", "on_trigger"):
            if item.get(key) is not None and not isinstance(item[key], list):
                raise RuleError(f"{where}: '{key}' must be a list")
        when = [Condition.parse(c, where) for c in item.get("when") or []]
        clear_when = [Condition.parse(c, where) for c in item.get("clear_when") or []]
        if not when or not clear_when:
            raise RuleError(f"{where}: needs 'when' and 'clear_when'")
        actions = []
        for action in item.get("on_trigger") or []:
            if not isinstance(action, dict) or {"topic", "value"} - action.keys():
                raise RuleError(f"{where}: each action needs 'topic' and 'value'")
            _topic(action["topic"], where)
            order = (str(action["topic"]), str(action["value"]))
            if allowed_orders is not None and order not in allowed_orders:
                raise RuleError(f"{where}: order {order[1]!r} to {order[0]} is not in the allowed list")
            actions.append(Action(str(action["topic"]), action["value"]))
        if mode == "act" and not actions:
            raise RuleError(f"{where}: mode 'act' needs at least one order in 'on_trigger'")
        rules.append(Rule(rule_id, str(item.get("description", "")), mode, when, clear_when, actions))
    ids = [r.id for r in rules]
    if len(ids) != len(set(ids)):
        raise RuleError("rule ids must be unique")
    return rules


def load_rules(path: str | Path, allowed_orders: frozenset[Order] | None = None) -> list[Rule]:
    return parse_rules(yaml.safe_load(Path(path).read_text(encoding="utf-8")), allowed_orders)


HEADER = """\
# Rules evaluated on every live value of the UNS. Edited from the console (Reglas) or by hand.
#
#   mode        notify: raise the alarm only · act: also send the orders in on_trigger
#   when        all conditions must hold, each value no older than max_age_s
#               compare with above / below (numbers) or equals / not_equals (any value)
#   clear_when  any condition clears the alarm (hysteresis: clear below a lower value)
#   on_trigger  only orders of the allowed list (RULES_ORDERS)

"""


def dump_rules(rules: list[dict]) -> str:
    """The rules as the YAML file the engine reads, one flow-style line per condition."""

    class Dumper(yaml.SafeDumper):
        pass

    def represent_dict(dumper, data):
        flow = all(not isinstance(v, (dict, list)) for v in data.values())
        return dumper.represent_mapping("tag:yaml.org,2002:map", data, flow_style=flow)

    Dumper.add_representer(dict, represent_dict)
    body = yaml.dump({"rules": rules}, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=120)
    return HEADER + body.replace("\n- id:", "\n\n- id:").replace("rules:\n\n", "rules:\n")


Output = tuple[str, Message, bool]  # topic, message, retain


class RuleEngine:
    def __init__(self, rules: list[Rule], clock: Callable[[], float] = time.monotonic) -> None:
        self.rules = rules
        self._clock = clock
        self._last: dict[str, tuple[Message, float]] = {}

    @property
    def topics(self) -> set[str]:
        return set().union(*(r.topics for r in self.rules))

    def replace(self, rules: list[Rule]) -> None:
        """New rules from an edited file. A rule that was active stays active (same id),
        so saving the file never sends the same order twice."""
        active = {r.id for r in self.rules if r.active}
        for rule in rules:
            rule.active = rule.id in active
        self.rules = rules

    def states(self) -> list[Output]:
        """The state of every rule, to publish when they are loaded: a rule that never
        fired is "normal", not unknown."""
        return [self._state(rule, "activa" if rule.active else "normal") for rule in self.rules]

    def on_message(self, topic: str, message: Message) -> list[Output]:
        now = self._clock()
        self._last[topic] = (message, now)
        outputs: list[Output] = []
        for rule in self.rules:
            if topic in rule.topics:
                outputs += self._evaluate(rule, now)
        return outputs

    def _holds(self, condition: Condition, now: float) -> bool:
        message, received_at = self._last.get(condition.topic, (None, None))
        return condition.holds(message, received_at, now)

    def _evaluate(self, rule: Rule, now: float) -> list[Output]:
        if not rule.active and all(self._holds(c, now) for c in rule.when):
            rule.active = True
            log.warning("rule %s ACTIVE (%s)", rule.id, rule.mode)
            outputs = [self._state(rule, "activa")]
            if rule.mode == "act":
                outputs += [
                    (a.topic, Message(a.value, extra={"rule": rule.id}), False) for a in rule.on_trigger
                ]
            return outputs
        if rule.active and any(self._holds(c, now) for c in rule.clear_when):
            rule.active = False
            log.info("rule %s cleared", rule.id)
            return [self._state(rule, "normal")]
        return []

    def _state(self, rule: Rule, state: str) -> Output:
        inputs = {t: self._last[t][0].value for t in sorted(rule.topics) if t in self._last}
        extra = {"rule": rule.id, "description": rule.description, "mode": rule.mode, "inputs": inputs}
        return f"{uns.RULES}/{rule.id}", Message(state, extra=extra), True


class RulesService:
    """The MQTT side of the engine: announces the rules and takes new ones from the console.
    It only needs a bus with ``publish`` and ``clear``, so it is tested with a fake one."""

    def __init__(self, bus, engine: RuleEngine, path: Path, allowed: frozenset[Order] | None) -> None:
        self.bus = bus
        self.engine = engine
        self.path = path
        self.allowed = allowed
        self.lock = threading.Lock()
        self.state_topic = f"{uns.SERVICES}/rules/config"
        self.raw_rules: list[dict] = yaml.safe_load(path.read_text(encoding="utf-8"))["rules"]
        self.seen = [path.stat().st_mtime]

    def announce(self, state: str, detail: str, request: object = None) -> None:
        extra = {
            "detail": detail,
            "rules": self.raw_rules,
            "orders": [{"topic": t, "value": v} for t, v in sorted(self.allowed or ())],
        }
        if request is not None:
            extra["request"] = request
        self.bus.publish(self.state_topic, Message(state, extra=extra), True)

    def publish_states(self, before: set[str]) -> None:
        """Every rule's state, and removed rules out of the UNS."""
        with self.lock:
            outputs = self.engine.states()
            now = {r.id for r in self.engine.rules}
        for out_topic, out_message, retain in outputs:
            self.bus.publish(out_topic, out_message, retain=retain)
        for gone in before - now:
            self.bus.clear(f"{uns.RULES}/{gone}")

    def on_set(self, topic: str, message: Message) -> None:
        """New rules from the console: validate, save, run, answer. Never a half state,
        and always an answer: whatever is wrong with the request, the console hears why."""
        request = message.extra.get("request")
        candidate = message.extra.get("rules")
        try:
            rules = parse_rules({"rules": candidate}, self.allowed)
        except RuleError as exc:
            log.warning("rules from %s refused: %s", message.source, exc)
            self.announce("error", str(exc), request)
            return
        except Exception as exc:  # a malformed request must not leave the console waiting
            log.exception("rules from %s could not be checked", message.source)
            self.announce("error", f"invalid rules: {exc}", request)
            return
        try:
            with self.lock:
                before = {r.id for r in self.engine.rules}
                self.path.write_text(dump_rules(candidate), encoding="utf-8")
                self.seen[0] = self.path.stat().st_mtime
                self.engine.replace(rules)
                self.raw_rules = candidate
        except Exception as exc:
            log.exception("rules from %s could not be saved", message.source)
            self.announce("error", f"could not save the rules: {exc}", request)
            return
        log.info("rules from %s applied: %d rules", message.source, len(rules))
        self.announce("recargadas", f"{len(rules)} reglas", request)
        self.publish_states(before)


def main() -> int:
    import os
    import shutil

    from ..compartido.mqtt import Bus, setup_logging, stop_on_signal

    setup_logging()
    path = Path(os.environ.get("RULES_FILE", "config/rules.yaml"))
    seed = os.environ.get("RULES_DEFAULT")  # first start with an empty volume: copy the shipped rules
    if seed and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(seed, path)
        log.info("no rules yet in %s: starting from %s", path, seed)
    allowed = parse_orders(os.environ["RULES_ORDERS"]) if os.environ.get("RULES_ORDERS") else DEFAULT_ORDERS
    engine = RuleEngine(load_rules(path, allowed))
    bus = Bus("rules")
    service = RulesService(bus, engine, path, allowed)
    engine = service.engine
    lock = service.lock
    announce = service.announce
    publish_states = service.publish_states
    seen = service.seen
    state_topic = service.state_topic

    def on_value(topic: str, message: Message) -> None:
        with lock:
            if topic not in engine.topics:
                return
            outputs = engine.on_message(topic, message)
        for out_topic, out_message, retain in outputs:
            bus.publish(out_topic, out_message, retain=retain)

    # Everything under the site, filtered by the engine: new rules can watch new topics
    # without resubscribing. A retained value may be hours old: live values only.
    bus.subscribe(f"{uns.SITE}/#", on_value, retained=False)
    bus.subscribe(f"{state_topic}/set", service.on_set, retained=False)
    stop = stop_on_signal()
    bus.start()
    log.info("%d rules loaded, watching %d topics", len(engine.rules), len(engine.topics))
    announce("cargadas", f"{len(engine.rules)} reglas")
    publish_states(set())

    # Hand edits of the file are picked up too. A broken file is refused and the rules
    # that were running keep running.
    while not stop.wait(2):
        try:
            mtime = path.stat().st_mtime
        except OSError:
            continue
        if mtime == seen[0]:
            continue
        seen[0] = mtime
        try:
            text = path.read_text(encoding="utf-8")
            rules = load_rules(path, allowed)
        except (RuleError, yaml.YAMLError, OSError) as exc:
            log.error("rules file not reloaded, keeping the previous rules: %s", exc)
            announce("error", str(exc))
            continue
        with lock:
            before = {r.id for r in engine.rules}
            engine.replace(rules)
            service.raw_rules = yaml.safe_load(text)["rules"]
        log.info("rules reloaded: %d rules, %d topics", len(rules), len(engine.topics))
        announce("recargadas", f"{len(rules)} reglas")
        publish_states(before)
    bus.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
