"""bloqueo_marea.py -- ¿Cuándo queda un planeta con la misma cara hacia su estrella? (dic-2026)

No agrega física nueva: usa el MISMO torque de marea estelar que el motor (Hut 1981, desfase constante
CPL, magnitud fija: tau0 = 1,5·(k2/Q)·G·M_*²·R_p⁵/a⁶, ver numba_functions.calcular_torque_tide_estelar)
y la misma regla de bloqueo (si la rotación cruza el movimiento orbital n, queda sincrónica).

Con torque de magnitud fija, el tiempo hasta el bloqueo tiene fórmula cerrada:
    t_bloqueo = I·|ω0 − n| / tau0
que ignora el torque magnético, la marea de lunas y el cambio de la órbita (el motor sí los incluye;
la verificación en verificacion/vplanet_bloqueo/ compara los tres caminos).

CUIDADOS (declarados en la app y en el README):
- k2/Q es genérico, no medido por planeta: 0,015 para rocosos y 1e-5 para gigantes (engine.py).
- La rotación inicial de los exoplanetas en database.py es un supuesto (no se mide). Por eso se
  informa el tiempo para varias rotaciones iniciales, no un solo número.
"""
import math
from engine import MotorMHD, G

ROTACIONES_INICIALES_HORAS = (10.0, 24.0)   # además de la que trae la base de datos
# Cuerpos con rotación inicial medida (hoy). Para el resto, la rotación de database.py es un supuesto.
ROTACION_MEDIDA = {"Mercurio", "Venus", "Tierra", "Marte", "Jupiter", "Saturno", "Urano", "Neptuno"}
SEG_POR_ANIO = 3.15576e7


def parametros_marea(nombre: str) -> dict:
    """Parámetros del torque de marea estelar tal como los arma el motor para este planeta."""
    m = MotorMHD(nombre)
    a = float(m.parametros["a_inicial"])
    n = math.sqrt(G * m.M_estrella / a ** 3)
    tau0 = 1.5 * m.k2_sobre_q * G * m.M_estrella ** 2 * m.R_p ** 5 / a ** 6
    return {"I": m.I, "k2_sobre_q": m.k2_sobre_q, "a": a, "n": n, "tau0": tau0,
            "w0_base": float(m.parametros["w_p_inicial"]), "P_orb_dias": 2 * math.pi / n / 86400.0}


def tiempo_bloqueo_anios(I: float, w0: float, n: float, tau0: float) -> float:
    """Años hasta que la rotación iguala al movimiento orbital con torque de magnitud fija (inf si tau0 = 0)."""
    if tau0 <= 0:
        return math.inf
    return I * abs(w0 - n) / tau0 / SEG_POR_ANIO


def tabla_bloqueo(nombre: str) -> dict:
    """Tiempo de bloqueo para la rotación inicial de la base y para 10 h y 1 día."""
    p = parametros_marea(nombre)
    casos = [("base", 2 * math.pi / abs(p["w0_base"]) / 3600.0, p["w0_base"])]
    casos += [(f"{h:g} h", h, 2 * math.pi / (h * 3600.0)) for h in ROTACIONES_INICIALES_HORAS]
    filas = [{"caso": c, "P0_horas": ph, "t_bloqueo_anios": tiempo_bloqueo_anios(p["I"], w0, p["n"], p["tau0"])}
             for c, ph, w0 in casos]
    return {"nombre": nombre, "P_orb_dias": p["P_orb_dias"], "k2_sobre_q": p["k2_sobre_q"], "filas": filas,
            "rotacion_medida": nombre in ROTACION_MEDIDA}


def bloqueo_en_simulacion(resultado, tolerancia: float = 1e-3):
    """Momento (años) en que la simulación del motor queda sincrónica, con la resolución de la serie guardada.
    Devuelve None si no se bloquea. Compara con el movimiento orbital de cada instante (la órbita puede cambiar)."""
    s = resultado.serie
    if s is None or not s.w_p:
        return None
    m_est = resultado_masa_estrella(resultado)
    resol = (s.tiempos[1] - s.tiempos[0]) * 1e9 if len(s.tiempos) > 1 else 0.0
    for t_gyr, a_ua, w in zip(s.tiempos, s.a_ua, s.w_p):
        a = a_ua * 1.495978707e11
        n = math.sqrt(G * m_est / a ** 3)
        if abs(w - n) <= tolerancia * n:
            return {"t_anios": t_gyr * 1e9, "resolucion_anios": resol}
    return None


def resultado_masa_estrella(resultado) -> float:
    return MotorMHD(resultado.nombre_planeta).M_estrella
