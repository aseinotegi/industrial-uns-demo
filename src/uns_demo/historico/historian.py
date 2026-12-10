"""Historian: everything published under the site goes to the database.

* Numbers (pressures, booleans as 0/1) → ``measurements``, one row per value.
* Everything else (orders, valve states, alarms, missions) → ``events``, with the
  whole message as JSON.

Rows are written in batches (every second or every 500 rows), so a burst of values
costs one transaction, not hundreds. The schema is created on start. With
TimescaleDB both tables become hypertables; on plain PostgreSQL it still works.

It also creates the read-only database user Grafana uses (GRAFANA_DB_PASSWORD): only
SELECT, so a dashboard can never change the history. And it tells the UNS whether the
database answers (``planta1/servicios/historian/db``), which sits on a network nobody
else on the plant network can reach.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time as _time
from datetime import datetime

from ..compartido import uns
from ..compartido.uns import Message

log = logging.getLogger("historian")

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS measurements (
        time    timestamptz      NOT NULL,
        topic   text             NOT NULL,
        value   double precision NOT NULL,
        unit    text,
        source  text,
        quality text
    )""",
    """CREATE TABLE IF NOT EXISTS events (
        time    timestamptz NOT NULL,
        topic   text        NOT NULL,
        value   text,
        payload jsonb       NOT NULL
    )""",
    "CREATE INDEX IF NOT EXISTS measurements_topic_time ON measurements (topic, time DESC)",
    "CREATE INDEX IF NOT EXISTS events_topic_time ON events (topic, time DESC)",
]

HYPERTABLES = [
    "SELECT create_hypertable('measurements', 'time', if_not_exists => TRUE, migrate_data => TRUE)",
    "SELECT create_hypertable('events', 'time', if_not_exists => TRUE, migrate_data => TRUE)",
]


# Live-only topics: the robot's position several times a second is for the console,
# not for the history (the photos and missions already say where it has been).
# A vision trial request carries the whole image: its result is kept, the image is not.
NOT_STORED = (uns.ROBOT_POSE, uns.SIM_SCENARIO, uns.VISION_TRIAL_PHOTO)


def _clean(value):
    """PostgreSQL refuses NUL in text and in jsonb: drop it, in strings and JSON keys alike."""
    if isinstance(value, str):
        return value.replace("\x00", "")
    if isinstance(value, dict):
        return {_clean(k): _clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_clean(v) for v in value]
    return value


def connect_kwargs(statement_timeout_s: float | None = 10.0) -> dict:
    """Limits for the historian's connection: a database that does not answer must not hang it."""
    kwargs: dict = {
        "connect_timeout": 5,
        "keepalives": 1,
        "keepalives_idle": 10,
        "keepalives_interval": 5,
        "keepalives_count": 3,
    }
    if statement_timeout_s:
        kwargs["options"] = f"-c statement_timeout={int(statement_timeout_s * 1000)}"
    return kwargs


def _is_data_error(exc: Exception) -> bool:
    """The database refused the data itself (SQLSTATE class 22), not the connection."""
    state = getattr(exc, "sqlstate", None) or ""
    return type(exc).__name__ == "DataError" or state.startswith("22")


def to_row(topic: str, message: Message) -> tuple[str, tuple]:
    """Which table a message goes to, and the row."""
    time = uns.parse_ts(message.ts)
    topic = _clean(topic)
    number = message.number
    # An inspection is a record (photo, checks, model), not a sample: it goes to events
    # even when it read a number, so the whole of it is kept. A vision trial too.
    record = topic.endswith("/inspeccion") or topic.startswith(f"{uns.VISION_TRIAL}/")
    if number is not None and not record:
        return "measurements", (
            time,
            topic,
            number,
            _clean(message.unit),
            _clean(message.source),
            _clean(message.quality),
        )
    payload = _clean(json.loads(message.to_json()))
    return "events", (time, topic, _clean(str(message.value)), json.dumps(payload, ensure_ascii=False))


class Historian:
    def __init__(
        self,
        connect,
        flush_s: float = 1.0,
        max_rows: int = 500,
        max_queue: int = 20000,
        stuck_s: float = 30.0,
        clock=_time.monotonic,
    ) -> None:
        self._connect = connect
        self._flush_s = flush_s
        self._max_rows = max_rows  # rows per transaction
        self._max_queue = max_queue  # rows kept in memory while the database is away
        self._stuck_s = stuck_s
        self._clock = clock
        self._last_ok = clock()
        self.dropped = 0
        # These two are written by the writer thread and read by the health thread WITHOUT the lock
        # on purpose: the writer must never be waited for (it may hang inside the database), and a
        # plain int/float read is atomic, so a slightly stale value only delays the verdict a moment.
        self._inflight = 0  # rows taken out of the queue and being written
        self._busy_since: float | None = None  # a database call is in progress since...
        self._canceller: threading.Thread | None = None
        self._ping_ok = True
        self._rows: dict[str, list[tuple]] = {"measurements": [], "events": []}
        self._lock = threading.Lock()
        self._conn = None

    def setup(self, reader_password: str | None = None, retention_days: int = 0) -> None:
        conn = self._connection()
        with conn.cursor() as cur:
            for statement in SCHEMA:
                cur.execute(statement)
            cur.execute("SELECT 1 FROM pg_available_extensions WHERE name = 'timescaledb'")
            if cur.fetchone():
                cur.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
                for statement in HYPERTABLES:
                    cur.execute(statement)
                log.info("TimescaleDB hypertables ready")
                if retention_days > 0:
                    self._retention(cur, retention_days)
            else:
                log.info("plain PostgreSQL (no TimescaleDB): regular tables")
            if reader_password:
                self._reader(cur, reader_password)
        conn.commit()

    @staticmethod
    def _reader(cur, password: str, role: str = "grafana") -> None:
        """A user that can read the history and nothing else."""
        from psycopg import sql

        cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,))
        verb = "ALTER" if cur.fetchone() else "CREATE"
        name = sql.Identifier(role)
        cur.execute(sql.SQL(verb + " ROLE {} LOGIN PASSWORD {}").format(name, sql.Literal(password)))
        cur.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(name))
        cur.execute(sql.SQL("GRANT SELECT ON measurements, events TO {}").format(name))
        future = "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO {}"
        cur.execute(sql.SQL(future).format(name))
        # Grafana may be open to anyone: no query runs for long, and few at once.
        cur.execute(sql.SQL("ALTER ROLE {} CONNECTION LIMIT 10").format(name))
        cur.execute(sql.SQL("ALTER ROLE {} SET statement_timeout = '5s'").format(name))
        # ... and bounded memory and temp disk: a heavy query fails with a database error
        # instead of the operating system killing the database for lack of memory.
        cur.execute(sql.SQL("ALTER ROLE {} SET work_mem = '16MB'").format(name))
        cur.execute(sql.SQL("ALTER ROLE {} SET temp_file_limit = '64MB'").format(name))
        log.info("read-only database user '%s' ready", role)

    @staticmethod
    def _retention(cur, days: int) -> None:
        """Older rows are dropped by TimescaleDB itself, a chunk at a time."""
        policy = (
            "SELECT add_retention_policy(%s::regclass, make_interval(days => %s::int), if_not_exists => TRUE)"
        )
        for table in ("measurements", "events"):
            cur.execute(policy, (table, days))
        log.info("history kept for %d days", days)

    def ping(self) -> bool:
        self._busy_since = self._clock()
        try:
            with self._connection().cursor() as cur:
                cur.execute("SELECT 1")
            return True
        except Exception:  # noqa: BLE001 - any driver error means: not reachable now
            self._reset()
            return False
        finally:
            self._busy_since = None

    def stuck(self) -> bool:
        """Nothing gets written: a database call hangs, or rows wait too long. Never touches the database."""
        now = self._clock()
        busy = self._busy_since
        if busy is not None and now - busy > self._stuck_s:
            return True
        with self._lock:
            pending = self._inflight + sum(len(r) for r in self._rows.values())
        return bool(pending) and now - self._last_ok > self._stuck_s

    def healthy(self) -> bool:
        """The last ping worked and the history is really being written. Safe from any thread:
        it does not use the writer's connection, so a hung write cannot hang the health."""
        return self._ping_ok and not self.stuck()

    def abort_stuck(self) -> None:
        """Watchdog: cancel the statement of a hung call so the writer can recover by itself."""
        conn = self._conn
        try:
            if conn is not None:
                conn.cancel()
        except Exception:  # noqa: BLE001 - a frozen server may not answer; the timeouts remain
            pass

    def add(self, topic: str, message: Message) -> None:
        """Only queues (called from the MQTT thread, which must never wait for the database)."""
        if topic in NOT_STORED or topic.startswith(uns.SIMULATION):
            return
        table, row = to_row(topic, message)
        with self._lock:
            self._rows[table].append(row)
            excess = sum(len(r) for r in self._rows.values()) - self._max_queue
            if excess > 0:  # drop the oldest rows of the longest queue, and count them
                self._drop_oldest(excess)

    def _drop_oldest(self, excess: int) -> int:
        """With the lock held."""
        dropped = 0
        while excess > 0:
            table = max(self._rows, key=lambda t: len(self._rows[t]))
            if not self._rows[table]:
                break
            step = min(excess, len(self._rows[table]))
            del self._rows[table][:step]
            excess -= step
            dropped += step
        if dropped:
            self.dropped += dropped
            log.warning("queue full: %d oldest rows dropped (%d in total)", dropped, self.dropped)
        return dropped

    _INSERT = {
        "measurements": (
            "INSERT INTO measurements (time, topic, value, unit, source, quality) "
            "VALUES (%s, %s, %s, %s, %s, %s)"
        ),
        "events": "INSERT INTO events (time, topic, value, payload) VALUES (%s, %s, %s, %s)",
    }

    def flush(self) -> int:
        """Write what is queued, at most ``max_rows`` rows per transaction. Returns rows stored."""
        written = 0
        while True:
            with self._lock:
                room = self._max_rows
                batch = {}
                for table, rows in self._rows.items():
                    batch[table] = rows[:room]
                    room -= len(batch[table])
                    del rows[: len(batch[table])]
                self._inflight = sum(len(r) for r in batch.values())
            count = self._inflight
            if not count:
                self._last_ok = self._clock()
                return written
            self._busy_since = self._clock()
            try:
                self._write(batch)
            except Exception as exc:  # noqa: BLE001 - any driver error
                self._reset()
                if _is_data_error(exc):
                    written += self._write_one_by_one(batch)
                    continue
                log.warning("write failed (%s); %d rows kept for the next try", exc, count)
                self._requeue(batch)
                return written
            finally:
                self._busy_since = None
                self._inflight = 0
            written += count
            self._last_ok = self._clock()

    def _write(self, batch: dict[str, list[tuple]]) -> None:
        conn = self._connection()
        with conn.cursor() as cur:
            for table, rows in batch.items():
                if rows:
                    cur.executemany(self._INSERT[table], rows)
        conn.commit()

    def _write_one_by_one(self, batch: dict[str, list[tuple]]) -> int:
        """The database refused some row of the batch: keep the good ones, drop the bad ones."""
        stored = 0
        for table, rows in batch.items():
            for n, row in enumerate(rows):
                try:
                    self._write({table: [row]})
                    stored += 1
                except Exception as exc:  # noqa: BLE001
                    self._reset()
                    if _is_data_error(exc):
                        with self._lock:
                            self.dropped += 1
                        log.warning("row refused by the database and dropped (%s): %s", exc, row[1])
                        continue
                    log.warning("write failed (%s); rows kept for the next try", exc)
                    rest = {t: [] for t in batch}
                    rest[table] = rows[n:]
                    for later in list(batch)[list(batch).index(table) + 1 :]:
                        rest[later] = batch[later]
                    self._requeue(rest)
                    return stored
        if stored:
            self._last_ok = self._clock()
        return stored

    def _requeue(self, batch: dict[str, list[tuple]]) -> None:
        with self._lock:
            for table, rows in batch.items():
                self._rows[table] = rows + self._rows[table]
            excess = sum(len(r) for r in self._rows.values()) - self._max_queue
            if excess > 0:
                self._drop_oldest(excess)

    def _reset(self) -> None:
        conn, self._conn = self._conn, None
        try:
            if conn is not None:
                conn.close()
        except Exception:  # noqa: BLE001 - a dead connection may refuse to close
            pass

    def watch(self, stop: threading.Event, health, health_s: float = 5.0) -> None:
        """Health thread: reports from the writer's progress, and cancels a hung call."""
        while not stop.wait(health_s):
            try:
                stuck = self.stuck()
                health(not stuck and self._ping_ok)  # first: telling the truth never waits for anything
                # Cancelling opens a connection to the server, which may hang: its own thread, and
                # never more than one at a time (a hung database would pile them up).
                if stuck and not (self._canceller and self._canceller.is_alive()):
                    self._canceller = threading.Thread(target=self.abort_stuck, daemon=True)
                    self._canceller.start()
            except Exception:  # noqa: BLE001 - the health thread must not die
                log.exception("health check failed")

    def run(self, stop: threading.Event, health=None, health_s: float = 5.0) -> None:
        watcher = None
        if health:
            watcher = threading.Thread(target=self.watch, args=(stop, health, health_s), daemon=True)
            watcher.start()
        last = 0.0
        while not stop.wait(self._flush_s):
            self.flush()
            last += self._flush_s
            if last >= health_s:
                last = 0.0
                self._ping_ok = self.ping()
        self.flush()

    def _connection(self):
        if self._conn is None or getattr(self._conn, "closed", False):
            self._conn = self._connect()
        return self._conn


def main() -> int:
    import psycopg

    from ..compartido.mqtt import Bus, setup_logging, stop_on_signal

    setup_logging()
    dsn = os.environ.get("DATABASE_URL", "postgresql://uns:uns@localhost:5432/uns")
    # The schema may take longer than a write is allowed to: its own connection, no statement limit.
    installer = Historian(lambda: psycopg.connect(dsn, **connect_kwargs(None)))
    historian = Historian(lambda: psycopg.connect(dsn, **connect_kwargs()))
    stop = stop_on_signal()
    while True:  # the database may still be starting
        try:
            installer.setup(os.environ.get("GRAFANA_DB_PASSWORD"), int(os.environ.get("RETENTION_DAYS", "0")))
            installer._reset()  # the schema connection is not needed any more
            break
        except psycopg.OperationalError as exc:
            log.info("waiting for the database: %s", str(exc).splitlines()[0])
            if stop.wait(3):
                return 0

    bus = Bus("historian")
    # Retained values were already stored when they were live.
    bus.subscribe(f"{uns.SITE}/#", historian.add, retained=False)
    bus.start()
    started = datetime.now().isoformat(timespec="seconds")
    log.info("storing %s/# since %s", uns.SITE, started)

    def health(ok: bool) -> None:
        bus.publish(f"{uns.SERVICES}/historian/db", Message("ok" if ok else "sin-conexion"), True)

    historian.run(stop, health)
    bus.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
