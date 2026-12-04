# Scan: replay current LTI defaults (A+G) on each ticker in data/, list recent BUY signals with quality details.
import sys,os,glob,pickle,numpy as np,pandas as pd
import sysim,qscore,r12
from r10 import BASE
from multiprocessing import Pool
CUT=pd.Timestamp(sys.argv[1] if len(sys.argv)>1 else '2026-10-01')
def one(p):
    t=os.path.basename(p)[:-5]
    try:
        b=sysim.load(p)
        if len(b)<260: return dict(t=t,err='short history (%d bars)'%len(b))
        D=sysim.prep(b);Q=qscore.score_arrays(t,b);D['idx']=b.index
        D.update(score_nd=Q['score'],core_nd=Q['core'],fmax_nd=Q['fmax'],momOk=Q['momOk'],hi52=Q['hi52'])
        r12.add_extra({t:D})
        _,ev=r12.runq(D,dict(BASE,me=True,ftd=True),log=True)
        rec=[e for e in ev if e[0]>=CUT]; last=ev[-1] if ev else None
        inpos=bool(last) and last[1]!='SELL'
        snap={}
        f=f'sec/f/{t}.pkl'
        if os.path.exists(f):
            d=qscore.fy_table(pickle.load(open(f,'rb')),t)
            if d is not None and len(d):
                L=d.iloc[-1];P=d.iloc[-2] if len(d)>1 else None
                snap=dict(fy=str(d.index[-1].date()),rev=L.rev,revg=(L.rev/P.rev-1) if P is not None and P.rev>0 else np.nan,
                          gm=(L.gp/L.rev) if L.rev>0 else np.nan,fcf=L.fcf,ni=L.ni,shg=(L.sh/P.sh-1) if P is not None and P.sh>0 else np.nan)
        c=D['c']
        return dict(t=t,close=round(c[-1],2),score=Q['score'][-1],core=Q['core'][-1],fmax=Q['fmax'][-1],
                    s200=round(D['s200'][-1],2),inpos=inpos,
                    events=[(str(e[0].date()),e[1],round(e[2],2)) for e in rec],
                    lastev=(str(last[0].date()),last[1],round(last[2],2)) if last else None,**snap)
    except Exception as e:
        return dict(t=t,err=repr(e)[:120])
if __name__=='__main__':
    P=sorted(glob.glob('data/*.json'));P=[p for p in P if not p.endswith('/SPY.json')]
    with Pool(4) as pl: R=pl.map(one,P)
    df=pd.DataFrame(R);pickle.dump(df,open('scan_out.pkl','wb'))
    pd.set_option('display.width',250);pd.set_option('display.max_colwidth',80);pd.set_option('display.max_rows',500)
    hit=df[df.events.apply(lambda x:isinstance(x,list) and any(e[1]!='SELL' for e in x))]
    print('scanned',len(df),'errors',df.err.notna().sum() if 'err' in df else 0,'recent buys',len(hit))
    print(hit.drop(columns=[c for c in ['err'] if c in hit]).round(3).to_string(index=False))
