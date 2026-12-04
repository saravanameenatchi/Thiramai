# Round 18: Zweig Breadth Thrust (ZBT). Pre-registered 29 Nov 2026, BEFORE running anything.
# Question (user, after an X post about ZBT): can ZBT beat / improve the current setup (CUR = A_ME + G_FTD, the adopted rules)?
# ZBT (Martin Zweig): breadth ratio = advancers / (advancers + decliners). 10-day EMA of the ratio rises from below 0.40 to above
# 0.615 within 10 trading days. Rare (about 1 signal every 2-3 years); historically followed by strong 6-12 month returns.
# DATA LIMIT: free sources have no NYSE advance/decline history, so breadth is computed from our own stocks (U330 + U3 + U4,
# ~1,000 US names, one close vs the prior close). It is a PROXY (survivor-biased, no ETFs, no preferreds). Said plainly in the report.
# Part 1 (event study, no strategy): list every ZBT date; SPY forward 63 / 126 / 252 day return after each vs all days; whether the
#   CUR regime was already ON that day.
# Part 2 (strategy): ZBT can only add market-regime-ON days, like G_FTD. Everything else unchanged.
#   Z63    regime ON = CUR regime OR (within 63 bars after a ZBT, until SPY closes below its 200 SMA x 0.97)
#   Z126   same, 126 bars
#   ZREP63 regime ON = base regime OR ZBT window of 63 bars (FTD removed; tests ZBT as a replacement for FTD)
# Universes U40, U330, U3, U4, 2012-01-01 .. Nov 2026, portfolio and costs as rounds 10-17.
# Adoption rule (same as rounds 10-17): all four universes: Sharpe >= CUR, CAGR >= CUR - 0.5 pt, max DD no more than 3 pts worse;
#   on U4 one half >= CUR and the other no more than 0.5 below. Honest caveat fixed in advance: with only a handful of signals in
#   the sample, a pass would be weak evidence and a fail would not prove ZBT useless. Nothing passes -> no default change;
#   then only an off-by-default checkbox in the app, labelled as not backtest-approved.
import os,sys,json,pickle,numpy as np,pandas as pd
import r12
from r12 import evalu,add_extra
from r10 import load_u
def spy_df():
    r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();return df[~df.index.duplicated(keep='last')]
def breadth(us):
    M={}
    for u in us:
        for k,D in load_u(u).items(): M[k]=pd.Series(D['c'],index=D['idx'])
    C=pd.DataFrame(M).sort_index(); ch=C.diff()
    adv=(ch>0).sum(axis=1); dec=(ch<0).sum(axis=1); n=C.notna().sum(axis=1)
    ratio=(adv/(adv+dec).replace(0,np.nan)); ratio[n<200]=np.nan
    return ratio.ffill()
def zbt_dates(ratio):
    e=ratio.ewm(span=10,adjust=False).mean(); lowest=e.rolling(10).min()
    sig=(e>0.615)&(lowest<0.40); first=sig&~sig.shift(1,fill_value=False)
    # one signal per episode: ignore repeats within 60 bars
    out=[];last=-999
    for i,(d,f) in enumerate(first.items()):
        if f and i-last>60: out.append(d);last=i
    return e,out
def zwin(spy,dates,length):
    c=spy.close;s200=c.rolling(200).mean();on=pd.Series(False,index=spy.index);act=False;start=-1
    di=set(spy.index.get_indexer(dates,method='bfill'))
    for i in range(len(c)):
        if i in di: act=True;start=i
        if act and (i-start>length or c.iloc[i]<s200.iloc[i]*0.97): act=False
        on.iloc[i]=act
    return on
V={'CUR':dict(me=True,ftd=True,zk='regftd'),'Z63':dict(me=True,ftd=True,zk='regz63'),'Z126':dict(me=True,ftd=True,zk='regz126'),'ZREP63':dict(me=True,ftd=True,zk='regzrep')}
def _pos(a):
    D,v=a; D2=dict(D,regftd=D[v['zk']]); return r12.runq(D2,dict(r12.BASE,**v))
_pos.__module__='r12';_pos.__name__='_pos';_pos.__qualname__='_pos';r12._pos=_pos;r12.V=V
def add_z(U,Z):
    add_extra(U)
    for k,D in U.items():
        idx=D['idx']; f=lambda s:s.reindex(idx).ffill().fillna(False).values.astype(bool)
        D['regz63']=D['regftd']|f(Z[63]); D['regz126']=D['regftd']|f(Z[126]); D['regzrep']=D['reg']|f(Z[63])
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    ratio=breadth(['U330','U3','U4']); e,dates=zbt_dates(ratio); spy=spy_df(); c=spy.close
    print('ZBT signals (proxy breadth):',[str(d.date()) for d in dates])
    reg_on=None
    rows=[]
    allf={h:(c.shift(-h)/c-1).dropna() for h in (63,126,252)}
    for d in dates:
        j=c.index.get_indexer([d],method='bfill')[0]
        rows.append(dict(date=str(d.date()),**{f'f{h}':(c.iloc[j+h]/c.iloc[j]-1)*100 if j+h<len(c) else np.nan for h in (63,126,252)}))
    t=pd.DataFrame(rows);print(t.round(1).to_string(index=False))
    print('mean after ZBT',t[['f63','f126','f252']].mean().round(1).to_dict(),'| all days',{f'f{h}':round(allf[h].loc['2012':].mean()*100,1) for h in allf})
    Z={L:zwin(spy,dates,L) for L in (63,126)}
    print('days ON from ZBT window (63):',int(Z[63].loc['2012':].sum()),'of',len(Z[63].loc['2012':]))
    names=list(V); out={}
    for u in ['U40','U330','U3','U4']:
        U=load_u(u); add_z(U,Z); t,PP=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks');print(t.round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r18_out.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in names[1:]:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
        d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
