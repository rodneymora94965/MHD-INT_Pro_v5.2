# tests/test_rutas_version_libre.py
# La Ruta de Aprendizaje de la versión libre solo puede mandar a modos que
# existen en la versión libre (Simulación, Sintético, Mapa MHI, Sensibilidad,
# Validación). Antes, 7 de 15 etapas usaban Catálogo de Sistemas, N-cuerpos o
# Disco Protoplanetario, que solo están en STANDARD/PRO.
import json
from pathlib import Path

from contenido_educativo import (
    EJERCICIOS_CIENTIFICO, EJERCICIOS_SECUNDARIA, EJERCICIOS_UNIVERSIDAD, MARCO_TEORICO,
)
from rutas_aprendizaje import RUTAS, obtener_etapas_resueltas, validar_rutas

POR_NIVEL = {
    "Secundaria": EJERCICIOS_SECUNDARIA,
    "Universidad": EJERCICIOS_UNIVERSIDAD,
    "Científico": EJERCICIOS_CIENTIFICO,
}
MODULOS_PRO = ("Catálogo de Sistemas", "N-cuerpos", "Disco Protoplanetario", "Comparador",
               "Modificador de Sistemas", "Horizons", "torque atmosférico")
EN = json.loads((Path(__file__).parent.parent / "locales" / "contenido" / "en.json").read_text(encoding="utf-8"))


def test_referencias_validas():
    validar_rutas(MARCO_TEORICO, POR_NIVEL)


def test_cinco_etapas_por_ruta():
    assert all(len(etapas) == 5 for etapas in RUTAS.values())


def test_ninguna_etapa_usa_modulos_pro():
    for nivel in RUTAS:
        for etapa in obtener_etapas_resueltas(nivel, MARCO_TEORICO, POR_NIVEL):
            assert not etapa["ejercicio_resuelto"].get("requiere_pro"), (nivel, etapa["ejercicio"])
            assert etapa["ejercicio_resuelto"].get("simulable", True), (nivel, etapa["ejercicio"])
            for modulo in MODULOS_PRO:
                assert modulo not in etapa["hacer"], (nivel, modulo, etapa["hacer"])


def test_ejercicios_pro_marcados():
    # Todo ejercicio que nombra un módulo de STANDARD/PRO en su método debe
    # estar marcado requiere_pro, para que la pantalla Educación lo avise.
    for lista in POR_NIVEL.values():
        for ej in lista:
            texto = " ".join(str(ej.get(c, "")) for c in ("experimento", "simulacion", "metodo"))
            if any(m in texto for m in ("Catálogo de Sistemas", "Disco Protoplanetario", "Modificador de Sistemas", "300+")):
                assert ej.get("requiere_pro"), ej["titulo"]


def test_etapas_traducidas_al_ingles():
    for nivel in RUTAS:
        for etapa in obtener_etapas_resueltas(nivel, MARCO_TEORICO, POR_NIVEL):
            assert etapa["hacer"] in EN, etapa["hacer"][:60]
            ej = etapa["ejercicio_resuelto"]
            for clave, valor in ej.items():
                if isinstance(valor, str) and valor != "—":
                    assert valor in EN, (ej["titulo"], clave)
