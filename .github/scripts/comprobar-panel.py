#!/usr/bin/env python3
"""Revisa que los paneles de Grafana no pidan filas crudas del histórico (#60, #63).

El historian guarda alrededor de una fila por segundo y serie. Una consulta de series sin
resumir (`SELECT time, value … WHERE $__timeFilter(time)`) trae 86.000 filas por serie con
la ventana de 24 h y 600.000 con la de 7 días; con eso Grafana se quedó sin memoria en
producción. Por eso:

* toda consulta que lea `measurements` acotada por la ventana (`$__timeFilter`) tiene que
  resumirse por intervalo con `$__timeGroup` o `$__timeGroupAlias`, y así devuelve los puntos
  que caben en el panel, pida el visitante la ventana que pida;
* el refresco del panel no baja de 10 s (`GF_DASHBOARDS_MIN_REFRESH_INTERVAL`).

Las franjas de estado (tabla `events`) no se resumen: tienen que dar el estado exacto, y la
prueba de humo (`grafana_valve_consistent`) lo comprueba.

Uso: python3 .github/scripts/comprobar-panel.py [panel.json …]
     (sin argumentos, todos los de grafana/dashboards). Sale con 1 y la lista de fallos.
     python3 .github/scripts/comprobar-panel.py --autoprueba   comprueba que el control falla
     con una consulta cruda.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
REFRESCO_MINIMO_S = 10
UNIDADES = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def consultas(panel: dict):
    for p in panel.get("panels", []):
        yield from consultas(p)  # filas que agrupan paneles
        for t in p.get("targets", []):
            if t.get("rawSql"):
                yield p.get("title", "?"), t["rawSql"]


def fallos(panel: dict, nombre: str) -> list[str]:
    encontrados = []
    for titulo, sql in consultas(panel):
        lee_series = re.search(r"\bFROM\s+measurements\b", sql, re.IGNORECASE)
        if lee_series and "$__timeFilter" in sql and "$__timeGroup" not in sql:
            encontrados.append(f"{nombre} · «{titulo}»: lee measurements por ventana sin $__timeGroup")
    refresco = panel.get("refresh") or ""
    m = re.fullmatch(r"(\d+)([smhd])", refresco)
    if refresco and (not m or int(m[1]) * UNIDADES[m[2]] < REFRESCO_MINIMO_S):
        encontrados.append(f"{nombre}: refresco «{refresco}», por debajo de {REFRESCO_MINIMO_S} s")
    return encontrados


def autoprueba() -> int:
    crudo = {
        "refresh": "5s",
        "panels": [
            {
                "title": "cruda",
                "targets": [
                    {"rawSql": "SELECT time, value FROM measurements WHERE $__timeFilter(time) ORDER BY time"}
                ],
            }
        ],
    }
    resumido = {
        "refresh": "10s",
        "panels": [
            {
                "title": "resumida",
                "targets": [
                    {
                        "rawSql": "SELECT $__timeGroupAlias(time, $__interval), avg(value) FROM measurements "
                        "WHERE $__timeFilter(time) GROUP BY 1 ORDER BY 1"
                    },
                    {"rawSql": "SELECT time, value FROM events WHERE $__timeFilter(time) ORDER BY time"},
                ],
            }
        ],
    }
    mal = fallos(crudo, "cruda")
    bien = fallos(resumido, "resumida")
    if len(mal) != 2 or bien:
        print(f"✗ el control no distingue: con la cruda {mal}, con la resumida {bien}")
        return 1
    print("✓ el control rechaza la consulta cruda y el refresco de 5 s, y acepta la resumida")
    return 0


def main(argv: list[str]) -> int:
    if argv == ["--autoprueba"]:
        return autoprueba()
    rutas = [Path(a) for a in argv] or sorted((RAIZ / "grafana" / "dashboards").glob("*.json"))
    if not rutas:
        print("✗ no hay paneles que revisar")
        return 1
    todos = []
    for ruta in rutas:
        todos += fallos(json.loads(ruta.read_text(encoding="utf-8")), ruta.name)
    for f in todos:
        print("✗", f)
    if not todos:
        print(f"✓ {len(rutas)} panel(es): series resumidas por intervalo y refresco ≥ {REFRESCO_MINIMO_S} s")
    return 1 if todos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
