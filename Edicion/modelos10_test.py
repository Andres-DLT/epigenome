"""Pruebas locales de los contratos HTTP. No descargan modelos ni acceden a Internet."""
import sys,threading,unittest,json
from http.server import HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'EpiGenome/motor10'))
import modelos10 as m
class Dummy(BaseHTTPRequestHandler):
 def do_POST(self):
  body=json.loads(self.rfile.read(int(self.headers['Content-length'])))
  self.server.requests.append((self.path,body))
  self.send_response(302 if self.path=='/redirect' else 200)
  if self.path=='/redirect':self.send_header('Location','/chat')
  self.end_headers()
  self.wfile.write(json.dumps(self.server.answers.get(self.path,{})).encode())
 def log_message(self,*args):pass
class Test(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=s=HTTPServer(('127.0.0.1',0),Dummy)
  cls.url='http://127.0.0.1:'+str(s.server_port)+'/'
  vec=[[1,0],[-1,0],[0.9,0.1]]
  s.requests=[]
  s.answers={'/chat':{'choices':[{'message':{'content':'2'}}]},'/ollama':{'message':{'content':'2'}},'/mensajes':{'content':[{'text':'2'}]},'/respuestas':{'output':[{'content':[{'text':'2'}]}]},'/json':{'result':{'index':2}},'/embed':{'embeddings':vec},'/embeddings':{'data':[dict(index=i,embedding=vec[i]) for i in (1,0,2)]},'/rerank':{'results':[{'index':1}]},'/bad':{'result':{'index':3}}}
  cls.th=threading.Thread(target=s.serve_forever,daemon=True);cls.th.start()
 @classmethod
 def tearDownClass(cls):
  cls.server.shutdown();cls.th.join();cls.server.server_close()
 def invoke(self,k,url=None):
  return m.choose(dict(model='demo',url=url or self.url+k,tipo=k,ruta=['result','index'],plantilla={'model':'$MODEL','input':'$PROMPT'}),'method',['alpha','beta'])
 def test_8_adaptadores(self):
  for k in ['chat','ollama','respuestas','mensajes','json','embeddings','embed','rerank']:
   with self.subTest(k=k):
    self.assertEqual(self.invoke(k),2)
    path,body=self.server.requests[-1];self.assertEqual(path,'/'+k);self.assertEqual(body['model'],'demo')
    self.assertIn('alpha',json.dumps(body))
 def test_rechazar_formato_y_salto(self):
  for u in ['bad','redirect']:
   with self.assertRaises(ValueError):self.invoke('json',self.url+u)
 def test_sin_salida_remota(self):
  with patch.object(m,'send') as send:
   for u,allowed in [('https://example.invalid/model',False),('http://example.invalid/model',True),('https://example.invalid/model',True),('https://cred@example.invalid/model',True)]:
    with self.assertRaises(ValueError):m.choose(dict(tipo='chat',model='demo',url=u,permitir_remoto=allowed),'goal',['one'],False)
   send.assert_not_called()
 def test_vectores(self):
  self.assertEqual(m.vector_choice([[1,0],[0,1]],1),0)
  for vectors in ([[1],[0]],[[1],[1,2]],[[1],[float('nan')]],[[1],[True]]):
   with self.assertRaises(ValueError):m.vector_choice(vectors,1)
 def test_sin_filtracion(self):
  with patch.object(m,'registry',return_value={'x':dict(url='https://example.invalid/x',permitir_remoto=True,nombre='X',tipo='chat',clave_env='LAB_IA_TEST')}):
   self.assertEqual(m.public(),[dict(id='x',tipo='chat',nombre='X',remoto=True)])
if __name__=='__main__':unittest.main(verbosity=2)
