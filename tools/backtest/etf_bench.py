# Index-ETF check (QQQ case, Nov 2026): LTI price-only rules vs buy & hold, SMA200 and 10-month SMA timing.
# Usage: python3 etf_bench.py <dir with Yahoo json of the ETFs>  (needs data/SPY.json next to sysim.py)
import sys,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sysim,numpy as np,pandas as pd
def stats(r):
    e=(1+r).cumprod(); y=len(r)/252
    return e.iloc[-1]**(1/y)*100-100,(e/e.cummax()-1).min()*100, r.mean()/r.std()*np.sqrt(252)
B=dict(qual='all',brk='none',brkAdd=False,brkArm=False,bv=1.5,trail=10,tbuf=.02,tdays=2,wait=20,starter=.5,init=3,maxi=.15)
out=[]
for p in sorted(glob.glob(sys.argv[1]+'/*.json')):
    t=os.path.basename(p)[:-5]; b=sysim.load(p); Dd=sysim.prep(b); c=b.close
    for s in ['2008-01-01','2016-01-01','2024-08-01']:
        r=c.pct_change()
        pos=sysim.run(Dd,dict(B,series=True),s,None).shift(1).fillna(0)
        rr=r.reindex(pos.index)
        m=rr*pos-pos.diff().abs().fillna(0)*0.0007
        s200=c.rolling(200).mean(); sm=(c>s200).astype(float).reindex(pos.index).shift(1).fillna(0)
        smr=rr*sm-sm.diff().abs().fillna(0)*0.0007
        me=c.resample('ME').last(); f=(me>me.rolling(10).mean()).astype(float).reindex(c.index,method='ffill').reindex(pos.index).shift(1).fillna(0)
        fr=rr*f-f.diff().abs().fillna(0)*0.0007
        for k,x in [('LTI',m),('B&H',rr),('SMA200 daily',smr),('10-month SMA',fr)]:
            cg,dd,sh=stats(x.dropna()); out.append(dict(t=t,s=s[:7],k=k,cagr=cg,dd=dd,sh=sh))
df=pd.DataFrame(out)
for s in df.s.unique():
    x=df[df.s==s]; print('\n== from',s,'(median of all ETFs)'); print(x.groupby('k')[['cagr','dd','sh']].median().round(2))
    print(x[x.t=='QQQ'].set_index('k')[['cagr','dd','sh']].round(2))
