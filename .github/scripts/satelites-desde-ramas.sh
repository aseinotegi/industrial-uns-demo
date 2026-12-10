#!/usr/bin/env bash
# Escribe un override de Compose que construye los tres satélites desde las
# referencias PASARELA_REF, INSPECTOR_REF y CONSOLA_REF (por defecto, main) y lo
# activa con COMPOSE_FILE para los pasos siguientes del job (GITHUB_ENV).
# Cada rama se resuelve a su commit una sola vez y el override usa ese commit,
# no el nombre: si la rama avanza o se borra a mitad de run (p. ej. al fusionar
# su PR), el run construye lo mismo que anotó (REV-2026-12-10/R5).
# Comprueba que cada referencia existe y deja en el resumen del job qué commit
# de cada repositorio se ha probado. Sustituye solo `build:`; el resto del
# servicio (usuarios, ACL, límites, redes) es el de docker-compose.yml.
set -euo pipefail

override="${1:?uso: satelites-desde-ramas.sh FICHERO_OVERRIDE}"
base="https://github.com/aseinotegi"
resumen="${GITHUB_STEP_SUMMARY:-/dev/stdout}"

declare -A repo=(
  [PASARELA_REF]=plc-mqtt-gateway
  [INSPECTOR_REF]=poi-vision-inspector
  [CONSOLA_REF]=plant-console
)

{
  echo "### Satélites probados"
  echo
  echo "| Repositorio | Referencia | Commit |"
  echo "| --- | --- | --- |"
} >> "$resumen"

for var in PASARELA_REF INSPECTOR_REF CONSOLA_REF; do
  ref="${!var:-main}"
  # Solo nombres de rama o commit: la referencia acaba dentro de una URL de
  # Compose (`#ref`) y no debe poder añadir un subdirectorio (`:dir`) ni otra cosa.
  if [[ ! "$ref" =~ ^[A-Za-z0-9._/-]+$ || "$ref" == -* || "$ref" == *..* ]]; then
    echo "::error::$var no es un nombre de rama o commit válido: «$ref»" >&2
    exit 1
  fi
  url="$base/${repo[$var]}.git"
  if [[ "$ref" =~ ^[0-9a-f]{40}$ ]]; then
    sha="$ref"
  else
    sha="$(git ls-remote "$url" "refs/heads/$ref" | cut -f1)"
    if [[ -z "$sha" ]]; then
      echo "::error::No existe la rama «$ref» en ${repo[$var]}" >&2
      exit 1
    fi
  fi
  printf -v "$var" '%s' "$sha"
  echo "| ${repo[$var]} | \`$ref\` | \`${sha:0:12}\` |" >> "$resumen"
done

cat > "$override" <<YAML
# Generado por .github/scripts/satelites-desde-ramas.sh
services:
  plc-gateway:
    build: $base/plc-mqtt-gateway.git#$PASARELA_REF
  inspector:
    build: $base/poi-vision-inspector.git#$INSPECTOR_REF
  console:
    build: $base/plant-console.git#$CONSOLA_REF
YAML

compose_file="docker-compose.yml:$override"
if [[ -n "${GITHUB_ENV:-}" ]]; then
  echo "COMPOSE_FILE=$compose_file" >> "$GITHUB_ENV"
fi

# Lo que Compose va a construir de verdad.
COMPOSE_FILE="$compose_file" docker compose config --format json \
  | python3 -c 'import json,sys
s=json.load(sys.stdin)["services"]
for n in ("plc-gateway","inspector","console"):
    print(n + ": " + s[n]["build"]["context"])'
