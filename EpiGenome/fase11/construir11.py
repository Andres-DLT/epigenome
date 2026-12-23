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
old=(here.parent/'catalogo10/catalogo.json').read_bytes()
assert sha(old)=='ea142f7d2929d964ee9200b1e6e56280026d17f69d9d557ccf684de68e5601f1'
base=json.loads(old)
files=sorted((here/'cortes').glob('*.json'))
docs=[json.loads(f.read_bytes()) for f in files]
limits={'CORE':45,'CA':140,'GEN':70,'AGE':65,'CAN':60,'NEU':40,'MET':40,'AMB':40}
assert set(limits)=={x['group'] for x in docs}
rows=list(base)
ids={r['pmid'] for r in rows}
titles={token(r['title']) for r in rows}
dois={r['doi'] for r in rows if r['doi']}
bad=Counter();groups=Counter()
for k,cap in limits.items():
 for snap in docs:
  if snap['group']!=k:continue
  for x in snap['rows']:
   if x['pmid'] in ids:bad['PMID previo o repetido']+=1;continue
   r=clean(x,k)
   if isinstance(r,str):bad[r]+=1;continue
   title=token(r['title'])
   if title in titles or r['doi'] in dois:bad['Título o DOI repetido']+=1;continue
   if groups[k]>=cap:bad['Fuera del cupo']+=1;continue
   rows.append(r);groups[k]+=1;ids.add(r['pmid']);titles.add(title)
   if r['doi']:dois.add(r['doi'])
print('Cupos',groups,len(rows))
assert len(rows)==len(ids)==len(titles)==1000 and rows[:500]==base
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
 fields=[r['pmid'],r['firstPublicationDate'],r['journal'],r['title'],r['doi'],'F10' if i<500 else 'F11',' '.join(etiquetas(r['title'])),r['url']]
 w.writerow(["'"+v if v.startswith(('=','+','-','@')) else v for v in fields])
fixed(root/'Informes/EpiGenome-Catalogo11.csv','\ufeff'+buf.getvalue())
print(meta['inputRows'],meta['uniqueInputs'],len(dois),sum('Review' in r['pubType'] for r in rows),digest)
for f in ('title','abstract'):
 print(f,sum({'A','C'}<=set(etiquetas(r['title']+' '+r[f])) for r in rows))

