import {createGunzip} from 'node:zlib';
import {createHash} from 'node:crypto';
import {createInterface} from 'node:readline';
import {Readable} from 'node:stream';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
const ids=new Set(readFileSync(new URL('../../Informes/EpiGenome-CpG.sondas.csv',import.meta.url),'utf8').match(/cg\d{8}/g));
if(ids.size!==23)throw Error('Corte inválido');
const sources={
 info:'https://datashare.ed.ac.uk/bitstreams/0e02f231-5c9e-4a16-8d4a-5b50b5701b45/download',
 age:'https://datashare.ed.ac.uk/bitstreams/60d2f58d-f6f9-41ad-9994-d0c045970d9d/download',
 studies:'https://www.ewascatalog.org/static//docs/ewascatalog-studies.txt.gz',
 results:'https://www.ewascatalog.org/static//docs/ewascatalog-results.txt.gz'
};
for(const [k,url] of Object.entries(sources)){
 const out=new URL(k+'.json',import.meta.url);
 if(existsSync(out))continue;
 try{
 const r=await fetch(url,{signal:AbortSignal.timeout(240000)});
 if(!r.ok)throw Error(String(r.status));
 const hash=createHash('sha256'),lines=[];
 let count=0;
 const stream=Readable.fromWeb(r.body);
 stream.on('data',x=>hash.update(x));
 const reader=createInterface({input:url.endsWith('.gz')?stream.pipe(createGunzip()):stream,crlfDelay:Infinity});
 for await(const line of reader){
  const first=line.slice(0,10);
  if(count===0||k==='info'||k==='studies'||ids.has(first)||ids.has(line.split('\t',1)[0].replaceAll('"','')))lines.push(line);
  count++;
 }
 if(count<2||lines.length<2||lines[0].includes('<html'))throw Error('Revisar '+count+' '+lines[0]?.slice(0,100));
 console.log(k,count,lines.length,lines[0].slice(0,250),lines[1].slice(0,150));
 writeFileSync(out,JSON.stringify({url,utc:new Date(),hash:hash.digest('hex'),count,lines}),{flag:'wx'});
 }catch(e){console.error(k,e.message,e.cause?.message);process.exitCode=1}
}
