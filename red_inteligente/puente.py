"""
Este archivo es el puente entre Python y SWI-Prolog mediante Janus.

Ejecuta objetivos fijos, transfiere datos con bindings y adapta las respuestas a estructuras Python.
"""

from __future__ import annotations

import re
from pathlib import Path
from threading import RLock
from typing import Any

try:
    import janus_swi as janus
except ImportError:  # Permite ejecutar pruebas Python sin integración instalada.
    janus = None  # type: ignore[assignment]

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_PROLOG = RAIZ / "prolog" / "main.pl"
_PATRON_NOMBRE = re.compile(r"[a-z][a-z0-9_]{0,31}\Z")


class ErrorRed(RuntimeError):
    """Error inesperado al cargar o consultar el motor Prolog."""


def validar_nombre(valor: str, campo: str = "valor") -> str:
    """Valida el formato de un identificador antes de enviarlo a Prolog."""
    if not isinstance(valor, str) or not _PATRON_NOMBRE.fullmatch(valor):
        raise ValueError(
            f"{campo} inválido: use minúsculas, dígitos y '_' "
            "(de 1 a 32 caracteres; debe comenzar por una letra)"
        )
    return valor


class RedInteligente:
    """Fachada Python sobre la API pública definida en consultas.pl."""

    _archivo_cargado: Path | None = None
    _bloqueo_carga = RLock()

    def __init__(self, archivo: Path | str = ARCHIVO_PROLOG) -> None:
        if janus is None:
            raise RuntimeError(
                "No se encontró janus-swi. Instale SWI-Prolog y ejecute "
                "'python -m pip install -r requirements.txt'."
            )

        ruta = Path(archivo).expanduser().resolve()
        if not ruta.is_file():
            raise FileNotFoundError(f"No existe el punto de entrada Prolog: {ruta}")

        # Janus mantiene un motor Prolog en el proceso. 
        # Se carga una sola vez por ruta para no redefinir los módulos al crear varias fachadas.
        with self._bloqueo_carga:
            if self.__class__._archivo_cargado != ruta:
                try:
                    janus.consult(str(ruta))
                except janus.PrologError as exc:
                    raise ErrorRed(f"No se pudo cargar el programa Prolog: {exc}") from exc
                self.__class__._archivo_cargado = ruta

    def _consultar(self, objetivo: str, **entradas: Any) -> dict[str, Any]:
        """Ejecuta una consulta constante y devuelve sus bindings."""
        try:
            return janus.query_once(objetivo, entradas)

        except janus.PrologError as exc:
            # str(exc) proporciona el mensaje legible para el usuario
            detalle = str(exc)

            # repr(exc) proporciona la representación formal del término de error de Prolog, p ej:
            # error(existence_error(computadora,"pc99"),_)
            termino_error = repr(exc)

            # Los errores de dominio indican que un argumento no pertenece al conjunto de valores que admite la API Prolog.
            errores_de_entrada = (
                "existence_error(",
                "domain_error(",
                "type_error("
            )

            if any(error in termino_error for error in errores_de_entrada):
                raise ValueError(
                    "La entrada no pertenece al dominio permitido."
                ) from exc

            # Los demás errores sí se consideran errores del motor.
            raise ErrorRed(
                f"Error del motor Prolog: {detalle}"
            ) from exc
        

    def dispositivos(self) -> list[dict[str, Any]]:
        respuesta = self._consultar("api_dispositivos(L)")
        return [{"nombre": nombre, "tipo": tipo} for nombre, tipo in respuesta["L"]]

    def enlaces(self) -> list[dict[str, Any]]:
        respuesta = self._consultar("api_enlaces(L)")
        return [
            {"a": a, "b": b, "coste": coste, "estado": estado}
            for a, b, coste, estado in respuesta["L"]
        ]

    def catalogo_pruebas(self) -> dict[str, list[str]]:
        """Devuelve los valores permitidos para cada tipo de prueba."""
        respuesta = self._consultar("api_catalogo_pruebas(L)")
        return {prueba: list(valores) for prueba, valores in respuesta["L"]}

    def observaciones(self, host: str) -> list[dict[str, Any]]:
        """Devuelve las observaciones registradas para una computadora."""
        validar_nombre(host, "host")

        respuesta = self._consultar(
            "api_observaciones(H, L)",
            H=host,
        )

        return [
            {"prueba": prueba, "valor": valor}
            for prueba, valor in respuesta["L"]
    ]

    def capas_diagnostico(self) -> list[str]:
        """Devuelve las capas en las que se clasifican los diagnósticos."""
        respuesta = self._consultar("api_capas_diagnostico(L)")
        return list(respuesta["L"])

    def casos_ejemplo(self) -> list[str]:
        """Devuelve los nombres de los escenarios predefinidos en Prolog."""
        respuesta = self._consultar("api_casos_ejemplo(L)")
        return list(respuesta["L"])

    def cargar_caso(self, caso: str) -> None:
        """Carga un escenario predefinido después de validarlo en Prolog."""
        validar_nombre(caso, "caso")
        self._consultar("api_cargar_caso(C)", C=caso)

    @staticmethod
    def _convertir_diagnosticos(respuesta: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"falla": falla, "nivel": nivel, "evidencias": evidencias}
            for falla, nivel, evidencias in respuesta["L"]
        ]

    def diagnosticar(self, host: str) -> list[dict[str, Any]]:
        """Devuelve todos los diagnósticos deducidos para una computadora."""
        validar_nombre(host, "host")
        respuesta = self._consultar("api_diagnosticar(H, L)", H=host)
        return self._convertir_diagnosticos(respuesta)

    def diagnosticar_por_capa(self, host: str, capa: str) -> list[dict[str, Any]]:
        """Devuelve los diagnósticos de un host limitados a una capa."""
        validar_nombre(host, "host")
        validar_nombre(capa, "capa")
        respuesta = self._consultar(
            "api_diagnosticar_por_capa(H, C, L)", H=host, C=capa
        )
        return self._convertir_diagnosticos(respuesta)

    def mejor_ruta(self, origen: str, destino: str) -> dict[str, Any] | None:
        """Devuelve la ruta activa de menor coste, o None si no existe."""
        validar_nombre(origen, "origen")
        validar_nombre(destino, "destino")
        respuesta = self._consultar("api_mejor_ruta(O, D, C, K)", O=origen, D=destino)
        if respuesta.get("truth") is not True:
            return None
        return {"camino": respuesta["C"], "coste": respuesta["K"]}

    def todas_las_rutas(self, origen: str, destino: str) -> list[dict[str, Any]]:
        """Devuelve las rutas activas ordenadas por coste."""
        validar_nombre(origen, "origen")
        validar_nombre(destino, "destino")
        respuesta = self._consultar("api_todas_las_rutas(O, D, L)", O=origen, D=destino)
        return [
            {"coste": coste, "camino": camino}
            for coste, camino in respuesta["L"]
        ]

    def plan_contingencia(self, origen: str, destino: str) -> dict[str, Any] | None:
        """Compara la mejor ruta original con la ruta disponible."""
        validar_nombre(origen, "origen")
        validar_nombre(destino, "destino")
        respuesta = self._consultar("api_plan_contingencia(O, D, P)", O=origen, D=destino)
        if respuesta.get("truth") is not True:
            return None
        estado, base, coste_base, actual, coste_actual = respuesta["P"]
        return {
            "estado": estado,
            "camino_base": base,
            "coste_base": coste_base,
            "camino_actual": actual,
            "coste_actual": coste_actual,
        }

    def registrar_resultado(self, host: str, prueba: str, valor: str) -> None:
        """Registra o sustituye una observación simulada de una prueba."""
        validar_nombre(host, "host")
        validar_nombre(prueba, "prueba")
        validar_nombre(valor, "valor")
        self._consultar("api_registrar_resultado(H, P, V)", H=host, P=prueba, V=valor)

    def registrar_estado_enlace(self, a: str, b: str, estado: str) -> None:
        """Actualiza el estado de un enlace existente."""
        validar_nombre(a, "extremo_a")
        validar_nombre(b, "extremo_b")
        validar_nombre(estado, "estado")
        self._consultar("api_registrar_estado_enlace(A, B, E)", A=a, B=b, E=estado)

    def reiniciar(self) -> None:
        """Elimina los estados y las observaciones dinámicas de la sesión."""
        self._consultar("api_reiniciar")