"""Ensayos aislados con una base temporal y una identidad ficticia."""
import os, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
from email.message import Message
from types import SimpleNamespace
import lab,cola,movil

class TestCola(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        for carpeta in ['Monitorizacion','Experimentos','Informes','Respaldos']:Path(carpeta).mkdir()
        lab.init()
        cola.init()
        with lab.connect() as c:
            c.execute("INSERT INTO muestras VALUES(?,8,36,500,38,1,0,0,1)",(int(time.time()),))
        for nombre,dato in [('sensors_battery',SimpleNamespace(power_plugged=True)),('virtual_memory',SimpleNamespace(percent=22)),('disk_usage',SimpleNamespace(free=500*2**30))]:
            p=patch.object(cola.psutil,nombre,return_value=dato)
            p.start();self.addCleanup(p.stop)
    def tearDown(self):
        os.chdir(lab.root)
        self.tmp.cleanup()
    def add(self,tipo):
        cola.ordenar({'accion':'agregar','tipo':tipo})
    def status(self):
        with lab.connect() as c:return cola.estado(c)
    def test_rutina(self):
        d=cola.datetime(2026,12,21,9)
        cola.programar(d.replace(hour=8))
        self.assertFalse(self.status()['trabajos'])
        cola.ordenar(dict(accion='pausar'))
        cola.programar(d)
        self.assertFalse(self.status()['trabajos'])
        cola.ordenar(dict(accion='reanudar'))
        cola.programar(d)
        cola.init()
        for i in (1,2):cola.ordenar(dict(accion='cancelar',id=i))
        cola.programar(d)
        self.assertEqual(len(self.status()['trabajos']),2)
        cola.programar(d.replace(day=22))
        self.assertEqual(len(self.status()['trabajos']),4)
    def test_validacion(self):
        for t in ['externo',[],None]:
            with self.assertRaises(ValueError):self.add(t)
        self.add('epi')
        with self.assertRaises(ValueError):self.add('epi')
        self.add('qs')
        cola.ordenar(dict(accion='pausar'))
        cola.init()
        self.assertIsNone(cola.tomar())
        cola.ordenar(dict(accion='cancelar',id=1))
        cola.ordenar(dict(accion='reanudar'))
        self.assertEqual(cola.tomar()['tipo'],'qs')
        self.assertIsNone(cola.tomar())
    def test_puntos_de_control(self):
        self.add('epi')
        with patch.object(cola,'ejecutar',return_value='simulación'):
            cola.procesar(cola.tomar())
            r=cola.tomar()
            self.assertEqual(r["paso"],1)
            cola.init()
            r=cola.tomar()
            self.assertEqual((r["paso"],r["recuperado"]),(1,1))
            cola.procesar(r)
        self.assertEqual(self.status()['trabajos'][0]['estado'],'completado')
        informe=lab.reports/cola.enlace(r["id"])
        self.assertTrue(informe.exists())
        informe.unlink()
        cola.reparar()
        self.assertIn('simulación',informe.read_text(encoding='utf8'))
        lab.verify(lab.backup())
    def test_fallo(self):
        self.add('qs')
        self.add('epi')
        with patch.object(cola,'ejecutar',side_effect=RuntimeError('simulación')),patch.object(cola.logging,'exception'):
            cola.procesar(cola.tomar())
        self.assertTrue(self.status()['pausa'])
        self.assertEqual(self.status()['trabajos'][1]['estado'],'fallido')
        self.assertIsNone(cola.tomar())
    def test_limites(self):
        self.add('epi')
        with patch.object(cola,'ahora',return_value=int(time.time())+120):
            self.assertIsNone(cola.tomar())
        with patch.object(cola.psutil,'sensors_battery',return_value=SimpleNamespace(power_plugged=False)):
            self.assertIsNone(cola.tomar())
        with lab.connect() as c:c.execute("UPDATE muestras SET ok=0,zona=65")
        self.assertIsNone(cola.tomar())
    def test_movil(self):
        marca=Path('Monitorizacion/test.local')
        h=Message()
        h['Host']='100.64.1.2:8780'
        h['X-Forwarded-Host']=h['Host']
        with patch.object(movil,'MARCA',marca),patch.object(movil,'actual',return_value=('ejemplo@example.org',h['Host'],'abc')):
            self.assertFalse(movil.permitido(h))
            marca.write_text('abc')
            self.assertFalse(movil.permitido(h))
            h['Tailscale-User-Login']='otra@example.org'
            self.assertFalse(movil.permitido(h))
            h.replace_header('Tailscale-User-Login','ejemplo@example.org')
            self.assertTrue(movil.permitido(h))
            h['Tailscale-User-Login']='otra@example.org'
            self.assertFalse(movil.permitido(h))

if __name__=='__main__':unittest.main(verbosity=2)
