# EpiGenome · Catálogo F10

Corte bibliográfico del 21 de diciembre de 2026. Se conservaron 121 registros de la fase 9 y se añadieron 379. El total es de 500 PMID distintos con título, revista y resumen. 2 registros no tienen DOI en la fuente. La coincidencia de un artículo con una consulta no demuestra una asociación biomédica.

## Cómo se seleccionaron

Se consultó [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED&format=json&pageSize=1) con fuente MED y resultados core. Se recuperaron 813 filas en 15 lotes y 692 identificadores diferentes antes del cribado. Las consultas adicionales abarcan desde 2000 hasta el cierre del corte y priorizan las fechas más recientes. Se revisaron los PMID de la colección previa por identificador. El estado editorial, la fecha y los tipos son los del índice en el momento de la descarga.

| Vía de selección | PMID incluidos |
|---|---:|
| Colección de la fase 9 | 121 |
| Cáncer y edad | 147 |
| SFRP1 o TMEFF2 | 56 |
| Cáncer | 40 |
| Envejecimiento | 40 |
| Neurociencias | 32 |
| Metabolismo | 32 |
| Ambiente | 32 |

Los cupos son decisiones de muestreo para el prototipo. Cada PMID ocupa una sola vía de selección, en el orden de esta tabla. Algunos aparecen en varias consultas. Un resultado recuperado con palabras relativas a cáncer y edad puede tratar de senescencia celular o de métodos. Se necesita revisar el texto y las cohortes antes de interpretar las coincidencias.

## Límites de la evidencia

- Los 127 originales permanecen en el índice de origen. Los 6 que no pasan al catálogo se documentan en pendientes.json con el motivo. Incluyen las cuatro prepublicaciones PPR y dos referencias fechadas el 1 de enero de 2027 por la fuente.
- Se excluyen avisos de preocupación, publicaciones marcadas como retractadas, correcciones, cartas, editoriales y casos clínicos según los campos consultados. Esto no garantiza detectar todas las correcciones o retractaciones de la literatura. Los 155 registros etiquetados Review no equivalen a nuevas cohortes.
- La unidad es el PMID. También se excluyen coincidencias de título normalizado o DOI no vacío. Dos trabajos diferentes pueden reutilizar pacientes, muestras o conjuntos de datos. No se filtró por especie ni se infirió la especie automáticamente.
- Se usa el año de primera publicación para evitar confundirlo con el año de fascículo. 9 publicaciones corresponden a fascículos posteriores a 2026 con fecha previa o igual al corte.
- Los resúmenes se conservan en el laboratorio para análisis bibliográfico local. El CSV no incluye resúmenes. Mantener las licencias originales. No se descargaron conjuntos con datos individuales.

## Reproducción

El directorio EpiGenome/catalogo10 contiene consultas, respuestas reducidas a campos bibliográficos, huellas de las respuestas originales y cortes locales. manifest.json registra el control de archivos, exclusiones y PMID fuera de cupo. Desde LABORATORIO ejecutar Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/construir.py y Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/probar.py. El proceso acepta archivos idénticos y se detiene ante diferencias. Para repetir la consulta de red en otra fecha utilizar otra copia de los scripts con previos.json y node EpiGenome/catalogo10/descargar.mjs en esa nueva copia. Los índices externos pueden cambiar.

SHA-256 del catálogo local `ea142f7d2929d964ee9200b1e6e56280026d17f69d9d557ccf684de68e5601f1`.
