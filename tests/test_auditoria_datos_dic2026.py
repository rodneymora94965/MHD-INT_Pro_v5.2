"""Auditoría de datos contra el NASA Exoplanet Archive (dic-2026), tanda 1."""
import database


def test_duplicados_quitados():
    assert "Luyten_b" not in database.PLANETAS        # era GJ_273b con otro nombre
    assert "EPIC_201912552b" not in database.PLANETAS  # era K2_18b con datos de otra estrella
    assert "Luyten" not in database.ESTRELLAS and "EPIC_201912552" not in database.ESTRELLAS


def test_no_confirmados_quedan_en_tier_c_con_motivo():
    presentes = [n for n in database.PLANETAS_NO_CONFIRMADOS if n in database.PLANETAS]
    assert presentes, "la base debería tener al menos un planeta no confirmado"
    for n in presentes:
        p = database.PLANETAS[n]
        assert p["fuente_orbital"] == "no_confirmado"
        assert database.calcular_tier(p) == "C"
        assert p["motivo_no_confirmado"]


def test_solo_los_no_confirmados_tienen_esa_marca():
    marcados = {n for n, p in database.PLANETAS.items() if p["fuente_orbital"] == "no_confirmado"}
    assert marcados == {n for n in database.PLANETAS_NO_CONFIRMADOS if n in database.PLANETAS}


def test_toda_estrella_usada_existe():
    for n, p in database.PLANETAS.items():
        assert p["estrella"] in database.ESTRELLAS, n


UA = 1.495978707e11


def test_tanda2_semiejes_iguales_a_la_nasa():
    for n, (_viejo, nasa) in database.SEMIEJES_CORREGIDOS_NASA.items():
        if n in database.PLANETAS:
            assert abs(database.PLANETAS[n]["a_inicial"] / UA / nasa - 1) < 1e-9, n
            assert database.PLANETAS[n]["fuente_a"].startswith("NASA Exoplanet Archive")


def test_tanda2_no_toca_otros_planetas():
    corregidos = {n for n in database.SEMIEJES_CORREGIDOS_NASA if n in database.PLANETAS}
    # tanda 8 (21-dic-2026): semieje recalculado con Kepler en los planetas de las estrellas corregidas
    corregidos |= {n for n in database.PERIODOS_TANDA8 if n in database.PLANETAS}
    assert {n for n, p in database.PLANETAS.items() if "fuente_a" in p} == corregidos


def test_tanda8_periodo_del_motor_igual_al_medido():
    """Tanda 8: con la masa corregida de la estrella, el semieje sale de Kepler y el período del motor
    es el medido."""
    import math
    for n, (p_dias, _m) in database.PERIODOS_TANDA8.items():
        if n not in database.PLANETAS:
            continue
        p = database.PLANETAS[n]
        m_est = database.ESTRELLAS[p["estrella"]]["masa"]
        periodo = 2 * math.pi * math.sqrt(p["a_inicial"] ** 3 / (6.67430e-11 * m_est)) / 86400.0
        assert abs(periodo / p_dias - 1) < 1e-9, n
