#!/usr/bin/env python3
"""Verificación cruzada del bloqueo por mareas: MHD-INT (motor y fórmula) contra VPLanet (EqTide, CPL).
Caso: TRAPPIST-1 e (datos de database.py), rotación inicial de 24 h, k2 = 0,3 y Q = 20 (k2/Q = 0,015,
el valor genérico del motor para planetas rocosos), órbita casi circular (e = 1e-6), sin torque magnético.
Uso (desde la raíz del repo): python verificacion/vplanet_bloqueo/verificar_bloqueo.py
Verifica la IMPLEMENTACIÓN del torque de marea, no la física: ver LEEME.md."""
import copy, math, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1]))
import database as d                      # noqa: E402
from engine import simular_planeta        # noqa: E402
from bloqueo_marea import parametros_marea, tiempo_bloqueo_anios, SEG_POR_ANIO  # noqa: E402

NOMBRE, P0 = "TRAPPIST_1e", 86400.0
w0 = 2 * math.pi / P0

# 1) VPLanet
subprocess.run(["vplanet", "vpl.in", "-q"], cwd=AQUI, check=True)
lock_s = None
for linea in (AQUI / "trappist.log").read_text().splitlines():
    if linea.startswith("(LockTime)"):
        v = float(linea.split(":")[-1])
        if v > 0:
            lock_s = v
assert lock_s, "VPLanet no reportó bloqueo"
t_vpl = lock_s / SEG_POR_ANIO

# 2) Fórmula cerrada con los parámetros del motor
p = parametros_marea(NOMBRE)
t_formula = tiempo_bloqueo_anios(p["I"], w0, p["n"], p["tau0"])

# 3) Motor completo, paso de 1 año, sin torque magnético
planetas = copy.deepcopy(d.PLANETAS); planetas[NOMBRE]["w_p_inicial"] = w0; planetas[NOMBRE]["e_inicial"] = 0.0
r = simular_planeta(NOMBRE, t_max_gyr=3.0e-6, dt_yr=1.0, planetas=planetas, incluir_serie=True,
                    max_puntos_serie=10000, parametros_extra={"torque_magnetico": False})
t_motor = None
for t_gyr, a_ua, w in zip(r.serie.tiempos, r.serie.a_ua, r.serie.w_p):
    n = math.sqrt(6.67430e-11 * d.ESTRELLAS["TRAPPIST_1"]["masa"] / (a_ua * 1.495978707e11) ** 3)
    if abs(w - n) <= 1e-3 * n:
        t_motor = t_gyr * 1e9; break

print(f"Tiempo hasta el bloqueo: VPLanet {t_vpl:.1f} años, fórmula {t_formula:.1f} años, motor {t_motor:.1f} años")
dif_f, dif_m = 100 * abs(t_formula - t_vpl) / t_vpl, 100 * abs(t_motor - t_vpl) / t_vpl
print(f"Diferencia con VPLanet: fórmula {dif_f:.2f} %, motor {dif_m:.2f} %")
assert dif_f < 1.0 and dif_m < 1.0
