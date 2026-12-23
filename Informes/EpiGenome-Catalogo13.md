# EpiGenome · Método de la fase 13

El catálogo local tiene 5.000 identificadores PMID distintos con resumen. Conserva sin cambios los primeros 2.000 registros. Se incorporaron 3.000 publicaciones desde [Europe PMC](https://europepmc.org/RestfulWebService), seleccionadas entre 4.659 filas con 4.581 identificadores distintos y fechas de publicación entre 2000 y 2025. En el conjunto final hay 4.984 DOI únicos, 16 entradas sin DOI y 1.264 registros etiquetados como Review.

Se priorizaron los siguientes cupos de búsqueda. Cada PMID se asignó al primer cupo disponible, tras filtrar por título normalizado, DOI no vacío, PMID y tipo de publicación. El código y las consultas están en EpiGenome/fase13. El archivo manifest.json conserva exclusiones y huellas.

| Consulta | Incorporaciones |
|---|---:|
| Colon y recto | 490 |
| Mama, próstata o vejiga | 550 |
| Gliomas y tumores cerebrales | 280 |
| Edad y relojes | 560 |
| Genes seleccionados | 390 |
| Histonas, cromatina y desmetilación | 340 |
| Neurociencias | 190 |
| Metabolismo | 200 |

## Cómo interpretar el mapa

Las coincidencias de cáncer y edad aumentan de 350 a 355 en títulos y de 755 a 827 al incluir los resúmenes. El filtro usa palabras clave en inglés, no revisión humana. Se incluyen modelos animales y celulares. Puede haber publicaciones de las mismas cohortes o resultados contradictorios.

Las reglas de EpiGenome/motor10/descubrir10.py reconocen 22 genes. El mapa los relaciona con otros genes, cinco áreas, doce contextos anatómicos y siete categorías de mecanismo o proceso. Se cuentan los documentos únicos con ambas menciones. Los genes pueden aparecer por separado en un mismo documento. La presencia de un mecanismo o de un tejido no demuestra un vínculo con el gen. Ni las 494 conexiones ni el grosor de una línea miden efecto, regulación o causalidad. Se recomienda verificar los acrónimos ambiguos y consultar el texto completo.

1.028 publicaciones tienen al menos una coincidencia con el vocabulario de genes. SFRP1 figura en 199 y TMEFF2 en 25. Cinco combinan SFRP1, cáncer y edad, tres al añadir colon o recto. TMEFF2 no presenta la triple coincidencia. Una ausencia en estos campos no descarta una relación biológica. El [informe de sondas](EpiGenome-Validacion12.md) detalla los datos agregados anteriores.

El CSV EpiGenome-Mapa13.csv incluye los PMID que respaldan cada conexión y cuenta cada par de genes una vez. La lista de artículos relacionados del asistente se calcula aparte con similitud coseno sobre un máximo de 48 términos ponderados TF-IDF por artículo, con filtro de frecuencia. No se infiere calidad clínica a partir de la similitud. La revisión sistemática de las 5.000 referencias sigue pendiente.

SHA-256 del catálogo af5d55fa7690138b995f4e6cf8659e75a172fa6c4e436fee139c32bfd833a084.
