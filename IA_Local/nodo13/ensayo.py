from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,zipfile,hashlib
import nodo
root=nodo.here.parents[1]
ref=json.loads((nodo.here/'referencia-F13.json').read_bytes())
def reject(f):
 try:f()
 except (ValueError,TypeError):return
 raise AssertionError('Prueba de rechazo')
reject(lambda:nodo.validate(ref))
# Datos sintéticos solo en memoria. No se exporta el informe simulado.
def fake(path,body=None):
 model={'name':'prueba:1','digest':'1'*64,'size_vram':2000000000}
 if path in ('tags','ps'):return {'models':[model]}
 assert path=='chat' and body['stream']==False
 return {'message':{'content':'1'}}
card=dict(name='NVIDIA GeForce RTX 5090',driver='000.00',temp=44,mib=32000)
with patch.object(nodo,'card',return_value=card),patch.object(nodo,'api',side_effect=fake),patch.object(nodo.time,'monotonic',side_effect=range(8)):
 sample=nodo.run('prueba:1')
 assert nodo.validate(sample)
 for k,v in [('vram',0),('pmid','0000'),('before',dict(card,temp=90)),('after',dict(card,name='GPU desconocida')),('ms',float('nan'))]:
  other=deepcopy(sample);other['results'][1][k]=v;reject(lambda:nodo.validate(other))
for k,v in [('role','referencia'),('input',''),('results',[]),('model','test-cloud')]:
 other=deepcopy(sample);other[k]=v;reject(lambda:nodo.validate(other))
print('10 controles de rechazo · simulación local en memoria')
kit=root/'Informes/Nodo-RTX5090-F13.zip'
names=['nodo.py','titulos.json','INICIO.md']
if not kit.exists():
 with zipfile.ZipFile(kit,'x',zipfile.ZIP_DEFLATED) as z:
  for p in names:z.write(nodo.here/p,p)
with zipfile.ZipFile(kit) as z:
 assert z.testzip() is None and z.namelist()==names
 for p in names:assert z.read(p)==(nodo.here/p).read_bytes()
sig=hashlib.sha256(kit.read_bytes()).hexdigest()
p=kit.with_suffix('.zip.sha256')
if not p.exists():
 with p.open('x',encoding='ascii') as out:out.write(sig+'  '+kit.name+'\n')
assert p.read_text().split()[0]==sig
print(sig)
