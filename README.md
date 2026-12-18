# MHD-INT — free edition

*English · [Español](./README.es.md)*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24792175.svg)](https://doi.org/10.5281/zenodo.24792175)
[![tests](https://github.com/rodneymora94965/MHD-INT_Pro_v5.2/actions/workflows/tests.yml/badge.svg)](https://github.com/rodneymora94965/MHD-INT_Pro_v5.2/actions/workflows/tests.yml)

MHD-INT is an interactive simulator for teaching how a planet's orbit, rotation
and magnetic field evolve together under the influence of its star. It couples
orbital and tidal evolution, magnetic and tidal torques, a magnetic-field
decay/dynamo model, optional atmospheric escape and axial-tilt evolution, and
summarizes each run with an exploratory **Magnetic Habitability Index (MHI)**.
The interface is bilingual (Spanish and English) and built with Streamlit.

**Author:** Roney Rigg Mora · Solaris Core, Cartago, Costa Rica
([ORCID 0009-0009-4912-3435](https://orcid.org/0009-0009-4912-3435))
**Version:** 5.2.3 · **License:** AGPL-3.0 — see [`LICENSE`](./LICENSE)

## Who it is for

- **High-school and introductory university students**, who change one
  parameter at a time (field, eccentricity, distance) and see the consequence
  over billions of years.
- **Teachers**, who get ready-made learning paths, exercises at three levels
  and classroom activities with expected results.
- **Advanced students**, who can run parameter sweeps, Monte Carlo
  sensitivity analyses and read the model critically against its documented
  limits.

## What it is and what it is not

MHD-INT is a tool to explore and teach relationships between orbit, rotation,
tides and magnetic fields, and to compare planets. It is **not** a predictive
research code. The MHI is an index defined by this project, not an established
metric in the literature, and it does not replace a habitability study (see
[Limitations](#what-is-validated-and-what-is-not)).

## What this edition includes

- The complete physics engine (`engine.py`, `numba_functions.py`,
  `atmosfera.py`, `termica.py`, `stellar_evolution.py`, `habitabilidad.py`).
- The interface (`app_streamlit.py`) with nine modes: **Learning Path**,
  **Education** (theory, illustrated glossary, exercises at three levels),
  **Simulation**, **Synthetic** (design your own planet), **MHI Map**,
  **Sensitivity** (Monte Carlo and parameter sweeps), **Validation**,
  **Photo Library** and **Glossary**.
- A database of **47 bodies**: the 8 Solar System planets and 39 exoplanets
  with mass, radius and orbit taken from their publications.
- Automated tests (`tests/`).

The three learning paths (high school, university, scientist; five stages
each) can be completed entirely with this edition. A few exercises in the
Education mode use modules that exist only in the paid STANDARD/PRO editions
(N-body, system catalog, protoplanetary disk); they are marked 🔒 in the app.
The paid editions are distributed separately at <https://solariscore.com.co>;
nothing in this repository requires them.

## Installation

Requirements: Python 3.10–3.13 on Windows, macOS or Linux. The test suite
runs on Python 3.10, 3.11, 3.12 and 3.13 (Linux) in GitHub Actions; the app
is used day to day on Windows. Dependencies are listed in
[`requirements.txt`](./requirements.txt): numpy, pandas, numba, streamlit,
plotly, altair, matplotlib, reportlab and pytest.

```bash
git clone https://github.com/rodneymora94965/MHD-INT_Pro_v5.2.git
cd MHD-INT_Pro_v5.2
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app_streamlit.py
```

The app opens in the browser at `http://localhost:8501`. Choose **EN** in
the sidebar, or open `http://localhost:8501/?lang=en`. The first simulation
takes a few extra seconds while Numba compiles the engine.

## Quick start

1. Open **Learning Path**, choose *High school* and follow stage 1.
2. Or open **Simulation**, pick a planet (Earth, Mars, Venus…) and press
   **Simulate**. The result shows the final orbit, rotation and field, the
   MHI and its four components, and plots of every variable over time.
3. Open **Synthetic** to design a planet from scratch (mass, radius,
   distance, field, eccentricity, star type, axial tilt).

The engine can also be used from Python, without the interface:

```python
from engine import simular_planeta
from habitabilidad import calcular_mhi

for planet in ["Tierra", "Marte", "Venus"]:          # database keys are in Spanish
    r = simular_planeta(planet, t_max_gyr=5.0, dt_yr=10000)
    mhi = calcular_mhi(r)
    print(f"{planet:8s} MHI = {mhi['mhi_total']:5.1f}   B_final = {r.resumen_dict()['B_final_gauss']:.3g} G")
```

Expected output (about 30 s): Earth 88.6, Mars 20.7, Venus 25.6. Source code
identifiers and database keys are in Spanish (`Tierra` = Earth,
`Marte` = Mars); the interface and the educational content are translated.

## Classroom activities

[`docs/ACTIVITIES.md`](./docs/ACTIVITIES.md) has three activities ready to
use with this edition (beginner, intermediate, advanced), each with the
results students should obtain. A Spanish version is in
[`docs/ACTIVIDADES.md`](./docs/ACTIVIDADES.md).

## Tests

```bash
python -m pytest
```

Some tests are skipped because they use planets present only in the full
300-planet database; this is expected. The same suite runs on every push in
GitHub Actions.

## What is validated and what is not

- `validacion.py` (also the **Validation** mode) compares six Solar System
  bodies against their present-day values. It starts from those values, so it
  is a **consistency check**, not an independent prediction. Each comparison
  now states its type and the initial value: today all 23 are *inputs*
  returned by the model.
- **First independent predictions (magnetopause):** the dayside magnetopause
  radius the engine already computes (the one the MHI uses) is compared with the
  magnetosphere sizes measured by spacecraft (Kivelson & Bagenal, Encyclopedia of
  the Solar System, Table 7.1). None of those measurements goes into the
  simulation. With a criterion set beforehand (inside the measured range or within
  30% of the typical value), **4 of 6 pass**: Mercury, Earth, Uranus and Neptune.
  Jupiter (35 vs 63–93 radii) and Saturn (16 vs 22–27) fail: the pressure-balance
  formula underestimates there, as the same source warns.
- The MHI "shield" term is a step at 5 planetary radii: planets whose
  magnetopause sits near that value (6 exoplanets today, including K2-18 b) can
  move by up to 40 points with a 26% change in the radius; the app flags them.
- **Verification against another code:** Io's tidal heating and eccentricity
  damping match VPLanet 2.5.36 (EqTide, CPL) within 0.04 % over 77,000 years
  (`verificacion/vplanet_io/`, rerun in CI). This checks that the tidal theory is
  implemented correctly, not that the model predicts the Solar System.
- **Calibration check, Earth-Moon:** the Moon's recession (3.71 cm/yr vs 3.82
  from lunar laser ranging) and the tidal length-of-day increase (2.31 vs
  2.3 ms/century) match, but they are not predictions: Earth's tidal friction was
  set from the same laser data. The observed increase is 1.78 ms/century; the
  engine gives 30% more because it does not model post-glacial rebound.
- **Tidal locking:** the time for a planet to end up with the same face toward
  its star (TRAPPIST-1 e from a 24 h rotation) matches VPLanet within 0.05%,
  both with a closed formula using the engine's own torque and with the full
  simulation (`verificacion/vplanet_bloqueo/`). The app shows the locking time
  for several initial rotations, because no exoplanet's initial rotation is
  known, and the tidal friction (k2/Q) is a generic value, not measured.
- **Habitable zone:** from Kopparapu et al. (2014), using each star's measured
  temperature and luminosity (NASA Exoplanet Archive), not the engine's
  mass-based estimate. For the Sun it gives the published limits (0.95-1.676 AU).
  The app warns when the database semi-major axis differs from NASA's.
- **Data audit (Dec 2026):** the database was checked against the NASA Exoplanet
  Archive. Two duplicates were removed and two well-measured planets were added
  (Gliese 12 b and LHS 1140 b), so there are still 47; planets that are
  refuted or not listed in the archive are kept but marked "unconfirmed"
  (Tier C), with a warning in the app.
- No exoplanet result has been validated quantitatively against observations.
- The core thermal model is marked **EXPERIMENTAL** and is off by default.
- Atmospheric escape is not coupled to the magnetic field strength: the MHI
  must not be read as "the field protects the atmosphere".
- The obliquity term of the MHI is a step penalty (−20 points above 60°), a
  modeling choice rather than a continuous physical law.

The theory, with equations and known limitations, is in
[`docs/MARCO_TEORICO.md`](./docs/MARCO_TEORICO.md); the change log in
[`docs/CAMBIOS.md`](./docs/CAMBIOS.md); the full user manual (all editions,
paid modules marked "exclusivo Pro") in
[`docs/MANUAL_USUARIO.md`](./docs/MANUAL_USUARIO.md). These three documents
are currently in Spanish.

## Getting help, reporting problems, contributing

- **Questions and bug reports:** open an issue at
  <https://github.com/rodneymora94965/MHD-INT_Pro_v5.2/issues>, in English or
  Spanish. Please include your operating system, Python version, the mode you
  were using and the parameters.
- **Support by email:** soporte@solariscore.com.co
- **Contributing:** read [`CONTRIBUTING.md`](./CONTRIBUTING.md) (in Spanish).
  In short: open an issue before large changes; changes to the physics must
  cite a scientific source; new database rows must come from a verifiable
  source. Bug reports, documentation fixes and new classroom activities are
  welcome now. Code contributions will require a Contributor License
  Agreement, because the project is dual-licensed (AGPL-3.0 and commercial);
  until its legal text is ready, external code pull requests are on hold.

## How to cite

Rigg Mora, R. (2026). *MHD-INT: educational simulator of planet–star
interaction* (version 5.2.3) [Software]. Zenodo.
https://doi.org/10.5281/zenodo.24792175

See also [`CITATION.cff`](./CITATION.cff).

## License

AGPL-3.0 — see [`LICENSE`](./LICENSE). Commercial licensing terms for the
paid editions are in
[`TERMINOS_DE_LICENCIAMIENTO.md`](./TERMINOS_DE_LICENCIAMIENTO.md).
