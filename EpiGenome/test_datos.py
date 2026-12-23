"""Controles de transcripción. No implican replicación independiente."""
import json, unittest
from pathlib import Path
datos=json.loads((Path(__file__).parent/'datos/resumen.json').read_text(encoding='utf8'))
class Agregados(unittest.TestCase):
    def test_hegi(self):
        h=datos['hegi']
        self.assertEqual((h['total'],h['evaluables']),(573,206))
        self.assertEqual(sum(g['n'] for g in h['grupos']),206)
        self.assertEqual(len(h['grupos']),2)
        for g,ref in zip(h['grupos'],[('Metilado',46,46,15.3,21.7,[13,20.9],[17.4,30.4],.007),('No metilado',54,60,11.8,12.7,[9.7,14.1],[11.6,14.4],.06)]):
            self.assertEqual(g['n'],g['n_rt']+g['n_combinado'])
            self.assertEqual(tuple(g[k] for k in 'estado n_rt n_combinado rt combinado ic95_rt ic95_combinado p'.split()),ref)
    def test_horvath(self):
        h=datos['horvath']
        filas=[h['global'],*h['tejidos']]
        self.assertEqual(len(filas),9)
        self.assertEqual({g['panel']:(g['r'],g['error']) for g in filas},
          {'2A':(.96,3.6),'2E':(.95,3.7),'2G':(.98,1.5),'2L':(.77,12),'2M':(.86,4.6),'2N':(.89,6.7),'2O':(.87,5.2),'2P':(.70,18),'2Q':(.83,2.7)})
if __name__=='__main__':unittest.main()
