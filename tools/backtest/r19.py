# Round 19: "sell into the crash, buy back lower" rules that sit next to the Wyckoff logic. Pre-registered 29 Nov 2026, BEFORE running.
# Research (web, 29 Nov 2026): (1) volatility-managed exposure (Moreira-Muir 2017; Barroso & Santa-Clara 2015 momentum risk management;
# Daniel & Moskowitz 2016): scaling down when realised vol is high cuts crash losses for momentum / trend books; (2) Wyckoff upthrust /
# buying-climax and spring rules: no credible published win rate, vendor numbers only; (3) Connors RSI(2) pullback buys: 70-75% win rate
# on indexes but losses about 2x the wins and hypothetical, no costs. None is proven for our setup, so all are tested.
# Baseline CUR = A_ME + G_FTD (adopted rules). All variants modify only the POSITION SERIES of CUR; entry / exit logic unchanged.
#   VOL25   position capped at 0.5 while SPY 21-day realised vol (annualised) > 25%
#   VOL35   same with 35%
#   VOL35F  position capped at 0 (flat) while SPY 21-day realised vol > 35%
#   BCX     Wyckoff distribution-day rule: a day with volume >= 2.5x its 50-day average, close within 5% of the 52-week high and a down
#           close caps the stock at 0.5 until a close 3% above that day's close, or 60 bars
#   CAPRB   buy-back-lower leg: after a SELL (window 120 bars), if the market regime is ON, quality score >= 65%, close <= 0.9 x the
#           sell price and RSI(2) < 10 -> buy 0.5; exit at the old sell price (profit target), or 8% below entry (stop), or 30 bars
# Universes U40, U330, U3, U4 (about 1,100 stocks), 2012-01-01 .. Nov 2026, portfolio and costs as rounds 10-18.
# Adoption rule: all four: Sharpe >= CUR, CAGR >= CUR - 0.5, max DD no worse than 3 pts; on U4 one half >= CUR, other >= CUR - 0.5.
# Reported for the user's goal (information): win rate, average win / loss, profit factor, max DD, CAGR during 2020-22.
# If anything passes, the passing rules are combined and the combination must pass the same rule. Nothing passes -> no default change.
import sys,json,pickle,numpy as np,pandas as pd
import r12
from r12 import evalu,add_extra
from r10 import load_u
from sysim import rsi
V={'CUR':dict(me=True,ftd=True,m='cur'),'VOL25':dict(me=True,ftd=True,m='vol25'),'VOL35':dict(me=True,ftd=True,m='vol35'),
   'VOL35F':dict(me=True,ftd=True,m='vol35f'),'BCX':dict(me=True,ftd=True,m='bcx'),'CAPRB':dict(me=True,ftd=True,m='caprb')}
RV=None
def spy_rv():
    r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();df=df[~df.index.duplicated(keep='last')]
    return df.close.pct_change().rolling(21).std()*np.sqrt(252)
def bcx_cap(D):
    c=D['c'];n=len(c);cap=np.ones(n);until=-1;ref=np.nan
    for i in range(1,n):
        if D['vr'][i]>=2.5 and c[i]>=0.95*D['hi52'][i] and c[i]<c[i-1]: until=i+60;ref=c[i]*1.03
        if until>=i and c[i]>ref: until=-1
        if until>=i: cap[i]=0.5
    return cap
def caprb(D,s):
    c=D['c'];n=len(c);v=s.values.copy();x=np.zeros(len(v));r2=rsi(pd.Series(c),2).values;off=260
    sellp=np.nan;win=-1;ent=None
    for k in range(1,len(v)):
        i=k+off
        if v[k-1]>0 and v[k]==0: sellp=c[i-1] if False else c[i];win=k
        if ent is not None:
            e,t,j=ent
            if c[i]>=t or c[i]<=e*0.92 or k-j>=30 or v[k]>0: ent=None
            else: x[k]=0.5
        if ent is None and win>=0 and k-win<=120 and v[k]==0 and D['reg'][i] and D['score_nd'][i]>=0.65 and c[i]<=0.9*sellp and r2[i]<10:
            ent=(c[i],sellp,k);x[k]=0.5
    return np.maximum(v,x)
def _pos(a):
    global RV
    if RV is None: RV=spy_rv()
    D,v=a; s=r12.runq(D,dict(r12.BASE,**v)); m=v['m']
    if m.startswith('vol'):
        thr=0.25 if m=='vol25' else 0.35; rv=RV.reindex(D['idx']).ffill().values[260:]
        s=pd.Series(np.minimum(s.values,(0.0 if m=='vol35f' else 0.5) if False else np.where(rv>thr,0.0 if m=='vol35f' else 0.5,1.0)),index=s.index)
    elif m=='bcx': s=pd.Series(np.minimum(s.values,bcx_cap(D)[260:]),index=s.index)
    elif m=='caprb': s=pd.Series(caprb(D,s),index=s.index)
    return s
_pos.__module__='r12';_pos.__name__='_pos';_pos.__qualname__='_pos';r12._pos=_pos;r12.V=V
if __name__=='__main__':
    pd.set_option('display.width',250);RV=spy_rv();names=list(V);out={}
    for u in ['U40','U330','U3','U4']:
        U=load_u(u);add_extra(U);t,PP=evalu(U,names);out[u]=t
        print(f'\n== {u}: {len(U)} stocks');print(t[['variant','cagr','dd','sharpe','h1','h2','c2022','inv','trades','win','avgW','avgL','pf']].round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r19_out.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in names[1:]:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
        d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p and h else 'fail',v,{u:(round(float(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr']),2),round(float(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe']),3),round(float(T[u].loc[v,'dd']-T[u].loc['CUR','dd']),1),round(float(T[u].loc[v,'win']-T[u].loc['CUR','win']),1)) for u in T})
