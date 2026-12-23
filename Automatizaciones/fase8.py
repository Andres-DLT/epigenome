"""Trabajo diario de la X1. Una transacción por etapa, sin modelos externos."""
import datetime as dt,json,os,sqlite3,subprocess,sys,time,re,msvcrt
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
day=dt.date.today().isoformat()
log=Path('Monitorizacion/fase8.log')
def note(s):
 with log.open('a',encoding='utf8') as f:f.write(dt.datetime.now().isoformat(timespec='seconds')+' '+s+'\n')
def ready():
 if Path('Monitorizacion/pausar-diaria.txt').exists():return False
 with sqlite3.connect('file:Experimentos/piloto.sqlite?mode=ro',uri=True) as db:
  t,red,z,ok=db.execute('select t,red,zona,ok from muestras order by t desc limit 1').fetchone()
  return 0<=time.time()-t<=100 and red and ok and z is not None and z<60 and not db.execute('select pausa from control').fetchone()[0] and not db.execute("select count(*) from trabajos where estado='activo'").fetchone()[0]
def run():
 db=sqlite3.connect('Experimentos/fase8.sqlite')
 db.executescript('CREATE TABLE IF NOT EXISTS pasos(dia,etapa,primary key(dia,etapa)); CREATE TABLE IF NOT EXISTS papers(uid primary key,titulo,fecha,dia);')
 cmds={'EpiGenome':[sys.executable,'EpiGenome/validacion8/validar.py'],'QuantumShield':[sys.executable,'Edicion/dispositivos8.py'],'EuropePMC':[r'C:\Program Files\nodejs\node.exe','EpiGenome/validacion8/buscar.mjs']}
 done={x[0] for x in db.execute('select etapa from pasos where dia=?',(day,))}
 report=Path('Informes')/('Rutina8-'+day+'.md')
 if len(done)==3 and report.exists():note('Día completo, sin duplicados');return
 for stage,cmd in cmds.items():
  if stage in done:continue
  if not ready():note('Aplazado por pausa, carga o telemetría');return
  try:
   p=subprocess.run(cmd,timeout=150,capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
   with db:
    if stage=='EuropePMC':
     rows=json.loads(p.stdout)
     if not 1<=len(rows)<=50:raise ValueError()
     for r in rows:
      uid=str(r['source'])+'-'+str(r['id'])
      if not re.fullmatch('[A-Za-z0-9_.-]{3,100}',uid):raise ValueError()
      title=' '.join((r.get('title') or 'Sin título').split())[:450]
      db.execute('insert or ignore into papers values (?,?,?,?)',(uid,title,str(r.get('firstPublicationDate') or '')[:10],day))
    db.execute('insert into pasos values(?,?)',(day,stage))
   done.add(stage);note(stage+' OK')
  except Exception as e:note(stage+' pendiente '+type(e).__name__+' '+str(getattr(e,'returncode','')))
 if len(done)==3:
  items=list(db.execute('select uid,titulo from papers where dia=? order by fecha desc,uid',(day,)))
  lines=['# Rutina local · '+day,'','EpiGenome · Corte fijo de 23 sondas verificado.','QuantumShield · Traslado sintético local y comprobantes verificados.','Europe PMC · '+str(len(items))+' registros nuevos para el índice local entre los últimos 50 resultados. Requieren revisión humana. No son validaciones.','']
  for uid,title in items:
   clean=''.join(c if c.isalnum() or c in ' .,()-' else ' ' for c in title)
   lines.append('- '+uid+' · '+clean)
  data='\n'.join(lines)+'\n'
  if not report.exists():
   tmp=report.with_suffix('.fase8.tmp')
   tmp.write_text(data,encoding='utf8');tmp.rename(report)
  if report.read_text(encoding='utf8')!=data:raise ValueError('Informe diferente')
 else:sys.exit(1)
with open('Monitorizacion/fase8.lock','a+b') as lock:
 lock.seek(0)
 try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 except OSError:sys.exit(0)
 try:run()
 except Exception as e:note('Error '+type(e).__name__);raise
