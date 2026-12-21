# Verificación cruzada MHD-INT vs VPLanet: bloqueo por mareas

*Medido el 10 de diciembre de 2026 con MHD-INT 5.2.3 y VPLanet 2.5.36 (EqTide, modelo CPL). Repetido el 21 de diciembre con la masa de TRAPPIST-1 e de la NASA (0,692 M⊕, tanda 6; antes 0,77): `planeta.in` actualizado.*

Caso: TRAPPIST-1 e con los datos de `database.py`, rotación inicial de 24 h, k2 = 0,3 y Q = 20 (k2/Q = 0,015, el valor genérico que el motor usa para planetas rocosos), órbita casi circular y sin torque magnético.

| Camino | Tiempo hasta quedar con la misma cara hacia la estrella | Diferencia con VPLanet |
|---|---|---|
| VPLanet (LockTime) | 1948,5 años | — |
| Fórmula cerrada con el torque del motor (`bloqueo_marea.py`) | 1949,0 años | 0,02 % |
| Motor completo (`simular_planeta`, paso de 1 año) | 1949,0 años | 0,03 % |

`verificar_bloqueo.py` lo reproduce y falla si alguna diferencia pasa de 1 %. La prueba `tests/test_bloqueo_marea.py` lo corre si `vplanet` está instalado.

## Cómo leerlo (sin exagerar)

- **Verifica la implementación, no la física.** Los dos programas usan la misma teoría de mareas de desfase constante (CPL). Que coincidan dice que MHD-INT la programó bien, no que el tiempo de bloqueo de un planeta real sea ese.
- **k2/Q no está medido** para TRAPPIST-1 e: es el valor genérico del motor. El tiempo de bloqueo es inversamente proporcional a k2/Q.
- **La rotación inicial no se conoce** para ningún exoplaneta. Por eso la app muestra el tiempo para varias rotaciones iniciales y no un solo número.
- Para aislar la marea del planeta, a la estrella se le puso una marea despreciable (k2 = 1e-12).
- En VPLanet, la sola presencia de la opción `bForceEqSpin` (aunque valga 0) fuerza la rotación de equilibrio desde el inicio; por eso no aparece en los archivos.

VPLanet: Barnes et al. 2020, PASP 132, 024502 (licencia MIT).
