"""Sección de escape en la pantalla de Validación (Gunell et al. 2018), dic-2026.

Las tasas de hoy son CALIBRACIÓN; la Tierra sin campo y la posición del pico de las cúspides
VERIFICAN que reproducimos el artículo. Ninguna fila cuenta como predicción.
"""
import pytest

from validacion import calibracion_escape


def _por_caso():
    return {f["caso"]: f for f in calibracion_escape()}


def test_tasas_de_hoy_son_calibracion_y_coinciden():
    d = _por_caso()
    for caso in ("Venus_alta", "Tierra_alta", "Marte_baja", "Marte_alta"):
        assert d[caso]["tipo"] == "calibracion"
        assert abs(d[caso]["error_relativo_pct"]) < 15


def test_tierra_sin_campo_y_pico_de_cuspides_verifican_el_articulo():
    d = _por_caso()
    assert d["Tierra_sin_campo"]["tipo"] == "verificacion"
    assert d["Tierra_sin_campo"]["modelo"] == pytest.approx(1.14, rel=0.1)
    assert d["pico_cuspides"]["modelo"] == pytest.approx(2.5e24, rel=0.3)


def test_sin_campo_pierde_menos_que_hoy():
    d = _por_caso()
    assert d["Tierra_sin_campo"]["modelo"] < d["Tierra_alta"]["modelo"]


def test_ninguna_fila_es_prediccion():
    assert all(f["tipo"] != "prediccion" for f in calibracion_escape())
