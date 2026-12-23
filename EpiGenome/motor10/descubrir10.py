"""Motor 10. Cruces bibliográficos y lectura extractiva. No infiere efectos clínicos."""
from pathlib import Path
import re,json,math,hashlib,sqlite3,unicodedata,time
from collections import Counter
from functools import lru_cache
from temas import etiquetas,marcas,AREAS
import modelos10 as providers
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CAT=HERE.parent/'catalogo10'/'catalogo.json'
def patterns(d):
 return {k:re.compile(r'\b(?:'+p+r')\b',re.I|re.ASCII) for k,p in d.items()}
genes=patterns({'SFRP1':r'sfrp[- ]?1|secreted frizzled[- ]related protein[- ]?1','TMEFF2':r'tmeff[- ]?2|tomoregulin[- ]?2','MGMT':'mgmt','BRCA1':'brca1','BRCA2':'brca2','CDKN2A':'cdkn2a','TP53':'tp53','APC':'apc','MLH1':'mlh1','RASSF1':'rassf1a?','DNMT1':'dnmt1','DNMT3A':'dnmt3a','DNMT3B':'dnmt3b','TET2':'tet2','ELOVL2':'elovl2','FHL2':'fhl2','AHRR':'ahrr','TXNIP':'txnip','APOE':'apoe','GSTP1':'gstp1','PTEN':'pten','KRAS':'kras'})
tissues=patterns({'Mama':'breast|mammary','Próstata':'prostate|prostatic','Vejiga':'bladder|urothelial','Páncreas':'pancrea\\w+|pdac','Colon y recto':'colon|colonic|colorectal|rectal','Riñón':'renal|kidney','Pulmón':'lung|nsclc','Cerebro':'brain|glioma\\w*|glioblastoma\\w*|cortex|hippocamp\\w+','Sangre':'blood|plasma|leukocyte\\w*|serum','Hígado':'liver|hepatic|hepatocellular','Ovario':'ovarian|ovary','Cabeza y cuello':'head and neck'})
descriptors=patterns({'Revisión':'systematic review|meta-analysis|review','Seguimiento':'longitudinal|prospective|follow-up','Cohorte':'cohorts?','Casos y controles':'case.control','Ensayo':'randomized|randomised','Modelo animal':'mice|mouse|rats?|murine|zebrafish','Células':'cell lines?|in vitro','Sin asociación':'no (?:significant )?association|not (?:significantly )?associated|did not (?:differ|correlate)','Ajuste por edad':'age.adjusted|adjust(?:ed|ing|ment) for (?:chronological )?age','Supervivencia':'survival|mortality'})
def hits(rx,s):return [k for k,v in rx.items() if v.search(s)]
def words(s):
 stop={'the','and','for','from','were','that','with','are','was','our','this','between','has','have','dna','methylation','epigenetic','can','into','which','its','not','may','study','cancer','age','aging','also','using','analysis','these','patients','associated','results','among','association','their','used','than'}
 return [w for w in re.findall(r'[a-z][a-z0-9]{2,}',s.lower()) if w not in stop and len(w)<40]
def normalize(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
def vec(r):
 f=Counter(words(r['title']+' '+r['title']+' '+r['abstract']))
 return {k:1+math.log(v) for k,v in f.items()}
def links(raw):
 # Índice invertido, similitud coseno. Las listas no dependen de un proveedor generativo.
 vectors=[vec(r) for r in raw]
 freq=Counter(k for v in vectors for k in v)
 postings={}
 for j,v in enumerate(vectors):
  tf={k:w*math.log((len(raw)+1)/(freq[k]+1)) for k,w in v.items() if 1<freq[k]<len(raw)*.65}
  den=math.sqrt(sum(x*x for x in tf.values())) or 1
  vectors[j]={k:x/den for k,x in tf.items()}
  for k,x in vectors[j].items():postings.setdefault(k,[]).append((j,x))
 for j,v in enumerate(vectors):
  sims=Counter()
  for k,x in v.items():
   for z,y in postings[k]:
    if z!=j:sims[z]+=x*y
  yield [[raw[z]['pmid'],round(score,3)] for z,score in sims.most_common(5) if score>=.095]
def view(r,related):
 title=r['title'];text=title+' '+r['abstract']
 g=hits(genes,text); t=hits(tissues,text)
 d=hits(descriptors,text+' '+' '.join(r.get('pubType') or []))
 cpg=sorted(set(re.findall(r'\bcg\d{8}\b',text.lower())))
 return {'id':r['pmid'],'t':title,'y':str(r['year']),'j':r.get('journal') or '', 'a':etiquetas(title),'b':etiquetas(text),'g':g,'s':t,'d':d,'cpg':cpg,'related':related,'abstract':bool(r['abstract'])}
@lru_cache(maxsize=1)
def index():
 data=CAT.read_bytes()
 if hashlib.sha256(data).hexdigest()!=(HERE/'corte.sha256').read_text().strip():raise ValueError('Corte no verificado')
 raw=json.loads(data)
 if len(raw)!=500 or len({r['pmid'] for r in raw})!=500 or any(not re.fullmatch(r'\d{5,10}',r['pmid']) or not r['title'] for r in raw):raise ValueError('Identificadores')
 rows=[view(r,l) for r,l in zip(raw,links(raw))]
 rows.sort(key=lambda r:(-int('A' in r['a'] and 'C' in r['a']),-int('A' in r['b'] and 'C' in r['b']),-int(r['y']),r['id']))
 return rows,{r['pmid']:r for r in raw}
def panel():
 rows,raw=index()
 pending=None
 path=ROOT/'Experimentos/multi9.sqlite'
 if path.exists():
  try:
   db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=1)
   try:pending=sum(1 for i, in db.execute("select uid from paper where uid like 'MED-%'") if i[4:] not in raw)
   finally:db.close()
  except sqlite3.Error:pass
 return dict(rows=rows,areas=AREAS,pendientes=pending)
goals={
 'edad':('age and methylation or age acceleration',r'\bage\b|aging|ageing|clock|senescen|longitudinal|accelerat'),
 'metodo':('study population, design and samples',r'samples?|cohort|methods?|participants?|analy[sz]|patients?|subjects?|prospective|adjusted'),
 'resultado':('reported associations, effect sizes and uncertainty',r'\bCI\b|hazard ratio|odds ratio|\bp\s*[<=]|associat|correlat|result|significant|increas|decreas|survival'),
 'limite':('limitations, potential bias, negative results or uncertainty',r'limitation|further|unclear|cannot|uncertain|not associated|no significant|confound|bias|may not|requires? validation'),
 'genes':('the SFRP1 and TMEFF2 genes or specific CpG identifiers',r'sfrp[- ]?1|tmeff[- ]?2|\bcg\d{8}\b|frizzled.related')}
def candidates(title,text,goal):
 rx=re.compile(goals[goal][1],re.I)
 parts=re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])|\n+',text)
 weighted=[]
 for i,s in enumerate(parts):
  s=' '.join(s.split())
  if len(s)<25:continue
  found=list(rx.finditer(s))
  if not found:continue
  start=max(0,found[0].start()-165)
  short=('…' if start else '')+s[start:start+460]+('…' if len(s)>start+460 else '')
  weighted.append((-len(found),i,short))
 return sorted(weighted)[:6]
def allowed():
 if (ROOT/'Monitorizacion/pausar-diaria.txt').exists():return False
 db=sqlite3.connect((ROOT/'Experimentos/piloto.sqlite').as_uri()+'?mode=ro',uri=True,timeout=2)
 try:
  t,ac,z,ok=db.execute('select t,red,zona,ok from muestras order by t desc limit 1').fetchone()
  return 0<=time.time()-t<=110 and ac and z is not None and z<60 and ok and not db.execute('select pausa from control').fetchone()[0]
 finally:db.close()
def read(req):
 if type(req)!=dict or set(req)!={'pmid','modelo','tema','consentir'} or any(not isinstance(req[k],str) for k in ('pmid','modelo','tema')) or type(req['consentir'])!=bool:raise ValueError()
 raw=index()[1];pmid=req['pmid'];goal=req['tema'];model=req['modelo']
 if pmid not in raw or goal not in goals:raise ValueError()
 r=raw[pmid]
 choices=candidates(r['title'],r['abstract'],goal)
 out=dict(pmid=pmid,tema=goal,modelo=model,total=len(choices),fragmento='',posicion=None)
 if model!='local':
  if not providers.guard.acquire(False):return {'error':'Hay otra lectura en curso. Intenta más tarde.'}
  try:
   p=providers.registry().get(model)
   if not p:raise ValueError()
   if not providers.endpoint(p)[1] and req['consentir'] is not True:raise ValueError()
   if not choices:return out
   if not allowed():return {'error':'Inferencia en pausa. Revisa alimentación, estado y telemetría de la X1.'}
   start=time.monotonic()
   try:v=providers.choose(p,goals[goal][0],[x[2] for x in choices],req['consentir'])
   except Exception:return {'error':'El proveedor no devolvió un índice válido. No se sustituyó la lectura.'}
   out.update(ms=round(1000*(time.monotonic()-start)),modelo=p['nombre'])
  finally:providers.guard.release()
 else:
  out['modelo']='Puntuación léxica';v=1 if choices else 0
 if v:
  _,k,text=choices[v-1]
  out.update(fragmento=text,posicion=k+1)
 return out
def search(req):
 if type(req)!=dict or set(req)!={'q'} or not isinstance(req['q'],str) or not 1<=len(req['q'])<=86:raise ValueError()
 terms=normalize(req['q']).split()
 if not terms:raise ValueError()
 matches=[]
 for i,r in index()[1].items():
  s=normalize(r['title']+' '+r['abstract']+' '+i+' '+str(r.get('doi') or '')+' '+str(r.get('journal') or ''))
  if all(t in s for t in terms):matches.append(i)
 return dict(ids=matches)

