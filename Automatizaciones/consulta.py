"""Consulta de solo lectura para el titular de la X1. Sin acceso web."""
from pathlib import Path
from contextlib import closing
import sqlite3,datetime as dt
root=Path(__file__).resolve().parents[1]
with closing(sqlite3.connect((root/'Experimentos/piloto.sqlite').as_uri()+'?mode=ro',uri=True)) as c:
    c.row_factory=sqlite3.Row
    m=c.execute('SELECT * FROM muestras ORDER BY t DESC LIMIT 1').fetchone()
    pausa=c.execute('SELECT pausa FROM control').fetchone()[0]
    jobs=c.execute('SELECT id,tipo,estado,paso,error FROM trabajos ORDER BY id DESC LIMIT 5').fetchall()
t=dt.datetime.fromtimestamp(m['t'])
print('Muestra local',t,'atrasada' if (dt.datetime.now()-t).total_seconds()>100 else 'reciente')
print('Minutos válidos',m['paso'],'de 120. CPU',m['cpu'],'% RAM',m['ram'],'% C libre',m['libre'],'GiB TZ01',m['zona'],'°C')
print('Corriente',bool(m['red']),'condiciones válidas',bool(m['ok']),'registro de errores con entradas',bool((root/'Monitorizacion/errores.log').stat().st_size))
print('Copia verificada',(root/'Monitorizacion/copia.txt').read_text().strip())
print('Cola:', 'pausada' if pausa else 'esperando condiciones' if not m['ok'] or (dt.datetime.now()-t).total_seconds()>90 else 'habilitada')
for j in jobs:
    print('#'+str(j['id']),{'epi':'EpiGenome','qs':'QuantumShield'}.get(j['tipo'],j['tipo']),j['estado'],str(j['paso'])+'/2',j['error'])
