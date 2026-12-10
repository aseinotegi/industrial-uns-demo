from uns_demo.arbol.tree import render
from uns_demo.compartido.uns import Message


def test_renders_the_namespace_as_an_indented_tree():
    text = render(
        {
            "planta1/exterior/pt-104/presion": Message(6.71, unit="bar"),
            "planta1/exterior/pi-104/presion": Message(
                6.8, unit="bar", source="vision", extra={"confidence": 0.98}
            ),
            "planta1/exterior/xv-104/estado": Message("cerrada", source="robot-01"),
        }
    )
    lines = text.splitlines()
    assert lines[0] == "planta1/"
    assert lines[1] == "  exterior/"
    assert "pi-104/" in lines[2]
    assert "6.80 bar" in text and "vision, 98%" in text
    assert "cerrada" in text and "robot-01" in text


class _Reason:
    def __init__(self, failure: bool) -> None:
        self.is_failure = failure

    def __str__(self) -> str:
        return "Not authorized" if self.is_failure else "Success"


def _fake_broker(monkeypatch, retained):
    """A broker like ours: anonymous clients are refused; the user ``tree`` sees the retained values."""
    import time

    from uns_demo.arbol import tree

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            self.user = None
            self.subscriptions: list[str] = []

        def username_pw_set(self, username, password=None) -> None:
            self.user = (username, password)

        def connect(self, host, port) -> None:
            pass

        def subscribe(self, topic) -> None:
            self.subscriptions.append(topic)
            for t, payload in retained.items():
                self.on_message(self, None, type("M", (), {"topic": t, "payload": payload})())

        def loop_start(self) -> None:
            self.on_connect(self, None, {}, _Reason(self.user is None), None)

        def loop_stop(self) -> None:
            pass

    monkeypatch.setattr(tree.mqtt, "Client", FakeClient)
    monkeypatch.setattr(time, "sleep", lambda s: None)
    return tree


def test_main_logs_in_with_the_service_credentials(monkeypatch, capsys):
    tree = _fake_broker(
        monkeypatch, {"planta1/exterior/pt-104/presion": Message(6.7, unit="bar").to_json().encode()}
    )
    monkeypatch.setenv("MQTT_USERNAME", "tree")
    monkeypatch.setenv("MQTT_PASSWORD", "secreto")
    assert tree.main(["--wait", "0"]) == 0
    out = capsys.readouterr().out
    assert "pt-104" in out and "empty" not in out


def test_main_does_not_call_a_refused_connection_an_empty_plant(monkeypatch, capsys):
    tree = _fake_broker(monkeypatch, {})
    monkeypatch.delenv("MQTT_USERNAME", raising=False)
    assert tree.main(["--wait", "0"]) == 1
    captured = capsys.readouterr()
    assert "refused" in captured.err and "empty" not in captured.out
