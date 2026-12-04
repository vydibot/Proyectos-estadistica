# Límites de Colombia para el mapa del tablero

- `co_2018_MGN_MPIO_POLITICO.geojson`: 1.122 municipios y áreas no municipalizadas (código DIVIPOLA en `MPIO_CCNCT`).
- `co_2018_MGN_DPTO_POLITICO.geojson`: 33 departamentos (código en `DPTO_CCDGO`).

Fuente: Marco Geoestadístico Nacional 2018 del DANE (geoportal.dane.gov.co), simplificado con mapshaper y
convertido a GeoJSON en el repositorio público github.com/caticoa3/colombia_mapa.

El tablero une estos límites con los municipios de 2024 por el código DIVIPOLA de `data/raw/educacion.csv`.
Nuevo Belén de Bajirá (Chocó, 27493) se creó después de 2018 y no tiene límite propio en este mapa.
