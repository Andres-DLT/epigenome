from pathlib import Path
import csv,hashlib,json,html,io,re
here=Path(__file__).resolve().parent
root=here.parents[1]
out=root/'Informes'
raw=(root/'Edicion/epi-ia/qa/records.json').read_bytes()
if hashlib.sha256(raw).hexdigest()!='e2291242979261659423d7c2c6cc30152e6963f6695cf03a3a52d0327b296d5f':
    raise ValueError('Otro corte')
records=json.loads(raw)
if len(records)!=40: raise ValueError('Corte incompleto')
with (here/'colon.csv').open(encoding='utf8') as f:
    header,*rows=csv.reader(f,delimiter=';')
if len(rows)!=9 or len(set(x[0] for x in rows))!=9: raise ValueError('Panel incompleto')
def passes(p,t):
    return float(p[1:])<=t if p.startswith('<') else float(p)<t
def classify(row):
    gene,alias,r,p,m,t,q,s=row
    if not (0<float(r)<=1 and passes(p,.05) and 0<float(q)<=1 and 0<=float(m)<=100 and 0<=float(t)<=100):
        raise ValueError(gene)
    d=float(t)-float(m)
    group='Sin diferencia significativa' if not passes(q,.05) else ('Concordante' if d>0 else 'Opuesta' if d<0 else 'Empate')
    strong=group=='Concordante' and all(passes(v,.05/36) for v in (p,q))
    return row+[f'{d:.2f}',group,'Sí' if strong else 'No']
data=list(map(classify,rows))
def names(fn): return ', '.join(x[0] for x in data if fn(x))
head=header+['delta_pp','contraste','supera_sensibilidad','PMID_principal','PMID_contraste_externo']
buf=io.StringIO(newline='')
writer=csv.writer(buf,delimiter=';')
writer.writerow(head)
for x in data: writer.writerow(x+['18542073','18003927' if x[7] else ''])
intro=f"""# EpiGenome · Cáncer y edad
21 dic 2026 · Fase 3 · Análisis exploratorio en humanos

## ¿Qué señales se repiten en colon?
{names(lambda x:x[-2]=='Concordante')} presentan más metilación con mayor edad cronológica en mucosa y una mediana superior en tumores colorrectales. {names(lambda x:x[-2]=='Opuesta')} muestra el sentido contrario en tumor. La metilación de una región no mide directamente la actividad del gen.

Al exigir p < 0,05/36 en ambos contrastes quedan {names(lambda x:x[-1]=='Sí')}. Esta comprobación conservadora se eligió después de leer el estudio. Sirve para priorizar replicaciones. No equivale a validación clínica.

## Cómo leer el contraste
[Belshaw y cols. · resultados y tabla 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2453007/) estudiaron 18 regiones. Se muestran las nueve con correlación positiva significativa con edad en mucosa de 52 participantes de tres grupos, incluidos pacientes con cáncer. El contraste tumoral usa 19 pares de tumor y mucosa. Son comparaciones transversales, sin seguimiento individual del envejecimiento.

R mide correlación con edad. Las dos columnas de porcentaje son medianas de metilación. Δ es tumor menos mucosa en puntos porcentuales. El valor p tumoral procede del análisis de medias publicado, con transformaciones cuando correspondía. No se calculó sobre la resta de medianas. Se usó p < 0,05 nominal para cada contraste y se conservaron los límites publicados para p."""
tail="""## Qué aporta otra serie de colon
[Shen y cols. · 97 casos, figura suplementaria 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC2141832/) describen hipermetilación tumoral en más del 80 % de los casos para cinco genes. Tres coinciden con los cuatro candidatos de la tabla. En mucosa, la correlación con edad fue 0,45 para SFRP1, 0,33 para TMEFF2 y 0,45 para TUSC3. SFRP2 no figura entre esos cinco. Los otros dos, ERα y MYOD1, quedan fuera de la selección de nueve. Los ensayos y las definiciones difieren.

SFRP1 tiene apoyo adicional. En [389 participantes con 1 000 biopsias](https://pubmed.ncbi.nlm.nih.gov/21149331/) la metilación aumentó con la edad y varió según la región intestinal. [Otra serie pequeña](https://pubmed.ncbi.nlm.nih.gov/28058013/) observó valores más altos en adenomas y cáncer frente a tejido normal adulto. No se han sumado muestras ni equiparado sitios CpG.

Los símbolos actuales corresponden a [TMEFF2 · HPP1](https://www.ncbi.nlm.nih.gov/gene/23671), [TUSC3 · N33](https://www.ncbi.nlm.nih.gov/gene/7991) y [CDKN2A · p16](https://www.ncbi.nlm.nih.gov/gene/1029).

## Envejecimiento biológico · Selección del corte de 40
Las cuatro publicaciones de colon se añadieron por búsqueda dirigida. Las cinco fichas siguientes proceden del corte anterior. La selección es ilustrativa y mantiene los resultados nulos."""
cards={
'42720847':('p16','Mama · CDKN2A/p16INK4a. En 48 pacientes con mediciones pareadas, la expresión de p16 en linfocitos T aumentó entre tres y seis meses después de la quimioterapia. En sangre, Hannum aumentó modestamente y GrimAge, PhenoAge, Horvath y mPoA no cambiaron significativamente. El contexto es el tratamiento. La expresión en sangre y la metilación de colon son medidas distintas.'),
'42391445':('rs2275558','Cabeza y cuello · PBX1. Entre 48 variantes relacionadas con relojes, rs2275558 conservó asociación tras Bonferroni, OR 0,67 (IC 95 % 0,60–0,76). Es una asociación genética indirecta. No se midió aquí metilación de PBX1.'),
'42723438':('STAT5B','Mama · BTEC. JAK1, TP73, PDGFRA, CCND1 y STAT5B son anotaciones de sondas de un reloj de edad cronológica. Falta demostrar una relación individual por gen.'),
'43046053':('2.03','Mama triple negativa · Una edad epigenética tumoral inferior a la cronológica se asoció con peor supervivencia, HR 2,03 (IC 95 % 1,06–3,90).'),
'43188853':('0.002','Pulmón y vejiga · En 750 participantes, el análisis principal no encontró asociación significativa entre edad epigenética y eficacia de la inmunoterapia tras el ajuste múltiple.')}
for k,(token,s) in cards.items():
    if token not in records[k]['abstract']:raise ValueError(k)
    tail+=f'\n\n{s} [PMID {k}](https://pubmed.ncbi.nlm.nih.gov/{k}/)'
tail+="""

## Decisión científica
Priorizar SFRP1 y TMEFF2 para una réplica independiente que compruebe región CpG, tejido, composición celular, edad y localización intestinal. Separar senescencia, edad de calendario y edad estimada. Los datos no demuestran causalidad, riesgo individual ni utilidad diagnóstica. Quedan pendientes doble revisión humana y cotejo de transcripción."""
columns=['Gen','R edad','p edad','Mucosa %','Tumor %','Δ pp','p tumor','Resultado','Filtro estricto']
def display(x):return [x[0] if x[0]==x[1] else x[0]+' · '+x[1]]+[i.replace('.',',') for i in [*x[2:6],x[8],x[6]]]+x[-2:]
table='\n'.join('| '+' | '.join(y)+' |' for y in [columns,['---']*9]+list(map(display,data)))
def render(s):
    def one(l):
        tag='h2' if l.startswith('##') else 'h1' if l.startswith('#') else 'p'
        v=re.sub(r'\[([^]]+)\]\((https://[^)]+)\)',r'<a href="\2" rel="noreferrer">\1</a>',html.escape(l.lstrip('# ')))
        return f'<{tag}>{v}</{tag}>'
    return ''.join(one(l) for l in s.splitlines() if l)
body=''
for x in data:
    cells=''.join(f'<td data-label="{k}">{html.escape(v)}</td>' for k,v in zip(columns,display(x)))
    body+=f'<tr data-group="{x[-2]}" data-pass="{x[-1]}">{cells}</tr>'
page=(here/'vista.html').read_text(encoding='utf8').replace('@intro',render(intro)).replace('@tail',render(tail)).replace('@rows',body).replace('@cols',''.join('<th>'+k+'</th>' for k in columns))
for ext,content in [('csv','\ufeff'+buf.getvalue()),('html',page),('md',intro+'\n\n'+table+'\n\n'+tail+'\n')]:
    f=out/('EpiGenome-Atlas.'+ext)
    if not f.exists():
        with f.open('xb') as stream:stream.write(content.encode())
    if f.read_bytes()!=content.encode(): raise ValueError('Se conserva el archivo diferente '+f.name)
print('Atlas comprobado',len(data),'regiones',len(cards),'fichas')
