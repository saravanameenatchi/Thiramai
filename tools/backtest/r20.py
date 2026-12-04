# Round 20: corrections, not only crashes; semiconductor stocks. Pre-registered 29 Nov 2026, BEFORE running.
# Question (user): round 19 passed VOL35F (flat while SPY 21-day vol > 35%) but that is mostly a crash filter (the Mar 2020 episode).
# Does a rule also catch CORRECTIONS (semiconductor sell-offs: Dec 2018, 2022, Jul 2024, 2025) without giving the gain back?
# Baseline CUR = A_ME + G_FTD. All variants only cap the POSITION SERIES of CUR (entry / exit logic unchanged), flat = 0.
#   VOL35F  SPY 21-day annualised realised vol > 35% (round 19 passer; reference)
#   MREL    market correction: SPY 21d vol > 1.5 x its own trailing-252-day median AND SPY close < its SMA 50
#   SREL    sector correction: SMH 21d vol > 1.5 x its trailing-252-day median AND SMH close < its SMA 50 (semiconductor sets only;
#           other universes: not run)
#   OWN     stock-specific: the stock's 21d vol > 2 x its own trailing-252-day median AND close < its SMA 50
#   MREL+SREL (semis only), MREL+OWN: combinations, run in the same pass, listed as such; judged by the same rule.
# Sets: the four universes (about 1,100 stocks) for VOL35F, MREL, OWN; SEMI_A (34 semis) and SEMI_B (26 never-tested semis) for all.
# Adoption rule: four universes: Sharpe >= CUR, CAGR >= CUR - 0.5, max DD no worse than 3 pts; U4 one half >= CUR, other >= CUR - 0.5.
#   Semis (as round 15, must HELP): on BOTH sets Sharpe >= CUR, CAGR >= CUR, max DD no worse than 3 pts, both halves >= CUR - 0.5.
# Reported: win rate, avg win / loss, max DD, CAGR 2020-22, plus the dates the SMH / SPY flags were on.
import sys,pickle,numpy as np,pandas as pd
import r12,r15_sector as r15,r19
from r12 import evalu,add_extra
from r10 import load_u
V={'CUR':dict(me=True,ftd=True,m='cur'),'VOL35F':dict(me=True,ftd=True,m='vol35f'),'MREL':dict(me=True,ftd=True,m='mrel'),
   'SREL':dict(me=True,ftd=True,m='srel'),'OWN':dict(me=True,ftd=True,m='own'),'MREL+SREL':dict(me=True,ftd=True,m='mrel+srel'),'MREL+OWN':dict(me=True,ftd=True,m='mrel+own')}
FL={}
def rel_flag(c):
    c=pd.Series(c) if not isinstance(c,pd.Series) else c
    rv=c.pct_change().rolling(21).std()*np.sqrt(252); med=rv.rolling(252).median()
    return (rv>1.5*med)&(c<c.rolling(50).mean())
def load_flags():
    import json
    for nm,p in (('SPY','data/SPY.json'),('SMH','etf/SMH.json')):
        r=json.load(open(p))['chart']['result'][0];q=r['indicators']['quote'][0]
        df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();df=df[~df.index.duplicated(keep='last')]
        FL[nm]=rel_flag(df.close);FL[nm+'_rv']=df.close.pct_change().rolling(21).std()*np.sqrt(252)
def _pos(a):
    if not FL: load_flags()
    D,v=a;s=r12.runq(D,dict(r12.BASE,**v));m=v['m'];idx=D['idx'][260:];f=np.zeros(len(idx),bool)
    if m=='cur': return s
    g=lambda ser:ser.reindex(idx).ffill().fillna(False).values.astype(bool)
    if 'vol35f' in m: f|=FL['SPY_rv'].reindex(idx).ffill().fillna(0).values>0.35
    if 'mrel' in m: f|=g(FL['SPY'])
    if 'srel' in m: f|=g(FL['SMH'])
    if 'own' in m: f|=g(rel_flag(pd.Series(D['c'],index=D['idx'])).iloc[260:]) if False else rel_flag(pd.Series(D['c'],index=D['idx'])).reindex(idx).fillna(False).values.astype(bool)
    return pd.Series(np.where(f,0.0,s.values),index=s.index)
_pos.__module__='r12';_pos.__name__='_pos';_pos.__qualname__='_pos';r12._pos=_pos;r12.V=V
COLS=['variant','cagr','dd','sharpe','h1','h2','c2022','inv','trades','win','avgW','avgL','pf']
def judge(T,names,semis):
    for v in names[1:]:
        if semis: p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr'] and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 and T[u].loc[v,'h1']>=T[u].loc['CUR','h1']-0.5 and T[u].loc[v,'h2']>=T[u].loc['CUR','h2']-0.5 for u in T)
        else:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];p=p and max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p else 'fail',v,{u:(round(float(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr']),2),round(float(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe']),3),round(float(T[u].loc[v,'dd']-T[u].loc['CUR','dd']),1),round(float(T[u].loc[v,'win']-T[u].loc['CUR','win']),1)) for u in T})
if __name__=='__main__':
    pd.set_option('display.width',250);which=sys.argv[1]
    if which=='semis':
        out={}
        for name,U in [('SEMI_A',r15.set_a()),('SEMI_B',r15.set_b('semib'))]:
            add_extra(U);t,_=evalu(U,list(V));out[name]=t;print(f'\n== {name}: {len(U)} stocks');print(t[COLS].round(2).to_string(index=False),flush=True)
        pickle.dump(out,open('r20_semis.pkl','wb'));judge({u:t.set_index('variant') for u,t in out.items()},list(V),True)
        load_flags();f=FL['SMH'];ep=f&~f.shift(1,fill_value=False);print('SMH correction flag: days on',int(f.loc['2012':].sum()),'episodes:',[str(d.date()) for d in ep[ep].index if d>=pd.Timestamp('2012-01-01')])
    else:
        names=[k for k in V if 'srel' not in V[k]['m']];V2={k:V[k] for k in names};r12.V=V2;out={}
        for u in ['U40','U330','U3','U4']:
            U=load_u(u);add_extra(U);t,_=evalu(U,names);out[u]=t;print(f'\n== {u}: {len(U)} stocks');print(t[COLS].round(2).to_string(index=False),flush=True)
        pickle.dump(out,open('r20_all.pkl','wb'));judge({u:t.set_index('variant') for u,t in out.items()},names,False)
