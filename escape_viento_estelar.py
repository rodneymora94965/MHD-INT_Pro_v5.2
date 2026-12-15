"""escape_viento_estelar.py -- Escape de iones y átomos según el momento magnético del planeta (dic-2026).

Modelo: Gunell et al. 2018, "Why an intrinsic magnetic field does not protect a planet against
atmospheric escape", A&A 614, L3 (doi:10.1051/0004-6361/201832934), Apéndice A y Tabla A.1.
Ecuaciones y tabla leídas del PDF publicado el 10-dic-2026.

Siete procesos para hidrógeno y oxígeno: Jeans (A.6), recombinación disociativa (solo O en Marte),
pérdida a través del campo (A.7), arrastre de iones o pickup (A.10), sputtering (A.12, solo O),
casquete polar (A.13) y cúspides (A.14). La magnetopausa sale de A.1 y el casquete polar de A.5.

INTEGRIDAD (léase antes de usar):
- El artículo define cada función "consistent with observationally estimated rates" y escala los Q0 de
  pickup para reproducir las tasas observadas. Comparar con las pérdidas de hoy de Venus, la Tierra y
  Marte es CALIBRACIÓN, no predicción.
- Vale para condiciones medias del Sol de hoy y para planetas como Venus, la Tierra y Marte. Usarlo con
  otras estrellas, épocas o planetas es una extrapolación ilustrativa.
- Conclusión del artículo: el campo cambia CÓMO se pierde la atmósfera, no necesariamente CUÁNTO.

INTERPRETACIONES NUESTRAS (el artículo no las detalla; están aisladas para poder cambiarlas):
- r_c: se traza en el plano x-z, desde la magnetopausa subsolar hacia el planeta, la línea del campo
  de Voigt de A.2 (dipolo + campo uniforme (2 f0 - 1) B_dp(R_MP, 0) + IMF Bz hacia el sur), y r_c es
  la mayor distancia de esa línea a la recta planeta-Sol.
- r_g (sputtering): radio de giro de un ion O+ de 1 keV en el campo junto a la exobase: dipolo del
  planeta en el ecuador más el IMF. Sin campo propio queda el IMF; con campo fuerte r_g se achica y el
  sputtering cae, como describe el artículo. (Probamos antes con el campo en la magnetopausa: daba para
  la Tierra de hoy 4e24 s^-1, que contradice al artículo, donde el campo lo impide.)
- El sputtering auroral, 8e23 s^-1 (r_exo / r_exo,Tierra)^2, se usa como piso (el artículo lo llama
  "a lower limit").
- Omega_pc de la Tierra de hoy se calcula con la misma A.5 (0,675 sr con los datos de la tabla; el
  texto dice 0,63 sr) para que a momento actual cada proceso dé su Q0.

DIFERENCIA ABIERTA CON EL ARTÍCULO (revisada en el PDF el 15-dic-2026):
- Con A.1 tal como está impresa, R_MP = r_IMB (el salto al magnetizarse) cae en 1,15e20 (Venus),
  1,22e20 (Tierra) y 1,6e19 A m^2 (Marte). En la Fig. 2a el salto aparece cerca de 2,7e20, 4,3e20 y
  8,5e19. Como Omega_pc es máximo justo en el salto, nuestro primer pico sale más alto (Tierra ~5,2
  kg/s contra ~3,4 en la figura); si el salto estuviera donde lo pone la figura daría ~3,3 kg/s.
  Ecuaciones y Tabla A.1 coinciden con el texto; se consultó al autor. Mientras tanto la app no
  muestra la curva completa, solo lo que coincide (tasas de hoy, Tierra sin campo, pico de cúspides).
"""
import math

MU0 = 4e-7 * math.pi
KB = 1.380649e-23
G = 6.67430e-11
E_CARGA = 1.602176634e-19
M_P = 1.67262192e-27
M_H = 1.6735575e-27
M_O = 2.6566962e-26
F0 = 1.16                     # factor de forma de la magnetopausa (Voigt 1995)
E_SPUTTER_J = 1000 * E_CARGA  # iones O+ de 1 keV (Luhmann y Kozyra 1991)
Q_SP_AURORAL_TIERRA = 8e23    # s^-1, Shematovich et al. 2006
Q_MAX_CU = {"H": 5e25, "O": 2e26}   # s^-1, saturación de las cúspides en la Tierra (Barakat et al. 1987)

# Tabla A.1 (radios en m, densidades en m^-3, campos en T, tasas en s^-1)
PLANETAS = {
    "Venus": {"r_planeta": 6051.8e3, "M": 4.867e24, "n_sw": 1.2e7, "v_sw": 4e5, "Bz": -12e-9,
              "r_exo": 6271.8e3, "r_IMB": 6666.8e3, "m_d0": 7e18,
              "n_exo": {"H": 1.3e9, "O": 7.5e10}, "T_exo": {"H": 1020.0, "O": 6400.0},
              "Q0_pu": {"H": 1.3e25, "O": 1.2e25}, "Q0_cf": {"H": 1.4e25, "O": 5.2e24},
              "Q0_dr": {"baja": 0.0, "alta": 0.0}, "Q0_sp": 6e24},
    "Tierra": {"r_planeta": 6371e3, "M": 5.972e24, "n_sw": 6.0e6, "v_sw": 4e5, "Bz": -10e-9,
               "r_exo": 6871e3, "r_IMB": 7647e3, "m_d0": 7.77e22,
               "n_exo": {"H": 8.5e10, "O": 4e10}, "T_exo": {"H": 900.0, "O": 4100.0},
               "Q0_pu": {"H": 5.3e26, "O": 7.9e22}, "Q0_cf": {"H": 7.7e25, "O": 3e24},
               "Q0_dr": {"baja": 0.0, "alta": 0.0}, "Q0_sp": 6e24},
    "Marte": {"r_planeta": 3389.5e3, "M": 6.417e23, "n_sw": 2.6e6, "v_sw": 4e5, "Bz": -7e-9,
              "r_exo": 3609.5e3, "r_IMB": 4489.5e3, "m_d0": 2e18,
              "n_exo": {"H": 2.5e10, "O": 5.7e12}, "T_exo": {"H": 350.0, "O": 300.0},
              "Q0_pu": {"H": 2.3e25, "O": 2.6e32}, "Q0_cf": {"H": 2.0e24, "O": 2.0e24},
              "Q0_dr": {"baja": 5e24, "alta": 5.9e25}, "Q0_sp": 4.5e23},
}
# Referencias de la Tierra de hoy para los procesos que se escalan (A.13, A.14)
Q0_PC = {"H": 7.8e25, "O": 8e24}
Q0_CU = {"H": 5e24, "O": 2e25}
# Los "<7e18" y "<2e18" de la tabla son cotas superiores: Venus y Marte no están magnetizados.


def radio_magnetopausa(m_dp, n_sw, v_sw, f0=F0):
    """A.1: distancia de la magnetopausa subsolar (m)."""
    if m_dp <= 0:
        return 0.0
    return (MU0 * f0 ** 2 * m_dp ** 2 / (8 * math.pi ** 2 * n_sw * M_P * v_sw ** 2)) ** (1 / 6)


def angulo_solido_casquete(r_exo, r_mp, r_imb):
    """A.5: ángulo sólido de los dos casquetes polares (sr); 0 si el planeta no está magnetizado."""
    if r_mp < r_imb or r_mp <= r_exo:
        return 0.0
    return 4 * math.pi * (1 - math.sqrt(1 - r_exo / r_mp))


def _campo_voigt(x, z, m_dp, r_mp, bz_imf, f0=F0):
    """A.2 en el plano x-z (x hacia el Sol, z hacia el norte magnético). Devuelve (Bx, Bz) en T.
    Dipolo con campo hacia +z en el ecuador; el uniforme refuerza esa dirección; IMF Bz < 0 = sur."""
    r2 = x * x + z * z
    r = math.sqrt(r2)
    k = MU0 * m_dp / (4 * math.pi)
    bx = -3 * k * x * z / r ** 5
    bzd = -k * (3 * z * z - r2) / r ** 5
    b_eq_mp = k / r_mp ** 3
    return bx, bzd + (2 * f0 - 1) * b_eq_mp + bz_imf


def radio_cuspide(m_dp, r_mp, bz_imf, r_exo, paso_rel=1e-3):
    """r_c (interpretación nuestra): mayor distancia a la recta planeta-Sol de la línea de campo de Voigt
    que pasa por la magnetopausa subsolar, trazada hacia el planeta hasta la exobase."""
    x, z = r_mp * (1 - 1e-9), 0.0
    z_max = 0.0
    ds = paso_rel * r_mp
    for _ in range(200000):
        bx, bz = _campo_voigt(x, z, m_dp, r_mp, bz_imf)
        b = math.hypot(bx, bz)
        if b == 0:
            break
        # seguir la línea hacia el norte (z creciente) y hacia el planeta
        sx, sz = bx / b, bz / b
        if sz < 0:
            sx, sz = -sx, -sz
        x, z = x + sx * ds, z + sz * ds
        z_max = max(z_max, z)
        if math.hypot(x, z) <= r_exo or x <= 0:
            break
    return z_max


def _altura_escala(p, especie, m):
    return KB * p["T_exo"][especie] * p["r_exo"] ** 2 / (G * p["M"] * m)


def _jeans(p, especie, m):
    """A.6 (Öpik 1963)."""
    T = p["T_exo"][especie]
    lam = G * p["M"] * m / (p["r_exo"] * KB * T)
    return 4 * math.pi * p["r_exo"] ** 2 * math.sqrt(KB * T / (2 * math.pi * m)) * p["n_exo"][especie] \
        * (1 + lam) * math.exp(-lam)


def _pickup(p, especie, h, r_b):
    """A.10."""
    def g(r):
        return 2 * h ** 3 + 2 * h ** 2 * r + h * r ** 2
    return p["Q0_pu"][especie] * g(r_b) / g(p["r_exo"]) * math.exp((p["r_exo"] - r_b) / h)


def _sputtering(p, h, r_g, r_exo_tierra):
    """A.12 con el piso auroral (Shematovich et al. 2006) escalado por la exobase."""
    r0 = p["r_exo"]
    frac = 1 - (2 * h ** 2 + 2 * h * (r0 + r_g) + (r0 + r_g) ** 2) / (2 * h ** 2 + 2 * h * r0 + r0 ** 2) \
        * math.exp(-r_g / h)
    return max(p["Q0_sp"] * frac, Q_SP_AURORAL_TIERRA * (r0 / r_exo_tierra) ** 2)


def _referencia_tierra():
    t = PLANETAS["Tierra"]
    r_mp = radio_magnetopausa(t["m_d0"], t["n_sw"], t["v_sw"])
    return {"omega_pc": angulo_solido_casquete(t["r_exo"], r_mp, t["r_IMB"]),
            "r_c": radio_cuspide(t["m_d0"], r_mp, t["Bz"], t["r_exo"]), "r_exo": t["r_exo"]}


_REF_TIERRA = None


def tasas_escape(planeta, m_dp, recomb="alta"):
    """Tasas de escape (s^-1) por proceso y especie de un planeta 'como Venus, la Tierra o Marte'
    con momento magnético m_dp (A m^2). Devuelve un dict con las tasas, los totales y la masa (kg/s)."""
    global _REF_TIERRA
    if _REF_TIERRA is None:
        _REF_TIERRA = _referencia_tierra()
    ref = _REF_TIERRA
    p = PLANETAS[planeta]
    r_mp = radio_magnetopausa(m_dp, p["n_sw"], p["v_sw"])
    magnetizado = r_mp >= p["r_IMB"]
    r_b = r_mp if magnetizado else p["r_IMB"]
    omega = angulo_solido_casquete(p["r_exo"], r_mp, p["r_IMB"])
    omega_hoy = ref["omega_pc"] if planeta == "Tierra" else 0.0
    escala_area = (omega / ref["omega_pc"]) * (p["r_exo"] / ref["r_exo"]) ** 2
    r_c = radio_cuspide(m_dp, r_mp, p["Bz"], p["r_exo"]) if magnetizado else p["r_IMB"]
    # campo en la exobase (dipolo en el ecuador) más el IMF: el radio de giro baja al crecer el momento
    b_giro = MU0 * m_dp / (4 * math.pi * p["r_exo"] ** 3) + abs(p["Bz"])
    v_o = math.sqrt(2 * E_SPUTTER_J / M_O)
    r_g = M_O * v_o / (E_CARGA * b_giro) if b_giro > 0 else float("inf")

    q = {}
    for esp, m in (("H", M_H), ("O", M_O)):
        h = _altura_escala(p, esp, m)
        procesos = {
            "jeans": _jeans(p, esp, m),
            "campo_cruzado": p["Q0_cf"][esp] * (1 - omega / (4 * math.pi)) / (1 - omega_hoy / (4 * math.pi)),
            "pickup": _pickup(p, esp, h, r_b),
            "casquete_polar": Q0_PC[esp] * escala_area,
            "cuspide": min(Q0_CU[esp] * (r_c / ref["r_c"]) ** 2, Q_MAX_CU[esp]) * escala_area,
        }
        if esp == "O":
            procesos["sputtering"] = _sputtering(p, h, r_g, ref["r_exo"])
            procesos["recombinacion"] = p["Q0_dr"][recomb]
        q[esp] = procesos
    tot_h, tot_o = sum(q["H"].values()), sum(q["O"].values())
    return {"planeta": planeta, "m_dp": m_dp, "magnetizado": magnetizado, "R_MP": r_mp, "r_c": r_c,
            "omega_pc": omega, "procesos": q, "total_H": tot_h, "total_O": tot_o,
            "masa_kg_s": tot_h * M_H + tot_o * M_O}
