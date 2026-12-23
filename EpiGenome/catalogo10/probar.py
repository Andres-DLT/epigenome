"""Comprobación independiente del catálogo de 500 PMID desde las instantáneas locales."""
from pathlib import Path
from unittest import TestCase,main
from collections import Counter
import json,csv,re,unicodedata,hashlib,sys
sys.dont_write_bytecode=True
import construir as c
def load(file):return json.loads((c.HERE/file).read_text(encoding='utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def key(s):
 return ''.join(ch for ch in unicodedata.normalize('NFKD',s).casefold() if ch.isalnum())
class Pruebas(TestCase):
 @classmethod
 def setUpClass(cls):
  cls.meta=load('manifest.json')
  cls.rows=load('catalogo.json')
  cls.raw=[load(p.relative_to(c.HERE)) for p in sorted((c.HERE/'cortes').glob('*.json'))]
 def test_a_integridad(self):
  self.assertEqual(digest(c.HERE/'catalogo.json'),'ea142f7d2929d964ee9200b1e6e56280026d17f69d9d557ccf684de68e5601f1')
  self.assertEqual(digest(c.HERE/'catalogo.json'),self.meta['catalogueSha256'])
  for name,value in self.meta['files'].items():self.assertEqual(digest(c.HERE/name),value)
  self.assertEqual(len(self.raw),15)
  for snap in self.raw:
   self.assertEqual(snap['endpoint'],'https://www.ebi.ac.uk/europepmc/webservices/rest/search')
   self.assertRegex(snap['responseSha256'],r'^[0-9a-f]{64}$')
   self.assertEqual(len(snap['rows']),snap['pageSize'])
 def test_b_unicidad(self):
  ids=[x['pmid'] for x in self.rows]
  self.assertEqual(len(ids),500);self.assertEqual(len(set(ids)),500)
  self.assertEqual(len({key(x['title']) for x in self.rows}),500)
  dois=[x['doi'].casefold() for x in self.rows if x['doi']]
  self.assertEqual(len(dois),498);self.assertEqual(len(set(dois)),498)
  self.assertEqual(Counter(x['group'] for x in self.rows),dict(F9=121,CA=147,GEN=56,CAN=40,AGE=40,NEU=32,MET=32,AMB=32))
 def test_c_calidad(self):
  originals={}
  for snap in self.raw:
   for x in snap['rows']:originals.setdefault(x['id'],x)
  self.assertEqual(len(originals),692)
  for x in self.rows:
   i=x['pmid']
   self.assertRegex(i,r'^\d{5,10}$');self.assertIn(i,originals)
   self.assertEqual(x['source'],'Europe PMC · MED');self.assertEqual(originals[i]['source'],'MED')
   self.assertEqual(x['pubType'],originals[i]['types'])
   self.assertLessEqual(x['firstPublicationDate'],'2026-12-21')
   self.assertEqual(x['firstPublicationDate'],originals[i]['date'])
   self.assertEqual(x['year'],int(x['firstPublicationDate'][:4]))
   self.assertEqual(x['url'],'https://pubmed.ncbi.nlm.nih.gov/'+i+'/')
   self.assertEqual(x['title'],c.string(originals[i]['title']))
   self.assertEqual(x['abstract'],c.string(originals[i]['abstract']))
   self.assertGreaterEqual(len(x['abstract']),120)
   self.assertGreaterEqual(len(x['title']),10)
   self.assertTrue(x['journal'])
   self.assertNotRegex(x['title']+x['abstract'],r'</?[a-zA-Z][^<>]{0,32}>|&[a-z#0-9]+;')
   self.assertNotRegex(' '.join(x['pubType']).lower(),r'retract|expression.of.concern|editorial|case report|letter|erratum|correction')
  self.assertEqual(sum('Review' in x['pubType'] for x in self.rows),155)
 def test_d_cobertura(self):
  keep={x['pmid'] for x in self.rows}
  seen={x['pmid'] for s in self.raw for x in s['rows']}
  blocked=set(self.meta['excluded'])
  rest=set(self.meta['outOfQuota'])
  self.assertFalse(keep&blocked or keep&rest or blocked&rest)
  self.assertEqual(keep|blocked|rest,seen)
  self.assertTrue({'32430683','42965043','43024197','43210976'}<=blocked)
  old={x['uid'] for x in load('previos.json')}
  pending={x['uid'] for x in load('pendientes.json')}
  self.assertEqual(len(old),127)
  self.assertEqual(pending,old-{'MED-'+i for i in keep})
  self.assertEqual(sum(v.startswith('PPR-') for v in pending),4)
  self.assertEqual(len(pending),6)
 def test_e_exportacion(self):
  with (c.OUT/'EpiGenome-Catalogo10.csv').open(encoding='utf-8-sig',newline='') as f:
   data=list(csv.reader(f,delimiter=';'))
  self.assertEqual(len(data),501)
  self.assertFalse(any(cell.lstrip().startswith(('=','+','@','-')) for row in data for cell in row))
  self.assertTrue(all(len(row)==7 for row in data))
  self.assertEqual([x[0] for x in data[1:]],[x['pmid'] for x in self.rows])
 def test_f_controles(self):
  ok=next(x for s in self.raw for x in s['rows'] if x['pmid']==self.rows[0]['pmid'])
  for changes in ({'source':'PPR'},{'abstract':''},{'types':['Journal Article','Retracted Publication']},{'date':'2030-01-01'},{'doi':'dato no valido'}):
   self.assertIsInstance(c.clean(dict(ok,**changes),'F9'),str)
  self.assertEqual(c.string('p < 0.05 <i>SFRP1</i> &amp; DNA'),'p < 0.05 SFRP1 & DNA')
 def test_g_reconstruccion(self):
  c.build()
  self.assertEqual(digest(c.HERE/'catalogo.json'),self.meta['catalogueSha256'])
if __name__=='__main__':main(verbosity=2)
