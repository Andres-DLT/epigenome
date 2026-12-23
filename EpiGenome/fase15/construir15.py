"""Catálogo reproducible sin red. La fase anterior permanece intacta."""
import sys,csv,io,json,hashlib,datetime
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'EpiGenome/catalogo10'))
from construir import clean,token,sha,fixed,serial,GROUPS
sys.path.insert(0,str(here.parent/'motor10'))
from temas import etiquetas
old=(here.parent/'fase13/catalogo.json').read_bytes()
assert sha(old)=='af5d55fa7690138b995f4e6cf8659e75a172fa6c4e436fee139c32bfd833a084'
base=json.loads(old)
files=sorted((here/'cortes').glob('*.json'))
docs=[json.loads(f.read_bytes()) for f in files]
limits={'CA':2200,'AGE':1600,'OTHER':1200}
assert set(limits)=={x['group'] for x in docs}
rows=list(base)
ids={r['pmid'] for r in rows}
titles={token(r['title']) for r in rows}
dois={r['doi'] for r in rows if r['doi']}
bad=Counter();groups=Counter();reserve=[]
for k,cap in limits.items():
 for snap in docs:
  if snap['group']!=k:continue
  for x in snap['rows']:
   if x['pmid'] in ids:bad['PMID previo o repetido']+=1;continue
   r=clean(x,k)
   if isinstance(r,str):bad[r]+=1;continue
   title=token(r['title'])
   if title in titles or r['doi'] in dois:bad['Título o DOI repetido']+=1;continue
   if groups[k]>=cap:reserve.append((k,r,title));continue
   rows.append(r);groups[k]+=1;ids.add(r['pmid']);titles.add(title)
   if r['doi']:dois.add(r['doi'])
for k,r,title in reserve:
 if len(rows)>=10000 or title in titles or r['pmid'] in ids or r['doi'] in dois:bad['Reserva no utilizada']+=1;continue
 rows.append(r);groups[k]+=1;ids.add(r['pmid']);titles.add(title)
 if r['doi']:dois.add(r['doi'])
print('Cupos',groups,len(rows))
assert len(rows)==len(ids)==len(titles)==10000 and rows[:5000]==base
assert len(dois)==sum(bool(r['doi']) for r in rows)
assert all(r['abstract'] and r['url'].endswith('/'+r['pmid']+'/') for r in rows)
data=serial(rows)
fixed(here/'catalogo.json',data)
digest=sha(data.encode())
fixed(here/'corte.sha256',digest+'\n')
meta=dict(inputRows=sum(len(d['rows']) for d in docs),uniqueInputs=len({r['pmid'] for d in docs for r in d['rows']}),added=groups,skipped=bad,prior=sha(old),hash=digest,files={f.name:sha(f.read_bytes()) for f in files})
fixed(here/'manifest.json',serial(meta))
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(['PMID','Fecha','Revista','Título','DOI','Corte','Áreas del título','Fuente'])
for i,r in enumerate(rows):
 fields=[r['pmid'],r['firstPublicationDate'],r['journal'],r['title'],r['doi'],'F10' if i<500 else 'F11' if i<1000 else 'F12' if i<2000 else 'F13' if i<5000 else 'F15',' '.join(etiquetas(r['title'])),r['url']]
 w.writerow(["'"+v if v.startswith(('=','+','-','@')) else v for v in fields])
fixed(root/'Informes/EpiGenome-Catalogo15.csv','\ufeff'+buf.getvalue())
print(meta['inputRows'],meta['uniqueInputs'],len(dois),sum('Review' in r['pubType'] for r in rows),digest)
for f in ('title','abstract'):
 print(f,sum({'A','C'}<=set(etiquetas(r['title']+' '+r[f])) for r in rows))
pairs=[[r['pmid'],etiquetas(r['title'])] for r in sorted(rows,key=lambda r:int(r['pmid']))]
print('Mac',sha(json.dumps(pairs,separators=(',',':'),ensure_ascii=False).encode()),sum(not t for i,t in pairs))
