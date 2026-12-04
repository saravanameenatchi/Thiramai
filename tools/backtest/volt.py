import glob,numpy as np,pandas as pd,sys
from multiprocessing import Pool
from sysim import load,prep
U={'U40':'data/*.json','U330':'sectors/*/*.json','U3':'r3/[A-Z]*/*.json'}
def one(a):
    u,p=a
    if 'SPY' in p: return []
    try:
        b=load(p)
        if len(b)<800: return []
        D=prep(b)
    except Exception: return []
    c=D['c']; n=len(c); W=D['wy']; vr=D['vr']; l=b.low.values; lo52=b.low.rolling(252).min().values
    sc=(W==4)&(vr>2.5)&(l<=lo52)
    R=[]
    fr=lambda j,t: c[j+t]/c[j]-1 if j+t<n else np.nan
    for j in range(260,n-1):
        if W[j]==1 and W[j-1]==4 and sc[max(0,j-250):j].any():
            R.append(dict(u=u,kind='EARLY',vr=vr[j],r126=fr(j,126),r252=fr(j,252),dd=(l[j+1:j+127].min()/c[j]-1) if j+1<n else np.nan))
        if D['trig'][j] and D['trend'][j]:
            R.append(dict(u=u,kind='PULLBACK',vr=vr[j],r126=fr(j,63),r252=fr(j,126),dd=(l[j+1:j+64].min()/c[j]-1) if j+1<n else np.nan))
    return R
if __name__=='__main__':
    jobs=[(u,p) for u,g in U.items() for p in glob.glob(g)]
    with Pool(4) as pl: R=sum(pl.map(one,jobs),[])
    d=pd.DataFrame(R).dropna(subset=['r252'])
    d['vb']=pd.cut(d.vr,[0,0.7,1.0,1.5,2.0,99],labels=['<0.7x','0.7-1x','1-1.5x','1.5-2x','>=2x'])
    for k,(a,b_) in {'EARLY':('12m','6m dip'),'PULLBACK':('6m','3m dip')}.items():
        x=d[d.kind==k]
        print(f'\n== {k} (fwd returns: r126/r252 = {"6m/12m" if k=="EARLY" else "3m/6m"})')
        g=x.groupby(['vb','u'],observed=True).agg(n=('r252','size'),win=('r252',lambda s:(s>0).mean()*100),med=('r252',lambda s:s.median()*100),dip=('dd',lambda s:s.median()*100)).round(1)
        print(g.unstack('u').to_string())
