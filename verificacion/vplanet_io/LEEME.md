# Verificación cruzada MHD-INT vs VPLanet: marea en Io

*Medido el 9 de diciembre de 2026 con MHD-INT 5.2.3 y VPLanet 2.5.36 (EqTide, modelo CPL).*

Mismo caso en los dos programas: Io alrededor de Júpiter, k2/Q = 0,015, e = 0,0041, a = 421 700 km, rotación síncrona.

| Qué | VPLanet | MHD-INT (funciones del motor) | Diferencia |
|---|---|---|---|
| Calor de marea inicial | 9,333 × 10¹³ W | 9,333 × 10¹³ W | 0,002 % |
| Excentricidad durante 77 mil años (medio tiempo de amortiguamiento) | 0,00410 → 0,00249 | igual | ≤ 0,013 % |
| Calor de marea durante esos 77 mil años | baja a 3,4 × 10¹³ W | igual | ≤ 0,037 % |

`verificar_io.py` lo reproduce: corre VPLanet, integra la excentricidad con `calcular_de_dt_numba` de MHD-INT y compara el calor con `calcular_calor_marea_numba`. Falla si alguna diferencia pasa de 0,1 %. La prueba `tests/test_verificacion_vplanet.py` lo corre si `vplanet` está instalado (`pip install vplanet`).

## Cómo leerlo (sin exagerar)

- **Verifica la implementación, no la física.** Los dos programas usan la misma teoría de mareas de desfase constante (CPL) en el límite síncrono. Que coincidan al 0,04 % dice que MHD-INT la programó bien, no que la teoría sea exacta ni que el modelo prediga el Sistema Solar.
- Para aislar la marea en Io, a Júpiter se le puso una marea despreciable (k2 = 1e-12). Con la marea de Júpiter, VPLanet también cambiaría la órbita; MHD-INT no modela esa parte.
- **Ninguno de los dos incluye la resonancia con Europa y Ganímedes**, que es lo que mantiene la excentricidad de Io en la realidad. Sin ella, la excentricidad se apagaría en unos 150 mil años.
- k2/Q = 0,015 es el valor medido por astrometría (Lainey et al. 2009); con él, 9,3 × 10¹³ W es del orden del calor que se observa en Io.
- Prueba la función de marea con su propio paso de integración (100 años), no la simulación completa `simular_planeta`.

VPLanet: Barnes et al. 2020, PASP 132, 024502 (licencia MIT). Esta comparación no sugiere que MHD-INT sea mejor ni equivalente a VPLanet: VPLanet es un código de investigación mucho más completo.
