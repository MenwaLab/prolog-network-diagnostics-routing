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

def test_catalogo_contiene_los_once_escenarios(motor: RedInteligente) -> None:
    assert motor.casos_ejemplo() == [
        "sano",
        "dns",
        "dhcp",
        "mtu",
        "enlace_caido",
        "wifi",
        "tcp",
        "tls",
        "http_5xx",
        "ipv6_duplicada",
        "arp_spoofing",
    ]

def test_cargar_escenario_dns_desde_python(motor: RedInteligente) -> None:
    motor.cargar_caso("dns")
    resultados = motor.diagnosticar("pc1")
    assert [item["falla"] for item in resultados] == ["problema_dns"]

def test_cargar_escenario_sano_limpia_observaciones(motor: RedInteligente) -> None:
    motor.cargar_caso("dns")
    motor.cargar_caso("sano")
    assert motor.diagnosticar("pc1") == []

def test_enlace_caido_no_se_confunde_con_gateway_incorrecto(
    motor: RedInteligente,
) -> None:
    motor.cargar_caso("enlace_caido")
    fallas = {item["falla"] for item in motor.diagnosticar("pc1")}
    assert "interrupcion_hacia_gateway" in fallas
    assert "puerta_enlace_incorrecta" not in fallas

def test_cargar_escenario_desconocido_se_rechaza(motor: RedInteligente) -> None:
    with pytest.raises(ValueError):
        motor.cargar_caso("escenario_falso")

@pytest.mark.parametrize(
    ("caso", "fallas_esperadas"),
    [
        ("sano", set()),
        ("dns", {"problema_dns"}),
        ("dhcp", {"dhcp_fallido"}),
        ("mtu", {"mtu_camino_excedida"}),
        ("enlace_caido", {"interrupcion_hacia_gateway"}),
        ("wifi", {"senal_wifi_debil"}),
        ("tcp", {"handshake_tcp_filtrado", "firewall_bloquea_salida"}),
        ("tls", {"problema_handshake_tls"}),
        ("http_5xx", {"error_servidor_http"}),
        ("ipv6_duplicada", {"ipv6_duplicada"}),
        ("arp_spoofing", {"posible_arp_spoofing"}),
    ],
)
def test_los_once_escenarios_generan_los_diagnosticos_esperados(
    motor: RedInteligente, caso: str, fallas_esperadas: set[str]
) -> None:
    motor.cargar_caso(caso)
    resultados = motor.diagnosticar("pc1")
    fallas_obtenidas = {item["falla"] for item in resultados}
    assert fallas_obtenidas == fallas_esperadas

    def test_observaciones_diferentes_se_acumulan(motor):
        motor.registrar_resultado("pc1", "calidad_wifi", "regular")
        motor.registrar_resultado("pc1", "throughput", "variable")

        fallas = {
            item["falla"]
            for item in motor.diagnosticar("pc1")
        }

        assert "interferencia_wifi" in fallas


def test_nueva_observacion_reemplaza_la_anterior(motor):
    motor.registrar_resultado("pc1", "dad", "conflicto")
    assert "ipv6_duplicada" in {
        item["falla"] for item in motor.diagnosticar("pc1")
    }

    motor.registrar_resultado("pc1", "dad", "sin_conflicto")

    assert "ipv6_duplicada" not in {
        item["falla"] for item in motor.diagnosticar("pc1")
    }

def test_observaciones_devuelve_las_pruebas_registradas(motor):
    motor.registrar_resultado("pc1", "calidad_wifi", "regular")
    motor.registrar_resultado("pc1", "throughput", "variable")

    observaciones = motor.observaciones("pc1")

    assert observaciones == [
        {"prueba": "calidad_wifi", "valor": "regular"},
        {"prueba": "throughput", "valor": "variable"},
    ]