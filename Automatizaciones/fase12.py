"""Resumen diario local después de las dos rutinas. Solo metadatos públicos."""
import time,datetime,sqlite3,os,sys,hashlib,re,json,msvcrt
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root/'EpiGenome/motor10'))
from temas import etiquetas
today=datetime.date.today()
day=today.isoformat()
def db(name):
 return sqlite3.connect((root/'Experimentos'/(name+'.sqlite')).as_uri()+'?mode=ro',uri=True,timeout=4)
def log(s):
 with open('Monitorizacion/fase12.log','a',encoding='utf8') as f:f.write(datetime.datetime.now().isoformat(timespec='seconds')+' '+s+'\n')
def run():
 path=Path('Informes')/('Novedades12-'+day+'.md')
 if path.exists():return
 if Path('Monitorizacion/pausar-diaria.txt').exists():return
 with db('piloto') as c:
  t,power,z,ok=c.execute('select t,red,zona,ok from muestras order by t desc limit 1').fetchone()
  if not(0<=time.time()-t<=100 and power and ok and z is not None and z<60):return
  if c.execute('select pausa from control').fetchone()[0] or c.execute("select 1 from trabajos where estado='activo'").fetchone():return
 with db('fase8') as c:
  if c.execute('select count(*) from pasos where dia=?',(day,)).fetchone()[0]!=3:return
 with db('multi9') as c:
  if c.execute('select count(*) from operaciones9 where dia=?',(day,)).fetchone()[0]!=2:return
  records=c.execute("select uid,title,dia from paper where uid like 'MED-%'").fetchall()
 b=Path('EpiGenome/fase12/catalogo.json').read_bytes()
 if hashlib.sha256(b).hexdigest()!='f181d74ff8be70e27e276e928b6fb93b828afe4e95ddbb12015aa2a9ab7b8f7c':raise ValueError('Corte modificado')
 fixed={'MED-'+r['pmid'] for r in json.loads(b)}
 week=(today-datetime.timedelta(days=6)).isoformat()
 outside=[(i,t,d) for i,t,d in records if i not in fixed and re.fullmatch('MED-[0-9]{5,10}',i)]
 fresh=[(i,t,d) for i,t,d in outside if d==day]
 prior=[(i,t,d) for i,t,d in outside if week<=d<=day]
 dual=lambda t:{'A','C'}<=set(etiquetas(t))
 genes=lambda t:bool(re.search(r'\b(?:sfrp-?1|tmeff-?2)\b',t,re.I))
 lines=['# EpiGenome · Vigilancia bibliográfica · '+day,'',f'De {len(records)} registros MED del índice vivo, {len(outside)} están fuera del corte F12. Hoy se incorporaron {len(fresh)} de esos registros al índice vivo. En los últimos siete días naturales se incorporaron {len(prior)}. El periodo puede ser parcial. Las fechas corresponden a la adquisición local.','',f'Entre las entradas de hoy, {sum(dual(t) for _,t,_ in fresh)} títulos combinan términos de edad y cáncer y {sum(genes(t) for _,t,_ in fresh)} mencionan SFRP1 o TMEFF2. La coincidencia es textual. Requiere cotejo de fechas, resúmenes y estado editorial antes de incorporar un estudio.','', '## Prioridad de lectura de hoy','']
 for i,t,d in sorted(fresh,key=lambda r:(-int(dual(r[1])),-int(genes(r[1])),r[0]))[:15]:
  clean=''.join(x if x.isalnum() or x in ' -.,()' else ' ' for x in t)[:300]
  lines.append('- [PMID '+i[4:]+'](https://pubmed.ncbi.nlm.nih.gov/'+i[4:]+'/) · '+clean)
 if not fresh:lines.append('Sin entradas MED nuevas fuera del corte. Continúa la revisión del listado EpiGenome-Catalogo12.csv.')
 lines+=['','QuantumShield · Las verificaciones sintéticas previas del día terminaron. No se deduce una recuperación física.']
 tmp=path.with_suffix('.tmp12')
 tmp.write_text('\n'.join(lines)+'\n',encoding='utf8')
 tmp.rename(path)
 log('Informe emitido · nuevos '+str(len(fresh)))
if __name__=='__main__':
 with open('Monitorizacion/fase12.lock','a+b') as f:
  f.seek(0)
  try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:sys.exit(0)
  try:run()
  except Exception as e:log('Error '+type(e).__name__);raise
