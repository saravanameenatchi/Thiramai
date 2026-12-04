# Index-ETF check (QQQ case, Nov 2026): entry/exit variants of the LTI price rules on ETFs.
# Usage: python3 etf_variants.py <dir with Yahoo json of the ETFs>
import sys,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sysim,numpy as np,pandas as pd
D0=sys.argv[1]
B=dict(qual='all',brk='none',brkAdd=False,brkArm=False,bv=1.5,trail=10,tbuf=.02,tdays=2,wait=20,starter=.5,init=3,maxi=.15)
V={'CUR':{},'WAIT5':dict(wait=5),'FULL_AT_SETUP':dict(wait=1,starter=1),'TREND_3%/5d':dict(tbuf=.03,tdays=5),
   'DEATHX_EXIT':dict(tex='cross'),'FULL+3%/5d':dict(wait=1,starter=1,tbuf=.03,tdays=5)}
rows=[]
for p in sorted(glob.glob(D0+'/*.json')):
    t=os.path.basename(p)[:-5]
    if t=='SPY.json': pass
    Dd=sysim.prep(sysim.load(p))
    for per,(s,e) in {'2008-26':('2008-01-01',None),'2016-26':('2016-01-01',None),'Aug24-now':('2024-08-01',None)}.items():
        for k,v in V.items():
            r=sysim.run(Dd,dict(B,**v),s,e)
            if r: rows.append(dict(t=t,per=per,v=k,cagr=r['cagr']*100,dd=r['dd']*100,bh=r['bh']*100,ntr=r['ntr'],exp=r['exp']*100))
df=pd.DataFrame(rows)
pd.set_option('display.width',200)
for per in ['2008-26','2016-26','Aug24-now']:
    x=df[df.per==per]
    print('\n==',per,'CAGR (median across ETFs) / median maxDD / trades / beats B&H count')
    g=x.groupby('v').agg(cagr=('cagr','median'),dd=('dd','median'),ntr=('ntr','median'),exp=('exp','median'))
    g['B&H']=x.groupby('v').bh.median(); g['beats']=x.groupby('v').apply(lambda y:(y.cagr>y.bh).sum())
    print(g.round(1).reindex(list(V)))
    print(x[x.t.isin(['QQQ','SPY'])].pivot(index='v',columns='t',values='cagr').round(1).reindex(list(V)))
df.to_csv(D0+'/etf_res.csv')
