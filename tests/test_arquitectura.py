"""Arquitectura: lo que importa y hace cada dominio de src/uns_demo, leído de los ficheros (sin importarlos).

Reglas, todas con una función que recibe la raíz del código (así la prueba negativa las ejecuta de verdad
sobre un árbol roto montado en `tmp_path`):

1. Un dominio solo usa `compartido` y los que se le permiten, y de ellos lo que exponen en su `__init__.py`.
2. Los imports son relativos (también `from .. import x`) y no pasan de `..`.
3. La E/S (MQTT, base de datos, S7, red, ficheros) solo en los adaptadores y en la deuda nombrada.
"""

import ast
import importlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] / "src" / "uns_demo"

# dominio -> dominios cuyo __init__.py puede usar (además de compartido)
PERMITIDOS = {
    "compartido": set(),
    "planta": set(),
    "mundo": {"planta"},
    "reglas": set(),
    "historico": set(),
    "arbol": set(),
    "robot": {"planta"},
}

LIBRERIAS_DE_ES = {"paho", "psycopg", "snap7", "socket", "urllib", "http", "requests", "httpx", "csv"}
LLAMADAS_DE_FICHEROS = {"open", "read_text", "write_text", "read_bytes", "write_bytes"}
ADAPTADORES = {"compartido/mqtt.py"}
# Mezclan lógica y E/S propia (servidor, cliente, base de datos o ficheros) en el mismo fichero. Es deuda
# conocida (plataforma#34 la deja nombrada): separarla cambia código y va en otro PR, con su issue.
# La prueba exige que cada una siga teniendo E/S: al limpiarla, se quita de aquí.
DEUDA = {
    "mundo/world.py",
    "mundo/sim.py",
    "robot/robot.py",
    "historico/historian.py",
    "arbol/tree.py",
    "planta/plant.py",
    "reglas/rules.py",
}


def _arbol(fichero: Path) -> ast.AST:
    return ast.parse(fichero.read_text(encoding="utf-8"))


def _imports(fichero: Path):
    """(nivel, módulo, nombres) de cada import, también los hechos dentro de funciones."""
    for nodo in ast.walk(_arbol(fichero)):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                yield 0, alias.name, ()
        elif isinstance(nodo, ast.ImportFrom):
            yield nodo.level, nodo.module or "", tuple(a.name for a in nodo.names)


def _ficheros(raiz: Path):
    return sorted(raiz.glob("*/*.py"))


def _relativa(fichero: Path) -> str:
    return f"{fichero.parent.name}/{fichero.name}"


def imports_prohibidos(raiz: Path, permitidos=PERMITIDOS) -> list[str]:
    fallos = []
    for fichero in _ficheros(raiz):
        dominio = fichero.parent.name
        for nivel, modulo, nombres in _imports(fichero):
            donde = _relativa(fichero)
            if nivel == 0:
                if modulo.split(".")[0] == raiz.name:
                    fallos.append(f"{donde}: import absoluto de {modulo}")
                continue
            if nivel == 1:
                continue
            if nivel > 2:
                fallos.append(f"{donde}: import relativo demasiado profundo")
                continue
            destinos = (
                [(modulo.partition(".")[0], modulo.partition(".")[2])]
                if modulo
                else [(n, "") for n in nombres]
            )
            for otro, resto in destinos:
                if otro == dominio or otro == "compartido":
                    continue
                if otro not in permitidos.get(dominio, set()):
                    fallos.append(f"{donde}: {dominio} no puede usar {otro}")
                elif resto:
                    fallos.append(f"{donde}: {otro} se usa por su __init__.py, no por {resto}")
    return fallos


def _usa_es(fichero: Path) -> list[str]:
    usos = [m for _, m, _ in _imports(fichero) if m.split(".")[0] in LIBRERIAS_DE_ES]
    for nodo in ast.walk(_arbol(fichero)):
        if isinstance(nodo, ast.Call):
            f = nodo.func
            nombre = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if nombre in LLAMADAS_DE_FICHEROS:
                usos.append(f"{nombre}()")
    return usos


def es_fuera_de_adaptadores(raiz: Path, adaptadores=ADAPTADORES, deuda=DEUDA) -> list[str]:
    fallos = []
    for fichero in _ficheros(raiz):
        donde = _relativa(fichero)
        if donde in adaptadores or donde in deuda:
            continue
        for uso in _usa_es(fichero):
            fallos.append(f"{donde}: E/S fuera de un adaptador ({uso})")
    return fallos


def deuda_obsoleta(raiz: Path, adaptadores=ADAPTADORES, deuda=DEUDA) -> list[str]:
    fallos = []
    for donde in sorted(adaptadores | deuda):
        if not (raiz / donde).exists():
            fallos.append(f"{donde}: ya no existe")
        elif donde in deuda and not _usa_es(raiz / donde):
            fallos.append(f"{donde}: ya no tiene E/S propia, quítalo de DEUDA")
    return fallos


def dominios_distintos(raiz: Path, permitidos=PERMITIDOS) -> list[str]:
    carpetas = {p.name for p in raiz.iterdir() if p.is_dir() and p.name != "__pycache__"}
    fallos = [f"dominio no declarado: {c}" for c in sorted(carpetas - set(permitidos))]
    fallos += [f"ficheros sueltos: {p.name}" for p in raiz.glob("*.py") if p.name != "__init__.py"]
    return fallos


# -- el código de verdad -------------------------------------------------------


def test_los_dominios_son_los_esperados():
    assert dominios_distintos(RAIZ) == []
    assert {p.name for p in RAIZ.iterdir() if p.is_dir() and p.name != "__pycache__"} == set(PERMITIDOS)


def test_un_dominio_solo_usa_el_init_de_los_que_le_tocan():
    assert imports_prohibidos(RAIZ) == []


def test_la_e_s_solo_esta_en_adaptadores_y_en_la_deuda_nombrada():
    assert es_fuera_de_adaptadores(RAIZ) == []


def test_la_deuda_nombrada_no_tiene_restos():
    assert deuda_obsoleta(RAIZ) == []


# -- pruebas negativas: un árbol roto, con una violación de cada regla ---------


def _montar(tmp_path: Path, ficheros: dict[str, str]) -> Path:
    raiz = tmp_path / "uns_demo"
    for ruta, texto in ficheros.items():
        destino = raiz / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
    return raiz


def test_detecta_cada_violacion_de_import(tmp_path):
    raiz = _montar(
        tmp_path,
        {
            "reglas/a.py": "from ..robot.robot import Robot\n",  # tripas de otro dominio
            "reglas/b.py": "from .. import robot\n",  # relativo sin módulo, dominio no permitido
            "reglas/c.py": "from ... import algo\n",  # demasiado profundo
            "reglas/d.py": "from uns_demo.compartido import uns\n",  # absoluto
            "reglas/e.py": "def f():\n    from ..robot import Robot\n",  # dentro de una función
            "robot/f.py": "from ..planta.plant import Plant\n",  # permitido, pero por dentro
            "robot/g.py": "from ..planta import Plant\nfrom ..compartido import uns\n",  # correcto
        },
    )
    fallos = imports_prohibidos(raiz)
    for esperado in (
        "reglas/a.py: reglas no puede usar robot",
        "reglas/b.py: reglas no puede usar robot",
        "reglas/c.py: import relativo demasiado profundo",
        "reglas/d.py: import absoluto de uns_demo.compartido",
        "reglas/e.py: reglas no puede usar robot",
        "robot/f.py: planta se usa por su __init__.py, no por plant",
    ):
        assert esperado in fallos, (esperado, fallos)
    assert not [f for f in fallos if f.startswith("robot/g.py")]


def test_detecta_la_e_s_fuera_de_los_adaptadores(tmp_path):
    raiz = _montar(
        tmp_path,
        {
            "reglas/a.py": "import paho.mqtt.client\n",
            "reglas/b.py": "import urllib.request\n",
            "reglas/c.py": "import httpx\n",
            "reglas/d.py": "import csv\n",
            "reglas/e.py": "def f(p):\n    return open(p).read()\n",
            "reglas/f.py": "def f(p):\n    return p.read_text()\n",
            "reglas/g.py": "def f(p):\n    p.write_text('x')\n",
            "reglas/limpio.py": "import json\n",
            "compartido/mqtt.py": "import paho.mqtt.client\n",
        },
    )
    fallos = es_fuera_de_adaptadores(raiz)
    for letra in "abcdefg":
        assert any(f.startswith(f"reglas/{letra}.py") for f in fallos), (letra, fallos)
    assert not [f for f in fallos if "limpio" in f or "mqtt.py" in f]


def test_detecta_dominios_y_ficheros_sueltos_y_deuda_que_sobra(tmp_path):
    raiz = _montar(tmp_path, {"inventado/x.py": "", "suelto.py": "", "arbol/tree.py": "import json\n"})
    assert "dominio no declarado: inventado" in dominios_distintos(raiz)
    assert "ficheros sueltos: suelto.py" in dominios_distintos(raiz)
    fallos = deuda_obsoleta(raiz, adaptadores=set(), deuda={"arbol/tree.py", "robot/robot.py"})
    assert "arbol/tree.py: ya no tiene E/S propia, quítalo de DEUDA" in fallos
    assert "robot/robot.py: ya no existe" in fallos


# -- todos los imports, también los perezosos, llegan a algo que existe ------------


def imports_que_no_resuelven(raiz: Path) -> list[str]:
    """Resuelve cada import relativo de cada fichero (también dentro de funciones) y mira que el módulo
    exista y que cada nombre importado sea un atributo o un submódulo suyo."""
    paquete = raiz.name
    fallos = []
    for fichero in sorted(raiz.rglob("*.py")):
        partes = fichero.relative_to(raiz.parent).with_suffix("").parts
        actual = list(partes[:-1]) if partes[-1] != "__init__" else list(partes[:-1])
        for nodo in ast.walk(_arbol(fichero)):
            if not isinstance(nodo, ast.ImportFrom) or nodo.level == 0:
                continue
            base = actual[: len(actual) - (nodo.level - 1)]
            destino = ".".join(base + ([nodo.module] if nodo.module else []))
            try:
                modulo = importlib.import_module(destino)
            except ImportError as error:
                fallos.append(f"{fichero.relative_to(raiz)}:{nodo.lineno}: no se importa {destino} ({error})")
                continue
            for alias in nodo.names:
                if not hasattr(modulo, alias.name):
                    try:
                        importlib.import_module(f"{destino}.{alias.name}")
                    except ImportError:
                        fallos.append(
                            f"{fichero.relative_to(raiz)}:{nodo.lineno}: {destino} no tiene {alias.name}"
                        )
    assert paquete
    return fallos


def test_todos_los_imports_relativos_resuelven():
    assert imports_que_no_resuelven(RAIZ) == []


def test_detecta_un_import_perezoso_roto(tmp_path, monkeypatch):
    raiz = tmp_path / "paquete_roto"
    for ruta, texto in {
        "__init__.py": "",
        "mundo/__init__.py": "",
        "mundo/w.py": "def main():\n    from .plant import load_plant\n    from . import nada\n",
    }.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    fallos = imports_que_no_resuelven(raiz)
    assert any("no se importa paquete_roto.mundo.plant" in f for f in fallos), fallos
    assert any("no tiene nada" in f for f in fallos), fallos
