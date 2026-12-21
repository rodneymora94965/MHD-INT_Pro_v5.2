# Historial de Cambios — MHD-INT

Formato: versión más reciente primero. Cada entrada indica qué cambió,
por qué, y qué auditoría o validación lo respaldó, siguiendo el estándar
del proyecto de no presentar precisión sin sustento verificable.

---

## Sin publicar — versión libre completa y documentación en inglés (dic-2026)

- **Auditoría de datos, tanda 8: masa y radio de WASP-17 y GJ 1214 (21-dic-2026):**
  después de la tanda 7 se revisaron las estrellas cuya masa difería más de 15 % de
  la NASA. Regla: masa y radio de UNA misma solución publicada. WASP-17: la solución
  por defecto de la NASA (2,28 ± 0,99 masas solares) está fuera de todas las demás;
  se usa Anderson et al. 2011 (1,306 y 1,572). GJ 1214: Mahajan et al. 2024 (0,182 y
  0,2162), y también la masa del planeta de esa solución (6,6 → 8,41 masas
  terrestres). El semieje de WASP-17 b y GJ 1214 b se recalcula con la ley de Kepler
  a partir del período medido, para que el período del motor siga siendo el medido
  (GJ 1214 b: 0,014 → 0,01505 UA, igual que la NASA). El MHI no cambia. Prueba nueva:
  `test_tanda8_periodo_del_motor_igual_al_medido`.
- **Auditoría de datos, tanda 7: radio medido de las estrellas (21-dic-2026):**
  una prueba prerregistrada del decaimiento orbital de júpiteres calientes
  (criterio fijado antes de calcular; ver `decaimiento_orbital/` en la carpeta
  de trabajo) mostró que el motor estimaba el radio de cada estrella con la masa
  (relación de secuencia principal) y que eso falla en estrellas F o algo
  evolucionadas: WASP-12 daba 1,19 radios solares contra 1,69 medido, y como la
  marea sobre la estrella va con el radio a la quinta potencia, quedaba 5,8 veces
  corta. Ahora `database.py` guarda el radio medido (NASA Exoplanet Archive,
  pscomppars, `st_rad`, 21-dic-2026) en `RADIOS_ESTRELLAS_NASA` y el motor lo usa;
  si no hay radio, sigue estimándolo. Sin radio en la NASA quedan 10 estrellas;
  Kepler-16 (binaria) y Leo_Min_20 quedan fuera a propósito. Resultado de la prueba
  (mismo criterio, antes y después): aprueban 3 de 4 en los dos casos; WASP-12 b
  sigue fallando con Q'* = 10^7, pero con el radio medido el Q'* que iguala lo
  observado pasa de 3,6×10^4 a 2,1×10^5, el rango de la literatura (1,5-2,1×10^5).
  El Q'* NO se ajustó: WASP-18 b, sin cambio medido, exige Q'* ≥ 7×10^6, así que
  ningún valor único sirve para todas las estrellas. En la versión libre no
  cambia el MHI de ningún planeta (el único que cambia, Kepler-10 b, está solo en
  la base Pro). Las pruebas siguen pasando.
- **Tanda 6 de datos y dínamo observado (21-dic-2026), a partir del Atlas de 30 astros:**
  (1) Proxima b (masa 1,172 -> 1,055 M⊕, mínima, Suárez Mascareño et al. 2025), TRAPPIST-1 e (masa
  0,77 -> 0,692 M⊕, Agol et al. 2021) y K2-18 b (radio 2,6 -> 2,37 R⊕) pasan al valor medido del
  NASA Exoplanet Archive (pscomppars, 21-dic-2026), tabla CORRECCIONES_TANDA6 en database.py. El MHI
  cambia menos de 0,1 puntos. La verificación contra VPLanet del bloqueo de TRAPPIST-1 e se repitió con
  la masa nueva (1948,5 años VPLanet, 1949,0 la fórmula y el motor: 0,02-0,03 %).
  (2) Dínamo observado: Mercurio, Tierra, Júpiter, Saturno, Urano y Neptuno tienen campo global medido
  hoy. El interruptor de Elsasser con el campo de superficie (calibrado con la Tierra) daba por apagados
  a Mercurio, Saturno, Urano y Neptuno y hacía caer su campo a ~1 % en 5 Gyr sin razón física. Con
  "dinamo_observado" el motor los trata como dínamo activo (supuesto documentado; exoplanetas sin
  cambio). La predicción de la magnetopausa no cambia (se mide al inicio). MHI a 5 Gyr: Saturno 60,7 ->
  62,6; los demás igual.
- **Auditoría de datos, tanda 4: radios (18-dic-2026):** Kepler 22 b (1,32 -> 2,1 R⊕) y Kepler 69 c
  (1,35 -> 1,71 R⊕), que transitan, pasan al radio del NASA Exoplanet Archive (tabla
  RADIOS_CORREGIDOS_NASA en database.py). El MHI no cambia: la magnetopausa se mide en radios del
  planeta. Sí cambian las mareas. Pruebas: 118 pasan, 8 se saltan.
- **Dos planetas nuevos: la base vuelve a 47 (18-dic-2026):** se agregaron Gliese 12 b y
  LHS 1140 b, con sus estrellas, tomados del NASA Exoplanet Archive (tabla pscomppars,
  18-dic-2026): masa, radio, semieje y excentricidad del planeta; masa, Teff y
  luminosidad de la estrella. Reponen los 2 duplicados quitados en la auditoría. Gliese 12 b
  (0,95 M⊕, 0,93 R⊕, 1,62 veces la insolación terrestre) cae en la zona "caliente"; LHS 1140 b
  (5,6 M⊕, 1,73 R⊕, 0,43) en la conservadora. La excentricidad de Gliese 12 b (0,24) está poco
  restringida. Las pruebas existentes pasan con los dos planetas (118 pasan, 8 se saltan).
- **Validación separada en entradas y predicciones (9-dic-2026):** una
  revisión tipo consultor señaló que la tabla de validación mezclaba
  datos de entrada con predicciones. Las condiciones iniciales de
  `database.py` son los valores de hoy (a, e, rotación y campo), así que
  las 23 comparaciones de `validacion.py` devuelven su propia entrada. Ahora
  cada una muestra el valor inicial y su tipo («entrada» o «predicción»),
  la pantalla se llama «Prueba de consistencia» y dice que hay 0
  predicciones independientes. No cambia ningún cálculo del motor. Prueba
  nueva: `test_tipos_de_prueba_entrada_y_prediccion`.
- **Calibración comprobada Tierra-Luna (10-dic-2026):** se revisó si el
  alejamiento de la Luna y el alargamiento del día servían como predicciones
  independientes. No sirven: la fricción de marea de la Tierra (k2 = 0,3,
  Q = 12) se fijó con el láser lunar, que mide justamente el alejamiento. La
  pantalla de validación los muestra aparte como "calibración comprobada":
  3,71 cm/año contra 3,82 (−3 %) y 2,31 ms/siglo por mareas (Luna 2,05 + Sol
  0,26) contra 2,3; y como límite declarado, 2,31 contra 1,78 ms/siglo
  observados (+30 %), porque el motor no modela el rebote posglacial ni el
  acople núcleo-manto. Fuentes: Pavlov, Williams y Suvorkin 2016; Stephenson,
  Morrison y Hohenkerk 2016. Prueba nueva: `tests/test_calibracion_tierra_luna.py`.
- **Auditoría de datos contra la NASA, tanda 2 (10-dic-2026):** se corrigieron
  al valor del NASA Exoplanet Archive los semiejes que diferían más de 25 %, más
  Kepler-186 f y Kepler-1649 c. La corrección está escrita como tabla
  (`SEMIEJES_CORREGIDOS_NASA`, valor viejo y nuevo) y cada planeta corregido
  lleva `fuente_a`. En esta versión: HD 40307 g 0,22 → 0,60 UA (MHI 56 → 96),
  K2-3 d 0,12 → 0,2014 (58,9 → 87,4), GJ 180 b 0,12 → 0,092, GJ 422 b 0,15 →
  0,111, K2-18 c 0,15 → 0,060, Kepler-186 f 0,39 → 0,432 y Kepler-1649 c 0,06 →
  0,0649 (estos cinco siguen en 56 y 96). Los cambios de MHI se deben a que la
  magnetopausa cruza el umbral de 5 radios del término escudo. Con el semieje de
  la NASA, GJ 180 b queda fuera de la zona habitable (demasiado caliente) y
  HD 40307 g dentro de la conservadora. Pruebas actualizadas en
  `tests/test_auditoria_datos_dic2026.py` y `tests/test_zona_habitable.py`.
- **Auditoría de datos contra la NASA, tanda 1 (10-dic-2026):** se compararon
  los planetas con el NASA Exoplanet Archive (tabla pscomppars: semieje, masa,
  radio y masa de la estrella, revisando los límites superiores). En esta
  versión: se quitaron dos duplicados, Luyten_b (la estrella de Luyten es GJ 273,
  mismo planeta que GJ_273b) y EPIC_201912552b (es K2-18 b, con semieje y
  estrella equivocados), con sus estrellas; la base pasa de 47 a 45 planetas. Los
  planetas que no figuran en el archivo o fueron refutados (Barnard_b, candidato
  de 2018; Gliese_832c; Tau_Ceti_e; HD_85512b) NO se borran: quedan con
  `fuente_orbital = "no_confirmado"` (Tier C), el motivo en
  `PLANETAS_NO_CONFIRMADOS` y un aviso en la app. Los semiejes distintos a la
  NASA (HD 40307 g, K2-3 d, GJ 180 b, GJ 422 b, K2-18 c, Kepler-186 f,
  Kepler-1649 c) siguen sin cambiar hasta decidirlos uno por uno. Pruebas
  nuevas: `tests/test_auditoria_datos_dic2026.py`.
- **Zona habitable (10-dic-2026):** nuevo `zona_habitable.py` con Kopparapu
  et al. 2014 (bordes conservador y optimista; el interno depende de la masa del
  planeta). No toca la simulación ni el MHI. Usa Teff y L medidas del NASA
  Exoplanet Archive, con referencia por estrella, en vez de la luminosidad que
  el motor estima por masa (error de −54 % a +154 %). Comprobado con el Sol
  (0,95-1,676 UA, lo publicado) y con la dependencia de masa del resumen del
  artículo. La app avisa cuando el semieje de la base difiere del de la NASA y
  señala duplicados, el Barnard b refutado y planetas que no figuran en el
  archivo; la base NO se corrigió (decisión pendiente, cambia resultados
  publicados). Pruebas nuevas: `tests/test_zona_habitable.py`.
- **Bloqueo por mareas (10-dic-2026):** nuevo `bloqueo_marea.py`, sin física
  nueva: usa el mismo torque de marea estelar del motor (Hut 1981, CPL de
  magnitud fija) y su misma regla de bloqueo. Da el tiempo hasta el bloqueo con
  la fórmula cerrada t = I·|ω0 − n|/τ0 para la rotación de la base, 10 h y 24 h,
  y detecta el bloqueo en la simulación. Verificado contra VPLanet 2.5.36 (EqTide,
  CPL) en TRAPPIST-1 e desde 24 h: 2168,0 años VPLanet, 2168,6 la fórmula y 2169,0
  el motor (`verificacion/vplanet_bloqueo/`). En 5 Gyr se bloquean 40 de los 47
  planetas (los 6 más cercanos a su estrella, a su órbita final porque migra).
  Cuidados declarados en la app: k2/Q genérico (0,015 rocosos, 1e-5 gigantes) y
  rotación inicial de los exoplanetas supuesta en `database.py`; Mercurio tiene
  la marea apagada a propósito (resonancia 3:2 no modelada). Pruebas nuevas:
  `tests/test_bloqueo_marea.py`.
- **Margen al umbral del escudo del MHI (10-dic-2026):** al medir el factor de
  compresión f = 2 en los 47 planetas (sube el radio de la magnetopausa 26 %)
  se vio que el término escudo del MHI es un escalón en 5 R_p: 40 planetas no
  cambian, pero 6 exoplanetas con la magnetopausa entre 4 y 5 radios (K2-18 b,
  K2-18 c, HD 40307 g, HD 85512 b, K2-3 d y Barnard b) saltarían de 56 a 93-99
  puntos. Decisión: NO aplicar f = 2 (cambiaría cifras publicadas sin una mejora
  concluyente en la validación) y mostrar la sensibilidad: `calcular_mhi()`
  devuelve `r_mp_mediana`, `umbral_r_mp` y `cerca_umbral_escudo`, y la app
  muestra la magnetopausa típica y un aviso para esos planetas. No cambia
  ningún puntaje. Pruebas nuevas: `tests/test_mhi_margen.py`.
- **Primeras predicciones independientes: magnetopausa (10-dic-2026):** se
  compara el radio de la magnetopausa que el motor YA calcula (R_m_norm, el
  que usan el MHI, el detector de eventos y el Mapa MHI) con el tamaño de la
  magnetosfera medido por naves (Kivelson y Bagenal, Encyclopedia of the Solar
  System, Tabla 7.1, comprobada sobre el PDF). No se agregó fórmula nueva ni se
  cambió ningún dato: un borrador externo proponía un módulo aparte con otro
  número y escalar la densidad del viento, pero el motor ya la escala con la
  distancia y eso habría duplicado la magnetopausa. Criterio fijado antes:
  dentro del rango o a menos de 30 % del típico. Aprueban 4 de 6; fallan
  Júpiter y Saturno. Pendiente de decisión: el factor de compresión f = 2 de
  libro (subiría el radio 26 % y cambiaría el MHI y cifras publicadas), y el
  valor de relleno 1,0 al inicio de la serie R_m_norm, que entra en el
  promedio de tiempo protegido del MHI (efecto despreciable). Prueba nueva:
  `test_magnetopausa_predicciones_independientes`.
- **Verificación cruzada con VPLanet en el repositorio (9-dic-2026):** el caso
  de Io (calor de marea y amortiguamiento de la excentricidad, VPLanet 2.5.36,
  EqTide CPL) pasa a `verificacion/vplanet_io/`, con su prueba
  (`tests/test_verificacion_vplanet.py`, se salta sin `vplanet`) y en la
  integración continua. Repetido con el motor 5.2.3: 0,002 % en el calor
  inicial, ≤ 0,013 % en la excentricidad y ≤ 0,037 % en el calor durante
  77 mil años. La pantalla de validación lo muestra aparte, como verificación
  de la implementación, no como predicción.
- **Ruta de Aprendizaje:** 8 de las 15 etapas mandaban a módulos que solo
  están en STANDARD/PRO (Catálogo de Sistemas, N-cuerpos, Disco
  Protoplanetario, torque atmosférico de Venus). Se reemplazaron por
  actividades con los modos de la versión libre; cada una se corrió y se
  comprobó que da el resultado que describe. Prueba nueva:
  `tests/test_rutas_version_libre.py`.
- **Educación:** los 10 ejercicios que usan módulos de STANDARD/PRO se marcan
  con 🔒 y un aviso. Dos ejercicios nuevos de nivel Científico (lectura
  crítica del Mapa MHI e incertidumbre con Monte Carlo).
- **README en inglés** (el español pasa a `README.es.md`) y actividades para
  clase con resultados esperados (`docs/ACTIVITIES.md`, `docs/ACTIVIDADES.md`).
- **GitHub Actions:** las pruebas corren en Python 3.10, 3.11, 3.12 y 3.13.

## v5.2.3 — Interfaz bilingüe (nov-2026)

- Interfaz en español e inglés; el idioma elegido se conserva al recargar la página.
- README actualizado (qué es y qué no es, límites conocidos), `CITATION.cff` y pruebas automáticas en GitHub Actions.

## v5.2.2 — Auditoría del motor (oct-2026)

Revisión completa del motor (`engine.py`, módulos opcionales, base de
datos) con barrido de los 300 planetas antes y después. Todas las
correcciones llevan el comentario `AUDITORIA oct-2026` en el código y un
test en `tests/test_auditoria_oct2026.py` (20 tests nuevos; la suite
completa pasa 90/90 y `validacion.py` da los mismos resultados que antes).

- **Migración orbital (grave):** dependía del paso dt y estrellaba a 91 de
  300 planetas. Reescrita como marea en la estrella con integración exacta
  (ver MARCO_TEORICO §6.1). Q'* = 1e7 por defecto.
- **Rotación cerca de la sincronía (grave):** la marea estelar hacía oscilar
  ω_p alrededor de n; el período final de TRAPPIST-1 e salía 14 d, 80 d o
  retrógrado según dt. Ahora se fija en la sincronía al cruzarla.
- **`se_estrello`:** umbral fijo de 0.01 UA reemplazado por el radio
  estelar o el límite de Roche (lo que sea mayor).
- **Atmósfera:** el flujo XUV se escalaba con a⁻⁴ en vez de a⁻², y el valor
  por defecto era 200 veces el documentado. El torque atmosférico volvía a
  la masa inicial tras perder la atmósfera.
- **MHI:** se quitó la penalización por oblicuidad < 5° (sin base física).
- **Datos corregidos** (Wikipedia / arXiv 1706.00509): GJ 1132 b, LHS 475 b,
  GJ 3293 b, HD 27894 b, c y d.
- **Interfaz:** el modelo térmico del núcleo se marca como EXPERIMENTAL
  (tiene errores de física conocidos, pendiente de rediseño).

Pendientes documentados (no cambian los resultados por defecto del Sistema
Solar): modelo térmico, calor por oblicuidad ∝ e², edad de la estrella no
usada, diagnósticos registrados un paso tarde, normalización del
decaimiento XUV, convenciones de oblicuidad de Saturno/Neptuno/Urano,
estrellas duplicadas, GJ 180 b.

---

## v5.2.1 — Correcciones previas a la venta (28-09-2026)

- **Detector de eclipses (N-cuerpos):** antes reportaba cada Luna nueva y
  llena como eclipse (49 en 2 años) porque solo miraba el plano x-y. Ahora,
  con posiciones 3D reales (laboratorio 14, JPL Horizons en el plano de la
  eclíptica) exige la latitud eclíptica de la Luna dentro de los límites
  eclípticos (±1,5° solar, ±1,1° lunar) y detecta la Luna nueva/llena por
  cambio de signo entre cuadros. Verificado con una órbita lunar analítica
  inclinada 5,145° y regresión nodal de 18,6 años: 2,3 solares y 1,9
  lunares por año (4,2 en total; la realidad es 4 a 7). En sistemas
  coplanares (armados desde la base de datos) ya no se inventan eclipses:
  se listan como "Luna nueva / Luna llena (alineación en el plano)".
- **Enlaces:** la app y el add-on apuntaban a solariscore.com (dominio que
  no es del proyecto); ahora a solariscore.com.co.
- **Paquete del cliente:** `build_exe.py` ahora incluye `documentacion/`
  (manual y licencia de uso) y un README con requisitos, activación y el
  aviso de SmartScreen.
- **Documentación:** requisitos del sistema, qué pasa al vencer la
  licencia, precios nuevos (Standard $39 y Pro $79, licencia de 2 años, precio de lanzamiento),
  y aclaración de qué mide `validacion.py` (consistencia, no predicción).
- **Nuevo:** `docs/LICENCIA_DE_USO.md` (términos para el cliente, borrador).

## v5.2 — Release comercial Pro (septiembre 2026)

Detalle completo, con verificación de cada punto, en
`NOTAS_DE_REVISION_v5.2.md`. Resumen:

- `video_mpl.py`: la generación de video fallaba siempre (crítico).
- `exportar_video.py` + `video_mpl.py`: la oblicuidad llega al video.
- Donut/tabla de MHI reconciliados con el total mostrado.
- Caché de video con clave completa.
- `engine.py`: corregida la corrupción de estado global compartido (crítico).
- Modo Sintético: 4 mejoras + luna personalizada.
- Urano/Neptuno resueltos (dos causas distintas).
- Módulos nuevos: disco protoplanetario (Fase 2) + Modificador de sistemas (BETA).
- Limpieza del paquete: se quitan cachés, pruebas sueltas de fases
  anteriores, `catalogo_exoplanetas_ui.py` (no conectado) y
  `RESUMEN_FASES.txt` (vacío).
- Versión pública (`app_streamlit.py`) alineada a 5.2.

---

## v5.1.1 — Parche de consistencia (hallado durante revisión de MHD-INT Pro)

- `exportar_video.py`: el esquema JSON para IAs de video (definido jul-2026,
  antes de que existiera oblicuidad como variable dinámica) nunca incluía
  `eps_deg` por punto. Cualquier consumidor externo del JSON (Manim,
  Blender, Sora, o la Capa 1 de video de MHD-INT Pro) recibía oblicuidad
  como 0.0 constante sin ninguna señal de que el dato faltaba. Se agrega
  `eps_deg` por punto y `eps_conocido` en `meta`.
- `habitabilidad.py`: `calcular_mhi()` aplicaba la penalización de
  oblicuidad (-20 pts) de forma interna antes de retornar `mhi_total`, sin
  exponerla como componente. Cualquier visualización que graficara los 4
  componentes pesados (escudo/campo/órbita/marea) sumaba más que el
  `mhi_total` mostrado, sin forma de reconciliar la diferencia. Se agregan
  `mhi_bruto` y `penalizacion_obl_pts` al dict de retorno.
- Ninguno de los dos cambios altera el cálculo físico ni el valor final de
  `mhi_total` — son estrictamente de exposición de datos que ya existían
  internamente. `validacion.py` sigue en verde.

## v5.1 — Dinámica de oblicuidad

- Se incorpora la evolución de la oblicuidad planetaria (ángulo axial)
  como variable dinámica del sistema, acoplada a la disipación de marea
  y al torque estelar.
- **Principio de datos establecido:** para exoplanetas sin oblicuidad
  medida u observacionalmente restringida, el modelo NO asigna un valor
  por defecto arbitrario. El campo se deja explícitamente marcado como
  "no disponible" en vez de rellenarse con una estimación no verificable
  — lección aplicada directamente del cierre del proyecto TUM, donde
  variables sin sustento observacional contaminaron la validación.
- Pendiente: definir el tratamiento de UI para exoplanetas sin este dato
  (Ferrari UI).

## v5.0 — Acoplamiento atmósfera/manto-núcleo

- `atmosfera.py`: modelo de escape atmosférico (fotoevaporación / escape
  hidrodinámico impulsado por flujo XUV estelar).
- `termica.py`: se fusiona el modelo térmico simple del núcleo (v4.2) con
  un factor de acoplamiento núcleo-manto tipo *stagnant-lid* (Korenaga,
  2008), diferenciando régimen tectónico móvil (Tierra) vs. estancado
  (Venus/Marte).
- **Limitación conocida y documentada:** el motor invoca `termica.py`
  con luminosidad estelar fija en 1.0 L☉ para todas las estrellas, ya
  que `database.py` aún no tiene un modelo de luminosidad por tipo
  espectral. Esto es razonable para estrellas G/K pero sobreestima la
  temperatura superficial (y por tanto Q_CMB) en enanas M. Queda anotado
  en el código como pendiente, no oculto.

## v4.2 — Núcleo térmico y generación de dínamo

- Se introduce `termica.py` (versión inicial): modelo 1D de evolución
  térmica del núcleo, número de Reynolds magnético (Rm), y campo
  magnético generado vía ley de escala de Christensen (2009).
- Umbral de Elsasser recalibrado empíricamente contra la Tierra tras
  detectar que era inalcanzable con los valores de dipolo superficial
  reales de la base de datos.

## v4.1 — Baseline validado (4 cuerpos)

- Auditoría 2026-07-22 detecta y corrige dos bugs de signo de exponente
  que afectaban la mayoría de la base de datos de planetas:
  - `w_estrella`: 23 de 47 planetas con el signo del exponente invertido
    (ej. `2.9e6` en vez de `2.9e-6`), lo que invertía el signo del
    torque magnético calculado en `numba_functions.py`.
  - `B_p_inicial`: 36 de 47 planetas con el mismo bug (ej. `3.1e5 T` en
    vez de `3.1e-5 T` para la Tierra).
- Tras la corrección, `validacion.py` confirma que el campo magnético
  inicial de Tierra y Júpiter coincide con los valores reales
  (0.31 G y 4.2 G respectivamente).
- `tau_dipolo` corregido de 1000 Gyr a 1.2 Gyr (error de varios órdenes
  de magnitud en la constante de decaimiento del dipolo).
- Se detecta y corrige que la evolución estelar (`stellar_evolution.py`)
  nunca era invocada durante la simulación principal.
- Se reconecta el Índice de Habitabilidad Magnética (MHI), que estaba
  desconectado de la app de Streamlit.
- Validación baseline: error <0.45% contra datos observacionales en
  4 cuerpos del Sistema Solar (Tierra, Venus, Marte, Júpiter).

## v3.3 – v3.6 — Mejoras físicas incorporadas

- Torque de marea estelar (Hut, 1981).
- Fórmula mejorada de resistencia óhmica (R_ohm).
- Paso de tiempo adaptativo tipo CFL.
- Rotación retrógrada de Venus documentada como fuera del alcance del
  modelo (requiere mareas térmicas atmosféricas, Correia & Laskar,
  2001) y excluida explícitamente de las validaciones correspondientes
  en vez de forzarse a coincidir artificialmente.

## v3.2 — Baseline inicial

- 48 cuerpos simulados, error <0.45% en validación del Sistema Solar.
- Primera versión estable tras el cierre del proyecto TUM.

---

## Nota sobre el índice ZHM/Imo de habitabilidad

Sigue siendo un ítem abierto documentado: ninguna fórmula probada logró
separar de forma confiable los colapsos de tipo "Júpiter caliente" de
los candidatos habitables en zona de enana M. Se mantiene como
heurística de respaldo el umbral B > 0.3 G, explícitamente señalado
como aproximación, no como resultado derivado.
