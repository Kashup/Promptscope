import json, zlib, numpy as np
from scipy.optimize import nnls
rows=json.load(open('data/feats.json'))
for r in rows: r['test']=zlib.crc32(r['id'].encode())%10<3
REF='o200'
LAT=[0,1,2,3,4,9,10,11]; SCR=[5,6,7,8]
en=[r for r in rows if r['cat']!='non-English' and not r['test']]
X=np.array([[r['f'][i] for i in LAT] for r in en],float);y=np.array([r[REF] for r in en],float);w=1/np.sqrt(y)
cl,_=nnls(X*w[:,None],y*w)
coef=np.zeros(12);coef[LAT]=cl
ne=[r for r in rows if r['cat']=='non-English']
def fit_scr(sub):
    Xs=np.array([[r['f'][i] for i in SCR] for r in sub],float);base=np.array([np.dot(coef,r['f']) for r in sub]);ys=np.array([r[REF] for r in sub],float)
    c,_=nnls(Xs/np.sqrt(ys)[:,None],(ys-base)/np.sqrt(ys));return c
# leave-one-text-group-out CV over the non-English texts (by id)
errs=[]
for i,r in enumerate(ne):
    c=fit_scr(ne[:i]+ne[i+1:]);cc=coef.copy();cc[SCR]=c;e=(np.dot(cc,r['f'])-r[REF])/r[REF]*100;errs.append(abs(e))
coef[SCR]=fit_scr(ne)
def ev(sel):
    rs=[r for r in rows if sel(r) and r[REF]];est=np.array([np.dot(coef,r['f']) for r in rs]);yy=np.array([r[REF] for r in rs]);e=(est-yy)/yy*100;ab=np.abs(e)
    return dict(n=len(rs),bias=round(float(e.mean()),1),medAbs=round(float(np.median(ab)),1),p90Abs=round(float(np.percentile(ab,90)),1),within15=round(float((ab<=15).mean()*100),1))
print('coef',list(np.round(coef,4)))
print('non-English leave-one-out: median abs',round(float(np.median(errs)),1),'p90',round(float(np.percentile(errs,90)),1),'within15',round(float((np.array(errs)<=15).mean()*100),1))
for cat in ['prose','structured/code','JSON tool schemas']: print('TEST',cat,ev(lambda r,c=cat:r['test'] and r['cat']==c))
print('TEST all English-script',ev(lambda r:r['test'] and r['cat']!='non-English'))
json.dump({'coef':[round(float(x),4) for x in coef],'ne_loo':errs},open('data/coef.json','w'))
