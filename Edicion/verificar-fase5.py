import csv,json,sys
from pathlib import Path
from entorno_panel import entorno,entrar
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
report=root/'Informes'
here=root/'EpiGenome/cpg-local'
sys.path.insert(0,str(here))
from generar import build,decision
rows,probes=build()
assert len(rows)==16 and len(probes)==23 and all(x[-1]=='Sí' for x in probes)
assert [r[7] for r in rows]==[.083,.042,.081,.052,.066,.015,-.024,-.001,.002,.039,.061,.031,.173,.052,.412,.074]
assert [i for i,r in enumerate(rows) if r[-2]=='Sí']==[0,1,2,3,4,5,7,10]
assert decision('<1E-12')=='Sí' and decision('0.009')=='No' and decision('<0.01')=='Indeterminado'
try:decision('E')
except ValueError:pass
else:raise AssertionError()
corrections=0
for path in (here/'corte').glob('*.json'):
    old=json.loads((here/path.name).read_bytes());x=json.loads(path.read_bytes())
    assert all(old[k]==x[k] for k in ['hash','charts','probes','g','c','url'])
    if old['stats']!=x['stats']:
        assert old['stats'][0][1]=='E' and x['stats'][0][1]=='<1E-12' and old['stats'][1]==x['stats'][1]
        corrections+=1
assert corrections==3
for suffix,data in [('csv',rows),('sondas.csv',probes)]:
    with (report/('EpiGenome-CpG.'+suffix)).open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f,delimiter=';'))[1:]==[list(map(str,x)) for x in data]
print('Dos capturas, ocho huellas, 16 contrastes y 23 sondas concordantes')
names=['EpiGenome-CpG.md','QuantumShield-Boveda.md']
with sync_playwright() as api:
    b=api.chromium.launch(channel='msedge')
    for width in [390,1280]:
        p=b.new_page(viewport={'width':width,'height':850})
        p.set_default_timeout(6000);errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
        p.goto((report/'EpiGenome-CpG.html').as_uri())
        for gen,n in [('',23),('SFRP1',18),('TMEFF2',5)]:
            p.select_option('#gene',gen)
            assert p.locator('.tag').count()==n
            for btn in ['#tum','#age']:
                p.click(btn)
                assert p.locator('.row').count()==(4 if gen else 8)
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.fill('#search','cg06008912');assert p.locator('.tag').count()==1
        p.fill('#search','cg04255616');assert p.locator('.tag').count()==0
        p.select_option('#gene','SFRP1');assert p.locator('.tag').count()==1
        assert not errors
        print('Visor',width,'correcto');p.close()
    with entorno() as (url,auth,pw):
        p=b.new_page()
        auth.guardar('prueba',pw)
        for name in names:
            (Path('Informes')/name).write_bytes((report/name).read_bytes())
            assert p.request.get(url+'/r/'+name).status==401
        entrar(p,url,pw)
        for name in names:
            rel='/r/'+name
            assert rel in p.request.get(url+'/datos').json()['files']
            with p.expect_download(timeout=6000) as d:
                p.locator('a[href="'+rel+'"]').first.evaluate('a=>a.click()')
            assert d.value.path().read_bytes()==(report/name).read_bytes()
            print('Panel aislado 401 y descarga exacta',name)
    b.close()
