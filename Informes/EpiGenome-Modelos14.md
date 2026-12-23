# EpiGenome · Ensayo local de selección de pasajes

Cuatro consultas con un máximo de seis extractos por consulta. BM25 realiza la preselección. Los cuatro modelos de Ollama reciben las mismas opciones y pueden abstenerse. Se cotejaron las huellas de los extractos y se exigió que cada PMID procediera del conjunto ofrecido.

| Modelo | Selecciones | Mediana de segundos por consulta |
|---|---:|---:|
| qwen2.5:1.5b | 4 de 4 | 3.74 |
| granite3.3:2b | 4 de 4 | 7.53 |
| qwen2.5:7b | 4 de 4 | 15.93 |
| granite3.3:8b | 4 de 4 | 21.72 |

| Consulta | BM25 | Qwen 1,5B | Granite 2B | Qwen 7B | Granite 8B |
|---|---|---|---|---|---|
| SFRP1 cáncer edad colon | 20131317 | 28058013 | 28058013 | 28058013 | 28058013 |
| TMEFF2 próstata | 33371267 | 33850637 | 33371267 | 33371267 | 33371267 |
| MGMT glioblastoma | 37634280 | 38357209 | 38357209 | 37634280 | 38357209 |
| BRCA1 cáncer de mama | 40495194 | 38053165 | 38398132 | 39682099 | 38398132 |

Los valores son PMID. Una coincidencia entre modelos no equivale a evidencia independiente. La prueba verifica selección y tiempos de respuesta, sin evaluación clínica ni medición de exactitud. Los tiempos incluyen la posible carga inicial del modelo y no permiten inferir rendimiento sostenido. No se usó la RTX 5090.

Se conserva la opción ligera por defecto para evitar que cada búsqueda active los modelos grandes. Las consultas de comparación son opcionales. Las claves locales de modelo y los conjuntos por pregunta quedan en Experimentos/comparacion14.
