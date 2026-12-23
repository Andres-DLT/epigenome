import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
const here=fileURLToPath(new URL('.',import.meta.url)),dir=join(here,'cortes');
fs.mkdirSync(dir,{recursive:true});
const tasks=[];
const base='SRC:MED AND HAS_ABSTRACT:Y AND FIRST_PDATE:[2000-01-01 TO 2025-12-31] AND ';
const epi='TITLE:("DNA methylation" OR epigenetic OR epigenome OR epigenetics OR methylome OR "CpG methylation")';
const ca='TITLE:(cancer OR tumour OR tumor OR carcinoma OR glioma OR glioblastoma OR leukemia OR lymphoma OR melanoma OR oncology OR sarcoma)';
const age='TITLE:(aging OR ageing OR "epigenetic age" OR "biological age" OR "age acceleration" OR age-related OR clocks OR longevity OR senescence)';
function add(group,query,n,pages=1) {
 tasks.push([group,base+query+' sort_date:y',n,pages]);
}
add('CA',epi+' AND '+ca,150,26);
add('AGE',epi+' AND TITLE_ABS:(aging OR ageing OR senescence OR longevity OR "age-related")',150,18);
add('OTHER',epi+' AND TITLE_ABS:(brain OR metabolic OR inflammation OR cardiovascular OR diabetes)',150,14);
const hash=b=>createHash('sha256').update(b).digest('hex');
const delay=t=>new Promise(ok=>setTimeout(ok,t));
const endpoint='https://www.ebi.ac.uk/europepmc/webservices/rest/search';
async function download([group,query,pageSize,pages]){
 let cursorMark='*';
 for(let page=1;page<=pages;page++){
  const path=join(dir,group+'-'+page+'.json');
  if(fs.existsSync(path)){
   const snap=JSON.parse(fs.readFileSync(path,'utf8'));
   if(snap.query!==query||snap.pageSize!==pageSize||snap.cursorMark!==cursorMark)throw Error('Corte existente distinto');
   if(!snap.next||snap.rows.length<pageSize)break;
   cursorMark=snap.next;continue;
  }
  const url=new URL(endpoint);
  url.search=new URLSearchParams({query,resultType:'core',format:'json',pageSize:String(pageSize),cursorMark});
  let data,b;
  for(let n=0;n<3;n++){
   try{
    const r=await fetch(url,{signal:AbortSignal.timeout(65000),redirect:'error',headers:{accept:'application/json'}});
    if(!r.ok)throw Error('HTTP '+r.status);
    b=Buffer.from(await r.arrayBuffer());
    data=JSON.parse(b.toString('utf8'));
    if(!Array.isArray(data.resultList?.result))throw Error('Respuesta vacía');
    break;
   }catch(err){
    console.log(group,page,'intento',n+1,err.message);
    if(n===2)throw err;
    await delay(1500*(n+1));
   }
  }
  const rows=data.resultList.result.map(x=>({
    id:x.id,source:x.source,pmid:x.pmid,title:x.title,abstract:x.abstractText||'',doi:x.doi||'',
    journal:x.journalInfo?.journal?.title||x.journalInfo?.journal?.medlineAbbreviation||'',
    year:x.pubYear,date:x.firstPublicationDate||'',types:x.pubTypeList?.pubType||[],language:x.language||'',license:x.license||'',pmcid:x.pmcid||'',status:x.publicationStatus||''
  }));
  if(!rows.length)throw Error('Sin resultados en '+group);
  const next=data.nextCursorMark||'';
  const snap={group,endpoint,query,pageSize,cursorMark,next,hitCount:data.hitCount,retrieved:new Date().toISOString(),responseSha256:hash(b),rows};
  fs.writeFileSync(path,JSON.stringify(snap),{flag:'wx'});
  console.log(group,page,rows.length,'/',data.hitCount);
  if(!next||next===cursorMark||rows.length<pageSize)break;
  cursorMark=next;
  await delay(400);
 }
}
async function worker(){
 while(tasks.length){
  const t=tasks.shift();
  try{await download(t)}
  catch(e){console.error(t[0],e.message);process.exitCode=1}
  await delay(450);
 }
}
await Promise.all([worker(),worker()]);
