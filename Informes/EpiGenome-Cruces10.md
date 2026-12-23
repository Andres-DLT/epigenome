# EpiGenome · Cruces de la fase 10

El catálogo de 500 PMID es un corte dirigido del 21 de diciembre de 2026. En 164 títulos hay menciones tanto de cáncer como de envejecimiento. Incluir los resúmenes añade 33 registros. Algunas coincidencias se deben al contexto introductorio o a referencias a otros trabajos. Los recuentos se superponen y dependen de los términos de búsqueda y de los cupos por área.

## Qué revisar primero

En los 197 registros del cruce ampliado, dos contienen términos asociados con SFRP1. [PMID 36661526](https://pubmed.ncbi.nlm.nih.gov/36661526/) aborda señalización en leucemia y compara grupos de edad. [PMID 35307512](https://pubmed.ncbi.nlm.nih.gov/35307512/) es una revisión sobre metilación en cáncer colorrectal. No pueden tratarse como dos réplicas del efecto de una sonda. El mismo cruce no recuperó menciones de TMEFF2.

Ningún título o resumen del corte menciona literalmente cg10406295 o cg17816908. Esto no descarta resultados en material suplementario. Para evaluar la asociación de cg10406295 con edad se necesitan estimaciones de estudios independientes de sangre adulta y sus errores estándar. Registrar por separado tejido, contraste, escala y ajuste. Para los estudios de mama, separar tejido sano, adyacente y tumoral antes de comparar relojes.

## Menciones de dos áreas por documento

| Cruce | Título | Título o resumen |
|---|---:|---:|
| Cáncer y envejecimiento | 164 | 197 |
| Cáncer y neurociencias | 5 | 26 |
| Cáncer y metabolismo | 16 | 79 |
| Cáncer y ambiente | 9 | 40 |
| Envejecimiento y neurociencias | 17 | 43 |
| Envejecimiento y metabolismo | 15 | 81 |
| Envejecimiento y ambiente | 13 | 51 |
| Neurociencias y metabolismo | 4 | 22 |
| Neurociencias y ambiente | 3 | 15 |
| Metabolismo y ambiente | 4 | 30 |

## Comprobación

El archivo EpiGenome-Cruces10.csv recoge por PMID las marcas, genes, contexto y número de pasajes candidatos por tipo de pregunta, con un máximo de seis por tipo. Los códigos C, A, N, M y E corresponden a cáncer, envejecimiento, neurociencias, metabolismo y ambiente. Cada enlace abre el registro original. Las detecciones de términos no determinan causalidad, especie, replicación ni indicación clínica.

Desde LABORATORIO ejecutar Edicion/.venv/Scripts/python.exe Edicion/cruces10.py. La rutina comprueba que cada fragmento procede del resumen indicado, que la lista de artículos similares no contiene el artículo de origen y que se cumplen los recuentos de referencia. No requiere servicios externos.
