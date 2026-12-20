const fs=require('fs');const {feats}=require('./feats');
const acc=JSON.parse(fs.readFileSync('../data/tokacc.json'));const corpus=Object.fromEntries(JSON.parse(fs.readFileSync('../data/corpus.json')).map(c=>[c.id,c.text]));
const rows=acc.map(r=>({id:r.id,cat:r.cat,o200:r.o200,cl100:r.cl100,claude:r.claude,f:feats(corpus[r.id])}));
fs.writeFileSync('../data/feats.json',JSON.stringify(rows));console.log(rows.length);
