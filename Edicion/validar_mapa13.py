"""Comparar por intersección de conjuntos los recuentos de cada arista."""
from pathlib import Path
import csv,json,hashlib,collections
root=Path(__file__).resolve().parents[1]
base=root/'EpiGenome/fase13'
def checked(f,sha):
 b=f.read_bytes()
 assert hashlib.sha256(b).hexdigest()==sha
 return json.loads(b)
raw=checked(base/'catalogo.json','af5d55fa7690138b995f4e6cf8659e75a172fa6c4e436fee139c32bfd833a084')
idx=checked(base/'indice.json','bf9b04539d23418ef61fd747fb5795f4c63467369da8c335c66be08e1fc31277')
assert raw[:2000]==json.loads((root/'EpiGenome/fase12/catalogo.json').read_bytes())
titles={r['pmid']:r['title'] for r in raw}
assert len(titles)==5000==len(idx['rows']) and all(r['abstract'].strip() for r in raw)
assert {r['id']:r['t'] for r in idx['rows']}==titles
inv=collections.defaultdict(set)
for r in idx['rows']:
 for k,t in [('g','Gen'),('s','Tejido'),('m','Mecanismo'),('b','Tema')]:
  assert set(r['a' if k=='b' else k+'t'])<=set(r[k])
  for e in r[k]:inv[t,idx['areas'][e] if k=='b' else e].add(r['id'])
links={}
for g in idx['genes']:
 for (t,e),ids in list(inv.items()):
  if t=='Gen' and e<=g:continue
  shared=inv['Gen',g]&ids
  if shared:links[g,t,e]=shared
with (root/'Informes/EpiGenome-Mapa13.csv').open(encoding='utf-8-sig') as f:
 tab=csv.reader(f,delimiter=';');next(tab)
 for g,t,e,n,pm in tab:
  assert links.pop((g,t,e))==set(pm.split()) and len(set(pm.split()))==int(n)==len(pm.split())
 assert not links
assert len(inv['Gen','SFRP1'])==199 and len(inv['Gen','TMEFF2'])==25
assert inv['Gen','SFRP1']&inv['Tema','Cáncer']&inv['Tema','Envejecimiento']&inv['Tejido','Colon y recto']=={'35307512','20131317','28058013'}
print('Se cotejaron todos los enlaces por intersección y se preservaron los 2.000 registros anteriores.')
