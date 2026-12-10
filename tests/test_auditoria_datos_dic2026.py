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
