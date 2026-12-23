from pathlib import Path
import sys,csv,io
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'EpiGenome/sondas-local'))
from analisis import table,analyse
analyse()
out=root/'Informes'
panel=list(csv.DictReader((out/'EpiGenome-Sondas.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
studies={v['study_id']:v for v in csv.DictReader(table('studies')['lines'],delimiter='\t')}
hits={}
for x in csv.DictReader(table('results')['lines'],delimiter='\t'):
 s=studies[x['study_id']]
 if s['trait']=='Age' and s['pmid'] in ('28811542','23177740'):
  key=x['cpg'],s['pmid']
  assert key not in hits and s['tissue']=='Whole blood'
  hits[key]=x
assert len(panel)==len(set(r['sonda'] for r in panel))==23
assert set(hits)=={('cg17816908',p) for p in ['28811542','23177740']}
assert float(hits['cg17816908','28811542']['beta'])==.013 and float(hits['cg17816908','28811542']['p'])==7.14e-5
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(['gen','sonda','p_Generation_Scotland','Li_M','p_Li','GSE40279_beta','p_GSE40279','criterio'])
for r in panel:
 a,b=[hits.get((r['sonda'],p),{}) for p in ['28811542','23177740']]
 positive=all(float(x.get('beta',0))>0 and float(x.get('p',1))<.05/23 for x in [a,b])
 w.writerow([r['gen'],r['sonda'],r['p_edad'],a.get('beta'),a.get('p'),b.get('beta'),b.get('p'),'Concordancia positiva' if positive else 'Sin par evaluable'])
f=out/'EpiGenome-Validacion8.csv'
data=buf.getvalue().encode('utf-8-sig')
if not f.exists():
 with f.open('xb') as h:h.write(data)
assert f.read_bytes()==data
print('23 sondas, 1 par concordante, 22 sin par evaluable')
