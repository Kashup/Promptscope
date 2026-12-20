// Compares PromptScope's in-browser estimator with reference tokenizers.
const fs=require('fs');
const html=fs.readFileSync(require('path').join(__dirname,'../../index.html'),'utf8');
const src=html.match(/function tok\(t\)\{[\s\S]*?return n\+cjk\}/)[0];
const tok=new Function(src+';return tok')();
const o200=require('gpt-tokenizer/cjs/encoding/o200k_base');const cl100=require('gpt-tokenizer/cjs/encoding/cl100k_base');
const {countTokens:claudeLegacy}=require('@anthropic-ai/tokenizer');
const corpus=JSON.parse(fs.readFileSync('../data/corpus.json'));
const res=[];const t0=Date.now();
for(const c of corpus){if(c.cat==='edge cases')continue;const t=c.text;const e=tok(t);
 const r={id:c.id,cat:c.cat,chars:t.length,est:e,o200:o200.countTokens(t),cl100:cl100.countTokens(t)};
 try{r.claude=claudeLegacy(t)}catch(err){r.claude=null}
 res.push(r)}
fs.writeFileSync('../data/tokacc.json',JSON.stringify(res));
const q=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s[Math.min(s.length-1,Math.floor(p*s.length))]};
function stats(rows,ref){const e=rows.filter(r=>r[ref]>0).map(r=>(r.est-r[ref])/r[ref]*100);const ab=e.map(Math.abs);
 return {n:e.length,bias:+(e.reduce((a,b)=>a+b,0)/e.length).toFixed(1),medAbs:+q(ab,.5).toFixed(1),p90Abs:+q(ab,.9).toFixed(1),within15:+(ab.filter(x=>x<=15).length/ab.length*100).toFixed(1)}}
const cats=['all',...new Set(res.map(r=>r.cat))];
for(const ref of ['o200','cl100','claude']){console.log('\n== vs',ref);for(const c of cats){const rows=c==='all'?res:res.filter(r=>r.cat===c);console.log(c.padEnd(18),JSON.stringify(stats(rows,ref)))}}
console.log('time ms',Date.now()-t0);
