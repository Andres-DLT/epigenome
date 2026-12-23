"""Genera la vista pública de títulos y vecinos a partir del corte ya validado."""
import motor12 as m
import hashlib,json
p=m.HERE/'indice.json'
raw,meta,*_=m.corpus()
rows=[dict(meta[i],related=l) for i,l in zip(raw,m.base.links(list(raw.values())))]
rows.sort(key=lambda r:({'A','C'}<=set(r['a']),{'A','C'}<=set(r['b']),r['y'],r['id']),reverse=True)
assert len(rows)==2000 and all(j in raw and j!=v['id'] for v in rows for j,_ in v['related'])
b=json.dumps(dict(rows=rows,areas=m.AREAS,pendientes=None),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
if not p.exists():
 with p.open('xb') as out:out.write(b)
assert p.read_bytes()==b
print(len(rows),hashlib.sha256(b).hexdigest())
