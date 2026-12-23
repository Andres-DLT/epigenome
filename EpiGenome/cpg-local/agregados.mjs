import {createHash} from 'node:crypto';
import {writeFileSync,existsSync,mkdirSync} from 'node:fs';
export async function obtener(c,g){
 if(!['BRCA','PRAD','BLCA','COAD'].includes(c)||!['SFRP1','TMEFF2'].includes(g))throw Error('Fuera del corte');
 const url='https://ualcan.path.uab.edu/cgi-bin/TCGA-methyl-Result.pl?ctype='+c+'&genenam='+g;
 const r=await fetch(url,{signal:AbortSignal.timeout(30000),redirect:'error'});
 if(!r.ok)throw Error(String(r.status));
 const html=await r.text(),txt=html.replace(/<([0-9.]+E-\d+)</gi," LT$1<").replace(/<[^>]+>/g,' ').replace(/\s+/g,' ');
 const probes={};
 for(const [,id,tss] of txt.matchAll(/(cg\d{8}) (TSS200|TSS1500)/g)){
  if(probes[id]&&probes[id]!==tss)throw Error('Anotación ambigua');
  probes[id]=tss;
 }
 const charts=[];
 for(const block of html.split(/categories\s*:\s*\[/).slice(1)){
  const labels=block.split(']')[0].replace(/<br\s*\/?>/gi,' ').replace(/\s+/g,' ');
  if(!/Primary tumor|41\s*-\s*60/i.test(labels))continue;
  const groups=Array.from(labels.matchAll(/['"]([^'"]+?)\s*\(n=(\d+)\)['"]/g),m=>[m[1].trim(),Number(m[2])]);
  const medians=Array.from(block.matchAll(/\bmedian\s*:\s*([\d.]+)/g),m=>Number(m[1]));
  if(groups.length!==medians.length||!groups.length)throw Error('Revisar '+labels+' '+medians.length);
  charts.push(groups.map(([label,n],i)=>[label,n,medians[i]]));
 }
 const stats=Array.from(txt.matchAll(/(Normal-vs-Primary|Age\(41-60Yrs\)-vs-Age\(61-80Yrs\))\s+((?:LT)?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?=\s)/g),m=>[m[1],m[2].replace("LT","<")]);
 if(!txt.includes(g)||!Object.keys(probes).length||!charts.length||stats.length!==2)throw Error('Datos incompletos '+txt.match(/.{0,60}vs-Age.{0,30}/g)?.slice(-3));
 return {c,g,url,utc:new Date().toISOString(),hash:createHash('sha256').update(html).digest('hex'),probes,charts,stats};
}
if(import.meta.main)mkdirSync(new URL("corte/",import.meta.url),{recursive:true});
if(import.meta.main)for(const c of ['BRCA','PRAD','BLCA','COAD'])for(const g of ['SFRP1','TMEFF2']){
 const path=new URL('corte/'+c+'-'+g+'.json',import.meta.url);
 if(existsSync(path))continue;
 try{
 const x=await obtener(c,g);
 console.log(c,g,Object.keys(x.probes).length,JSON.stringify(x.charts),JSON.stringify(x.stats));
 writeFileSync(path,JSON.stringify(x,null,1),{flag:'wx'});
 }catch(e){console.error(c,g,e.message,e.cause?.code);process.exitCode=1}
 await new Promise(done=>setTimeout(done,600));
}
