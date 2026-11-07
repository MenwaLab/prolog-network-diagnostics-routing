"""Comprobaciones estáticas básicas para detectar construcciones peligrosas."""

from __future__ import annotations

import ast
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# El proyecto no necesita ejecutar comandos del sistema desde Python ni crear
# objetivos Prolog a partir de texto arbitrario.
IMPORTS_PYTHON_PROHIBIDOS = {"subprocess", "pickle", "pty"}
LLAMADAS_PYTHON_PROHIBIDAS = {"eval", "exec", "compile", "__import__"}
PREDICADOS_PROLOG_PROHIBIDOS = [
    r"\bshell\s*\(",
    r"\bprocess_create\s*\(",
    r"\bterm_to_atom\s*\(",
    r"\batom_to_term\s*\(",
]


def _quitar_comentarios_prolog(texto: str) -> str:
    """Elimina comentarios de línea para evitar falsos positivos simples."""
    return re.sub(r"%.*$", "", texto, flags=re.MULTILINE)


def test_python_no_importa_modulos_de_ejecucion_externa() -> None:
    for archivo in (RAIZ / "red_inteligente").glob("*.py"):
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    assert alias.name.split(".")[0] not in IMPORTS_PYTHON_PROHIBIDOS
            elif isinstance(nodo, ast.ImportFrom):
                assert (nodo.module or "").split(".")[0] not in IMPORTS_PYTHON_PROHIBIDOS
            elif isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
                assert nodo.func.id not in LLAMADAS_PYTHON_PROHIBIDAS
            elif isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
                assert not (isinstance(nodo.func.value, ast.Name)
                            and nodo.func.value.id == "os"
                            and nodo.func.attr == "system")


def test_prolog_no_usa_predicados_de_ejecucion_dinamica_peligrosos() -> None:
    for archivo in (RAIZ / "prolog").glob("*.pl"):
        codigo = _quitar_comentarios_prolog(archivo.read_text(encoding="utf-8"))
        for patron in PREDICADOS_PROLOG_PROHIBIDOS:
            assert not re.search(patron, codigo), f"{archivo.name}: aparece {patron}"


def test_archivos_prolog_declaran_utf8() -> None:
    for archivo in (RAIZ / "prolog").glob("*.pl"):
        primera_linea = archivo.read_text(encoding="utf-8").splitlines()[0]
        assert primera_linea.strip() == ":- encoding(utf8).", archivo.name
