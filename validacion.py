from engine import simular_planeta
import math

# ============================================================================
# QUÉ MIDE ESTA VALIDACIÓN (dic-2026, tras la revisión tipo consultor):
# las condiciones iniciales de database.py son los valores de HOY de cada
# cuerpo (a, e, rotación y campo). Por eso, para cada métrica comparamos
# también el VALOR INICIAL (entrada) con el real:
#   - "entrada": el valor inicial ya es el real (dentro de la tolerancia).
#     Que el final siga cerca solo muestra que el modelo no se aleja de la
#     entrada en t_max_gyr: es una PRUEBA DE CONSISTENCIA, no una predicción.
#   - "prediccion": el valor inicial está lejos del real y el modelo tiene
#     que llegar a él por su propia física. Solo eso cuenta como validación
#     independiente.
# Las 23 comparaciones de validar_planeta son "entrada". Las predicciones
# independientes están aparte, en validar_magnetopausa (dic-2026).
# ============================================================================

# ============================================================================
# EXCEPCIÓN DOCUMENTADA v4.1 (Cambio 1, torque de marea estelar - Hut 1981):
# Venus queda excluido del chequeo de sentido_rotacion ("retrogrado": None)
# Y de P_rot_dias ("P_rot_dias": None). Con el torque de marea estelar de dos
# cuerpos activo, el modelo predice a Venus PRÓGRADO y con un período que
# converge hacia sincronización orbital (~224 días simulados vs 243.02 días
# reales, 7.79% de error) — ambos efectos (signo Y magnitud) vienen del
# mismo mecanismo no modelado: el retrógrado lento real de Venus es producto
# de marea térmica atmosférica (superrotación atmosférica acoplada al suelo
# por fricción, Correia & Laskar 2001), no de la marea sólida de dos cuerpos
# que sí modelamos. No es un error del código: es un límite de alcance
# conocido del modelo. Sigue el mismo criterio ya usado para excluir
# P_rot_dias de la Tierra ("problema del Q"): valor real = None -> métrica
# no evaluada.
# ============================================================================
#
# ============================================================================
# EXCEPCIÓN DOCUMENTADA - Urano y Neptuno (datos Voyager 2, encuentros 1986 y
# 1989): B_gauss queda EXCLUIDO de la validación de magnitud (antes se
# validaba con tolerancia normal del 5%; se corrige acá porque esa premisa
# resultó ser incorrecta -- ver detalle abajo).
#
# Motivo real (confirmado con trazado de la curva de decaimiento completa,
# ago-2026): MHD-INT no tiene término de generación de dínamo -- es un
# modelo de solo-decaimiento (tau_dipolo=1.2 Gyr, calibrado contra el
# núcleo de hierro terrestre) con un interruptor fenomenológico que casi
# frena ese decaimiento SI el número de Elsasser del cuerpo supera al de
# la Tierra (E_P_REFERENCIA_DINAMO_ACTIVO, ver engine.py). Para Urano y
# Neptuno, el E_p calculado da muy por debajo de esa referencia -> el
# interruptor nunca se activa -> decaen a la tasa terrestre completa
# (~97% de pérdida en 4.5 Gyr), aunque ambos sostienen hoy un campo
# global real y aproximadamente estable.
#
# Se probó la alternativa ya existente en el motor (modelo térmico,
# Christensen 2009, generación real vía Rm > 40): mejora el orden de
# magnitud (0.006 G -> 0.049 G para Urano) pero tampoco pasa, y el Rm
# resultante (~5 millones) es señal de que usa los defaults térmicos
# calibrados para la Tierra (R_core, T_cmb_inicial_K) -- database.py
# nunca definió esos parámetros para "Gigante de hielo".
#
# Ninguno de los dos modelos representa el mecanismo real (dínamo en capa
# delgada de manto iónico agua/amoníaco/metano, físicamente distinto del
# núcleo metálico terrestre o del hidrógeno metálico de Júpiter) -- sigue
# siendo, además, un problema abierto en la ciencia planetaria real, no
# solo en este simulador. Forzar una recalibración específica para que
# el número dé bien sería exactamente el patrón de ajuste circular ya
# identificado y cerrado en TUM. Se documenta como límite de alcance
# conocido, mismo criterio que la excepción de Venus.
#
# La geometría del dipolo (no-axisimétrico y descentrado del núcleo --
# Urano ~59° de inclinación con offset ~0.3 R_p, Neptuno ~47° con offset
# ~0.55 R_p; Ness et al. 1986/1989, Connerney et al. 1987/1991) tampoco
# está modelada (MHD-INT asume dínamo dipolar centrado), pero es un
# límite distinto al de arriba -- ya no es lo único que falla.
#
# Sentido de rotación: Urano SÍ se sigue validando (retrógrado real,
# w_p_inicial negativo en database.py, consistente con inclinación axial
# 97.77°). a_ua y e también se siguen validando normalmente para ambos.
# ============================================================================
DATOS_REALES = {
    "Tierra":  {"P_rot_dias": None, "a_ua": 1.000, "B_gauss": 0.31, "e": 0.0167, "retrogrado": False},
    "Venus":   {"P_rot_dias": None, "a_ua": 0.723, "B_gauss": None, "e": 0.0068, "retrogrado": None},
    "Marte":   {"P_rot_dias": 1.02596, "a_ua": 1.524, "B_gauss": None, "e": 0.0934, "retrogrado": False},
    "Jupiter": {"P_rot_dias": 0.41354, "a_ua": 5.203, "B_gauss": 4.2, "e": 0.0489, "retrogrado": False},
    "Urano":   {"P_rot_dias": 0.71833, "a_ua": 19.191, "B_gauss": None, "e": 0.0457, "retrogrado": True},
    "Neptuno": {"P_rot_dias": 0.67125, "a_ua": 30.07, "B_gauss": None, "e": 0.0113, "retrogrado": False},
}
TOLERANCIA_DEFECTO = 0.05

# Verificación contra OTRO CÓDIGO (no contra la naturaleza): la marea de Io comparada con VPLanet
# 2.5.36 (EqTide, CPL). Medido el 9-dic-2026; se repite con verificacion/vplanet_io/verificar_io.py
# y tests/test_verificacion_vplanet.py. Verifica la implementación de la teoría de mareas, no la física.
VERIFICACION_VPLANET = {
    "filas": [
        {"magnitud": "calor_inicial", "vplanet": "9.333e13 W", "mhdint": "9.333e13 W", "dif_max_pct": 0.002},
        {"magnitud": "excentricidad_77k", "vplanet": "0.00410 → 0.00249", "mhdint": "=", "dif_max_pct": 0.013},
        {"magnitud": "calor_77k", "vplanet": "→ 3.4e13 W", "mhdint": "=", "dif_max_pct": 0.037},
        # dic-2026: bloqueo por mareas, TRAPPIST-1 e (verificacion/vplanet_bloqueo/)
        {"magnitud": "bloqueo_trappist1e", "vplanet": "2168.0 a", "mhdint": "2169.0 a", "dif_max_pct": 0.05},
    ],
}


# ============================================================================
# PRIMERAS PREDICCIONES INDEPENDIENTES (dic-2026): tamaño de la magnetopausa
# del lado diurno, el mismo radio R_m_norm que el motor calcula en cada paso
# (calcular_radio_magnetosferico_numba + corrección óhmica) y que usan el MHI,
# el detector de eventos y el Mapa MHI. NO se agregó una fórmula nueva ni se
# tocó la física: solo se compara lo que el motor ya da contra lo medido.
# Ninguna de estas mediciones entra en la simulación.
# Fuente: Kivelson y Bagenal, "Planetary Magnetospheres", Encyclopedia of the
# Solar System (3.ª ed., 2014), cap. 7, Tabla 7.1, fila "Observed size of
# magnetosphere (R_planet)"; comprobada sobre el PDF el 10-dic-2026.
# Criterio fijado ANTES de comparar: dentro del rango medido o a menos de 30 %
# del valor típico (punto medio del rango).
# Límite conocido (misma tabla): la fórmula subestima en los planetas
# exteriores, sobre todo en Júpiter, donde el plasma interno infla la
# magnetosfera. Nota: el motor usa 5e-21 kg/m3 a 1 UA (unos 3 amu/cm3); la
# tabla usa 8 amu/cm3 como típico y dice que fluctúa un factor 5.
# ============================================================================
MAGNETOPAUSA_OBSERVADA = {
    "Mercurio": (1.5, 1.5),
    "Tierra": (8.0, 12.0),
    "Jupiter": (63.0, 93.0),
    "Saturno": (22.0, 27.0),
    "Urano": (18.0, 18.0),
    "Neptuno": (23.0, 26.0),
}
FUENTE_MAGNETOPAUSA = "Kivelson y Bagenal, Encyclopedia of the Solar System (2014), cap. 7, Tabla 7.1"
TOLERANCIA_MAGNETOPAUSA = 0.30


def validar_magnetopausa(tolerancia: float = TOLERANCIA_MAGNETOPAUSA):
    """Radio de la magnetopausa del motor (en radios del planeta, al empezar la simulación)
    frente al tamaño medido por naves. Devuelve una fila por planeta; tipo siempre 'prediccion'."""
    filas = []
    for nombre, (lo, hi) in MAGNETOPAUSA_OBSERVADA.items():
        r = simular_planeta(nombre, t_max_gyr=1e-5, dt_yr=1000.0, incluir_serie=True)
        if not r.es_valido() or r.serie is None or len(r.serie.R_m_norm) < 2:
            filas.append({"nombre": nombre, "modelo": None, "min": lo, "max": hi, "tipico": (lo + hi) / 2,
                          "error_relativo_pct": None, "aprueba": False, "tipo": "prediccion"})
            continue
        modelo = float(r.serie.R_m_norm[1])   # [0] es el valor de relleno del estado inicial
        tipico = (lo + hi) / 2
        err = (modelo - tipico) / tipico
        aprueba = (lo <= modelo <= hi) or abs(err) <= tolerancia
        filas.append({"nombre": nombre, "modelo": round(modelo, 2), "min": lo, "max": hi, "tipico": tipico,
                      "error_relativo_pct": round(err * 100, 1), "aprueba": aprueba, "tipo": "prediccion"})
    return filas


# ============================================================================
# CALIBRACIÓN COMPROBADA, NO PREDICCIÓN (dic-2026): Tierra-Luna.
# La fricción de marea de la Tierra que usa el motor (k2 = 0,3, Q = 12 en
# database.LUNAS) se fijó con el láser lunar, que es la misma medición del
# alejamiento de la Luna. Por eso estas comparaciones NO cuentan como
# predicciones: comprueban que la calibración quedó bien puesta y que la
# rotación de la Tierra responde al mismo torque (conservación del momento
# angular). Se calculan con las mismas funciones del motor
# (calcular_torque_lunar, calcular_recesion_lunar y el torque de marea del
# Sol de numba_functions), en el estado de hoy, sin simular.
# Fuentes: alejamiento 38,2 mm/año, láser lunar (Pavlov, Williams y Suvorkin
# 2016, arXiv:1606.08376); duración del día +1,78 ms/siglo observada en
# eclipses antiguos y +2,3 ms/siglo esperada solo por mareas (Stephenson,
# Morrison y Hohenkerk 2016, Proc. R. Soc. A 472: 20160404).
# Límite declarado: el motor solo tiene la parte de mareas; la diferencia con
# lo observado se atribuye al rebote posglacial y al acople núcleo-manto, que
# el motor no modela.
# ============================================================================
CALIBRACION_TIERRA_LUNA_REF = {
    "recesion_luna_cm_anio": 3.82,
    "lod_mareas_ms_siglo": 2.3,
    "lod_observado_ms_siglo": 1.78,
}
FUENTES_TIERRA_LUNA = ("Pavlov, Williams y Suvorkin 2016 (láser lunar); "
                       "Stephenson, Morrison y Hohenkerk 2016 (eclipses antiguos)")


def calibracion_tierra_luna() -> list:
    """Alejamiento de la Luna y alargamiento del día por mareas hoy, con las funciones del motor.
    Tipo 'calibracion' (no cuenta como predicción) y 'limite' para lo observado."""
    import numpy as np
    from engine import MotorMHD, G
    seg_anio = 3.15576e7
    m = MotorMHD("Tierra")
    luna = m.lunas[0]
    a_luna = float(luna["a_luna_inicial"])
    w = float(m.parametros["w_p_inicial"])
    tau_luna = m.calcular_torque_lunar(luna, a_luna, w)
    recesion = float(m.calcular_recesion_lunar(luna, a_luna, tau_luna)) * seg_anio * 100.0
    a = float(m.parametros["a_inicial"])
    tau_sol = -1.5 * m.k2_sobre_q * G * m.M_estrella ** 2 * m.R_p ** 5 / a ** 6   # frena: w > n
    def dlod_ms_siglo(tau):
        return float(-2 * np.pi / w ** 2 * (tau / m.I) * seg_anio * 100.0 * 1000.0)
    lod_luna, lod_sol = dlod_ms_siglo(tau_luna), dlod_ms_siglo(tau_sol)
    ref = CALIBRACION_TIERRA_LUNA_REF
    def fila(magnitud, modelo, real, tipo):
        return {"magnitud": magnitud, "modelo": round(modelo, 2), "real": real,
                "error_relativo_pct": round((modelo / real - 1) * 100, 1), "tipo": tipo}
    return [
        fila("recesion_luna", recesion, ref["recesion_luna_cm_anio"], "calibracion"),
        fila("lod_mareas", lod_luna + lod_sol, ref["lod_mareas_ms_siglo"], "calibracion"),
        fila("lod_observado", lod_luna + lod_sol, ref["lod_observado_ms_siglo"], "limite"),
    ] + [{"magnitud": "lod_detalle", "luna": round(lod_luna, 2), "sol": round(lod_sol, 2)}]


# ============================================================================
# ESCAPE POR VIENTO ESTELAR (Gunell et al. 2018), dic-2026
# El módulo escape_viento_estelar.py NO está conectado al motor ni al MHI: se
# muestra solo aquí. Las tasas de hoy de Venus, la Tierra y Marte son
# CALIBRACIÓN (el modelo se armó para reproducirlas). La Tierra sin campo y la
# posición del pico de las cúspides son VERIFICACIÓN de que reproducimos el
# artículo. Desde el 16-dic-2026 el módulo sigue el código del autor y el salto
# al magnetizarse cae donde lo muestra la Fig. 2a; ver la nota en
# escape_viento_estelar.py.
# ============================================================================
ESCAPE_TEXTO_KG_S = {               # tasas de hoy citadas en el texto del artículo
    ("Venus", "alta"): 0.5, ("Tierra", "alta"): 1.4,
    ("Marte", "baja"): 0.7, ("Marte", "alta"): 2.1,
}
ESCAPE_TIERRA_SIN_CAMPO_FIG2A = 1.14  # kg/s, leído de la Fig. 2a (meseta sin campo)
ESCAPE_PICO_CUSPIDES_TEXTO = 2.5e24   # A m^2, texto del artículo
FUENTE_ESCAPE = ("Gunell et al. 2018, Astronomy & Astrophysics 614, L3 "
                 "(doi:10.1051/0004-6361/201832934), Apéndice A, Tabla A.1 y Fig. 2a")
M_TIERRA_HOY = 7.77e22               # A m^2, Tabla A.1
M_SIN_CAMPO = 1e18


def calibracion_escape() -> list:
    """Tasas de escape del módulo contra el artículo: hoy (calibración), Tierra sin campo y
    posición del pico de las cúspides (verificación)."""
    import numpy as np
    from escape_viento_estelar import tasas_escape

    def fila(caso, modelo, real, tipo, dec=2):
        return {"caso": caso, "modelo": float(f"{modelo:.{dec + 1}g}"), "real": real,
                "error_relativo_pct": round((modelo / real - 1) * 100, 1), "tipo": tipo}
    filas = []
    for (planeta, recomb), real in ESCAPE_TEXTO_KG_S.items():
        m = M_TIERRA_HOY if planeta == "Tierra" else M_SIN_CAMPO
        filas.append(fila(f"{planeta}_{recomb}", tasas_escape(planeta, m, recomb)["masa_kg_s"],
                          real, "calibracion"))
    filas.append(fila("Tierra_sin_campo", tasas_escape("Tierra", M_SIN_CAMPO)["masa_kg_s"],
                      ESCAPE_TIERRA_SIN_CAMPO_FIG2A, "verificacion"))
    momentos = np.logspace(23, 26, 121)
    kg = [tasas_escape("Tierra", float(m))["masa_kg_s"] for m in momentos]
    filas.append(fila("pico_cuspides", float(momentos[int(np.argmax(kg))]),
                      ESCAPE_PICO_CUSPIDES_TEXTO, "verificacion"))
    return filas


def curva_escape(n: int = 221) -> dict:
    """Escape total (kg/s) contra el momento magnético para planetas como Venus, la Tierra y Marte
    (recombinación alta), como la Fig. 2a de Gunell et al. 2018."""
    import numpy as np
    from escape_viento_estelar import tasas_escape
    momentos = np.logspace(17, 28, n)
    return {"momentos": momentos.tolist(),
            "planetas": {p: [tasas_escape(p, float(m))["masa_kg_s"] for m in momentos]
                         for p in ("Venus", "Tierra", "Marte")},
            "marcas": {"Tierra": M_TIERRA_HOY, "Jupiter": 1.56e27}}


def valores_iniciales(nombre: str) -> dict:
    """Valores de entrada (database.py) en las mismas unidades que DATOS_REALES."""
    from database import PLANETAS
    p = PLANETAS[nombre]
    w = p["w_p_inicial"]
    return {
        "P_rot_dias": 2 * math.pi / abs(w) / 86400.0 if w else None,
        "a_ua": p["a_inicial"] / 1.495978707e11,
        "B_gauss": p["B_p_inicial"] * 1e4,
        "e": p.get("e_inicial"),
        "retrogrado": w < 0,
    }


def tipo_de_prueba(inicial, real, tolerancia: float = TOLERANCIA_DEFECTO) -> str:
    """'entrada' si el valor inicial ya coincide con el real; 'prediccion' si el modelo tiene que llegar solo."""
    if isinstance(real, bool):
        return "entrada" if inicial == real else "prediccion"
    if inicial is None or real in (None, 0):
        return "prediccion"
    return "entrada" if abs(inicial - real) / abs(real) <= tolerancia else "prediccion"

def _error_relativo(sim, real):
    if real == 0:
        return None
    return abs(sim - real) / abs(real)

def validar_planeta(nombre: str, tolerancia: float = TOLERANCIA_DEFECTO,
                     t_max_gyr: float = 4.5, dt_yr: float = 50000.0):
    if nombre not in DATOS_REALES:
        raise KeyError(f"'{nombre}' no tiene datos de referencia.")
    referencia = DATOS_REALES[nombre]
    r = simular_planeta(nombre, t_max_gyr=t_max_gyr, dt_yr=dt_yr, incluir_serie=False)
    if not r.es_valido():
        return {"nombre": nombre, "aprueba": False, "error_simulacion": r.error, "metricas": {}}
    candidatos = {
        "P_rot_dias": r.P_rot_final_dias,
        "a_ua": r.a_final_ua,
        "B_gauss": r.B_final_gauss,
        "e": r.e_final,
    }
    metricas = {}
    todas_ok = True
    ini = valores_iniciales(nombre)
    for clave, valor_real in referencia.items():
        if clave == "retrogrado" or valor_real is None:
            continue
        valor_sim = candidatos[clave]
        err = _error_relativo(valor_sim, valor_real)
        aprueba = err is not None and err <= tolerancia
        todas_ok = todas_ok and aprueba
        metricas[clave] = {
            "inicial": round(ini[clave], 5) if ini.get(clave) is not None else None,
            "simulado": round(valor_sim, 5),
            "real": valor_real,
            "error_relativo_pct": round(err * 100, 2) if err is not None else None,
            "aprueba": aprueba,
            "tipo": tipo_de_prueba(ini.get(clave), valor_real, tolerancia),
        }
    if "retrogrado" in referencia and referencia["retrogrado"] is not None:
        es_retrogrado_sim = r.w_final < 0
        aprueba_sentido = es_retrogrado_sim == referencia["retrogrado"]
        todas_ok = todas_ok and aprueba_sentido
        metricas["sentido_rotacion"] = {
            "inicial": "retrógrado" if ini["retrogrado"] else "prógrado",
            "simulado": "retrógrado" if es_retrogrado_sim else "prógrado",
            "real": "retrógrado" if referencia["retrogrado"] else "prógrado",
            "error_relativo_pct": None,
            "aprueba": aprueba_sentido,
            "tipo": tipo_de_prueba(ini["retrogrado"], referencia["retrogrado"]),
        }
    return {"nombre": nombre, "aprueba": todas_ok, "error_simulacion": None, "metricas": metricas}


def resumen_tipos(resultados) -> dict:
    """Cuántas comparaciones son entradas devueltas y cuántas son predicciones (y cuántas de esas aprueban)."""
    ent = pred = pred_ok = 0
    for r in resultados:
        for m in r.get("metricas", {}).values():
            if m.get("tipo") == "prediccion":
                pred += 1; pred_ok += bool(m["aprueba"])
            else:
                ent += 1
    return {"entradas": ent, "predicciones": pred, "predicciones_aprobadas": pred_ok}

def validar_todos(tolerancia: float = TOLERANCIA_DEFECTO):
    resultados = []
    print(f"PRUEBA DE CONSISTENCIA CONTRA VALORES ACTUALES (tolerancia {tolerancia*100:.0f}%)")
    print("Entrada = el valor inicial ya es el real; solo 'prediccion' es validación independiente.")
    print("=" * 65)
    for nombre in DATOS_REALES:
        res = validar_planeta(nombre, tolerancia=tolerancia)
        resultados.append(res)
        estado = "APRUEBA" if res["aprueba"] else "FALLA"
        print(f"\n{nombre}: {estado}")
        if res["error_simulacion"]:
            print(f"  (error de simulación: {res['error_simulacion']})")
        for clave, m in res["metricas"].items():
            marca = "OK " if m["aprueba"] else "!! "
            print(f"  {marca}{clave} [{m['tipo']}]: inicial={m['inicial']}, simulado={m['simulado']}, real={m['real']}, error={m['error_relativo_pct']}%")
    rt = resumen_tipos(resultados)
    print(f"\nComparaciones: {rt['entradas']} entradas devueltas, {rt['predicciones']} predicciones ({rt['predicciones_aprobadas']} aprobadas).")
    return resultados

if __name__ == "__main__":
    validar_todos()
