// Evaluates the exact estimator code shipped in index.html.
const fs=require('fs'),zlib=require('zlib');
const html=fs.readFileSync(require('path').join(__dirname,'../../index.html'),'utf8');
const block=html.slice(html.indexOf('const TOKW='),html.indexOf('return Math.max(1,Math.round(n))}')+'return Math.max(1,Math.round(n))}'.length);
const tok=new Function(block+';return tok')();
const acc=JSON.parse(fs.readFileSync('../data/tokacc.json'));const corpus=Object.fromEntries(JSON.parse(fs.readFileSync('../data/corpus.json')).map(c=>[c.id,c.text]));
const crc=s=>zlib.crc32?zlib.crc32(s):null;
const q=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s[Math.min(s.length-1,Math.floor(p*s.length))]};
const out={};
for(const ref of ['o200','cl100','claude']){out[ref]={};
 for(const split of ['held-out','all']){
  for(const cat of ['all','prose','structured/code','JSON tool schemas','non-English']){
   const rows=acc.filter(r=>r[ref]>0&&(cat==='all'||r.cat===cat)&&(split==='all'||(zlib.crc32(Buffer.from(r.id))%10<3)));
   const e=rows.map(r=>(tok(corpus[r.id])-r[ref])/r[ref]*100),ab=e.map(Math.abs);
   out[ref][split+'|'+cat]={n:rows.length,bias:+(e.reduce((a,b)=>a+b,0)/e.length).toFixed(1),medAbs:+q(ab,.5).toFixed(1),p90Abs:+q(ab,.9).toFixed(1),within10:+(ab.filter(x=>x<=10).length/ab.length*100).toFixed(1),within15:+(ab.filter(x=>x<=15).length/ab.length*100).toFixed(1)};
 }}}
// per-text data for charts
const pts=acc.map(r=>({cat:r.cat,ref:r.o200,est:tok(corpus[r.id]),test:zlib.crc32(Buffer.from(r.id))%10<3}));
// speed
const big=Object.values(corpus).join('\n');const t0=process.hrtime.bigint();const n=tok(big);const ms=Number(process.hrtime.bigint()-t0)/1e6;
out.speed={chars:big.length,tokens:n,ms:+ms.toFixed(1)};
fs.writeFileSync('../data/shipped.json',JSON.stringify({out,pts}));
for(const ref in out)if(ref!=='speed'){console.log('==',ref);for(const k in out[ref])if(k.startsWith('held-out'))console.log(' ',k.padEnd(30),JSON.stringify(out[ref][k]))}
console.log('speed',out.speed);
