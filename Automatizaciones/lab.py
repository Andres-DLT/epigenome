import datetime as dt, time, sqlite3, os, subprocess, logging, sys, hashlib, zipfile, json, threading
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import secrets
import acceso
PORT=8875 if sys.argv[1:]==["prueba"] else 8765
import psutil
root=Path(__file__).resolve().parents[1]
os.chdir(root)
log=Path('Monitorizacion/errores.log')
logging.basicConfig(filename=log,encoding='utf8',format='%(asctime)s %(message)s')
db=Path('Experimentos/piloto.sqlite')
reports=Path('Informes')
now=dt.datetime.now
def save(p,s):
    tmp=p.with_suffix('.'+secrets.token_hex(5)+'.tmp')
    tmp.write_text(s,encoding='utf8')
    tmp.replace(p)
from contextlib import contextmanager
@contextmanager
def connect():
    c=sqlite3.connect(db,timeout=10)
    c.row_factory=sqlite3.Row
    try:
        with c:yield c
    finally:c.close()
def init():
    with connect() as c:
        c.execute('create table if not exists muestras(t integer primary key,cpu real,ram real,libre real,zona real,red integer,paso integer,segundos real,ok integer)')
def temp():
    try:
        out=subprocess.check_output(['powershell.exe','-NoProfile','-NonInteractive','-Command',
            "(Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation -ErrorAction Stop | Where-Object Name -eq '\\_TZ.TZ01').HighPrecisionTemperature"],timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
        v=round(int(out)/10-273.15,1)
        if 0<v<120:return v
        raise ValueError(v)
    except Exception: logging.exception('Sin lectura TZ01')
def sample():
    z=temp()
    t=int(time.time())
    b=psutil.sensors_battery()
    cpu=psutil.cpu_percent(interval=1)
    ram=psutil.virtual_memory().percent
    free=round(psutil.disk_usage(str(root)).free/2**30,2)
    ac=int(bool(b and b.power_plugged))
    with connect() as c:
        prev=c.execute('select * from muestras order by t desc limit 1').fetchone()
        n,secs=(prev['paso'],prev['segundos']) if prev else (0,0)
        good=bool(ac and z is not None and z<60 and cpu<85 and ram<85 and free>20)
        if good and n<120:
            # Control determinista sobre datos sintéticos
            if sum(i*i for i in range(100000))!=333328333350000: raise ArithmeticError('Control fallido')
            if prev and prev['ok'] and 0<t-prev['t']<=90:
                secs+=t-prev['t']
            n=min(120,int(secs//60))
        c.execute('insert into muestras values(?,?,?,?,?,?,?,?,?)',(t,cpu,ram,free,z,ac,n,secs,int(good)))
    return n
def report():
    import cola
    d=now().date()
    with connect() as c:
        for label,start in [('Diario',d),('Semanal',d-dt.timedelta(days=d.weekday()))]:
            row=c.execute('select count(*),avg(cpu),max(cpu),max(ram),min(libre),min(zona),max(zona),count(zona),sum(1-ok),max(paso) from muestras where t>=?',(dt.datetime.combine(start,dt.time()).timestamp(),)).fetchone()
            if row[0]:
                save(reports/f'{label}-{start}.md',f"""# {label} desde {start}
Actualizado el {now():%F %T} (hora local). Periodo parcial.
{row[0]} muestras. CPU media {row[1]:.1f} %, máxima observada {row[2]} %. RAM máxima {row[3]} %. Disco libre mínimo {row[4]} GiB.
TZ01 entre {row[5]} y {row[6]} °C ({row[7]} lecturas). Sensor de zona, sin identificación del núcleo.
Muestras fuera de condiciones {row[8]}. Avance acumulado {row[9]}/120 minutos válidos.
Prueba ligera de continuidad. Revisar interrupciones y temperatura de CPU antes de ampliar.

## Cola de validaciones
{cola.resumen(c,int(dt.datetime.combine(start,dt.time()).timestamp()))}
""")
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p):
    if digest(p)!=p.with_suffix('.sha256').read_text().split()[0]:raise ValueError('SHA-256 incorrecto')
    with zipfile.ZipFile(p) as z:
        if z.testzip():raise ValueError('CRC incorrecto')
        with sqlite3.connect(':memory:') as c:
            c.deserialize(z.read(db.as_posix()))
            if c.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('SQLite incorrecto')
def backup():
    p=Path('Respaldos')/f'Lab-{now():%Y%m%d-%H%M%S-%f}.zip'
    with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED) as z:
        for pat in ['*.md','Configurar acceso.cmd','Automatizaciones/*.py','Automatizaciones/*.html','Automatizaciones/*.ps1','Automatizaciones/*.cmd','Automatizaciones/*.css','Automatizaciones/*.js','Documentacion/*.md','Informes/*.md','IA_Local/*.md','Monitorizacion/*.log']:
            for f in root.glob(pat):
                if not f.is_symlink() and f.stat().st_size<10**7:z.write(f,f.relative_to(root))
        with connect() as c:z.writestr(db.as_posix(),c.serialize())
    p.with_suffix('.sha256').write_text(digest(p)+'  '+p.name)
    verify(p)
    save(Path('Monitorizacion/copia.txt'),p.name)
    return p
def loop():
    last=None
    while True:
        start=time.monotonic()
        try:
            n=sample()
            cola.espera.set()
            report()
            from evaluar import evaluar
            evaluar()
            key=(now().date(),n==120)
            if last!=key:
                if psutil.disk_usage(str(root)).free>20*2**30:
                    backup()
                    last=key
        except Exception:logging.exception('Ciclo interrumpido')
        time.sleep(max(2,60-(time.monotonic()-start)))
class Handler(BaseHTTPRequestHandler):
    def autorizado(self):
        import movil
        if len(self.headers.get_all('Host',[]))!=1:return False
        if self.server.server_port==8766:return movil.permitido(self.headers)
        if self.headers.get("X-Forwarded-Host") or self.headers.get("Tailscale-User-Login"):return False
        return self.headers['Host'] in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def origen(self):
        import movil
        return 'http://'+(movil.destino(self.headers) if self.server.server_port==8766 else self.headers['Host'])
    def do_POST(self):
        if not self.autorizado() or self.path not in ('/entrar','/salir','/cola','/motor10/buscar','/motor10/lectura','/motor15/pregunta','/motor15/buscar','/motor15/lectura','/motor14/pregunta','/motor14/buscar','/motor14/lectura','/motor13/pregunta','/motor13/buscar','/motor13/lectura','/motor12/pregunta','/motor12/buscar','/motor12/lectura','/motor11/pregunta','/motor11/buscar','/motor11/lectura'):return self.send_error(403)
        movil=self.server.server_port==8766
        origen=self.origen()
        if (self.headers.get_all('Origin',[])!=[origen] or
            self.headers.get_all('Content-Type',[])!=['application/json'] or
            'Transfer-Encoding' in self.headers or len(self.headers.get_all('Content-Length',[]))!=1):
            return self.send_error(403)
        sesion=acceso.verificar(self.headers,origen,movil)
        if self.path!='/entrar' and not sesion:return self.enviar(b'{}','application/json',401)
        esperado='inicio' if self.path=='/entrar' else sesion[1]
        if not secrets.compare_digest(self.headers.get('X-Laboratorio','').encode(),esperado.encode()):
            return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=(2048 if self.path=='/entrar' or self.path.startswith(('/motor10/','/motor11/','/motor12/','/motor13/','/motor14/','/motor15/')) else 256):return self.send_error(400)
            req=json.loads(self.rfile.read(size))
            if self.path=='/entrar':
                if not isinstance(req,dict) or set(req)!={'usuario','clave'}:return self.send_error(400)
                status,sid=acceso.autenticar(req['usuario'],req['clave'],origen)
                if sid and sesion:acceso.cerrar(sesion[0])
                return self.enviar(b'{}','application/json',status,acceso.cookie(sid,movil) if sid else None)
            if self.path=='/salir':
                acceso.cerrar(sesion[0])
                return self.enviar(b'{}','application/json',200,acceso.cookie('',movil))
            if self.path.startswith('/motor15/'):
                import rutas15
                return rutas15.post(self,req)
            if self.path.startswith('/motor14/'):
                import rutas14
                return rutas14.post(self,req)
            if self.path.startswith('/motor13/'):
                import rutas13
                return rutas13.post(self,req)
            if self.path.startswith('/motor12/'):
                import rutas12
                return rutas12.post(self,req)
            if self.path.startswith('/motor11/'):
                import rutas11
                return rutas11.post(self,req)
            if self.path.startswith('/motor10/'):
                import rutas10
                return rutas10.post(self,req)
            cola.ordenar(req)
            self.enviar(b'{}','application/json')
        except ValueError as ex:
            if self.path!='/cola':return self.send_error(400)
            self.enviar(json.dumps(dict(error=str(ex)[:160])).encode(),'application/json',409)
        except Exception:
            logging.error("Fallo de solicitud del panel")
            self.send_error(500)
    def do_GET(self):
        if not self.autorizado():return self.send_error(403)
        if self.path=='/entrar.js':
            return self.enviar(Path('Automatizaciones/entrar.js').read_bytes(),'text/javascript')
        sesion=acceso.verificar(self.headers,self.origen(),self.server.server_port==8766)
        if not sesion:
            if self.path!='/':return self.enviar(b'{}','application/json',401)
            body=Path('Automatizaciones/entrar.html').read_bytes()
            if not acceso.ARCHIVO.exists():
                body=body.replace(b'id="inicio"',b'id="inicio" hidden').replace(b'id="primero" hidden',b'id="primero"')
            return self.enviar(body,'text/html')
        if self.path in ('/apps/Asistente15.html','/apps/Genes15.html','/motor15/indice','/motor15/modelos'):
            import rutas15
            return rutas15.get(self)
        if self.path in ('/apps/Asistente14.html','/apps/Genes14.html','/apps/Mac14.html','/motor14/indice','/motor14/modelos'):
            import rutas14
            return rutas14.get(self)
        if self.path in ('/apps/Asistente13.html','/apps/Genes13.html','/apps/Mac13.html','/motor13/indice','/motor13/modelos'):
            import rutas13
            return rutas13.get(self)
        if self.path in ('/apps/Asistente12.html','/apps/Mac12.html','/motor12/indice','/motor12/modelos'):
            import rutas12
            return rutas12.get(self)
        if self.path in ('/apps/Asistente.html','/apps/Mac11.html','/motor11/indice','/motor11/modelos'):
            import rutas11
            return rutas11.get(self)
        if self.path in ('/apps/Descubrimiento.html','/apps/Retorno.html','/motor10/indice','/motor10/modelos'):
            import rutas10
            return rutas10.get(self)
        files={f'/r/{p.name}':p for p in reports.glob('*.md') if not p.is_symlink()}
        if self.path=='/':
            body=Path('Automatizaciones/index.html').read_bytes()
            kind='text/html'
        elif self.path in ('/centro.css','/centro.js'):
            body=(Path('Automatizaciones')/self.path[1:]).read_bytes()
            kind='text/css' if self.path.endswith('.css') else 'text/javascript'
        elif self.path in ('/apps/','/apps/index.html','/apps/EpiGenome.html','/apps/QuantumShield.html','/apps/Plan.html'):
            page=Path('Compilacion-X1')/(self.path[6:] or 'index.html')
            if page.is_symlink() or not page.is_file():return self.send_error(404)
            body=page.read_bytes()
            kind='text/html'
        elif self.path=='/datos':
            with connect() as c:
                queue=cola.estado(c)
                rows=[dict(r) for r in c.execute('select * from muestras order by t desc limit 121')]
            def read(path):
                f=Path(path)
                return f.read_text(encoding='utf8',errors='replace')[-1800:] if f.exists() else ''
            body=json.dumps(dict(rows=rows,cola=queue,token=sesion[1],movil=self.server.server_port==8766,files=sorted(files,reverse=True),errors=read(log),tasks=read('PROXIMAS_TAREAS.md'),history=read('BITACORA.md'),results=read('RESULTADOS.md'),copy=read('Monitorizacion/copia.txt'))).encode()
            kind='application/json'
        elif self.path in files:
            body=files[self.path].read_bytes()
            kind='application/octet-stream'
        else:return self.send_error(404)
        if self.path in ('/','/apps/EpiGenome.html','/apps/QuantumShield.html'):
            import rutas10
            body=rutas10.links(self.path,body)
            import rutas15
            body=rutas15.links(self.path,body)
        self.enviar(body,kind)
    def enviar(self,body,kind,status=200,cookie=None):
        self.send_response(status)
        if cookie:self.send_header('Set-Cookie',cookie)
        if status==429:self.send_header('Retry-After','60')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        scripts="'unsafe-inline'" if self.path.startswith('/apps/') else "'self'"
        self.send_header('Content-Security-Policy',f"default-src 'self'; script-src {scripts}; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*a):pass
    def setup(self):
        self.request.settimeout(4)
        super().setup()
if __name__=='__main__':
    sys.modules['lab']=sys.modules[__name__]
    try:
        if sys.argv[1:]==['backup']:print(backup())
        elif sys.argv[1:]==['verify']:verify(Path('Respaldos')/Path('Monitorizacion/copia.txt').read_text());print('OK')
        else:
            import cola
            server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
            init()
            cola.init()
            cola.reparar()
            if PORT==8765:
                try:
                    privado=ThreadingHTTPServer(('127.0.0.1',8766),Handler)
                    threading.Thread(target=privado.serve_forever,daemon=True).start()
                except OSError:logging.exception('Puerto de recepción privada no disponible')
            threading.Thread(target=cola.worker,daemon=True).start()
            psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            threading.Thread(target=loop,daemon=True).start()
            server.serve_forever()
    except Exception:
        logging.exception('Inicio o mantenimiento fallido')
        raise
