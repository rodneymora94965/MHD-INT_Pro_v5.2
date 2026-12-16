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


def test_curva_escape_como_fig_2a():
    """La curva de la pantalla: Tierra hoy ~1,44 kg/s, primer pico ~3,4 y salto entre 3e20 y 6e20 A m^2."""
    import numpy as np
    from validacion import curva_escape
    c = curva_escape()
    m = np.array(c["momentos"])
    tierra = np.array(c["planetas"]["Tierra"])
    assert set(c["planetas"]) == {"Venus", "Tierra", "Marte"}
    assert np.interp(np.log10(7.77e22), np.log10(m), tierra) == pytest.approx(1.44, rel=0.05)
    zona = (m > 1e20) & (m < 3e21)
    assert tierra[zona].max() == pytest.approx(3.4, rel=0.1)
    salto = m[np.argmax(np.diff(tierra) > 0.5)]
    assert 3e20 < salto < 6e20
