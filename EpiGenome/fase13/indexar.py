"""Índice de coapariciones. Los enlaces de similitud usan hasta 48 términos por documento."""
import motor13 as m
from collections import defaultdict,Counter
import hashlib,json,math,csv,io
from pathlib import Path
raw,meta,stats,idf,_=m.corpus()
from temas import etiquetas
from descubrir10 import hits,genes,tissues,patterns
mech=patterns({'Metilación del ADN':r'dna methylation|cpg methylation|promoter methylation|hypermethylat\w+|hypomethylat\w+','Desmetilación':r'demethylat\w+','Histonas':r'histones?','Cromatina':r'chromatin','ARN no codificante':r'micrornas?|mirnas?|lncrnas?|non[- ]coding rnas?','Relojes epigenéticos':r'(?:epigenetic|methylation|dnam) clocks?|phenoage|grimage|horvath clock','Senescencia':r'senescen\w+'})
byword=defaultdict(list);vectors={}
for i,r in raw.items():
 s=meta[i];t=r['title'];full=t+' '+r['abstract']
 s.update(gt=hits(genes,t),st=hits(tissues,t),mt=hits(mech,t),m=hits(mech,full),rev='Review' in r['pubType'])
 v=Counter({k:(1+math.log(n))*idf[k] for k,n in stats[i][1].items() if 3<idf[k]<7.75 and len(k)>2})
 selected=v.most_common(48);d=math.sqrt(sum(x*x for _,x in selected)) or 1
 vectors[i]=[(k,x/d) for k,x in selected]
 for k,x in vectors[i]:byword[k].append((i,x))
for i,v in vectors.items():
 scores=defaultdict(float)
 for k,x in v:
  for j,y in byword[k]:
   if i!=j:scores[j]+=x*y
 meta[i]['related']=[[j,round(x,3)] for j,x in Counter(scores).most_common(5) if x>=.095]
rows=sorted(meta.values(),key=lambda r:({'A','C'}<=set(r['a']),{'A','C'}<=set(r['b']),r['y'],r['id']),reverse=True)
assert len(rows)==5000 and all(j in raw and j!=v['id'] for v in rows for j,_ in v['related'])
p=m.HERE/'indice.json'
b=json.dumps(dict(rows=rows,areas=m.AREAS,genes=list(genes),pendientes=None),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def fixed(path,data):
 if not path.exists():
  with path.open('xb') as f:f.write(data)
 assert path.read_bytes()==data
fixed(p,b)
print(len(rows),hashlib.sha256(b).hexdigest(),len(b),flush=True)
edges=defaultdict(list)
for r in rows:
 for g in r['g']:
  for kind,ls in [('Gen',r['g']),('Tema',[m.AREAS[k] for k in r['b']]),('Tejido',r['s']),('Mecanismo',r['m'])]:
   for other in ls:
    if kind!='Gen' or g<other:edges[g,kind,other].append(r['id'])
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(['Gen','Tipo','Coincidencia','PMID únicos','PMID'])
for k,ids in sorted(edges.items()):
 assert len(ids)==len(set(ids))
 w.writerow([*k,len(ids),' '.join(ids)])
fixed(m.HERE.parents[1]/'Informes/EpiGenome-Mapa13.csv',('\ufeff'+buf.getvalue()).encode())
print('Enlaces',len(edges),'genes',len(set(g for r in rows for g in r['g'])),'con gen',sum(bool(r['g']) for r in rows))
for q in ['SFRP1','TMEFF2','SFRP1 cáncer y envejecimiento','SFRP1 cáncer y envejecimiento colon','cg02388150','cg10406295']:
 ids=m.plan(q)[0];print(q,len(ids),ids[:7])

