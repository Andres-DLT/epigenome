from pathlib import Path
import csv,io,json,html
root=Path(__file__).resolve().parents[2]
out=root/'Informes'
panel=list(csv.DictReader((out/'EpiGenome-Sondas.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
ids={r['sonda']:r['gen'] for r in panel}
assert len(panel)==len(ids)==23
raw=json.loads(Path(__file__).with_name('tejidos.json').read_text())
assert raw['hash']=='b6fef4466f94668e5ba5c9186205adbf55d9a7d585013bb2e02b364a542e3c5b'
fam={'cg24319902':'1.5e-9 (epigenómico)','cg07122178':'0.0010219 (nominal)','cg03575666':'0.0167742 (nominal)'}
assert fam.keys()<=ids.keys()
tissues={'Colon':'Colon','Breast':'Mama','Prostate':'Próstata'}
hits={}
for sheet in raw['sheets']:
 for x in sheet['hits']:
  key=x[0],tissues[x[-1]]
  assert key not in hits and ids[x[0]]==x[-2] and 0<x[7]<.05 and x[2]<x[1]<x[3]
  hits[key]=x
assert len(hits)==13 and len({k[0] for k in hits})==12
assert hits['cg23359714','Colon'][1]>0>hits['cg23359714','Mama'][1]
assert not any(k[0]=='cg10406295' for k in hits)
def save(ext,data):
 path=out/('EpiGenome-Replica.'+ext)
 if path.exists():
  assert path.read_bytes()==data.encode(),path
 else:
  with path.open('xb') as f:f.write(data.encode())
buf=io.StringIO()
w=csv.writer(buf,delimiter=';')
w.writerow(list(panel[0])+['p_familias','GTEx_tejido','logFC','CI.L','CI.R','P.Value','adj.P.Val'])
table=[]
for r in panel:
 s=r['sonda']
 rows=[(t,x) for (i,t),x in hits.items() if i==s]
 for t,x in rows or [('',None)]:
  w.writerow(list(r.values())+[fam.get(s,''),t]+([*x[1:4],*x[6:8]] if x else ['']*5))
 cells=[r['gen'],s,r['filtro'],fam.get(s,'—')]
 for t in tissues.values():
  x=hits.get((s,t))
  cells.append(f'{x[1]:+.4f} · {x[7]:.3g}' if x else '—')
 cells.extend([r['p_pancreas'] or '—',r['p_BH_renal'] or '—'])
 table.append(cells)
save('csv','\ufeff'+buf.getvalue())
head=['Gen','Sonda','Sangre · Escocia','Familias · p','Colon','Mama','Próstata','Páncreas · p','Riñón · p BH']
intro=[
'De las 23 sondas, 12 aparecen en la tabla 3 de GTEx. Hay 9 asociaciones positivas en colon, una positiva en próstata y 3 negativas en mama. Cada celda de tejido muestra logFC y p ajustada del modelo de edad sobre valores M. Un guion indica dato no disponible en las tablas utilizadas. Las columnas de cáncer proceden de la fase 6.',
'cg23359714 de SFRP1 cambia de signo entre colon y mama. La tabla se describe como específica de un tejido, pero la misma sonda figura en ambas hojas con signos opuestos. Se conservan las dos filas. Hace falta contrastar formalmente la interacción con el tejido.',
'cg21517947 de SFRP1 merece seguimiento por su señal de edad en colon y su presencia en las listas de cáncer pancreático y renal. cg03170056 de TMEFF2 aparece en colon con p ajustada 0,0452. Son cruces exploratorios de estudios distintos. No estiman riesgo individual ni causalidad.',
'La pregunta principal sigue abierta. cg10406295 supera el umbral epigenómico en sangre escocesa, pero no figura en las listas seleccionadas de GTEx ni de Ali et al. Se necesita otra cohorte adulta en sangre con estimación, error y dirección. Una ausencia en listas filtradas no descarta asociación.',
'En 178 tumores pancreáticos la media de siete CpG de CGI2, incluida cg10406295, se correlaciona inversamente con el ARN mensajero de SFRP1 (Spearman −0,5808, IC 95 % de −0,6730 a −0,4709). Es evidencia regional. Falta comprobar la expresión para cada sonda.',
'En siete familias de 6 a 85 años, cg24319902 figura en la lista epigenómica aunque en Escocia no supera el filtro. cg07122178 aporta evidencia nominal donde faltaba estimación. La tabla familiar no aporta el signo del efecto. No se combinan coeficientes de distintos modelos ni se infiere utilidad clínica.']
sources={'Jain et al. · GTEx, tabla suplementaria 3':'https://doi.org/10.1186/s13072-024-00546-6','Ali et al. · sangre periférica, archivo 3':'https://doi.org/10.1186/s13148-015-0048-6','SFRP1 · figura 2C':'https://doi.org/10.3390/cancers15030683','Generation Scotland':'https://doi.org/10.7488/ds/3792'}
title='EpiGenome · Edad y metilación en distintos tejidos'
save('md','# '+title+'\n\n'+'\n\n'.join(intro)+'\n\n'+'\n'.join('| '+' | '.join(row)+' |' for row in [head,['---']*len(head),*table])+'\n\n'+'\n'.join('- ['+k+']('+v+')' for k,v in sources.items())+'\n')
esc=html.escape
page="""<!DOCTYPE html><html lang="es"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>EpiGenome · GTEx</title>
<style>body{margin:auto;padding:4vw;max-width:1250px;background:#f3f7f6;color:#123740;font:17px/1.5 system-ui}h1{line-height:1.1}p{max-width:90ch}table{border-collapse:collapse;background:white;width:100%;font-variant-numeric:tabular-nums}td,th{padding:11px;text-align:left;border-bottom:1px solid #d7e4df;white-space:nowrap}th{background:#123740;color:white;position:sticky;top:0}tr:hover{background:#e0f2ea}.up{color:#02654d}.down{color:#9a3c16}input,select{padding:10px;margin:6px;font:inherit;max-width:85%}a{color:#006c69}section{overflow:auto;max-height:66vh;font-size:14px}</style>
<b>LABORATORIO X1　 /　 FASE 07　 /　 21 DIC 2026</b><h1>"""+title+'</h1><p>'+intro[0]+"""</p><label>Gen o sonda <input type=search id=q></label><select aria-label="Tejido" id=t><option value="">Todos los tejidos</option><option value="4">Colon</option><option value="5">Mama</option><option value="6">Próstata</option></select> <output id=n>23 sondas</output><section><table><thead><tr>"""+''.join('<th>'+esc(h)+'</th>' for h in head)+'</tr></thead><tbody>'
for row in table:
 page+='<tr>'+''.join('<td class="'+('up' if c.startswith('+') else 'down' if c.startswith('-') else '')+'">'+esc(c)+'</td>' for c in row)+'</tr>'
page+='</tbody></table></section><h2>Interpretación y límites</h2>'+''.join('<p>'+esc(s)+'</p>' for s in intro[1:])+''.join('<p><a href="'+v+'">'+esc(k)+'</a></p>' for k,v in sources.items())
save('html',page+"""<script>const q=document.querySelector('#q'),t=document.querySelector('#t');q.oninput=t.onchange=()=>{let i=0;for(let r of document.querySelectorAll('tbody tr')){r.hidden=!(r.cells[0].innerText+' '+r.cells[1].innerText).toLowerCase().includes(q.value.trim().toLowerCase())||!!t.value&&r.cells[t.value].textContent==='—';if(!r.hidden)i++}document.querySelector('#n').textContent=i+' sondas'}</script></html>""")
print('23 sondas, 13 asociaciones GTEx, 3 familiares')

