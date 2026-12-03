# Classroom activities with the free edition

*English · [Español](./ACTIVIDADES.md)*

Three activities that use only the free edition of MHD-INT. Each one lists the
steps, the results students should obtain with version 5.2.3 and questions for
discussion. Times are for the simulations only, measured on an ordinary
2-core computer; the first run of a session adds a few seconds while Numba
compiles the engine.

Start the app with `streamlit run app_streamlit.py` and choose **EN** in the
sidebar.

---

## 1. Beginner — Why is Earth's index so different from Mars's and Venus's?

**Level:** high school or introductory university · **Time:** 30–40 min
(each simulation takes about 10 s)

**Goal:** see that a planet's magnetic field over time, and not only its
distance from the Sun, separates the three rocky neighbours in the MHI.

**Steps**

1. Before simulating, each student ranks Earth, Mars and Venus from highest to
   lowest MHI and writes down why.
2. Open **Simulation**, choose *Earth*, leave the defaults (5 Gyr, step
   10 000 years) and press **Simulate**. Write down the MHI, the final field
   (`B_final_gauss`) and the four MHI components.
3. Repeat with *Mars* and *Venus* without changing anything else.
4. Compare with the prediction from step 1.

**Expected results**

| Planet | MHI | Final field |
|---|---|---|
| Earth | 88.6 | 0.297 G |
| Venus | 25.6 | 0.0001 G (floor value) |
| Mars | 20.7 | 0.0001 G (floor value) |

**Discussion**

- Venus is closer to the Sun than Earth and Mars is farther, yet both score
  low. What do they have in common? (No active dynamo, so no shield and no
  active field for most of the run.)
- The shield and the active field weigh 70 % of the MHI (see **Education →
  Theoretical Framework → MHI formula**). Is that a choice of the model or a
  law of nature?

**What this activity does not show:** the MHI is an index defined by this
project. It does not measure whether a planet is habitable, and atmospheric
escape is not coupled to the field.

---

## 2. Intermediate — Does tidal heating follow Q ∝ e²?

**Level:** university · **Time:** 30 min (each simulation takes about 10 s)

**Goal:** test a scaling law from the theory against the simulator.

**Steps**

1. Read **Education → Theoretical Framework → Tidal heat (Q)**.
2. Predict: if the eccentricity goes from 0.01 to 0.5, by what factor should
   the tidal heating grow if Q ∝ e²? (Answer: (0.5 / 0.01)² = 2500.)
3. Open **Synthetic**, leave every default and set the initial eccentricity to
   **0.01**. Simulate and write down `Q_tidal_final_watts`.
4. Repeat with eccentricity **0.5**.
5. Compute the ratio between the two values.

**Expected results**

| Initial eccentricity | Q_tidal_final_watts | MHI |
|---|---|---|
| 0.01 | 8.37 × 10⁵ W | 65.4 |
| 0.5 | 2.17 × 10⁹ W | 46.0 |

The ratio is about **2600**, close to the 2500 predicted by Q ∝ e². The
difference is expected: Q ∝ e² is the small-eccentricity approximation, and
e = 0.5 is no longer small.

**Discussion**

- Why does the MHI drop when the eccentricity rises? Which of the four
  components changes?
- The synthetic planet keeps its eccentricity almost unchanged over 5 Gyr at
  1 AU. Repeat at 0.05 AU around a K5V star: what happens to the
  eccentricity, and why?

---

## 3. Advanced — What really controls the MHI?

**Level:** advanced university or thesis · **Time:** 60–90 min

**Goal:** read a model critically: find which inputs drive the index and
which design choices are behind it.

**Part A — map (about 1 min at resolution 6, 3 min at resolution 10)**

1. Open **MHI Map**. Base planet *Earth*, distance 0.5–2 AU, initial field
   0–2 G, resolution 6, time 5 Gyr. Press **Generate map**.
2. Describe the map: which variable changes the MHI more in this region,
   distance or initial field?

Expected: the map is organized by the initial field, not by distance. With
no initial field the MHI is 25 at every distance; from about 0.4 G upward it
is 95 at every distance. Only near 0.2 G (visible at resolution 10) does the
distance matter, between 42 and 65.

**Part B — axial tilt (10 runs of about 10 s)**

3. Open **Synthetic** and simulate the default planet with initial axial tilt
   0°, 10°, 20° … 90°. Write down the MHI of each run.

Expected: the MHI is 65 from 0° to 60° and drops to 45 from 70° on. The
change is a step, not a curve.

**Part C — uncertainty (30 samples: about 1.5 min; 100 samples: about 4.5 min)**

4. Open **Sensitivity**, choose *Earth*, analysis *Basic*, and run it.
   The tool varies k2/Q and the core density at random.
5. Find the median and the range of `B_final_gauss` in the table, and the
   parameter values of the samples that fall far from the median.

Expected with 100 samples: median 0.297 G, most samples between 0.296 and
0.297 G, and a few outliers down to about 0.017 G.

**Discussion**

- Why does the distance barely matter in Part A? Look at the MHI formula:
  which component would depend on distance, and how much does it weigh?
- Find the obliquity rule in `habitabilidad.py`. Is a −20-point step above
  60° a physical result or a modeling decision? How would you justify or
  replace it?
- What does Part C say about trusting a single run with default parameters?

**From Python:** the same experiments can be scripted with
`engine.simular_planeta`, `mapa_mhi.generar_mapa_mhi` and
`sensibilidad_runner.analisis_sensibilidad`; see the quick-start example in
the [README](../README.md).
