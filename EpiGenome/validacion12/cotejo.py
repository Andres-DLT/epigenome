from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'catalogo10'))
from construir import fixed
def read(p):return json.loads(p.read_bytes())
data=read(here/'results.json')
meta=read(here.parent/'sondas-local/studies.json')
assert data['hash']=='af2e0e8516163a01e450cd86d70ad8a267bc1a1ddb941818498917d45c1ea588'
assert meta['hash']=='7e8408367af22a7335b8219422f2d92d056e4e11f695dda83b9f38b71c695866'
studies={x.split('\t')[-2]:x.split('\t') for x in meta['lines'][1:]}
records=[x.split('\t') for x in data['lines'][1:]]
assert len(records)==167 and data['count']==8023136
c=[x for x in records if x[0]=='cg02388150']
assert len(c)==4 and all(x[0]==x[6] for x in c)
a=[x for x in c if x[5].startswith('33450751_')]
assert len(a)==3 and all(studies[x[5]][18]=='Children' for x in a)
assert sum(x[5].startswith('30602389_') for x in c)==1
rows='\n'.join('| '+studies[x[5]][6]+' | '+str(float(x[1]))+' | '+str(float(x[3]))+' |' for x in a)
doc=f"""# Cotejo complementario de cg02388150 · SFRP1

El nuevo barrido de 8.023.135 filas de [EWAS Catalog](https://www.ewascatalog.org/download/) recuperó las 163 asociaciones del panel anterior y cuatro adicionales de cg02388150. Se conserva la misma huella del catálogo de origen. La primera matriz deja esta candidata fuera del contraste histórico. Este complemento examina expresamente las cuatro filas.

| Análisis del estudio de infancia | Coeficiente registrado | p |
|---|---:|---:|
{rows}

Los tres modelos proceden del [mismo estudio longitudinal de infancia y adolescencia](https://pubmed.ncbi.nlm.nih.gov/33450751/). Los efectos fijos y aleatorios responden a preguntas distintas. No contar tres cohortes ni interpretar la variación de pendientes como un cambio medio. La cuarta asociación es una comparación de células bucales y mononucleares sanguíneas en [GSE124366](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE124366). Ninguna de estas cuatro filas aporta una réplica en adultos para Li y GSE40279 o un contraste tumoral ajustado por edad.

Conclusión de las 24 posiciones tras completar el cotejo, solo cg17816908 presenta el par concordante en las dos listas seleccionadas. Su utilidad clínica sigue por demostrar. Véase [informe principal](EpiGenome-Validacion12.md).
"""
fixed(here.parents[1]/'Informes/EpiGenome-Cotejo12.md',doc)
print(rows)
