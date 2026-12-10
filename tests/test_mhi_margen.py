"""Margen al umbral del escudo del MHI (dic-2026). Ver habitabilidad.py y docs/CAMBIOS.md:
el término escudo es un escalón en 5 R_p; los planetas con la magnetopausa cerca de ese valor
pueden cambiar ~40 puntos de MHI con un cambio de ~26 % en el radio."""
from engine import simular_planeta
from habitabilidad import calcular_mhi


def _mhi(nombre):
    return calcular_mhi(simular_planeta(nombre, t_max_gyr=5.0, dt_yr=50000.0, incluir_serie=True))


def test_tierra_lejos_del_umbral():
    m = _mhi("Tierra")
    assert m["r_mp_mediana"] > 6.3 and not m["cerca_umbral_escudo"]


def test_k2_18b_cerca_del_umbral():
    m = _mhi("K2_18b")
    assert m["escudo_mag_pct"] == 0.0 and m["cerca_umbral_escudo"]
    assert 3.9 <= m["r_mp_mediana"] < 5.0
