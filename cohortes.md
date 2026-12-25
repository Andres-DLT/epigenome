# Cohortes de SFRP1 y TMEFF2

24 dic 2026. Lectura asistida por IA. El criterio de inclusión está aprobado por el autor. Ha aprobado las 28 inclusiones y las 25 exclusiones, y ha registrado los 2 metaanálisis y las 3 revisiones como no cohortes. Los 2 artículos de pago constan como no evaluables. Las 60 decisiones están registradas. Publicación autorizada por el autor. El contraste de incoherencias también es asistido por IA y no lo ha revisado una persona. No es consejo médico ni valida biomarcadores.

De los 60 artículos se incluyen 28 y se excluyen 25. Otros 2 constan como no evaluables porque son de pago y falta el texto completo. No cuentan como incluidos ni como excluidos. Hay 2 metaanálisis y 3 revisiones que solo sirven como fuente de referencias. El detalle está en [cohortes.csv](cohortes.csv).

**Criterio aprobado.** Metilación del ADN de SFRP1 o TMEFF2 medida en muestras humanas de cáncer o lesión precursora, con N conocido. Incluye ADN circulante de pacientes con cáncer. Se excluyen tejido sano y lesiones benignas.

## Doble lectura

Cuatro lectores automáticos repasaron los 60 artículos sin ver la primera tabla. Al contrastar con las decisiones finales coinciden 58. Son modelos del mismo tipo, por lo que coincidir no implica acertar. Las dos diferencias se resolvieron en el texto original y se excluyen.

- 27385214. El texto completo mide la metilación en células modificadas, no en tejido.
- 31770484. Mide epitelio de trompa de Falopio en seis sujetos, no tumor. La discusión lo llama tejido de cáncer de ovario. Exclusión confirmada por el autor el 24 dic 2026.

## Contraste con los textos

Se contrastaron con el texto original las incoherencias señaladas en 21 de los 28 incluidos. En los otros 7 no había ninguna señalada y se recalcularon los recuentos del resumen, que cuadran. Se rehicieron los cálculos que cambian datos de esta página. Ninguna incoherencia obliga a retirar un artículo ni cambia un recuento de la tabla de proporciones. Sí cambian estas lecturas.

- 26482433. Las P de SFRP1 en biopsia no se reproducen con 10 muestras por grupo y sí con 15. Con 10, la diferencia entre normal y cáncer no sería significativa.
- 31128064. El HR 17,3 es univariante aunque el artículo lo llama independiente. La relación con ganglios es limítrofe, P = 0,05 sin corregir y 0,07 con Fisher.
- 31830937. La conclusión atribuye a SFRP1 en colon un resultado que las tablas dan para SFRP2.
- 34830873 y 37333823. Las P de edad 0,87 y 0,36 comparan varios grupos a la vez, no metilados con no metilados.
- 25802696. El 30,2 % cuenta solo metilación completa. Con cualquier metilación sería 60,5 % (26/43).
- 37417299. El pronóstico procede de la expresión, no de la metilación.

El detalle por artículo está en [cohortes.csv](cohortes.csv).

## Edad y metilación de SFRP1

Diez de los estudios incluidos informan esta relación. Los resultados no van todos en el mismo sentido.

| PMID | Tejido | N | Relación con mayor edad |
|---|---|---|---|
| [31830937](https://pubmed.ncbi.nlm.nih.gov/31830937/) | Colon y recto | 307 tumores y 187 adyacentes | Directa, P = 0,040, por la mayor frecuencia desde los 60 años |
| [26337424](https://pubmed.ncbi.nlm.nih.gov/26337424/) | Cerebro, gliomas | 64 | Directa, P = 0,01 |
| [25469261](https://pubmed.ncbi.nlm.nih.gov/25469261/) | Estómago y esófago | 42 gástrico, 36 esófago, 42 benignos y 20 sanos | Directa en gástrico, P = 0,027. Sin asociación en esófago |
| [30576962](https://pubmed.ncbi.nlm.nih.gov/30576962/) | Cavidad oral | 75 | Directa, sin P en el resumen |
| [32189106](https://pubmed.ncbi.nlm.nih.gov/32189106/) | Hígado pediátrico | 45 | Directa, P < 0,001 |
| [25802696](https://pubmed.ncbi.nlm.nih.gov/25802696/) | Sangre, LMA | 43 casos y 25 controles | Sin asociación, P = 0,319 |
| [31128064](https://pubmed.ncbi.nlm.nih.gov/31128064/) | Colon y recto | 54, estadios II y III | Sin asociación, P = 0,54 |
| [34830873](https://pubmed.ncbi.nlm.nih.gov/34830873/) | Páncreas | 40 descubrimiento y 58 validación | Sin asociación, P = 0,87 entre cuatro grupos y P = 0,46 en validación |
| [37333823](https://pubmed.ncbi.nlm.nih.gov/37333823/) | Páncreas | 211, estadios I y II | Sin asociación, P = 0,36 entre seis grupos |
| [40492125](https://pubmed.ncbi.nlm.nih.gov/40492125/) | Páncreas | 354 | Inversa con la fracción de metilación, rho -0,15, P < 0,01 |

En tejido o suero de adultos la relación es directa en cuatro estudios, con ausencia de asociación en el subgrupo de esófago de uno de ellos. En las series danesas de plasma pancreático no aparece o es inversa. Son comparaciones entre pacientes, casi todas sin ajustar. En 31830937 la frecuencia no sube de forma gradual, 78,8 % antes de los 45 años, 76,5 % de 45 a 60 y 88,0 % desde los 60. En 40492125 la relación inversa procede del grupo de metilación alta. No miden envejecimiento de tejido sano. La serie infantil no es comparable con las adultas. Los estudios que no mencionan la edad no equivalen a resultados nulos.

## Coincidencia con las sondas del proyecto

[36765639](https://pubmed.ncbi.nlm.nih.gov/36765639/) analiza en tumores de páncreas de TCGA siete CpG de SFRP1. Cinco están en el panel de 24 sondas: cg01495122, cg10406295, cg17816908, cg21517947 y cg24319902. Entre ellas está cg17816908, la única con señal de edad concordante en las dos listas de la validación 12. cg02388150 no figura entre las siete. Es el mejor punto de partida para comparar edad y cáncer en una misma posición, aunque el tejido es distinto.

## Riesgo de contar dos veces a las mismas personas

- Las series danesas 34830873, 37333823 y 40492125 usan muestras de BIOPAC. En 37333823 son 171 de 211. 37230892 es del mismo grupo y no se pudo comprobar.
- 28753106, 26482433 y 25405986 proceden de Semmelweis y pueden compartir pacientes.
- 34830873 y 40492125 tienen el mayor riesgo entre las danesas, por estadio IV y periodos coincidentes.
- 25705155 y 31830937 usan casos colorrectales de TCGA y pueden compartir pacientes. 36765639 y 33663520 también usan TCGA, con otros tumores.

## Proporciones con recuento comprobable

Intervalos de Wilson calculados localmente. Los ensayos y umbrales difieren, por lo que no se combinan.

| PMID | Grupo | Metilados | % e IC 95 % |
|---|---|---:|---:|
| 31830937 | Tumor colorrectal | 252/307 | 82,1 (77,4 a 86,0) |
| 31830937 | Tejido adyacente | 5/187 | 2,7 (1,1 a 6,1) |
| 31128064 | Tejido adyacente | 2/28 | 7,1 (2,0 a 22,6) |
| 34675538 | Tumor renal | 52/123 | 42,3 (33,9 a 51,1) |
| 34675538 | Tejido renal no tumoral | 0/45 | 0,0 (0,0 a 7,9) |
| 32189106 | Hígado pediátrico | 18/45 | 40,0 (27,0 a 54,5) |
| 34830873 | Plasma, páncreas, descubrimiento | 21/40 | 52,5 (37,5 a 67,1) |
| 34830873 | Plasma, páncreas, validación | 29/58 | 50,0 (37,5 a 62,5) |
| 37333823 | Plasma, páncreas estadios I y II | 43/211 | 20,4 (15,5 a 26,3) |
| 31524773 | Tumor colorrectal | 70/85 | 82,4 (72,9 a 89,0) |
| 31524773 | Suero, cáncer colorrectal | 66/85 | 77,6 (67,7 a 85,2) |
| 31524773 | Tejido, controles | 14/40 | 35,0 (22,1 a 50,5) |
| 31524773 | Suero, controles | 12/40 | 30,0 (18,1 a 45,4) |
| 31128064 | Tumor colorrectal | 39/54 | 72,2 (59,1 a 82,4) |
| 32007530 | Adenoma colorrectal | 34/40 | 85,0 (70,9 a 92,9) |
| 40492125 | Plasma, páncreas metastásico | 217/354 | 61,3 (56,1 a 66,2) |
| 37230892 | Plasma, páncreas metastásico | 23/52 | 44,2 (31,6 a 57,7) |
| 28598118 | Plasma, hígado | 62/105 | 59,0 (49,5 a 68,0) |
| 25469261 | Suero, gástrico | 13/42 | 31,0 (19,1 a 46,0) |
| 25469261 | Suero, esófago | 14/36 | 38,9 (24,8 a 55,1) |
| 25469261 | Suero, sanos | 1/20 | 5,0 (0,9 a 23,6) |
| 26337424 | Gliomas | 47/64 | 73,4 (61,5 a 82,7) |
| 25802696 | LMA | 13/43 | 30,2 (18,6 a 45,1) |
| 25802696 | Sangre, sanos | 0/25 | 0,0 (0,0 a 13,3) |
| 37096508 | LLA infantil, diagnóstico | 19/43 | 44,2 (30,4 a 58,9) |
| 37096508 | LLA infantil, remisión | 5/43 | 11,6 (5,1 a 24,5) |
| 29146058 | Ovario seroso de alto grado | 7/13 | 53,8 (29,1 a 76,8) |
| 25652468 | Vías biliares | 61/73 | 83,6 (73,4 a 90,3) |
| 28128743 | Riñón, TMEFF2 | 25/42 | 59,5 (44,5 a 73,0) |

## Resultados que se contradicen

El pronóstico colorrectal no es consistente. En 31128064 la metilación de SFRP1 se asocia con peor supervivencia, con un intervalo muy ancho. En 25705155 también (HR 1,93, IC de 1,12 a 3,33), pero el corte se eligió para maximizar la diferencia. En 31830937 la hipermetilación conjunta de SFRP1 y SFRP2 se asocia con mejor supervivencia (HR 0,333, IC de 0,159 a 0,694), en 43 pacientes con 8 muertes. SFRP1 por sí solo se asocia a mejor supervivencia sin ajustar (HR 0,505, IC de 0,336 a 0,760), pero no tras ajustar (HR 0,672, IC de 0,437 a 1,032).

## Límites

27570179 y 42594497 son de pago y solo se leyó el resumen. Tampoco hubo acceso al texto de 28753106 ni de 28128743. Los suplementos no se revisaron. De 12 de los 28 incluidos solo se leyó el resumen. Las incoherencias de los artículos no incluidos no se contrastaron y no figuran en el CSV.

## Decisiones pendientes

Ninguna por PMID. 27570179 y 42594497 se pueden reabrir si se consigue el texto completo.
