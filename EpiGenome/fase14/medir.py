"""Ensayo secuencial con registros reanudables. No solicita servicios externos."""
import sys,json,time,hashlib,sqlite3
from pathlib import Path
import motor14 as m
root=Path(__file__).resolve().parents[2]
cases=['SFRP1 cáncer edad colon','TMEFF2 próstata','MGMT glioblastoma','BRCA1 cáncer de mama']
path=root/'Experimentos'/'comparacion14'
path.mkdir(exist_ok=True)
models=['qwen2.5:1.5b','granite3.3:2b','qwen2.5:7b','granite3.3:8b']
def run(n):
 ps=m.providers.registry()
 name=models[n]
 key=next(k for k,v in ps.items() if k.startswith('ollama-') and v['model']==name and m.providers.endpoint(v)[1])
 for j,q in enumerate(cases):
  file=path/f'{n}-{j}.json'
  if file.exists():
   prior=json.loads(file.read_bytes())
   assert prior['key']==key and prior['question']==q
   continue
  if not m.base.allowed():raise RuntimeError('Pausa por telemetría')
  r=m.ask(dict(q=q,models=['bm25',key],consent=False,prior=[]))
  a=r['results'][1]
  if a.get('error') not in (None,'Abstención'):raise RuntimeError(a['error'])
  ids,terms,_=m.plan(q)
  opts=[m.passage(i,terms) for i in m.rank(ids,terms,'bm25')[:6]]
  assert a['id']==None or a['id'] in {s['id'] for s in opts}
  assert r['total']==len(ids)
  h=hashlib.sha256(json.dumps(opts,sort_keys=True).encode()).hexdigest()
  record=dict(key=key,model=name,question=q,passages=h,pool=[s['id'] for s in opts],total=r['total'],bm25=r['results'][0]['id'],selected=a['id'],ms=a['ms'])
  with file.open('x',encoding='utf8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
  print(name,q,r['total'],a['id'],a['ms'],flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:run(int(arg))

