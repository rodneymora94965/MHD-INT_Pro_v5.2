# Zona habitable: datos de las estrellas

`nasa_pscomppars_2026-12-10.csv` es la copia de la consulta al NASA Exoplanet Archive
(tabla `pscomppars`, 10-dic-2026) de donde salen `ESTRELLAS_MEDIDAS` y `PLANETAS_NASA`
en `zona_habitable.py`. La prueba `tests/test_zona_habitable.py` comprueba que las
tablas coinciden con este archivo.

Consulta (servicio TAP del archivo):

```sql
select pl_name, hostname, st_teff, st_lum, st_mass, st_spectype, pl_orbsmax, pl_insol,
       st_teff_reflink, st_lum_reflink
from pscomppars
where pl_name in (...)   -- los planetas de database.py
```

`st_lum` es log10(L/L_sol). Para Tau Ceti y GJ 832 se tomó la estrella desde otro de
sus planetas (tau Cet f, GJ 832 b), porque Tau Ceti e y Gliese 832 c no figuran en el
archivo. HD 85512 (estrella y planeta) ya no figura: queda sin zona habitable.
Las dos últimas filas (Gliese 12 b y LHS 1140 b) se agregaron con la misma consulta el
18-dic-2026, cuando esos planetas entraron a la versión libre.
