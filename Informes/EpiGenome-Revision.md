# EpiGenome · Control del cribado de 40 resúmenes

Corte del 21 de diciembre de 2026. Dos lecturas automatizadas del mismo tipo de modelo con el mismo criterio, sin ver las etiquetas de la regla. No hay dictamen humano. No usar estas etiquetas para decisiones clínicas.

| Coincidencia en la misma frase | Incluir en ambas | Excluir en ambas | Incierto en ambas | Decisiones distintas | Total |
|---|---:|---:|---:|---:|---:|
| Sí | 18 | 10 | 1 | 0 | 29 |
| No | 2 | 8 | 1 | 0 | 11 |
| Total | 20 | 18 | 2 | 0 | 40 |

Las dos pasadas coincidieron en 40 de 40 decisiones, incluidas las coincidencias inciertas. Coincidir no implica acertar. Las diferencias de tipo de estudio se registran aparte en el informe interactivo.

## Primero, revisar los casos dudosos

La comparación textual solo detecta vocabulario dentro de una oración. La lectura asistida examina si el vínculo forma parte de la pregunta o el análisis del artículo. No se ha estimado la precisión de ninguno de los dos métodos.

- [41213084](https://pubmed.ncbi.nlm.nih.gov/41213084/) · Revisar criterio · A incierto, B incierto.
- [42649186](https://pubmed.ncbi.nlm.nih.gov/42649186/) · Revisar criterio · A incierto, B incierto.
- [42442510](https://pubmed.ncbi.nlm.nih.gov/42442510/) · Contrastar frase · A excluir, B excluir.
- [42549039](https://pubmed.ncbi.nlm.nih.gov/42549039/) · Contrastar frase · A excluir, B excluir.
- [42755069](https://pubmed.ncbi.nlm.nih.gov/42755069/) · Contrastar frase · A excluir, B excluir.
- [42759768](https://pubmed.ncbi.nlm.nih.gov/42759768/) · Contrastar frase · A excluir, B excluir.
- [42792976](https://pubmed.ncbi.nlm.nih.gov/42792976/) · Contrastar frase · A excluir, B excluir.
- [42843261](https://pubmed.ncbi.nlm.nih.gov/42843261/) · Contrastar frase · A excluir, B excluir.
- [42924727](https://pubmed.ncbi.nlm.nih.gov/42924727/) · Contrastar frase · A incluir, B incluir.
- [42947581](https://pubmed.ncbi.nlm.nih.gov/42947581/) · Contrastar frase · A incluir, B incluir.
- [42951388](https://pubmed.ncbi.nlm.nih.gov/42951388/) · Contrastar frase · A excluir, B excluir.
- [42976972](https://pubmed.ncbi.nlm.nih.gov/42976972/) · Contrastar frase · A excluir, B excluir.
- [43184757](https://pubmed.ncbi.nlm.nih.gov/43184757/) · Contrastar frase · A excluir, B excluir.
- [43210976](https://pubmed.ncbi.nlm.nih.gov/43210976/) · Contrastar frase · A excluir, B excluir.

## Reproducción

Ejecutar python EpiGenome/revision-local/generar.py. Para la revisión humana usar Lector.html antes de abrir el informe de IA. Ver SPEC.md. Ningún registro fue retirado de la biblioteca.
