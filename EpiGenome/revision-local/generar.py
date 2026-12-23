"""Material local EpiGenome. Entrada cerrada, sin red ni secretos."""
from pathlib import Path
import csv, hashlib, html, io, json, re
from collections import Counter

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[1]
DATA=LAB/'Edicion/epi-ia'
REPORTS=LAB/'Informes'
FP='e2291242979261659423d7c2c6cc30152e6963f6695cf03a3a52d0327b296d5f'
CUT='beac30fe4b8aea14faf5115fbb8d582976efe503b555e4922e21ad58a3ef7edc'
FORMAT='EPI-REV-01'
ALLOWED=('incluir','excluir','incierto')
TYPES=('original','revision','otro','incierto')

def ensure(ok,reason):
    if not ok: raise ValueError(reason)

def unique(pairs):
    d={}
    for key,value in pairs:
        ensure(key not in d,'Campo o registro repetido')
        d[key]=value
    return d

def read(path,expected=None):
    raw=path.read_bytes()
    if expected:ensure(hashlib.sha256(raw).hexdigest()==expected,'Huella diferente en '+path.name)
    return json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)

def write(path,s):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(s,encoding='utf8',newline='')
    tmp.replace(path)

def check(d,ids):
    ensure(set(d)==set(ids),'Los PMID no coinciden')
    for k,x in d.items():
        ensure(set(x)=={'decision','tipo','motivo'} and x['decision'] in ALLOWED and x['tipo'] in TYPES,'Esquema inválido en '+k)
        ensure(isinstance(x['motivo'],str) and 5<=len(x['motivo'].strip())<=600 and not re.search(r'[\x00-\x1f]',x['motivo']),'Motivo inválido en '+k)

def prepare():
    raw=read(DATA/'qa/records.json',FP)
    source=read(DATA/'reportes/corte.json',CUT)['rows']
    ids=[x['id'] for x in source]
    ensure(len(ids)==len(raw)==len(set(ids))==40 and set(raw)==set(ids),'Muestra incompatible')
    ensure(all(re.fullmatch(r'[1-9][0-9]{0,8}',k) for k in ids),'PMID no válido')
    ensure(all(raw[x['id']]['title']==x['title'] and raw[x['id']]['abstract'].strip() and type(x['phrase']) is bool for x in source),'Metadatos incompatibles')
    ensure(sum(x['phrase'] for x in source)==29,'Cambió el corte')
    a,b=[read(HERE.parent/('lectura-'+l+'.json')) for l in 'AB']
    for d in a,b:check(d,ids)
    result=[]
    for x in source:
        k=x['id']
        pair=(a[k]['decision'],b[k]['decision'])
        label=pair[0] if pair[0]==pair[1] else 'discrepancia'
        types=a[k]['tipo']!=b[k]['tipo']
        if label in ('discrepancia','incierto'):priority='Revisar criterio'
        elif x['phrase']!=(label=='incluir'):priority='Contrastar frase'
        elif types:priority='Revisar diseño'
        else:priority='Coincidencia'
        result.append(dict(id=k,title=x['title'],phrase=x['phrase'],a=a[k],b=b[k],label=label,priority=priority,types=types))
    return sorted(result,key=lambda x:(['Revisar criterio','Contrastar frase','Revisar diseño','Coincidencia'].index(x['priority']),x['id']))

def htmlpage(body,rows):
    data=json.dumps(dict(fp=FP,version=FORMAT,rows=rows),ensure_ascii=True).replace('<',r'\u003c')
    page=(HERE/'base.html').read_text(encoding='utf-8-sig')
    return page.replace('@@CSS',(HERE/'estilo.css').read_text(encoding='utf-8-sig')).replace('@@BODY',(HERE/(body+'.html')).read_text(encoding='utf-8-sig')).replace('@@DATA',data)

def clean(s):
    return "'"+s if s.lstrip().startswith(('=', '+', '-', '@')) else s

def build():
    rows=prepare()
    blinded=sorted([{'id':x['id'],'title':x['title']} for x in rows],key=lambda x:x['id'])
    write(HERE/'Lector.html',htmlpage('lector-ui',blinded))
    write(REPORTS/'EpiGenome-Revision.html',htmlpage('revision-ui',rows))
    buf=io.StringIO()
    w=csv.writer(buf,delimiter=';')
    w.writerow(['PMID','Título','En una frase','IA A','Diseño A','Motivo A','IA B','Diseño B','Motivo B','Resultado IA','Prioridad','Fuente'])
    for x in rows:
        w.writerow([clean(v) for v in [x['id'],x['title'],'Sí' if x['phrase'] else 'No',*[x[letter][f] for letter in 'ab' for f in ('decision','tipo','motivo')],x['label'],x['priority'],'https://pubmed.ncbi.nlm.nih.gov/'+x['id']+'/']])
    write(REPORTS/'EpiGenome-Revision.csv','\ufeff'+buf.getvalue())
    cnt=Counter(x['label'] for x in rows)
    lines=['# EpiGenome · Control del cribado de 40 resúmenes','',
        'Corte del 21 de diciembre de 2026. Dos lecturas automatizadas del mismo tipo de modelo con el mismo criterio, sin ver las etiquetas de la regla. No hay dictamen humano. No usar estas etiquetas para decisiones clínicas.',
        '', '| Coincidencia en la misma frase | Incluir en ambas | Excluir en ambas | Incierto en ambas | Decisiones distintas | Total |','|---|---:|---:|---:|---:|---:|']
    for name,which in [('Sí',True),('No',False),('Total',None)]:
        count=Counter(x['label'] for x in rows if which is None or x['phrase']==which)
        lines.append('| '+name+' | '+' | '.join(str(count[k]) for k in (*ALLOWED,'discrepancia'))+' | '+str(sum(count.values()))+' |')
    lines+=['',f"Las dos pasadas coincidieron en {len(rows)-cnt['discrepancia']} de 40 decisiones, incluidas las coincidencias inciertas. Coincidir no implica acertar. Las diferencias de tipo de estudio se registran aparte en el informe interactivo.",'',
        '## Primero, revisar los casos dudosos','',
        'La comparación textual solo detecta vocabulario dentro de una oración. La lectura asistida examina si el vínculo forma parte de la pregunta o el análisis del artículo. No se ha estimado la precisión de ninguno de los dos métodos.','']
    for x in rows:
        if x['priority']!='Coincidencia':
            lines.append(f"- [{x['id']}](https://pubmed.ncbi.nlm.nih.gov/{x['id']}/) · {x['priority']} · A {x['a']['decision']}, B {x['b']['decision']}.")
    lines+=['','## Reproducción','', 'Ejecutar python EpiGenome/revision-local/generar.py. Para la revisión humana usar Lector.html antes de abrir el informe de IA. Ver SPEC.md. Ningún registro fue retirado de la biblioteca.']
    write(REPORTS/'EpiGenome-Revision.md','\n'.join(lines)+'\n')
    print('\n'.join(lines[:10]))
if __name__=='__main__':build()
