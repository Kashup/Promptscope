import json, zlib, numpy as np
from scipy.optimize import nnls
rows=json.load(open('data/feats.json'))
for r in rows: r['test']=zlib.crc32(r['id'].encode())%10<3
names=['short words','medium words','long words','long-word chars','digits','CJK chars','accented/Cyrillic/Greek words','  their chars','other scripts chars','emoji','newlines/indent','symbol chars']
def fit(ref):
    tr=[r for r in rows if not r['test'] and r[ref]]
    X=np.array([r['f'] for r in tr],float);y=np.array([r[ref] for r in tr],float)
    w=1/np.sqrt(y)  # balance short and long texts
    coef,_=nnls(X*w[:,None],y*w)
    return coef
def evaluate(coef,ref,sel):
    rs=[r for r in rows if sel(r) and r[ref]]
    est=np.array([np.dot(coef,r['f']) for r in rs]);y=np.array([r[ref] for r in rs])
    e=(est-y)/y*100;ab=np.abs(e)
    return dict(n=len(rs),bias=round(float(e.mean()),1),medAbs=round(float(np.median(ab)),1),p90Abs=round(float(np.percentile(ab,90)),1),within15=round(float((ab<=15).mean()*100),1),within25=round(float((ab<=25).mean()*100),1))
out={}
for ref in ['o200','cl100','claude']:
    c=fit(ref);out[ref]=dict(coef=[round(float(x),4) for x in c])
    print('\n==',ref,dict(zip(names,np.round(c,3))))
    cats=sorted(set(r['cat'] for r in rows))
    out[ref]['test']={'all':evaluate(c,ref,lambda r:r['test'])}
    print('TEST all',out[ref]['test']['all'])
    for cat in cats:
        out[ref]['test'][cat]=evaluate(c,ref,lambda r,cat=cat:r['test'] and r['cat']==cat);print('TEST',cat.ljust(18),out[ref]['test'][cat])
json.dump(out,open('data/fit.json','w'),indent=1)
