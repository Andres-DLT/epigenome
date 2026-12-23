from pathlib import Path
import json,csv,io,html
root=Path(__file__).resolve().parents[2]
src=json.loads((root/'EpiGenome/datos/cancer_edad.json').read_text(encoding='utf8'))['multitejido']
def calcular(n,e):
 if type(n)!=int or type(e)!=int or e<=0 or n<0:raise ValueError('Conteo inválido')
 return n/e
integer=lambda n:format(n,",").replace(","," " )
fmt=lambda x:f'{x:.2f}'.replace('.',',')
def generar():
 out=io.StringIO()
 w=csv.writer(out,delimiter=';')
 w.writerow(['Cambio','Tejidos','Observados','Esperados','O/E','OR publicada','Figura','DOI'])
 cards=''
 for key,title,n,e,odds in [('ganancia','Ganancias',13808,7568,3.0),('perdida','Pérdidas',4593,5357,0.80)]:
  g=src[key]
  cards+='<section><h2>'+title+' de metilación</h2>'
  for label,a,b,o,f in [('Cinco tejidos',g['observado'],g['esperado'],g['or'],'4c'),('Sin piel',n,e,odds,'S6')]:
   r=calcular(a,b)
   w.writerow([title,label,a,b,fmt(r),fmt(o),f,'10.1111/acel.12744'])
   cards+=f'<p><strong>{label}</strong> · {integer(a)} ÷ {integer(b)} = <b>{fmt(r)}</b> · OR {fmt(o)}</p>'
   cards+=f'<div><i style="width:{r*50:.3f}%"></i></div>'
  cards+='</section>'
 csvdata=out.getvalue()
 page="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EpiGenome | Comparación por tejidos</title>
 <style>body{margin:4vh auto;padding:0 5%;max-width:810px;background:#f3f7f4;color:#163c37;font:16px/1.6 system-ui}h1,h2{line-height:1.15}section{background:white;padding:18px;border-radius:16px;margin:17px 0}div,i{display:block;border-radius:6px;height:13px;background:#e1eee7}div{position:relative}div:after{content:'';position:absolute;left:50%;border-left:2px solid #173229;top:-4px;height:21px}i{background:#1e917a}a,b{color:#006357}button{font:inherit;color:white;background:#006357;padding:12px;border:0;border-radius:10px}</style>
 <b>EpiGenome · Análisis de sensibilidad</b><h1>¿Cambian las coincidencias al retirar la piel?</h1><p>En los datos de Pérez y colaboradores, las pérdidas de metilación comunes al cáncer y al envejecimiento pasan de superar lo esperado por azar a quedar por debajo. Las ganancias permanecen por encima.</p>
 <p>Cada barra representa sitios CpG compartidos divididos entre los esperados. La escala va de 0 a 2. La línea marca 1, cuando ambos recuentos coinciden.</p>"""+cards+"""
 <p>El conjunto inicial incluye mama, riñón, tiroides, piel y cerebro. Al excluir la piel cambian los dos recuentos. La razón de momios (OR) procede del artículo y es distinta del cociente calculado. Estos grupos se solapan. El contraste no mide un efecto causal de la piel ni el riesgo personal de cáncer.</p>
 <button id="save">Descargar cuatro comparaciones en CSV</button><p><a href="https://onlinelibrary.wiley.com/doi/10.1111/acel.12744">Pérez et al. (2018), sección 2.5 y figura 4c</a> · <a href="https://pmc-oa-opendata.s3.amazonaws.com/PMC5946083.1/ACEL-17-e12744-s001.pdf#page=12">Figura S6, página 12</a></p>
 <script>document.querySelector('button').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(["""+json.dumps(chr(65279)+csvdata)+"""],{type:'text/csv'}));a.download='tejidos.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}</script></html>"""
 for ext,text in [('html',page),('csv',csvdata)]:
  (root/'Informes'/('EpiGenome-Tejidos.'+ext)).write_text(text,encoding='utf-8-sig' if ext=='csv' else 'utf8',newline='')
if __name__=='__main__':generar()
