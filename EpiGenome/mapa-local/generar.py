import csv,io,json,hashlib,re
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[1]/'Informes'
colon=(here.parent/'atlas-local/colon.csv').read_bytes()
if hashlib.sha256(colon).hexdigest()!='76ab9222c4d60a7acff0016d163a2507d3a2aa052f555b4d306e90a94839b0c7':raise ValueError('Revisar fuente de colon')
rows=[]
for x in csv.DictReader(colon.decode().splitlines(),delimiter=';'):
    if x['gen'] in ['SFRP1','TMEFF2']:
        rows.append([x['gen'],'Colon','Mucosa y tumor','Positiva',f"En mucosa, R con edad = {x['R_edad']} (p < 0.001). Mediana de metilación en 19 pares de mucosa y tumor, {x['mediana_mucosa_pct']} % frente a {x['mediana_tumor_pct']} %.",'18542073'])
rows.extend(json.loads((here/'evidencia.json').read_text(encoding='utf8')))
summary='La asociación positiva con edad en colon tiene apoyo parcial para SFRP1 en sangre de estudios gástricos. No se confirma en tejido pulmonar para ninguno de los dos genes. Para TMEFF2 fuera del colon, las fuentes seleccionadas no demuestran que la metilación aumente con la edad.'
md=['# EpiGenome · Mapa de metilación y edad','21 dic 2026 · Estudios humanos · Revisión dirigida',summary,'Edad cronológica y metilación. Sin contraste significa que la ficha no aporta una prueba directa por edad. Un resultado no significativo no excluye efectos pequeños. Las cifras proceden de ensayos diferentes. No se combinaron ni se estimó riesgo personal.']
for row in rows:
    g,o,m,a,s,k=row
    if not re.fullmatch(r'(PMC)?[0-9]+',k):raise ValueError(k)
    url=('https://pmc.ncbi.nlm.nih.gov/articles/' if k.startswith('PMC') else 'https://pubmed.ncbi.nlm.nih.gov/')+k+'/'
    row.append(url)
    md.extend([f'## {g} · {o} · {m}',f'Edad · {a}. {s} [Fuente {k}]({url})'])
md.append('Prioridad de réplica · Comparar los mismos sitios CpG en mucosa gástrica no tumoral con datos de edad y controles independientes. La asociación en sangre no resuelve esa pregunta. No se demuestra causalidad ni utilidad clínica.')
buf=io.StringIO(newline='')
w=csv.writer(buf,delimiter=';')
w.writerow(['gen','órgano','muestra','edad','resultado','fuente','url'])
w.writerows(rows)
html=(here/'vista.html').read_text(encoding='utf8').replace('@resumen',summary).replace('@datos',json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c'))
for ext,text in [('html',html),('csv','\ufeff'+buf.getvalue()),('md','\n\n'.join(md)+'\n')]:
    path=out/('EpiGenome-Mapa.'+ext)
    if not path.exists():
        with path.open('xb') as f:f.write(text.encode())
    if path.read_bytes()!=text.encode():raise ValueError('Conservar versión previa y revisar '+ext)
print(len(rows),'fichas',len({x[5] for x in rows}),'fuentes')

