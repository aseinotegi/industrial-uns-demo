#!/usr/bin/env python3
"""Revisa que los paneles de Grafana no pidan filas crudas del histórico (#60, #63).

El historian guarda alrededor de una fila por segundo y serie en `measurements`. Una consulta
de series sin resumir trae 86.000 filas por serie con la ventana de 24 h y 600.000 con la de
7 días; con eso Grafana se quedó sin memoria en producción. Reglas, sobre el SQL sin
comentarios ni literales (lo escrito en un comentario o en una cadena no cuenta):

* **Series** (`measurements`, con esquema, entre comillas o en un JOIN; lleve o no
  `$__timeFilter`): o la consulta termina en un `LIMIT` pequeño (como «PT-104 ahora», `LIMIT 1`),
  o **cada** `SELECT` que lee `measurements` resume en ese mismo `SELECT` con `$__timeGroup` o
  `$__timeGroupAlias`. Así una unión o una subconsulta cruda no se cuelan detrás de una resumida.
* **El resto** (`events`, que se escribe solo cuando algo cambia: estados de la válvula y de
  la regla, inspecciones): no se resume, porque las franjas tienen que dar el estado exacto
  (lo comprueba `grafana_valve_consistent` de la prueba de humo), pero tiene que estar acotado:
  por la ventana (`$__timeFilter`, `$__timeFrom`), por un `now() - interval` o por un `LIMIT`
  final. Una lectura sin acotar de cualquier tabla falla.
* Una consulta del editor visual (sin `rawSql`) que nombre `measurements` falla: no se puede
  revisar.
* El refresco del panel no baja de 10 s (`GF_DASHBOARDS_MIN_REFRESH_INTERVAL`).

Uso: python3 .github/scripts/comprobar-panel.py [panel.json …]
     (sin argumentos, todos los de grafana/dashboards). Sale con 1 y la lista de fallos.
     python3 .github/scripts/comprobar-panel.py --autoprueba   comprueba que el control
     rechaza cada forma conocida de consulta cruda y acepta las del panel.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
REFRESCO_MINIMO_S = 10
LIMIT_MAXIMO = 100
UNIDADES = {"s": 1, "m": 60, "h": 3600, "d": 86400}

SERIES = re.compile(r"\bmeasurements\b", re.IGNORECASE)
RESUMEN = re.compile(r"\$__timeGroup(Alias)?\s*\(")
SELECT = re.compile(r"\bSELECT\b", re.IGNORECASE)
LIMIT_FINAL = re.compile(r"\bLIMIT\s+(\d+)\s*;?\s*$", re.IGNORECASE)
ACOTADA = re.compile(r"\$__timeFilter\s*\(|\$__timeFrom\s*\(|\bnow\s*\(\s*\)\s*-\s*interval\b", re.IGNORECASE)


def sin_comentarios_ni_literales(sql: str) -> str:
    """Quita comentarios y cadenas (sus contenidos no son SQL que se ejecute como tal)."""
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"\$\$.*?\$\$", "''", sql, flags=re.DOTALL)
    return re.sub(r"'(?:[^']|'')*'", "''", sql)


def problema(sql: str) -> str | None:
    """Qué tiene de malo la consulta, o None si cumple las reglas."""
    limpio = sin_comentarios_ni_literales(sql)
    final = LIMIT_FINAL.search(limpio)
    if final and int(final[1]) <= LIMIT_MAXIMO:
        return None
    if SERIES.search(limpio):
        # Cada SELECT, hasta el siguiente, con lo que lee: el que nombra measurements resume ahí.
        inicios = [m.start() for m in SELECT.finditer(limpio)] or [0]
        trozos = [limpio[a:b] for a, b in zip(inicios, inicios[1:] + [len(limpio)], strict=True)]
        if any(SERIES.search(t) and not RESUMEN.search(t) for t in trozos):
            return f"lee measurements sin resumir con $__timeGroup ni LIMIT ≤ {LIMIT_MAXIMO}"
        return None
    if not ACOTADA.search(limpio):
        return "lectura sin acotar: ni ventana, ni now() - interval, ni LIMIT"
    return None


def consultas(panel: dict):
    for p in panel.get("panels", []):
        yield from consultas(p)  # filas que agrupan paneles
        for t in p.get("targets", []):
            yield p.get("title", "?"), t


def fallos(panel: dict, nombre: str) -> list[str]:
    encontrados = []
    for titulo, target in consultas(panel):
        sql = target.get("rawSql")
        if sql:
            motivo = problema(sql)
        elif SERIES.search(json.dumps(target)):
            motivo = "consulta del editor visual sobre measurements: no se puede revisar"
        else:
            motivo = None
        if motivo:
            encontrados.append(f"{nombre} · «{titulo}»: {motivo}")
    refresco = panel.get("refresh") or ""
    m = re.fullmatch(r"(\d+)([smhd])", refresco)
    if refresco and (not m or int(m[1]) * UNIDADES[m[2]] < REFRESCO_MINIMO_S):
        encontrados.append(f"{nombre}: refresco «{refresco}», por debajo de {REFRESCO_MINIMO_S} s")
    return encontrados


RESUMIDA = (
    'SELECT $__timeGroupAlias(time, $__interval), avg(value) AS "PT-104" FROM measurements '
    "WHERE topic = 'planta1/exterior/pt-104/presion' AND $__timeFilter(time) GROUP BY 1 ORDER BY 1"
)
DEBEN_FALLAR = {
    "cruda con ventana": "SELECT time, value FROM measurements WHERE $__timeFilter(time) ORDER BY time",
    "cruda con BETWEEN": "SELECT time, value FROM measurements "
    "WHERE time BETWEEN $__timeFrom() AND $__timeTo()",
    "cruda sin acotar": "SELECT time, value FROM measurements ORDER BY time",
    "con esquema": "SELECT time, value FROM public.measurements WHERE $__timeFilter(time)",
    "entre comillas": 'SELECT time, value FROM "measurements" WHERE $__timeFilter(time)',
    "esquema y comillas": 'SELECT time, value FROM "public"."measurements" ORDER BY time',
    "en un JOIN": "SELECT e.time, m.value FROM events e JOIN measurements m ON m.time = e.time",
    "coma entre tablas": "SELECT m.time, m.value FROM events e, measurements m",
    "mayúsculas y saltos": "select time, value\n\tFROM\n  MEASUREMENTS\nwhere $__timeFilter(time)",
    "resumen solo en comentario": "SELECT time, value FROM measurements -- $__timeGroup(time, $__interval)",
    "resumen en comentario de bloque": "SELECT time, value /* $__timeGroupAlias(time, 1m) */ "
    "FROM measurements",
    "resumen en una cadena": "SELECT time, value, '$__timeGroup(time, 1m)' FROM measurements",
    "LIMIT en un comentario": "SELECT time, value FROM measurements -- LIMIT 1",
    "LIMIT grande": "SELECT time, value FROM measurements ORDER BY time DESC LIMIT 100000",
    "unión con una cruda": RESUMIDA + " UNION ALL SELECT time, value FROM measurements",
    "subconsulta cruda": "SELECT $__timeGroupAlias(t, $__interval), avg(v) FROM "
    "(SELECT time AS t, value AS v FROM measurements) s WHERE $__timeFilter(t) GROUP BY 1",
    "events sin acotar": "SELECT time, value FROM events ORDER BY time",
}
DEBEN_PASAR = {
    "serie resumida": RESUMIDA,
    "recuadro con LIMIT 1": "SELECT value FROM measurements WHERE topic = 'planta1/exterior/pt-104/presion' "
    "ORDER BY time DESC LIMIT 1",
    "franja de estados (events, ventana)": "SELECT time, value FROM ("
    "(SELECT $__timeFrom()::timestamptz AS time, value FROM events WHERE topic = 'x' "
    "AND events.time < $__timeFrom() ORDER BY events.time DESC LIMIT 1) "
    "UNION ALL (SELECT time, value FROM events WHERE topic = 'x' AND $__timeFilter(time))"
    ") AS estados ORDER BY time",
    "events del último día": "SELECT DISTINCT ON (topic) time, value FROM events "
    "WHERE topic LIKE '%/inspeccion' AND time > now() - interval '1 day' ORDER BY topic, time DESC",
    "tema con la palabra en una cadena": "SELECT time, value FROM events "
    "WHERE topic = 'measurements' LIMIT 5",
}


def autoprueba() -> int:
    errores = [f"debía fallar y pasa: {n}" for n, sql in DEBEN_FALLAR.items() if problema(sql) is None]
    errores += [f"debía pasar y falla: {n} ({m})" for n, sql in DEBEN_PASAR.items() if (m := problema(sql))]
    visual = {"panels": [{"title": "v", "targets": [{"table": "measurements", "rawQuery": False}]}]}
    if not fallos(visual, "visual"):
        errores.append("debía fallar y pasa: consulta del editor visual sobre measurements")
    if not fallos({"refresh": "5s", "panels": []}, "refresco"):
        errores.append("debía fallar y pasa: refresco de 5 s")
    for e in errores:
        print("✗", e)
    if errores:
        return 1
    print(
        f"✓ el control rechaza {len(DEBEN_FALLAR) + 2} formas de consulta cruda o sin acotar "
        f"y acepta {len(DEBEN_PASAR)} del panel"
    )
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
        resumen = f"series resumidas, el resto acotado y refresco ≥ {REFRESCO_MINIMO_S} s"
        print(f"✓ {len(rutas)} panel(es): {resumen}")
    return 1 if todos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
