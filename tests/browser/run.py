"""End-to-end browser tests for PromptScope. Seeded random data; writes results.json."""
import json, math, random, re, subprocess, sys, time, statistics as st
from playwright.sync_api import sync_playwright
random.seed(7)
import functools
print=functools.partial(print,flush=True)
T0=time.time()
def log(*a): print(f'[{time.time()-T0:6.0f}s]',*a)
import os
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.abspath(os.path.join(HERE,'..','..')); D=os.path.join(HERE,'..','data')
agents=json.load(open(f'{D}/agents.json')); corpus=json.load(open(f'{D}/corpus.json'))
R={'cost':{'checked':0,'mismatch':[]},'overflow':{'checked':0,'mismatch':[]},'stability':{'cases':0,'errors':[]},
   'xss':{'payloads':0,'executed':[]},'backup':{},'perf':[],'privacy':{},'mobile':{'states':0,'overflow':[]},'scorer':{'cases':0,'mismatch':[]},'persist':{}}
def money(v):
    if v==0: return '$0'
    if v<0.01: return '$'+format(v,'.4f')
    if v<1: return '$'+format(v,'.3f')
    return '$'+format(v,',.2f')
def parse_money(s): return float(s.replace('$','').replace(',',''))
def price(m,i,o):
    hi=m.get('th',0)>0 and i>m['th'] and (m.get('pin2',0)>0 or m.get('pout2',0)>0)
    return (i*(m['pin2'] if hi else m['pin'])+o*(m['pout2'] if hi else m['pout']))/1e6
def expected(m,total,turns,out,res):
    f=m.get('f',1); run=sum(price(m,(total+i*(out+res))*f,out) for i in range(turns))
    return price(m,total*f,out),run
srv=subprocess.Popen([sys.executable,'-m','http.server','8771','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
errs=[]; reqs=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1280,'height':900},accept_downloads=True)
    ctx.set_default_timeout(20000); pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.on('dialog',lambda d:(R['xss']['executed'].append('dialog:'+d.message),d.dismiss()))
    pg.goto('http://localhost:8771/index.html'); pg.wait_for_timeout(1200)
    pg.on('request',lambda r: reqs.append(r.url))
    pg.click('#resetModels'); pg.wait_for_timeout(200)
    def setin(a):
        pg.evaluate("""a=>{for(const [k,v] of Object.entries(a)){const el=document.getElementById(k);el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}}""",a)
        pg.wait_for_timeout(180)
    # ---- A. cost + overflow on 300 random agents
    for ai,a in enumerate(agents):
        if ai%25==0: log('cost agent',ai)
        setin({'sys':a['sys'],'tools':a['tools'],'hist':a['hist'],'user':a['user'],'turns':str(a['turns']),'outT':str(a['outT']),'resT':str(a['resT'])})
        total=int(pg.inner_text('#r-total').replace(',',''))
        models=pg.evaluate("JSON.parse(localStorage.getItem('ps_models2'))") if a is agents[0] else models
        rows=pg.evaluate("[...document.querySelectorAll('#fitT tbody tr')].map(tr=>[...tr.cells].map(c=>c.innerText.trim()))")
        act=[m for m in models if m.get('on',True)]
        for m,row in zip(act,rows):
            ec,er=expected(m,total,a['turns'],a['outT'],a['resT'])
            for label,exp,got in [('per call',ec,row[3]),('per run',er,row[4])]:
                R['cost']['checked']+=1
                g=parse_money(got); tol=max(abs(exp)*0.0005, 0.00006 if exp<0.01 else 0.0006 if exp<1 else 0.006)
                if abs(g-exp)>tol: R['cost']['mismatch'].append([a['id'],m['name'],label,money(exp),got])
            # overflow
            f=m.get('f',1); peak=(total+(a['turns']-1)*(a['outT']+a['resT'])+a['outT'])*f
            over=peak>m['ctx']; R['overflow']['checked']+=1
            if over:
                k=math.floor((m['ctx']/f-total-a['outT'])/max(1,a['outT']+a['resT']))+1
                exp_txt='Overflows now' if k<1 else f'Overflows at turn {k}'
            else: exp_txt='Fits full run'
            if row[6]!=exp_txt: R['overflow']['mismatch'].append([a['id'],m['name'],exp_txt,row[6]])
        # check overflow turn semantics: at turn k the context must really exceed
        nums=pg.evaluate("[...document.querySelectorAll('#r-total,#r-cx,#r-harn,#r-run')].map(e=>e.textContent)")
        if any(re.search(r'NaN|Infinity|undefined',x) for x in nums): R['stability']['errors'].append([a['id'],nums])
    log('stability start')
    # ---- B. stability: edge cases + random fuzz
    def fuzz(n):
        pools=[range(0x20,0x7f),range(0xa0,0x2ff),range(0x400,0x4ff),range(0x3040,0x30ff),range(0x4e00,0x4fff),range(0x1f300,0x1f64f),[0x200b,0x202e,0xfeff,0x0,0x7,0x1b,0xd800]]
        return ''.join(chr(random.choice(random.choice(pools))) for _ in range(n))
    cases=[c['text'] for c in corpus if c['cat']=='edge cases']+[fuzz(random.randint(0,4000)) for _ in range(200)]
    for i,txt in enumerate(cases):
        if i%25==0: log('fuzz',i)
        fld=random.choice(['sys','tools','hist','user'])
        num={'turns':random.choice(['','0','-5','1e9','abc','3.7','200']),'outT':random.choice(['','-1','99999999','12']),'resT':random.choice(['','NaN','5000'])}
        try:
            setin({fld:txt,**num})
        except Exception as e:
            R['stability']['errors'].append(['setinput',i,str(e)[:120]]); continue
        R['stability']['cases']+=1
        vals=pg.evaluate("[...document.querySelectorAll('#r-total,#r-cx,#r-harn,#r-run,#fitT tbody')].map(e=>e.textContent)")
        cx=int(pg.inner_text('#r-cx'))
        if any(re.search(r'NaN|Infinity|undefined|null',v) for v in vals) or not 0<=cx<=100: R['stability']['errors'].append([i,fld,[v[:80] for v in vals[:4]]])
    log('xss start')
    # ---- C. XSS payloads everywhere text is shown
    P=['<img src=x onerror="window.__xss=(window.__xss||0)+1">','"><svg onload="window.__xss=(window.__xss||0)+1">',"'><script>window.__xss=(window.__xss||0)+1</script>",'javascript:window.__xss=1','{{constructor.constructor("window.__xss=1")()}}','</option><img src=x onerror="window.__xss=(window.__xss||0)+1">']
    for pl in P:
        R['xss']['payloads']+=1
        pg.click('#agNew'); pg.fill('#dlgI',pl); pg.click('#dlgOk'); pg.wait_for_timeout(150)
        setin({'sys':pl,'user':pl})
        pg.click('#addModel'); 
        pg.evaluate("""pl=>{const ins=[...document.querySelectorAll('#modT input[data-k=name]')];const el=ins[ins.length-1];el.value=pl;el.dispatchEvent(new Event('input',{bubbles:true}));const pv=[...document.querySelectorAll('#modT input[data-k=prov]')].pop();pv.value=pl;pv.dispatchEvent(new Event('input',{bubbles:true}))}""",pl)
        pg.fill('#rLabel',pl); pg.fill('#rAcc','50'); pg.click('#runForm button[type=submit]'); pg.wait_for_timeout(150)
    # import a malicious backup
    evil={'app':'PromptScope','agents':[{'name':P[0],'sys':P[1]}],'models':[{'name':P[1],'prov':P[0],'ctx':1000,'pin':1,'pout':1}],'runs':[{'label':P[0],'agent':P[1],'model':P[5],'tok':1,'cx':'<b>9</b>','acc':50,'cost':1,'date':P[0]}]}
    pg.evaluate("document.querySelector('#data details').open=true"); pg.fill('#io',json.dumps(evil)); pg.click('#importBtn'); pg.wait_for_timeout(400)
    pg.click('#tourBtn'); [pg.click('#coachNext') for _ in range(7)]
    pg.wait_for_timeout(400)
    x=pg.evaluate("window.__xss||0"); inj=pg.evaluate("document.querySelectorAll('main img[src=x], main svg[onload], #runT script, #modT img').length")
    if x or inj: R['xss']['executed'].append(f'flag={x} injected_nodes={inj}')
    log('backup start')
    # ---- D. backup round-trip (plain + encrypted)
    state_before=pg.evaluate("({a:JSON.parse(localStorage.ps_agents).map(a=>[a.name,a.sys,a.tools,a.hist,a.user,String(a.turns)]),m:JSON.parse(localStorage.ps_models2).map(m=>[m.name,m.prov,m.ctx,m.pin,m.pout]),r:JSON.parse(localStorage.ps_runs2).filter(r=>!r.sample).map(r=>[r.label,r.agent,r.model,r.acc])})")
    for mode in ['plain','encrypted']:
        if mode=='encrypted': pg.check('#encChk')
        else: pg.uncheck('#encChk')
        with pg.expect_download() as d:
            pg.click('#dlBtn')
            if mode=='encrypted': pg.fill('#dlgI','long-test-passphrase'); pg.click('#dlgOk')
        path=d.value.path(); raw=open(path,encoding='utf8').read()
        pg.click('#wipeBtn'); pg.fill('#dlgI','DELETE'); pg.click('#dlgOk'); pg.wait_for_timeout(300)
        pg.set_input_files('#fileIn',path); pg.wait_for_timeout(300)
        if mode=='encrypted': pg.fill('#dlgI','long-test-passphrase'); pg.click('#dlgOk')
        pg.wait_for_timeout(1500)
        after=pg.evaluate("({a:JSON.parse(localStorage.ps_agents).map(a=>[a.name,a.sys,a.tools,a.hist,a.user,String(a.turns)]),m:JSON.parse(localStorage.ps_models2).map(m=>[m.name,m.prov,m.ctx,m.pin,m.pout]),r:JSON.parse(localStorage.ps_runs2).filter(r=>!r.sample).map(r=>[r.label,r.agent,r.model,r.acc])})")
        sa={tuple(x) for x in state_before['a']}; aa={tuple(x) for x in after['a']}
        R['backup'][mode]={'agents':f"{len(sa & aa)}/{len(sa)}",'models':f"{sum(1 for x in state_before['m'] if x in after['m'])}/{len(state_before['m'])}",'runs':f"{sum(1 for x in state_before['r'] if x in after['r'])}/{len(state_before['r'])}",'bytes':len(raw),'plaintext_visible':('<img' in raw) if mode=='encrypted' else None}
    # wrong password rejected
    pg.click('#wipeBtn'); pg.fill('#dlgI','DELETE'); pg.click('#dlgOk'); pg.wait_for_timeout(200)
    pg.set_input_files('#fileIn',path); pg.wait_for_timeout(300); pg.fill('#dlgI','wrong-passphrase'); pg.click('#dlgOk'); pg.wait_for_timeout(1500)
    R['backup']['wrong_password_rejected']='Wrong password' in pg.inner_text('#toast')
    # ---- H. persistence across reload
    pg.click('#agNew'); pg.fill('#dlgI','Persist check'); pg.click('#dlgOk'); setin({'sys':'persist me 123'})
    pg.reload(); pg.wait_for_timeout(800)
    R['persist']={'agent':pg.evaluate("document.querySelector('#agentSel').selectedOptions[0].textContent"),'sys':pg.input_value('#sys')}
    log('perf start')
    # ---- E. performance: large inputs
    base='The agent must verify the account, call the right tool and return JSON. '*10
    for target in [10_000,100_000,500_000]:
        txt=(base*(target//150+1))
        t0=time.time(); setin({'hist':txt}); pg.wait_for_function("t=>Number(document.querySelector('#r-total').textContent.replace(/,/g,''))>t*0.5",arg=target,timeout=30000)
        R['perf'].append({'target_tokens':target,'shown':pg.inner_text('#r-total'),'seconds_incl_120ms_debounce':round(time.time()-t0,2)})
    setin({'hist':''})
    log('scorer start')
    # ---- I. accuracy scorer vs Python reference
    def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^\w\s]|_',' ',s.lower())).strip()
    def f1(a,b):
        A=[w for w in norm(a).split(' ') if w];B=[w for w in norm(b).split(' ') if w]
        if not A or not B: return 1.0 if len(A)==len(B) else 0.0
        from collections import Counter
        c=sum((Counter(A)&Counter(B)).values())
        if not c: return 0.0
        p_,r_=c/len(A),c/len(B); return 2*p_*r_/(p_+r_)
    words=['refund','invoice','approved','denied','yes','no','escalate','42','the','order','shipped','Paris','JSON']
    pg.evaluate("document.querySelector('#scoreBox').open=true")
    for _ in range(60):
        n=random.randint(1,12); E=[' '.join(random.choices(words,k=random.randint(1,5))) for _ in range(n)]
        A=[e if random.random()<0.5 else ' '.join(random.choices(words,k=random.randint(1,6))) for e in E]
        mode=random.choice(['exact','contains','f1'])
        pg.fill('#exp','\n'.join(E)); pg.fill('#act','\n'.join(A)); pg.select_option('#mode',mode); pg.click('#scoreBtn')
        got=float(pg.input_value('#rAcc'))
        sc=[(1.0 if norm(a)==norm(e) else 0.0) if mode=='exact' else (1.0 if norm(e) in norm(a) else 0.0) if mode=='contains' else f1(a,e) for e,a in zip(E,A)]
        exp=round(sum(sc)/len(sc)*100,1); R['scorer']['cases']+=1
        if abs(got-exp)>0.05: R['scorer']['mismatch'].append([mode,exp,got])
    R['privacy']={'requests_after_load':len(reqs),'urls':reqs[:10]}
    log('mobile start')
    # ---- G. mobile layout under random states
    m=b.new_page(viewport={'width':360,'height':740})
    m.goto('http://localhost:8771/index.html'); m.wait_for_timeout(600)
    for a in agents[:40]:
        m.evaluate("""a=>{for(const [k,v] of Object.entries(a)){const el=document.getElementById(k);el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}}""",{'sys':a['sys'],'tools':a['tools'],'user':a['user']})
        m.wait_for_timeout(150); R['mobile']['states']+=1
        w=m.evaluate('document.documentElement.scrollWidth')
        if w>360: R['mobile']['overflow'].append([a['id'],w])
    b.close()
finally:
    srv.terminate()
R['page_errors']=errs
json.dump(R,open(f'{D}/browser_results.json','w'),indent=1)
print(json.dumps({k:(v if k not in('cost','overflow') else {'checked':v['checked'],'mismatches':len(v['mismatch']),'sample':v['mismatch'][:5]}) for k,v in R.items()},indent=1)[:6000])
