"""Comparación local sin perfiles externos ni credenciales."""
import json,time,hashlib
from pathlib import Path
import motor12 as m
from temas import etiquetas
root=Path(__file__).resolve().parents[2]
raw,meta,*_=m.corpus()
labels=[[i,etiquetas(raw[i]['title'])] for i in sorted(raw,key=int)]
print('F12',hashlib.sha256(json.dumps(labels,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),sum(not x for i,x in labels),flush=True)
for s in ['SFRP1 cáncer y envejecimiento','SFRP1 cáncer edad colon','cg10406295','cg02388150','TMEFF2 cáncer envejecimiento','cáncer de mama y edad']:
 ids=m.plan(s)[0];print(s,len(ids),ids[:12],flush=True)
models=m.providers.registry()
names=['qwen2.5:1.5b','granite3.3:2b']
keys=[next(k for k,v in models.items() if k.startswith('ollama-') and v['model']==n and m.providers.endpoint(v)[1]) for n in names]
records=[]
for q in ['SFRP1 cáncer y envejecimiento','TMEFF2 próstata','cáncer de mama y edad','diabetes edad']:
 t=time.monotonic()
 r=m.ask(dict(q=q,models=['bm25']+keys,consent=False,prior=[]))
 rec=dict(q=q,n=r['total'],results=r['results'],seconds=round(time.monotonic()-t,2))
 print(rec,flush=True)
 assert all(s['id'] in r['ids'] and s['id'] in raw for s in r['sources'])
 assert all(not a['id'] or a['id'] in {s['id'] for s in r['sources']} for a in rec['results'])
 records.append(rec)
assert all(any(r['results'][i]['id'] for r in records) for i in (1,2))
with (root/'Informes'/'EpiGenome-Comparacion12.json').open('x',encoding='utf8') as out:json.dump(records,out,ensure_ascii=False,indent=2)
