# EpiGenome · Informe exploratorio F11

Corte del 22 de diciembre de 2026. Se aplica un cribado automático a los 164 títulos sobre cáncer y edad de la fase anterior y a 165 incorporados. El registro de revisión humana se deja pendiente. La búsqueda en títulos y resúmenes eleva la cifra a 388. Se encontraron 155 menciones de SFRP1 y 24 de TMEFF2 en el total, contando una vez por documento. El uso de siglas y familias de genes puede generar falsas coincidencias.

## Una pista para investigar en colon

Hay cinco registros que mencionan SFRP1, cáncer y edad. Al limitar a colon y recto quedan tres. [Galamb y colaboradores, tablas 2 y 3](https://www.wjgnet.com/1007-9327/full/v22/i47/10325.htm) estudiaron un conjunto de 123 muestras de colon, con 64 carcinomas, 42 adenomas y 17 tejidos normales. La sonda cg02388150 de SFRP1 figura en las dos tablas.

| Comparación de grupos | Δβ publicado | p publicada |
|---|---:|---:|
| Carcinoma frente a normal | +0,10 | 0,00333 |
| Adenoma frente a normal | +0,15 | 0,00000012 |

Es una extracción de las tablas publicadas. Las dos comparaciones usan el mismo grupo normal. No asumir dos réplicas ni deducir una progresión temporal. El hecho de formar parte de un reloj no demuestra un efecto independiente de edad. El estudio no reproduce las sondas de sangre cg10406295 o cg17816908. El identificador cg02388150 no aparecía en los títulos o resúmenes del catálogo. Por eso la nota de texto completo se presenta aparte. La sonda está fuera del panel anterior de 23 y debe evaluarse en una cohorte independiente antes de decidir si se incorpora.

[PMID 20131317](https://pubmed.ncbi.nlm.nih.gov/20131317/) describe un estudio de 94 carcinomas y mucosa de aspecto normal del mismo paciente. Informa una correlación entre edad y metilación de SFRP1 en ese contexto. Revisar la localización proximal o distal y distinguir mucosa adyacente de donantes sanos. La [revisión PMID 35307512](https://pubmed.ncbi.nlm.nih.gov/35307512/) es útil para localizar referencias, pero no aporta una réplica independiente.

## Cinco hipótesis para contrastar

Los recuentos son candidatos de lectura. El primer artículo de cada método se muestra para auditar cómo se prioriza el trabajo. Los motores no evalúan por sí mismos la calidad clínica.

### 1. SFRP1 cáncer y envejecimiento en colon

La diferencia de metilación en cg02388150 podría mantenerse al ajustar por edad y localización anatómica. Buscar datos agregados por grupos de edad y comparar con una cohorte de donantes sanos.

3 candidatos. [BM25 · relevancia · 20131317](https://pubmed.ncbi.nlm.nih.gov/20131317/) · [TF-IDF · similitud · 28058013](https://pubmed.ncbi.nlm.nih.gov/28058013/)

### 2. Cáncer de mama y envejecimiento

La relación con la edad estimada podría variar según se use mama sana, tejido adyacente o tumor. Contrastar por tipo de tejido y subtipo tumoral con el mismo reloj.

78 candidatos. [BM25 · relevancia · 39587369](https://pubmed.ncbi.nlm.nih.gov/39587369/) · [TF-IDF · similitud · 29504244](https://pubmed.ncbi.nlm.nih.gov/29504244/)

### 3. TMEFF2 y cáncer de próstata

La asociación con TMEFF2 podría variar por región del promotor. Exigir identificación de CpG, tejido y controles emparejados por edad.

2 candidatos. [BM25 · relevancia · 33371267](https://pubmed.ncbi.nlm.nih.gov/33371267/) · [TF-IDF · similitud · 33371267](https://pubmed.ncbi.nlm.nih.gov/33371267/)

### 4. Alzheimer y edad

La asociación con señales epigenéticas de edad podría variar entre sangre y cerebro. Contrastar en cohortes con ajuste por composición celular.

24 candidatos. [BM25 · relevancia · 43199614](https://pubmed.ncbi.nlm.nih.gov/43199614/) · [TF-IDF · similitud · 43199614](https://pubmed.ncbi.nlm.nih.gov/43199614/)

### 5. Diabetes y edad

Las asociaciones entre diabetes y marcadores de edad podrían atenuarse al ajustar por adiposidad. Solicitar modelos comparables con y sin ese ajuste.

20 candidatos. [BM25 · relevancia · 42900742](https://pubmed.ncbi.nlm.nih.gov/42900742/) · [TF-IDF · similitud · 42862527](https://pubmed.ncbi.nlm.nih.gov/42862527/)

## Reproducibilidad

Ejecutar Edicion/.venv/Scripts/python.exe Edicion/informe11.py. Los recuentos y los enlaces de prioridad se recalculan. El comentario de texto completo se transcribió por separado. Los modelos BM25 y TF-IDF ordenan documentos, no son modelos de lenguaje. Qwen se probó en la X1 como tercer selector. No se midió exactitud mediante una revisión clínica ciega. Documentar posteriormente diseño, población, covariables, tamaño del efecto, intervalo y solapamiento antes de combinar resultados.
