# Estadística Multidimensional: Indicadores Educativos Municipales de Colombia (2011–2024)

Proyecto del curso **Estadística Multidimensional** (Universidad Distrital Francisco José de Caldas). Se
analizan los indicadores educativos de los municipios colombianos entre 2011 y 2024, con datos del
Ministerio de Educación Nacional, para encontrar relaciones y patrones entre muchas variables a la vez.

**Equipo:** David Santiago Lugo Piñeros, Luisa Fernández Velasco López, Jairo Arturo Barrera Mosquera y
Gabriela Martínez Silva.

## Objetivos

- Examinar las relaciones entre múltiples variables simultáneamente para encontrar patrones y
  asociaciones.
- Descubrir interdependencias entre dimensiones de los datos que no serían evidentes al analizar las
  variables por separado.
- Reducir la dimensionalidad del conjunto de indicadores e interpretar las dimensiones que resultan.
- Traducir los resultados a decisiones para un cliente: la Dirección de Cobertura y Equidad Territorial
  del Ministerio de Educación Nacional.

## Informe principal

El informe que integra todo el proyecto es **`reports/entrega-corte-2/Analisis_Indicadores_Educativos.Rmd`**.
Parte del informe del Corte 1, que es la base del proyecto, y le agrega el Análisis de Componentes
Principales y el Análisis Factorial sobre todas las variables.

| Entrega | Archivo | Contenido |
|---|---|---|
| **Corte 1** | `reports/entrega-corte-1/Analisis_Indicadores_Educativos.Rmd` | Limpieza de los datos, análisis univariado, bivariado y multivariado (matriz de covarianzas, estandarización y distancias de Mahalanobis). |
| **Corte 2** | `reports/entrega-corte-2/Analisis_Indicadores_Educativos.Rmd` | Todo el Corte 1 más el **PCA con las 30 variables numéricas** (¿un número o varios? y el mapa de los municipios) y el **análisis factorial de las 33 variables** (un factor, rotación, número de factores, estabilidad, puntajes por año y territorio, one-hot de las categóricas y decisión de dos fondos). |

Los talleres son ejercicios que deja el docente para entender cada técnica, con pocas variables, y sirven
de antecedente para las entregas de corte. Los de `taller-pca/` trabajan con 6 variables; el taller
factorial resuelve las actividades de Análisis factorial I y II con 9 indicadores (entre 4 y 10, como
piden las notas), los mismos en las dos.

| Taller | Archivo |
|---|---|
| Taller 1 | `reports/taller-01/taller-01.Rmd` |
| Taller 2 | `reports/taller-02/checklist-taller-02.Rmd` |
| **Taller 31 de octubre** (resumen y dimensiones para el cliente, 9 variables; adelanta el Avance 2) | `reports/avance-corte-2/TALLER_31oct_Barrera.Rmd` |
| **Taller factorial** (Análisis factorial I y II con 9 indicadores) | `reports/taller-factorial/taller-factorial.Rmd` |
| **Informe y evaluación final** del repositorio | `reports/informe-final/informe-final.Rmd` |
| Componentes principales I | `reports/taller-pca/componentes-principales-i/componentes-principales-i.Rmd` |
| Componentes principales II | `reports/taller-pca/componentes-principales-ii/componentes-principales-ii.Rmd` |

## Sustentación del corte 2 (sábado 21 de noviembre de 2026)

Material para sustentar «Las decisiones que tomamos con los datos». Usa las 30 variables de `educacion_limpio.csv` y deja por fuera el análisis factorial, que va el 5 de diciembre. El resumen conserva seis componentes (79,3 de cada 100 partes). Con ellas, cada municipio de 2024 se lee en cuatro cifras: acceso, para el fondo de cupos, y aprender, permanecer y no repetir, para el de tutorías. Las diapositivas cuentan la historia para el gerente; el .Rmd conserva la tabla de decisiones y la ficha de cada decisión.

| Archivo | Contenido |
|---|---|
| `reports/sustentacion-corte-2/informe-decisiones-corte-2.Rmd` (y `.html`) | **Entrega de Moodle.** Empieza con la tabla de las nueve decisiones (qué decidimos · qué otra opción había · qué cifra lo sostiene · qué le cambia al cliente). Cada decisión se lee como «qué se ve · qué le dice al cliente · qué decidimos». También escribe las cifras y las figuras de las diapositivas. |
| `presentacion/sustentacion-corte-2/presentacion-decisiones-corte-2.tex` (y `.pdf`) | **Las 10 diapositivas en Beamer:** una del cliente y una por decisión. Leen `cifras.tex` y `figuras/`. |
| `reports/sustentacion-corte-2/guion-presentacion.Rmd` (y `.html`) | Guion completo repartido entre los cuatro integrantes, con tiempos, preguntas cruzadas, banco de preguntas y glosario. |
| `reports/sustentacion-corte-2/informe-completo-sustentacion-corte-2.Rmd` (y `.html`) | Informe detallado: evaluación de lo que se llevaba, correcciones, las nueve decisiones con todas sus tablas, las listas de municipios de 2024, las diapositivas con su guion y las verificaciones. |
| `reports/sustentacion-corte-2/entrega-moodle/` | Los tres archivos que se suben (.Rmd, .html y PDF) con sus huellas SHA-256. |
| `outputs/sustentacion-corte-2/` | Tablas (`tables/`, incluida `cifras.csv`) y figuras (`figures/`). |

Para regenerar todo (unos dos minutos; necesita `pdflatex`):

```bash
Rscript scripts/render_sustentacion_corte2.R
```

El script teje el informe y compila las diapositivas. Luego verifica cuatro cosas: que hay 10 diapositivas, que las diapositivas no usan palabras que restan nota, que el `.html` abre sin conexión y que la tabla de decisiones tiene nueve filas. Al final teje el guion y el informe completo, y copia los archivos de Moodle.

## Entrega final (sábado 5 de diciembre de 2026)

«Vendan lo que muestran sus datos». El informe responde las siete secciones de la guía: el encargo, la tabla de decisiones del corte 2 corregida, lo más importante de componentes principales, el factorial con PCFA y PF, el MANOVA por región, lo que no sabemos y tres recomendaciones. Sigue tres municipios reales de 2024 por todo el informe (Leguízamo, Encino y Sipí) y lee cada resultado con el formato de estrellas: ⭐ qué veo · ⭐ qué significa para el cliente · ⭐ qué decide. Reutiliza el código del corte 2 (está completo en su anexo B), así que no depende de otros archivos.

| Archivo | Contenido |
|---|---|
| `reports/entrega-final/informe-entrega-final.Rmd` (y `.html`) | **Entrega de Moodle.** Código visible; cada número del texto sale del código (74 verificaciones). Escribe las figuras y cifras de las láminas y los datos del tablero. |
| `presentacion/entrega-final/presentacion-final.tex` (y `.pdf`) | **Las 6 láminas en Beamer**, una por minuto. Leen `cifras-final.tex` y `figuras/`. |
| `dashboard/entrega-final/app.py` | **Tablero en Streamlit para presentarle al cliente**: seis pantallas en el orden de la guía (problema, hallazgo, ¿uno o seis números?, qué hay detrás, decisión y límites), con cifras grandes, gráficas interactivas (el corte del mapa se mueve) y formato de estrellas. Además, un **mapa interactivo de Colombia** (dónde invertir y en qué, por municipio y por departamento, con límites del DANE en `geo/`) y una consulta por municipio. |
| `reports/entrega-final/entrega-moodle/` | Los tres archivos que se suben (.Rmd, .html y PDF) con sus huellas SHA-256. |
| `outputs/entrega-final/` | Tablas (`tables/`) y figuras (`figures/`) del informe. |

Para regenerar todo (necesita `pdflatex`; los paquetes `psych`, `GPArotation` y `MASS`):

```bash
Rscript scripts/render_entrega_final.R
```

Para abrir el tablero (una sola vez: `pip install -r dashboard/entrega-final/requirements.txt`):

```bash
python -m streamlit run dashboard/entrega-final/app.py
```

## Datos

| Archivo | Descripción |
|---|---|
| `data/raw/educacion.csv` | Datos originales del Ministerio de Educación Nacional: 15.707 registros municipio-año y 41 variables. **No se modifica.** |
| `data/raw/educacion_limpio.csv` | Dataset depurado: **13.802 registros y 33 variables** (año, municipio, departamento y 30 indicadores numéricos), sin valores faltantes. Lo usan los informes de corte y todos los talleres (1, 2, PCA, factorial y taller factorial). |
| `data/raw/educacion_limpio_talleres.csv` | Versión anterior y reducida del dataset depurado (5.063 registros; códigos DANE, sin año ni nombres). **Registro histórico:** ningún informe vigente la usa, porque todos analizan las 33 variables de `educacion_limpio.csv`. No se modifica. |

El dataset depurado **lo genera el informe de corte** a partir de `educacion.csv`, en la sección
«Carga, Depuración y Limpieza de Datos». Si el archivo se daña o queda desactualizado, basta con volver
a tejer el informe del Corte 2 (o del Corte 1) para regenerarlo.

La unidad de análisis es el registro **municipio-año**: un mismo municipio aparece hasta 14 veces.

## Estructura del repositorio

```text
data/raw/                         Datos originales y dataset depurado
reports/
  entrega-corte-1/                Informe del Corte 1 (.Rmd y .html)
  entrega-corte-2/                Informe del Corte 2: Corte 1 + PCA + análisis factorial (.Rmd y .html)
  avance-corte-2/                 Taller del 31 de octubre: TALLER_31oct_Barrera (.Rmd y .html)
  taller-01/                      Taller 1 (archive/: archivos históricos)
  taller-02/                      Taller 2
  taller-pca/                     Talleres de componentes principales I y II
  taller-factorial/               Análisis factorial I y II con 9 indicadores (.Rmd, .html y README)
  informe-final/                  Informe y evaluación final del repositorio
outputs/
  entrega-corte-1/                Histogramas, boxplots y gráficos de Mahalanobis del Corte 1
  entrega-corte-2/                Lo mismo para el Corte 2, más pca/ (PCA) y factorial/ (análisis factorial)
  taller-01/, taller-02/          tables/ y figures/ de cada taller
  taller-pca/                     tables/ y figures/ de cada taller de PCA y analisis-33-variables/
  taller-factorial/, informe-final/   tables/ y figures/
scripts/                          Instalación, validación, renderizado, análisis con 33 columnas y presentaciones
presentacion/                     Presentaciones para el cliente (.pptx); ignorada por git,
                                  salvo sustentacion-corte-2/ (diapositivas Beamer de la sustentación)
reports/sustentacion-corte-2/     Sustentación del corte 2: informe de Moodle, guion, informe completo y entrega-moodle/
reports/entrega-final/            Entrega final: informe de Moodle (siete secciones) y entrega-moodle/
dashboard/entrega-final/          Tablero en Streamlit para el cliente (6 pantallas, mapa de Colombia y consulta)
```

## Requisitos

- R 4.5 o compatible, idealmente con RStudio.
- Pandoc (viene con RStudio) para generar los HTML.
- Paquetes de los informes de corte: `rmarkdown`, `knitr`, `ggplot2`, `dplyr`, `tidyr`, `reshape2`,
  `readr`, `forcats`, `corrplot` y `DT`. Al tejer, el informe instala los que falten de esta lista
  (salvo `rmarkdown`, que se necesita para tejer).
  `ggrepel` es opcional: si está instalado, se usa para que las etiquetas del biplot no se monten.
- Paquetes del análisis factorial (informe del Corte 2 y taller factorial): `psych` y `GPArotation`;
  el taller factorial usa además `ggrepel`. El script de los talleres de PCA usa `commonmark` cuando no
  hay Pandoc.

Para instalar todos los paquetes desde la raíz del proyecto:

```r
source("scripts/install_dependencies.R")
```

## Cómo generar las entregas

**Informes de corte:** abrir el `.Rmd` en RStudio y presionar **Knit**, o desde la raíz del proyecto:

```r
rmarkdown::render("reports/entrega-corte-2/Analisis_Indicadores_Educativos.Rmd")
```

El informe del Corte 2 tarda unos minutos y genera un HTML de más de 30 MB, porque incluye todas las
figuras en alta resolución. Su punto 16 (análisis factorial con one-hot) lee
`outputs/taller-pca/analisis-33-variables/`, que genera `Rscript scripts/analisis_33_variables.R`.

**Con los scripts**, desde la raíz del proyecto:

```r
source("scripts/render_reports.R")       # Corte 2, Corte 1, Taller 1, Taller 2 y Taller factorial
source("scripts/render_talleres_pca.R")  # Talleres de PCA y Taller factorial
```

`render_reports.R` teje primero el Corte 2, que regenera `educacion_limpio.csv`. Si un informe falla,
sigue con los demás y al final lista los que no se generaron. Los talleres 1 y 2 analizan las 33 variables
de `educacion_limpio.csv` y el taller factorial 9 de sus indicadores; las versiones históricas (dataset
reducido) están en `reports/*/archive/`.

**Validación del proyecto:**

```r
source("scripts/check_project.R")
```

Confirma que existen los datos y los `.Rmd` de todas las entregas, que `educacion_limpio.csv` tiene
13.802 filas y 33 columnas, y que sus variables numéricas no tienen valores faltantes ni infinitos.

## Análisis con las 33 columnas y presentaciones

Los talleres de PCA usan 6 variables y el taller factorial 9. Para repetir el PCA y el análisis factorial con las 33 columnas de
`educacion_limpio.csv` (30 indicadores, año, municipio y departamento) y comparar el one-hot de
**solo departamentos, solo municipios y ambos**:

```bash
Rscript scripts/analisis_33_variables.R          # tarda unos 4 minutos; escribe outputs/taller-pca/analisis-33-variables/
```

Las secciones correspondientes están en los informes de componentes principales I y II y se leen con
`scripts/helpers_33.R`. El punto 16 del análisis factorial del Corte 2 también lee esta salida, así que
este script debe correr antes de tejer ese informe. Las presentaciones para el cliente (una por taller y una integrada) se generan con:

```bash
Rscript scripts/presentacion_resultados.R        # recalcula cifras y figuras
python scripts/presentacion_construir.py         # genera los .pptx en presentacion/ (requiere python-pptx)
```

**Evaluación final del repositorio** (informes, outputs y presentaciones; cobertura de las 33 variables, vigencia y cifras cruzadas):

```bash
Rscript scripts/evaluar_repositorio.R            # tablas en outputs/informe-final/
Rscript -e 'rmarkdown::render("reports/informe-final/informe-final.Rmd")'
```

`scripts/helpers_datos.R` concentra la carga de datos: en `educacion_limpio.csv` el año es una categoría
(nunca un indicador). `check_project.R` lo verifica.

## Convenciones

- Los nombres de carpetas y archivos nuevos usan ASCII, minúsculas y guiones.
- El dataset conserva los nombres originales de sus columnas (con tildes), porque hacen parte del análisis.
- `data/raw/educacion.csv` y `data/raw/educacion_limpio_talleres.csv` no se modifican.
- Las tablas y figuras de `outputs/` son derivadas: se regeneran al tejer cada informe, pero se conservan
  para cada entrega.
- Los informes se escriben en español, con coma decimal y punto de miles.
- Cada integrante puede tener el proyecto como `Proyectos estadistica.Rproj` o
  `Proyectos-estadistica.Rproj`: los informes y scripts reconocen los dos nombres.
- Los archivos históricos o intermedios van en una carpeta `archive/`.
