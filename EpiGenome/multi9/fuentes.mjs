const queries={
 CA:'(cancer OR tumor) AND (aging OR ageing OR "epigenetic age")',
 AG:'("epigenetic aging" OR "epigenetic age" OR "epigenetic clock")',
 NE:'(Alzheimer OR Parkinson)',
 ME:'("type 2 diabetes" OR "insulin resistance")',
 EX:'(smoking OR "air pollution")'
};
for(const [key,s] of Object.entries(queries)){
 try{
  const url=new URL('https://www.ebi.ac.uk/europepmc/webservices/rest/search');
  const query='SRC:MED AND HAS_ABSTRACT:Y AND TITLE:("DNA methylation" OR epigenetic) AND TITLE:'+s.replace(' AND ',' AND TITLE:')+' sort_date:y';
  url.search=new URLSearchParams({query,format:'json',pageSize:['CA','AG'].includes(key)?'14':'7'});
  const r=await fetch(url,{redirect:'error',signal:AbortSignal.timeout(20000)});
  if(!r.ok)throw Error('HTTP '+r.status);
  const items=(await r.json()).resultList.result;
  if(!items.length)throw Error('Vacío');
  for(const row of items)if(row.source==='MED' && /^\d{5,10}$/.test(row.id)&&row.title)console.log(JSON.stringify(['MED-'+row.id,row.title,row.firstPublicationDate||'',key]));
 }catch(e){console.error(key,e.message);process.exitCode=1}
}
