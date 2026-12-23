import {spawnSync} from 'node:child_process';
const url='https://pmc-oa-opendata.s3.amazonaws.com/PMC11308253.1/13072_2024_546_MOESM4_ESM.xlsx';
const size=32778158,buf=Buffer.alloc(size),step=4194304;
let pos=0;
async function worker(){
 while(pos<size){
  const i=pos;pos+=step;const j=Math.min(size,pos)-1;
  const r=await fetch(url,{headers:{Range:'bytes='+i+'-'+j},signal:AbortSignal.timeout(120000)});
  if(r.status!==206||r.headers.get('content-range')!=='bytes '+i+'-'+j+'/'+size)throw Error('Revisar fuente '+r.status);
  const data=Buffer.from(await r.arrayBuffer());if(data.length!==j-i+1)throw Error('Revisar longitud');
  data.copy(buf,i)
 }
}
await Promise.all([worker(),worker(),worker()]);
const p=spawnSync('python',['EpiGenome/replica-local/extraer.py'],{input:buf,timeout:180000});
console.log(p.stdout.toString().slice(0,1400),p.stderr.toString().slice(0,400));if(p.status!==0)process.exitCode=1;
