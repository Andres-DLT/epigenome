"""Acceso privado por Tailscale Serve. Activación local explícita tras login."""
from pathlib import Path
import hashlib, hmac, ipaddress, json, subprocess, time
from urllib.parse import unquote
from functools import lru_cache

TS=Path(r"C:\Program Files\Tailscale\tailscale.exe")
MARCA=Path(__file__).resolve().parents[1]/'Monitorizacion'/'movil.local'
DESTINO="http://127.0.0.1:8766"
PUERTO=8780

def cli(*args):
    p=subprocess.run([str(TS),*args],timeout=12,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:raise RuntimeError("Revisa la sesión de Tailscale en la X1.")
    return p.stdout.decode('utf8')

def perfil():
    s=json.loads(cli("status","--json"))
    if s["BackendState"]!="Running" or not s["Self"].get("Online"):
        raise RuntimeError("Inicia sesión en Tailscale en la X1 y vuelve a ejecutar la activación.")
    user=s['User'][str(s['Self']['UserID'])]['LoginName']
    ip=next(ip for ip in s['Self']['TailscaleIPs'] if ipaddress.ip_address(ip) in ipaddress.ip_network('100.64.0.0/10'))
    if not user or not s['Self']['ID']:raise RuntimeError("No se pudo identificar al titular.")
    marca=hashlib.sha256((s["Self"]["ID"]+"|"+user).encode()).hexdigest()
    return user, f"{ip}:{PUERTO}", marca

def activar():
    user,host,marca=perfil()
    if MARCA.exists() and MARCA.read_text()!=marca:
        raise RuntimeError("Ha cambiado la cuenta o el dispositivo. Revisar el vínculo anterior.")
    config=json.loads(cli('serve','status','--json') or '{}') or {}
    if any(config.get('AllowFunnel',{}).values()):
        raise RuntimeError("Existe una publicación externa. No se modificó la configuración.")
    servicio=(config.get("TCP") or {}).get(str(PUERTO))
    if servicio:
        if not MARCA.exists() or not servicio.get("HTTP") or DESTINO not in json.dumps(config.get("Web")):
            raise RuntimeError("Puerto privado ocupado. No se reemplazó el servicio.")
    else:
        cli("serve","--bg",f"--http={PUERTO}",DESTINO)
    MARCA.write_text(marca)
    print("Con Tailscale conectado en el celular, abre http://"+host+"/")

@lru_cache(maxsize=1)
def actual(intervalo):
    return perfil()

def destino(headers):
    if len(headers.get_all("X-Forwarded-Host",[]))!=1:return ""
    return headers['X-Forwarded-Host']

def permitido(headers):
    if not MARCA.is_file():return False
    try:
        user,host,marca=actual(int(time.monotonic()/10))
        ident=headers.get_all('Tailscale-User-Login',[])
        return (destino(headers)==host and headers.get('Host') in (host,'127.0.0.1:8766')
                and len(ident)==1 and MARCA.read_text()==marca
                and hmac.compare_digest(unquote(ident[0]).encode(),user.encode()))
    except Exception:return False

if __name__=='__main__':
    try:activar()
    except Exception as ex:
        print(str(ex) if isinstance(ex,RuntimeError) else "No se pudo activar. Verifica la sesión y el servicio Tailscale.")
        raise SystemExit(1)
