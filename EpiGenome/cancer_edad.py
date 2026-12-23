"""Análisis descriptivo de conteos publicados. No usa registros individuales."""
import json
from pathlib import Path
from html import escape
root=Path(__file__).resolve().parents[1]
datos=json.loads((root/'EpiGenome/datos/cancer_edad.json').read_text(encoding='utf8'))
def calcular(d):
    b,p=d['mama'],d['multitejido']
    if not 0<=b['misma_direccion']<=b['edad'] or b['edad']==0:raise ValueError("Denominador mamario inválido")
    r=[100*b['misma_direccion']/b['edad']]
    for k in ('ganancia','perdida'):
        g=p[k]
        if g['esperado']<=0 or g['observado']<0:raise ValueError('Conteo inválido')
        r.append(g['observado']/g['esperado'])
    return r

def fmt(x):return f'{x:.2f}'.replace('.',',')
def generar(d):
    b,p=d['mama'],d['multitejido']
    pct,sube,baja=map(fmt,calcular(d))
    titulo="¿Qué cambios de metilación comparten el cáncer y el envejecimiento?"
    mama=f"En tejido mamario, {b['misma_direccion']} de {b['edad']} sitios CpG seleccionados por su asociación con la edad en tejido sano también cambiaron en la misma dirección en tumores ({pct} %). El contraste tumoral se ajustó por edad. Es una proporción de sitios preseleccionados, no una probabilidad de cáncer."
    multi=f"En el análisis conjunto de cinco tejidos, la coincidencia observada fue {sube} veces la esperada para ganancias de metilación y {baja} veces para pérdidas. Este análisis agrupa tejidos y no estima una proporción de pacientes."
    g,h=p['ganancia'],p['perdida']
    sensibilidad=f"Al excluir piel, la razón de momios (OR) publicada para pérdidas pasó de {fmt(h['or'])} a {fmt(h['or_sin_piel'])}, por debajo de 1. Para ganancias pasó de {fmt(g['or'])} a {fmt(g['or_sin_piel'])}. El exceso de coincidencias para pérdidas depende de los tejidos incluidos."
    limite="Son asociaciones. No demuestran que envejecer cause cáncer a través de estos cambios ni que un tumor sea envejecimiento acelerado. No se pueden extrapolar al glioblastoma individual."
    md=[f"# {titulo}",d['fecha_revision']+" · Análisis exploratorio de publicaciones seleccionadas. Sin datos individuales.",
        "## Mama · Johnson y colaboradores",mama,"Cálculo local = 100 × sitios concordantes / sitios asociados con la edad. La selección impide interpretar esta fracción como enriquecimiento por sí sola.",
        "## Cinco tejidos · Pérez y colaboradores",", ".join(p['tejidos'])+".",multi,
        "| Cambio | CpG compartidos | Esperados por azar | Observados / esperados | OR publicada | OR sin piel |\n|---|---:|---:|---:|---:|---:|\n"+'\n'.join(f"| {n} | {a['observado']} | {a['esperado']} | {f} | {fmt(a['or'])} | {fmt(a['or_sin_piel'])} |" for n,a,f in [('Ganancia',g,sube),('Pérdida',h,baja)]),
        sensibilidad,"La división de los conteos observados por los esperados se calculó localmente. Los esperados y las OR proceden del artículo. Las OR son otra medida, no el cociente de esas dos columnas. No se recalcularon pruebas de significación ni se combinaron los estudios.",
        "## Alcance",limite,"Pendiente de extracción independiente y comparación tejido por tejido con criterios de selección equivalentes.",
        "## Referencias",'\n'.join(f"- [{a['referencia']}]({a['url']})" for a in (b,p)),
        "Reproducir desde la raíz con python EpiGenome/cancer_edad.py. Datos en EpiGenome/datos/cancer_edad.json."]
    (root/'Informes/EpiGenome-Cancer-y-edad.md').write_text('\n\n'.join(md)+'\n',encoding='utf8')
    fragment='<section id="cancer-edad"><div class="sectiontitle"><h2>Cáncer y envejecimiento</h2><p>EpiGenome · Coincidencias en la metilación del ADN</p></div><article class="details">'
    for title,para,src in [(pct+' % de los sitios seleccionados en mama',mama,b),('Cinco tejidos · Ganancias y pérdidas',multi+' '+sensibilidad,p)]:
        fragment+=f'<details><summary>{escape(title)}</summary><p>{escape(para)}</p><a href="{src["url"]}" target="_blank" rel="noreferrer">Consultar artículo ↗</a></details>'
    fragment+='<div style="padding:14px 0"><small>'+limite+'</small><br><a href="/r/EpiGenome-Cancer-y-edad.md" download>Descargar análisis y fuentes ↓</a></div></article></section>'
    index=root/'Automatizaciones/index.html'
    s=index.read_text(encoding='utf8')
    ini,fin='<!-- INICIO CPG -->','<!-- FIN CPG -->'
    if ini in s:s=s[:s.index(ini)]+s[s.index(fin)+len(fin):]
    marker='<section id="informes">'
    if s.count(marker)!=1:raise ValueError('Revisar versión del panel')
    temp=index.with_suffix('.html.tmp')
    temp.write_text(s.replace(marker,ini+fragment+fin+marker),encoding='utf8')
    temp.replace(index)
    print(pct,sube,baja)
if __name__=='__main__':generar(datos)
