// Builds the test corpus: real prompts + synthetic agent contexts + edge cases. Seeded for reproducibility.
const {parse}=require('csv-parse/sync');const fs=require('fs');
let s=42;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};const pick=a=>a[Math.floor(rnd()*a.length)];const ri=(a,b)=>a+Math.floor(rnd()*(b-a+1));
const rows=parse(fs.readFileSync('../data/prompts.csv'),{columns:true,relax_quotes:true,relax_column_count:true}).filter(r=>r.prompt&&r.prompt.trim());
const out=[];
rows.forEach((r,i)=>out.push({id:'real-'+i,cat:/[^\x00-\x7F]{20,}/.test(r.prompt)?'non-English':(r.type==='STRUCTURED'||/[{}<>;=]{6,}|```/.test(r.prompt)?'structured/code':'prose'),text:r.prompt}));
// synthetic tool schemas
const verbs=['get','list','create','update','delete','search','send','fetch','compute','validate'],nouns=['invoice','user','order','ticket','document','calendar_event','weather','repository','payment','report'];
const types=['string','number','integer','boolean'];
function tool(){const n=pick(verbs)+'_'+pick(nouns);const props={};const k=ri(1,6);for(let i=0;i<k;i++)props['p_'+pick(nouns)+i]={type:pick(types),description:pick(rows).prompt.slice(0,ri(20,120)).replace(/\s+/g,' ')};
 return {name:n,description:pick(rows).prompt.slice(0,ri(40,300)).replace(/\s+/g,' '),input_schema:{type:'object',properties:props,required:Object.keys(props).slice(0,ri(0,k))}}}
const agents=[];
for(let i=0;i<300;i++){const nt=ri(0,40),nh=ri(0,12);
 const tools=nt?JSON.stringify(Array.from({length:nt},tool),null,ri(0,1)?2:0):'';
 const hist=Array.from({length:nh},(_,j)=>(j%2?'Assistant: ':'User: ')+pick(rows).prompt.slice(0,ri(50,1500))).join('\n');
 agents.push({id:'agent-'+i,sys:pick(rows).prompt,tools,hist,user:pick(rows).prompt.slice(0,ri(20,800)),turns:ri(1,40),outT:ri(0,3000),resT:ri(0,8000),ntools:nt});
 out.push({id:'tools-'+i,cat:'JSON tool schemas',text:tools||'[]'});}
// multilingual + edge cases (synthetic, written for the test)
const ml=['Du bist ein hilfreicher Assistent für Kundenservice. Antworte immer höflich und auf Deutsch. Wenn der Kunde eine Rückerstattung über 100 € verlangt, eskaliere den Fall an einen Menschen.',
'Eres un asistente de investigación. Resume cada artículo en tres frases y cita siempre la fuente. Si no estás seguro, dilo claramente.',
'あなたは親切なアシスタントです。ユーザーの質問に日本語で簡潔に答えてください。わからない場合は正直に伝えてください。',
'你是一名专业的数据分析师。请用中文回答，并在需要时给出表格和代码示例。不要编造数据。',
'Ты — помощник по программированию. Отвечай на русском языке, приводи примеры кода на Python и объясняй каждую строку.',
'आप एक सहायक हैं। उपयोगकर्ता के प्रश्नों का उत्तर हिंदी में संक्षेप में दें।',
'أنت مساعد مفيد. أجب عن الأسئلة باللغة العربية بإيجاز ودقة.',
'Tu es un assistant juridique. Réponds en français, cite les articles de loi pertinents et précise que ceci ne constitue pas un conseil juridique.'];
ml.forEach((t,i)=>out.push({id:'ml-'+i,cat:'non-English',text:t.repeat(ri(1,6))}));
const edge=['','   ','\n\n\n','a','😀🚀✨'.repeat(50),'<script>alert(1)</script>','<img src=x onerror=alert(1)>','"\'`${}`\\\\','x'.repeat(50000),'1234567890'.repeat(500),'{"a":'.repeat(200),'\u0000\u0007\u001b[31m','\uD83D','‮RTL override text','​zero​width​spaces​'];
edge.forEach((t,i)=>out.push({id:'edge-'+i,cat:'edge cases',text:t}));
fs.writeFileSync('../data/corpus.json',JSON.stringify(out));fs.writeFileSync('../data/agents.json',JSON.stringify(agents));
const c={};out.forEach(o=>c[o.cat]=(c[o.cat]||0)+1);console.log('corpus',out.length,c,'agents',agents.length);
