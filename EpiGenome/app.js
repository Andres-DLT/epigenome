import {hegi,horvath} from './datos/resumen.json'
const $=id=>document.getElementById(id);
const decimal=(v,n=1)=>v.toFixed(n).replace('.',',');
const p=v=>String(v).replace('.',',');
const enlace=(u,label)=>`<a target="_blank" rel="noreferrer noopener" href="${u}">${label}</a>`;
const tabla=(cols,rows)=>`<div class="scroll" tabindex="0" role="region" aria-label="Datos del estudio"><table><thead><tr>${cols.map(h=>'<th scope="col">'+h+'</th>').join('')}</tr></thead><tbody>${rows.map(items=>'<tr>'+items.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`;
let edad=false,verTabla=false,seleccion=2,csv;
function mostrarCancer(){
 const [con,sin]=hegi.grupos;
 const diferencia=g=>decimal(g.combinado-g.rt);
 $('title').textContent='Supervivencia en glioblastoma';
 $('unit').innerHTML='Mediana en meses según la metilación del promotor de <i>MGMT</i>.';
 const datos=hegi.grupos.flatMap(g=>['rt','combinado'].map(t=>[
   g.estado,t==='rt'?'RT':'RT + TMZ',g['n_'+t],decimal(g[t]),...g['ic95_'+t].map(v=>decimal(v)),p(g.p),hegi.doi
 ]));
 csv=[['Promotor MGMT','Tratamiento','Participantes','Mediana (meses)','IC 95 % inferior','IC 95 % superior','p entre tratamientos en el subgrupo','DOI'],...datos];
 const barras=g=>`<div class="labels"><strong>${g.estado}</strong><small>${g.n} participantes</small></div>
 <div class="bands">${['rt','combinado'].map(t=>`<div class="barline"><span class="fill ${t==='rt'?'alt':''}" style="width:${100*g[t]/24}%"></span><span>${decimal(g[t])}</span></div>`).join('')}</div>`;
 $('plot').innerHTML=verTabla?
 tabla(['Promotor','Terapia','n','Meses','IC 95 %'],datos.map(r=>[...r.slice(0,4),r[4]+'–'+r[5]]))+
 '<p class="tip">RT = radioterapia. TMZ = temozolomida. IC = intervalo de confianza de la mediana en meses.</p>':
 '<div class="legend"><span><b></b>Radioterapia</span><span><b></b>Radioterapia + temozolomida</span></div>'+
 hegi.grupos.map(barras).join('')+'<div class="axis"><span>0</span><span>6</span><span>12</span><span>18</span><span>24</span></div>';
 $('insight').innerHTML=`<strong>${diferencia(con)} meses</strong>
 <p>Es la diferencia entre las medianas de supervivencia con el tratamiento combinado y con radioterapia sola en el grupo metilado. En el grupo sin metilación fue de ${diferencia(sin)} meses.</p>
 <p>Esta comparación describe dos grupos. Por sí sola no demuestra que la metilación determine el beneficio del tratamiento.</p>`;
 const links=hegi.fuentes_complementarias;
 $('methods').innerHTML=`<p>En el ${enlace(links[0],'ensayo original')} participaron ${hegi.total} personas. Solo en ${hegi.evaluables} se pudo evaluar la metilación de <i>MGMT</i>. Este subconjunto podría diferir de la población completa. Los tratamientos corresponden al protocolo histórico del ensayo.</p>
 <p>La mediana es el tiempo en que la supervivencia estimada alcanza el 50 %. Restamos la mediana de radioterapia sola a la de la combinación dentro de cada subgrupo. Esta resta no mide cuántos meses gana cada paciente.</p>
 <p>Los contrastes de supervivencia entre tratamientos dieron p = ${p(con.p)} en el grupo metilado y p = ${p(sin.p)} en el no metilado. Comparar estos valores p no equivale a probar una interacción entre metilación y tratamiento. Consulta los intervalos de confianza de las medianas en la tabla.</p>
 <p>Fuentes adicionales para los tamaños por brazo, intervalos y valores p en ${enlace(links[1],'tabla A1')}, ${enlace(links[2],'tabla A2')}, ${enlace(links[3],'tabla 1')} y ${enlace(links[4],'discusión de la literatura')}.</p>`;
}
function tejido(){
 const t=horvath.tejidos[seleccion];
 document.querySelectorAll('.tissue').forEach((b,i)=>b.setAttribute('aria-pressed',i===seleccion));
 $('insight').innerHTML=`<strong>${verTabla?'Conjunto global':t.tejido}</strong>
 <p>${verTabla?'El conjunto de prueba completo':('El panel '+t.panel)} muestra un error absoluto mediano de ${decimal(verTabla?horvath.global.error:t.error)} años. La correlación con la edad cronológica es r = ${decimal(verTabla?horvath.global.r:t.r,2)}.</p>
 <p>${verTabla?'El estudio incluye más muestras que las mostradas en esta selección.':'El error global publicado fue de '+decimal(horvath.global.error)+' años.'} Las diferencias entre tejidos pueden reflejar las edades y cohortes estudiadas.</p>
 <p>Este error mide la precisión del reloj al estimar la edad, sin indicar si un tejido envejece más rápido.</p>`;
}
function mostrarEdad(){
 $('title').textContent='Precisión del reloj epigenético';
 $('unit').textContent='Mediana del error absoluto en años.'+(verTabla?'':' Una barra más corta indica menos error.');
 const datos=[...horvath.tejidos,{...horvath.global,tejido:'Conjunto global'}].map(t=>[t.tejido,decimal(t.error),decimal(t.r,2),t.panel,horvath.doi]);
 csv=[['Muestra','Mediana del error absoluto (años)','r de Pearson','Panel','DOI'],...datos];
 $('plot').innerHTML=verTabla? tabla(['Muestra','Error (años)','r','Panel'],datos.map(r=>r.slice(0,4))):
 horvath.tejidos.map(t=>`<button class="tissue" aria-pressed="false">${t.tejido}<span><i class="fill" style="width:${100*t.error/18}%"></i></span><b>${decimal(t.error)}</b></button>`).join('')+'<p class="tip">Selecciona una muestra para consultar la correlación y el panel original.</p>';
 document.querySelectorAll('.tissue').forEach((b,i)=>b.onclick=()=>{seleccion=i;tejido()});
 tejido();
 $('methods').innerHTML=`<p>La figura 2 de Horvath compara edades estimadas a partir de la metilación del ADN y edades cronológicas. Aquí se muestran ocho paneles de prueba seleccionados. El resultado global (2A) procede del artículo y abarca más datos que estos ocho paneles.</p>
 <p>Para cada muestra se toma la distancia entre edad estimada y real, en años y sin signo. El gráfico muestra la mediana de esas distancias. La correlación de Pearson (r) resume la asociación lineal entre ambas edades. Una correlación alta puede coexistir con errores grandes.</p>
 <p>Las cohortes tienen composiciones y rangos de edad diferentes. Estos datos no permiten evaluar un tratamiento, medir rejuvenecimiento ni diagnosticar enfermedad. Consulta también la ${enlace(horvath.errata,'corrección del artículo')}.</p>`;
}
function render(){
 const estudio=edad?horvath:hegi;
 for(const [id,val] of Object.entries({chart:!verTabla,table:verTabla,age:edad,cancer:!edad}))$(id).setAttribute('aria-pressed',val);
 $('reference').textContent=estudio.referencia;
 $('source').href=estudio.url;
 if(edad)mostrarEdad();else mostrarCancer();
}
$('age').onclick=()=>{edad=true;render()};
$('cancer').onclick=()=>{edad=false;render()};
$('chart').onclick=()=>{verTabla=false;render()};
$('table').onclick=()=>{verTabla=true;render()};
$('guide').onclick=()=>$('help').showModal();
document.querySelector('.close').onclick=()=>$('help').close();
$('download').onclick=()=>{
 const contenido=csv.map(r=>r.join(';')).join('\r\n');
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob(['\ufeff',contenido],{type:'text/csv;charset=utf-8'}));
 a.download=edad?'Horvath-2013.csv':'Hegi-2005.csv';a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
render();
