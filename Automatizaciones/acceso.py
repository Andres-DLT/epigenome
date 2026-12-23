"""Cuenta única del panel. Sin registro web ni contraseñas recuperables."""
from pathlib import Path
from http.cookies import SimpleCookie, CookieError
from collections import deque
import hashlib, hmac, json, os, re, secrets, threading, time
import win32crypt

ARCHIVO=Path(os.environ["LOCALAPPDATA"])/"LaboratorioX1"/"panel.v1.dpapi"
DURACION=3600
lock=threading.RLock()
sesiones={}
intentos=deque()
comprobando=threading.BoundedSemaphore(1)

def derivar(clave,sal):
    return hashlib.scrypt(clave.encode('utf8'),salt=sal,n=2**17,r=8,p=1,maxmem=192*1024**2,dklen=32)

def guardar(usuario,clave,*,reemplazar=False):
    if not re.fullmatch(r'[a-zA-Z0-9._-]{3,40}',usuario):
        raise ValueError('Usa de 3 a 40 letras sin acentos, números, puntos, guiones o guiones bajos.')
    if not 15<=len(clave)<=128 or len(clave.strip())<15:
        raise ValueError('Elige una frase de 15 a 128 caracteres.')
    sal=secrets.token_bytes(16)
    cuenta={'usuario':usuario,'sal':sal.hex(),'hash':derivar(clave,sal).hex()}
    sobre=win32crypt.CryptProtectData(json.dumps(cuenta).encode(),'Laboratorio X1',None,None,None,1)
    ARCHIVO.parent.mkdir(parents=True,exist_ok=True)
    tmp=ARCHIVO.with_suffix('.'+secrets.token_hex(10)+'.tmp')
    with tmp.open('xb') as f:f.write(sobre)
    try:
        if reemplazar:tmp.replace(ARCHIVO)
        else:tmp.rename(ARCHIVO) # En Windows no sobrescribe el destino
    finally:tmp.unlink(missing_ok=True)

def leer():
    try:
        sobre=ARCHIVO.read_bytes()
        datos=json.loads(win32crypt.CryptUnprotectData(sobre,None,None,None,1)[1])
        return hashlib.sha256(sobre).digest(),datos
    except Exception:
        return None,None

def autenticar(usuario,clave,origen):
    if not comprobando.acquire(blocking=False):return 429,None
    try:
        ahora=time.monotonic()
        while intentos and ahora-intentos[0]>=60:intentos.popleft()
        if len(intentos)>=5:return 429,None
        intentos.append(ahora)
        version,datos=leer()
        if datos is None:return 401,None
        if not isinstance(usuario,str) or not isinstance(clave,str) or len(usuario)>40 or len(clave)>128:return 401,None
        v=derivar(clave,bytes.fromhex(datos['sal']))
        if not (hmac.compare_digest(v.hex(),datos['hash']) & hmac.compare_digest(usuario.encode(),datos['usuario'].encode())):
            return 401,None
        intentos.clear()
        sid=secrets.token_urlsafe(32)
        with lock:
            limpiar(version)
            while len(sesiones)>=5:sesiones.pop(next(iter(sesiones)))
            sesiones[sid]=(version,origen,time.monotonic()+DURACION,secrets.token_urlsafe(32))
        return 200,sid
    finally:comprobando.release()

def limpiar(version):
    for sid,(v,_,limite,_) in list(sesiones.items()):
        if v!=version or limite<=time.monotonic():sesiones.pop(sid,None)

def nombre(movil):return 'LX1_movil' if movil else '__Host-LX1'
def cookie(sid,movil):
    return (f'{nombre(movil)}={sid}; Path=/; HttpOnly; SameSite=Strict; Max-Age={DURACION if sid else 0}'
            +('' if movil else '; Secure'))

def verificar(headers,origen,movil):
    jar=SimpleCookie()
    try:
        jar.load(headers.get('Cookie',''))
        sid=jar[nombre(movil)].value
    except (CookieError,KeyError):return None
    with lock:
        if sid not in sesiones:return None
        version,_=leer()
        limpiar(version)
        info=sesiones.get(sid)
        if info and info[1]==origen:return sid,info[3]
    return None

def cerrar(sid):
    with lock:sesiones.pop(sid,None)

