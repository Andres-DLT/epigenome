"""Clasificación local con etiquetas de búsqueda históricas y prototipos de texto."""
from lote import *
from math import log,sqrt
import unicodedata
pins=dict(zip('ACEMN','''1A5BC9D7CD6152FDBE6CE455AE9D47808D7494E899E645F2617170945265BBFC C99BDB26C930D31DB16AF82A8237D3AF271BF9F80A104AD6630B6F8853F4DD6C D552A28E25EE48899BCA256055CDB529FCA999909EF11E7D9983C3E3FBD40EB7 56748825EA46C76C3CC523D8E1A6E45296CC7A5A15A7EB5778B6C1C1E14CEF12 FF32016230ED5DDFEE62BACD4463F50A0DC2273A2A6D56E2692403065D471604'''.lower().split()))
def clean(s):
 return ' '.join(re.sub('<[^>]+>','',html.unescape(s)).split())
def norm(s):
 return ' '.join(re.findall('[a-z]{2,}',unicodedata.normalize('NFKD',clean(s).lower())))
def feat(s):
 stop=set('dna methylation epigenetic epigenetics and with by as studies study analysis but risk gene genes human or associated from the for and between can through novel role are an in at on to of this that is it effects effect new patients review mechanisms clinical changes association after during without implications by via potential'.split())
 f=Counter()
 for w in norm(s).split():
  if w in stop or len(w)<3:continue
  f[w]=1
  for i in range(len(w)-3):f['#'+w[i:i+4]]=.42
 return f
def unit(d):
 n=sqrt(sum(x*x for x in d.values())) or 1
 return {k:v/n for k,v in d.items()}
class Centroids:
 def __init__(self,db):
  skip={uid for uid, in db.execute('select uid from paper')}
  excluded={norm(s) for s, in db.execute('select title from paper')}
  items=[]
  for k,h in pins.items():
   b=(here/('hist-'+k+'.json')).read_bytes()
   if hashlib.sha256(b).hexdigest()!=h:raise ValueError('Histórico diferente')
   items.extend((k,'MED-'+i,norm(t)) for i,t in json.loads(b)['rows'])
  ids=Counter(i for _,i,_ in items);titles=Counter(t for _,_,t in items)
  docs=[(k,feat(t)) for k,i,t in items if i not in skip and ids[i]==1 and t not in excluded and titles[t]==1 and t]
  self.counts=Counter(k for k,f in docs)
  if len(self.counts)!=5 or min(self.counts.values())<25:raise ValueError('Pocos títulos')
  freq=Counter(w for k,d in docs for w in d)
  self.idf={w:log((1+len(docs))/(1+n)) for w,n in freq.items() if n>=2}
  c={k:Counter() for k in pins}
  for k,d in docs:c[k].update(self.project(d))
  # Eliminar el vocabulario general presente en las cinco especialidades.
  for k in c:
   c[k]=Counter({w:v/self.counts[k] for w,v in c[k].items()})
  mean={w:sum(v[w] for v in c.values())/len(c) for w in self.idf}
  self.centers={k:unit({w:v-mean[w] for w,v in d.items() if v>mean[w]}) for k,d in c.items()}
 def project(self,f):
  return unit({w:v*self.idf[w] for w,v in f.items() if w in self.idf})
 def predict(self,title):
  vec=self.project(feat(title))
  score=sorted(((sum(v*d.get(w,0) for w,v in vec.items()),k) for k,d in self.centers.items()),reverse=True)
  (s,k),(s2,k2)=score[:2]
  return k if s>=.08 and s-s2>=.015 else '?'
def evaluate(db,ml):
 results=[]
 for stage,name,col in [(1,'muestra','paper'),(2,'contraste','local2'),(3,'referencia3',None)]:
  for line in (here/(name+'.txt')).read_text().splitlines():
   i,ref=line.split()
   uid='MED-'+i
   title=db.execute('select title from paper where uid=?',(uid,)).fetchone()[0]
   ai=db.execute('select tag from '+col+' where uid=?',(uid,)).fetchone()[0] if col else ml.predict(title)
   keys=marks(title)
   literal=next((k for k in 'CNMEA' if k in keys),'O')
   results.append((stage,uid,ref,ai,literal))
 if len(set(x[1] for x in results))!=len(results):raise ValueError('Solapamiento')
 return results
if __name__=='__main__':
 db=dbopen();ml=Centroids(db)
 print(ml.counts)
 print(Counter(ml.predict(t) for t, in db.execute('select title from paper')))
 for s in (1,2,3):
  v=[t for t in evaluate(db,ml) if t[0]==s]
  print(s,len(v),sum(y==p for _,_,y,p,_ in v),sum(y==l for _,_,y,_,l in v))
  if s==3:print([(i,y,p) for _,i,y,p,l in v if y!=p])
