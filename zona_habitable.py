"""zona_habitable.py -- ¿Está el planeta en la zona habitable de su estrella? (dic-2026)

Modelo: Kopparapu et al. 2014, ApJL 787, L29 (arXiv:1404.5292), Tabla 1. Límites de flujo estelar
efectivo (en unidades del flujo que recibe la Tierra):

    S_eff = S0 + a·T + b·T² + c·T³ + d·T⁴,   T = Teff − 5780 K   (válido 2600 ≤ Teff ≤ 7200 K)
    distancia del límite = (L / S_eff)^0,5  UA

- Zona CONSERVADORA: entre el efecto invernadero desbocado ("runaway greenhouse", depende de la masa
  del planeta: 0,1 / 1 / 5 M⊕) y el máximo efecto invernadero ("maximum greenhouse").
- Zona OPTIMISTA: entre "Venus reciente" y "Marte temprano" (límites empíricos).

INTEGRIDAD (por qué NO se usa la luminosidad del motor):
- El motor estima L con la relación masa-luminosidad (engine.estimar_L_estrella). Para la temperatura
  de la superficie eso basta, pero comparada con L medida se equivoca de −54 % a +154 % según la estrella,
  y la zona habitable depende de √L. Aquí se usan Teff y L MEDIDAS, con su referencia, tomadas del
  NASA Exoplanet Archive (tabla pscomppars, consulta del 10-dic-2026; copia en
  verificacion/zona_habitable/nasa_pscomppars_2026-12-10.csv). Estos datos NO entran a la simulación.
- El semieje del planeta es el de la base (el que usa la simulación). Si difiere más de un 5 % del valor
  de la NASA, se informa también la clasificación con el semieje de la NASA y se avisa.
- Entre 0,1 y 5 M⊕ el límite de invernadero desbocado se interpola en log10(masa) (elección nuestra; el
  artículo da solo las tres masas). Fuera de ese rango se usa el extremo y se avisa.
- Kopparapu es para planetas rocosos con agua y atmósfera de N2-CO2-H2O. En gigantes y subneptunos la
  posición se informa, pero "zona habitable" no significa superficie habitable.
"""
import math

import database

UA = 1.495978707e11
M_TIERRA = 5.972e24
TEFF_SOL_KOPPARAPU = 5780.0
TEFF_RANGO = (2600.0, 7200.0)
TOLERANCIA_SEMIEJE = 0.05
FUENTE_KOPPARAPU = "Kopparapu et al. 2014, ApJL 787, L29, Tabla 1 (arXiv:1404.5292)"
FUENTE_NASA = "NASA Exoplanet Archive, tabla pscomppars, consulta del 10-dic-2026"

# (S0, a, b, c, d) -- Kopparapu et al. 2014, Tabla 1
COEFICIENTES = {
    "venus_reciente": (1.776, 2.136e-4, 2.533e-8, -1.332e-11, -3.097e-15),
    "invernadero_desbocado_1": (1.107, 1.332e-4, 1.58e-8, -8.308e-12, -1.931e-15),
    "invernadero_desbocado_5": (1.188, 1.433e-4, 1.707e-8, -8.968e-12, -2.084e-15),
    "invernadero_desbocado_0.1": (0.99, 1.209e-4, 1.404e-8, -7.418e-12, -1.713e-15),
    "invernadero_maximo": (0.356, 6.171e-5, 1.698e-9, -3.198e-12, -5.575e-16),
    "marte_temprano": (0.32, 5.547e-5, 1.526e-9, -2.874e-12, -5.011e-16),
}

# Teff y L medidas por estrella (clave = la de database.ESTRELLAS). L en luminosidades solares.
ESTRELLAS_MEDIDAS = {
    "Sol": {"nasa": "Sol", "teff": 5772.0, "L": 1.0, "ref_teff": "IAU 2015 Resolución B3 (valor nominal)", "ref_L": "IAU 2015 Resolución B3 (valor nominal)"},
    "Próxima_Centauri": {"nasa": "Proxima Cen", "teff": 2900.0, "L": 0.00151001, "ref_teff": "Suárez Mascareño et al. 2025", "ref_L": "Suárez Mascareño et al. 2025"},
    "GJ_1132": {"nasa": "GJ 1132", "teff": 3229.0, "L": 0.00477002, "ref_teff": "Xue et al. 2024", "ref_L": "Xue et al. 2024"},
    "WASP_12": {"nasa": "WASP-12", "teff": 6265.0, "L": 3.95467, "ref_teff": "Leonardi et al. 2024", "ref_L": "Barstow et al. 2017"},
    "TRAPPIST_1": {"nasa": "TRAPPIST-1", "teff": 2566.0, "L": 0.000553006, "ref_teff": "Agol et al. 2021", "ref_L": "Agol et al. 2021"},
    "Kepler_442": {"nasa": "Kepler-442", "teff": 4402.0, "L": 0.11695, "ref_teff": "Torres et al. 2015", "ref_L": "Torres et al. 2015"},
    "Kepler_452": {"nasa": "Kepler-452", "teff": 5757.0, "L": 1.21473, "ref_teff": "Jenkins et al. 2015", "ref_L": "Q1-Q17 DR25 Supplemental KOI Table"},
    "GJ_581": {"nasa": "GJ 581", "teff": 3500.0, "L": 0.0123649, "ref_teff": "von Stauffenberg et al. 2024", "ref_L": "von Stauffenberg et al. 2024"},
    "HD_209458": {"nasa": "HD 209458", "teff": 6091.0, "L": 1.70161, "ref_teff": "Stassun et al. 2017", "ref_L": "Barstow et al. 2017"},
    "HD_189733": {"nasa": "HD 189733", "teff": 5052.0, "L": 0.345788, "ref_teff": "Stassun et al. 2017", "ref_L": "Barstow et al. 2017"},
    "Barnard": {"nasa": "Barnard's star", "teff": 3195.0, "L": 0.00355001, "ref_teff": "González Hernández et al. 2024", "ref_L": "González Hernández et al. 2024"},
    "GJ_273": {"nasa": "GJ 273", "teff": 3382.0, "L": 0.00879995, "ref_teff": "Astudillo-Defru et al. 2017", "ref_L": "Astudillo-Defru et al. 2017"},
    "Teegarden": {"nasa": "Teegarden's Star", "teff": 3034.0, "L": 0.000722005, "ref_teff": "Dreizler et al. 2024", "ref_L": "Dreizler et al. 2024"},
    "Luyten": {"nasa": "GJ 273", "teff": 3382.0, "L": 0.00879995, "ref_teff": "Astudillo-Defru et al. 2017", "ref_L": "Astudillo-Defru et al. 2017"},
    "Wolf_1061": {"nasa": "Wolf 1061", "teff": 3342.0, "L": 0.0102, "ref_teff": "Astudillo-Defru et al. 2017", "ref_L": "Astudillo-Defru et al. 2017"},
    "Gliese_667": {"nasa": "GJ 667 C", "teff": 3350.0, "L": 0.0137088, "ref_teff": "Anglada-Escude et al. 2013", "ref_L": "Anglada-Escude et al. 2013"},
    "Gliese_832": {"nasa": "GJ 832", "teff": 3472.0, "L": 0.0260016, "ref_teff": "Xiao et al. 2023", "ref_L": "Wittenmyer et al. 2014"},
    "Kepler_186": {"nasa": "Kepler-186", "teff": 3755.0, "L": 0.0549541, "ref_teff": "Torres et al. 2015", "ref_L": "Torres et al. 2015"},
    "Kepler_62": {"nasa": "Kepler-62", "teff": 4925.0, "L": 0.209894, "ref_teff": "Borucki et al. 2013", "ref_L": "Borucki et al. 2013"},
    "Kepler_69": {"nasa": "Kepler-69", "teff": 5638.0, "L": 0.799834, "ref_teff": "Barclay et al. 2013", "ref_L": "Barclay et al. 2013"},
    "Kepler_22": {"nasa": "Kepler-22", "teff": 5596.0, "L": 0.645298, "ref_teff": "Bonomo et al. 2023", "ref_L": "Q1-Q17 DR25 Supplemental KOI Table"},
    "Kepler_1649": {"nasa": "Kepler-1649", "teff": 3240.0, "L": 0.00516, "ref_teff": "Vanderburg et al. 2020", "ref_L": "Vanderburg et al. 2020"},
    "TOI_700": {"nasa": "TOI-700", "teff": 3459.0, "L": 0.0233002, "ref_teff": "Gilbert et al. 2023", "ref_L": "Kokori et al. 2023"},
    "Tau_Ceti": {"nasa": "tau Cet", "teff": 5310.0, "L": 0.495005, "ref_teff": "Sousa et al. 2008", "ref_L": "Sousa et al. 2008"},
    "GJ_180": {"nasa": "GJ 180", "teff": 3371.0, "L": 0.0129999, "ref_teff": "Tuomi et al. 2014", "ref_L": "Tuomi et al. 2014"},
    "GJ_422": {"nasa": "GJ 422", "teff": 3323.0, "L": 0.0109999, "ref_teff": "Tuomi et al. 2014", "ref_L": "Tuomi et al. 2014"},
    "K2_18": {"nasa": "K2-18", "teff": 3457.0, "L": 0.0253, "ref_teff": "Sarkis et al. 2018", "ref_L": "Benneke et al. 2019"},
    "HD_40307": {"nasa": "HD 40307", "teff": 4956.0, "L": 0.229615, "ref_teff": "Tuomi et al. 2013", "ref_L": "Tuomi et al. 2013"},
    "GJ_1214": {"nasa": "GJ 1214", "teff": 3101.0, "L": 0.00389996, "ref_teff": "Mahajan et al. 2024", "ref_L": "Mahajan et al. 2024"},
    "55_Cancri": {"nasa": "55 Cnc", "teff": 5172.0, "L": 0.635404, "ref_teff": "Bourrier et al. 2018", "ref_L": "Knapp et al. 2020"},
    "WASP_17": {"nasa": "WASP-17", "teff": 6550.0, "L": 4.0994, "ref_teff": "Stassun et al. 2017", "ref_L": "Panek et al. 2023"},
    "WASP_39": {"nasa": "WASP-39", "teff": 5485.0, "L": 0.744869, "ref_teff": "Mancini et al. 2018", "ref_L": "Panek et al. 2023"},
    "CoRoT_7": {"nasa": "CoRoT-7", "teff": 5275.0, "L": 0.513594, "ref_teff": "Stassun et al. 2017", "ref_L": "Haywood et al. 2014"},
    "EPIC_201912552": {"nasa": "K2-18", "teff": 3457.0, "L": 0.0253, "ref_teff": "Sarkis et al. 2018", "ref_L": "Benneke et al. 2019"},
    "K2_3": {"nasa": "K2-3", "teff": 3844.0, "L": 0.0587003, "ref_teff": "Diamond-Lowe et al. 2022", "ref_L": "Diamond-Lowe et al. 2022"},
    "HD_219134": {"nasa": "HD 219134", "teff": 4798.0, "L": 0.271, "ref_teff": "Bétrisey et al. 2026", "ref_L": "Bétrisey et al. 2026"},
    "GJ_3293": {"nasa": "GJ 3293", "teff": 3466.0, "L": 0.0219999, "ref_teff": "Astudillo-Defru et al. 2017", "ref_L": "Astudillo-Defru et al. 2017"},
}
# HD_85512 no tiene datos: HD 85512 y su planeta ya no están en el archivo de la NASA (10-dic-2026).

# Planeta en el archivo de la NASA: nombre, semieje (UA) e insolación publicada (S⊕), para comparar.
PLANETAS_NASA = {
    "Proxima_b": {"nasa": "Proxima Cen b", "a_ua": 0.04848, "insol": 0.641},
    "GJ_1132b": {"nasa": "GJ 1132 b", "a_ua": 0.0157, "insol": 19.3},
    "WASP_12b": {"nasa": "WASP-12 b", "a_ua": 0.0234, "insol": 8220.58},
    "TRAPPIST_1e": {"nasa": "TRAPPIST-1 e", "a_ua": 0.02925, "insol": 0.646},
    "Kepler_442b": {"nasa": "Kepler-442 b", "a_ua": 0.409, "insol": 0.66},
    "Kepler_452b": {"nasa": "Kepler-452 b", "a_ua": 1.046, "insol": 1.1},
    "GJ_581c": {"nasa": "GJ 581 c", "a_ua": 0.0718, "insol": 2.3985},
    "HD_209458b": {"nasa": "HD 209458 b", "a_ua": 0.04707, "insol": 587.098},
    "HD_189733b": {"nasa": "HD 189733 b", "a_ua": 0.03126, "insol": 356},
    "Barnard_b": {"nasa": "Barnard b", "a_ua": 0.0229, "insol": 6.76},
    "GJ_273b": {"nasa": "GJ 273 b", "a_ua": 0.091101, "insol": 1.06},
    "Teegarden_b": {"nasa": "Teegarden's Star b", "a_ua": 0.0259, "insol": 1.08},
    "Teegarden_c": {"nasa": "Teegarden's Star c", "a_ua": 0.0455, "insol": 0.35},
    "Luyten_b": {"nasa": "GJ 273 b", "a_ua": 0.091101, "insol": 1.06},
    "Wolf_1061c": {"nasa": "Wolf 1061 c", "a_ua": 0.089, "insol": 1.3},
    "Gliese_667Cc": {"nasa": "GJ 667 C c", "a_ua": 0.125, "insol": 0.8774},
    "Kepler_186f": {"nasa": "Kepler-186 f", "a_ua": 0.432, "insol": 0.3},
    "Kepler_62f": {"nasa": "Kepler-62 f", "a_ua": 0.718, "insol": 0.5},
    "Kepler_69c": {"nasa": "Kepler-69 c", "a_ua": 0.64, "insol": 2.687},
    "Kepler_22b": {"nasa": "Kepler-22 b", "a_ua": 0.812, "insol": 1.013},
    "Kepler_1649c": {"nasa": "Kepler-1649 c", "a_ua": 0.0649, "insol": 0.75},
    "TOI_700d": {"nasa": "TOI-700 d", "a_ua": 0.1642, "insol": 0.85},
    "GJ_180_b": {"nasa": "GJ 180 b", "a_ua": 0.092, "insol": 1.5359},
    "GJ_422_b": {"nasa": "GJ 422 b", "a_ua": 0.111, "insol": 0.8928},
    "K2_18b": {"nasa": "K2-18 b", "a_ua": 0.1429, "insol": 1.005},
    "K2_18c": {"nasa": "K2-18 c", "a_ua": 0.06, "insol": 7.0278},
    "HD_40307g": {"nasa": "HD 40307 g", "a_ua": 0.6, "insol": 0.6378},
    "GJ_1214b": {"nasa": "GJ 1214 b", "a_ua": 0.01505, "insol": 17.2},
    "55_Cancri_e": {"nasa": "55 Cnc e", "a_ua": 0.01544, "insol": 2657.83},
    "WASP_17b": {"nasa": "WASP-17 b", "a_ua": 0.0515, "insol": 1292.19},
    "WASP_39b": {"nasa": "WASP-39 b", "a_ua": 0.04828, "insol": 316.269},
    "CoRoT_7b": {"nasa": "CoRoT-7 b", "a_ua": 0.017016, "insol": 1773.8},
    "EPIC_201912552b": {"nasa": "K2-18 b", "a_ua": 0.1429, "insol": 1.005},
    "K2_3d": {"nasa": "K2-3 d", "a_ua": 0.2014, "insol": 1.44},
    "HD_219134b": {"nasa": "HD 219134 b", "a_ua": 0.03754, "insol": 176.2},
    "GJ_3293b": {"nasa": "GJ 3293 b", "a_ua": 0.14339, "insol": 1.07},
}

# Hallazgos de calidad de datos (10-dic-2026). NO se corrige la base aquí: cambia simulaciones publicadas.
AVISOS_DATOS = {
    "Barnard_b": "planeta_distinto",      # la base describe el candidato de 2018 (~233 d), refutado; el Barnard b de la NASA (2024) es otro
    "Luyten_b": "duplicado",              # la estrella de Luyten es GJ 273: mismo planeta que GJ_273b
    "EPIC_201912552b": "duplicado",       # EPIC 201912552 b es K2-18 b, con semieje y estrella distintos en la base
    "Gliese_832c": "no_listado",          # no figura en el archivo de la NASA
    "Tau_Ceti_e": "no_listado",
    "HD_85512b": "no_listado",            # ni el planeta ni la estrella figuran ya en el archivo
}

TIPOS_NO_ROCOSOS = {"Gigante gaseoso", "Gigante de hielo", "Hot Jupiter", "SubNeptuno"}


def s_eff(limite: str, teff: float) -> float:
    """Flujo estelar efectivo del límite (en S⊕) para una estrella de temperatura teff (Kopparapu 2014)."""
    s0, a, b, c, d = COEFICIENTES[limite]
    T = teff - TEFF_SOL_KOPPARAPU
    return s0 + a * T + b * T ** 2 + c * T ** 3 + d * T ** 4


def s_eff_desbocado(teff: float, masa_tierras: float) -> tuple:
    """Límite de invernadero desbocado para la masa del planeta. Interpola en log10(M) entre 0,1, 1 y 5 M⊕.
    Devuelve (S_eff, masa_fuera_de_rango)."""
    fuera = not (0.1 <= masa_tierras <= 5.0)
    m = min(max(masa_tierras, 0.1), 5.0)
    if m <= 1.0:
        m0, m1, k0, k1 = 0.1, 1.0, "invernadero_desbocado_0.1", "invernadero_desbocado_1"
    else:
        m0, m1, k0, k1 = 1.0, 5.0, "invernadero_desbocado_1", "invernadero_desbocado_5"
    f = (math.log10(m) - math.log10(m0)) / (math.log10(m1) - math.log10(m0))
    return s_eff(k0, teff) + f * (s_eff(k1, teff) - s_eff(k0, teff)), fuera


def limites(teff: float, L: float, masa_tierras: float = 1.0) -> dict:
    """Bordes de la zona habitable en flujo (S⊕) y en distancia (UA)."""
    s_runaway, masa_fuera = s_eff_desbocado(teff, masa_tierras)
    s = {
        "optimista_interno": s_eff("venus_reciente", teff),
        "conservador_interno": s_runaway,
        "conservador_externo": s_eff("invernadero_maximo", teff),
        "optimista_externo": s_eff("marte_temprano", teff),
    }
    return {"S": s, "UA": {k: math.sqrt(L / v) for k, v in s.items()}, "masa_fuera_de_rango": masa_fuera,
            "teff_fuera_de_rango": not (TEFF_RANGO[0] <= teff <= TEFF_RANGO[1])}


def clasificar_flujo(S: float, lim: dict) -> str:
    """'conservadora', 'optimista', 'caliente' o 'fria' según el flujo que recibe el planeta."""
    s = lim["S"]
    if s["conservador_externo"] <= S <= s["conservador_interno"]:
        return "conservadora"
    if s["optimista_externo"] <= S <= s["optimista_interno"]:
        return "optimista"
    return "caliente" if S > s["optimista_interno"] else "fria"


def zona_habitable_planeta(nombre: str):
    """Zona habitable del planeta de la base. None si la estrella no tiene Teff/L medidas."""
    p = database.PLANETAS[nombre]
    est = ESTRELLAS_MEDIDAS.get(p["estrella"])
    if est is None:
        return None
    masa = p["M"] / M_TIERRA
    lim = limites(est["teff"], est["L"], masa)
    a_base = p["a_inicial"] / UA
    S_base = est["L"] / a_base ** 2
    r = {
        "nombre": nombre, "estrella": est, "masa_tierras": masa, "limites": lim,
        "a_base_ua": a_base, "S_base": S_base, "clase": clasificar_flujo(S_base, lim),
        "rocoso": p.get("tipo_planeta") not in TIPOS_NO_ROCOSOS,
        "aviso_datos": AVISOS_DATOS.get(nombre), "nasa": PLANETAS_NASA.get(nombre),
        "difiere_semieje": False, "clase_nasa": None, "S_nasa": None,
    }
    n = r["nasa"]
    if n:
        r["S_nasa"] = est["L"] / n["a_ua"] ** 2
        r["dif_semieje"] = a_base / n["a_ua"] - 1.0
        r["difiere_semieje"] = abs(r["dif_semieje"]) > TOLERANCIA_SEMIEJE
        r["clase_nasa"] = clasificar_flujo(r["S_nasa"], lim)
    return r


def tabla_zona_habitable() -> list:
    """Una fila por planeta de la base (los que tienen datos de su estrella)."""
    return [r for r in (zona_habitable_planeta(n) for n in database.PLANETAS) if r is not None]
