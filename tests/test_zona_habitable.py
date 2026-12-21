"""Zona habitable (Kopparapu et al. 2014) con Teff y L medidas (dic-2026)."""
import csv
import math
import os

import pytest

import database
from zona_habitable import (ESTRELLAS_MEDIDAS, PLANETAS_NASA, limites, s_eff,
                            zona_habitable_planeta, tabla_zona_habitable)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_NASA = os.path.join(RAIZ, "verificacion", "zona_habitable", "nasa_pscomppars_2026-12-10.csv")


def test_sol_coincide_con_lo_publicado():
    """Kopparapu 2014 (1 M⊕, Teff 5780 K): conservadora 0,95-1,67 UA; Venus reciente 0,75; Marte temprano 1,77."""
    ua = limites(5780.0, 1.0, 1.0)["UA"]
    assert ua["conservador_interno"] == pytest.approx(0.95, abs=0.005)
    assert ua["conservador_externo"] == pytest.approx(1.67, abs=0.01)
    assert ua["optimista_interno"] == pytest.approx(0.75, abs=0.005)
    assert ua["optimista_externo"] == pytest.approx(1.77, abs=0.005)


def test_dependencia_con_la_masa_segun_el_resumen():
    """Resumen del artículo: el borde interno baja ~10 % de flujo a 0,1 M⊕ y sube ~7 % a 5 M⊕."""
    s1 = limites(5780.0, 1.0, 1.0)["S"]["conservador_interno"]
    s01 = limites(5780.0, 1.0, 0.1)["S"]["conservador_interno"]
    s5 = limites(5780.0, 1.0, 5.0)["S"]["conservador_interno"]
    assert s01 / s1 == pytest.approx(0.90, abs=0.01)
    assert s5 / s1 == pytest.approx(1.07, abs=0.01)
    mitad = limites(5780.0, 1.0, math.sqrt(5.0))["S"]["conservador_interno"]
    assert s1 < mitad < s5
    assert limites(5780.0, 1.0, 8.0)["masa_fuera_de_rango"]


def test_coeficientes_en_t_igual_cero_son_s0():
    assert s_eff("invernadero_maximo", 5780.0) == 0.356
    assert s_eff("marte_temprano", 5780.0) == 0.32


def test_tablas_coinciden_con_la_copia_del_archivo_nasa():
    filas = {r["pl_name"]: r for r in csv.DictReader(open(CSV_NASA, encoding="utf-8"))}
    for clave, p in PLANETAS_NASA.items():
        f = filas[p["nasa"]]
        assert p["a_ua"] == pytest.approx(float(f["pl_orbsmax"]), rel=1e-4), clave
        assert p["insol"] == pytest.approx(float(f["pl_insol"]), rel=1e-4), clave
        est = ESTRELLAS_MEDIDAS[database.PLANETAS[clave]["estrella"]]
        assert est["teff"] == float(f["st_teff"]), clave
        assert est["L"] == pytest.approx(10 ** float(f["st_lum"]), rel=1e-4), clave


def test_todas_las_estrellas_de_la_base_tienen_datos_salvo_hd85512():
    sin_datos = set(database.ESTRELLAS) - set(ESTRELLAS_MEDIDAS)
    assert sin_datos == {"HD_85512"}
    assert zona_habitable_planeta("HD_85512b") is None


def test_casos_de_control():
    assert zona_habitable_planeta("Tierra")["clase"] == "conservadora"
    assert zona_habitable_planeta("Venus")["clase"] == "caliente"
    assert zona_habitable_planeta("Marte")["clase"] == "conservadora"
    assert zona_habitable_planeta("Jupiter")["clase"] == "fria"
    for n in ("Proxima_b", "TRAPPIST_1e", "TOI_700d", "Kepler_442b"):
        assert zona_habitable_planeta(n)["clase"] == "conservadora", n


def test_avisa_cuando_el_semieje_de_la_base_difiere_de_la_nasa():
    r = zona_habitable_planeta("GJ_1214b")              # tanda 8: 0,014 -> 0,01505 UA, ya coincide con la NASA
    assert not r["difiere_semieje"] and r["clase"] == r["clase_nasa"] == "caliente"
    r = zona_habitable_planeta("HD_40307g")             # corregido en la tanda 2 (0,22 -> 0,60 UA)
    assert not r["difiere_semieje"] and r["clase"] == "conservadora"
    assert not zona_habitable_planeta("Proxima_b")["difiere_semieje"]
    assert zona_habitable_planeta("Barnard_b")["no_confirmado"]
    assert zona_habitable_planeta("Barnard_b")["nasa"] is None   # el Barnard b de la NASA es otro planeta


def test_flujo_con_semieje_nasa_concuerda_con_la_insolacion_publicada():
    """Chequeo cruzado: L/a² con datos de la NASA contra pl_insol. La tabla compuesta mezcla
    referencias, así que no todas coinciden; la mayoría debe quedar dentro del 10 %."""
    filas = [r for r in tabla_zona_habitable() if r["nasa"]]
    dentro = [r for r in filas if abs(r["S_nasa"] / r["nasa"]["insol"] - 1) <= 0.10]
    assert len(dentro) / len(filas) >= 0.75


def test_tablas_solo_tienen_planetas_de_la_base():
    assert set(PLANETAS_NASA) <= set(database.PLANETAS)
