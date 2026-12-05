# Guion de sustentación · Entrega final · Equipo 06 Barrera

**Sábado 5 de diciembre · 5 minutos de presentación + 1 minuto de pregunta del docente**

Según la guía, **en el minuto 5 se corta**, y del 5 al 6 el docente le hace una pregunta al integrante que él escoja. Por eso este guion dura **unos 4 minutos 40 segundos** en voz alta: cuatro partes de **75 segundos**, con 20 segundos de margen.

**Se proyecta el tablero** (`python -m streamlit run dashboard/entrega-final/app.py`), abierto antes de que empiece nuestro turno y ya en la pantalla 1. El PDF entregado (`presentacion-final.pdf`) queda abierto en otra pestaña de respaldo: si el tablero falla, se sigue con la misma lámina y el mismo guion, porque cada pantalla corresponde a una lámina. Se navega con los botones de arriba o con «Siguiente →».

Hablamos como consultores frente a la Dirección de Cobertura y Equidad Territorial del MEN. El cliente no compra técnicas: cada parte cierra con una decisión. **No se lee lo que está en pantalla.** Cada uno se aprende sus tres frases clave (al final) y cuenta el resto con sus palabras.

| Tiempo | Quién | Pantalla del tablero (lámina del PDF) | Idea que tiene que quedar |
|---|---|---|---|
| 0:00 – 1:15 | David | 1 · Problema y 2 · Hallazgo (láminas 1 y 2) | 461 municipios necesitan un fondo, y no todos el mismo |
| 1:15 – 2:05 | Luisa | 3 · ¿Uno o seis? (lámina 3) | Un índice único deja por fuera a municipios concretos |
| 2:05 – 3:20 | Gabriela | 4 · Detrás (lámina 4) | Tres comportamientos; usamos PCFA para no dejar a nadie por fuera |
| 3:20 – 4:35 | Jairo | 5 · Decisión y un vistazo al 🗺️ Mapa (lámina 5) | Dos fondos, dos líneas de tutoría, municipio por municipio |
| 4:35 – 5:00 | Luisa | 6 · Límites (lámina 6) | Lo que no sabemos y la conclusión |

---

## 1. David · 0:00 – 1:15 · El problema y el hallazgo

[Pantalla 1 · Problema]

Buenos días. Ustedes tienen que repartir en 2025 dos fondos entre **1.116 municipios**: uno de **cupos**, donde los niños no logran entrar, y uno de **tutorías**, donde entran pero no avanzan o se van.

Equivocarse cuesta: aulas nuevas donde los niños ya entran pero se van, y el municipio que nadie ve no recibe nada. Y hay urgencia: la repitencia mediana pasó de **1,5 % en 2019 a 8,3 % en 2024**. Lo que les traemos es un diagnóstico de 2024, no una predicción.

[Clic en 2 · Hallazgo. Señalar el número grande de la derecha]

El hallazgo principal: **461 municipios necesitan un fondo, y no todos el mismo.** Entrar y quedarse son problemas distintos: un municipio puede tener cupos y aun así perder a sus estudiantes.

**159** necesitan cupos, **368** tutorías y **66 necesitan los dos**: por esos 66 se empieza. El corte lo pone el Ministerio según su presupuesto: más exigente, entran 237; más amplio, 743.

> [No mover el corte en vivo. Si alguien lo mueve, se devuelve a 1 antes de seguir, porque el mapa, la lista y la consulta usan el mismo corte.]

---

## 2. Luisa · 1:15 – 2:05 · ¿Un número o varios?

[Clic en 3 · ¿Uno o seis?. Señalar la tabla de los tres casos: verde entra, rojo se escapa]

La tentación es resumir todo en un solo índice. Les mostramos lo que cuesta.

Con **seis números por municipio** en vez de 30 indicadores guardamos **79 de cada 100 partes** de la información.

Con un solo número se escapan **34 de los 62 municipios** donde más se abandona, y **19 de los 74** sin cupos. Con seis, **ninguno**. Uno de esos 19 es Encino, en Santander: tiene 54 % de cobertura y un solo número no lo ve.

Lo que sigue difícil es la repitencia. Por eso miramos qué hay detrás.

---

## 3. Gabriela · 2:05 – 3:20 · Qué hay detrás

[Clic en 4 · Detrás]

Detrás de los 14 indicadores que usamos hay **tres comportamientos**: **entrar**, que es el fondo de cupos; **irse**, que es retener; y **repetir**, que es reforzar. El tamaño del municipio va por su lado.

Los buscamos con dos métodos, componentes principales y factor principal, y **los dos encuentran los mismos tres**. Difieren en cuánto cuentan como compartido: el primero, 62 de cada 100 partes, y el segundo, 54. El primero infla lo común; el segundo reproduce mejor los datos.

Para ustedes importa otra cosa: **147 municipios cambian de alerta según el método**, y 99 de ellos en «repetir». Sipí, en Chocó, repite 20 % en primaria. Con el segundo método queda por fuera, porque ahí «repetir» es sobre todo repetir en secundaria.

Por eso usamos componentes principales: su pregunta es no dejar a nadie por fuera, y así encontramos **80 de los 112** municipios que más repiten, frente a 67.

---

## 4. Jairo · 3:20 – 4:35 · La recomendación

[Clic en 5 · Decisión]

Les recomendamos tres decisiones.

**Primera:** repartir los dos fondos con los seis números: **159** municipios para cupos y **368** para tutorías, empezando por los **66** que necesitan los dos, como Leguízamo, en Putumayo.

**Segunda:** dividir las tutorías en dos líneas: **177** municipios para retener al que se va y **149** para reforzar al que repite. Solo 32 necesitan las dos.

**Tercera:** asignar **municipio por municipio, sin cuotas regionales**. Comparamos las cinco regiones: la diferencia es real, pero pequeña, porque la región explica **7 de cada 100 partes**. Y no separa: con los indicadores se adivina la región del 58 % de los municipios, y sin mirarlos, del 56 %. Hay regiones donde empezar, como la Amazonía, donde el 42 % necesita los dos fondos, pero la lista va municipio por municipio.

> [Clic en 🗺️ Mapa al decir «la lista va municipio por municipio»: «Aquí está, cada municipio con el fondo que necesita». Cinco segundos y se pasa a 6 · Límites. No se explica: queda para la pregunta.]

---

## 5. Luisa · 4:35 – 5:00 · Lo que no sabemos y la conclusión

[Clic en 6 · Límites]

Tres cosas no sabemos: **por qué** pasa, porque el diagnóstico dice dónde y no por qué. Hay **94 municipios** con cobertura mayor que 100 % y **6** con datos mal anotados. Y **no predecimos 2025**: para saber si un fondo funciona hay que medir después de invertir. Por eso les pedimos el costo por municipio y los resultados de las pruebas Saber.

**En conclusión: 461 municipios, dos fondos, empezando por 66, asignados municipio por municipio. Gracias.**

---

## Las tres frases que cada uno debe decir sí o sí

Si los nervios ganan, con estas tres frases la parte ya cumple.

- **David:** «Deciden cómo repartir dos fondos entre 1.116 municipios.» · «461 necesitan un fondo, y no todos el mismo.» · «Por los 66 que necesitan los dos se empieza.»
- **Luisa (pantalla 3):** «Seis números guardan 79 de cada 100 partes.» · «Con un solo número se escapan 34 de 62 donde más se abandona.» · «Con seis, ninguno: no usen un índice único.»
- **Gabriela:** «Hay tres comportamientos: entrar, irse y repetir.» · «Con los dos métodos son los mismos, pero 147 municipios cambian de alerta, sobre todo en repetir.» · «Usamos componentes principales porque encuentra 80 de los 112 que más repiten, frente a 67.»
- **Jairo:** «Dos fondos: 159 para cupos y 368 para tutorías.» · «Tutorías en dos líneas: 177 retener y 149 reforzar.» · «La región explica 7 de cada 100: nada de cuotas regionales.»
- **Luisa (pantalla 6):** «No sabemos causas ni predecimos 2025.» · «Pedimos costos y pruebas Saber.» · «461, dos fondos, empezando por 66.»

## Palabras que no se dicen

La guía descuenta 0,3 por cada una de estas:
- Nunca «X **produce** Y» ni «esto **demuestra**»: decimos «van juntos» o «se mueven juntos».
- Nunca «vamos a **predecir**» ni «en 2025 pasará»: decimos «diagnóstico de 2024».
- Nunca «es significativo, entonces son distintos»: siempre «es real, pero pequeño, y no separa».
- Nada de «autovalor», «carga factorial», «varimax», «Pillai» ni «valor p» en voz alta.

---

## La pregunta del docente (minuto 5 a 6)

**El docente escoge a quién le pregunta**, así que todos deben saber todas las respuestas. Una o dos frases. Si la pregunta es sobre un municipio, se abre 🔎 Municipio y se busca; si es sobre dónde invertir, 🗺️ Mapa.

| Pregunta probable | Respuesta corta |
|---|---|
| ¿Por qué seis números y no dos? | Con dos se guarda 35 de cada 100 partes de la deserción y 26 de la repitencia; con seis, 98 y 97. Y con dos se escapa Leguízamo. |
| ¿Por qué tres comportamientos si el análisis paralelo sugiere cinco? | Hay cuatro valores mayores que 1, pero el cuarto (1,02) es la población sola y el quinto no llega a 1. No son comportamientos: cada uno es una sola variable. |
| ¿Por qué componentes principales si factor principal reproduce mejor? | Porque la pregunta del cliente es no dejar a nadie por fuera: encuentra 80 de los 112 que más repiten, frente a 67. Para cupos y para retener, los dos dan lo mismo. |
| ¿Qué variable es casi toda propia? | El tamaño del municipio (niños de 5 a 16 años): menos de 1 de cada 100 partes es compartida con los tres comportamientos (0,8 con componentes principales y 0,4 con factor principal); más de 99 es propia. |
| Si la diferencia por región es real, ¿por qué no repartir por región? | Real no es grande: la región explica 7 de cada 100 partes y adivina la región apenas mejor que no mirar (58 % frente a 56 %). |
| ¿Qué viaja con la región? | El tamaño: en el Caribe la mediana es de 5.692 niños y en la Andina de 1.895. Pero sin el tamaño, la región sigue explicando lo mismo (7,1 de cada 100). |
| ¿Por qué el corte en 1? | Es el punto de partida: un municipio entra si queda a una variación típica por debajo del promedio de 2024. El corte final lo fija el presupuesto: a 1,5 entran 237; a 0,5, 743. |
| ¿Por qué esos tres casos? | Porque cada uno muestra algo: Encino, lo que un solo número no ve; Leguízamo, lo que dos números no ven; Sipí, el que cambia según el método. |
| ¿Qué atípicos corrigieron? | 6 municipios con datos mal anotados en 2024 se revisan a mano; los lejanos que son reales, como Sipí, se quedan porque son justo los que hay que atender. |
| ¿Cuántos niños hay detrás? | Unos 0,55 millones de niños de 5 a 16 años en los municipios de cupos y 2,86 millones en los de tutorías. |
| ¿Aprobación y reprobación no son la misma cifra? (lo preguntó en el corte 2) | Se parecen porque con la deserción suman casi 100 %, pero la reprobación sola explica 72 de cada 100 partes de la aprobación: lo que las separa es la deserción, que va por su lado, y eso distingue reforzar de retener. Por eso en el factorial de la final sacamos la reprobación y dejamos aprobación, deserción y repitencia. |
| ¿Por qué el informe dice 93 y 302 y la presentación 159 y 368? | En el informe contamos las zonas por separado (93 solo cupos, 302 solo tutorías, 66 los dos). En la presentación contamos por fondo, y los 66 que necesitan los dos entran en ambos: 159 y 368. En total, 461. |
