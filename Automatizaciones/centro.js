"use strict";
const $=id=>document.getElementById(id), put=(id,v)=>$(id).textContent=v;
const num=n=>n.toLocaleString("es-ES",{maximumFractionDigits:1});
const hora=t=>new Date(t*1000).toLocaleTimeString('es-MX',{hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
const fecha=t=>new Date(t*1000).toLocaleDateString('es-MX',{day:'numeric',month:'short'});
const svgNS='http://www.w3.org/2000/svg';
function tag(kind,cls='',txt=''){
  const n=document.createElement(kind);n.className=cls;n.textContent=txt;return n;
}
function icon(id){
  const el=document.createElementNS(svgNS,'svg'),use=document.createElementNS(svgNS,'use');
  use.setAttribute('href','#'+id);el.append(use);el.setAttribute('aria-hidden','true');return el;
}
function badge(tipo){
  const span=tag('span','icon '+tipo);
  span.append(icon(tipo==='epi'?'dna':'shield'));return span;
}
function download(path,txt){
  const a=tag('a','',txt);a.href=path;a.download=path.split('/').pop();a.append(icon('down'));return a;
}
function path(svg,d,color,w){
  const n=document.createElementNS(svgNS,'path');
  n.setAttribute('d',d);n.setAttribute('stroke',color);n.setAttribute('stroke-width',w);
  n.setAttribute('vector-effect','non-scaling-stroke');svg.append(n);
}
let data,tab='todo',limite=5,peticion=0,ocupado=false,timer,temporizador;
const pendiente=j=>['pendiente','activo'].includes(j.estado);
function toast(t){
  clearTimeout(timer);put('aviso',t);$('aviso').hidden=false;
  timer=setTimeout(()=>$('aviso').hidden=true,4000);
}
function metricas(m,rows){
  const specs=[
    ['cpu','CPU','%','Uso del procesador','#017364'],
    ['ram','Memoria','%','RAM en uso','#506dc9'],
    ['libre','Disco C','GiB','Espacio libre','#497187'],
    ['zona','Zona TZ01','°C','No mide el núcleo','#b7782e']
  ];
  $('metricas').replaceChildren(...specs.map(([key,label,unit,note,color])=>{
    const a=tag('article'),box=tag('div','flex'),total=tag('strong','',m[key]==null?'—':num(m[key]));
    if(m[key]!=null)total.append(tag('i','',' '+unit));box.append(total);
    const vals=rows.slice(0,24).reverse().map(r=>r[key]);
    if(vals.length>1&&vals.every(v=>v!=null)&&rows.slice(1,24).every((r,i)=>rows[i].t-r.t<=90)){
      const svg=document.createElementNS(svgNS,'svg');
      svg.setAttribute('viewBox','0 0 80 30');svg.setAttribute('preserveAspectRatio','none');svg.setAttribute('aria-hidden','true');
      const lo=Math.min(...vals),hi=Math.max(...vals),mid=(lo+hi)/2;
      path(svg,vals.map((v,i)=>(i?'L':'M')+(80*i/(vals.length-1))+' '+(15-24*(v-mid)/Math.max(hi-lo,1))).join(' '),color,1.6);
      box.append(svg);
    }
    a.append(tag('b','',label),box,tag('small','',note));
    a.title='Últimas '+vals.length+' muestras · escala relativa';return a;
  }));
}
function grafica(){
  if(!data?.rows.length)return;
  const fin=data.rows[0].t,seg=Number($('tramo').value)*60,inicio=fin-seg;
  const filas=data.rows.filter(r=>r.t>=inicio).reverse();
  const max=Math.min(100,Math.max(50,Math.ceil(Math.max(...filas.flatMap(r=>[r.cpu,r.ram]))/10)*10));
  put('ymax',max+' %');put('ymid',max/2+' %');put('lecturas',filas.length+' muestras');
  put('desde',hora(inicio));put('mitad',hora(fin-seg/2));put('hasta',hora(fin));
  $('chart').replaceChildren();
  for(const [k,col] of [['ram','#506dc9'],['cpu','#017364']]){
    const d=filas.map((r,i)=>(i&&r.t-filas[i-1].t<=90?'L':'M')+((r.t-inicio)*500/seg)+' '+(100-r[k]*100/max)).join(' ');
    path($('chart'),d,col,2);
  }
}
function piloto(m,old){
  const minutos=m.paso,termino=minutos===120;
  put('porcentaje',num(minutos*100/120)+' %');
  $('arco').setAttribute('stroke-dasharray',minutos+' 120');
  put('duracion',minutos+' / 120 min');
  const revisado=termino&&data.files.includes('/r/Cierre-piloto.md');
  put('faltan',termino?(revisado?'Continuidad verificada':'Pendiente de revisión'):'Faltan '+(120-minutos)+' min válidos');
  const enlace=document.querySelector('.hero .foot a');
  enlace.href=revisado?'/r/Cierre-piloto.md':'/r/Piloto-X1.md';
  enlace.textContent=revisado?'Cierre ↓':'Informe ↓';
  put('energia',m.red?'Con corriente externa':'Sin corriente confirmada');
  put('marcha',termino?'Finalizado':old?'Sin señal':m.ok?'En curso':'En pausa');
}
function renderLista(){
  const c=data.cola,cola=c.trabajos.filter(pendiente).reverse(),terminados=c.trabajos.filter(j=>!pendiente(j));
  const jobs=tab==='curso'?cola:tab==='fin'?terminados:[...cola,...terminados];
  put('resumen',c.bloqueo?(c.bloqueo+(cola.some(j=>j.estado==='activo')?' · termina la etapa actual':'')):
    cola.length?cola.length+' sin finalizar · una etapa a la vez':'Sin trabajos pendientes');
  put('pausa',c.pausa?'Reanudar cola':'Pausar cola');
  $('pausa').title='La pausa se aplica entre etapas. El piloto sigue activo.';
  const estados={completado:'Completado',pendiente:'En espera',activo:'En curso',fallido:'Fallido',cancelado:'Cancelado'};
  const lista=$('lista');lista.replaceChildren();
  if(!jobs.length){
    const empty=tag('div','empty');
    empty.append(tag('b','',tab==='fin'?'Sin ejecuciones anteriores':'La cola está vacía'),
      tag('p','',tab==='fin'?'Aquí aparecerán los resultados.':'Usa «Nuevo experimento» para añadir una validación.'));
    lista.append(empty);
  }
  for(const j of jobs.slice(0,limite)){
    const item=c.catalogo[j.tipo],row=tag('div','job'),main=tag('div','jobMain'),action=tag('div','action');
    main.append(tag('b','',item.proyecto+' · '+item.nombre));
    const detalle=j.error||(j.estado==='activo'?item.etapas[j.paso]:j.paso+'/'+item.etapas.length+' etapas');
    main.append(tag('small','',fecha(j.fin||j.creado)+' · '+hora(j.fin||j.creado)+' · '+detalle+(j.recuperado?' · reanudado':'')));
    if(j.estado==='pendiente'){
      const b=tag('button','','Cancelar');b.onclick=()=>cancelar(j);action.append(b);
    }else if(j.estado==='completado'||j.estado==='fallido'){
      const file='/r/Experimento-'+String(j.id).padStart(4,'0')+'.md';
      if(data.files.includes(file))action.append(download(file,'Informe'));
    }
    row.append(tag('small','jobid','#'+String(j.id).padStart(3,'0')),badge(j.tipo),main,tag('span','pill '+j.estado,estados[j.estado]),action);
    lista.append(row);
  }
  $('mas').hidden=jobs.length<=limite;
}
function proyectos(){
  $('proyectos').replaceChildren(...Object.entries(data.cola.catalogo).map(([tipo,item])=>{
    const a=tag('article'),h=tag('div','projectheader'),url=tag('a','',tipo==='epi'?'Abrir explorador ↗':'Abrir bóveda privada ↗');
    h.append(badge(tipo),tag('h3','',item.proyecto));
    url.href=data.movil&&tipo==='epi'?'https://andres-dlt.github.io/'+item.proyecto.toLowerCase()+'/':'/apps/'+item.proyecto+'.html';
    a.append(h,tag('p','',tipo==='epi'?'Metilación y edad epigenética. Solo datos agregados de estudios publicados.':'Bóveda experimental sin auditoría. Usa solo archivos y claves de prueba.'),url);return a;
  }));
}
function archivos(){
  const docs=data.files.slice().sort((a,b)=>a.includes('Experimento')-b.includes('Experimento'));
  $('archivos').replaceChildren(...docs.map(path=>{
    const a=download(path,'');a.className='file';
    a.prepend(icon('report'),tag('span','',a.download.replace(/\.md$/,'').replace(/^(Diario|Semanal|Experimento)-/,'$1 · ')));return a;
  }));
  put('copia','Última copia verificada · '+(data.copy||'pendiente'));
}
function render(){
  const m=data.rows[0],old=!m||Date.now()/1000-m.t>90;
  $('conexion').classList.toggle('old',old);
  put('conexion',old?'Sin muestra reciente':'En línea · '+hora(m.t));
  put('fecha',m?new Date(m.t*1000).toLocaleDateString('es-MX',{weekday:'long',day:'numeric',month:'long',year:'numeric'}).toUpperCase():'ESTACIÓN PRIVADA');
  $('alerta').hidden=!old;
  if(old)put('alerta','Falta una muestra reciente. Las validaciones quedan en espera.');
  if(m){metricas(m,data.rows);piloto(m,old);grafica()}
  renderLista();proyectos();archivos();
  for(const k of ['tasks','results','history','errors'])put(k,data[k].replace(/^# .*\n?/,'').trim()||'Sin registros');
  put('errtitle',data.errors?'Errores · revisar registro':'Errores · sin registros');
  put('acceso',data.movil?'Acceso privado · Tailscale':'Acceso local · Solo en la X1');
  $('nuevo').disabled=$('pausa').disabled=ocupado;
}
async function refresh(){
  const turno=++peticion;
  try{
    const res=await fetch('/datos',{cache:'no-store',signal:AbortSignal.timeout(8000)});
    if(res.status===401)return bloquear();
    if(!res.ok)throw Error();
    const d=await res.json();if(turno!==peticion)return;
    data=d;render();$('salir').disabled=false;
  }catch(e){
    if(turno!==peticion)return;
    put('conexion','Sin conexión');$('conexion').classList.add('old');
    $('nuevo').disabled=$('pausa').disabled=true;
    put('alerta','No se pudo actualizar el panel. Los últimos datos pueden estar desactualizados.');
    $('alerta').hidden=false;
  }finally{
    if(turno===peticion){
      clearTimeout(temporizador);
      temporizador=setTimeout(refresh,data?.cola.trabajos.some(pendiente)&&!data.cola.pausa?1800:12000);
    }
  }
}
async function orden(req,msg){
  if(ocupado||!data)return;
  ocupado=true;$('pausa').disabled=$('nuevo').disabled=true;
  try{
    const res=await fetch('/cola',{method:'POST',headers:{'Content-Type':'application/json','X-Laboratorio':data.token},body:JSON.stringify(req),signal:AbortSignal.timeout(8000)});
    if(res.status===401)return bloquear();
    if(!res.ok){toast(res.status===409?(await res.json()).error:'Orden rechazada. Actualiza el panel.');return}
    toast(msg);tab='todo';limite=5;tabs();
  }catch{toast('Sin confirmación. Comprueba la cola antes de repetir.')}
  finally{ocupado=false;await refresh()}
}
function tabs(){for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab))}
$('tabs').onclick=e=>{if(e.target.dataset.tab&&data){tab=e.target.dataset.tab;limite=5;tabs();renderLista()}};
$('mas').onclick=()=>{limite+=10;renderLista()};
$('pausa').onclick=()=>data.cola.pausa?orden({accion:'reanudar'},'Cola reanudada'):orden({accion:'pausar'},'Pausa entre etapas. El piloto continúa.');
$('tramo').onchange=grafica;
$('cerrar').onclick=()=>$('dialogo').close();
function cancelar(j){
  put('titulo','Cancelar trabajo #'+j.id);put('instruccion',data.cola.catalogo[j.tipo].nombre+'. El registro se conservará en el historial.');
  $('opciones').replaceChildren();put('confirmar','Confirmar cancelación');$('confirmar').disabled=false;
  $('confirmar').onclick=()=>{$('dialogo').close();orden({accion:'cancelar',id:j.id},'Trabajo cancelado')};
  $('dialogo').showModal();
}
$('nuevo').onclick=()=>{
  put('titulo','Nuevo experimento');
  put('instruccion','Elige una validación local. Las etapas se ejecutan en orden cuando hay recursos disponibles.');
  $('opciones').replaceChildren();let elegido;
  for(const [tipo,item] of Object.entries(data.cola.catalogo)){
    const label=tag('label'),r=tag('input'),text=tag('span');
    r.type='radio';r.name='tipo';r.value=tipo;
    r.disabled=data.cola.trabajos.some(j=>pendiente(j)&&j.tipo===tipo);
    if(!r.disabled&&!elegido){elegido=tipo;r.checked=true}
    r.onchange=()=>elegido=tipo;
    text.append(tag('b','',item.proyecto),tag('small','',r.disabled?'Ya está en la cola.':item.nota));
    label.append(r,text);$('opciones').append(label);
  }
  put('confirmar','Agregar a la cola');$('confirmar').disabled=!elegido;
  $('confirmar').onclick=()=>{$('dialogo').close();orden({accion:'agregar',tipo:elegido},'Trabajo añadido a la cola');location.hash='cola'};
  $('dialogo').showModal();
};
function nav(){document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash===(location.hash||'#inicio')))}
addEventListener('hashchange',nav);nav();refresh();
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});


function bloquear(){
  ++peticion;clearTimeout(temporizador);data=null;
  document.body.replaceChildren();location.replace('/');
}
$('salir').onclick=async()=>{
  if(!data)return;
  $('salir').disabled=true;
  try{
    const r=await fetch('/salir',{method:'POST',headers:{'Content-Type':'application/json','X-Laboratorio':data.token},body:'{}'});
    if(r.ok||r.status===401)return bloquear();
    throw Error();
  }catch{toast('No se confirmó el cierre. Revisa la conexión y vuelve a intentarlo.');$('salir').disabled=false;}
};
window.addEventListener('pagehide',()=>{document.body.style.visibility='hidden'});
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
