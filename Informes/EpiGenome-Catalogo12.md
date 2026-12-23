# EpiGenome · Catálogo 12

Corte de 2.000 PMID con resumen de [Europe PMC](https://europepmc.org/). Se conservan los 1.000 registros anteriores en el mismo orden. Se examinaron 2.706 filas nuevas con 2.517 identificadores distintos, consultadas entre fechas de publicación de 2000 a 2025. Se eliminaron duplicados por PMID, título normalizado y DOI cuando está presente. Hay 1.991 DOI únicos y 9 entradas sin DOI. En total, 601 registros se etiquetan como Review.

Se usaron cupos para añadir 90 artículos sobre relojes y cáncer, 270 sobre cáncer y edad, 45 centrados en SFRP1 o TMEFF2, 160 sobre edad, 180 sobre oncología y 85 por cada área de neurociencias, metabolismo y ambiente. Cada registro se asigna al primer cupo elegible. Las etiquetas de búsqueda pueden solaparse y se calculan aparte.

Se identificaron coincidencias léxicas de cáncer y edad en 350 títulos y en 755 títulos o resúmenes. La búsqueda incluye estudios de distintas especies, tejidos y diseños. No estima prevalencia ni certifica originalidad de las cohortes o eficacia clínica. Revisar los textos completos antes de combinar efectos.

El script EpiGenome/fase12/construir12.py reproduce el resultado sin red con los cortes guardados y el filtro de la fase 10. El manifiesto guarda los recuentos de exclusión y las huellas. SHA-256 del catálogo f181d74ff8be70e27e276e928b6fb93b828afe4e95ddbb12015aa2a9ab7b8f7c.

En el asistente, elegir Comparar Qwen y Granite con BM25 y enviar una consulta. Los modelos seleccionan un fragmento público o se abstienen. En la prueba de cuatro preguntas, ambos modelos eligieron el mismo PMID para SFRP1, cáncer y edad. Discreparon en las otras tres. La concordancia no mide precisión científica.
