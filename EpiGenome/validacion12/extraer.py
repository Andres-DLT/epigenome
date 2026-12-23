import sys,hashlib,io,openpyxl,json,re
from pathlib import Path
b=sys.stdin.buffer.read()
ids=set(re.findall('cg[0-9]{8}',Path("Informes/EpiGenome-CpG.sondas.csv").read_text()))
ids.add('cg02388150')
wb=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
out=dict(hash=hashlib.sha256(b).hexdigest(),sheets=[])
for s in wb:
 rows=[];head=[];n=0
 for j,r in enumerate(s.values):
  if j<3:head.append(r)
  if ids.intersection(r):rows.append(r)
  n+=1
 out['sheets'].append(dict(name=s.title,head=head,count=n,hits=rows))
 print(s.title,n,len(rows),str(head[0])[:110],str(rows[:1])[:160])
with Path('EpiGenome/validacion12/tejidos.json').open('x',encoding='utf8') as dest:json.dump(out,dest,default=str)
