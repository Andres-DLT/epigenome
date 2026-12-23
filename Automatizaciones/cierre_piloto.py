"""Revisar el piloto terminado y probar recuperación sin escribir en la base viva."""
from pathlib import Path
from contextlib import closing
from datetime import datetime
from statistics import mean
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sqlite3
import lab

def comprobar(filas):
    if not filas or filas[-1]['paso']!=120:
        raise ValueError('Piloto incompleto')
    segundos=0
    for i,r in enumerate(filas):
        if not r['ok'] or not r['red'] or r['zona'] is None:
            raise ValueError('Hay datos ausentes o pausas que requieren revisión.')
        if i:
            dt=r['t']-filas[i-1]['t']
            if not 0<dt<=90:raise ValueError('Intervalo de muestreo irregular.')
            segundos+=dt
        if segundos!=r['segundos'] or r['paso']!=min(segundos//60,120):
            raise ValueError('No coinciden tiempos y contadores.')
    return segundos

def cargar(c):
    c.row_factory=sqlite3.Row
    filas=c.execute("SELECT * FROM muestras WHERE t <= (SELECT min(t) FROM muestras WHERE paso=120) ORDER BY t").fetchall()
    jobs=c.execute("SELECT id,tipo,estado,paso,salidas FROM trabajos WHERE fin<=? ORDER BY id",(filas[-1]['t'],)).fetchall() if filas else []
    return filas,jobs

def revisar():
    with lab.connect() as c:
        filas,jobs=cargar(c)
    segundos=comprobar(filas)
    if {r['tipo'] for r in jobs if r['estado']=='completado' and r['paso']==2}!={'epi','qs'} or any(r['estado']=='fallido' for r in jobs):
        raise ValueError('Validaciones pendientes o fallidas.')
    copia=Path('Respaldos')/Path('Monitorizacion/copia.txt').read_text().strip()
    lab.verify(copia)
    with TemporaryDirectory() as tmp,ZipFile(copia) as z:
        archivo=Path(tmp)/"recuperado.sqlite"
        archivo.write_bytes(z.read(lab.db.as_posix()))
        with closing(sqlite3.connect(archivo.as_uri()+'?mode=ro',uri=True)) as c:
            if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or cargar(c)!=(filas,jobs):
                raise ValueError('No coincide el contenido recuperado.')
        for job in jobs:
            name=f"Informes/Experimento-{job['id']:04d}.md"
            if z.read(name)!=Path(name).read_bytes():raise ValueError('Informe distinto en copia.')
    a,b=[datetime.fromtimestamp(r['t']) for r in (filas[0],filas[-1])]
    informe=f"""# Cierre de la prueba ligera de la X1
Revisión del {datetime.now():%d/%m/%Y a las %H:%M}. La prueba de continuidad terminó correctamente. La prueba de 24 horas sigue bloqueada por falta de temperatura de CPU y de validación de la carga prevista.

## Medición
Desde {a:%d/%m/%Y %H:%M:%S} hasta {b:%d/%m/%Y %H:%M:%S}, hora local.
- {len(filas)} muestras y {segundos} segundos válidos. Sin pausas ni intervalos mayores de 90 segundos.
- CPU media de las muestras {mean(r['cpu'] for r in filas):.1f} %, máximo observado {max(r['cpu'] for r in filas)} %. RAM máxima {max(r['ram'] for r in filas)} %.
- Mínimo libre en C de {min(r['libre'] for r in filas):.2f} GiB. Alimentación externa en todas las muestras.
- Zona TZ01 entre {min(r['zona'] for r in filas)} y {max(r['zona'] for r in filas)} °C. Este rango corresponde a una zona de Windows. El muestreo no detecta todos los picos y no mide consumo eléctrico en vatios.

## Recuperación independiente de la base
Restaurada una copia en una carpeta temporal y abierta en modo de solo lectura. Comparación exacta de las muestras, {len(jobs)} trabajos terminados durante el piloto y sus informes frente al original. SHA-256, CRC e integridad SQLite correctos. La copia sigue en el disco de origen.

Archivo {copia.name}
SHA-256 {lab.digest(copia)}

## Siguiente ensayo
Antes de iniciar las 24 horas hay que identificar un sensor fiable del procesador, definir límites según el fabricante y probar de forma supervisada una carga representativa. Registrar en una base distinta 1440 minutos válidos. Revisar las pausas y el historial de errores, y probar otra restauración al finalizar. No se programó el arranque.
"""
    lab.save(lab.reports/'Cierre-piloto.md',informe)
    print(informe)

if __name__=='__main__':revisar()
