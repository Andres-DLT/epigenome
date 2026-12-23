# EpiGenome · Catálogo de 1.000 publicaciones

Corte reproducible del 22 de diciembre de 2026. Mantiene las 500 entradas anteriores en el mismo orden. Las 500 nuevas se eligieron de un bloque histórico entre 2000 y 2023. La [fuente bibliográfica es Europe PMC](https://europepmc.org/). Las consultas completas y la huella de cada respuesta están en EpiGenome/fase11/cortes.

Se revisaron 1.151 filas históricas de 1.094 PMID distintos. El filtro excluye tipos de publicación y avisos editoriales definidos en construir.py, así como títulos normalizados, PMID o DOI no vacíos repetidos. Un índice puede omitir alertas tardías. Resultado de la unión, 1.000 PMID, 995 DOI distintos y 5 registros sin DOI. Hay 282 referencias etiquetadas como Review. No se deduplicaron cohortes entre artículos, ni se restringió a humanos.

| Cupo de incorporación | Nuevos registros |
|---|---:|
| Relojes y tumores seleccionados | 45 |
| Cáncer y edad | 140 |
| SFRP1 o TMEFF2 | 70 |
| Envejecimiento | 65 |
| Oncología | 60 |
| Neurociencias | 40 |
| Metabolismo | 40 |
| Ambiente | 40 |

El primer grupo elegible con cupo disponible se asigna a cada PMID. Las áreas del panel, que permiten solapamiento, se calculan después. El muestreo por cupos favorece las prioridades de esta fase e impide estimar prevalencia o fuerza de asociación por frecuencia.

## Cómo leer las respuestas

El asistente recupera títulos y segmentos de los resúmenes en su idioma original. Interpreta términos en español e inglés mediante un vocabulario limitado. Revisa las etiquetas visibles. Exige todas las áreas y genes detectados y cualquiera de las localizaciones indicadas. Las palabras restantes ayudan a ordenar cuando hay filtros reconocidos. Puedes encadenar cuatro filtros. No interpreta de forma general negaciones ni preguntas causales. No introducir información privada.

BM25 y TF-IDF son dos métodos de recuperación. Los modelos de texto o de vectores configurados pueden elegir entre los seis pasajes preseleccionados por BM25. Solo se envían los fragmentos y términos de un vocabulario fijo. Se excluye la pregunta libre del tráfico a los proveedores. Los modelos remotos están desactivados por defecto y requieren confirmación en cada consulta. Consultar EpiGenome-Modelos10.md. Un motor puede abstenerse. La concordancia de dos motores no es replicación científica. Los informes descargables incluyen referencias, sin distribuir los resúmenes.

Los cortes F9 y F10 mantienen sus propias reglas. Las nuevas adquisiciones diarias se revisan aparte antes de incorporarlas. No reescribir el corte para conservar la comparación con la Mac. Ejecutar Edicion/.venv/Scripts/python.exe EpiGenome/fase11/construir11.py desde LABORATORIO para reconstruirlo sin red. Para comparar un corte posterior usar otro directorio.
