# MGMT y glioblastoma · comparación exploratoria
Revisión inicial de dos publicaciones, 20 de diciembre de 2026. Falta una segunda extracción ciega. La búsqueda fue dirigida, sin pretensión de exhaustividad.

## Pregunta del plan
¿La diferencia de medianas de supervivencia global es mayor en el subgrupo metilado? Dentro de cada subgrupo se restó la mediana con radioterapia sola de la mediana con radioterapia más temozolomida. Las unidades son meses.

| Publicación | MGMT evaluable / total | Metilado | No metilado |
|---|---:|---:|---:|
| Hegi 2005 | 206/573 | 6,4 | 0,9 |
| Perry 2017 | 354/562 | 5,8 | 2,1 |

El orden descriptivo coincide en ambos estudios. La comparación es parcial. Perry incluyó personas de 65 años o más y empleó radioterapia de 3 semanas. El ensayo de Stupp, base del análisis de Hegi, usó seis semanas. No se combinaron los estudios ni se asumió una replicación exacta.

## Incertidumbre
En Perry, los cocientes de riesgos instantáneos de muerte del grupo combinado frente a radioterapia sola fueron los siguientes.
- Metilado (n = 165). HR 0,53, IC 95 % 0,38–0,73.
- No metilado (n = 189). HR 0,75, IC 95 % 0,56–1,01.

Los intervalos corresponden a las HR. No son intervalos de la resta de medianas. El valor p de interacción comunicado fue 0,08. La dirección descriptiva no demuestra que la metilación modifique el efecto del tratamiento. No permite atribuir causalidad al marcador ni formular recomendaciones individuales.

## Procedencia
- [Stupp 2005, diseño](https://www.nejm.org/doi/abs/10.1056/NEJMoa043330)
- [Hegi 2005, MGMT](https://doi.org/10.1056/NEJMoa043331) y la ficha local EpiGenome/datos/FUENTES.md
- [Perry 2017, resumen](https://pubmed.ncbi.nlm.nih.gov/28296618/) y [métodos](https://doi.org/10.1056/NEJMoa1611977)
- Reproducir desde la raíz con python EpiGenome/comparar_mgmt.py. El archivo perry_2017.json contiene la transcripción de comprobación.

