"""Pruebas de la capa de presentación sin abrir una ventana gráfica.

Validan los datos y formatos usados por Tkinter. 
No necesitan DISPLAY/WSLg, pero CI instala python3-tk para comprobar que el módulo gráfico
está disponible en el entorno.
"""

from __future__ import annotations

import tkinter

from red_inteligente.vista_modelo import (
    MAUVE,
    PURPLE,
    formatear_evidencias,
    formatear_plan,
    nombre_legible,
    valores_para_prueba,
    etiquetas_para_casos,
    mensaje_sin_diagnosticos,
)

def test_paleta_visual_solicitada() -> None:
    assert PURPLE == "#800080"
    assert MAUVE == "#E0B0FF"

def test_tkinter_esta_disponible_sin_crear_ventana() -> None:
    # Importar tkinter no crea una ventana ni necesita servidor gráfico.
    assert tkinter.TclVersion >= 8.6

def test_modulo_interfaz_se_importa_sin_abrir_ventana() -> None:
    # La ventana solo se crea al ejecutar main(), nunca al importar el módulo.
    from red_inteligente import interfaz

    assert callable(interfaz.main)
    assert callable(interfaz.AplicacionRed)

def test_nombre_legible() -> None:
    assert nombre_legible("problema_certificado_tls") == "Problema certificado tls"

def test_valores_para_prueba_existente() -> None:
    catalogo = {"consulta_dns": ["correcto", "fallido", "lento"]}
    assert valores_para_prueba(catalogo, "consulta_dns") == [
        "correcto",
        "fallido",
        "lento",
    ]

def test_valores_para_prueba_desconocida() -> None:
    assert valores_para_prueba({}, "prueba_inexistente") == []

def test_formatear_evidencias():
    texto = formatear_evidencias(
        ["conectividad_ip_correcta", "resolucion_dns_fallida"]
    )

    assert "conectividad ip" in texto.lower()
    assert "consulta dns falló" in texto.lower()

def test_describir_observacion_ping_loopback_fallido():
    from red_inteligente.vista_modelo import describir_observacion

    texto = describir_observacion("ping_loopback", "fallido").lower()

    assert "loopback" in texto
    assert "pila tcp/ip" in texto
    assert "icmp" in texto

def test_formatear_evidencias_vacias() -> None:
    assert "No se registraron evidencias" in formatear_evidencias([])

def test_formatear_plan_reencaminado() -> None:
    plan = {
        "estado": "reencaminada",
        "camino_base": ["r1", "r2", "dns1"],
        "coste_base": 5,
        "camino_actual": ["r1", "r3", "r2", "dns1"],
        "coste_actual": 6,
    }
    texto = formatear_plan(plan)
    assert "ruta alternativa" in texto.lower()
    assert "r1 → r3 → r2 → dns1" in texto
    assert "Coste actual: 6" in texto

def test_formatear_plan_sin_ruta() -> None:
    plan = {
        "estado": "sin_ruta",
        "camino_base": ["r1", "r2", "dns1"],
        "coste_base": 5,
        "camino_actual": [],
        "coste_actual": 0,
    }
    texto = formatear_plan(plan)
    assert "no queda un camino disponible" in texto
    assert "Ruta actual: no disponible" in texto
    assert "Coste actual: 0" not in texto

def test_formatear_plan_none() -> None:
    assert "No existe una ruta" in formatear_plan(None)

def test_etiquetas_para_escenarios() -> None:
    casos = ["sano", "http_5xx", "ipv6_duplicada"]
    assert etiquetas_para_casos(casos) == {
        "Sano": "sano",
        "Http 5xx": "http_5xx",
        "Ipv6 duplicada": "ipv6_duplicada",
    }

def test_mensaje_sin_diagnosticos_no_asegura_que_toda_la_red_funcione():
    texto = mensaje_sin_diagnosticos().lower()

    assert "no se dedujeron fallas" in texto
    assert "no garantiza" in texto
    assert "todos los componentes de la red funcionen correctamente" in texto

    assert "la red funciona correctamente" not in texto