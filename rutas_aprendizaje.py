# rutas_aprendizaje.py
# MHD-INT — Ruta de Aprendizaje: secuencia curada sobre contenido ya existente
# Licencia AGPL-3.0. Lógica pura, sin streamlit.
#
# NO agrega contenido nuevo -- cada etapa apunta a un tema real de
# MARCO_TEORICO y a un ejercicio real de EJERCICIOS_* (por título exacto,
# validado contra contenido_educativo.py). Si algún título cambia ahí,
# esto se rompe a propósito (ValueError en validar_rutas()) en vez de
# quedar mostrando una referencia rota en silencio.
#
# Cada etapa: leer (sección, título exacto en MARCO_TEORICO) + hacer
# (instrucción concreta en la app, texto libre) + ejercicio (título
# exacto en la lista de ejercicios del mismo nivel).

RUTAS = {
    # Versión libre (dic-2026): todas las etapas se hacen con los modos de la
    # versión libre (Simulación, Sintético, Mapa MHI, Sensibilidad,
    # Validación). Las etapas que antes usaban Catálogo de Sistemas,
    # N-cuerpos o Disco Protoplanetario (solo STANDARD/PRO) se reemplazaron;
    # tests/test_rutas_version_libre.py lo verifica.
    "Secundaria": [
        dict(
            leer=("introduccion_astrofisica", "Gravedad y órbitas: las leyes de Kepler y Newton"),
            hacer="Abrí el modo Simulación, elegí la Tierra y corré la simulación con el tiempo al máximo (10 Gyr).",
            ejercicio="El Futuro de la Tierra",
        ),
        dict(
            leer=("pilares", "Campo magnético (B)"),
            hacer="En Simulación, corré la Tierra y después Marte con los mismos parámetros. Compará el campo magnético final de cada uno.",
            ejercicio="El Escudo Invisible (Campo Magnético)",
        ),
        dict(
            leer=("pilares", "Excentricidad (e)"),
            hacer="En modo Sintético, dejá todo por defecto y después subí bastante el slider de excentricidad inicial. Compará los 2 resultados.",
            ejercicio="La Pista de Baile (Excentricidad Orbital)",
        ),
        dict(
            leer=("introduccion_astrofisica", "Campos magnéticos planetarios: el dínamo"),
            hacer="En modo Sintético, diseñá un planeta propio desde cero (no uses ningún preset) y simulalo.",
            ejercicio="Diseñá tu Tierra (Modo Sintético)",
        ),
        dict(
            leer=("introduccion_astrofisica", "La zona habitable, y por qué no alcanza con eso"),
            hacer="Antes de simular, ordená la Tierra, Marte y Venus de mayor a menor MHI según lo que creés. Después, en Simulación, corré cada uno sin cambiar nada más y anotá su MHI.",
            ejercicio="El Examen de Admisión (MHI)",
        ),
    ],
    "Universidad": [
        dict(
            leer=("pilares", "Campo magnético (B)"),
            hacer="En Simulación, activá el 🔥 Modelo térmico para la Tierra y revisá el número de Elsasser en los resultados.",
            ejercicio="Física del Campo Magnético (Número de Elsasser)",
        ),
        dict(
            leer=("pilares", "Calor de marea (Q)"),
            hacer="En modo Sintético, simulá el planeta por defecto con excentricidad inicial 0.01 y después con 0.5. Compará el calor de marea final (Q_tidal_final_watts) de las dos corridas con lo que predice Q ∝ e².",
            ejercicio="Mecánica Orbital (Excentricidad y Calor de Marea)",
        ),
        dict(
            leer=("introduccion_astrofisica", "Estrellas: qué son y cómo cambian con el tiempo"),
            hacer="En Simulación, activá el modelo de atmósfera, poné el paso en 1000 años y corré Marte y después la Tierra (cada corrida tarda uno o dos minutos). Compará la masa atmosférica final (M_atm_final_kg) y si la atmósfera se perdió (atm_perdida).",
            ejercicio="Atmósferas y Fotoevaporación",
        ),
        dict(
            leer=("introduccion_astrofisica", "Gravedad y órbitas: las leyes de Kepler y Newton"),
            hacer="En Mapa MHI, generá el mapa de la Tierra entre 0.5 y 2 UA y entre 0 y 2 G (con resolución 6 tarda menos). Ubicá dónde cae la Tierra real (1 UA, 0.3 G) y fijate qué cambia más el MHI: la distancia o el campo inicial.",
            ejercicio="El MHI como Herramienta de Clasificación",
        ),
        dict(
            leer=("introduccion_astrofisica", "La zona habitable, y por qué no alcanza con eso"),
            hacer="Corré el modo Validación y revisá contra qué cuerpos reales se calibra el motor, y con qué tolerancia.",
            ejercicio="Validación del Modelo con Datos Reales",
        ),
    ],
    "Científico": [
        dict(
            leer=("pilares", "Oblicuidad (ε)"),
            hacer="En modo Sintético, simulá el mismo planeta con oblicuidad inicial de 0° a 90°, cada 10°, y anotá el MHI. Buscá dónde cambia y explicalo con la fórmula del MHI (modo Educación).",
            ejercicio="Influencia de la Oblicuidad en la Habitabilidad",
        ),
        dict(
            leer=("introduccion_astrofisica", "La zona habitable, y por qué no alcanza con eso"),
            hacer="En Mapa MHI, generá el mapa de la Tierra (0.5 a 2 UA, 0 a 2 G) y describí qué variable controla el índice en esa región. Después repetilo con otro planeta de la base.",
            ejercicio="Qué controla el MHI: lectura crítica de un mapa",
        ),
        dict(
            leer=("pilares", "Campo magnético (B)"),
            hacer="En Sensibilidad, variá la difusividad del núcleo y observá cómo cambia el campo magnético final.",
            ejercicio="Calibración del Modelo de Dínamo",
        ),
        dict(
            leer=("pilares", "Calor de marea (Q)"),
            hacer="En Sensibilidad (básica), corré entre 30 y 100 muestras para la Tierra. Mirá el histograma del campo final y buscá en la tabla qué valores de k2/Q y densidad del núcleo dan los casos que se apartan.",
            ejercicio="Incertidumbre de parámetros con Monte Carlo",
        ),
        dict(
            leer=("introduccion_astrofisica", "Gravedad y órbitas: las leyes de Kepler y Newton"),
            hacer="En Simulación, corré la Tierra con paso de 1000, 5000, 10000 y 100000 años (lo demás igual) y compará P_rot_final_dias, B_final_gauss y a_final_ua entre las corridas.",
            ejercicio="El Problema del Paso Fijo en el Integrador",
        ),
    ],
}


def _obtener_tema(marco_teorico: dict, seccion: str, titulo: str) -> dict:
    lista = marco_teorico[seccion]
    clave_titulo = "titulo" if seccion == "introduccion_astrofisica" else "nombre"
    for item in lista:
        if item[clave_titulo] == titulo:
            return item
    raise ValueError(f"No se encontró el tema '{titulo}' en MARCO_TEORICO['{seccion}'].")


def _obtener_ejercicio(lista_ejercicios: list, titulo: str) -> dict:
    for ej in lista_ejercicios:
        if ej["titulo"] == titulo:
            return ej
    raise ValueError(f"No se encontró el ejercicio '{titulo}'.")


def validar_rutas(marco_teorico: dict, ejercicios_por_nivel: dict) -> None:
    """
    Confirma que TODAS las referencias (leer/ejercicio) de RUTAS
    apuntan a contenido real que existe hoy en contenido_educativo.py.
    Se llama una vez al importar el módulo de UI -- si algo no calza
    (por ejemplo, alguien renombró un ejercicio), esto tira ValueError
    en vez de dejar una referencia rota mostrándose en silencio.
    """
    for nivel, etapas in RUTAS.items():
        ejercicios = ejercicios_por_nivel[nivel]
        for etapa in etapas:
            seccion, titulo_tema = etapa["leer"]
            _obtener_tema(marco_teorico, seccion, titulo_tema)
            _obtener_ejercicio(ejercicios, etapa["ejercicio"])


def obtener_etapas_resueltas(nivel: str, marco_teorico: dict, ejercicios_por_nivel: dict) -> list:
    """Devuelve RUTAS[nivel] con cada etapa enriquecida con el contenido
    real (texto del tema, dict completo del ejercicio) ya resuelto."""
    ejercicios = ejercicios_por_nivel[nivel]
    resultado = []
    for etapa in RUTAS[nivel]:
        seccion, titulo_tema = etapa["leer"]
        tema = _obtener_tema(marco_teorico, seccion, titulo_tema)
        ejercicio = _obtener_ejercicio(ejercicios, etapa["ejercicio"])
        resultado.append({**etapa, "tema_resuelto": tema, "ejercicio_resuelto": ejercicio})
    return resultado
