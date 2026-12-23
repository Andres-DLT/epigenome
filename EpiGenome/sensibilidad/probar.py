from tejidos import *
from playwright.sync_api import sync_playwright
generar()
for n,e in [(1,0),(-1,3),(1,-1)]:
 try:calcular(n,e)
 except ValueError:continue
 raise AssertionError
f=root/'Informes/EpiGenome-Tejidos.csv'
rows=list(csv.DictReader(f.open(encoding='utf-8-sig'),delimiter=';'))
assert [x['O/E'] for x in rows]==['1,66','1,82','1,32','0,86']
assert [x['OR publicada'] for x in rows]==['2,61','3,00','1,60','0,80']
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(viewport={'width':390,'height':820})
 p.goto(f.with_suffix('.html').as_uri())
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 with p.expect_download() as dl:p.click('#save')
 assert dl.value.path().read_bytes()==f.read_bytes()
 b.close()
print('OK')
