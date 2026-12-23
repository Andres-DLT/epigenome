# EpiGenome · Copiloto científico 15

El corte conserva 5.000 entradas previas y añade 5.000 artículos con resumen de Europe PMC (2000–2025). De 8.700 filas con 8.040 PMID distintos se seleccionaron 2.200 de oncología, 1.600 de edad y 1.200 de otras áreas. Deduplicación por PMID, título normalizado y DOI presente. Total de 9.956 DOI y 2.904 registros Review. Las consultas y las huellas se conservan en EpiGenome/fase15/cortes y manifest.json.

Hay 362 coincidencias de cáncer y edad en títulos y 1.048 al incluir el resumen. El mapa reconoce 22 genes en 1.401 referencias y 536 conexiones léxicas. No se infiere causalidad, independencia de cohortes ni validez clínica. Persisten cinco coincidencias triples de SFRP1, cáncer y edad y tres al añadir colon o recto.

El copiloto agrupa documentos por revisión editorial, menciones de ajuste por edad y posibles resultados negativos. Ordena la lectura por estas señales y fecha. Descargar la matriz para evaluar manualmente población, N, efecto, intervalo y decisión. Los grupos se solapan. Los modelos seleccionan pasajes y pueden discrepar. Verificar el texto completo.

Repetir con Python del laboratorio y los scripts construir15.py e indexar.py en EpiGenome/fase15, y Edicion/asistente15_test.py. La vigilancia anterior sigue funcionando contra F13. El nuevo corte es fijo. No redistribuir resúmenes sin comprobar condiciones.
