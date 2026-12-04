# Round 22b (AMENDMENT, written AFTER seeing round 22: Weinstein raised CAGR on all four universes but max DD was 3-9 pts worse).
# Test only: does the adopted volatility rule (VOL35F: flat while SPY 21-day vol > 35%) fix that drawdown?
# Baseline CURV = CUR with VOL35F (the current app default). Variants: WEINV = WEIN + VOL35F; CUR|WEINV = max(CUR,WEIN) + VOL35F.
# Same adoption rule vs CURV (all four universes: Sharpe >=, CAGR >= -0.5, DD no more than 3 pts worse; U4 halves). Post-hoc, so a pass
# is only a candidate and is flagged as such; it would need the 2008 start check (r19x style) before any default change.
import pickle,numpy as np,pandas as pd,r12,r19,r22
from r12 import evalu,add_extra
from r10 import load_u
V={'CURV':dict(me=True,ftd=True,m='cur'),'WEINV':dict(me=True,ftd=True,m='WEIN'),'CUR|WEINV':dict(me=True,ftd=True,m='orWEIN'),'WEIN':dict(me=True,ftd=True,m='WEIN0')}
def _pos(a):
    if r19.RV is None: r19.RV=r19.spy_rv()
    D,v=a;m=v['m']
    if m=='WEIN0': s=r22._pos((D,dict(v,m='WEIN')));return s
    s=r22._pos((D,dict(v,m=m)));rv=r19.RV.reindex(D['idx']).ffill().values[260:]
    return pd.Series(np.where(rv>0.35,0.0,s.values),index=s.index)
_pos.__module__='r12';_pos.__name__='_pos';_pos.__qualname__='_pos';r12._pos=_pos;r12.V=V
if __name__=='__main__':
    pd.set_option('display.width',250);names=list(V);out={}
    for u in ['U40','U330','U3','U4']:
        U=load_u(u);add_extra(U);t,PP=evalu(U,names);out[u]=t
        print(f'\n== {u}');print(t[['variant','cagr','dd','sharpe','h1','h2','c2022','win','avgW','avgL','pf']].round(2).to_string(index=False),flush=True)
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in names[1:]:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CURV','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CURV','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CURV','dd']-3 for u in T)
        d1=T['U4'].loc[v,'h1']-T['U4'].loc['CURV','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CURV','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p and h else 'fail',v,{u:(round(float(T[u].loc[v,'cagr']-T[u].loc['CURV','cagr']),2),round(float(T[u].loc[v,'sharpe']-T[u].loc['CURV','sharpe']),3),round(float(T[u].loc[v,'dd']-T[u].loc['CURV','dd']),1)) for u in T})
