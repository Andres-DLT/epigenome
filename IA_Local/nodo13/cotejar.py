"""Compara un archivo real recibido con la referencia, sin atribuir identidad."""
from pathlib import Path
import json,sys,hashlib
import nodo
p=Path(sys.argv[1])
nodo.check(p.is_file() and p.stat().st_size<16384,'Tamaño inválido')
raw=p.read_bytes()
data=json.loads(raw)
nodo.validate(data)
ref=json.loads((nodo.here/'referencia-F13.json').read_bytes())
nodo.check(ref['role']=='referencia' and ref['input']==data['input'],'Otro lote')
same=ref['digest']==data['digest']
lines=['# Comparación declarada del escritorio y la X1','','Verificar origen con el operador. El archivo no acredita identidad física. Los tiempos de una única ejecución no demuestran una ventaja de rendimiento.','',('Misma huella de modelo.' if same else 'Distintos modelos. No atribuir diferencias de tiempo al hardware.'),'','| Pregunta | X1 PMID | Nodo PMID | X1 ms | Nodo ms |','|---|---|---|---:|---:|']
for item,x,y in zip(nodo.cases(),ref['results'],data['results']):
 lines.append('| '+' | '.join(map(str,[item['goal'],x['pmid'] or 'Abstención',y['pmid'] or 'Abstención',x['ms'],y['ms']]))+' |')
sig=hashlib.sha256(raw).hexdigest()
dest=nodo.here.parents[1]/'Informes'/('ComparacionGPU13-'+sig[:16]+'.md')
with dest.open('x',encoding='utf8') as out:out.write('\n'.join(lines)+'\n\nSHA-256 del archivo '+sig+'\n')
print(dest)
