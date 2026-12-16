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

IMPLEMENTACIÓN DE REFERENCIA (16-dic-2026): el autor envió el código Matlab con el que hizo las figuras
(ohaaescape.m, HG 2017-10-30). Este módulo sigue ese código; no se redistribuyen sus archivos. Donde el
código difiere de lo que dice el Apéndice A, se sigue el código, porque es el que produjo las figuras:
- Magnetopausa (A.1): densidad del viento solar fija en 4 cm^-3 y 400 km/s para los tres planetas, no
  el n_sw de cada planeta de la Tabla A.1. Con eso Omega_pc de la Tierra de hoy da 0,630 sr, como el texto.
- Transición: el planeta está magnetizado si r_c >= r_IMB, no si R_MP >= r_IMB. r_c es la mayor
  distancia a la recta planeta-Sol de la línea de campo trazada desde la magnetopausa subsolar hasta la
  exobase, con dipolo + (2 f0 - 1) B_dp(R_MP, 0) en x < R_MP. Así el salto cae en ~4,5e20 (Tierra),
  ~2,8e20 (Venus) y ~8,9e19 A m^2 (Marte), como en la Fig. 2a.
- El IMF Bz no entra en el trazado ni en el radio de giro del sputtering (en el código vale 0).
- Pickup: la frontera es r_c si el planeta está magnetizado, si no r_IMB.
- Campo cruzado: factor (1 - Omega_pc/4pi)/(1 - Omega_pc,hoy/4pi) si está magnetizado; 1 si no.
- Q0 de pickup con los valores sin redondear del código (la tabla los da con dos cifras).
- Venus n_exo,O: la Tabla A.1 dice 7,5e10 m^-3 y el código 7,5e11. Usamos la tabla (Jeans de O en Venus
  es despreciable con cualquiera de los dos).
- El sputtering usa A.12 tal como está impresa y el piso auroral de 8e23 s^-1 (r_exo/r_exo,Tierra)^2.

DIFERENCIA CON LA FIG. 2a: RESUELTA (16-dic-2026)
- Antes, con A.1 tal como está impresa y el criterio R_MP = r_IMB, el salto caía en 1,2e20 A m^2
  (Tierra) y el primer pico salía en ~5,2 kg/s. Siguiendo el código del autor el salto cae en ~4,2e20 y
  el pico en ~3,4 kg/s, como en la figura. Consulta respondida por H. Gunell el 16-dic-2026.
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
N_SW_MP = 4e6                 # m^-3, densidad del viento solar en A.1 en el código del autor (todos)
V_SW_MP = 4e5                 # m/s

# Tabla A.1 (radios en m, densidades en m^-3, campos en T, tasas en s^-1)
PLANETAS = {
    "Venus": {"r_planeta": 6051.8e3, "M": 4.867e24, "n_sw": 1.2e7, "v_sw": 4e5, "Bz": -12e-9,
              "r_exo": 6271.8e3, "r_IMB": 6666.8e3, "m_d0": 7e18,
              "n_exo": {"H": 1.3e9, "O": 7.5e10}, "T_exo": {"H": 1020.0, "O": 6400.0},
              "Q0_pu": {"H": 1.3282e25, "O": 1.1974e25}, "Q0_cf": {"H": 1.4e25, "O": 5.2e24},
              "Q0_dr": {"baja": 0.0, "alta": 0.0}, "Q0_sp": 6e24},
    "Tierra": {"r_planeta": 6371e3, "M": 5.972e24, "n_sw": 6.0e6, "v_sw": 4e5, "Bz": -10e-9,
               "r_exo": 6871e3, "r_IMB": 7647e3, "m_d0": 7.77e22,
               "n_exo": {"H": 8.5e10, "O": 4e10}, "T_exo": {"H": 900.0, "O": 4100.0},
               "Q0_pu": {"H": 5.2967e26, "O": 7.8670e22}, "Q0_cf": {"H": 7.7e25, "O": 3e24},
               "Q0_dr": {"baja": 0.0, "alta": 0.0}, "Q0_sp": 6e24},
    "Marte": {"r_planeta": 3389.5e3, "M": 6.417e23, "n_sw": 2.6e6, "v_sw": 4e5, "Bz": -7e-9,
              "r_exo": 3609.5e3, "r_IMB": 4489.5e3, "m_d0": 2e18,
              "n_exo": {"H": 2.5e10, "O": 5.7e12}, "T_exo": {"H": 350.0, "O": 300.0},
              "Q0_pu": {"H": 2.3087e25, "O": 2.5511e32}, "Q0_cf": {"H": 2.0e24, "O": 2.0e24},
              "Q0_dr": {"baja": 5e24, "alta": 5.9e25}, "Q0_sp": 4.5e23},
}
# Referencias de la Tierra de hoy para los procesos que se escalan (A.13, A.14)
Q0_PC = {"H": 7.8e25, "O": 8e24}
Q0_CU = {"H": 5e24, "O": 2e25}
# Los "<7e18" y "<2e18" de la tabla son cotas superiores: Venus y Marte no están magnetizados.


def radio_magnetopausa(m_dp, n_sw=N_SW_MP, v_sw=V_SW_MP, f0=F0):
    """A.1: distancia de la magnetopausa subsolar (m). Por defecto con 4 cm^-3 y 400 km/s (código del autor)."""
    if m_dp <= 0:
        return 0.0
    return (MU0 * f0 ** 2 * m_dp ** 2 / (8 * math.pi ** 2 * n_sw * M_P * v_sw ** 2)) ** (1 / 6)


def angulo_solido_casquete(r_exo, r_mp):
    """A.5 sin la condición de r_IMB (se aplica aparte): ángulo sólido de los dos casquetes (sr)."""
    if r_mp <= r_exo:
        return 0.0
    return 4 * math.pi * (1 - math.sqrt(1 - r_exo / r_mp))


def _dipolo(m_dp, x, z):
    """Campo de un dipolo en el origen con momento hacia -z (como ohbdipole.m). Devuelve (Bx, Bz)."""
    r2 = x * x + z * z
    r = math.sqrt(r2)
    ur = (x / r, z / r)
    cos_t = -z / r
    sin_t = math.sqrt(max(0.0, 1 - cos_t * cos_t))
    s = math.copysign(1.0, x) if x != 0 else 0.0
    ut = (-ur[1] * s, ur[0] * s)
    k = MU0 * m_dp / (4 * math.pi * r ** 3)
    return k * (2 * cos_t * ur[0] + sin_t * ut[0]), k * (2 * cos_t * ur[1] + sin_t * ut[1])


def radio_cuspide(m_dp, r_exo, r_planeta, m_ref=7.77e22, paso=1e5):
    """r_c: mayor |z| de la línea de campo que sale de la magnetopausa subsolar (x0 - 1 m, z = 1 m) y
    llega a la exobase, con dipolo + (2 f0 - 1) B_dp(x0, 0) para x < x0 (como ohaaescape.m).
    Devuelve 0 si la magnetopausa queda bajo la exobase."""
    x0 = radio_magnetopausa(m_dp)
    if x0 < r_exo:
        return 0.0
    b0x, b0z = _dipolo(m_dp, x0, 0.0)
    ds = paso * max(1.0, min(math.sqrt(m_dp / m_ref), 22.7))
    ds = min(ds, 0.1 * r_planeta)
    x, z = x0 - 1.0, 1.0
    z_max = abs(z)
    for _ in range(1000000):
        bx, bz = _dipolo(m_dp, x, z)
        if x < x0:
            bx, bz = bx + (2 * F0 - 1) * b0x, bz + (2 * F0 - 1) * b0z
        b = math.hypot(bx, bz)
        if b == 0 or math.isnan(b):
            break
        x, z = x + ds * bx / b, z + ds * bz / b
        z_max = max(z_max, abs(z))
        if math.hypot(x, z) < r_exo:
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
    if math.isinf(r_g):
        return max(p["Q0_sp"], Q_SP_AURORAL_TIERRA * (r0 / r_exo_tierra) ** 2)
    frac = 1 - (2 * h ** 2 + 2 * h * (r0 + r_g) + (r0 + r_g) ** 2) / (2 * h ** 2 + 2 * h * r0 + r0 ** 2) \
        * math.exp(-r_g / h)
    return max(p["Q0_sp"] * frac, Q_SP_AURORAL_TIERRA * (r0 / r_exo_tierra) ** 2)


def _referencia_tierra():
    t = PLANETAS["Tierra"]
    r_mp = radio_magnetopausa(t["m_d0"])
    return {"omega_pc": angulo_solido_casquete(t["r_exo"], r_mp),
            "r_c": radio_cuspide(t["m_d0"], t["r_exo"], t["r_planeta"]), "r_exo": t["r_exo"]}


_REF_TIERRA = None


def tasas_escape(planeta, m_dp, recomb="alta"):
    """Tasas de escape (s^-1) por proceso y especie de un planeta 'como Venus, la Tierra o Marte'
    con momento magnético m_dp (A m^2). Devuelve un dict con las tasas, los totales y la masa (kg/s)."""
    global _REF_TIERRA
    if _REF_TIERRA is None:
        _REF_TIERRA = _referencia_tierra()
    ref = _REF_TIERRA
    p = PLANETAS[planeta]
    r_mp = radio_magnetopausa(m_dp)
    r_c = radio_cuspide(m_dp, p["r_exo"], p["r_planeta"]) if m_dp > 0 else 0.0
    magnetizado = r_c >= p["r_IMB"]
    r_b = r_c if magnetizado else p["r_IMB"]
    omega = angulo_solido_casquete(p["r_exo"], r_mp)
    omega_hoy = angulo_solido_casquete(p["r_exo"], radio_magnetopausa(p["m_d0"])) if planeta == "Tierra" else 0.0
    escala_area = (omega / ref["omega_pc"]) * (p["r_exo"] / ref["r_exo"]) ** 2
    # radio de giro de O+ de 1 keV con el dipolo en el ecuador de la exobase (sin IMF, como el código)
    b_giro = MU0 * m_dp / (4 * math.pi * p["r_exo"] ** 3)
    v_o = math.sqrt(2 * E_SPUTTER_J / M_O)
    r_g = M_O * v_o / (E_CARGA * b_giro) if b_giro > 0 else float("inf")

    q = {}
    for esp, m in (("H", M_H), ("O", M_O)):
        h = _altura_escala(p, esp, m)
        if magnetizado:
            cc = p["Q0_cf"][esp] * (1 - omega / (4 * math.pi)) / (1 - omega_hoy / (4 * math.pi))
            pc = Q0_PC[esp] * escala_area
            cu = min(Q0_CU[esp] * (r_c / ref["r_c"]) ** 2, Q_MAX_CU[esp]) * escala_area
        else:
            cc, pc, cu = p["Q0_cf"][esp], 0.0, 0.0
        procesos = {"jeans": _jeans(p, esp, m), "campo_cruzado": cc, "pickup": _pickup(p, esp, h, r_b),
                    "casquete_polar": pc, "cuspide": cu}
        if esp == "O":
            procesos["sputtering"] = _sputtering(p, h, r_g, ref["r_exo"])
            procesos["recombinacion"] = p["Q0_dr"][recomb]
        q[esp] = procesos
    tot_h, tot_o = sum(q["H"].values()), sum(q["O"].values())
    return {"planeta": planeta, "m_dp": m_dp, "magnetizado": magnetizado, "R_MP": r_mp, "r_c": r_c,
            "omega_pc": omega if magnetizado else 0.0, "procesos": q, "total_H": tot_h, "total_O": tot_o,
            "masa_kg_s": tot_h * M_H + tot_o * M_O}
