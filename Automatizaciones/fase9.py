"""Ciclo del laboratorio multidisciplinario. Cuenta limitada e interactiva."""
import sys,os,datetime as dt,msvcrt,subprocess,sqlite3,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root/'EpiGenome/multi9'))
from compilar import build,sha,target,day,here
from lote import ready,collect,dbopen
first='38a58c79cf95f0ac1722e9ce79057edbd20c43ca36b6254ad398f5f68391bcc6'
qs='0925035c75b383f3c03d3a6f8d17461003b403506eb92afdb9df3bf71bd5d3ac'
def note(msg):
 with Path('Monitorizacion/fase9.log').open('a',encoding='utf8') as f:f.write(dt.datetime.now().isoformat(timespec='seconds')+' '+msg+'\n')
def retain(p,b):
 if p.is_symlink():raise ValueError('Enlace')
 if p.exists():
  if p.read_bytes()!=b:raise ValueError('Conflicto de versiones')
  return
 with p.open('xb') as f:f.write(b)
def test(name,*args):
 r=subprocess.run([str(root/'Edicion/.venv/Scripts/python.exe'),str(root/'Edicion'/name),*args],timeout=160,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:
  note('Revisar '+name+' código '+str(r.returncode))
  raise RuntimeError(name)
def install(db):
 if not ready():return False
 collect(db)
 if not db.execute('select 1 from searches where day=?',(day,)).fetchone():raise RuntimeError('Consultas pendientes')
 if not ready():return False
 raw,summary,_=build(db)
 stamp=sha(raw)
 pending=here/('probar-'+day+'.html')
 retain(pending,raw)
 test('multi9.py',str(pending))
 if not ready():return False
 prev=db.execute("select huella from operaciones9 where etapa='EpiGenome' order by dia desc limit 1").fetchone()
 expected=prev[0] if prev else first
 old=target.read_bytes()
 if target.is_symlink() or sha(old) not in {expected,stamp}:raise ValueError('Cliente cambiado')
 retain(root/('Informes/EpiGenome-Multi9-'+day+'.md'),summary.encode())
 if old!=raw:
  retain(root/('Respaldos/EpiGenome-antes-'+day+'.html'),old)
  if target.read_bytes()!=old:raise ValueError('Edición simultánea')
  os.replace(pending,target)
 else:pending.unlink()
 if sha(target.read_bytes())!=stamp:raise ValueError('Verificar publicación local')
 return stamp
def verify():
 if sha(Path('Compilacion-X1/QuantumShield.html').read_bytes())!=qs:raise ValueError('Cliente cambiado')
 test('firma9.py')
 return qs
def run():
 db=dbopen()
 db.execute('create table if not exists operaciones9(dia text,etapa text,huella text,primary key(dia,etapa))')
 done={x[0] for x in db.execute('select etapa from operaciones9 where dia=?',(day,))}
 if len(done)==2:note('Día completo, sin duplicados');return
 failed=False
 for name in ('QuantumShield','EpiGenome'):
  if name in done:continue
  try:
   if not ready():note('Pausa, recursos o telemetría');break
   stamp=verify() if name=='QuantumShield' else install(db)
   if not stamp:note('Pausa durante '+name);continue
   with db:db.execute('insert into operaciones9 values(?,?,?)',(day,name,stamp))
   note(name+' OK '+stamp[:12])
  except Exception as err:
   failed=True
   note('Pendiente '+name+' · '+type(err).__name__+' · '+str(err)[:80].replace('\n',' '))
 if failed:sys.exit(1)
if __name__=='__main__':
 with open('Monitorizacion/fase9.lock','a+b') as lock:
  lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:sys.exit(0)
  run()
