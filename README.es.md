# MHD-INT — versión pública

*[English](./README.md) · Español*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24792175.svg)](https://doi.org/10.5281/zenodo.24792175)

Simulador de interacción planeta–estrella: evolución acoplada de órbita,
rotación, campo magnético, mareas, escape atmosférico y oblicuidad, con el
Índice de Habitabilidad Magnética (MHI).

**Autor:** Roney Rigg Mora · Solaris Core
**Versión:** 5.2.3 (noviembre 2026)
**Licencia:** AGPL-3.0 — ver [`LICENSE`](./LICENSE) y [`TERMINOS_DE_LICENCIAMIENTO.md`](./TERMINOS_DE_LICENCIAMIENTO.md)

## Qué es y qué no es

MHD-INT es una herramienta para explorar y enseñar cómo se relacionan la órbita, la rotación y el campo magnético de un planeta. Sirve para comparar planetas y ver cómo cambia el resultado al variar un parámetro. La interfaz está en español y en inglés.

No es una herramienta de predicción. El Índice de Habitabilidad Magnética (MHI) es un índice exploratorio propio de este proyecto, no una métrica establecida en la literatura, y no sustituye un estudio de habitabilidad.

## Qué incluye esta versión

- El motor físico completo (`engine.py`, `numba_functions.py`, `atmosfera.py`,
  `termica.py`, `stellar_evolution.py`, `habitabilidad.py`).
- La interfaz básica (`app_streamlit.py`): Simulación, Modo Sintético, Mapa MHI,
  Sensibilidad, Validación, Educación, Ruta de Aprendizaje y Biblioteca de Fotos.
- Una base de datos de **47 planetas**: los 8 del Sistema Solar y 39 exoplanetas
  con masa, radio y órbita tomados de sus publicaciones.
- Las pruebas automáticas (`tests/`).

Las versiones **STANDARD** y **PRO** (ejecutable para Windows, base de 300
planetas, comparador, N-cuerpos, efemerides JPL, reportes y exportaciones
avanzadas) se distribuyen por separado: <https://solariscore.com.co>.

## Instalación

```bash
pip install -r requirements.txt
streamlit run app_streamlit.py
```

## Actividades para clase

[`docs/ACTIVIDADES.md`](./docs/ACTIVIDADES.md) trae tres actividades listas
para usar con la versión libre (inicial, intermedia y avanzada), con los
resultados que deberías obtener. Dentro de la app, **Ruta de Aprendizaje**
ofrece tres recorridos de 5 etapas (Secundaria, Universidad, Científico)
que se hacen enteros con los modos de esta versión.

## Pruebas

```bash
python -m pytest
```

Algunas pruebas se omiten (`skipped`) porque usan planetas que solo están en
la base completa; es lo esperado.

## Qué valida y qué no

`validacion.py` compara 6 cuerpos del Sistema Solar partiendo de sus valores
actuales: es una **prueba de consistencia**, no una predicción independiente.
Cada comparación muestra ahora su valor inicial y su tipo: hoy las 23 son
*entradas* devueltas por el modelo.
**Primeras predicciones independientes (magnetopausa):** el radio de la
magnetopausa que el motor ya calcula (el mismo que usa el MHI) se compara con el
tamaño de la magnetosfera medido por naves (Kivelson y Bagenal, Encyclopedia of the
Solar System, Tabla 7.1). Ninguna de esas mediciones entra en la simulación. Con un
criterio fijado antes (dentro del rango medido o a menos de 30 % del típico),
**aprueban 4 de 6**: Mercurio, Tierra, Urano y Neptuno. Fallan Júpiter (35 frente
a 63–93 radios) y Saturno (16 frente a 22–27), donde la fórmula subestima, como
advierte la misma fuente.
El término «escudo» del MHI es un escalón en 5 radios: los planetas con la
magnetopausa cerca de ese valor (hoy 6 exoplanetas, entre ellos K2-18 b) pueden
cambiar hasta 40 puntos con un cambio de 26 % en el radio; la app lo avisa.
**Verificación contra otro código:** el calor de marea de Io y el amortiguamiento
de su excentricidad coinciden con VPLanet 2.5.36 (EqTide, CPL) en 0,04 % o menos
durante 77 mil años (`verificacion/vplanet_io/`, se corre en cada cambio). Eso
comprueba que la teoría de mareas está bien programada, no que el modelo prediga
el Sistema Solar.
**Calibración comprobada, Tierra-Luna:** el alejamiento de la Luna (3,71 cm/año
contra 3,82 del láser lunar) y el alargamiento del día por mareas (2,31 contra
2,3 ms/siglo) coinciden, pero no son predicciones: la fricción de marea de la
Tierra se fijó con esos mismos datos del láser. Lo observado es 1,78 ms/siglo;
el motor da 30 % más porque no modela el rebote posglacial.
**Bloqueo por mareas:** el tiempo hasta que un planeta queda con la misma cara
hacia su estrella (TRAPPIST-1 e desde una rotación de 24 h) coincide con VPLanet en
0,05 %, tanto con una fórmula cerrada con el mismo torque del motor como con la
simulación completa (`verificacion/vplanet_bloqueo/`). La app muestra el tiempo
para varias rotaciones iniciales, porque la de ningún exoplaneta se conoce, y la
fricción de marea (k2/Q) es un valor genérico, no medido.
**Zona habitable:** según Kopparapu et al. (2014), con la temperatura y la
luminosidad medidas de cada estrella (NASA Exoplanet Archive), no con la que el
motor estima por masa. Con el Sol da los límites publicados (0,95-1,676 UA). La
app avisa cuando el semieje de la base no coincide con el de la NASA.
**Auditoría de datos (dic-2026):** la base se comparó con el NASA Exoplanet
Archive. Se quitaron dos duplicados y se agregaron dos planetas bien medidos
(Gliese 12 b y LHS 1140 b), así que siguen siendo 47; los planetas
refutados o que no figuran en el archivo se mantienen, marcados como «no
confirmados» (Tier C), con un aviso en la app.
Ningún exoplaneta tiene validación cuantitativa contra observaciones. El modelo
térmico del núcleo está marcado como **EXPERIMENTAL**. El escape atmosférico
no está acoplado a la intensidad del campo magnético: el MHI no debe leerse
como «el campo protege la atmósfera». Los detalles y las
limitaciones conocidas están en [`docs/MARCO_TEORICO.md`](./docs/MARCO_TEORICO.md)
y el historial en [`docs/CAMBIOS.md`](./docs/CAMBIOS.md).

## Cómo citar

Rigg Mora, R. (2026). *MHD-INT: simulador educativo de la interacción planeta–estrella*
(versión 5.2.3) [Software]. Zenodo. https://doi.org/10.5281/zenodo.24792175
