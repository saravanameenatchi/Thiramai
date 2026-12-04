# Round 15: sector-ETF market regime for SEMICONDUCTOR stocks. Pre-registered 28 Nov 2026, BEFORE running.
# Question (user): for semiconductor stocks, should the market regime come from the semiconductor ETF instead of SPY?
# Sets (GICS industry "Semiconductors & Semiconductor Equipment"; ambiguous names AAOI KOPN PDFS VSH left out):
#   SEMI_A (already in U40/U330/U3/U4, with the SEC quality gate, 34 stocks): AMAT AMD AVGO INTC MU NVDA QCOM TSM TXN ADI CRUS
#     DIOD KLAC LRCX MCHP SWKS TER AMKR COHU ENTG LSCC MKSI POWI RMBS ACLS ENPH FORM FSLR MPWR MXL NXPI ON SEDG SMTC
#   SEMI_B (never tested, price-only LOW DATA path, 26 stocks): MRVL SLAB SYNA ALGM AMBA AOSL CEVA ICHR UCTT ONTO CAMT NVMI
#     ASML KLIC PLAB SITM VECO ACMR MTSI SIMO HIMX UMC ASX STM NVEC INTT  (QRVO and WOLF dropped: < 3 years of data)
# Period 2012-01-01 .. 27 Nov 2026, portfolio as rounds 10-13 (equal weight, min 10 slots, 0.07% cost).
# Baseline AG = current defaults (SPY regime with hysteresis + SPY follow-through day, month-end trend exit).
# Variants: the SAME regime rules (close > SMA 200 = ON; OFF after 3 closes > 2% below; FTD latch) computed on SMH:
#   S_SMH    regime from SMH instead of SPY.
#   S_BOTH   SPY regime AND SMH regime must be ON.
#   S_EITHER SPY regime OR SMH regime ON.
#   Only the regime changes (12-1 momentum and volatility in the quality score stay relative to SPY).
# Adoption rule (a sector option adds complexity, so it must HELP, not just be neutral): on BOTH sets Sharpe >= AG's and
# CAGR >= AG's, max DD no more than 3 pts worse; and on each set CAGR no more than 0.5 pt below AG's in either half
# (2012-2018 / 2019-2026). Information only: S_SOXX (SOXX instead of SMH), days the regimes disagree, CAGR 2020-22.
import os,sys,pickle,glob,json,numpy as np,pandas as pd
import r12,sysim
from r12 import evalu,add_extra
A_T='AMAT AMD AVGO INTC MU NVDA QCOM TSM TXN ADI CRUS DIOD KLAC LRCX MCHP SWKS TER AMKR COHU ENTG LSCC MKSI POWI RMBS ACLS ENPH FORM FSLR MPWR MXL NXPI ON SEDG SMTC'.split()
def regime(p):
    b=sysim.load(p);c=b.close.values;v=b.volume.values;s=b.close.rolling(200).mean().values
    hi=b.close.rolling(252,min_periods=1).max().values
    on=True;cnt=0;R=[]
    for a,s_ in zip(c,s):
        if s_==s_:
            cnt=cnt+1 if a<s_*0.98 else 0
            if cnt>=3: on=False
            elif a>s_: on=True
        R.append(on)
    f=False;low=np.inf;d=-1;corr=False;F=[]
    for i in range(len(c)):
        if c[i]<=0.93*hi[i]: corr=True
        if corr:
            if c[i]<low: low=c[i];d=0;f=False
            elif d>=0:
                if c[i]>c[i-1] and d==0: d=1
                elif d>=1: d+=1
                if d>=4 and c[i]/c[i-1]-1>=0.0125 and v[i]>v[i-1]: f=True
        if c[i]>=hi[i]: corr=False;low=np.inf;d=-1;f=False
        F.append(f)
    return pd.Series(np.array(R)|np.array(F),index=b.index)
def attach(U,etfdir):
    G={e:regime(f'{etfdir}/{e}.json') for e in ['SMH','SOXX']}
    for D in U.values():
        for e,g in G.items(): D['rg_'+e]=g.reindex(D['idx']).ffill().fillna(True).values.astype(bool)
    return G
orig=r12.runq
def runq5(D,P,log=False):
    m=P.get('rg')
    if m:
        D=dict(D);spy=D['regftd'];e=D['rg_'+P.get('etf','SMH')]
        D['regftd']=e if m=='etf' else (spy&e) if m=='both' else (spy|e)
    return orig(D,P,log)
r12.runq=runq5
AG=dict(me=True,ftd=True)
r12.V={'AG':AG,'S_SMH':dict(AG,rg='etf'),'S_BOTH':dict(AG,rg='both'),'S_EITHER':dict(AG,rg='either'),'S_SOXX':dict(AG,rg='etf',etf='SOXX')}
def set_a():
    U={}
    for u in ['U40','U330','U3','U4']:
        X=pickle.load(open(f'r10_{u}.pkl','rb'))
        for k,D in X.items():
            if os.path.basename(k)[:-5] in A_T: U[k]=D
        del X
    return U
def set_b(d):
    U={}
    for p in sorted(glob.glob(d+'/*.json')):
        if os.path.basename(p)[:-5] in ('QRVO','WOLF'): continue
        b=sysim.load(p);D=sysim.prep(b);n=len(D['c'])
        D.update(score_nd=np.zeros(n),core_nd=np.full(n,np.nan),fmax_nd=np.zeros(n),momOk=np.zeros(n,bool),
                 hi52=b.high.rolling(252).max().values,idx=b.index)
        U[p]=D
    return U
if __name__=='__main__':
    # usage (from the folder with data/SPY.json and r10_*.pkl): python3 r15_sector.py <ETF dir> <SEMI_B dir>
    pd.set_option('display.width',250);pd.set_option('display.max_columns',30)
    out={}
    for name,U in [('SEMI_A',set_a()),('SEMI_B',set_b(sys.argv[2]))]:
        add_extra(U);G=attach(U,sys.argv[1]);t,_=evalu(U,list(r12.V));out[name]=t
        print(f'\n== {name}: {len(U)} stocks');print(t.round(2).to_string(index=False),flush=True)
    spy=r12.FTD.index;sr=pd.Series(next(iter(U.values()))['regftd'],index=next(iter(U.values()))['idx'])['2012':]
    sm=G['SMH'].reindex(sr.index).ffill()
    print('\nregime ON share 2012-2026: SPY %.0f%%, SMH %.0f%%, disagree %.0f%% of days'%(100*sr.mean(),100*sm.mean(),100*(sr!=sm).mean()))
    pickle.dump(out,open('r15_out.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in ['S_SMH','S_BOTH','S_EITHER']:
        ok=all(T[u].loc[v,'sharpe']>=T[u].loc['AG','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['AG','cagr'] and T[u].loc[v,'dd']>=T[u].loc['AG','dd']-3
               and T[u].loc[v,'h1']>=T[u].loc['AG','h1']-0.5 and T[u].loc[v,'h2']>=T[u].loc['AG','h2']-0.5 for u in T)
        print('PASS' if ok else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['AG','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['AG','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['AG','dd'],1)) for u in T})
