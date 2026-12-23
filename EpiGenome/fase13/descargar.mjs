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
add('CRC',epi+' AND TITLE:(colon OR colorectal OR rectal OR adenoma)',100,7);
add('BR',epi+' AND TITLE:(breast OR prostate OR bladder OR urothelial)',100,8);
add('GBM',epi+' AND TITLE:(glioma OR glioblastoma OR "brain tumor" OR "brain tumour")',100,5);
add('CLOCK',age+' AND TITLE_ABS:("DNA methylation" OR "epigenetic clock" OR "epigenetic clocks")',100,9);
add('GENES','TITLE:(SFRP1 OR TMEFF2 OR TP53 OR CDKN2A OR BRCA1 OR MLH1 OR DNMT1 OR TET2 OR GSTP1 OR ELOVL2 OR AHRR) AND TITLE_ABS:(epigenetic OR methylation)',100,6);
add('MECH','TITLE:("histone modification" OR "chromatin remodeling" OR "histone methylation" OR "histone acetylation" OR "DNA demethylation") AND TITLE_ABS:(cancer OR tumor OR aging OR ageing OR senescence)',100,5);
add('NEURO','TITLE:(Alzheimer OR Parkinson OR dementia OR neurodegeneration) AND TITLE_ABS:("DNA methylation" OR epigenetic OR methylome)',100,4);
add('META','TITLE:(diabetes OR obesity OR insulin OR glucose OR metabolic) AND TITLE_ABS:("DNA methylation" OR epigenetic OR methylome)',100,4);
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
