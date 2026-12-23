from pathlib import Path
import csv
from entorno_panel import entorno,entrar
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
report=root/'Informes'
with (report/'EpiGenome-Atlas.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.DictReader(f,delimiter=';'))
assert len(data)==len({r['gen'] for r in data})==9
assert {r['gen'] for r in data if r['contraste']=='Concordante'}=={'SFRP1','SFRP2','TMEFF2','TUSC3'}
assert {r['gen'] for r in data if r['supera_sensibilidad']=='Sí'}=={'SFRP1','TMEFF2'}
assert [r['gen'] for r in data if r['contraste']=='Opuesta']==['AXIN2']
assert {r['gen'] for r in data if r['R_edad_Shen']}=={'SFRP1','TMEFF2','TUSC3'}
assert [float(r['delta_pp']) for r in data]==[6.96,15.22,20.26,13.38,-1.77,1.35,0,.19,-.02]
print('CSV y diferencias de medianas correctos')
names=['EpiGenome-Atlas.md','QuantumShield-Custodia.md']
with sync_playwright() as api:
    b=api.chromium.launch(channel='msedge')
    for width in [390,1280]:
        p=b.new_page(viewport={'width':width,'height':850})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
        p.goto((report/'EpiGenome-Atlas.html').as_uri())
        for i,n in enumerate([9,4,1,4,2]):
            p.select_option('select',index=i)
            assert p.locator('tbody tr:visible').count()==n
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors and p.locator('a').count()==12
        p.close()
        print('Vista y filtros sin tráfico externo',width)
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
            with p.expect_download(timeout=5500) as d:
                p.locator('a[href="'+rel+'"]').first.evaluate('a=>a.click()')
            assert d.value.path().read_bytes()==(report/name).read_bytes()
            print('Panel aislado 401 y descarga exacta',name)
    b.close()
