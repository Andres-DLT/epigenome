from pathlib import Path
import csv
from collections import Counter
from entorno_panel import entorno,entrar
from playwright.sync_api import sync_playwright
report=Path(__file__).resolve().parents[1]/'Informes'
with (report/'EpiGenome-Mapa.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.reader(f,delimiter=';'))[1:]
assert len(data)==12 and len({r[5] for r in data})==10
assert Counter(r[3] for r in data)=={'Positiva':3,'Por grupos':1,'Sin contraste':6,'No significativa':2}
assert {r[5] for r in data if r[3]=='No significativa'}=={'PMC3887809','PMC5482660'}
assert {r[1] for r in data if r[0]=='TMEFF2' and r[3]=='Positiva'}=={'Colon'}
assert all(r[4] in (report/'EpiGenome-Mapa.md').read_text(encoding='utf8') for r in data)
names=['EpiGenome-Mapa.md','QuantumShield-Inventario.md']
with sync_playwright() as api:
    b=api.chromium.launch(channel='msedge')
    for width in [390,1280]:
        p=b.new_page(viewport={'width':width,'height':850})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
        p.goto((report/'EpiGenome-Mapa.html').as_uri())
        edges=p.locator('#graph button')
        assert edges.count()==8
        for edge in edges.all():
            g,o=edge.get_attribute('data-g'),edge.get_attribute('data-o')
            edge.click()
            rows=[r for r in data if r[:2]==[g,o]]
            assert rows and [a.get_attribute('href') for a in p.locator('article a').all()]==[r[6] for r in rows]
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.click('#all')
        assert p.locator('article').count()==12
        p.select_option('#gene','SFRP1')
        assert p.locator('article').count()==6 and not errors
        p.close()
        print('8 enlaces, filtros y 12 fichas sin requests',width)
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
