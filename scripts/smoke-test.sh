#!/usr/bin/env bash
# End-to-end check used by CI: start the whole demo with the story sped up (x4) and
# wait until the database shows the full chain: alarm confirmed → order → valve closed.
# Then check what the README promises, security included.
#
# Every check runs even if an earlier one failed; the script lists the ones that failed
# and exits with 1. Never write a check as `cmd && echo ✓`: a failure there does not stop
# a bash script (set -e ignores it). Use `check "what" command...` instead.
set -euo pipefail
cd "$(dirname "$0")/.."

export WORLD_TIME_SCALE=0.25 ROBOT_SPEED=6 ROBOT_ACCEL=9.6 ROBOT_DWELL_S=0.75 ROBOT_ACTION_S=1 ROBOT_CHARGE_RATE=12
docker compose up -d --build

# Ask Compose where it published this project's console and Grafana, so the checks never
# reach another stack's (on the Raspberry, 8000 and 3000 belong to production). To run it
# next to another stack: CONSOLE_PORT=18000 GRAFANA_PORT=13000 BROKER_PORT=11883 and a
# COMPOSE_PROJECT_NAME of your own.
url_of() {
  local published
  published=$(docker compose port "$1" "$2" 2> /dev/null) || published=""
  [ -n "$published" ] || { echo "✗ $1 does not publish its port $2" >&2; exit 1; }
  echo "http://localhost:${published##*:}"
}
console=$(url_of console 8000)
grafana=$(url_of grafana 3000)
echo "console at $console, Grafana at $grafana"

sql() { docker compose exec -T timescaledb psql -U uns -d uns -tAc "$1" 2>/dev/null || true; }
count() { local n; n="$(sql "$1")"; echo "${n:-0}"; }
seen() { [ "$(count "SELECT count(*) FROM events WHERE topic = '$1' AND value = '$2'")" -ge 1 ] 2>/dev/null; }
mqtt() { docker compose exec -T broker "$@"; }

failed=()
check() {  # check "what is expected" command [args...]: ✓ or ✗, and the run goes on
  local what=$1
  shift
  if "$@"; then
    echo "✓ $what"
  else
    echo "✗ $what" >&2
    failed+=("$what")
  fi
}
at_least() { [ "$1" -ge "$2" ] 2>/dev/null; }

# -- the checks, one function each --------------------------------------------
# Every tag of config/plc-gateway.yaml must reach the history.
plc_tags=$(grep -cE '^\s+topic: planta1/' config/plc-gateway.yaml || true)
plc_values_stored() {
  local n
  n=$(count "SELECT count(DISTINCT topic) FROM measurements WHERE source IS NULL OR source = ''")
  echo "  $n of $plc_tags PLC tags in the history"
  at_least "$plc_tags" 1 && at_least "$n" "$plc_tags"
}
photos_inspected() {  # at least the gauge the rule cross-checks, PI-104
  local n
  n=$(count "SELECT count(DISTINCT topic) FROM events WHERE topic LIKE '%/inspeccion'")
  echo "  $n points inspected from real photos"
  at_least "$n" 1 \
    && at_least "$(count "SELECT count(*) FROM events WHERE topic LIKE 'planta1/exterior/pi-104/%inspeccion'")" 1
}
grafana_dashboard() { curl -fsS "$grafana/api/dashboards/uid/linea-104" > /dev/null; }
# The «Alarma y válvula» strip and the «XV-104» box must tell the same story: each row of
# the strip covers the whole window (the state before it included, the last one carried
# up to «now»), its XV-104 row ends on what the box shows, and no label is written inside
# the bars (short ones overlapped: «ALAnormal»). It runs the dashboard's own SQL through
# Grafana, as a viewer, over a window that starts just after the valve was closed.
grafana_valve_consistent() {
  local closed_ms
  closed_ms=$(sql "SELECT (extract(epoch FROM min(time)) * 1000)::bigint FROM events
                   WHERE topic = 'planta1/exterior/xv-104/estado' AND value = 'cerrada'")
  [ -n "$closed_ms" ] || return 1
  curl -fsS "$grafana/api/dashboards/uid/linea-104" | GRAFANA="$grafana" FROM_MS=$((closed_ms + 1000)) python3 -c '
import json, os, sys, time, urllib.request
panels = {p["title"]: p for p in json.load(sys.stdin)["dashboard"]["panels"]}
strip, box = panels["Alarma y válvula"], panels["XV-104"]
assert strip["options"].get("showValue") == "never", "labels drawn inside the bars of the strip"
start, end = int(os.environ["FROM_MS"]), int(time.time() * 1000)

def query(target):
    body = {"from": str(start), "to": str(end), "queries": [dict(target, refId="A", format="table")]}
    request = urllib.request.Request(os.environ["GRAFANA"] + "/api/ds/query", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as response:
        frame = json.load(response)["results"]["A"]["frames"][0]
    names = [f["name"] for f in frame["schema"]["fields"]]
    return dict(zip(names, frame["data"]["values"]))

shown = query(box["targets"][0])["value"][-1]
for target in strip["targets"]:
    columns = query(target)
    times = columns.pop("time")
    (name, values), = columns.items()
    print("  %-18s %s → %s, from %+.0f s to %+.0f s of the window" % (name, values[0], values[-1],
          (times[0] - start) / 1000, (times[-1] - end) / 1000))
    assert abs(times[0] - start) < 1000 and abs(times[-1] - end) < 1000, name + " does not cover the window"
    if name == "XV-104":  # the window opens a second after the robot closed it
        assert values[0] == "cerrada", "the strip starts on %s, the valve was closed" % values[0]
        assert values[-1] == shown, "the strip ends on %s, the box says %s" % (values[-1], shown)
'
}
console_sees_robot() { curl -fsS "$console/api/uns" | grep -q '"planta1/robots/robot-01/posicion"'; }
console_web_app() { curl -fsS "$console/" | grep -q '<div id="root">'; }
console_map() { curl -fsS "$console/api/planta" | grep -q '"ruta"'; }
segmentation() {
  curl -fsS "$console/api/servicios" | python3 -c '
import json, sys
services = {s["nombre"]: s for s in json.load(sys.stdin)["servicios"]}
for name, s in services.items():
    print("  %-10s %-12s %s" % (s["estado"], name, ",".join(s["ips"]) or "aislada"))
assert not services["world"]["visible"] and not services["timescaledb"]["visible"], "segmentation broken"
assert services["broker"]["estado"] == "ok", "broker not reachable from the console"
'
}
anonymous_mqtt_refused() { ! mqtt mosquitto_sub -t 'planta1/#' -C 1 -W 3 > /dev/null 2>&1; }
console_cannot_order() {
  ! mqtt sh -c 'mosquitto_sub -u explorer -P explorer -t planta1/exterior/xv-104/orden -C 1 -W 4 > /tmp/got & sleep 1;
                mosquitto_pub -u console -P demo-console -t planta1/exterior/xv-104/orden -m "{\"value\":\"cerrar\"}"; wait; cat /tmp/got' \
    | grep -q cerrar
}
grafana_db_reads() {
  [ "$(docker compose exec -T timescaledb psql -U grafana -d uns -tAc 'SELECT count(*) > 0 FROM measurements')" = "t" ]
}
grafana_db_cannot_delete() {
  ! docker compose exec -T timescaledb psql -U grafana -d uns -tAc 'DELETE FROM measurements' > /dev/null 2>&1
}
tree_shows_namespace() {
  local tree
  tree=$(docker compose run --rm tree 2>&1 || true)
  echo "$tree" | head -40
  echo "$tree" | grep -q '^planta1/'
}

echo "waiting for the story to happen..."
story=no
for _ in $(seq 1 60); do
  if seen planta1/reglas/sobrepresion-linea-104 activa \
    && seen planta1/exterior/xv-104/orden cerrar \
    && seen planta1/exterior/xv-104/estado cerrada \
    && seen planta1/reglas/sobrepresion-linea-104 normal; then
    story=yes
    break
  fi
  sleep 5
done
if [ "$story" != yes ]; then
  echo "✗ the story did not complete in 5 minutes" >&2
  docker compose logs --tail 40
  exit 1
fi
echo "✓ alarm confirmed, order sent, valve closed, alarm cleared"

check "PLC values stored" plc_values_stored
check "real photos inspected, PI-104 among them" photos_inspected
check "Grafana dashboard provisioned" grafana_dashboard
check "Grafana: the valve strip covers the window and ends where the XV-104 box does" grafana_valve_consistent
check "console sees the robot moving" console_sees_robot
check "console web app served" console_web_app
check "console gets the map from the robot" console_map
check "from the console, the PLC and the database are not reachable (segmentation)" segmentation

# -- security: what is forbidden must fail -------------------------------------
check "anonymous MQTT refused" anonymous_mqtt_refused
check "the console cannot send orders (ACL)" console_cannot_order
check "Grafana's database user can read the history" grafana_db_reads
check "Grafana's database user cannot change it" grafana_db_cannot_delete

check "the UNS tree shows the plant (docker compose run --rm tree)" tree_shows_namespace

if [ "${#failed[@]}" -gt 0 ]; then
  echo >&2
  echo "✗ ${#failed[@]} check(s) failed:" >&2
  printf '  - %s\n' "${failed[@]}" >&2
  docker compose logs --tail 20
  exit 1
fi
echo "✓ all checks passed"
