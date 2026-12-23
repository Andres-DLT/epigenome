const q='(TITLE_ABS:SFRP1 OR TITLE_ABS:TMEFF2 OR TITLE_ABS:cg10406295 OR TITLE_ABS:cg17816908) AND (TITLE_ABS:methylation OR TITLE_ABS:epigenetic) AND (TITLE_ABS:cancer OR TITLE_ABS:aging OR TITLE_ABS:ageing)';
const url=new URL('https://www.ebi.ac.uk/europepmc/webservices/rest/search');
url.search=new URLSearchParams({query:q+' sort_date:y',format:'json',pageSize:'50'});
const res=await fetch(url,{redirect:'error',signal:AbortSignal.timeout(40000)});
if(!res.ok)throw Error('HTTP '+res.status);
const data=await res.json();
const rows=data.resultList.result.map(({source,id,title,firstPublicationDate})=>({source,id,title,firstPublicationDate}));
if(!rows.length||rows.length>50)throw Error('Revisar respuesta');
console.log(JSON.stringify(rows));
