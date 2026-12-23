"""Rutas F14 detrás de los mismos controles de sesión, origen y token del panel."""
from pathlib import Path
import json,sys,functools,threading
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'EpiGenome/fase14'
gate=threading.Lock()
@functools.lru_cache(maxsize=1)
def engine():
 sys.path.insert(0,str(BASE))
 import motor14
 return motor14
def safe_file(path):
 if not path.is_file() or path.is_symlink():raise ValueError()
 return path.read_bytes()
def respond(h,obj,status=200):h.enviar(json.dumps(obj,ensure_ascii=False).encode(),'application/json',status)
def get(h):
 try:
  if h.path=='/apps/Genes14.html':return h.enviar(safe_file(BASE/'genes.html'),'text/html')
  if h.path=='/apps/Asistente14.html':return h.enviar(safe_file(BASE/'asistente.html'),'text/html')
  if h.path=='/apps/Mac14.html':return h.enviar(safe_file(ROOT/'Informes/QuantumShield-Mac14.html'),'text/html')
  if h.path=='/motor14/indice':
   with gate:r=engine().panel()
   return respond(h,r)
  if h.path=='/motor14/modelos':return respond(h,engine().providers.public())
  return h.send_error(404)
 except Exception:return respond(h,{'error':'No se pudo abrir el recurso. Revisa la configuración y las huellas.'},503)
def post(h,req):
 try:
  if h.path=='/motor14/pregunta':return respond(h,engine().ask(req))
  if h.path=='/motor14/lectura':return respond(h,engine().read(req))
  if h.path=='/motor14/buscar':return respond(h,engine().search(req))
  return h.send_error(404)
 except (TypeError,ValueError):return respond(h,{'error':'Solicitud no válida. Comprueba el artículo y el modelo.'},400)
 except Exception:return respond(h,{'error':'La operación local no se completó.'},503)
def links(path,body):
 # Compatibilidad con las recompilaciones diarias de la fase 9.
 if path=='/':
  prefix=b'<main class="shell">'
  items=[('Genes14','EpiGenome · Mapa de genes'),('Asistente14','EpiGenome · Asistente · 5.000 publicaciones'),('Mac14','QuantumShield · Enlace firmado F14')]
 elif path=='/apps/EpiGenome.html':
  prefix=b'<main class="wrap">'
  items=[('Genes14','EpiGenome · Mapa de genes'),('Asistente14','Abrir asistente · 5.000 artículos')]
 elif path=='/apps/QuantumShield.html':
  prefix=b'<main class="wrap">'
  if prefix not in body:prefix=body[body.index(b'<main'):body.index(b'>',body.index(b'<main'))+1]
  items=[('Mac14','Verificar retorno firmado · F14')]
 else:return body
 nav='<div style="display:flex;flex-wrap:wrap;gap:10px;margin:18px 0">'+''.join('<a href="/apps/'+k+'.html" style="font:600 14px system-ui;border-radius:10px;text-decoration:none;padding:14px 15px;background:#14564f;color:white">'+v+' ↗</a>' for k,v in items)+'</div>'
 return body.replace(prefix,prefix+nav.encode(),1)
