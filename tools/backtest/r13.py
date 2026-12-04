# Round 13: market BREADTH (from the Grok "re-enter after a correction" checklist). Pre-registered 28 Nov 2026, BEFORE running.
# Question (user): is breadth (how many stocks are rising, not just SPY) a useful extra check for the market regime?
# Breadth BR[t] = share of stocks with close > their SMA 50, over the pooled universes U40+U330+U3+U4 (about 1,200 stocks,
# counted only on days with >= 200 stocks that have an SMA 50). TradingView equivalent: INDEX:S5FI (S&P 500 % above 50-day).
# Caveat: the pool is today's survivors, so breadth in the early years is somewhat too high (survivorship). Same for all variants.
# Baseline AG = current defaults (round 12 A_ME + G_FTD: month-end trend exit, follow-through day regime).
#   H_THR  breadth thrust, an extra way for the regime to turn ON (like G): BR < 20% on some day in the prior 60 bars and
#          today BR > 50% -> ON latch. Regime = normal regime OR FTD latch OR H latch. The H latch is cleared when BR
#          falls below 20% again, or when SPY closes at a new 252-bar closing high (the normal rule has taken over).
#   I_FILT breadth filter: the regime used for SETUP / BUY / BUY 1/2 / ADD / armed-cancel also needs BR >= 50%.
#          Exits are unchanged (the regime is not an exit).
#   H+I    both.
# Adoption rule (same as rounds 10-12, now against AG): on ALL FOUR universes Sharpe >= AG's, CAGR >= AG's - 0.5 pt,
# max DD no more than 3 pts worse; and on the fresh U4 CAGR >= AG's in at least one half (2012-18 / 2019-26) and no more
# than 0.5 pt below in the other. Information only: number of H thrust days since 2012, share of days I blocks, CAGR 2020-22.
import os,sys,pickle,numpy as np,pandas as pd
import r12
from r12 import load_u,add_extra,evalu
POOL=['U40','U330','U3','U4']
def breadth():
    f='r13_breadth.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    up={};ok={}
    for u in POOL:
        U=load_u(u)
        for k,D in U.items():
            if k in up: continue
            c=pd.Series(D['c'],index=D['idx']); s=pd.Series(D['s50'],index=D['idx'])
            up[k]=(c>s)&s.notna(); ok[k]=s.notna()
        del U
    A=pd.DataFrame(up).astype(float).fillna(0).sum(axis=1); N=pd.DataFrame(ok).astype(float).fillna(0).sum(axis=1)
    br=(A/N.where(N>=200)).astype(float); pickle.dump(br,open(f,'wb')); return br
def thrust(br,spy_hi_new):
    lat=False;out=[];b=br.values;w=pd.Series(b<0.2,index=br.index).rolling(60,min_periods=1).max().shift(1).fillna(0).values
    for i in range(len(b)):
        if b[i]!=b[i]: out.append(False);continue
        if b[i]<0.2 or spy_hi_new.iloc[i]: lat=False
        if w[i]>0 and b[i]>0.5: lat=True
        out.append(lat)
    return pd.Series(out,index=br.index)
BR=None;TH=None
def prep(U):
    global BR,TH
    if BR is None:
        BR=breadth()
        import json
        r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
        s=pd.Series(q['close'],index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();s=s[~s.index.duplicated(keep='last')]
        newhi=(s>=s.rolling(252,min_periods=1).max()).reindex(BR.index).fillna(False)
        TH=thrust(BR,newhi)
    for k,D in U.items():
        idx=D['idx']
        b=BR.reindex(idx).ffill().values; th=TH.reindex(idx).ffill().fillna(False).values.astype(bool)
        D['br50']=np.nan_to_num(b,nan=1.0)>=0.5; D['th']=th
orig=r12.runq
def runq3(D,P,log=False):
    if P.get('H') or P.get('I'):
        D=dict(D); reg=D['regftd'].copy()
        if P.get('H'): reg=reg|D['th']
        if P.get('I'): reg=reg&D['br50']
        D['regftd']=reg
    return orig(D,P,log)
r12.runq=runq3
AG=dict(me=True,ftd=True)
r12.V={'AG':AG,'H_THR':dict(AG,H=True),'I_FILT':dict(AG,I=True),'H+I':dict(AG,H=True,I=True)}
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    prep({})
    b=BR['2012':]; t=TH['2012':]
    starts=t[t&~t.shift(1,fill_value=False)]
    print('breadth since 2012: median %.2f, days <20%%: %d, days <50%%: %.0f%%'%(b.median(),(b<0.2).sum(),100*(b<0.5).mean()))
    print('H thrust starts:',[d.date().isoformat() for d in starts.index])
    names=list(r12.V); out={}
    for u in POOL:
        U=load_u(u); add_extra(U); prep(U); t_,_=evalu(U,names); out[u]=t_
        print(f'\n== {u}: {len(U)} stocks'); print(t_.round(2).to_string(index=False),flush=True)
        del U
    pickle.dump(out,open('r13_out.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in names[1:]:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['AG','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['AG','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['AG','dd']-3 for u in T)
        d1=T['U4'].loc[v,'h1']-T['U4'].loc['AG','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['AG','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['AG','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['AG','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['AG','dd'],1)) for u in T})
