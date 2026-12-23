from pathlib import Path
import csv,io,json,re,hashlib,math
here=Path(__file__).resolve().parent
reports=here.parents[1]/'Informes'
pins={
'age.json':'2F7EB179244087FF7C1DA322A105E1629C6F1979D2C20E7ADC2AB9959D23953B',
'pronostico.json':'3A4EE0C6A094E90CA1C9EC93147E3BF2A002FC9A2DF1AB7AE4898389F7F25DCF',
'renal.json':'3BD85F1EA39B28C237438A0B7647BAFF76F54BE8E143142302B919FC86AC8319',
'results.json':'574269F6D82B4A888120E182CB8F212E20B77CC950B25B3A777B8DFB78043FDA',
'studies.json':'566A32E6009EB6DD3CB581933212222FF9F72723B2B37B796431FD6E3F92F9BC',
'EpiGenome-CpG.sondas.csv':'D0EBEAFD9B0465182E2931AD7DD5AE50FC1D8FBBB94487069BEBBAD53D20BD39'}
def check(ok):
    if not ok:raise ValueError('Verificar fuente y esquema antes de interpretar')
def read(file):
    raw=file.read_bytes()
    check(hashlib.sha256(raw).hexdigest().upper()==pins[file.name])
    return raw.decode('utf-8-sig')
def table(k):
    return json.loads(read(here/(k+'.json')))
def unique(pairs):
    out={}
    for key,value in pairs:
        check(key not in out)
        out[key]=value
    return out
def analyse():
    panel=list(csv.DictReader(io.StringIO(read(reports/'EpiGenome-CpG.sondas.csv')),delimiter=';'))
    ids={x['sonda'] for x in panel}
    check(len(panel)==len(ids)==23)
    raw=table('age')
    check(raw['count']==752723)
    age=unique((v['cpg'],v) for v in csv.DictReader(raw['lines'],delimiter='\t'))
    studies={v['study_id']:v for v in csv.DictReader(table('studies')['lines'],delimiter='\t')}
    catalog=table('results')
    check(catalog['count']==8023136)
    # El catálogo incluye dos columnas cpg. Verificar identidad antes de combinar.
    parsed=list(csv.reader(catalog['lines'],delimiter='\t'))
    check(all(r[0]==r[6] for r in parsed))
    hits={}
    for line in parsed[1:]:
        x=dict(zip(parsed[0],line))
        i=x['cpg'];s=studies[x['study_id']];pmid=s['pmid']
        if pmid not in ('24500968','23526956','23177740','28811542') or s['trait'].lower() not in ('pancreatic ductal adenocarcinoma','clear cell renal carcinoma','age'):continue
        check(i in ids and (i,pmid) not in hits)
        hits[i,pmid]=x
    kidney=unique((x[0],x) for x in table('renal'))
    crc=unique((x[0],x) for x in table('pronostico'))
    check(set(kidney)=={i for i,p in hits if p=='23526956'})
    check(set(crc)=={x['sonda'] for x in panel if x['gen']=='SFRP1'})
    check(ids-set(age)=={'cg07122178','cg17816908'})
    rows=[]
    for x in panel:
        i=x['sonda'];r=age.get(i);b=se=p=lo=hi=None
        status='Sin estimación'
        if r:
            check(x['gen']==r['UCSC_RefGene_Name'])
            b,se,p=map(float,[r['cpg_beta'],r['cpg_se'],r['cpg_p']])
            check(0<p<=1 and se>0 and math.isfinite(b))
            lo,hi=b-1.96*se,b+1.96*se
            status='Epigenómico' if p<3.6e-8 else 'Solo panel' if p<.05/23 else 'No supera'
        k=kidney.get(i);h=crc.get(i)
        if k:check(math.isclose(float(hits[i,'23526956']['p']),k[5],rel_tol=1e-6) and k[2]>0)
        pd=hits.get((i,'24500968'))
        other=''
        if i=='cg17816908':
            check(all((i,s) in hits for s in ['23177740','28811542']))
            other='Dos análisis sanguíneos del catálogo con coeficiente positivo, p = 1,8e-5 y 7,14e-5. Modelos diferentes de Generation Scotland.'
        elif i=='cg07122178':other='El catálogo incluye desarrollo y comparación hepática fetal-adulta. Falta estimación comparable de edad adulta.'
        rows.append(dict(gen=x['gen'],sonda=i,region=x['region'],coef=b,EE=se,IC95_inf=lo,IC95_sup=hi,p_edad=p,filtro=status,
            p_pancreas=float(pd['p']) if pd else None,logFC_renal=k[2] if k else None,p_BH_renal=k[6] if k else None,
            HR_IC95_colon_recto=h[3] if h else None,p_supervivencia=float(h[4]) if h else None,edad_externa=other))
    return sorted(rows,key=lambda r:(r['p_edad'] is None,r['p_edad'] or 1))
def output(suffix,text):
    path=reports/('EpiGenome-Sondas.'+suffix)
    if not path.exists():
        with path.open('xb') as f:f.write(text.encode())
    check(path.read_bytes()==text.encode())
def fmt(x):
    return '—' if x is None else f'{x:.3g}'.replace('.',',')
if __name__=='__main__':
    rows=analyse()
    buffer=io.StringIO(newline='')
    w=csv.DictWriter(buffer,fieldnames=list(rows[0]),delimiter=';')
    w.writeheader();w.writerows(rows);output('csv','\ufeff'+buffer.getvalue())
    notes=(here/'interpretacion.md').read_text(encoding='utf8')
    md=[notes,'## Resultados por sonda','','| Sonda | Gen | Años por DE (IC 95 %) | p edad | p páncreas | p BH riñón | HR ajustada (IC 95 %) colorrectal | p supervivencia |','|---|---|---|---|---|---|---|---|']
    for x in rows:
        effect='—' if x['coef'] is None else f"{fmt(x['coef'])} ({fmt(x['IC95_inf'])} a {fmt(x['IC95_sup'])})"
        md.append('| '+' | '.join([x['sonda'],x['gen'],effect,fmt(x['p_edad']),fmt(x['p_pancreas']),fmt(x['p_BH_renal']),x['HR_IC95_colon_recto'] or '—',fmt(x['p_supervivencia'])])+' |')
    output('md','\n'.join(md)+'\n')
    html=(here/'vista.html').read_text(encoding='utf8')
    output('html',html.replace('@DATA',json.dumps(rows,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')))
    print(len(rows),'sondas analizadas')

