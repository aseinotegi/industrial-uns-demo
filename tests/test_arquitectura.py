"""Arquitectura: lo que importa cada dominio de src/uns_demo, leído de los ficheros (sin importarlos).

Un dominio solo usa `compartido` y lo que otro expone en su `__init__.py`; ningún dominio entra en
las tripas de otro. Los módulos con E/S propia (red, MQTT, base de datos) están nombrados aquí: no se
añaden más sin decirlo.
"""

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] / "src" / "uns_demo"

# dominio -> dominios cuyo __init__.py puede usar
PERMITIDOS = {
    "compartido": set(),
    "planta": set(),
    "mundo": set(),
    "reglas": set(),
    "historico": set(),
    "arbol": set(),
    "robot": {"planta"},
}

# Librerías de E/S: solo en ficheros con el nombre de lo que adaptan o en la lista de deuda de abajo.
LIBRERIAS_DE_ES = {"paho", "psycopg", "snap7", "socket", "urllib", "http", "requests"}
ADAPTADORES = {"mqtt.py"}
# Mezclan lógica y servidor/cliente en el mismo fichero; separarlos es trabajo aparte.
CON_ES_PROPIA = {
    "mundo/world.py",
    "mundo/sim.py",
    "robot/robot.py",
    "historico/historian.py",
    "arbol/tree.py",
}


def _imports(fichero: Path):
    """(nivel, módulo, nombres) de cada import del fichero, también los hechos dentro de funciones."""
    for nodo in ast.walk(ast.parse(fichero.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                yield 0, alias.name, ()
        elif isinstance(nodo, ast.ImportFrom):
            yield nodo.level, nodo.module or "", tuple(a.name for a in nodo.names)


def _ficheros():
    return sorted(RAIZ.glob("*/*.py"))


def test_los_dominios_son_los_esperados():
    carpetas = {p.name for p in RAIZ.iterdir() if p.is_dir() and p.name != "__pycache__"}
    assert carpetas == set(PERMITIDOS)
    assert {p.name for p in RAIZ.glob("*.py")} == {"__init__.py"}


def test_un_dominio_no_entra_en_las_tripas_de_otro():
    for fichero in _ficheros():
        dominio = fichero.parent.name
        for nivel, modulo, nombres in _imports(fichero):
            if nivel == 0:
                assert not modulo.startswith("uns_demo"), f"{fichero}: usa imports relativos"
                continue
            if nivel == 1:  # el mismo dominio
                continue
            assert nivel == 2, f"{fichero}: import relativo demasiado profundo"
            if modulo:  # from ..otro[.fichero] import x
                otro, _, resto = modulo.partition(".")
            else:  # from .. import otro
                otro, resto = nombres[0], ""
            if otro == dominio:
                continue
            if otro == "compartido":
                continue
            assert otro in PERMITIDOS[dominio], f"{fichero}: {dominio} no puede usar {otro}"
            assert not resto, f"{fichero}: {otro} se usa por su __init__.py, no por {resto}"


def test_compartido_y_la_logica_pura_no_importan_librerias_de_es():
    for fichero in _ficheros():
        relativa = f"{fichero.parent.name}/{fichero.name}"
        if fichero.name in ADAPTADORES or relativa in CON_ES_PROPIA:
            continue
        for _, modulo, _ in _imports(fichero):
            assert modulo.split(".")[0] not in LIBRERIAS_DE_ES, f"{relativa} importa {modulo}"


def test_la_lista_de_modulos_con_es_propia_no_tiene_restos():
    for relativa in CON_ES_PROPIA:
        assert (RAIZ / relativa).exists(), relativa


def test_la_prueba_ve_un_import_prohibido(tmp_path):
    ejemplo = tmp_path / "x.py"
    ejemplo.write_text("from ..robot.robot import Robot\nimport paho.mqtt.client\n", encoding="utf-8")
    assert [(n, m) for n, m, _ in _imports(ejemplo)] == [(2, "robot.robot"), (0, "paho.mqtt.client")]
