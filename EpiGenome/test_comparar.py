import unittest
from decimal import Decimal
from comparar_mgmt import cargar, contrastes, informe

class Comparar(unittest.TestCase):
    def test_diferencias_y_unidades(self):
        self.assertEqual(contrastes(cargar('resumen.json')['hegi']),[Decimal('6.4'),Decimal('0.9')])
        self.assertEqual(contrastes(cargar('perry_2017.json')),[Decimal('5.8'),Decimal('2.1')])
        self.assertIn("0,08",informe())
    def test_orden(self):
        p=cargar('perry_2017.json')
        p['grupos'].reverse()
        self.assertEqual(contrastes(p)[0],Decimal('5.8'))
    def test_tamanos(self):
        p=cargar('perry_2017.json')
        p['evaluables']+=1
        with self.assertRaises(ValueError):contrastes(p)
if __name__=='__main__':unittest.main()
