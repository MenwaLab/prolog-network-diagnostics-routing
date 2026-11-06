"""Pruebas unitarias de la validación de identificadores en Python."""

import pytest

from red_inteligente.puente import validar_nombre


@pytest.mark.parametrize("valor", ["pc1", "r1", "dns1", "ping_gateway", "a" * 32])
def test_acepta_identificadores_validos(valor: str) -> None:
    assert validar_nombre(valor) == valor


@pytest.mark.parametrize(
    "valor",
    [
        "",
        "PC1",
        "1pc",
        "pc 1",
        "pc1\n",
        "a" * 33,
        "pc1); halt(",
        "x'; drop table--",
        "../etc/passwd",
        "ñandú",
        None,
        5,
        ["pc1"],
    ],
)
def test_rechaza_identificadores_invalidos(valor: object) -> None:
    with pytest.raises(ValueError):
        validar_nombre(valor)  # type: ignore[arg-type]