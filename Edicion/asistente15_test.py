"""Ejecutar en una copia aislada del servicio y el corte de prueba."""
from pathlib import Path
import json,sys,shutil,csv,io
import entorno_panel as env
from playwright.sync_api import sync_playwright,expect
from unittest.mock import patch
base=Path(__file__).resolve().parents[1]
cp=shutil.copytree
def staging(src,dst,*args,**kwargs):
 res=cp(src,dst,*args,**kwargs)
 if Path(src)==base/'Automatizaciones':
  r=Path(dst).parent
  shutil.copyfile(base/'Edicion/lab15.py',Path(dst)/'lab.py')
  for folder in ['EpiGenome/motor10','EpiGenome/catalogo10']:(r/folder).mkdir(parents=True,exist_ok=True)
  for path in ['EpiGenome/catalogo10/catalogo.json']:
   if (base/path).is_file():shutil.copyfile(base/path,r/path)
  cp(base/'EpiGenome/fase15',r/'EpiGenome/fase15',ignore=shutil.ignore_patterns('__pycache__'))
  for p in (base/'EpiGenome/motor10').iterdir():
   if p.is_file() and p.name!='perfiles.json':shutil.copyfile(p,r/'EpiGenome/motor10'/p.name)
 return res
with patch.object(shutil,'copytree',staging),env.entorno() as (url,auth,pw),sync_playwright() as api:
 shutil.copyfile(base/'Informes/QuantumShield-Retorno10.html','Informes/QuantumShield-Retorno10.html')
 shutil.copyfile(base/'Informes/QuantumShield-Mac14.html','Informes/QuantumShield-Mac14.html')
 auth.guardar('prueba',pw)
 b=api.chromium.launch(channel='msedge')
 for w in [1280,390,360]:
  c=b.new_context(viewport=dict(width=w,height=900))
  p=c.new_page();p.set_default_timeout(50000)
  err=[];external=[]
  p.on('pageerror',lambda e:err.append(str(e)))
  p.on('request',lambda r:external.append(r.url) if r.url.startswith('http') and not r.url.startswith(url+'/') else None)
  for path in ['/apps/Genes15.html','/motor15/indice','/motor15/modelos','/apps/Asistente15.html','/apps/Retorno.html']:assert p.request.get(url+path).status==401
  env.entrar(p,url,pw)
  headers={'Origin':url,'Content-Type':'application/json','X-Laboratorio':'incorrecto'}
  assert p.request.post(url+'/motor15/pregunta',headers=headers,data='{}').status==403
  headers['X-Laboratorio']=p.request.get(url+'/datos').json()['token']
  assert p.request.post(url+'/motor15/pregunta',headers=headers,data='{"modelo":"url"}').status==400
  assert p.request.post(url+'/motor15/buscar',headers=dict(headers,Origin='https://example.invalid'),data='{"q":"cancer"}').status==403
  p.locator('a[href="/apps/Asistente15.html"]').first.click()
  def width():
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,p.evaluate('document.documentElement.scrollWidth'))
  def total(n):expect(p.locator('#count')).to_have_text(f'{n} de 10000 artículos')
  p.wait_for_selector('#question');width()
  if w==1280:
   p.click('#pair')
   expect(p.locator('#two option:checked')).to_contain_text('1.5b')
   p.click('#largePair')
   expect(p.locator('#two option:checked')).to_contain_text('7b')
   expect(p.locator('#three option:checked')).to_contain_text('8b')
   expect(p.locator('#two option:checked')).to_contain_text('qwen')
   expect(p.locator('#three option:checked')).to_contain_text('granite')
  p.fill('#question','SFRP1, cáncer y envejecimiento')
  p.click('#submitQ')
  expect(p.locator('#thread .summary')).to_contain_text('5 publicaciones',timeout=300000)
  if w==1280:
   print(p.locator('.prediction').all_text_contents(),flush=True)
   assert all('PMID' in x or 'Abstención' in x for x in p.locator('.prediction').all_text_contents())
   p.click('#pair')
   p.select_option('#two','coseno')
   p.select_option('#three','')
  assert p.locator('.prediction').count()==(3 if w==1280 else 2)
  assert p.locator('#thread .source').count()==5
  assert p.locator('#thread a[href*="28058013"]').count()
  width()
  assert p.locator('.plan').count()==1
  with p.expect_download() as event:p.get_by_text('Descargar matriz de revisión').click()
  assert len(list(csv.reader(io.StringIO(event.value.path().read_text(encoding='utf-8-sig')),delimiter=';')))==6
  p.check('#follow');p.fill('#question','Colon');p.click('#submitQ')
  expect(p.locator('#thread .summary').last).to_contain_text('3 publicaciones',timeout=300000)
  p.click('#erase');p.fill('#question','cg10406295');p.click('#submitQ')
  expect(p.locator('#thread .summary')).to_contain_text('Sin coincidencias')
  p.fill('#question','cg02388150');p.click('#submitQ')
  expect(p.locator('#thread .summary').last).to_contain_text('Galamb')
  p.click('[data-tab=explore]');total(10000);width()
  if w==1280:
   with p.expect_download(timeout=20000) as ev:p.click('#export')
   exported=list(csv.reader(io.StringIO(ev.value.path().read_text(encoding='utf-8-sig')),delimiter=';'))
   assert len(exported)==10001 and len({r[0] for r in exported[1:]})==10000
  p.locator('#stats button').nth(1).click();total(362)
  p.locator('#stats button').nth(2).click();total(1048)
  p.click('[data-tab=map]');p.click('#hyp');total(5)
  p.locator('#cards .actions button:first-child').first.click();p.click('#ask')
  expect(p.locator('#answer blockquote')).to_have_count(1)
  p.click('#close')
  p.goto(url+'/apps/Genes15.html')
  expect(p.locator('#core')).to_contain_text('199 PMID',timeout=30000)
  width()

  p.select_option('#area','CA')
  expect(p.locator('#core')).to_contain_text('5 PMID')
  p.locator('[data-kind=s]').click()
  p.locator('[data-name="Colon y recto"]').click()
  expect(p.locator('#metrics')).to_contain_text('3 publicaciones')
  assert p.locator('#list article').count()==3
  with p.expect_download() as event:p.click('#csv')
  rows=list(csv.reader(io.StringIO(event.value.path().read_text(encoding='utf-8-sig')),delimiter=';'))
  assert {row[2] for row in rows[1:]}=={'35307512','20131317','28058013'}
  p.select_option('#gene','TMEFF2')
  expect(p.locator('#csv')).to_be_disabled()
  p.click('#reset');p.select_option('#gene','TMEFF2')
  expect(p.locator('#core')).to_contain_text('25 PMID')
  for tag in ['g','m','s','b']:
   p.locator('[data-kind='+tag+']').click();width()
  p.select_option('#scope','title')
  p.select_option('#type','orig');p.select_option('#since','2020')
  p.click('#reset')

  p.locator('#list article a').nth(1).click()
  expect(p.locator('#reader')).to_be_visible(timeout=40000)
  p.goto(url+'/apps/Mac14.html')
  p.select_option('#mode','mac');expect(p.locator('#mac')).to_be_visible()
  p.click('#go');expect(p.locator('#state')).to_contain_text('No se pudo')
  p.click('#clear');p.select_option('#mode','x1');width()
  assert not err and not external,(err,external)
  print(w,'px OK',flush=True)
  c.close()
 b.close()
