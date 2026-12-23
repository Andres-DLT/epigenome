"""Contraste descriptivo según el plan de 90 días. Datos publicados agregados."""
from decimal import Decimal
from pathlib import Path
import json
base=Path(__file__).resolve().parent

def cargar(name):
    return json.loads((base/'datos'/name).read_text(encoding='utf8'),parse_float=Decimal)

def numero(n):
    return str(n).replace('.',',')

def contrastes(datos):
    grupos={g['estado']:g for g in datos['grupos']}
    if set(grupos)!={'Metilado','No metilado'} or len(datos['grupos'])!=2:
        raise ValueError("Grupos duplicados o incompletos")
    if sum(g['n'] for g in grupos.values())!=datos['evaluables'] or not 0<datos['evaluables']<=datos['total']:
        raise ValueError("Tamaños incompatibles")
    return [grupos[k]['combinado']-grupos[k]['rt'] for k in ['Metilado','No metilado']]

def informe():
    h,p=cargar('resumen.json')['hegi'],cargar('perry_2017.json')
    filas=[]
    for titulo,d in [('Hegi 2005',h),('Perry 2017',p)]:
        dm,dn=contrastes(d)
        filas.append(f"| {titulo} | {d['evaluables']}/{d['total']} | {numero(dm)} | {numero(dn)} |")
    return f"""# MGMT y glioblastoma · comparación exploratoria
Revisión inicial de dos publicaciones, 20 de diciembre de 2026. Falta una segunda extracción ciega. La búsqueda fue dirigida, sin pretensión de exhaustividad.

## Pregunta del plan
¿La diferencia de medianas de supervivencia global es mayor en el subgrupo metilado? Dentro de cada subgrupo se restó la mediana con radioterapia sola de la mediana con radioterapia más temozolomida. Las unidades son meses.

| Publicación | MGMT evaluable / total | Metilado | No metilado |
|---|---:|---:|---:|
{chr(10).join(filas)}

El orden descriptivo {'coincide' if all(contrastes(d)[0]>contrastes(d)[1] for d in (h,p)) else 'no coincide'} en ambos estudios. La comparación es parcial. Perry incluyó personas de {p['edad_minima']} años o más y empleó radioterapia de {p['semanas_rt']} semanas. El ensayo de Stupp, base del análisis de Hegi, usó seis semanas. No se combinaron los estudios ni se asumió una replicación exacta.

## Incertidumbre
En Perry, los cocientes de riesgos instantáneos de muerte del grupo combinado frente a radioterapia sola fueron los siguientes.
{chr(10).join('- '+g['estado']+' (n = '+str(g['n'])+'). HR '+numero(g['hr_muerte'])+', IC 95 % '+numero(g['ic95_hr'][0])+'–'+numero(g['ic95_hr'][1])+'.' for g in p['grupos'])}

Los intervalos corresponden a las HR. No son intervalos de la resta de medianas. El valor p de interacción comunicado fue {numero(p['p_interaccion'])}. La dirección descriptiva no demuestra que la metilación modifique el efecto del tratamiento. No permite atribuir causalidad al marcador ni formular recomendaciones individuales.

## Procedencia
- [Stupp 2005, diseño](https://www.nejm.org/doi/abs/10.1056/NEJMoa043330)
- [Hegi 2005, MGMT](https://doi.org/{h['doi']}) y la ficha local EpiGenome/datos/FUENTES.md
- [Perry 2017, resumen](https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/) y [métodos](https://doi.org/{p['doi']})
- Reproducir desde la raíz con python EpiGenome/comparar_mgmt.py. El archivo perry_2017.json contiene la transcripción de comprobación.
"""

if __name__=="__main__":print(informe())
