import {createHash} from 'node:crypto';
import fs from 'node:fs';
const url="https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2808250/fullTextXML";
const r=await fetch(url,{signal:AbortSignal.timeout(35000)});
if(!r.ok)throw Error('Consulta '+r.status);
const xml=await r.text(), tables=[];
for(const match of xml.matchAll(/<table-wrap[ >][\s\S]*?<\/table-wrap>/g)){
 const clean=t=>t.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
 const rows=[...match[0].matchAll(/<tr[ >][\s\S]*?<\/tr>/g)].map(x=>clean(x[0]));
 const title=clean(match[0].split('<table>')[0]).slice(0,135);
 if(!rows.some(x=>x.match(/SFRP1|TMEFF2/)))continue;
 console.log(title,rows.slice(0,3));
 const keep=new Set([0,1,2]);
 rows.forEach((s,j)=>{if(/SFRP1|TMEFF2/.test(s))for(let k=j;k<j+3;k++)keep.add(k)});
 const selected=rows.filter((s,j)=>keep.has(j));console.log(selected.slice(3));
 tables.push({title,selected});
}
if(!tables.length)throw Error('Tablas');
let b=JSON.stringify({url,sha256:createHash('sha256').update(xml).digest('hex'),tables});
const file=new URL('colon.json',import.meta.url);
if(!fs.existsSync(file))fs.writeFileSync(file,b,{flag:'wx'});
if(fs.readFileSync(file,'utf8')!==b)throw Error('Otra versión');
