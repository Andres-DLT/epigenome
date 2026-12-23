import lab
from datetime import datetime
def evaluar():
    with lab.connect() as c:
        rows=c.execute('select * from muestras order by t').fetchall()
    if not rows:return 'Sin datos'
    end=next((i for i,r in enumerate(rows) if r['paso']==120),len(rows)-1)
    rows=rows[:end+1]
    gaps=sum(b['t']-a['t']>90 for a,b in zip(rows,rows[1:]))
    bad=sum(not r['ok'] for r in rows)
    zones=[r['zona'] for r in rows if r['zona']!=None]
    summary=f"""# Piloto X1 · evaluación
Desde {datetime.fromtimestamp(rows[0]['t'])} hasta {datetime.fromtimestamp(rows[-1]['t'])}.
Avance {rows[-1]['paso']}/120 min. Muestras {len(rows)}. Pausas por condiciones {bad}. Huecos mayores de 90 s {gaps}.
Máximo de zona TZ01 {max(zones,default='sin dato')} °C. CPU máxima muestreada {max(r['cpu'] for r in rows)} %. RAM máxima {max(r['ram'] for r in rows)} %.
{'Revisar incidencias antes de considerar estabilidad.' if gaps or bad else 'Sin pausas ni huecos detectados en estas muestras.'}
La prueba de 24 h sigue bloqueada. Falta verificar temperatura del procesador, revisar errores y validar la carga prevista.
"""
    lab.save(lab.reports/'Piloto-X1.md',summary)
    return summary
if __name__=='__main__':print(evaluar())
