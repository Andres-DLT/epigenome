"""Exporta el índice de la fase 9 en modo de solo lectura. Reutiliza el corte si existe."""
from pathlib import Path
import sqlite3,json,re
here=Path(__file__).resolve().parent
base=here/'previos.json'
if not base.exists():
 db=sqlite3.connect((here.parents[1]/'Experimentos/multi9.sqlite').as_uri()+'?mode=ro',uri=True)
 rows=[{'uid':uid,'title':title} for uid,title in db.execute('select uid,title from paper order by uid')]
 db.close()
 if len(rows)!=127:raise ValueError('Usar el corte de 127 ya guardado')
 with base.open('x',encoding='utf8') as f: json.dump(rows,f,ensure_ascii=False,indent=1)
print('Corte original',len(json.loads(base.read_text(encoding='utf8'))))
