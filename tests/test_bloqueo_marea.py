"""Bloqueo por mareas (dic-2026): fórmula cerrada con el torque del motor, coherencia con la simulación
y verificación cruzada con VPLanet (se salta si `vplanet` no está instalado)."""
import shutil, subprocess, sys
from pathlib import Path
import pytest
from bloqueo_marea import tabla_bloqueo, tiempo_bloqueo_anios, bloqueo_en_simulacion
from engine import simular_planeta

RAIZ = Path(__file__).resolve().parents[1]


def test_formula_basica():
    assert tiempo_bloqueo_anios(1.0, 2.0, 1.0, 0.0) == float("inf")
    assert tiempo_bloqueo_anios(3.15576e7, 2.0, 1.0, 1.0) == pytest.approx(1.0)


def test_mas_rapido_tarda_mas():
    f = {x["caso"]: x["t_bloqueo_anios"] for x in tabla_bloqueo("TRAPPIST_1e")["filas"]}
    assert f["10 h"] > f["24 h"] > 0


def test_formula_igual_que_motor_kepler_452b():
    # Planeta que se bloquea tarde (~3,7 mil millones de años): la fórmula y la simulación deben coincidir
    # dentro de la resolución de la serie guardada.
    t_f = tabla_bloqueo("Kepler_452b")["filas"][0]["t_bloqueo_anios"]
    b = bloqueo_en_simulacion(simular_planeta("Kepler_452b", t_max_gyr=5.0, dt_yr=50000.0))
    assert b is not None and abs(b["t_anios"] - t_f) <= b["resolucion_anios"] + 1e6


def test_tierra_no_se_bloquea_y_rotacion_medida():
    assert bloqueo_en_simulacion(simular_planeta("Tierra", t_max_gyr=5.0, dt_yr=50000.0)) is None
    assert tabla_bloqueo("Tierra")["rotacion_medida"] and not tabla_bloqueo("K2_18b")["rotacion_medida"]


@pytest.mark.skipif(shutil.which("vplanet") is None, reason="vplanet no está instalado (pip install vplanet)")
def test_bloqueo_igual_que_vplanet():
    r = subprocess.run([sys.executable, str(RAIZ / "verificacion" / "vplanet_bloqueo" / "verificar_bloqueo.py")],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout + r.stderr
