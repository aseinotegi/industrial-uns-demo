"""Zonas del equipo de agentes (.claude/equipo): cada fichero de los cuatro repositorios tiene un único dueño.

Director (10/12/2026): el mismo sistema de agentes que en gipuzkoa mugituz, con un dueño por fichero para
que no se pisen y un hook que impida a un agente escribir fuera de su zona.
"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / ".claude" / "equipo" / "zonas.py"

_spec = importlib.util.spec_from_file_location("zonas_equipo", SCRIPT)
zonas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(zonas)
MAPA = zonas.cargar()


def _repo(base, nombre):
    """Copia mínima de un repositorio del equipo: carpeta con `.git`."""
    raiz = base / nombre
    (raiz / ".git").mkdir(parents=True)
    return raiz


def _worktree(base, nombre_repo, carpeta):
    """Worktree: `.git` es un fichero que apunta a `<repo>/.git/worktrees/<x>`."""
    raiz = base / carpeta
    raiz.mkdir(parents=True)
    destino = base / nombre_repo / ".git" / "worktrees" / carpeta
    (raiz / ".git").write_text(f"gitdir: {destino}\n", encoding="utf-8")
    return raiz


def _llamada(agente, ruta, herramienta="Edit", cwd=None):
    datos = {"tool_name": herramienta, "tool_input": {"file_path": str(ruta)}}
    if agente:
        datos["agent_type"] = agente
    if cwd:
        datos["cwd"] = str(cwd)
    return datos


def test_todo_fichero_versionado_de_este_repositorio_tiene_dueno():
    ficheros = subprocess.run(
        ["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    assert len(ficheros) > 50
    sin_dueno = [f for f in ficheros if zonas.dueno(f"industrial-uns-demo/{f}", MAPA) is None]
    assert sin_dueno == [], "añadir estas rutas a .claude/equipo/zonas.json"


@pytest.mark.parametrize(
    ("ruta", "esperado"),
    [
        ("industrial-uns-demo/src/uns_demo/rules.py", "planta"),
        ("industrial-uns-demo/config/inspector.gemini.yaml", "vision"),
        ("industrial-uns-demo/config/mosquitto/acl", "operacion"),
        ("industrial-uns-demo/docker-compose.publico.yml", "operacion"),
        ("industrial-uns-demo/tests/test_equipo_zonas.py", "maestro"),
        ("industrial-uns-demo/docs/analisis/informe.md", "analista"),
        ("industrial-uns-demo/docs/calidad/README.md", "revisor"),
        ("industrial-uns-demo/docs/diseno/propuesta.md", "diseno"),
        ("industrial-uns-demo/docs/marketing/post.md", "marketing"),
        ("plant-console/web/src/App.tsx", "consola"),
        ("plant-console/.github/workflows/ci.yml", "operacion"),
        ("plant-console/Dockerfile", "operacion"),
        ("plant-console/CHANGELOG.md", "maestro"),
        ("poi-vision-inspector/src/poi_inspector/evaluate.py", "vision"),
        ("poi-vision-inspector/build/lib/poi_inspector/cli.py", "operacion"),
        ("plc-mqtt-gateway/src/plc_gateway/gateway.py", "planta"),
        ("plc-mqtt-gateway/docker/mosquitto.conf", "operacion"),
    ],
)
def test_gana_el_patron_mas_especifico(ruta, esperado):
    assert zonas.dueno(ruta, MAPA) == esperado


def test_un_asterisco_no_cruza_carpetas():
    assert zonas.dueno("industrial-uns-demo/config/sub/inspector.yaml", MAPA) != "vision"


def test_bloquea_fuera_de_zona_y_dice_el_dueno(tmp_path):
    repo = _repo(tmp_path, "plant-console")
    motivo = zonas.decidir(_llamada("planta", repo / "web" / "src" / "App.tsx"), MAPA)
    assert "consola" in motivo


def test_un_worktree_cuenta_como_su_repositorio(tmp_path):
    _repo(tmp_path, "plant-console")
    wt = _worktree(tmp_path / ".trabajo", "plant-console", "consola-tema")
    # el gitdir apunta a tmp/.trabajo/plant-console/.git/worktrees/...: el nombre del repositorio sale de ahí
    assert zonas.decidir(_llamada("consola", wt / "web" / "src" / "App.tsx"), MAPA) is None
    assert "consola" in zonas.decidir(_llamada("vision", wt / "web" / "src" / "App.tsx"), MAPA)


def test_fuera_de_los_repositorios_del_equipo_no_se_bloquea(tmp_path):
    ajeno = _repo(tmp_path, "otro-proyecto")
    assert zonas.decidir(_llamada("planta", ajeno / "x.py", "Write"), MAPA) is None
    assert zonas.decidir(_llamada("planta", tmp_path / "borrador.txt", "Write"), MAPA) is None


def test_escribir_en_git_no_se_permite(tmp_path):
    repo = _repo(tmp_path, "industrial-uns-demo")
    llamada = _llamada("planta", repo / ".git" / "hooks" / "pre-commit", "Write")
    assert zonas.decidir(llamada, MAPA) is not None


def test_la_sesion_principal_y_la_lectura_no_se_bloquean(tmp_path):
    repo = _repo(tmp_path, "industrial-uns-demo")
    assert zonas.decidir(_llamada(None, repo / "src" / "uns_demo" / "rules.py"), MAPA) is None
    assert zonas.decidir(_llamada("consola", repo / "src" / "uns_demo" / "rules.py", "Read"), MAPA) is None


def test_ruta_relativa_se_resuelve_desde_cwd(tmp_path):
    repo = _repo(tmp_path, "industrial-uns-demo")
    assert zonas.decidir(_llamada("revisor", "src/uns_demo/rules.py", "Write", cwd=repo), MAPA) is not None


def _hook(entrada):
    return subprocess.run([sys.executable, str(SCRIPT)], input=entrada, capture_output=True, text=True)


def test_el_proceso_devuelve_2_al_bloquear_y_0_con_entrada_ilegible():
    llamada = _llamada("consola", RAIZ / "src" / "uns_demo" / "rules.py", "Write")
    resultado = _hook(json.dumps(llamada))
    assert resultado.returncode == 2
    assert "planta" in resultado.stderr
    resultado = _hook("no es json")
    assert resultado.returncode == 0


def test_si_el_control_falla_bloquea_a_los_agentes_y_no_a_la_sesion_principal():
    rota = {"tool_name": "Write", "agent_type": "consola", "tool_input": {"file_path": 7}}
    resultado = _hook(json.dumps(rota))
    assert resultado.returncode == 2
    del rota["agent_type"]
    resultado = _hook(json.dumps(rota))
    assert resultado.returncode == 0


def test_un_renombrado_cuenta_por_el_origen(tmp_path):
    limpio = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    repo = tmp_path / "industrial-uns-demo"
    repo.mkdir()

    def git(*args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
            cwd=repo,
            check=True,
            capture_output=True,
        )

    with mock.patch.dict(os.environ, limpio, clear=True):
        git("init", "-q", "-b", "main")
        (repo / "src").mkdir()
        (repo / "src" / "rules.py").write_text("x = 1\n" * 20, encoding="utf-8")
        git("add", ".")
        git("commit", "-q", "-m", "base")
        git("switch", "-q", "-c", "vision/tema")
        (repo / "config").mkdir()
        git("mv", "src/rules.py", "config/inspector movido.yaml")
        git("commit", "-q", "-m", "mover")
        ficheros = ["industrial-uns-demo/" + f for f in zonas.ficheros_del_diff("main", cwd=repo)]
    assert "industrial-uns-demo/src/rules.py" in ficheros
    assert "industrial-uns-demo/config/inspector movido.yaml" in ficheros
    assert zonas.fuera_de_zona("vision", ficheros, MAPA) == ["industrial-uns-demo/src/rules.py"]


def test_una_copia_en_carpeta_con_otro_nombre_se_reconoce_por_su_origin(tmp_path):
    limpio = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    repo = tmp_path / "copia"
    repo.mkdir()
    with mock.patch.dict(os.environ, limpio, clear=True):
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(
            ["git", "remote", "add", "origin", "git@github.com:aseinotegi/plant-console.git"],
            cwd=repo,
            check=True,
        )
        assert zonas.decidir(_llamada("planta", repo / "web" / "src" / "App.tsx", "Write"), MAPA) is not None
        assert zonas.decidir(_llamada("consola", repo / "web" / "src" / "App.tsx", "Write"), MAPA) is None


@pytest.mark.skipif(sys.platform == "win32", reason="enlaces simbólicos sin permisos especiales")
def test_escribir_por_un_enlace_a_la_carpeta_claude_es_escribir_en_la_zona_del_maestro(tmp_path):
    # Regresión (revisión del PR #1): ~/plataforma/.claude es un enlace a la demo y el hook dejaba pasar a
    # cualquier agente por él, con lo que podía quitar los hooks o cambiarse de zona.
    repo = _repo(tmp_path, "industrial-uns-demo")
    (repo / ".claude").mkdir()
    plataforma = tmp_path / "plataforma"
    plataforma.mkdir()
    (plataforma / ".claude").symlink_to(repo / ".claude", target_is_directory=True)
    llamada = _llamada("planta", plataforma / ".claude" / "settings.json", "Write")
    assert "maestro" in zonas.decidir(llamada, MAPA)
    relativa = _llamada("planta", ".claude/agents/planta.md", "Edit", cwd=plataforma)
    assert zonas.decidir(relativa, MAPA) is not None
    assert zonas.decidir(_llamada("maestro", plataforma / ".claude" / "settings.json", "Write"), MAPA) is None


def test_el_maestro_sube_la_version_aunque_pyproject_sea_de_operacion(tmp_path):
    for repo in MAPA["repos"]:
        assert zonas.dueno(f"{repo}/pyproject.toml", MAPA) == "operacion"
        assert zonas.puede_escribir("maestro", f"{repo}/pyproject.toml", MAPA)
        assert not zonas.puede_escribir("planta", f"{repo}/pyproject.toml", MAPA)
    assert not zonas.puede_escribir("maestro", "plant-console/web/package.json", MAPA)
