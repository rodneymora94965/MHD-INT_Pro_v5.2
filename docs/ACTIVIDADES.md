# Actividades para clase con la versión libre

*[English](./ACTIVITIES.md) · Español*

Tres actividades que usan solo la versión libre de MHD-INT. Cada una trae los
pasos, los resultados que deberían obtener con la versión 5.2.3 y preguntas
para discutir. Los tiempos son solo de las simulaciones, medidos en una
computadora común de 2 núcleos; la primera corrida de cada sesión suma unos
segundos mientras Numba compila el motor.

Abrí la app con `streamlit run app_streamlit.py` y elegí **ES** en la barra
lateral.

---

## 1. Inicial — ¿Por qué el índice de la Tierra es tan distinto del de Marte y Venus?

**Nivel:** secundaria o primeros años de universidad · **Tiempo:** 30–40 min
(cada simulación tarda unos 10 s)

**Objetivo:** ver que el campo magnético del planeta a lo largo del tiempo, y
no solo su distancia al Sol, separa a los tres vecinos rocosos en el MHI.

**Pasos**

1. Antes de simular, cada estudiante ordena la Tierra, Marte y Venus de mayor
   a menor MHI y anota por qué.
2. Abrí **Simulación**, elegí *Tierra*, dejá los valores por defecto (5 Gyr,
   paso de 10 000 años) y tocá **Simular**. Anotá el MHI, el campo final
   (`B_final_gauss`) y las componentes del MHI.
3. Repetí con *Marte* y *Venus* sin cambiar nada más.
4. Compará con la predicción del paso 1.

**Resultados esperados**

| Planeta | MHI | Campo final |
|---|---|---|
| Tierra | 88,6 | 0,297 G |
| Venus | 25,6 | 0,0001 G (valor mínimo) |
| Marte | 20,7 | 0,0001 G (valor mínimo) |

**Para discutir**

- Venus está más cerca del Sol que la Tierra y Marte más lejos, y los dos
  sacan poco. ¿Qué tienen en común? (No tienen dínamo activo: no hay escudo ni
  campo activo durante casi toda la corrida.)
- El escudo y el campo activo pesan el 70 % del MHI (ver **Educación → Marco
  Teórico → fórmula del MHI**). ¿Es una elección del modelo o una ley de la
  naturaleza?

**Lo que esta actividad no muestra:** el MHI es un índice definido por este
proyecto. No mide si un planeta es habitable, y el escape atmosférico no
depende del campo en el modelo.

---

## 2. Intermedia — ¿El calor de marea sigue Q ∝ e²?

**Nivel:** universidad · **Tiempo:** 30 min (cada simulación tarda unos 10 s)

**Objetivo:** poner a prueba una ley de escala de la teoría con el simulador.

**Pasos**

1. Leé **Educación → Marco Teórico → Calor de marea (Q)**.
2. Predecí: si la excentricidad pasa de 0,01 a 0,5, ¿por cuánto debería
   multiplicarse el calor de marea si Q ∝ e²? (Respuesta: (0,5 / 0,01)² = 2500.)
3. Abrí **Sintético**, dejá todo por defecto y poné la excentricidad inicial
   en **0,01**. Simulá y anotá `Q_tidal_final_watts`.
4. Repetí con excentricidad **0,5**.
5. Calculá el cociente entre los dos valores.

**Resultados esperados**

| Excentricidad inicial | Q_tidal_final_watts | MHI |
|---|---|---|
| 0,01 | 8,37 × 10⁵ W | 65,4 |
| 0,5 | 2,17 × 10⁹ W | 46,0 |

El cociente da unos **2600**, cerca de los 2500 que predice Q ∝ e². La
diferencia es esperable: Q ∝ e² es la aproximación para excentricidades
chicas, y 0,5 ya no lo es.

**Para discutir**

- ¿Por qué baja el MHI cuando sube la excentricidad? ¿Qué componente cambia?
- A 1 UA el planeta sintético mantiene casi la misma excentricidad durante
  5 Gyr. Repetilo a 0,05 UA de una estrella K5V: ¿qué le pasa a la
  excentricidad y por qué?

---

## 3. Avanzada — ¿Qué controla de verdad el MHI?

**Nivel:** universidad avanzada o tesis · **Tiempo:** 60–90 min

**Objetivo:** leer un modelo con ojo crítico: encontrar qué entradas mueven el
índice y qué decisiones de diseño hay detrás.

**Parte A — mapa (1 min con resolución 6, unos 3 min con resolución 10)**

1. Abrí **Mapa MHI**. Planeta base *Tierra*, distancia 0,5–2 UA, campo
   inicial 0–2 G, resolución 6, tiempo 5 Gyr. Tocá **Generar mapa**.
2. Describí el mapa: en esta región, ¿qué cambia más el MHI, la distancia o
   el campo inicial?

Esperado: el mapa se ordena por el campo inicial, no por la distancia. Sin
campo inicial el MHI es 25 a cualquier distancia; desde unos 0,4 G es 95 a
cualquier distancia. Solo cerca de 0,2 G (se ve con resolución 10) la
distancia importa, entre 42 y 65.

**Parte B — inclinación del eje (10 corridas de unos 10 s)**

3. Abrí **Sintético** y simulá el planeta por defecto con inclinación inicial
   del eje de 0°, 10°, 20° … 90°. Anotá el MHI de cada corrida.

Esperado: el MHI es 65 de 0° a 60° y baja a 45 desde 70°. El cambio es un
escalón, no una curva.

**Parte C — incertidumbre (30 muestras: 1,5 min; 100 muestras: 4,5 min)**

4. Abrí **Sensibilidad**, elegí *Tierra*, análisis *Básico*, y corrélo. La
   herramienta varía al azar k2/Q y la densidad del núcleo.
5. Buscá en la tabla la mediana y el rango de `B_final_gauss`, y los valores
   de los parámetros en las muestras que quedan lejos de la mediana.

Esperado con 100 muestras: mediana 0,297 G, la mayoría entre 0,296 y 0,297 G,
y unos pocos casos que bajan hasta unos 0,017 G.

**Para discutir**

- ¿Por qué casi no importa la distancia en la parte A? Mirá la fórmula del
  MHI: ¿qué componente dependería de la distancia y cuánto pesa?
- Buscá la regla de la inclinación en `habitabilidad.py`. Un escalón de −20
  puntos por encima de 60°, ¿es un resultado físico o una decisión del
  modelo? ¿Cómo la justificarías o la reemplazarías?
- ¿Qué dice la parte C sobre confiar en una sola corrida con parámetros por
  defecto?

**Desde Python:** los mismos experimentos se pueden programar con
`engine.simular_planeta`, `mapa_mhi.generar_mapa_mhi` y
`sensibilidad_runner.analisis_sensibilidad`; ver el ejemplo de inicio rápido
del [README](../README.es.md).
