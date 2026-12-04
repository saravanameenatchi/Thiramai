"""Portfolio test of pre-registered variants on universes (dividend-adjusted). Usage: python3 port3.py U40 U330 U3"""
import sys,glob,os,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
from sysim import load,prep,run
import importlib; _vm=importlib.import_module(os.environ.get('LTI_VARIANTS','variants')); BASE,V=_vm.BASE,_vm.V
GL={'U40':['data/*.json'],'U330':['sectors/*/*.json'],'U3':['r3/[A-Z]*/*.json']}
def _prep(p):
    try:
        b=load(p)
        if len(b)<800 or 'SPY' in p: return None
        return (p,prep(b))
    except Exception: return None
def universe(u):
    f=f'adj_{u}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    files=sorted(sum([glob.glob(g) for g in GL[u]],[]))
    with Pool(8) as pl: R=[x for x in pl.map(_prep,files) if x]
    d={p:D for p,D in R}; pickle.dump(d,open(f,'wb')); return d
def stats(r):
    r=r.dropna(); E=(1+r).cumprod(); y=len(r)/252
    return dict(cagr=(E.iloc[-1]**(1/y)-1)*100,dd=(E/E.cummax()-1).min()*100,sharpe=r.mean()/r.std()*np.sqrt(252))
def _pos(a):
    D,v=a; return run(D,dict(BASE,series=True,**v))
def evalu(U):
    rets=pd.DataFrame({k:pd.Series(D['c'],index=D['idx']).pct_change() for k,D in U.items()}).loc['2008-01-01':]
    rows=[]; ew=rets.mean(axis=1)
    def row(name,pr,inv):
        s=stats(pr); return dict(variant=name,cagr=s['cagr'],dd=s['dd'],sharpe=s['sharpe'],mar=s['cagr']/-s['dd'],
            c0809=stats(pr.loc['2008':'2009'])['cagr'],c1019=stats(pr.loc['2010':'2019'])['cagr'],c2022=stats(pr.loc['2020':'2022'])['cagr'],c2326=stats(pr.loc['2023':])['cagr'],invested=inv)
    rows.append(row('EW buy&hold',ew,100))
    keys=list(U)
    with Pool(8) as pl:
        for k,v in V.items():
            S=pl.map(_pos,[(U[kk],v) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            rows.append(row(k,pr,(P.sum(axis=1)/n).mean()*100))
    return pd.DataFrame(rows).round(2)
if __name__=='__main__':
    pd.set_option('display.width',250)
    out={}
    for u in sys.argv[1:]:
        U=universe(u); t=evalu(U); out[u]=t
        print(f'\n== {u}: {len(U)} stocks, 2008-2026, dividend-adjusted'); print(t.to_string(index=False))
    pickle.dump(out,open('port3_'+'_'.join(sys.argv[1:])+'.pkl','wb'))
