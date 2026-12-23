"""Cola local de validaciones. Ninguna ruta ni comando procede del cliente."""
from datetime import datetime
from pathlib import Path
import json, logging, re, sqlite3, subprocess, sys, threading, time
import psutil
import lab

CATALOGO={
    "epi": dict(proyecto="EpiGenome", nombre="Revisión de datos agregados",
        nota="Comprueba los datos y compara los ensayos de Hegi y Perry.",
        etapas=["Contrastar datos con los valores de referencia","Generar ficha de resultados"]),
    "qs": dict(proyecto="QuantumShield",nombre="Recuperación de archivos",
        nota="Verifica el motor, QS01 y firmas ML-DSA y SLH-DSA con datos ficticios.",
        etapas=["Comprobar el motor","Recuperar 10 archivos y verificar 20 rechazos"]),
}
espera=threading.Event()
def ahora():return int(time.time())
def fecha(ts):return datetime.fromtimestamp(ts).strftime('%d/%m/%Y %H:%M:%S')

def init():
    with lab.connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS rutina(dia TEXT PRIMARY KEY,epi INTEGER,qs INTEGER);
        CREATE TABLE IF NOT EXISTS control(id INTEGER PRIMARY KEY CHECK(id=1), pausa INTEGER DEFAULT 0);
        INSERT OR IGNORE INTO control(id) VALUES(1);
        CREATE TABLE IF NOT EXISTS trabajos(
          id INTEGER PRIMARY KEY AUTOINCREMENT, tipo TEXT NOT NULL, estado TEXT NOT NULL,
          creado INTEGER NOT NULL, inicio INTEGER, fin INTEGER, paso INTEGER DEFAULT 0,
          salidas TEXT DEFAULT '[]', error TEXT DEFAULT '', recuperado INTEGER DEFAULT 0
        );
        CREATE UNIQUE INDEX IF NOT EXISTS uno_por_tipo ON trabajos(tipo)
          WHERE estado IN ('pendiente','activo');
        CREATE UNIQUE INDEX IF NOT EXISTS solo_uno ON trabajos(estado) WHERE estado='activo';
        """)
        # Solo se llama al iniciar el proceso que ya reservó el puerto local.
        c.execute("UPDATE trabajos SET estado='pendiente',recuperado=recuperado+1 WHERE estado='activo'")

def motivo(c):
    if c.execute("SELECT pausa FROM control").fetchone()[0]:return "Pausa manual"
    r=c.execute("SELECT * FROM muestras ORDER BY t DESC LIMIT 1").fetchone()
    if not r or not 0<=ahora()-r["t"]<=90:return "Falta una muestra reciente"
    if not r['red']:return "Esperando alimentación externa"
    if r["zona"] is None or r["zona"]>=60:return "Revisar la zona térmica"
    if not r["ok"]:return "Esperando recursos disponibles"
    return ""

def estado(c):
    rows=c.execute("""SELECT id,tipo,estado,creado,inicio,fin,paso,error,recuperado
          FROM trabajos ORDER BY id DESC LIMIT 60""").fetchall()
    return dict(pausa=bool(c.execute("SELECT pausa FROM control").fetchone()[0]),
        bloqueo=motivo(c), catalogo=CATALOGO, trabajos=[dict(r) for r in rows])

def ordenar(datos):
    if not isinstance(datos,dict):raise ValueError("Petición inválida")
    with lab.connect() as c:
        c.execute("BEGIN IMMEDIATE")
        accion=datos.get("accion")
        if accion=="agregar" and set(datos)=={"accion","tipo"} and isinstance(datos["tipo"],str) and datos["tipo"] in CATALOGO:
            try:
                c.execute("INSERT INTO trabajos(tipo,estado,creado) VALUES(?,'pendiente',?)",(datos["tipo"],ahora()))
            except sqlite3.IntegrityError:
                raise ValueError("Ya hay una ejecución pendiente o activa de este proyecto.")
        elif accion in ("pausar","reanudar") and len(datos)==1:
            c.execute("UPDATE control SET pausa=?",(int(accion=="pausar"),))
        elif accion=="cancelar" and set(datos)=={"accion","id"} and type(datos['id']) is int and 0<datos["id"]<2**63:
            n=c.execute("UPDATE trabajos SET estado='cancelado',fin=? WHERE id=? AND estado='pendiente'",(ahora(),datos["id"]))
            if not n.rowcount:raise ValueError("Solo se puede cancelar un trabajo en espera.")
        else:raise ValueError("Operación no disponible.")
    espera.set()

def tomar():
    with lab.connect() as c:
        c.execute("BEGIN IMMEDIATE")
        if motivo(c) or c.execute("SELECT 1 FROM trabajos WHERE estado='activo'").fetchone():return
        fila=c.execute("SELECT * FROM trabajos WHERE estado='pendiente' ORDER BY id LIMIT 1").fetchone()
        if not fila:return
        b=psutil.sensors_battery()
        if not (b and b.power_plugged) or psutil.virtual_memory().percent>=85 or psutil.disk_usage(str(lab.root)).free<=20*2**30:return
        c.execute("UPDATE trabajos SET estado='activo',inicio=coalesce(inicio,?) WHERE id=?",(ahora(),fila["id"]))
        return fila

def programar(fecha=None):
    fecha=fecha or datetime.now()
    if fecha.hour<9 or Path('Monitorizacion/pausar-diaria.txt').exists():return
    dia=fecha.date().isoformat()
    with lab.connect() as c:
        c.execute('BEGIN IMMEDIATE')
        if c.execute('SELECT 1 FROM rutina WHERE dia=?',(dia,)).fetchone() or motivo(c):return
        if c.execute("SELECT 1 FROM trabajos WHERE estado IN ('activo','pendiente')").fetchone():return
        ids=[c.execute("INSERT INTO trabajos(tipo,estado,creado) VALUES(?,'pendiente',?)",(tipo,ahora())).lastrowid for tipo in ('epi','qs')]
        c.execute('INSERT INTO rutina VALUES(?,?,?)',(dia,*ids))

def ejecutar(tipo,paso):
    if (tipo,paso)==('epi',1):
        return comando(tipo,paso)+'\n\n'+comando(tipo,2)
    if (tipo,paso)==('qs',1):
        return comando(tipo,paso)+'\n\n'+comando(tipo,2)
    return comando(tipo,paso)

def comando(tipo,paso):
    python=str(Path(sys.executable).with_name('python.exe'))
    node=r"C:\Program Files\nodejs\node.exe"
    comandos={
        ('epi',0):[python,'-I','-X','utf8','-m','unittest','discover','-s','EpiGenome','-p','test*.py'],
        ('epi',1):[python,'-I','-X','utf8','EpiGenome/resumen_x1.py'],
        ('epi',2):[python,'-I','-X','utf8','EpiGenome/comparar_mgmt.py'],
        ('qs',2):[node,'QuantumShield/firmas-x1.mjs'],
        ('qs',0):[node,'--test','--test-isolation=none','--test-reporter=tap','QuantumShield/motor.test.js'],
        ('qs',1):[node,'QuantumShield/serie-x1.mjs','verificar','Experimentos/Serie-QS01'],
    }
    proc=subprocess.run(comandos[tipo,paso],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        encoding='utf8',errors='replace',timeout=60,cwd=lab.root,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    out=proc.stdout.strip()
    if proc.returncode:
        logging.error('Prueba %s/%s interrumpida, código %s',tipo,paso,proc.returncode)
        raise RuntimeError(f"El proceso devolvió el código {proc.returncode}. Revisar la prueba local.")
    if (tipo,paso)==('epi',0):
        if "Ran 5 tests" not in out or not out.endswith("OK"):raise RuntimeError("Resultado de transcripción inesperado.")
        return "5 de 5 controles de transcripción y comparación correctos."
    if (tipo,paso)==('epi',1):
        if not out.startswith("### Glioblastoma") or len(out)>8000:raise RuntimeError("Ficha inválida.")
        return out
    if (tipo,paso)==('epi',2):
        if not out.startswith('# MGMT') or len(out)>8000:raise RuntimeError('Comparación incompleta')
        return '#'+out
    if (tipo,paso)==('qs',2):
        firmas=json.loads(out)
        if firmas['intercambios']!=2 or [r['nombre'] for r in firmas['resultados']]!=['ML-DSA-65','SLH-DSA-SHA2-128f']:
            raise RuntimeError('Serie de firmas incompleta')
        lines=['### Firmas con documentos sintéticos','Dos intercambios ML-DSA-65 correctos entre Node y noble. Tiempos de una sola firma, sin valor de referencia sostenida.']
        for r in firmas['resultados']:
            if (r['validas'],r['rechazos'])!=(1,3):raise RuntimeError('Fallo de validación de firmas')
            lines.append(f"- {r['nombre']} · una firma válida y tres rechazos esperados · {r['bytes']} bytes · {r['ms']} ms.")
        return '\n'.join(lines)
    if (tipo,paso)==('qs',0):
        if not re.search(r'^# pass 7$',out,re.M) or not re.search(r'^# fail 0$',out,re.M):raise RuntimeError("El motor no confirmó los siete casos.")
        return "7 de 7 pruebas del motor aprobadas."
    resultado=json.loads(out)
    if resultado["exactas"]!=10 or resultado["rechazos"]!=20:raise RuntimeError("La serie QS01 quedó incompleta.")
    return (f"Serie {resultado['serie']} · Node {resultado['node']}.\n\n"
            "10/10 recuperaciones exactas y 20/20 rechazos esperados con datos ficticios. "
            "Prueba local en un equipo. Siguen pendientes el segundo dispositivo y la auditoría independiente.")

def enlace(i):return f"Experimento-{i:04d}.md"

def guardar_informe(r):
    cat=CATALOGO[r['tipo']]
    texto=[f"# {cat['proyecto']} · {cat['nombre']}",f"Ejecución {r['id']} · {r['estado']} · X1",
           f"Inicio {fecha(r['inicio'])} · fin {fecha(r['fin'])} · reanudaciones {r['recuperado']}"]
    for etapa,detalle in zip(cat['etapas'],json.loads(r['salidas'])):
        texto.extend([f"## {etapa} · {detalle['duracion']:.2f} s",detalle['texto']])
    if r["error"]:texto.append(r["error"])
    lab.save(lab.reports/enlace(r['id']),'\n\n'.join(texto)+'\n')

def procesar(r):
    t=time.monotonic()
    salidas=json.loads(r["salidas"])
    error=""
    try:
        texto=ejecutar(r["tipo"],r["paso"])
        salidas.append(dict(texto=texto,duracion=time.monotonic()-t))
    except Exception as ex:
        logging.exception("Fallo en trabajo %s, etapa %s",r["id"],r["paso"]+1)
        error=str(ex) if isinstance(ex,RuntimeError) else "Fallo local. Revisar el registro antes de reanudar."
    final=bool(error) or len(salidas)==len(CATALOGO[r['tipo']]['etapas'])
    with lab.connect() as c:
        c.execute("BEGIN IMMEDIATE")
        if error:c.execute("UPDATE control SET pausa=1")
        c.execute("""UPDATE trabajos SET estado=?,paso=?,salidas=?,error=?,fin=? WHERE id=?""",
             ("fallido" if error else "completado" if final else "pendiente",len(salidas),json.dumps(salidas),
              error,ahora() if final else None,r["id"]))
        actual=c.execute("SELECT * FROM trabajos WHERE id=?",(r["id"],)).fetchone()
    if final:guardar_informe(actual)

def reparar():
    with lab.connect() as c:
        for r in c.execute("SELECT * FROM trabajos WHERE estado IN ('completado','fallido')"):
            if not (lab.reports/enlace(r["id"])).exists():guardar_informe(r)

def resumen(c,desde):
    fil=c.execute("""SELECT tipo,estado,count(*) n FROM trabajos
        WHERE coalesce(fin,creado)>=? GROUP BY tipo,estado""",(desde,)).fetchall()
    return "\n".join(f"- {CATALOGO[r['tipo']]['proyecto']} · {r['estado']} · {r['n']}" for r in fil) or "Sin trabajos en este periodo."

def worker():
    while True:
        try:
            programar()
            r=tomar()
            if r is not None:
                procesar(r)
                continue
        except Exception:
            logging.exception("Incidencia del gestor de trabajos")
            with lab.connect() as c:
                c.execute("UPDATE control SET pausa=1")
                c.execute("UPDATE trabajos SET estado='pendiente',recuperado=recuperado+1 WHERE estado='activo'")
        espera.wait(15)
        espera.clear()

