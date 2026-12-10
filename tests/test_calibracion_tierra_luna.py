"""Tierra-Luna: calibración comprobada, no predicción (dic-2026)."""
import pytest

from validacion import calibracion_tierra_luna


def _por_magnitud():
    return {f["magnitud"]: f for f in calibracion_tierra_luna()}


def test_alejamiento_de_la_luna_coincide_con_el_laser_lunar():
    f = _por_magnitud()["recesion_luna"]
    assert f["tipo"] == "calibracion"
    assert f["modelo"] == pytest.approx(3.82, rel=0.05)


def test_dia_por_mareas_coincide_y_lo_observado_queda_como_limite():
    d = _por_magnitud()
    assert d["lod_mareas"]["modelo"] == pytest.approx(2.3, rel=0.05)
    assert d["lod_observado"]["tipo"] == "limite"
    assert d["lod_observado"]["error_relativo_pct"] > 20   # el motor no modela el rebote posglacial
    assert d["lod_detalle"]["luna"] > 5 * d["lod_detalle"]["sol"] > 0


def test_no_se_cuentan_como_predicciones():
    assert all(f.get("tipo") != "prediccion" for f in calibracion_tierra_luna())
