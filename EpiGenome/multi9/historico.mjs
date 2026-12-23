import {writeFileSync,existsSync} from 'node:fs';
const terms={C:'cancer OR carcinoma OR glioma OR leukemia OR glioblastoma OR tumor OR oncology',A:'aging OR ageing OR longevity OR "epigenetic age" OR senescence',N:'Alzheimer OR Parkinson OR dementia OR neurodegeneration',M:'diabetes OR obesity OR insulin OR glucose',E:'smoking OR tobacco OR "air pollution" OR arsenic OR phthalate OR pollutant'};
for(const [k,t] of Object.entries(terms)){
 const dest=new URL('hist-'+k+'.json',import.meta.url);
 if(existsSync(dest))continue;
 const query='SRC:MED AND PUB_YEAR:[2005 TO 2019] AND TITLE:('+t+') AND TITLE_ABS:("DNA methylation" OR epigenetic) sort_date:y';
 const u=new URL('https://www.ebi.ac.uk/europepmc/webservices/rest/search');
 u.search=new URLSearchParams({query,format:'json',pageSize:'180'});
 const r=await fetch(u,{redirect:'error',signal:AbortSignal.timeout(35000)});
 if(!r.ok)throw Error('HTTP '+r.status);
 const rows=(await r.json()).resultList.result.filter(r=>r.source==='MED'&&/^\d+$/.test(r.id)&&r.title&&+r.pubYear<=2019).map(r=>[r.id,r.title]);
 console.log(k,rows.length);
 if(rows.length<25)throw Error('Revisar cobertura');
 writeFileSync(dest,JSON.stringify({query,rows}),{flag:'wx'});
}
