from clasificar import *
import os,io,csv
base=here/'original.html'
expected='6ea792516e8e9509d94488803a06387c820f132d685efe390473dbda78b1e862'
target=root/'Compilacion-X1/EpiGenome.html'
stage=here/'EpiGenome.html'
def sha(b):return hashlib.sha256(b).hexdigest()
def original():
 p=base if base.exists() else target
 raw=p.read_bytes()
 if sha(raw)!=expected:raise ValueError('Base distinta')
 if not base.exists():
  with base.open('xb') as f:f.write(raw)
 return raw.decode()
def build(db):
 ml=Centroids(db)
 scores=evaluate(db,ml)
 origins={'X1':'Biblioteca inicial','F8':'Fase 8'}
 rows=[]
 for i,t,d in db.execute('select uid,title,fecha from paper order by uid'):
  t=clean(t)
  src=[s for s, in db.execute('select src from source where uid=? order by src',(i,))]
  origin=' + '.join(dict.fromkeys(origins.get(s,'Europe PMC') for s in src))
  rows.append(dict(id=i,t=t,d=d,m=marks(t),ai=ml.predict(t),origin=origin))
 def priority(r):
  a,b='C' in r['m'],'A' in r['m']
  return (a+b,r['d'],r['id'])
 rows.sort(key=priority,reverse=True)
 vec=[ml.project(feat(r['t'])) for r in rows]
 for n,r in enumerate(rows):
  sim=[]
  for m,v in enumerate(vec):
   if m==n:continue
   score=sum(b*v.get(w,0) for w,b in vec[n].items())
   if score>=.15:sim.append((score,rows[m]['id']))
  r['related']=[i for _,i in sorted(sim,reverse=True)[:5]]
 third=[t for t in scores if t[0]==3]
 ok=sum(y==p for _,_,y,p,_ in third)
 baseline=sum(y==l for _,_,y,_,l in third)
 cnt=Counter(r['ai'] for r in rows)
 note=f'Clasificador local de centroides TF-IDF con {sum(ml.counts.values())} títulos históricos. En 19 títulos seleccionados, el modelo coincidió con la lectura del asistente en {ok} y las reglas literales en {baseline}. Sin validación humana independiente. Se priorizan las menciones de cáncer y edad, sin descartar estudios según la IA. El modelo se abstuvo en {cnt["?"]} títulos del índice.'
 data=dict(rows=rows,labels=labels,day=day,note=note)
 raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
 ui=(here/'panel.html').read_text(encoding='utf8').replace('__DATOS__',raw)
 marker='<main class="wrap">'
 page=original()
 if page.count(marker)!=1 or 'id="epi9"' in page:raise ValueError('Plantilla')
 page=page.replace(marker,marker+ui,1)
 dual=sum('C' in r['m'] and 'A' in r['m'] for r in rows)
 summary=f'''# EpiGenome · Biblioteca multidisciplinaria · {day}

{len(rows)} registros por fuente e identificador. {dual} títulos con términos de cáncer y edad. Es una muestra de literatura, sin estimar prevalencia. Los posibles duplicados entre prepublicación y revista requieren revisión. Las etiquetas de título se superponen.

{note}

Qwen local quedó fuera de la selección operativa tras concordancias de 7/21 y 7/19 en dos muestras distintas. La tercera muestra tiene composición diferente. Ver los identificadores, desacuerdos y protocolos en EpiGenome/multi9. La clasificación no determina especie, tipo de tejido ni calidad de evidencia.

## Áreas · coincidencias por palabras del título

'''
 for k in 'CANME':
  summary+=f'- {labels[k]} · {sum(k in r["m"] for r in rows)}\n'
 summary+='\n## Cruce prioritario · lectura pendiente\n\n'
 for r in rows:
  if 'A' in r['m'] and 'C' in r['m']:
   title=''.join(c if c.isalnum() or c in ' -.,()' else ' ' for c in r['t'])
   summary+='- '+r['id']+' · '+title+'\n'
 print('Biblioteca',len(rows),dual,cnt,flush=True)
 return page.encode(),summary,scores
if __name__=='__main__':
 page,summary,scores=build(dbopen())
 for p,content in [(stage,page),(here/'informe.md',summary.encode())]:
  if p.exists() and p.read_bytes()!=content:raise ValueError('Revisar versión previa '+p.name)
  if not p.exists():
   with p.open('xb') as f:f.write(content)
 buf=io.StringIO()
 cw=csv.writer(buf,delimiter=';')
 cw.writerow(['pase','uid','lectura_asistente','modelo','literal'])
 cw.writerows(scores)
 with (root/'Informes/EpiGenome-Contraste9.csv').open('x',encoding='utf-8-sig',newline='') as f:f.write(buf.getvalue())
 print('SHA256',sha(page))
