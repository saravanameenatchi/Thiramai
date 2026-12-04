# Round 26: execution-assumption audit. Pre-registered 1 Dec 2026, BEFORE running.
# Question: every portfolio test since round 7 fills BUY / SELL at the CLOSE of the signal bar (positions are shifted one day
# and multiplied by close-to-close returns). The signal is only final at that close, so an investor (and the TradingView
# strategy file, process_orders_on_close = false) fills at the NEXT OPEN. Pullback entries (RSI(2), weak close) are
# mean-reversion buys whose edge sits partly in the overnight bounce, so this assumption may flatter the results.
# Rules = CUR as round 24 (A_ME month-end trend exit + G_FTD regime, 65% gate). Nothing about the signals changes.
#   CLOSE      fill at the signal close, 0.07% cost per unit traded (= every round so far)
#   NEXTOPEN   fill at the next open, 0.07%
#   NO_20      next open, 0.20% (wider spread / small caps)
#   NO_40      next open, 0.40% (stress)
#   SPY        buy & hold SPY, same period (benchmark)
# Reading rule (written before the run): if NEXTOPEN costs more than 1.0 pt CAGR on any universe, the published round
# results overstate what an investor gets, and the README / RESEARCH headline numbers must be quoted with next-open fills.
# A loss within 1.0 pt = execution-robust. Whether the system beats SPY is reported, not tested for adoption.
import sys,numpy as np,pandas as pd
from multiprocessing import Pool
from r12 import add_extra,runq,BASE
from r10 import load_u
from qtest import stats,START
from sysim import load,spy

def _pos(D): return runq(D,dict(BASE,me=True,ftd=True))
def _open(a):
    p,idx=a; return pd.Series(load(p).open).reindex(idx).values
def run(u):
    U=load_u(u);add_extra(U);keys=list(U)
    with Pool(4) as pl:
        S=pl.map(_pos,[U[k] for k in keys]); O=pl.map(_open,[(k,U[k]['idx']) for k in keys])
    C=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']) for k in keys})
    Op=pd.DataFrame({k:pd.Series(o,index=U[k]['idx']) for k,o in zip(keys,O)}).reindex(C.index)
    Pos=pd.DataFrame({k:pd.Series(s,index=U[k]['idx']) for k,s in zip(keys,S)}).reindex(C.index).fillna(0)
    P1=Pos.shift(1).fillna(0); P2=Pos.shift(2).fillna(0)          # P1 = decided at yesterday's close
    rcc=C.pct_change(); ron=(Op/C.shift(1)-1); rid=(C/Op-1)
    ron=ron.where(Op.notna(),rcc); rid=rid.where(Op.notna(),0)     # missing open: treat as close fill
    n=(P1>0).sum(axis=1).clip(lower=10); turn=(P1-P2).abs().sum(axis=1)/n
    out={}
    out['CLOSE']=(P1*rcc.fillna(0)).sum(axis=1)/n-0.0007*turn
    gross=(P2*ron.fillna(0)+P1*rid.fillna(0)).sum(axis=1)/n
    for k,c in (('NEXTOPEN',0.0007),('NO_20',0.002),('NO_40',0.004)): out[k]=gross-c*turn
    out['SPY']=spy.close.pct_change().reindex(C.index)
    rows=[]
    for k,r in out.items():
        r=r.loc[START:]; s=stats(r); neg=r[r<0]
        rows.append(dict(variant=k,cagr=s['cagr'],dd=s['dd'],sharpe=s['sharpe'],sortino=r.mean()/neg.std()*np.sqrt(252),
                         h1=stats(r[:'2018'])['cagr'],h2=stats(r['2019':])['cagr'],c2022=stats(r['2020':'2022'])['cagr']))
    t=pd.DataFrame(rows); print(f'\n== {u}: {len(U)} stocks, {START[:4]}-2026, turnover/yr {turn.loc[START:].sum()/ (len(turn.loc[START:])/252):.2f}')
    print(t.round(2).to_string(index=False),flush=True); return t
if __name__=='__main__':
    pd.set_option('display.width',200)
    T={u:run(u) for u in (sys.argv[1:] or ['U40','U330','U3','U4'])}
    for u,t in T.items():
        t=t.set_index('variant'); d=t.loc['NEXTOPEN','cagr']-t.loc['CLOSE','cagr']
        print(u,'next-open vs close: %+.2f pts CAGR, %+.3f Sharpe ->'%(d,t.loc['NEXTOPEN','sharpe']-t.loc['CLOSE','sharpe']),'ROBUST' if d>=-1 else 'OVERSTATED')
