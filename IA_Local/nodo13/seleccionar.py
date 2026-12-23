from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
src=here.parents[1]/'EpiGenome/fase13/indice.json'
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='bf9b04539d23418ef61fd747fb5795f4c63467369da8c335c66be08e1fc31277'
data=json.loads(b)['rows']
cases=[]
for g,tissue,goal in [('SFRP1','Colon y recto','SFRP1 methylation and age in colorectal cancer'),('TMEFF2','Próstata','TMEFF2 methylation in prostate cancer'),('MGMT','Cerebro','MGMT methylation in glioblastoma'),('BRCA1','Mama','BRCA1 methylation in breast cancer')]:
 eligible=[r for r in data if g in r['g'] and tissue in r['s'] and 'C' in r['b']]
 eligible.sort(key=lambda r:(g not in r['gt'],r['rev'],'A' not in r['b']))
 assert eligible
 cases.append(dict(goal=goal,choices=[[r['id'],r['t']] for r in eligible[:6]]))
dest=here/'titulos.json'
out=json.dumps(cases,ensure_ascii=False,indent=1).encode()
if not dest.exists():
 with dest.open('xb') as f:f.write(out)
assert dest.read_bytes()==out
print(hashlib.sha256(out).hexdigest(),[len(r['choices']) for r in cases])
