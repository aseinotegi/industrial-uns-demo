#!/usr/bin/env bash
# Prueba de regresión de scripts/smoke-test.sh: con la consola caída (la historia sí
# ocurre), la prueba de humo tiene que salir en rojo y nombrar las comprobaciones de la
# consola. Si saliera en verde, la puerta de fusión del equipo no protege nada.
set -uo pipefail
cd "$(dirname "$0")/../.."

export COMPOSE_FILE=docker-compose.yml:.github/ci/consola-caida.yml
log=$(mktemp)
./scripts/smoke-test.sh > "$log" 2>&1
rc=$?
docker compose down -v > /dev/null 2>&1
grep -E '^(✓|✗|  - )' "$log"

fallos=0
falla() { echo "✗ regresión: $1" >&2; fallos=1; }
[ "$rc" -ne 0 ] || falla "la prueba de humo salió con 0 con la consola caída"
grep -q '^✓ alarm confirmed' "$log" || falla "la historia no llegó a completarse: el rojo no viene de la consola"
for que in "console sees the robot moving" "console web app served" "console gets the map from the robot" \
  "from the console, the PLC and the database are not reachable (segmentation)"; do
  grep -qF -- "  - $que" "$log" || falla "no nombra la comprobación que falla: $que"
done
grep -qF -- "  - anonymous MQTT refused" "$log" && falla "marca en rojo algo que no depende de la consola"
[ "$fallos" -eq 0 ] && echo "✓ con la consola caída, la prueba de humo sale en rojo y dice qué ha fallado"
exit "$fallos"
