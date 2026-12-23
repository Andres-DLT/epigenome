# EpiGenome · Edad y cáncer, sonda por sonda

21 dic 2026 · Fase 6 · 23 sondas de la fase anterior · Análisis secundario de datos públicos agregados

## Qué merece una réplica

La candidata principal es **cg10406295 de SFRP1**. En sangre, el coeficiente de edad fue +0,900 años por desviación estándar del valor M (IC 95 % aproximado de 0,785 a 1,015). Es la única sonda que pasa el umbral epigenómico de los autores. También aparece en los resultados diferenciales de páncreas y riñón. En el análisis de supervivencia colorrectal, la HR ajustada fue 1,525 (IC 95 % 0,988 a 2,353), p = 0,057. No hay evidencia suficiente para su uso pronóstico.

El filtro exploratorio de 0,05/23 da cinco señales en sangre, incluyendo la anterior. cg21517947 también figura en ambas listas tumorales. cg06008912 de TMEFF2 tiene coeficiente de edad negativo y figura en la lista pancreática. cg15910001 y cg23359714 solo pasan el filtro de edad en este cruce. Las direcciones de las asociaciones no se transfieren entre tejidos.

## Qué se midió

- [Generation Scotland, estadísticas lineales](https://doi.org/10.7488/ds/3792) y [métodos](https://pmc.ncbi.nlm.nih.gov/articles/PMC9976489/). Edad cronológica como variable dependiente y valor M estandarizado en sangre como predictor. 18 413 participantes en el estudio. IC aproximado calculado como coeficiente ± 1,96 errores estándar. El umbral publicado es p < 3,6 × 10⁻⁸. La selección local de 23 sondas es exploratoria. No se midió aceleración epigenética ni cambio longitudinal.
- 21 de 23 tienen estimación comparable. Para cg17816908, el [catálogo EWAS](https://www.ewascatalog.org/download/) registra asociaciones positivas de edad en otros análisis sanguíneos vinculados a [GSE40279](https://pubmed.ncbi.nlm.nih.gov/23177740/) y [Li y colaboradores](https://pubmed.ncbi.nlm.nih.gov/28811542/). Los modelos y unidades difieren. Para cg07122178 se descartaron desarrollo infantil y comparaciones hepáticas fetal-adulta para esta pregunta. No se imputaron las dos ausencias.
- [Páncreas, Nones y colaboradores](https://pubmed.ncbi.nlm.nih.gov/24500968/), tabla S4 según el catálogo EWAS. 167 tumores y 29 tejidos adyacentes en el estudio. Siete sondas de la lista diferencial. Se conserva p del catálogo, sin atribuir tamaño, signo o ajuste a esa columna. [Estudio adicional y tabla S3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9913221/) sitúa las cinco sondas TSS200 de SFRP1 en la isla CGI2 con mayor metilación tumoral y las otras 13 aguas arriba. No se asignaron magnitudes de grupo a sondas.
- [Riñón de células claras, tabla S6](https://doi.org/10.1371/journal.pone.0057886.s008). Cuatro sondas en la lista de hipermetilación 450K. Se cotejó p sin ajustar con EWAS y se presenta p ajustada por Benjamini–Hochberg y LogFC de la fuente. LogFC no es una diferencia de beta.
- [Supervivencia global colorrectal, TCGA, tabla S6](https://pmc.ncbi.nlm.nih.gov/articles/PMC6909551/#MOESM7). 399 pacientes y 88 muertes en la serie. Entre las 18 sondas SFRP1, ninguna alcanzó p < 0,05 en el modelo multivariable de Cox. Para cg04255616, HR ajustada 0,886 (0,567 a 1,384), p = 0,593. La tabla no evalúa TMEFF2.

Una raya indica falta de estimación o ausencia en una lista publicada de resultados seleccionados. No equivale a un efecto nulo. No se suman cohortes ni se deduce causalidad, utilidad diagnóstica o pronóstico individual. Siguen faltando efectos por posición para mama, próstata y vejiga. La evidencia de otros tejidos no resuelve esa pregunta.

## Resultados por sonda

| Sonda | Gen | Años por DE (IC 95 %) | p edad | p páncreas | p BH riñón | HR ajustada (IC 95 %) colorrectal | p supervivencia |
|---|---|---|---|---|---|---|---|
| cg10406295 | SFRP1 | 0,9 (0,785 a 1,02) | 1,39e-52 | 3,75e-22 | 1,43e-21 | 1.525(0.988-2.353) | 0,057 |
| cg21517947 | SFRP1 | 0,266 (0,171 a 0,361) | 4,37e-08 | 3,95e-22 | 1,08e-19 | 0.879(0.540-1.431) | 0,604 |
| cg06008912 | TMEFF2 | -0,187 (-0,269 a -0,105) | 7,22e-06 | 2,2e-11 | — | — | — |
| cg15910001 | TMEFF2 | 0,174 (0,086 a 0,262) | 0,000109 | — | — | — | — |
| cg23359714 | SFRP1 | 0,158 (0,0646 a 0,251) | 0,000903 | — | — | 0.987(0.641-1.522) | 0,954 |
| cg04255616 | SFRP1 | 0,166 (0,0449 a 0,287) | 0,00721 | — | — | 0.886(0.567-1.384) | 0,593 |
| cg02288301 | TMEFF2 | 0,121 (0,0191 a 0,223) | 0,02 | — | — | — | — |
| cg14904908 | SFRP1 | 0,0862 (0,00234 a 0,17) | 0,0439 | — | — | 1.055(0.686-1.621) | 0,808 |
| cg09410389 | SFRP1 | -0,0724 (-0,155 a 0,0105) | 0,0868 | — | — | 1.378(0.820-2.318) | 0,226 |
| cg03133371 | SFRP1 | 0,0855 (-0,0222 a 0,193) | 0,12 | — | — | 0.807(0.361-1.806) | 0,602 |
| cg07935886 | SFRP1 | -0,0598 (-0,139 a 0,0196) | 0,14 | — | — | 1.530(0.959-2.443) | 0,075 |
| cg24319902 | SFRP1 | -0,0758 (-0,183 a 0,0316) | 0,167 | 2,16e-22 | 1,66e-35 | 0.739(0.469-1.165) | 0,192 |
| cg01074584 | SFRP1 | -0,0524 (-0,129 a 0,0245) | 0,182 | — | — | 0.818(0.427-1.569) | 0,546 |
| cg14824386 | SFRP1 | -0,0521 (-0,129 a 0,0253) | 0,187 | — | — | 1.348(0.779-2.332) | 0,286 |
| cg01808545 | TMEFF2 | -0,0457 (-0,124 a 0,0322) | 0,25 | 1,13e-07 | — | — | — |
| cg00930833 | SFRP1 | 0,0487 (-0,0419 a 0,139) | 0,292 | — | — | 1.028(0.631-1.673) | 0,912 |
| cg03170056 | TMEFF2 | -0,0489 (-0,144 a 0,0462) | 0,313 | — | — | — | — |
| cg00000321 | SFRP1 | 0,0349 (-0,043 a 0,113) | 0,38 | — | — | 1.492(0.892-2.495) | 0,127 |
| cg01495122 | SFRP1 | -0,0276 (-0,112 a 0,0568) | 0,522 | 4,81e-20 | — | 0.805(0.523-1.239) | 0,323 |
| cg06166767 | SFRP1 | -0,0244 (-0,104 a 0,055) | 0,547 | — | — | 1.010(0.659-1.549) | 0,964 |
| cg03575666 | SFRP1 | -0,0093 (-0,0878 a 0,0692) | 0,816 | — | — | 1.101(0.681-1.779) | 0,694 |
| cg17816908 | SFRP1 | — | — | 1,79e-20 | 2,06e-23 | 1.005(0.617-1.638) | 0,982 |
| cg07122178 | SFRP1 | — | — | — | — | 0.763(0.487-1.195) | 0,237 |
