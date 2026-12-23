"""Prueba de escritorio y móvil. Las lecturas de ejemplo solo existen en memoria."""
import csv,io,json
from playwright.sync_api import sync_playwright,expect
from generar import HERE,DATA,REPORTS,FP,FORMAT,prepare,check,read,unique

rows=prepare()
def failure(fn):
    try:fn()
    except ValueError:return
    raise AssertionError("Se aceptó una fuente incompatible")
failure(lambda:check({},[r['id'] for r in rows]))
failure(lambda:unique([('pmid','1'),('pmid','2')]))
failure(lambda:read(DATA/'qa/records.json','0'*64))
with (REPORTS/'EpiGenome-Revision.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.reader(f,delimiter=';'))
assert len(data)==41 and len(set(r[0] for r in data[1:]))==40 and all(len(r)==12 for r in data)
assert sum(r[2]=='Sí' for r in data[1:])==29
assert sum(r[2]=='No' and r[3]==r[6]=='incluir' for r in data[1:])==2
blind=(HERE/'Lector.html').read_text(encoding='utf8')
assert all(r['a']['motivo'] not in blind and r['b']['motivo'] not in blind for r in rows)
assert not any(key in blind for key in ['"phrase":','"priority":','"label":'])
def upload(p,selector,d):
    p.set_input_files(selector,{'name':'demo.json','mimeType':'application/json','buffer':json.dumps(d).encode('utf8')})
def download(p,selector):
    with p.expect_download() as d:p.click(selector)
    return d.value.path().read_bytes().decode('utf-8-sig')
def layout(p):
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
def sample(letter):
    answers={r['id']:dict(decision='incluir',motivo='Evaluación directa') for r in rows}
    if letter=='B':answers[rows[0]['id']]=dict(decision='excluir',motivo='Solo edad cronológica')
    return dict(answers=answers,reader=letter,version=FORMAT,fp=FP)

with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 for width in (390,1280):
    p=b.new_page(viewport={'width':width,'height':835})
    p.set_default_timeout(4500);errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
    p.goto((HERE/'Lector.html').as_uri());layout(p)
    upload(p,'#raw',{})
    expect(p.locator('#status')).to_contain_text('no coincide')
    p.set_input_files('#raw',DATA/'qa/records.json')
    expect(p.locator('#status')).to_contain_text('Huella')
    assert len(p.inner_text('#abstract'))>120
    p.select_option('#vote','incluir')
    expect(p.locator('#save')).to_be_disabled()
    p.select_option('#reason',index=1);p.click('#next')
    j=json.loads(download(p,'#save'))
    assert len(j['answers'])==1 and j['reader']=='A'
    p.reload();p.select_option('#who','B');upload(p,'#restore',j)
    expect(p.locator('#status')).to_contain_text('incompatible')
    p.select_option('#who','A')
    upload(p,'#restore',{**j,'fp':'incompatible'})
    expect(p.locator('#status')).to_contain_text('incompatible')
    upload(p,'#restore',{**j,'answers':{'1000':{'decision':'incluir','motivo':''}}})
    expect(p.locator('#status')).to_contain_text('no válidos')
    upload(p,'#restore',j)
    expect(p.locator('#progress')).to_contain_text('1 de 40')
    p.click('#prev');assert p.input_value('#vote')=='incluir';layout(p)
    p.goto((REPORTS/'EpiGenome-Revision.html').as_uri())
    assert p.locator('article').count()==40
    assert p.locator('#counts tbody tr').last.locator('td').all_inner_texts()==['Total','20','18','2','0','40']
    p.click('#missed');assert p.locator('article').count()==2
    assert set(p.locator('article a').all_inner_texts())=={'PMID 42924727 ↗','PMID 42947581 ↗'}
    p.click('#unsure');assert p.locator('article').count()==2
    p.click('#reset');p.fill('#query','PMID-inexistente');assert not p.locator('article').count()
    p.click('#reset');upload(p,'#openA',j)
    expect(p.locator('#status')).to_contain_text('pendientes')
    upload(p,'#openB',sample('A'))
    expect(p.locator('#status')).to_contain_text('incompatible')
    upload(p,'#openA',sample('A'));upload(p,'#openB',sample('B'))
    p.click('#compare');expect(p.locator('#comparison')).to_contain_text('39 de 40')
    c=list(csv.reader(io.StringIO(download(p,'#compareCSV')),delimiter=';'))
    assert len(c)==41 and c[1][5]=='Resolver desacuerdo'
    layout(p);assert not errors,errors
    print('OK',width,'px, decisiones simuladas, reanudación, aislamiento, concordancia, filtros y CSV')
    p.close()
 b.close()
