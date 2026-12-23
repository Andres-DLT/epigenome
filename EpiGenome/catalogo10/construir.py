"""Construcción sin red del corte F10. No cambia el índice de fase 9."""
from pathlib import Path
import csv, datetime as dt, hashlib, html, io, json, re, unicodedata
from collections import Counter, defaultdict
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Informes'
ASOF=dt.date(2026,12,21)
GROUPS={'F9':'Colección de la fase 9','CA':'Cáncer y edad','GEN':'SFRP1 o TMEFF2','CAN':'Cáncer','AGE':'Envejecimiento','NEU':'Neurociencias','MET':'Metabolismo','AMB':'Ambiente'}
LIMITS={'F9':123,'CA':147,'GEN':56,'CAN':40,'AGE':40,'NEU':32,'MET':32,'AMB':32}
TAG=re.compile(r'</?(?:[bi]|sup|sub|em|u|strong|h\d|div|p|span|br)\s*/?>',re.I)
BAD=re.compile(r'\b(retract(?:ion|ed)?|expression[ -]of[ -]concern|withdrawn|withdrawal|editorial|correction|erratum|letter|case reports?)\b',re.I)
def check(valid,msg):
 if not valid:raise ValueError(msg)
def string(x):
 s=html.unescape(str(x or ''))
 s=TAG.sub(lambda m:' ' if re.match(r'</?(?:h\d|div|p|br)',m[0],re.I) else '',s)
 return ' '.join(unicodedata.normalize('NFC',s).split())
def token(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if c.isalnum())
def sha(data):return hashlib.sha256(data).hexdigest()
def serial(o):return json.dumps(o,ensure_ascii=False,indent=1,sort_keys=True,allow_nan=False)+'\n'
def fixed(path,text):
 data=text.encode()
 if path.exists():check(path.read_bytes()==data,'Ya existe una versión diferente de '+path.name)
 else:
  with path.open('xb') as f:f.write(data)
def clean(r,group):
 i=r['pmid']
 if r['source']!='MED' or r['id']!=i or not re.fullmatch(r'\d{5,10}',i):return 'identificador'
 title=string(r['title']); ab=string(r['abstract']); journal=string(r['journal'])
 types=list(map(string,r['types']))
 if BAD.search(' '.join(types)) or BAD.match(title):return 'alerta o tipo excluido'
 if 'Journal Article' not in types:return 'tipo de documento'
 if len(ab)<120 or len(title)<10 or not journal:return 'metadatos insuficientes'
 if not re.search(r'epigen|methyl|chromatin',title+' '+ab,re.I):return 'revisar tema'
 if not r['date'] or dt.date.fromisoformat(r['date'])>ASOF:return 'fecha posterior o ausente'
 doi=re.sub('^https?://(?:dx[.])?doi[.]org/','',string(r['doi']).casefold())
 if doi and not re.fullmatch(r'10\.\d{4,9}/[^\s<>]+',doi):return 'DOI no normalizable'
 return dict(pmid=i,title=title,abstract=ab,year=int(r['date'][:4]),journalYear=int(r['year']),doi=doi,source='Europe PMC · MED',group=group,journal=journal,
  pubType=types,firstPublicationDate=r['date'],publicationStatus=r['status'],language=r['language'],pmcid=r['pmcid'],url='https://pubmed.ncbi.nlm.nih.gov/'+i+'/',license=r['license'])
def build():
 old=json.loads((HERE/'previos.json').read_text(encoding='utf8'))
 inputs=[HERE/'previos.json',*sorted((HERE/'cortes').glob('*.json'))]
 hashes={p.relative_to(HERE).as_posix():sha(p.read_bytes()) for p in inputs}
 check(len(inputs)==16,'Revisar los 15 lotes de entrada')
 snaps=[json.loads(p.read_text(encoding='utf8')) for p in inputs[1:]]
 pending=[dict(x,reason='prepublicación PPR, fuera de MED') for x in old if not x['uid'].startswith('MED-')]
 f9={x['uid'][4:] for x in old if x['uid'].startswith('MED-')}
 check(f9=={r['pmid'] for s in snaps if s['group'].startswith('F9-') for r in s['rows']},'Consulta de los PMID originales incompleta')
 tables=defaultdict(list)
 byid=defaultdict(list)
 for s in snaps:
  g=s['group'].split('-')[0]
  for r in s['rows']:
   byid[r['id']].append(g)
   tables[g].append(r)
 result=[];uids=set();titles=set();dois=set();reasons={}
 for g,lim in LIMITS.items():
  count=0
  for raw in tables[g]:
   i=raw['pmid']
   if i in uids or i in reasons:continue
   row=clean(raw,g)
   if isinstance(row,str):reasons[i]=row;continue
   t=token(row['title']);doi=row['doi']
   if t in titles or doi and doi in dois:reasons[i]='título o DOI repetido';continue
   if count>=lim:continue
   row['matches']=sorted(set(byid[i]))
   result.append(row);uids.add(i);titles.add(t);count+=1
   if doi:dois.add(doi)
 check(len(result)==500,f'Cupos insuficientes {Counter(r["group"] for r in result)}')
 check(not (set(reasons)&uids),'Hay registros incluidos y excluidos a la vez')
 for x in old:
  if x['uid'].startswith('MED-') and x['uid'][4:] not in uids:pending.append(dict(x,reason=reasons[x['uid'][4:]]))
 check(len(old)==len(pending)+len(f9&uids),'Pérdida de registros originales')
 data=serial(result)
 fixed(HERE/'catalogo.json',data)
 fixed(HERE/'pendientes.json',serial(pending))
 count=Counter(r['group'] for r in result)
 meta={'asOf':ASOF.isoformat(),'size':len(result),'inputRows':sum(len(s['rows']) for s in snaps),'inputUnique':len(byid),'selectedByGroup':dict(count),'previousCount':len(old),'previousIncluded':len(uids&f9),'new':len(uids-f9),'pending':len(pending),'missingDoi':sum(not x['doi'] for x in result),'reviews':sum('Review' in r['pubType'] for r in result),'issueAfter2026':sum(x['journalYear']>2026 for x in result),'excluded':reasons,'outOfQuota':sorted(set(byid)-uids-set(reasons)),'catalogueSha256':sha(data.encode()),'files':hashes}
 fixed(HERE/'manifest.json',serial(meta))
 print({k:v for k,v in meta.items() if k not in ('files','outOfQuota')})
 csvfile=io.StringIO()
 writer=csv.writer(csvfile,delimiter=';')
 writer.writerow(['PMID','Primera publicación','Revista','Grupo de selección','Título','DOI','PubMed'])
 for r in result:
  fields=[r['pmid'],r['firstPublicationDate'],r['journal'],GROUPS[r['group']],r['title'],r['doi'],r['url']]
  writer.writerow(["'"+v if v.startswith(('=','+','-','@')) else v for v in fields])
 fixed(OUT/'EpiGenome-Catalogo10.csv','\ufeff'+csvfile.getvalue())
 report=f"""# EpiGenome · Catálogo F10

Corte bibliográfico del 21 de diciembre de 2026. Se conservaron {meta['previousIncluded']} registros de la fase 9 y se añadieron {meta['new']}. El total es de 500 PMID distintos con título, revista y resumen. {meta['missingDoi']} registros no tienen DOI en la fuente. La coincidencia de un artículo con una consulta no demuestra una asociación biomédica.

## Cómo se seleccionaron

Se consultó [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED&format=json&pageSize=1) con fuente MED y resultados core. Se recuperaron {meta['inputRows']} filas en 15 lotes y {meta['inputUnique']} identificadores diferentes antes del cribado. Las consultas adicionales abarcan desde 2000 hasta el cierre del corte y priorizan las fechas más recientes. Se revisaron los PMID de la colección previa por identificador. El estado editorial, la fecha y los tipos son los del índice en el momento de la descarga.

| Vía de selección | PMID incluidos |
|---|---:|
"""+''.join(f'| {v} | {count[k]} |\n' for k,v in GROUPS.items())+f"""
Los cupos son decisiones de muestreo para el prototipo. Cada PMID ocupa una sola vía de selección, en el orden de esta tabla. Algunos aparecen en varias consultas. Un resultado recuperado con palabras relativas a cáncer y edad puede tratar de senescencia celular o de métodos. Se necesita revisar el texto y las cohortes antes de interpretar las coincidencias.

## Límites de la evidencia

- Los 127 originales permanecen en el índice de origen. Los {len(pending)} que no pasan al catálogo se documentan en pendientes.json con el motivo. Incluyen las cuatro prepublicaciones PPR y dos referencias fechadas el 1 de enero de 2027 por la fuente.
- Se excluyen avisos de preocupación, publicaciones marcadas como retractadas, correcciones, cartas, editoriales y casos clínicos según los campos consultados. Esto no garantiza detectar todas las correcciones o retractaciones de la literatura. Los {meta['reviews']} registros etiquetados Review no equivalen a nuevas cohortes.
- La unidad es el PMID. También se excluyen coincidencias de título normalizado o DOI no vacío. Dos trabajos diferentes pueden reutilizar pacientes, muestras o conjuntos de datos. No se filtró por especie ni se infirió la especie automáticamente.
- Se usa el año de primera publicación para evitar confundirlo con el año de fascículo. {meta['issueAfter2026']} publicaciones corresponden a fascículos posteriores a 2026 con fecha previa o igual al corte.
- Los resúmenes se conservan en el laboratorio para análisis bibliográfico local. El CSV no incluye resúmenes. Mantener las licencias originales. No se descargaron conjuntos con datos individuales.

## Reproducción

El directorio EpiGenome/catalogo10 contiene consultas, respuestas reducidas a campos bibliográficos, huellas de las respuestas originales y cortes locales. manifest.json registra el control de archivos, exclusiones y PMID fuera de cupo. Desde LABORATORIO ejecutar Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/construir.py y Edicion/.venv/Scripts/python.exe EpiGenome/catalogo10/probar.py. El proceso acepta archivos idénticos y se detiene ante diferencias. Para repetir la consulta de red en otra fecha utilizar otra copia de los scripts con previos.json y node EpiGenome/catalogo10/descargar.mjs en esa nueva copia. Los índices externos pueden cambiar.

SHA-256 del catálogo local `{meta['catalogueSha256']}`.
"""
 fixed(OUT/'EpiGenome-Catalogo10.md',report)
if __name__=='__main__':build()

