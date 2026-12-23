# EpiGenome · Verificación retrospectiva de 24 sondas

## ¿Qué se reproduce?

El panel original de 23 sondas se amplió con cg02388150. Se cotejaron 22 estimaciones sanguíneas de [Generation Scotland](https://doi.org/10.7488/ds/3792) y 13 filas relativas a 12 sondas en las tablas filtradas de [GTEx](https://pmc.ncbi.nlm.nih.gov/articles/PMC11308253/). Los datos repetidos de fases anteriores permiten comprobar cálculos, sin añadir participantes. Los huecos del CSV son valores desconocidos. El contraste de Li y GSE40279 se limita a las 23 sondas de la extracción original. Se mantiene un denominador conservador de 24 para el ajuste.

- **SFRP1 cg02388150**. En sangre escocesa el coeficiente lineal es 0.1671 años por desviación estándar del valor M (IC 95 % aproximado de 0.0782 a 0.2560, p = 0.0002307, p × 24 = 0.00554). Supera el filtro retrospectivo del panel, pero queda lejos del [umbral epigenómico](https://pmc.ncbi.nlm.nih.gov/articles/PMC9976489/) de 3,6 × 10⁻⁸. El ajuste de 24 pruebas no corrige la selección previa de candidatos. [Galamb, tablas 2 y 3](https://www.wjgnet.com/1007-9327/full/v22/i47/10325.htm) informan diferencias de beta en colon para la misma posición. Las comparaciones de tejidos y desenlaces distintos no replican el efecto del cáncer ajustado por edad.
- **SFRP1 cg17816908**. Única de las 23 posiciones originales con signo concordante y p inferior a 0,05/24 en las dos listas de edad preseleccionadas del [catálogo EWAS](https://www.ewascatalog.org/download/). Se recupera el resultado de la fase 8 en [Li](https://pmc.ncbi.nlm.nih.gov/articles/PMC5557932/) y el reanálisis de [GSE40279](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE40279). Se conservan las escalas por separado. No se verificó solapamiento individual.
- **SFRP1 cg10406295**. Señal de edad en Escocia, sin par evaluable en las dos listas anteriores. Para **TMEFF2** tampoco se estableció replicación de una misma posición en estas dos listas. Una lista filtrada no permite descartar un efecto.

## Metilación del promotor de SFRP1 en carcinomas colorrectales

| Población | Tumores positivos | Proporción e IC 95 % de Wilson |
|---|---:|---:|
| Ontario | 521/549 | 94,9 % (92,7 a 96,4 %) |
| Terranova | 655/696 | 94,1 % (92,1 a 95,6 %) |
| Serie de 72 carcinomas | 67/72 | 93,1 % (84,8 a 97,0 %) |

Los dos primeros recuentos se transcribieron de [Ontario y Terranova, tabla I](https://pmc.ncbi.nlm.nih.gov/articles/PMC3140140/) y el tercero de [otra serie publicada](https://pmc.ncbi.nlm.nih.gov/articles/PMC4087771/). Los intervalos se calcularon localmente. Los ensayos y los umbrales pueden diferir. Son proporciones en tumores seleccionados. No permiten estimar por sí solas especificidad, riesgo, efecto de edad o rendimiento de una CpG concreta.

## Resultado que limita la hipótesis

En la [tabla 4 del estudio de multiplicidad colorrectal](https://pmc.ncbi.nlm.nih.gov/articles/PMC2808250/), los OR ajustados para SFRP1 y TMEFF2 fueron 1,06 (IC 95 % 0,87 a 1,29) y 1,13 (0,89 a 1,44). Ambos intervalos incluyen 1. La tabla 3 presenta una inconsistencia en TMEFF2, 15 + 36 exceden los 41 casos solitarios. Se excluyó ese recuento del cálculo. En [vejiga](https://pubmed.ncbi.nlm.nih.gov/20975101/) el resultado urinario del panel de tres genes no es atribuible a TMEFF2 aislado.

## Decisión

Conservar las candidatas para investigación. Falta una cohorte independiente con la misma CpG, tejido, comparación, ajuste por edad y composición celular. Congelar el análisis antes de incorporar resultados. La revisión actual no establece causalidad ni validez diagnóstica, pronóstica o clínica. Ver EpiGenome-Validacion12.csv y ejecutar EpiGenome/validacion12/validar.py para reproducir los cálculos sobre tablas agregadas.
