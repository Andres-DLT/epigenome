from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import csv,subprocess,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'Informes'
qs=root/'QuantumShield/referencia-local'
subprocess.run([sys.executable,root/'EpiGenome/replica-local/generar.py'],check=True)
rows=list(csv.DictReader((out/'EpiGenome-Replica.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
assert len(rows)==24 and len(set(r['sonda'] for r in rows))==23
assert sum(bool(r['p_familias']) for r in rows)==3
assert sum(bool(r['GTEx_tejido']) for r in rows)==13
assert (root/'Compilacion-X1/QuantumShield.html').read_bytes()==(qs/'QuantumShield.html').read_bytes()
with sync_playwright() as api:
 b=api.chromium.launch(channel='msedge')
 p=b.new_page(offline=True,viewport=dict(width=390,height=844))
 p.goto((out/'EpiGenome-Replica.html').as_uri())
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 for value,n in [('4',9),('5',3),('6',1),('',23)]:
  p.select_option('#t',value)
  assert p.locator('tbody tr:visible').count()==n
 p.fill('#q','cg23359714')
 assert p.locator('tbody tr:visible').count()==1
 assert '+0.0072' in p.locator('tbody tr:visible').inner_text() and '-0.0128' in p.locator('tbody tr:visible').inner_text()
 b.close()
kit=out/'QuantumShield-Referencia-X1.zip'
names=['QuantumShield.html','LEEME.md']
if not kit.exists():
 with ZipFile(kit,'x',ZIP_DEFLATED) as z:
  for name in names:z.write(qs/name,name)
with ZipFile(kit) as z:
 assert z.namelist()==names and z.testzip() is None
 for name in names:assert z.read(name)==(qs/name).read_bytes()
check=kit.with_suffix('.zip.sha256')
digest=sha256(kit.read_bytes()).hexdigest()+'  '+kit.name
if not check.exists():
 with check.open('x') as f:f.write(digest+'\n')
assert check.read_text().strip()==digest
print('OK visor 390 px, filtros, CSV, bóveda y kit',digest)
