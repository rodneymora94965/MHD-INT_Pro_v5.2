#!/usr/bin/env python3
"""Verificacion cruzada MHD-INT vs VPLanet: calor de marea y amortiguamiento de la excentricidad de Io.
Requiere: vplanet (pip install vplanet), numba, numpy y el repo MHD-INT (numba_functions.py) en --mhdint.
Uso (desde la raiz del repo): python verificacion/vplanet_io/verificar_io.py
Resultado medido el 9-dic-2026 con MHD-INT 5.2.3 y VPLanet 2.5.36: calor inicial 0,002 %, excentricidad <= 0,013 %,
calor <= 0,037 % en 77 mil anos. Verifica la IMPLEMENTACION de la marea (CPL), no la fisica: ver LEEME.md."""
import argparse, subprocess, sys, csv
from pathlib import Path
import numpy as np

p = argparse.ArgumentParser(); p.add_argument('--mhdint', default=str(Path(__file__).resolve().parents[2])); a = p.parse_args()
sys.path.insert(0, a.mhdint)
import numba_functions as nf  # funciones reales del motor de MHD-INT

G = 6.67430e-11; YR = 3.15576e7
M_J, M_IO, R_IO, A0, E0, KQ = 1.89813e27, 8.9319e22, 1.8216e6, 4.217e8, 0.0041, 1.5 / 100   # k2/Q = 0,015
AQUI = Path(__file__).resolve().parent
subprocess.run(['vplanet', 'vpl.in', '-q'], cwd=AQUI, check=True)
d = np.loadtxt(AQUI / 'io.io.forward')   # Time Ecce SemiMajorAxis PowerEqtide SurfEnFluxEqtide (SI)
filas, peor_e, peor_p = [], 0.0, 0.0
e_m, t_prev = E0, 0.0
for t, e_v, a_v, p_v, _ in d:
    # MHD-INT: integrar de/dt con su propia funcion (pasos de 100 anos) hasta t
    while t_prev < t:
        dt = min(100 * YR, t - t_prev)
        e_m += nf.calcular_de_dt_numba(A0, e_m, R_IO, M_IO, M_J, KQ, G) * dt; t_prev += dt
    p_m = nf.calcular_calor_marea_numba(A0, e_m, R_IO, M_J, KQ, G)
    de, dp = 100 * (e_v - e_m) / e_m, 100 * (p_v - p_m) / p_m
    peor_e, peor_p = max(peor_e, abs(de)), max(peor_p, abs(dp))
    filas.append([t / YR, e_v, e_m, de, p_v, p_m, dp])
with open(AQUI / 'resultado_io.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['anios', 'e_vplanet', 'e_mhdint', 'dif_e_pct', 'calor_vplanet_W', 'calor_mhdint_W', 'dif_calor_pct']); w.writerows(filas)
print(f'Calor inicial: VPLanet {filas[0][4]:.4e} W, MHD-INT {filas[0][5]:.4e} W')
print(f'Maxima diferencia en {filas[-1][0]/1e3:.0f} mil anos: excentricidad {peor_e:.3f} %, calor {peor_p:.3f} %')
assert peor_e < 0.1 and peor_p < 0.1
