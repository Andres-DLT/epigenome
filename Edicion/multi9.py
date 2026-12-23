"""Pruebas de integración con copia y usuario temporal. Sin cuenta real."""
from pathlib import Path
import csv,io,secrets,shutil,sys
from entorno_panel import entorno,entrar
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
src=root/'EpiGenome/multi9/EpiGenome.html' if len(sys.argv)==1 else Path(sys.argv[1]).resolve()
with entorno() as (url,auth,pw),sync_playwright() as api:
 shutil.copyfile(src,'Compilacion-X1/EpiGenome.html')
 auth.guardar('prueba',pw)
 b=api.chromium.launch(channel='msedge')
 for w in (1280,390,360):
  p=b.new_page(viewport={'width':w,'height':850})
  p.set_default_timeout(5500)
  errors=[];external=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:external.append(r.url) if r.url.startswith('http') and not r.url.startswith(url+'/') else None)
  assert p.request.get(url+'/apps/EpiGenome.html').status==401
  entrar(p,url,pw)
  p.goto(url+'/apps/EpiGenome.html')
  ui=p.locator('#epi9')
  get=lambda x:ui.locator('#'+x)
  expect(get('overview')).to_be_visible()
  def width():
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
  width()
  total=int(get('count').inner_text().split()[0])
  assert total>=127
  get('dual').click()
  n=int(get('count').inner_text().split()[0])
  assert n>=20
  with p.expect_download() as ev:get('export').click()
  rows=list(csv.reader(io.StringIO(ev.value.path().read_text(encoding='utf-8-sig')),delimiter=';'))
  assert len(rows)==n+1 and all(len(r)==6 for r in rows)
  get('next').click();expect(get('page')).to_contain_text('2 /')
  get('prev').click()
  for k in 'CANME':
   ui.locator('[data-key="'+k+'"]').click()
   assert int(get('count').inner_text().split()[0])>=1
  get('clear').click()
  get('q').fill('42340814')
  assert ui.locator('article').count()==1
  ui.locator('article button').first.click()
  expect(get('count')).to_contain_text('similares')
  get('clear').click();get('ai').select_option('?')
  assert int(get('count').inner_text().split()[0])>0
  get('q').fill('<script>no-match</script>')
  assert get('export').is_disabled()
  get('clear').click()
  get('quality').click();width()
  get('jump').click();p.click('#cancer')
  assert not errors and not external,(errors,external)
  print(w,total,n,'OK',flush=True)
  p.close()
 b.close()
