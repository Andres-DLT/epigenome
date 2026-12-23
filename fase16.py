"""Control bibliográfico reproducible. Solo menciones explícitas en títulos."""
import csv, re, json
from pathlib import Path
with Path(__file__).with_name('catalogo.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f,delimiter=';'))
ids={r['PMID'] for r in rows}
if len(ids)!=len(rows) or len(ids)!=10000 or not all(i.isdigit() for i in ids):
    raise ValueError('Revisar cobertura y unicidad de PMID')
for gene in ['SFRP1','TMEFF2']:
    hits=[r for r in rows if re.search(r'\b'+gene+r'\b',r['Título'],re.I)]
    print(json.dumps(dict(gen=gene,total=len(rows),menciones=len(hits),
        sin_doi=sum(not r['DOI'].strip() for r in hits),
        PMID=[r['PMID'] for r in hits])))

