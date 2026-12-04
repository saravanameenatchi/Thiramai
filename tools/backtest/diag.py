# Diagnostics for CUR: exit reasons, and what the stock did after each exit (60 / 120 days), and re-entry price vs exit price.
import sys,pickle,numpy as np,pandas as pd
from r10 import load_u,runq,BASE,START
rows=[]
for u in sys.argv[1:]:
    U=load_u(u)
    for k,D in U.items():
        s,why=runq(D,BASE,log=True); c=pd.Series(D['c'],index=D['idx']); p=s.values; idx=s.index
        W=dict(why); on=None
        for i in range(1,len(p)):
            if p[i]>0 and p[i-1]==0: on=i
            if p[i]==0 and p[i-1]>0 and on is not None:
                d=idx[i]
                if d<pd.Timestamp(START): on=None; continue
                j=np.searchsorted(c.index,d); nxt=np.where(p[i:]>0)[0]
                reb=c.iloc[np.searchsorted(c.index,idx[i+nxt[0]])]/c[d]-1 if len(nxt) else np.nan
                rows.append(dict(u=u,k=k.split('/')[-1][:-5],entry=idx[on],exit=d,why=W.get(d,'?'),ret=c[d]/c[idx[on]]-1,
                    f60=c.iloc[min(j+60,len(c)-1)]/c[d]-1,f120=c.iloc[min(j+120,len(c)-1)]/c[d]-1,
                    out=nxt[0] if len(nxt) else np.nan,rebuy=reb))
df=pd.DataFrame(rows); df.to_pickle('diag_'+'_'.join(sys.argv[1:])+'.pkl')
g=df.groupby(['u','why']).agg(n=('ret','size'),trade_ret=('ret','mean'),after60=('f60','median'),after120=('f120','median'),
   up20_in120=('f120',lambda x:(x>0.2).mean()),days_out=('out','median'),rebuy_vs_exit=('rebuy','median'))
print((g*[1,100,100,100,100,1,100]).round(1).to_string())
