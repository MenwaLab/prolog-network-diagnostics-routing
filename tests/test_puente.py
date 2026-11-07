"""Pruebas de integración del puente Python-Janus-Prolog."""

from __future__ import annotations

import os

import pytest

# En CI Janus es obligatorio
if os.environ.get("CI", "").lower() == "true":
    import janus_swi  # noqa: F401
else:
    try:
        import janus_swi  # noqa: F401
    except ImportError:
        pytest.skip(
            "janus-swi no está instalado; se omiten pruebas de integración.",
            allow_module_level=True,
        )

from red_inteligente.puente import RedInteligente  # noqa: E402


@pytest.fixture(scope="module")
def motor() -> RedInteligente:
    return RedInteligente()


@pytest.fixture(autouse=True)
def red_limpia(motor: RedInteligente):
    """Aísla las pruebas: los hechos dinámicos viven en el motor Prolog."""
    motor.reiniciar()
    yield
    motor.reiniciar()


def test_lista_dispositivos(motor: RedInteligente) -> None:
    nombres = {dispositivo["nombre"] for dispositivo in motor.dispositivos()}
    assert nombres == {"pc1", "sw1", "r1", "r2", "r3", "dns1"}


def test_catalogo_pruebas_ampliado(motor: RedInteligente) -> None:
    catalogo = motor.catalogo_pruebas()
    assert catalogo["calidad_wifi"] == ["buena", "regular", "mala"]
    assert catalogo["estado_enlace_fisico"] == ["up", "down"]
    assert "handshake_tls" in catalogo
    assert "asignacion_ipv6" in catalogo


def test_capas_diagnostico(motor: RedInteligente) -> None:
    assert motor.capas_diagnostico() == [
        "fisica",
        "enlace",
        "red",
        "transporte",
        "aplicacion",
        "ipv6",
        "seguridad",
    ]


def test_mejor_ruta_en_red_sana(motor: RedInteligente) -> None:
    assert motor.mejor_ruta("r1", "dns1") == {
        "camino": ["r1", "r2", "dns1"],
        "coste": 5,
    }


def test_reencaminamiento_tras_caida(motor: RedInteligente) -> None:
    motor.registrar_estado_enlace("r1", "r2", "caido")
    assert motor.mejor_ruta("r1", "dns1") == {
        "camino": ["r1", "r3", "r2", "dns1"],
        "coste": 6,
    }


def test_sin_ruta_devuelve_none(motor: RedInteligente) -> None:
    motor.registrar_estado_enlace("r2", "dns1", "caido")
    assert motor.mejor_ruta("r1", "dns1") is None


def test_diagnostico_dns(motor: RedInteligente) -> None:
    motor.registrar_resultado("pc1", "ping_ip_externa", "correcto")
    motor.registrar_resultado("pc1", "consulta_dns", "fallido")
    assert motor.diagnosticar("pc1") == [
        {
            "falla": "problema_dns",
            "nivel": "confirmado",
            "evidencias": ["conectividad_ip_correcta", "resolucion_dns_fallida"],
        }
    ]


def test_diagnostico_wifi_filtrado_por_capa(motor: RedInteligente) -> None:
    motor.registrar_resultado("pc1", "calidad_wifi", "mala")
    motor.registrar_resultado("pc1", "perdida_paquetes", "alta")
    assert motor.diagnosticar_por_capa("pc1", "fisica") == [
        {
            "falla": "senal_wifi_debil",
            "nivel": "posible",
            "evidencias": ["calidad_wifi_mala", "perdida_paquetes_alta"],
        }
    ]


def test_plan_de_contingencia(motor: RedInteligente) -> None:
    motor.registrar_estado_enlace("r1", "r2", "caido")
    plan = motor.plan_contingencia("r1", "dns1")
    assert plan is not None
    assert plan["estado"] == "reencaminada"
    assert plan["coste_actual"] == 6


def test_entrada_inyectada_se_rechaza_en_python(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.mejor_ruta("pc1); halt(", "dns1")


def test_dispositivo_desconocido_se_rechaza_en_prolog(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.mejor_ruta("pc99", "dns1")


def test_registro_de_prueba_desconocida_se_rechaza(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.registrar_resultado("pc1", "prueba_falsa", "correcto")


def test_registro_de_valor_no_permitido_para_prueba(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.registrar_resultado("pc1", "consulta_dns", "buena")


def test_capa_desconocida_se_rechaza(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.diagnosticar_por_capa("pc1", "capa_falsa")