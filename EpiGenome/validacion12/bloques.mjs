import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createGunzip} from 'node:zlib';
import {createInterface} from 'node:readline';
import {Readable} from 'node:stream';
const ids=new Set(readFileSync(new URL('../../Informes/EpiGenome-CpG.sondas.csv',import.meta.url),'utf8').match(/cg\d{8}/g));
if(ids.size!==23)throw Error('Corte inválido');
ids.add('cg02388150');
const k=process.argv[2];
if(!['age','results'].includes(k))throw Error('Usar age o results');
const [url,size]=k==='age'?['https://datashare.ed.ac.uk/bitstreams/60d2f58d-f6f9-41ad-9994-d0c045970d9d/download',82135490]:['https://www.ewascatalog.org/static//docs/ewascatalog-results.txt.gz',173982584];
const out=new URL(k+'.json',import.meta.url);
if(existsSync(out))process.exit(0);
const chunk=4*1024**2,buf=Buffer.alloc(size);
let start=0,n=0;
async function worker(){
 while(start<size){
  const i=start;start+=chunk;const j=Math.min(size,start)-1;
  for(let a=1;a<=3;a++){
   try{
    const r=await fetch(url,{headers:{Range:'bytes='+i+'-'+j},signal:AbortSignal.timeout(100000)});
    if(r.status!==206||r.headers.get('content-range')!=='bytes '+i+'-'+j+'/'+size)throw Error('Rango inválido '+r.status);
    const b=Buffer.from(await r.arrayBuffer());
    if(b.length!==j-i+1)throw Error('Longitud');
    b.copy(buf,i);n++;if(n%5===0)console.log(k,n,'bloques');break;
   }catch(e){if(a===3)throw e;await new Promise(ok=>setTimeout(ok,1500*a))}
  }
 }
}
await Promise.all(Array.from({length:4},worker));
const hash=createHash('sha256').update(buf).digest('hex');
const lines=[];let count=0;
const input=Readable.from([buf]);
for await(const line of createInterface({input:k==='age'?input:input.pipe(createGunzip()),crlfDelay:Infinity})){
 if(!count||ids.has(line.split('\t',1)[0].replaceAll('"','')))lines.push(line);
 count++;
}
if(lines.length<2)throw Error('Revisar '+lines[0]);
console.log(k,count,lines.length,lines[0],lines[1].slice(0,180));
writeFileSync(out,JSON.stringify({url,utc:new Date(),hash,count,lines}),{flag:'wx'});
