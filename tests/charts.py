import json, zlib, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT='charts'
old=json.load(open('data/tokacc.json')); sh=json.load(open('data/shipped.json'))['pts']
ink='#141210'; acc='#c8371e'; mut='#8a837b'; bg='#ffffff'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.edgecolor':'#cfc9c0','axes.labelcolor':ink,'xtick.color':mut,'ytick.color':mut,'axes.spines.top':False,'axes.spines.right':False})
test=[zlib.crc32(r['id'].encode())%10<3 for r in old]
oe=np.array([(r['est']-r['o200'])/r['o200']*100 for r,t in zip(old,test) if t and r['o200']>0])
ne=np.array([(p['est']-p['ref'])/p['ref']*100 for p in sh if p['test'] and p['ref']>0])
# 1 error distribution before/after
fig,ax=plt.subplots(figsize=(9,4.2),dpi=150)
bins=np.arange(-60,101,4)
ax.hist(np.clip(oe,-60,100),bins=bins,color='#cfc9c0',label=f'Before: median error {np.median(np.abs(oe)):.1f}%')
ax.hist(np.clip(ne,-60,100),bins=bins,color=acc,alpha=.9,label=f'After: median error {np.median(np.abs(ne)):.1f}%')
ax.axvspan(-15,15,color='#000',alpha=.04); ax.axvline(0,color=ink,lw=1)
ax.set_xlabel('Estimate vs real token count (o200k_base), % error'); ax.set_ylabel('Held-out texts')
ax.set_title('Token estimate error on 1,011 held-out texts',loc='left',fontsize=13,color=ink,fontweight='bold'); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(f'{OUT}/token-error.png'); plt.close(fig)
# 2 scatter after
fig,ax=plt.subplots(figsize=(6.2,5.6),dpi=150)
cats={'prose':ink,'structured/code':'#2a6f97','JSON tool schemas':acc,'non-English':'#d49a00'}
for c,col in cats.items():
    pts=[p for p in sh if p['test'] and p['cat']==c and p['ref']>0]
    ax.scatter([p['ref'] for p in pts],[p['est'] for p in pts],s=9,alpha=.6,color=col,label=f'{c} ({len(pts)})',edgecolors='none')
lim=[5,60000]; ax.plot(lim,lim,color=mut,lw=1,ls='--'); ax.fill_between(lim,[l*.85 for l in lim],[l*1.15 for l in lim],color='#000',alpha=.05,label='±15% band')
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel('Real tokens (OpenAI o200k_base)'); ax.set_ylabel('PromptScope estimate')
ax.set_title('Estimate vs real count, held-out texts',loc='left',fontsize=13,color=ink,fontweight='bold'); ax.legend(frameon=False,fontsize=9,loc='upper left')
fig.tight_layout(); fig.savefig(f'{OUT}/token-scatter.png'); plt.close(fig)
print('ok',len(oe),len(ne))
