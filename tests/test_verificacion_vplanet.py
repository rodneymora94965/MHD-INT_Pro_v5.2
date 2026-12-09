"""Verificación cruzada con VPLanet (marea en Io). Se salta si `vplanet` no está instalado.
Ver verificacion/vplanet_io/LEEME.md: verifica la implementación de la marea (CPL), no la física."""
import shutil, subprocess, sys
from pathlib import Path
import pytest

RAIZ = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("vplanet") is None, reason="vplanet no está instalado (pip install vplanet)")
def test_marea_io_igual_que_vplanet():
    r = subprocess.run([sys.executable, str(RAIZ / "verificacion" / "vplanet_io" / "verificar_io.py")],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Calor inicial" in r.stdout
