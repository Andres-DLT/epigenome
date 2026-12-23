from pathlib import Path
import csv,io,hashlib,json,re
here=Path(__file__).resolve().parent
out=here.parents[1]/'Informes'
coh={'BRCA':'Mama','PRAD':'Próstata','BLCA':'Vejiga','COAD':'Colon'}
genes=['SFRP1','TMEFF2']
def check(b):
    if not b:raise ValueError('Verificar el corte de UALCAN')
def decision(p):
    check(re.fullmatch(r'<?\d+(?:\.\d+)?(?:E[+-]?\d+)?',p) and 0<float(p.lstrip('<'))<=1)
    x=float(p.lstrip('<'))
    if x<0.05/6:return 'Sí'
    return 'Indeterminado' if p.startswith('<') else 'No'
def load(c,g):
    fn=c+'-'+g+'.json'
    x=json.loads((here/'corte'/fn).read_bytes())
    check(x['c']==c and x['g']==g and x['url']=='https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype='+c+'&genenam='+g)
    check(len(x['probes'])==(18 if g=='SFRP1' else 5))
    check(all(re.fullmatch(r'cg\d{8}',k) and v in ['TSS200','TSS1500'] for k,v in x['probes'].items()))
    a,b=x['charts']
    check([v[0] for v in a]==['Normal','Primary tumor'] and a[0]==b[0])
    check([k for k,v in x['stats']]==['Normal-vs-Primary','Age(41-60Yrs)-vs-Age(61-80Yrs)'])
    check(all(isinstance(n,int) and n>0 and 0<=m<=1 for _,n,m in a+b))
    age={k:[n,v] for k,n,v in b}
    values=[a[0][1:],a[1][1:],age['41 - 60 Yrs'],age['61 - 80 Yrs']]
    return x,values
def export(ext,value):
    p=out/('EpiGenome-CpG.'+ext)
    if not p.exists():
        with p.open('xb') as f:f.write(value.encode())
    if p.read_bytes()!=value.encode():raise ValueError('Se conserva la versión distinta '+p.name)
def decimal(v):return f'{v:.3f}'.replace('.',',')
def fmtp(v):
    return ('<' if v.startswith('<') else '')+f"{float(v.lstrip('<')):.4g}".replace('.',',')
def build():
    raw={};rows=[];probes=[]
    for c,title in coh.items():
        for g in genes:
            x,v=load(c,g);raw[c,g]=x['probes']
            for j,question in enumerate(['Tumor','Edad']):
                n0,m0=v[2*j];n1,m1=v[2*j+1];p=x['stats'][j][1]
                rows.append([title,g,question,n0,m0,n1,m1,round(m1-m0,3),p,decision(p) if c!='COAD' else 'Referencia',x['url']])
    for g in genes:
        common=set.intersection(*(set(raw[c,g].items()) for c in ('BRCA','PRAD','BLCA')))
        for k,t in sorted(common,key=lambda pair:(len(pair[1]),pair[0])):
            probes.append([g,k,t,'Sí','Sí','Sí','Sí' if raw['COAD',g].get(k)==t else 'No'])
    check(len(probes)==len(set(x[1] for x in probes))==23)
    return rows,probes
if __name__=='__main__':
    rows,probes=build()
    intro='Mama presenta las mayores diferencias de mediana entre edades de los tres cánceres en ambos genes. En próstata destacan los resultados de SFRP1. En vejiga, TMEFF2 difiere entre tejido normal y tumor, sin señal estadística por edad en este contraste.'
    method='Cada fila compara medianas de beta del promotor en dos grupos. Tumor compara tejido normal con tumor primario. Edad compara tumores de 41–60 con 61–80 años. Δ indica la segunda mediana menos la primera. UALCAN informa pruebas t no pareadas de medias. Sus valores p no prueban la diferencia de medianas. El filtro aplicado es p < 0,05/6 por separado para cada pregunta. Colon se presenta solo como referencia. Los grupos de edad cubren parte del total y las dos mediciones génicas pueden pertenecer a los mismos casos.'
    limit='La coincidencia de 23 identificadores y su anotación establece cobertura común. El portal no ofrece aquí efectos por sonda. No se puede deducir que esas 23 posiciones cambien, ni que la edad cause cambios tumorales. Datos transversales sin ajuste local por subtipo, sexo, pureza tumoral o composición celular. La edad es cronológica. Los resultados no tienen uso diagnóstico.'
    md=['# EpiGenome · Regiones CpG compartidas','21 dic 2026 · TCGA mediante UALCAN · Exploratorio',intro,method,limit]
    for q in ('Tumor','Edad'):
        table=['| Órgano | Gen | n inicial | β inicial | n final | β final | Δ | p publicada | Pasa filtro |','|---|---|---:|---:|---:|---:|---:|---:|---|']
        for o,g,ask,n,m,k,v,d,p,res,u in rows:
            if ask==q:table.append(f'| {o} | [{g}]({u}) | {n} | {decimal(m)} | {k} | {decimal(v)} | {decimal(d)} | {fmtp(p)} | {res} |')
        md.extend(['## '+q,'\n'.join(table)])
    md+=['En próstata, TMEFF2 muestra una diferencia de medianas de apenas −0,001 entre edades aunque la prueba de medias supera el filtro. Debe revisarse la distribución antes de interpretar la magnitud. En vejiga, la diferencia de medianas de SFRP1 por edad tampoco sustituye a la prueba publicada.',
    '## Regiones comunes a mama, próstata y vejiga','TSS200 y TSS1500 son etiquetas de proximidad al inicio de transcripción. Se exigió coincidencia del identificador y la etiqueta. Las mismas sondas figuran en colon.']
    for g in genes:
        for t in ['TSS200','TSS1500']:
            ids=[x[1] for x in probes if x[0]==g and x[2]==t]
            md.append(f'**{g} · {t} ({len(ids)})** '+', '.join(ids))
    md+=['## Cotejo con estudios publicados',
    'Mama · [Un estudio de 130 tumores](https://pubmed.ncbi.nlm.nih.gov/16449975/) encontró metilación de SFRP1 en el 61 %. [Otro estudio](https://pubmed.ncbi.nlm.nih.gov/25123395/) observó diferencias en TMEFF2, con controles más jóvenes. La frecuencia de positivos no equivale a beta.',
    'Próstata · [Un estudio por PCR](https://pmc.ncbi.nlm.nih.gov/articles/PMC2409889/) registró hipermetilación infrecuente de SFRP1. No se equiparan umbrales de positividad y resúmenes de promotor. Para TMEFF2, el contraste tumoral de UALCAN no supera el filtro. Falta replicación externa por sonda.',
    'Vejiga · [SFRP1 en 45 pares](https://pmc.ncbi.nlm.nih.gov/articles/PMC3402742/) fue positivo en 28 tumores y 6 tejidos adyacentes. La diferencia no se confirma con el resumen del promotor de UALCAN. [TMEFF2 en vejiga](https://pubmed.ncbi.nlm.nih.gov/20975101/) difirió en tejido tumoral frente a mucosa normal. No se traslada el rendimiento de un panel multigénico a un gen individual.',
    '## Prioridad de réplica',
    'cg04255616 de SFRP1 figura también en una [región estudiada en cáncer colorrectal](https://pmc.ncbi.nlm.nih.gov/articles/PMC6909551/). Es una candidata de seguimiento. Las [sondas históricas de TMEFF2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3084709/) cg06856528 y cg18221862 no están entre las cinco de este panel. Obtener estadísticas agregadas independientes por sonda, con efectos e intervalos, antes de afirmar replicación.']
    export('md','\n\n'.join(md)+'\n')
    for ext,header,data in [('csv','organo gen pregunta n_A beta_A n_B beta_B delta p filtro fuente',rows),('sondas.csv','gen sonda region BRCA PRAD BLCA COAD',probes)]:
        buf=io.StringIO(newline='');w=csv.writer(buf,delimiter=';');w.writerow(header.split());w.writerows(data);export(ext,'\ufeff'+buf.getvalue())
    page=(here/'vista.html').read_text(encoding='utf8')
    for key,v in [('INTRO',intro),('METODO',method),('LIMITE',limit),('DATOS',json.dumps([rows,probes],ensure_ascii=False).replace('<',r'\u003c'))]:
        page=page.replace('@'+key,v)
    export('html',page)
    print(len(rows),'contrastes',len(probes),'sondas')

