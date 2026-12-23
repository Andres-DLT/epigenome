from pathlib import Path
import sys,csv,json,io,hashlib
from collections import Counter
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'EpiGenome/fase11'))
from motor11 import corpus,ask,plan,base,rank,etiquetas
def output(p,text):
 f=root/'Informes'/p
 if not f.exists():
  with f.open('xb') as h:h.write(text.encode())
 if f.read_bytes()!=text.encode():raise ValueError('Conservar salida existente')
raw,meta,*_=corpus()
original=json.loads((root/'EpiGenome/catalogo10/catalogo.json').read_bytes())
assert list(raw.values())[:500]==original
assert len(raw)==len(meta)==1000 and len({r['doi'] for r in raw.values() if r['doi']})==995
pairs=sorted([(i,m['a']) for i,m in meta.items()],key=lambda pair:int(pair[0]))
assert hashlib.sha256(json.dumps(pairs,separators=(',',':')).encode()).hexdigest()=='253c323e144935914999d4be2a29572a61c7cb8236a16022819de5899985ba7e'
dual=lambda m,k: {'C','A'}<=set(m[k])
subset=[m for m in meta.values() if dual(m,'a')]
assert len(subset)==329 and sum(dual(r,'b') for r in meta.values())==388
assert sum(dual(meta[x['pmid']],'a') for x in original)==164
def query(q,prior=None):
 r=ask(dict(q=q,models=['bm25','coseno','local'],prior=prior or [],consent=False))
 assert r['total']==len(set(r['ids']))
 for s in r['sources']:
  assert s['id'] in r['ids'] and s['text'].strip('…') in ' '.join(raw[s['id']]['abstract'].split())
 assert all(v['id'] in r['ids'] for v in r['results'])
 return r
for q in ['cg10406295','cg17816908','cg02388150','cg00000000']:
 assert not query(q)['total']
assert query('colon',['SFRP1, cáncer y envejecimiento'])['total']==3
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(['PMID','Corte','Revisión en fuente','Indicios','Contextos','Sondas en resumen','Lectura humana','Fuente'])
for m in subset:
 i=m['id']
 w.writerow([i,'F10' if i in {x['pmid'] for x in original} else 'F11','Sí' if 'Review' in raw[i]['pubType'] else 'Sin marca Review',' | '.join(m['d']),' | '.join(m['s']),' | '.join(m['cpg']),'Pendiente',raw[i]['url']])
output('EpiGenome-Cribado11.csv','\ufeff'+buf.getvalue())
md="""# EpiGenome · Informe exploratorio F11

Corte del 22 de diciembre de 2026. Se aplica un cribado automático a los 164 títulos sobre cáncer y edad de la fase anterior y a 165 incorporados. El registro de revisión humana se deja pendiente. La búsqueda en títulos y resúmenes eleva la cifra a 388. Se encontraron 155 menciones de SFRP1 y 24 de TMEFF2 en el total, contando una vez por documento. El uso de siglas y familias de genes puede generar falsas coincidencias.

## Una pista para investigar en colon

Hay cinco registros que mencionan SFRP1, cáncer y edad. Al limitar a colon y recto quedan tres. [Galamb y colaboradores, tablas 2 y 3](https://www.wjgnet.com/1007-9327/full/v22/i47/10325.htm) estudiaron un conjunto de 123 muestras de colon, con 64 carcinomas, 42 adenomas y 17 tejidos normales. La sonda cg02388150 de SFRP1 figura en las dos tablas.

| Comparación de grupos | Δβ publicado | p publicada |
|---|---:|---:|
| Carcinoma frente a normal | +0,10 | 0,00333 |
| Adenoma frente a normal | +0,15 | 0,00000012 |

Es una extracción de las tablas publicadas. Las dos comparaciones usan el mismo grupo normal. No asumir dos réplicas ni deducir una progresión temporal. El hecho de formar parte de un reloj no demuestra un efecto independiente de edad. El estudio no reproduce las sondas de sangre cg10406295 o cg17816908. El identificador cg02388150 no aparecía en los títulos o resúmenes del catálogo. Por eso la nota de texto completo se presenta aparte. La sonda está fuera del panel anterior de 23 y debe evaluarse en una cohorte independiente antes de decidir si se incorpora.

[PMID 20131317](https://pubmed.ncbi.nlm.nih.gov/20131317/) describe un estudio de 94 carcinomas y mucosa de aspecto normal del mismo paciente. Informa una correlación entre edad y metilación de SFRP1 en ese contexto. Revisar la localización proximal o distal y distinguir mucosa adyacente de donantes sanos. La [revisión PMID 35307512](https://pubmed.ncbi.nlm.nih.gov/35307512/) es útil para localizar referencias, pero no aporta una réplica independiente.

## Cinco hipótesis para contrastar

Los recuentos son candidatos de lectura. El primer artículo de cada método se muestra para auditar cómo se prioriza el trabajo. Los motores no evalúan por sí mismos la calidad clínica.

"""
tasks=[
('SFRP1 cáncer y envejecimiento en colon','La diferencia de metilación en cg02388150 podría mantenerse al ajustar por edad y localización anatómica. Buscar datos agregados por grupos de edad y comparar con una cohorte de donantes sanos.'),
('Cáncer de mama y envejecimiento','La relación con la edad estimada podría variar según se use mama sana, tejido adyacente o tumor. Contrastar por tipo de tejido y subtipo tumoral con el mismo reloj.'),
('TMEFF2 y cáncer de próstata','La asociación con TMEFF2 podría variar por región del promotor. Exigir identificación de CpG, tejido y controles emparejados por edad.'),
('Alzheimer y edad','La asociación con señales epigenéticas de edad podría variar entre sangre y cerebro. Contrastar en cohortes con ajuste por composición celular.'),
('Diabetes y edad','Las asociaciones entre diabetes y marcadores de edad podrían atenuarse al ajustar por adiposidad. Solicitar modelos comparables con y sin ese ajuste.')]
for n,(q,h) in enumerate(tasks,1):
 r=query(q)
 refs=[f"[{v['name']} · {v['id']}]({raw[v['id']]['url']})" for v in r['results'][:2]]
 md+=f"### {n}. {q}\n\n{h}\n\n{r['total']} candidatos. "+' · '.join(refs)+'\n\n'
md+="""## Reproducibilidad

Ejecutar Edicion/.venv/Scripts/python.exe Edicion/informe11.py. Los recuentos y los enlaces de prioridad se recalculan. El comentario de texto completo se transcribió por separado. Los modelos BM25 y TF-IDF ordenan documentos, no son modelos de lenguaje. Qwen se probó en la X1 como tercer selector. No se midió exactitud mediante una revisión clínica ciega. Documentar posteriormente diseño, población, covariables, tamaño del efecto, intervalo y solapamiento antes de combinar resultados.
"""
assert [sum(g in r['g'] for r in meta.values()) for g in ['SFRP1','TMEFF2']]==[155,24]
panel=list(csv.DictReader((root/'Informes/EpiGenome-Sondas.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
assert len(panel)==23 and not any(r['sonda']=='cg02388150' for r in panel)
output('EpiGenome-Investigacion11.md',md)
print('F11 OK · 329 títulos, cinco hipótesis, controles de coincidencia y trazabilidad de pasajes')
