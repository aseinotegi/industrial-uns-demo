"""Zonas del equipo de la plataforma UNS: qué agente es dueño de cada ruta de los cuatro repositorios.

Tres usos:
  zonas.py                         hook PreToolUse: lee la llamada por stdin y bloquea (código 2) un
                                   Edit/Write de un agente fuera de su zona
  zonas.py dueno RUTA...           dice el dueño de cada ruta («repositorio/ruta»)
  zonas.py comprobar AGENTE [BASE] en el repositorio actual (o su worktree), lista los ficheros del diff
                                   BASE...HEAD (por defecto origin/main, renombrados por los dos lados) que no
                                   son de AGENTE; código 1 si hay alguno

Las rutas del mapa (zonas.json) empiezan por el nombre del repositorio. El repositorio de un fichero se deduce
de su `.git`: una carpeta (copia normal) o un fichero que apunta a `<repo>/.git/worktrees/<x>` (worktree); si
la carpeta tiene otro nombre, del remoto `origin`. Gana el patrón más específico: primero los que no llevan
`**`, después el que tenga más caracteres fijos.
Las rutas se resuelven con sus enlaces simbólicos (`~/plataforma/.claude` es un enlace a la demo).
El hook no ve lo que se escribe con Bash; por eso el revisor comprueba siempre el diff con `comprobar`.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
HERRAMIENTAS_DE_ESCRITURA = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def cargar(ruta=AQUI / "zonas.json"):
    with open(ruta, encoding="utf-8") as fichero:
        return json.load(fichero)


def _regex(patron):
    salida = []
    for parte in re.split(r"(\*\*/?|\*)", patron):
        if parte in ("**", "**/"):
            salida.append(".*")
        elif parte == "*":
            salida.append("[^/]*")
        else:
            salida.append(re.escape(parte))
    return re.compile("".join(salida) + r"\Z")


def _peso(patron):
    return (0 if "**" in patron else 1, len(patron.replace("*", "")))


def dueno(ruta, mapa):
    """Agente dueño de «repositorio/ruta», o None si nadie la tiene."""
    mejor, peso = None, None
    for agente, patrones in mapa["zonas"].items():
        for patron in patrones:
            if _regex(patron).match(ruta) and (peso is None or _peso(patron) > peso):
                mejor, peso = agente, _peso(patron)
    return mejor


def puede_escribir(agente, ruta, mapa):
    """El dueño, y además los agentes que `compartidos` añade a un patrón (p. ej. el maestro, la versión)."""
    if dueno(ruta, mapa) == agente:
        return True
    return any(
        agente in agentes and _regex(patron).match(ruta)
        for patron, agentes in mapa.get("compartidos", {}).items()
    )


def repositorio_de(ruta):
    """(nombre de la carpeta del repositorio, raíz del árbol de trabajo), o (None, None) fuera de uno."""
    actual = os.path.dirname(os.path.realpath(ruta))
    while True:
        marca = os.path.join(actual, ".git")
        if os.path.isdir(marca):
            return os.path.basename(actual), actual
        if os.path.isfile(marca):
            with open(marca, encoding="utf-8") as fichero:
                destino = fichero.read().strip().removeprefix("gitdir:").strip()
            partes = Path(destino.replace("\\", "/")).parts
            if "worktrees" in partes:
                i = len(partes) - 1 - partes[::-1].index("worktrees")
                if i >= 2 and partes[i - 1] == ".git":
                    return partes[i - 2], actual
            return None, actual
        padre = os.path.dirname(actual)
        if padre == actual:
            return None, None
        actual = padre


def _nombre_por_origen(raiz):
    """Nombre del repositorio según su remoto `origin` (para copias en carpetas con otro nombre), o None."""
    try:
        url = subprocess.run(
            ["git", "-C", raiz, "config", "--get", "remote.origin.url"],
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    nombre = url.rstrip("/").replace(":", "/").rsplit("/", 1)[-1]
    return nombre.removesuffix(".git") or None


def nombre_del_repositorio(ruta, mapa):
    """(nombre del repositorio del equipo, raíz) de la ruta, o (None, raíz) si no es de ninguno."""
    repo, raiz = repositorio_de(ruta)
    if raiz is not None and repo not in mapa["repos"]:
        repo = _nombre_por_origen(raiz)
    return (repo, raiz) if repo in mapa["repos"] else (None, raiz)


def ruta_del_equipo(ruta, mapa):
    """«repositorio/ruta» si la ruta está en uno de los repositorios del equipo, o None."""
    repo, raiz = nombre_del_repositorio(ruta, mapa)
    if repo is None:
        return None
    rel = os.path.relpath(os.path.realpath(ruta), raiz).replace(os.sep, "/")
    return f"{repo}/{rel}"


def decidir(llamada, mapa):
    """Motivo del bloqueo, o None si la llamada puede seguir."""
    agente = llamada.get("agent_type")
    if not agente or agente not in mapa["zonas"] or llamada.get("tool_name") not in HERRAMIENTAS_DE_ESCRITURA:
        return None
    entrada = llamada.get("tool_input") or {}
    ruta = entrada.get("file_path") or entrada.get("notebook_path")
    if not ruta:
        return None
    if not os.path.isabs(ruta):
        ruta = os.path.join(llamada.get("cwd") or os.getcwd(), ruta)
    completa = ruta_del_equipo(ruta, mapa)
    if completa is None:
        return None  # fuera de los repositorios del equipo (borradores): no es zona de nadie
    if puede_escribir(agente, completa, mapa):
        return None
    propietario = dueno(completa, mapa) or "nadie (falta en .claude/equipo/zonas.json)"
    return (
        f"{completa} es de {propietario}, no de {agente}. No lo escribas: pide el cambio al maestro "
        f"en tu resumen para que lo encargue a su dueño."
    )


def ficheros_del_diff(base, cwd=None):
    """Ficheros tocados entre BASE y HEAD, con los renombrados como origen y destino."""
    salida = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", f"{base}...HEAD"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [f for f in salida.split("\0") if f]


def fuera_de_zona(agente, ficheros, mapa):
    return [f for f in ficheros if not puede_escribir(agente, f, mapa)]


def _hook():
    try:
        llamada = json.load(sys.stdin)
    except ValueError:
        return 0  # sin llamada legible no se bloquea a ciegas
    try:
        motivo = decidir(llamada, cargar())
    except Exception as error:  # noqa: BLE001 — un fallo del control no puede dejar escribir a un agente sin comprobar
        if not llamada.get("agent_type"):
            return 0
        motivo = f"No se pudo comprobar la zona ({error!r}); avisa al maestro."
    if motivo:
        print(motivo, file=sys.stderr)
        return 2
    return 0


def main(argv):
    if not argv:
        return _hook()
    mapa = cargar()
    if argv[0] == "dueno":
        for ruta in argv[1:]:
            print(f"{ruta}\t{dueno(ruta, mapa) or 'SIN DUEÑO'}")
        return 0
    if argv[0] == "comprobar" and len(argv) in (2, 3):
        agente, base = argv[1], argv[2] if len(argv) == 3 else "origin/main"
        if agente not in mapa["zonas"]:
            print(f"Agente desconocido: {agente}", file=sys.stderr)
            return 2
        repo, _ = nombre_del_repositorio(os.path.join(os.getcwd(), "x"), mapa)
        if repo is None:
            print("Ejecútalo dentro de uno de los repositorios del equipo (o su worktree)", file=sys.stderr)
            return 2
        malos = fuera_de_zona(agente, [f"{repo}/{f}" for f in ficheros_del_diff(base)], mapa)
        for f in malos:
            print(f"{f}\t{dueno(f, mapa) or 'SIN DUEÑO'}")
        return 1 if malos else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
