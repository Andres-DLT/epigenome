from pathlib import Path
import json,statistics
root=Path(__file__).resolve().parents[2]
samples=root/'Experimentos/comparacion14'
models=['qwen2.5:1.5b','granite3.3:2b','qwen2.5:7b','granite3.3:8b']
d=[[json.loads((samples/f'{i}-{j}.json').read_bytes()) for j in range(4)] for i in range(4)]
lines=['# EpiGenome · Ensayo local de selección de pasajes','',
'Cuatro consultas con un máximo de seis extractos por consulta. BM25 realiza la preselección. Los cuatro modelos de Ollama reciben las mismas opciones y pueden abstenerse. Se cotejaron las huellas de los extractos y se exigió que cada PMID procediera del conjunto ofrecido.','',
'| Modelo | Selecciones | Mediana de segundos por consulta |','|---|---:|---:|']
for name,series in zip(models,d):
 assert all(x['model']==name and x['ms']>0 and (x['selected'] is None or x['selected'] in x['pool']) for x in series)
 lines.append(f"| {name} | {sum(x['selected']!=None for x in series)} de 4 | {statistics.median(x['ms'] for x in series)/1000:.2f} |")
lines+=['','| Consulta | BM25 | Qwen 1,5B | Granite 2B | Qwen 7B | Granite 8B |','|---|---|---|---|---|---|']
for row in zip(*d):
 assert len({(x['question'],x['passages'],tuple(x['pool']),x['total'],x['bm25']) for x in row})==1
 lines.append('| '+' | '.join([row[0]['question'],row[0]['bm25']]+[x['selected'] or 'Abstención' for x in row])+' |')
lines+=['','Los valores son PMID. Una coincidencia entre modelos no equivale a evidencia independiente. La prueba verifica selección y tiempos de respuesta, sin evaluación clínica ni medición de exactitud. Los tiempos incluyen la posible carga inicial del modelo y no permiten inferir rendimiento sostenido. No se usó la RTX 5090.','',
'Se conserva la opción ligera por defecto para evitar que cada búsqueda active los modelos grandes. Las consultas de comparación son opcionales. Las claves locales de modelo y los conjuntos por pregunta quedan en Experimentos/comparacion14.']
out=root/'Informes/EpiGenome-Modelos14.md'
b=('\n'.join(lines)+'\n').encode()
if not out.exists():
 with out.open('xb') as f:f.write(b)
assert out.read_bytes()==b
print(*lines[6:10],sep='\n')
