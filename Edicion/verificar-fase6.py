from pathlib import Path
import sys,csv,math,hashlib
from zipfile import ZipFile
from entorno_panel import entorno,entrar
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
report=root/'Informes'
qs=root/'QuantumShield/traslado-local'
sys.path.insert(0,str(root/'EpiGenome/sondas-local'))
from analisis import analyse,unique
rows=analyse()
assert len(rows)==len({r['sonda'] for r in rows})==23
assert sum(x['p_edad'] is not None for x in rows)==21
assert sum(x['filtro']=='Epigenómico' for x in rows)==1
assert sum(x['filtro']=='Solo panel' for x in rows)==4
assert sum(x['p_pancreas'] is not None for x in rows)==7
assert sum(x['logFC_renal'] is not None for x in rows)==4
assert sum(x['p_supervivencia'] is not None for x in rows)==18
assert min(x['p_supervivencia'] for x in rows if x['p_supervivencia'])==.057
assert rows[0]['sonda']=='cg10406295' and round(rows[0]['IC95_inf'],3)==.785
for x in rows:
    if x['coef'] is not None:
        assert x['IC95_inf']<x['coef']<x['IC95_sup']
        assert abs(x['coef'])<=1.1 and 0<x['p_edad']<=1
try:unique([('x',1),('x',2)])
except ValueError:pass
else:raise AssertionError()
with (report/'EpiGenome-Sondas.csv').open(encoding='utf-8-sig',newline='') as stream:
    assert list(csv.DictReader(stream,delimiter=';'))==[{k:str(v) if v is not None else '' for k,v in row.items()} for row in rows]
assert (root/'Compilacion-X1/QuantumShield.html').read_bytes()==(qs/'QuantumShield.html').read_bytes()
assert (root/'Automatizaciones/centro.js').read_bytes()==(root/'Edicion/centro-fase6.js').read_bytes()
assert hashlib.sha256((root/'Respaldos/QuantumShield-previo-F6.html').read_bytes()).hexdigest().startswith('3f08198cc52541')
assert hashlib.sha256((root/'Respaldos/centro-previo-F6.js').read_bytes()).hexdigest().startswith('8eb61c9a15f94f2')
kit=report/'QuantumShield-Traslado-X1.zip'
with ZipFile(kit) as z:
    assert z.testzip() is None and sorted(z.namelist())==['LEEME.md','QuantumShield.html']
    assert all(z.read(p)==(qs/p).read_bytes() for p in z.namelist())
print('Datos, instalación y kit verificados')
names=['EpiGenome-Sondas.md','QuantumShield-Traslado.md']
with sync_playwright() as api:
    b=api.chromium.launch(channel='msedge')
    for width in (390,1280):
        p=b.new_page(viewport={'width':width,'height':880})
        p.set_default_timeout(5500);errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
        p.goto((report/'EpiGenome-Sondas.html').as_uri())
        for opt,n in [('',23),('age',5),('strict',1),('both',3),('pan',7),('kid',4),('missing',2)]:
            p.select_option('#filter',opt)
            assert p.locator('details').count()==n
            p.locator('summary').first.click()
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,opt)
        p.click('#reset')
        p.select_option('#gen','TMEFF2');assert p.locator('details').count()==5
        p.fill('#search','cg06008912');assert p.locator('details').count()==1
        p.click('#reset');assert p.locator('.chart').count()==21
        assert not errors
        print('Visor de sondas',width,'correcto');p.close()
    with entorno() as (url,auth,pw):
        p=b.new_page()
        auth.guardar('prueba',pw)
        for name in names:
            (Path('Informes')/name).write_bytes((report/name).read_bytes())
            assert p.request.get(url+'/r/'+name).status==401
        assert p.request.get(url+'/apps/QuantumShield.html').status==401
        entrar(p,url,pw)
        assert p.request.get(url+'/apps/QuantumShield.html').body()==(qs/'QuantumShield.html').read_bytes()
        for name in names:
            rel='/r/'+name
            assert rel in p.request.get(url+'/datos').json()['files']
            with p.expect_download(timeout=6000) as d:
                p.locator('a[href="'+rel+'"]').first.evaluate('a=>a.click()')
            assert d.value.path().read_bytes()==(report/name).read_bytes()
            print('Panel aislado 401 y descarga exacta',name)
    b.close()
