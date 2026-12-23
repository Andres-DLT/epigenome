# ¿Qué cambios de metilación comparten el cáncer y el envejecimiento?

2026-12-20 · Análisis exploratorio de publicaciones seleccionadas. Sin datos individuales.

## Mama · Johnson y colaboradores

En tejido mamario, 24 de 204 sitios CpG seleccionados por su asociación con la edad en tejido sano también cambiaron en la misma dirección en tumores (11,76 %). El contraste tumoral se ajustó por edad. Es una proporción de sitios preseleccionados, no una probabilidad de cáncer.

Cálculo local = 100 × sitios concordantes / sitios asociados con la edad. La selección impide interpretar esta fracción como enriquecimiento por sí sola.

## Cinco tejidos · Pérez y colaboradores

mama, riñón, tiroides, piel, cerebro.

En el análisis conjunto de cinco tejidos, la coincidencia observada fue 1,66 veces la esperada para ganancias de metilación y 1,32 veces para pérdidas. Este análisis agrupa tejidos y no estima una proporción de pacientes.

| Cambio | CpG compartidos | Esperados por azar | Observados / esperados | OR publicada | OR sin piel |
|---|---:|---:|---:|---:|---:|
| Ganancia | 24442 | 14689 | 1,66 | 2,61 | 3,00 |
| Pérdida | 14521 | 11021 | 1,32 | 1,60 | 0,80 |

Al excluir piel, la razón de momios (OR) publicada para pérdidas pasó de 1,60 a 0,80, por debajo de 1. Para ganancias pasó de 2,61 a 3,00. El exceso de coincidencias para pérdidas depende de los tejidos incluidos.

La división de los conteos observados por los esperados se calculó localmente. Los esperados y las OR proceden del artículo. Las OR son otra medida, no el cociente de esas dos columnas. No se recalcularon pruebas de significación ni se combinaron los estudios.

## Alcance

Son asociaciones. No demuestran que envejecer cause cáncer a través de estos cambios ni que un tumor sea envejecimiento acelerado. No se pueden extrapolar al glioblastoma individual.

Pendiente de extracción independiente y comparación tejido por tejido con criterios de selección equivalentes.

## Referencias

- [Johnson et al. 2014, resultados y tabla suplementaria S5](https://pmc.ncbi.nlm.nih.gov/articles/PMC3962537/)
- [Pérez et al. 2018, apartado 2.5, figura 4c y figura suplementaria S6](https://onlinelibrary.wiley.com/doi/10.1111/acel.12744)

Reproducir desde la raíz con python EpiGenome/cancer_edad.py. Datos en EpiGenome/datos/cancer_edad.json.
