"""Escape según el momento magnético (Gunell et al. 2018), dic-2026.

VERIFICACIÓN: reproducir el artículo (Fig. A.1 leída en el PDF; tolerancia amplia porque los valores
se leen de una figura en escala logarítmica). CALIBRACIÓN: tasas de hoy citadas en el texto del artículo;
no es una predicción porque el modelo se construyó para reproducirlas.
"""
import pytest

from escape_viento_estelar import tasas_escape, radio_magnetopausa, angulo_solido_casquete, PLANETAS

M_TIERRA_HOY = 7.77e22
SIN_CAMPO = 1e18


def test_magnetopausa_de_la_tierra_y_casquete_como_el_texto():
    """Con 4 cm^-3 (código del autor) R_MP ~ 11 radios y Omega_pc = 0,63 sr, el valor del texto."""
    t = PLANETAS["Tierra"]
    r_mp = radio_magnetopausa(t["m_d0"])
    assert r_mp / t["r_planeta"] == pytest.approx(11.04, rel=0.01)
    assert angulo_solido_casquete(t["r_exo"], r_mp) == pytest.approx(0.63, abs=0.005)


@pytest.mark.parametrize("planeta,m_salto", [("Tierra", 4.3e20), ("Venus", 2.8e20), ("Marte", 8.5e19)])
def test_verificacion_salto_al_magnetizarse_fig_2a(planeta, m_salto):
    """El salto cae donde lo muestra la Fig. 2a (leído de la figura; tolerancia 25 %)."""
    assert not tasas_escape(planeta, m_salto * 0.75)["magnetizado"]
    assert tasas_escape(planeta, m_salto * 1.25)["magnetizado"]


def test_verificacion_primer_pico_de_la_tierra_fig_2a():
    import numpy as np
    kg = [tasas_escape("Tierra", float(m))["masa_kg_s"] for m in np.logspace(20, 21.5, 61)]
    assert max(kg) == pytest.approx(3.4, rel=0.1)


@pytest.mark.parametrize("planeta,recomb,kg_s", [
    ("Venus", "alta", 0.5), ("Tierra", "alta", 1.4), ("Marte", "baja", 0.7), ("Marte", "alta", 2.1)])
def test_calibracion_tasas_de_hoy_del_texto(planeta, recomb, kg_s):
    m = M_TIERRA_HOY if planeta == "Tierra" else SIN_CAMPO
    assert tasas_escape(planeta, m, recomb)["masa_kg_s"] == pytest.approx(kg_s, rel=0.15)


@pytest.mark.parametrize("m_dp,especie,valor", [
    (SIN_CAMPO, "H", 5.3e26),       # meseta sin campo, Fig. A.1 "H Earth-like"
    (1e28, "H", 2.8e26),            # campo muy fuerte
    (SIN_CAMPO, "O", 9e24),         # "O Earth-like" sin campo
    (M_TIERRA_HOY, "O", 3e25),      # Tierra de hoy
    (2.5e24, "O", 6.5e25),          # pico de las cúspides
    (1e28, "O", 9e24),
])
def test_verificacion_figura_A1_tierra(m_dp, especie, valor):
    r = tasas_escape("Tierra", m_dp)
    assert r["total_" + especie] == pytest.approx(valor, rel=0.35)


def test_conclusion_del_articulo_el_campo_no_protege():
    """Sin campo la Tierra perdería 'about the same as -- or even a little less' que hoy."""
    con = tasas_escape("Tierra", M_TIERRA_HOY)["masa_kg_s"]
    sin = tasas_escape("Tierra", SIN_CAMPO)["masa_kg_s"]
    assert sin <= con <= 1.5 * sin


def test_transicion_y_procesos_que_dependen_del_campo():
    sin = tasas_escape("Tierra", SIN_CAMPO)
    hoy = tasas_escape("Tierra", M_TIERRA_HOY)
    assert not sin["magnetizado"] and hoy["magnetizado"]
    assert sin["procesos"]["H"]["casquete_polar"] == 0 and hoy["procesos"]["H"]["casquete_polar"] > 0
    assert hoy["procesos"]["H"]["pickup"] < 1e-3 * sin["procesos"]["H"]["pickup"]   # la magnetosfera lo corta
    assert hoy["procesos"]["O"]["sputtering"] < sin["procesos"]["O"]["sputtering"]
    # a momento actual cada proceso escalado devuelve su referencia
    assert hoy["procesos"]["H"]["casquete_polar"] == pytest.approx(7.8e25, rel=1e-6)
    assert hoy["procesos"]["O"]["cuspide"] == pytest.approx(2e25, rel=1e-6)


def test_venus_y_marte_no_magnetizados_hoy():
    for p in ("Venus", "Marte"):
        r = tasas_escape(p, SIN_CAMPO)
        assert not r["magnetizado"] and r["omega_pc"] == 0


@pytest.mark.parametrize("planeta,especie,valor", [
    ("Venus", "H", 3.6e25), ("Venus", "O", 1.7e25), ("Marte", "H", 2.4e26)])
def test_verificacion_figura_A1_mesetas_sin_campo(planeta, especie, valor):
    assert tasas_escape(planeta, SIN_CAMPO)["total_" + especie] == pytest.approx(valor, rel=0.35)
