# Round 25: momentum-leader gate vs the pullback BUY trigger (CAKE, Nov 2026). Pre-registered 30 Nov 2026, BEFORE running.
# Finding (CAKE replay): after the SELL in Mar 2026 the stock re-armed (SETUP leader) on 20 Jul, 27 Jul, 21 Aug, 15 Oct, 18 Nov, but never
# bought. Its score is 57% (< 65%), so it passes only by the momentum-leader route, which needs the close within 10% of the 52-week high.
# The BUY trigger needs a pullback (RSI(2) <= 10 ...). A pullback that deep often puts the close more than 10% under the high on the
# same day, so the leader route fails, the gate fails and the SETUP is cancelled. Trigger days 18 Aug (10.2% under), 9 Sep (12.5%),
# 10 Sep (14.6%), 6 Nov (10.0%), 12 Nov (10.2%) were all lost this way. The stock then went from 54 to 111 without a BUY.
# Baseline CUR = shipped defaults (month-end trend exit + follow-through-day regime), i.e. round 12 variant AG.
# Variants (all other rules identical):
#   L15   leader proximity 15% everywhere (setup, stay armed, add)
#   L20   leader proximity 20% everywhere
#   H15   SETUP still needs 10%, but once armed (and for BUY / ADD) the leader route holds down to 15% under the high
#   H20   same, down to 20%
# Universes U40, U330, U3, U4, 2012-2026, portfolio as rounds 10-12 (0.07% cost). Adoption rule as round 12 (all four: Sharpe >= CUR,
# CAGR >= CUR - 0.5 pt, max DD no more than 3 pts worse; on U4 halves: >= CUR in one half and no more than 0.5 pt below in the other).
# Information only: trade count, CAKE-type misses. If nothing passes, report it and change no default.
import sys,pickle,pandas as pd
import r12
from r12 import *
CUR=dict(me=True,ftd=True)
r12.V.clear()
r12.V.update({'CUR':CUR,'L15':dict(CUR,lnear=0.15),'L20':dict(CUR,lnear=0.20),'H15':dict(CUR,lstay=0.15),'H20':dict(CUR,lstay=0.20)})
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    us=sys.argv[1:] or ['U40','U330','U3','U4']; names=list(r12.V); out={}
    for u in us:
        U=load_u(u); add_extra(U); t,PP=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks'); print(t.round(2).to_string(index=False),flush=True)
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
            print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
