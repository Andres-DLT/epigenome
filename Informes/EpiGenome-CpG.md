# EpiGenome · Regiones CpG compartidas

21 dic 2026 · TCGA mediante UALCAN · Exploratorio

Mama presenta las mayores diferencias de mediana entre edades de los tres cánceres en ambos genes. En próstata destacan los resultados de SFRP1. En vejiga, TMEFF2 difiere entre tejido normal y tumor, sin señal estadística por edad en este contraste.

Cada fila compara medianas de beta del promotor en dos grupos. Tumor compara tejido normal con tumor primario. Edad compara tumores de 41–60 con 61–80 años. Δ indica la segunda mediana menos la primera. UALCAN informa pruebas t no pareadas de medias. Sus valores p no prueban la diferencia de medianas. El filtro aplicado es p < 0,05/6 por separado para cada pregunta. Colon se presenta solo como referencia. Los grupos de edad cubren parte del total y las dos mediciones génicas pueden pertenecer a los mismos casos.

La coincidencia de 23 identificadores y su anotación establece cobertura común. El portal no ofrece aquí efectos por sonda. No se puede deducir que esas 23 posiciones cambien, ni que la edad cause cambios tumorales. Datos transversales sin ajuste local por subtipo, sexo, pureza tumoral o composición celular. La edad es cronológica. Los resultados no tienen uso diagnóstico.

## Tumor

| Órgano | Gen | n inicial | β inicial | n final | β final | Δ | p publicada | Pasa filtro |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Mama | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BRCA&genenam=SFRP1) | 97 | 0,274 | 793 | 0,357 | 0,083 | <1e-12 | Sí |
| Mama | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BRCA&genenam=TMEFF2) | 97 | 0,074 | 793 | 0,155 | 0,081 | 1,624e-12 | Sí |
| Próstata | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=PRAD&genenam=SFRP1) | 50 | 0,417 | 502 | 0,483 | 0,066 | 9,992e-16 | Sí |
| Próstata | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=PRAD&genenam=TMEFF2) | 50 | 0,079 | 502 | 0,055 | -0,024 | 0,5818 | No |
| Vejiga | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BLCA&genenam=SFRP1) | 21 | 0,264 | 418 | 0,266 | 0,002 | 0,1569 | No |
| Vejiga | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BLCA&genenam=TMEFF2) | 21 | 0,084 | 418 | 0,145 | 0,061 | 2,192e-05 | Sí |
| Colon | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=COAD&genenam=SFRP1) | 37 | 0,319 | 313 | 0,492 | 0,173 | <1e-12 | Referencia |
| Colon | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=COAD&genenam=TMEFF2) | 37 | 0,113 | 313 | 0,525 | 0,412 | <1e-12 | Referencia |

## Edad

| Órgano | Gen | n inicial | β inicial | n final | β final | Δ | p publicada | Pasa filtro |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Mama | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BRCA&genenam=SFRP1) | 374 | 0,338 | 306 | 0,380 | 0,042 | 0,0003968 | Sí |
| Mama | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BRCA&genenam=TMEFF2) | 374 | 0,133 | 306 | 0,185 | 0,052 | 2,29e-05 | Sí |
| Próstata | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=PRAD&genenam=SFRP1) | 227 | 0,475 | 275 | 0,490 | 0,015 | 0,0003811 | Sí |
| Próstata | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=PRAD&genenam=TMEFF2) | 227 | 0,055 | 275 | 0,054 | -0,001 | 0,005921 | Sí |
| Vejiga | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BLCA&genenam=SFRP1) | 108 | 0,232 | 260 | 0,271 | 0,039 | 0,9069 | No |
| Vejiga | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=BLCA&genenam=TMEFF2) | 108 | 0,119 | 260 | 0,150 | 0,031 | 0,6756 | No |
| Colon | [SFRP1](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=COAD&genenam=SFRP1) | 96 | 0,456 | 165 | 0,508 | 0,052 | 3,68e-05 | Referencia |
| Colon | [TMEFF2](https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype=COAD&genenam=TMEFF2) | 96 | 0,462 | 165 | 0,536 | 0,074 | 6,48e-05 | Referencia |

En próstata, TMEFF2 muestra una diferencia de medianas de apenas −0,001 entre edades aunque la prueba de medias supera el filtro. Debe revisarse la distribución antes de interpretar la magnitud. En vejiga, la diferencia de medianas de SFRP1 por edad tampoco sustituye a la prueba publicada.

## Regiones comunes a mama, próstata y vejiga

TSS200 y TSS1500 son etiquetas de proximidad al inicio de transcripción. Se exigió coincidencia del identificador y la etiqueta. Las mismas sondas figuran en colon.

**SFRP1 · TSS200 (5)** cg01495122, cg10406295, cg17816908, cg21517947, cg24319902

**SFRP1 · TSS1500 (13)** cg00000321, cg00930833, cg01074584, cg03133371, cg03575666, cg04255616, cg06166767, cg07122178, cg07935886, cg09410389, cg14824386, cg14904908, cg23359714

**TMEFF2 · TSS200 (2)** cg01808545, cg06008912

**TMEFF2 · TSS1500 (3)** cg02288301, cg03170056, cg15910001

## Cotejo con estudios publicados

Mama · [Un estudio de 130 tumores](https://pubmed.ncbi.nlm.nih.gov/16449975/) encontró metilación de SFRP1 en el 61 %. [Otro estudio](https://pubmed.ncbi.nlm.nih.gov/25123395/) observó diferencias en TMEFF2, con controles más jóvenes. La frecuencia de positivos no equivale a beta.

Próstata · [Un estudio por PCR](https://pmc.ncbi.nlm.nih.gov/articles/PMC2409889/) registró hipermetilación infrecuente de SFRP1. No se equiparan umbrales de positividad y resúmenes de promotor. Para TMEFF2, el contraste tumoral de UALCAN no supera el filtro. Falta replicación externa por sonda.

Vejiga · [SFRP1 en 45 pares](https://pmc.ncbi.nlm.nih.gov/articles/PMC3402742/) fue positivo en 28 tumores y 6 tejidos adyacentes. La diferencia no se confirma con el resumen del promotor de UALCAN. [TMEFF2 en vejiga](https://pubmed.ncbi.nlm.nih.gov/20975101/) difirió en tejido tumoral frente a mucosa normal. No se traslada el rendimiento de un panel multigénico a un gen individual.

## Prioridad de réplica

cg04255616 de SFRP1 figura también en una [región estudiada en cáncer colorrectal](https://pmc.ncbi.nlm.nih.gov/articles/PMC6909551/). Es una candidata de seguimiento. Las [sondas históricas de TMEFF2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3084709/) cg06856528 y cg18221862 no están entre las cinco de este panel. Obtener estadísticas agregadas independientes por sonda, con efectos e intervalos, antes de afirmar replicación.
