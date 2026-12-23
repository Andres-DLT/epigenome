# Cómo leer y comprobar los datos de EpiGenome

El archivo [resumen.json](resumen.json) recoge resultados publicados de dos estudios en seres humanos. Los estudios responden a preguntas diferentes y se presentan por separado. Las cifras son agregadas. No contienen datos de pacientes, estimaciones personales ni recomendaciones de tratamiento.

## 1. Glioblastoma y metilación del promotor de MGMT

**¿Qué observaron los investigadores al comparar los dos tratamientos dentro de cada grupo?**

El gen *MGMT* participa en la reparación del ADN. La metilación de su promotor, una región que regula la actividad del gen, puede reducir su expresión. En este estudio, los investigadores midieron esa marca en las muestras tumorales disponibles. El ensayo asignó al azar el tratamiento. El estado de metilación era una característica del tumor.

En el ensayo participaron 573 personas. Los investigadores pudieron evaluar el promotor en 206 casos, un 36 % del total. De estos, 92 presentaban metilación (45 % redondeado). La disponibilidad de muestras limita la generalización de los resultados.

| Promotor de MGMT | Tratamiento | Personas | Mediana de supervivencia global en meses | IC del 95 % en meses |
|---|---|---:|---:|---:|
| Metilado | Radioterapia | 46 | 15,3 | 13,0–20,9 |
| Metilado | Radioterapia y temozolomida | 46 | 21,7 | 17,4–30,4 |
| No metilado | Radioterapia | 54 | 11,8 | 9,7–14,1 |
| No metilado | Radioterapia y temozolomida | 60 | 12,7 | 11,6–14,4 |

La mediana es el momento en que la supervivencia estimada del grupo llega al 50 %. El intervalo de confianza (IC) indica la incertidumbre de esa estimación. La resta de las medianas publicadas da **6,4 meses** en el grupo con metilación y **0,9 meses** en el grupo sin metilación. Estas diferencias descriptivas entre grupos no predicen cuánto vivirá una persona.

Las pruebas de supervivencia compararon las curvas de ambos tratamientos dentro de cada subgrupo. En el grupo con metilación, *p* = 0,007. En el grupo sin metilación, *p* = 0,06. Este último resultado deja incertidumbre sobre el efecto. Para sostener que el efecto del tratamiento cambia según la metilación haría falta evaluar directamente la interacción entre ambos factores. Comparar los dos valores de *p* es insuficiente.

Los resultados corresponden a un estudio de 2005. El ensayo no evaluó si cambiar la metilación cura el glioblastoma.

### Procedencia de las cifras

- [Stupp et al. (2005), ensayo principal](https://pubmed.ncbi.nlm.nih.gov/15758009/). El resumen indica el total de 573 participantes asignados al azar.
- [Hegi et al. (2005), análisis del promotor de MGMT](https://pubmed.ncbi.nlm.nih.gov/15758010/). El resumen indica los 206 casos evaluables, la proporción con metilación y las medianas, los intervalos y el valor de *p* en ese subgrupo. [Artículo original](https://doi.org/10.1056/NEJMoa043331).
- Ashkan et al. (2023), [tabla A1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10302387/#jpm-13-00999-t0A1) y [tabla A2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10302387/#jpm-13-00999-t0A2). Las filas de Hegi et al. desglosan las cuatro cifras de participantes por grupo y tratamiento. Para el total aleatorizado se usa el ensayo original de Stupp.
- [Yu et al. (2020), tabla 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6979006/#T1). Las filas de Hegi et al., columnas de supervivencia global (OS), recogen las cuatro medianas y sus intervalos.
- [Pham et al. (2025), discusión](https://pmc.ncbi.nlm.nih.gov/articles/PMC11968476/#Sec13). El párrafo sobre el ensayo de 2005 recoge los dos contrastes, incluido *p* = 0,06 en el subgrupo sin metilación. Los datos de la cohorte posterior de Pham no se han incorporado.

En el JSON, `rt` significa radioterapia sola y `combinado` significa radioterapia con temozolomida. El prefijo `n_` identifica el número de participantes y `ic95_` da los límites inferior y superior en meses. El campo `p` corresponde al contraste de supervivencia dentro de cada grupo.

## 2. ¿Con qué precisión estima el reloj de Horvath la edad cronológica?

El reloj de Horvath de 2013 combina la información de metilación de 353 sitios del ADN. Aquí se reproducen resultados de su evaluación en datos de prueba, separados de los empleados para ajustar el modelo.

El modelo tuvo una **mediana de error absoluto de 3,6 años** y una **correlación de Pearson de 0,96** en el conjunto global de prueba (figura 2A). Estos dos valores proceden del artículo. El conjunto global abarca más muestras que la selección didáctica de ocho paneles de la tabla.

| Panel | Tipo de muestra | Mediana del error absoluto en años | Correlación de Pearson |
|---|---|---:|---:|
| 2G | Corteza occipital | 1,5 | 0,98 |
| 2Q | Saliva | 2,7 | 0,83 |
| 2E | Sangre total | 3,7 | 0,95 |
| 2M | Riñón | 4,6 | 0,86 |
| 2O | Pulmón | 5,2 | 0,87 |
| 2N | Hígado | 6,7 | 0,89 |
| 2L | Corazón | 12,0 | 0,77 |
| 2P | Músculo esquelético | 18,0 | 0,70 |

- **Error absoluto** (`error`). Se calcula la distancia entre la edad estimada y la cronológica para cada muestra y se toma la mediana. Las diferencias en ambas direcciones cuentan igual. Un error de 18 años no indica que el músculo envejezca 18 años más deprisa.
- **Correlación de Pearson** (`r`). Mide hasta qué punto ambas edades varían juntas de forma lineal. Un valor alto puede coexistir con errores grandes si el reloj sobreestima sistemáticamente la edad.
- **Comparabilidad.** La composición de las cohortes, su distribución de edades y las diferencias técnicas influyen en los resultados. Estos datos no permiten ordenar los órganos por velocidad de envejecimiento, diagnosticar enfermedades ni demostrar rejuvenecimiento.

### Procedencia de las cifras

- [Horvath (2013), figura 2 y su leyenda](https://pmc.ncbi.nlm.nih.gov/articles/PMC4015143/#F2). El panel A resume la evaluación global. El campo `panel` identifica el origen de cada fila. La figura 1 contiene resultados de entrenamiento, excluidos de esta vista.
- [Corrección publicada por Horvath en 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4427927/). El autor corrigió un error de cálculo en tejidos tumorales y confirmó la validez de los resultados en tejidos no tumorales que se usan aquí.

## Revisión y reutilización

Se transcribieron cifras de los artículos y sus resúmenes sin recalcular los análisis a partir de muestras individuales. Para comprobar una actualización, coteja cada fila con la fuente correspondiente. En la vista de glioblastoma deben sumar 206 los cuatro grupos de tratamiento. En la vista de edad, conserva los identificadores de los paneles y el resultado global publicado, sin promediar los ocho valores. El JSON usa el punto decimal y las tablas usan la coma decimal.
