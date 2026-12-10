#!/usr/bin/env python3
"""Revisa la composición que Docker Compose resuelve de verdad (`docker compose config`).

Dos controles, cada uno con su fallo explícito:

* todo servicio (perfiles incluidos) de la demo local y de la pública tiene tope de memoria,
  de CPU y de procesos, para que un contenedor desbocado no se coma la Raspberry;
* la composición pública no publica ningún puerto en el host: a la consola y a Grafana solo
  se llega por el túnel.

Además, la suma de topes de la demo local no pasa de 4 GiB ni de 2 núcleos (sin contar `tree`,
que solo corre a demanda).

Uso: python3 .github/scripts/comprobar-compose.py   (desde la raíz del repositorio, con Docker)
Sale con 1 y la lista de fallos si algo no se cumple.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
LOCAL = ["docker-compose.yml"]
PUBLICA = ["docker-compose.yml", "docker-compose.publico.yml"]
MAX_MEMORIA = 4 * 1024**3
MAX_CPUS = 2.0
A_DEMANDA = {"tree"}

# La composición pública exige estas variables (`:?`); para revisarla basta con un valor de
# relleno. Solo los nombres van aquí: el relleno se pone a todas por igual.
EXIGIDAS = (
    "TUNNEL_TOKEN",
    "GRAFANA_URL",
    "GRAFANA_ADMIN_PASSWORD",
    "GEMINI_API_KEY",
    *(
        f"MQTT_PASSWORD_{s}"
        for s in (
            "PLC_GATEWAY",
            "ROBOT",
            "INSPECTOR",
            "RULES",
            "HISTORIAN",
            "SIMULADOR",
            "CONSOLE",
            "TREE",
            "EXPLORER",
        )
    ),
)
RELLENO = dict.fromkeys(EXIGIDAS, "comprobacion")


def resolver(ficheros: list[str]) -> dict:
    orden = ["docker", "compose", "--project-directory", str(RAIZ)]
    for f in ficheros:
        orden += ["-f", str(RAIZ / f)]
    orden += ["--profile", "*", "config", "--format", "json"]
    # Sin el .env del desarrollador: se revisa lo que está en Git.
    entorno = {k: v for k, v in os.environ.items() if not k.startswith(("COMPOSE_", "MQTT_PASSWORD_"))}
    entorno.update(RELLENO)
    entorno["COMPOSE_DISABLE_ENV_FILE"] = "1"
    salida = subprocess.run(orden, capture_output=True, text=True, env=entorno, cwd=RAIZ)
    if salida.returncode != 0:
        sys.exit(f"docker compose config falló para {' + '.join(ficheros)}:\n{salida.stderr}")
    return json.loads(salida.stdout)


def topes(servicio: dict) -> tuple[float | None, float | None, int | None]:
    """Memoria (bytes), CPU (núcleos) y procesos, venga de la forma corta o de deploy.resources."""
    limites = ((servicio.get("deploy") or {}).get("resources") or {}).get("limits") or {}
    memoria = servicio.get("mem_limit") or limites.get("memory")
    cpus = servicio.get("cpus") or limites.get("cpus")
    pids = servicio.get("pids_limit") or limites.get("pids")
    return (
        float(memoria) if memoria else None,
        float(cpus) if cpus else None,
        int(pids) if pids and int(pids) > 0 else None,
    )


def revisar(nombre: str, config: dict, *, sin_puertos: bool, presupuesto: bool) -> list[str]:
    fallos = []
    memoria_total = cpus_total = 0.0
    for servicio, definicion in sorted(config["services"].items()):
        memoria, cpus, pids = topes(definicion)
        for valor, que in ((memoria, "memoria"), (cpus, "CPU"), (pids, "procesos")):
            if valor is None:
                fallos.append(f"{nombre}: {servicio} sin tope de {que}")
        if servicio not in A_DEMANDA:
            memoria_total += memoria or 0
            cpus_total += cpus or 0
        if sin_puertos and definicion.get("ports"):
            publicados = ", ".join(
                f"{p.get('host_ip') or '0.0.0.0'}:{p.get('published')}->{p.get('target')}"
                for p in definicion["ports"]
            )
            fallos.append(f"{nombre}: {servicio} publica puertos en el host ({publicados})")
    if presupuesto:
        if memoria_total > MAX_MEMORIA:
            fallos.append(f"{nombre}: la suma de memoria es {memoria_total / 1024**2:.0f} MiB (> 4096)")
        if cpus_total > MAX_CPUS + 1e-9:
            fallos.append(f"{nombre}: la suma de CPU es {cpus_total:.2f} núcleos (> {MAX_CPUS})")
    print(
        f"{nombre}: {len(config['services'])} servicios, {memoria_total / 1024**2:.0f} MiB y "
        f"{cpus_total:.2f} núcleos en total (sin {', '.join(sorted(A_DEMANDA))})"
    )
    return fallos


def main() -> int:
    fallos = revisar("local", resolver(LOCAL), sin_puertos=False, presupuesto=True)
    fallos += revisar("pública", resolver(PUBLICA), sin_puertos=True, presupuesto=False)
    for fallo in fallos:
        print(f"✗ {fallo}", file=sys.stderr)
    if not fallos:
        print("✓ todos los servicios con topes; la composición pública no publica puertos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
