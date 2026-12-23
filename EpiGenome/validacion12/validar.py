"""Evaluación de concordancia con agregados públicos. Sin inferencia individual."""
from pathlib import Path
import sys,json,csv,math,io,hashlib
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(here.parent/'catalogo10'))
from construir import fixed
out=root/'Informes'
def load(p):return json.loads(p.read_bytes())
def require(ok):
 if not ok:raise ValueError('Revisar fuente o versión del corte')
age=load(here/'age.json')
require(age['hash']=='0c27267703b923ebe815d68f4602aafb491376ff7b17df93e5da2d5d2790bca5')
gtex=load(here/'tejidos.json')
require(gtex['hash']=='b6fef4466f94668e5ba5c9186205adbf55d9a7d585013bb2e02b364a542e3c5b')
colon=load(here/'colon.json')
require(colon['sha256']=='f9edaa047bde06361fd069541817db2ecfa096f853b462efd092d4218a3451a6')
tab={x['title'].split()[1]:x['selected'] for x in colon['tables']}
require('methylated 1.06 0.87–1.29 0.51 1.06 0.87–1.29 0.55' in tab['4'])
require('methylated 1.13 0.89–1.43 0.29 1.13 0.89–1.44 0.29' in tab['4'])
require('unmethylated-no. (%) 27 (57.4) 36 (63.4)' in tab['3'] and 'methylated -no. (%) 20 (42.6) 15 (36.6)' in tab['3'])
panel=list(csv.DictReader((out/'EpiGenome-Sondas.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
ids={r['sonda']:r['gen'] for r in panel}
require(len(ids)==23 and 'cg02388150' not in ids)
ids['cg02388150']='SFRP1'
scot={r['cpg']:r for r in csv.DictReader(age['lines'],delimiter='\t')}
require(len(scot)==22 and set(scot)<=ids.keys())
for r in panel:
 if r['p_edad']:require(float(scot[r['sonda']]['cpg_p'])==float(r['p_edad']))
tissues=[r for s in gtex['sheets'] for r in s['hits']]
require(len(tissues)==13 and len({r[0] for r in tissues})==12)
ew=load(here.parent/'sondas-local/results.json')
if (here/'results.json').exists():
 complete=load(here/'results.json')
 require(complete['hash']==ew['hash'])
 require([r for r in complete['lines'] if not r.startswith('cg02388150')]==ew['lines'])
 print('Cotejo completo EWAS. Filas adicionales',sum(r.startswith('cg02388150') for r in complete['lines']))
 print([r[:140] for r in complete['lines'] if r.startswith('cg02388150')][:7])
require(ew['hash']=='af2e0e8516163a01e450cd86d70ad8a267bc1a1ddb941818498917d45c1ea588')
pairs={}
for line in ew['lines'][1:]:
 r=line.split('\t')
 require(r[0]==r[6] and r[0] in ids and (r[0],r[5]) not in pairs)
 pairs[r[0],r[5]]=r
coh=['28811542_age','23177740_Battram-T_age_ewas_catalog_re-analysis_of_geo_data__geo_accession_id_is_gse40279']
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(['Gen','CpG','Escocia coef','EE','IC95 inf','IC95 sup','p','p Bonferroni 24','Li coef M','Li p','GSE40279 coef beta','GSE40279 p','GTEx tejido y logFC','Concordancia Li y GSE40279'])
agree=[]
for i,g in ids.items():
 sc=['']*6
 if i in scot:
  b,e,p=[float(scot[i][x]) for x in ['cpg_beta','cpg_se','cpg_p']]
  require(e>0 and 0<p<=1)
  sc=[b,e,b-1.96*e,b+1.96*e,p,min(1,24*p)]
 tt=' | '.join(str(r[-1])+' '+str(round(r[1],6)) for r in tissues if i==r[0])
 cs=[pairs.get((i,c)) for c in coh]
 a='Fuera del panel inicial de EWAS Catalog' if i=='cg02388150' else 'Sin par evaluable'
 if all(cs):
  ok=float(cs[0][1])*float(cs[1][1])>0 and all(float(x[3])<0.05/24 for x in cs)
  a='Concordante en dos fuentes' if ok else 'Criterio no alcanzado'
  if ok:agree.append(i)
 w.writerow([g,i,*sc,*[x[k] if x else '' for x in cs for k in [1,3]],tt,a])
print('Concordantes',agree,'/ asociación Escocia con filtro de panel',sum(float(r['cpg_p'])<0.05/24 for r in scot.values()))
print('cg02388150',[(k[:90],x[1],x[3]) for (i,k),x in pairs.items() if i=='cg02388150'][:15])
require(agree==['cg17816908'])
def interval(x,n):
 z=1.95996398454;p=x/n;den=1+z*z/n
 m=(p+z*z/(2*n))/den;d=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return f'{100*p:.1f} % ({100*(m-d):.1f} a {100*(m+d):.1f} %)'.replace('.',',')
# Recuentos de las tablas de los artículos originales, extracción manual.
table='\n'.join(f'| {place} | {x}/{n} | {interval(x,n)} |' for place,x,n in [('Ontario',521,549),('Terranova',655,696),('Serie de 72 carcinomas',67,72)])
r=scot['cg02388150']
b=float(r['cpg_beta']);e=float(r['cpg_se']);p=float(r['cpg_p'])
require(3.6e-8<p<.05/24)
doc=f"""# EpiGenome · Verificación retrospectiva de 24 sondas

## ¿Qué se reproduce?

El panel original de 23 sondas se amplió con cg02388150. Se cotejaron 22 estimaciones sanguíneas de [Generation Scotland](https://doi.org/10.7488/ds/3792) y 13 filas relativas a 12 sondas en las tablas filtradas de [GTEx](https://pmc.ncbi.nlm.nih.gov/articles/PMC11308253/). Los datos repetidos de fases anteriores permiten comprobar cálculos, sin añadir participantes. Los huecos del CSV son valores desconocidos. El contraste de Li y GSE40279 se limita a las 23 sondas de la extracción original. Se mantiene un denominador conservador de 24 para el ajuste.

- **SFRP1 cg02388150**. En sangre escocesa el coeficiente lineal es {b:.4f} años por desviación estándar del valor M (IC 95 % aproximado de {b-1.96*e:.4f} a {b+1.96*e:.4f}, p = {p:.7f}, p × 24 = {24*p:.5f}). Supera el filtro retrospectivo del panel, pero queda lejos del [umbral epigenómico](https://pmc.ncbi.nlm.nih.gov/articles/PMC9976489/) de 3,6 × 10⁻⁸. El ajuste de 24 pruebas no corrige la selección previa de candidatos. [Galamb, tablas 2 y 3](https://www.wjgnet.com/1007-9327/full/v22/i47/10325.htm) informan diferencias de beta en colon para la misma posición. Las comparaciones de tejidos y desenlaces distintos no replican el efecto del cáncer ajustado por edad.
- **SFRP1 cg17816908**. Única de las 23 posiciones originales con signo concordante y p inferior a 0,05/24 en las dos listas de edad preseleccionadas del [catálogo EWAS](https://www.ewascatalog.org/download/). Se recupera el resultado de la fase 8 en [Li](https://pmc.ncbi.nlm.nih.gov/articles/PMC5557932/) y el reanálisis de [GSE40279](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE40279). Se conservan las escalas por separado. No se verificó solapamiento individual.
- **SFRP1 cg10406295**. Señal de edad en Escocia, sin par evaluable en las dos listas anteriores. Para **TMEFF2** tampoco se estableció replicación de una misma posición en estas dos listas. Una lista filtrada no permite descartar un efecto.

## Metilación del promotor de SFRP1 en carcinomas colorrectales

| Población | Tumores positivos | Proporción e IC 95 % de Wilson |
|---|---:|---:|
{table}

Los dos primeros recuentos se transcribieron de [Ontario y Terranova, tabla I](https://pmc.ncbi.nlm.nih.gov/articles/PMC3140140/) y el tercero de [otra serie publicada](https://pmc.ncbi.nlm.nih.gov/articles/PMC4087771/). Los intervalos se calcularon localmente. Los ensayos y los umbrales pueden diferir. Son proporciones en tumores seleccionados. No permiten estimar por sí solas especificidad, riesgo, efecto de edad o rendimiento de una CpG concreta.

## Resultado que limita la hipótesis

En la [tabla 4 del estudio de multiplicidad colorrectal](https://pmc.ncbi.nlm.nih.gov/articles/PMC2808250/), los OR ajustados para SFRP1 y TMEFF2 fueron 1,06 (IC 95 % 0,87 a 1,29) y 1,13 (0,89 a 1,44). Ambos intervalos incluyen 1. La tabla 3 presenta una inconsistencia en TMEFF2, 15 + 36 exceden los 41 casos solitarios. Se excluyó ese recuento del cálculo. En [vejiga](https://pubmed.ncbi.nlm.nih.gov/20975101/) el resultado urinario del panel de tres genes no es atribuible a TMEFF2 aislado.

## Decisión

Conservar las candidatas para investigación. Falta una cohorte independiente con la misma CpG, tejido, comparación, ajuste por edad y composición celular. Congelar el análisis antes de incorporar resultados. La revisión actual no establece causalidad ni validez diagnóstica, pronóstica o clínica. Ver EpiGenome-Validacion12.csv y ejecutar EpiGenome/validacion12/validar.py para reproducir los cálculos sobre tablas agregadas.
"""
fixed(out/'EpiGenome-Validacion12.csv','\ufeff'+buf.getvalue())
fixed(out/'EpiGenome-Validacion12.md',doc)
print(table)
