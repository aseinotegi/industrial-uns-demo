import json
import threading
from datetime import timezone

from uns_demo.compartido import uns
from uns_demo.compartido.uns import Message
from uns_demo.historico.historian import Historian, to_row


def test_numbers_go_to_measurements():
    table, row = to_row(uns.PT_104, Message(6.71, unit="bar", ts="2026-11-18T10:00:00.000Z"))
    assert table == "measurements"
    time, topic, value, unit, source, quality = row
    assert time.tzinfo == timezone.utc and time.hour == 10
    assert (topic, value, unit, source, quality) == (uns.PT_104, 6.71, "bar", None, "good")


def test_booleans_are_stored_as_0_1():
    table, row = to_row("planta1/exterior/pt-104/alarma-alta", Message(True))
    assert table == "measurements" and row[2] == 1.0


def test_text_goes_to_events_with_the_whole_message():
    message = Message("activa", source="rules", extra={"inputs": {uns.PI_104: 6.8}})
    table, (_, topic, value, payload) = to_row(f"{uns.RULES}/r", message)
    assert table == "events" and value == "activa"
    assert json.loads(payload)["inputs"] == {uns.PI_104: 6.8}


class FakeCursor:
    def __init__(self, db):
        self.db = db

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        pass  # the database answers pings even when writes fail

    def executemany(self, sql, rows):
        if self.db.fail:
            raise OSError("database restarting")
        table = "measurements" if "measurements" in sql else "events"
        self.db.rows[table] += rows


class FakeConnection:
    closed = False

    def __init__(self):
        self.rows = {"measurements": [], "events": []}
        self.fail = False

    def cursor(self):
        return FakeCursor(self)

    def commit(self):
        pass


def test_flush_writes_one_batch_per_table():
    db = FakeConnection()
    historian = Historian(lambda: db)
    historian.add(uns.PT_104, Message(6.7))
    historian.add(uns.PI_104, Message(6.8))
    historian.add(uns.XV_104_STATE, Message("cerrada"))
    assert historian.flush() == 3
    assert len(db.rows["measurements"]) == 2 and len(db.rows["events"]) == 1
    assert historian.flush() == 0


def test_a_vision_trial_image_is_not_stored_but_its_result_is():
    db = FakeConnection()
    historian = Historian(lambda: db)
    historian.add(uns.VISION_TRIAL_PHOTO, Message("nueva-1", extra={"image_b64": "x" * 1000}))
    result = Message(6.5, extra={"state": "completada", "bbox_2d": [1, 2, 3, 4]})
    historian.add(f"{uns.VISION_TRIAL}/resultado", result)
    assert historian.flush() == 1
    # A trial result is a whole record, like an inspection, not a sample of the plant.
    assert db.rows["measurements"] == []
    assert json.loads(db.rows["events"][0][3])["bbox_2d"] == [1, 2, 3, 4]


def test_rows_survive_a_database_outage():
    db = FakeConnection()
    historian = Historian(lambda: db)
    historian.add(uns.PT_104, Message(6.7))
    db.fail = True
    assert historian.flush() == 0
    historian.add(uns.PT_104, Message(6.6))
    db.fail = False
    assert historian.flush() == 2
    assert [r[2] for r in db.rows["measurements"]] == [6.7, 6.6]  # order kept


def test_add_never_writes_and_flush_goes_in_bounded_batches():
    db = FakeConnection()
    historian = Historian(lambda: db, max_rows=10)
    for i in range(25):
        historian.add(uns.PT_104, Message(4.0 + i / 100))
    assert db.rows["measurements"] == []  # the MQTT thread only queues
    assert historian.flush() == 25
    assert len(db.rows["measurements"]) == 25


class DataError(Exception):
    """Stands for psycopg.DataError (the name is what the historian checks)."""


class PickyConnection(FakeConnection):
    """Refuses rows whose text holds NUL, as PostgreSQL does."""

    def cursor(self):
        db = self

        class Cursor(FakeCursor):
            def executemany(self, sql, rows):
                if any("\x00" in str(field) for row in rows for field in row):
                    raise DataError("PostgreSQL text fields cannot contain NUL (0x00) bytes")
                super().executemany(sql, rows)

        return Cursor(db)


def test_nul_is_stripped_from_text_and_json():
    _, row = to_row(f"{uns.RULES}/r", Message("a\x00b", extra={"k\x00": ["x\x00y"]}))
    assert "\x00" not in row[2] and "\\u0000" not in row[3] and "\x00" not in row[3]
    assert json.loads(row[3])["k"] == ["xy"]


def test_a_row_the_database_refuses_is_dropped_and_the_rest_is_kept():
    db = PickyConnection()
    historian = Historian(lambda: db)
    historian.add(uns.PT_104, Message(6.7))
    historian.add(uns.PT_104, Message(6.6, unit="b\x00ar"))
    historian._rows["measurements"].append((None, "bad\x00", 1.0, None, None, None))  # got past the cleaning
    historian.add(uns.PT_104, Message(6.5))
    assert historian.flush() == 3
    assert historian.dropped == 1
    assert historian.flush() == 0  # nothing stuck in the queue


def test_the_queue_has_a_cap_and_drops_the_oldest():
    db = FakeConnection()
    historian = Historian(lambda: db, max_queue=100)
    db.fail = True
    for i in range(250):
        historian.add(uns.PT_104, Message(float(i)))
    assert historian.flush() == 0
    db.fail = False
    assert historian.flush() == 100
    assert historian.dropped == 150
    assert db.rows["measurements"][0][2] == 150.0  # the newest survive


def test_connection_limits_are_set():
    from uns_demo.historico.historian import connect_kwargs

    kwargs = connect_kwargs()
    assert 0 < kwargs["connect_timeout"] <= 10 and kwargs["keepalives"] == 1
    assert "statement_timeout" in kwargs["options"]
    assert "options" not in connect_kwargs(None)


def test_health_says_no_connection_when_nothing_is_written_for_too_long():
    now = [0.0]
    db = FakeConnection()
    historian = Historian(lambda: db, stuck_s=30, clock=lambda: now[0])
    assert historian.healthy()
    historian.add(uns.PT_104, Message(1.0))
    db.fail = True
    historian.flush()
    now[0] = 10
    assert historian.healthy()  # a short outage: still ok
    now[0] = 60
    assert not historian.healthy()  # ping works but nothing is written
    db.fail = False
    historian.flush()
    assert historian.healthy()  # recovers by itself


class Frozen(FakeConnection):
    """A paused database: the write never comes back until released."""

    def __init__(self):
        super().__init__()
        self.entered = threading.Event()
        self.release = threading.Event()

    def cursor(self):
        db = self

        class Cursor(FakeCursor):
            def execute(self, sql, params=None):  # a ping would hang too
                db.release.wait(10)

            def executemany(self, sql, rows):
                db.entered.set()
                db.release.wait(10)
                raise OSError("connection closed")

        return Cursor(db)


def test_a_frozen_database_does_not_block_the_mqtt_thread_nor_the_health():
    now = [0.0]
    db = Frozen()
    historian = Historian(lambda: db, stuck_s=30, clock=lambda: now[0])
    historian.add(uns.PT_104, Message(1.0))
    writer = threading.Thread(target=historian.flush, daemon=True)
    writer.start()
    assert db.entered.wait(5)  # the writer is stuck inside the database

    def health():
        """The answer, or None if asking the health hangs (as it would on the frozen connection)."""
        out = []
        asker = threading.Thread(target=lambda: out.append(historian.healthy()), daemon=True)
        asker.start()
        asker.join(2)
        return out[0] if out else None

    try:
        assert health() is True  # not yet: a short wait is normal
        now[0] = 31
        assert health() is False  # the writer is still hung and the health says so
        for i in range(50):  # the MQTT thread keeps queueing without waiting
            historian.add(uns.PT_104, Message(float(i)))
    finally:
        db.release.set()
        writer.join(5)
    assert not writer.is_alive()


def test_a_hung_cancel_leaves_at_most_one_thread_and_the_health_keeps_reporting():
    now = [100.0]
    historian = Historian(lambda: FakeConnection(), stuck_s=30, clock=lambda: now[0])
    historian._busy_since = 0.0  # a call has been hanging for a long time
    release = threading.Event()
    started = []

    def hung_cancel():
        started.append(1)
        release.wait(10)

    historian.abort_stuck = hung_cancel
    published = []
    stop = threading.Event()

    def health(ok):
        published.append(ok)
        if len(published) == 6:
            stop.set()
        if len(published) == 3:
            raise RuntimeError("the broker said no")  # must not kill the health thread

    watcher = threading.Thread(target=historian.watch, args=(stop, health, 0.01), daemon=True)
    watcher.start()
    watcher.join(5)
    try:
        assert not watcher.is_alive() and published == [False] * 6
        assert len(started) == 1  # one cancel in flight, not one per cycle
        assert historian._canceller.is_alive()
    finally:
        release.set()


def test_an_inspection_is_kept_whole_even_when_it_read_a_number():
    table, row = to_row(
        "planta1/auxiliares/pi-610/presion/inspeccion", Message(21.0, extra={"poi": "PI-610"})
    )
    assert table == "events" and '"poi": "PI-610"' in row[3]


def test_the_robot_position_and_the_scenario_are_not_stored():
    historian = Historian(connect=lambda: None)
    historian.add(uns.ROBOT_POSE, Message("en-ruta"))
    historian.add(uns.SIM_SCENARIO, Message(12.0))
    assert historian._rows == {"measurements": [], "events": []}


class Recorder:
    """A cursor that records what it is asked to run."""

    def __init__(self, existing=False):
        self.sql = []
        self.existing = existing

    def execute(self, statement, params=None):
        self.sql.append(repr(statement))

    def fetchone(self):
        return (1,) if self.existing else None


def test_grafana_gets_a_user_that_can_only_read():
    cur = Recorder()
    Historian._reader(cur, "s3cret")
    text = " ".join(cur.sql)
    assert "CREATE ROLE" in text and "s3cret" in text
    assert "GRANT SELECT ON measurements, events" in text
    assert "INSERT" not in text and "DELETE" not in text and "UPDATE" not in text
    assert "statement_timeout = '5s'" in text and "CONNECTION LIMIT 10" in text  # no query hogs it


def test_old_history_is_dropped_by_a_retention_policy():
    cur = Recorder()
    Historian._retention(cur, 7)
    assert sum("add_retention_policy" in s for s in cur.sql) == 2


def test_an_existing_reader_gets_its_password_updated_not_recreated():
    cur = Recorder(existing=True)
    Historian._reader(cur, "new")
    assert "ALTER ROLE" in " ".join(cur.sql)


def test_the_reader_has_bounded_memory_and_temp_space():
    """A heavy query must fail with a database error, not make the OS kill the database."""
    cur = Recorder()
    Historian._reader(cur, "s3cret")
    text = " ".join(cur.sql)
    assert "SET work_mem = '16MB'" in text
    assert "SET temp_file_limit = '64MB'" in text
