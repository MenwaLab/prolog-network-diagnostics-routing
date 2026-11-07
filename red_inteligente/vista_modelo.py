"""Funciones y constantes de presentación independientes de Tkinter.

Al no crear ventanas ni importar Tkinter, sus funciones pueden probarse
automáticamente (incluso en entornos sin servidor gráfico).
"""

from __future__ import annotations

from typing import Any

# Paleta para la interfaz.
PURPLE = "#800080"
MAUVE = "#E0B0FF"  

# Colores auxiliares para mantener contraste y separar las superficies
BACKGROUND = MAUVE
SURFACE = "#F9F0FF"
SURFACE_ALT = "#F1DFFF"
TEXT = "#29152F"
MUTED_TEXT = "#62476B"
BORDER = "#C99CDE"
WHITE = "#FFFFFF"
SUCCESS = "#246B45"
WARNING = "#8A5200"
ERROR = "#9B2525"

def nombre_legible(valor: str) -> str:
    """Convierte un identificador Prolog en una etiqueta para la interfaz."""
    return valor.replace("_", " ").capitalize()

def valores_para_prueba(catalogo: dict[str, list[str]], prueba: str) -> list[str]:
    """Devuelve los valores permitidos de una prueba, o una lista vacía."""
    return list(catalogo.get(prueba, []))

def formatear_evidencias(evidencias: list[str]) -> str:
    """Presenta las evidencias de una conclusión en líneas separadas."""
    if not evidencias:
        return "No se registraron evidencias para esta conclusión."
    return "\n".join(f"• {nombre_legible(evidencia)}" for evidencia in evidencias)

def formatear_plan(plan: dict[str, Any] | None) -> str:
    """Genera el texto del plan de contingencia devuelto por Prolog."""
    if plan is None:
        return (
            "No existe una ruta en la topología original entre los dispositivos "
            "seleccionados."
        )

    estados = {
        "sin_afectacion": "Sin afectación: la ruta original continúa disponible.",
        "reencaminada": "Reencaminada: se encontró una ruta alternativa.",
        "sin_ruta": "Sin ruta: no queda un camino disponible.",
    }
    estado = plan["estado"]
    descripcion = estados.get(estado, nombre_legible(estado))

    camino_base = " → ".join(plan["camino_base"])
    lineas = [
        descripcion,
        "",
        f"Ruta original: {camino_base}",
        f"Coste original: {plan['coste_base']}",
    ]

    if estado == "sin_ruta":
        lineas.extend(["", "Ruta actual: no disponible."])
    else:
        camino_actual = " → ".join(plan["camino_actual"])
        lineas.extend(
            [
                "",
                f"Ruta actual: {camino_actual}",
                f"Coste actual: {plan['coste_actual']}",
            ]
        )
    return "\n".join(lineas)

def etiquetas_para_casos(casos: list[str]) -> dict[str, str]:
    """Mapea las etiquetas visibles de escenarios a sus átomos Prolog."""
    return {nombre_legible(caso): caso for caso in casos}