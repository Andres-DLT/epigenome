"""Arranca una copia aislada con contraseña aleatoria, sin iniciar tareas ni acceder a la cuenta real."""
import os, secrets, shutil, site, sys, tempfile, threading, time
from pathlib import Path
from contextlib import contextmanager
site.addsitedir(str(Path(sys.base_prefix)/'Lib'/'site-packages'))

@contextmanager
def entorno():
    anterior=Path.cwd()
    raiz=Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as d:
        try:
            tmp=Path(d)
            shutil.copytree(raiz/'Automatizaciones',tmp/'Automatizaciones',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(raiz/'Compilacion-X1',tmp/'Compilacion-X1')
            for folder in ['Monitorizacion','Experimentos','Informes','Respaldos']:(tmp/folder).mkdir()
            sys.path.insert(0,str(tmp/'Automatizaciones'))
            import lab,acceso,cola
            assert lab.root==tmp
            acceso.ARCHIVO=tmp/'ejemplo.dpapi'
            lab.cola=cola
            lab.init();cola.init()
            with lab.connect() as db:
                db.execute('INSERT INTO muestras VALUES(?,4,34,530,37,1,120,7200,1)',(int(time.time()),))
            (tmp/'Informes/Piloto-X1.md').write_text('ensayo local')
            with lab.ThreadingHTTPServer(('127.0.0.1',0),lab.Handler) as s:
                lab.PORT=s.server_port
                t=threading.Thread(target=s.serve_forever,daemon=True)
                t.start()
                try:yield f'http://127.0.0.1:{lab.PORT}',acceso,secrets.token_urlsafe(24)
                finally:s.shutdown();t.join()
        finally:
            os.chdir(anterior)
            import logging
            logging.shutdown()

def entrar(page,url,pw):
    page.goto(url)
    page.fill('#usuario','prueba')
    page.fill('#clave',pw)
    page.click('button[type=submit]')
    page.wait_for_selector('#nuevo:enabled',timeout=7500)

