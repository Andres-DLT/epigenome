from unittest.mock import patch
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import lab,os
from evaluar import evaluar
with TemporaryDirectory() as temp:
    os.chdir(temp)
    try:
        for name in ['Monitorizacion','Experimentos','Respaldos','Informes']:lab.Path(name).mkdir()
        lab.init()
        with patch.object(lab,'temp',return_value=39) as z,patch.object(lab.psutil,'sensors_battery',return_value=SimpleNamespace(power_plugged=True)) as b,patch.object(lab.psutil,'cpu_percent',return_value=10),patch.object(lab.psutil,'virtual_memory',return_value=SimpleNamespace(percent=40)),patch.object(lab.psutil,'disk_usage',return_value=SimpleNamespace(free=100*2**30)),patch.object(lab.time,'time') as t:
            t.return_value=1700000000
            assert lab.sample()==0
            t.return_value+=60
            assert lab.sample()==1
            t.return_value+=500
            assert lab.sample()==1
            z.return_value=None
            t.return_value+=60
            assert lab.sample()==1
            z.return_value=39
            b.return_value.power_plugged=False
            t.return_value+=60
            assert lab.sample()==1
            b.return_value.power_plugged=True
            for i in range(121):
                t.return_value+=60
                result=lab.sample()
            assert result==120
            assert 'Huecos mayores de 90 s 1' in evaluar()
        p=lab.backup()
        with p.open('ab') as out:out.write(b'x')
        try:lab.verify(p)
        except ValueError:pass
        else:raise AssertionError('Alteración no detectada')
    finally:os.chdir(lab.root)
print('OK · pausa, reanudación, límite, evaluación, respaldo y detección de alteración')
