# Round 22: pattern systems that rival Wyckoff. Pre-registered 29 Nov 2026, BEFORE running on any universe.
# Question (user): is there a Wyckoff-like pattern rule that predicts buys / sells closer to perfectly, with more return?
# Honest framing: no rule is perfect; the test is whether any published pattern system beats the adopted CUR (A_ME + G_FTD
# Wyckoff-based indicator) on the same 1,100-stock test, or improves it when combined. Everything is price / volume only
# (close-based channels: the data frame carries no daily high / low for these rules).
# Standalone systems (own entries and exits, full position in / out, NO Wyckoff, NO quality gate, NO 10xATR trail):
#   WEIN    Weinstein stage 2:  enter on a close above the prior 40-close high, volume >= 1.5x its 50-day average, close > SMA150
#           (30-week proxy) and SMA150 rising over 20 bars; exit after 2 closes in a row below SMA150.
#   TURT    Turtle / Donchian:  enter on a close above the prior 55-close high; exit on a close below the prior 20-close low.
#   MINV    Minervini trend template: hold while close > SMA50 > SMA150 > SMA200, SMA200 rising over 22 bars, close >= 1.25x the
#           52-week closing low, close >= 0.75x 52-week high, 12-1 momentum above SPY's; exit after 3 closes in a row below SMA50.
#   HI52    George-Hwang 52-week-high: enter when close >= 0.95x the 52-week high and > SMA200; exit when close < 0.85x the high.
# Each also as  +R : entries only while the market regime (SPY 200-day + follow-through day, as CUR) is ON.
# Combinations with CUR (position series of the adopted rule):
#   CUR&X   position = CUR while X's own state is true (X = WEIN/TURT/MINV/HI52 "in position" state), else 0 (pattern as a filter)
#   CUR|X   position = max(CUR, X) (pattern adds extra entries on top of Wyckoff)
# Universes U40, U330, U3, U4 (about 1,100 stocks), 2012-01-01 .. 27 Nov 2026, portfolio and 0.07% cost as rounds 10-21.
# Adoption rule: as rounds 10-20: on ALL FOUR Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max DD no more than 3 pts worse; on U4 one
# half >= CUR's and the other no more than 0.5 pt below. To be called "better than Wyckoff" a standalone must also have CAGR >= CUR's.
# Information: win rate, average win / loss, profit factor, trades, CAGR 2020-22. Nothing passes -> no change to the indicator.
import sys,pickle,numpy as np,pandas as pd
import r12
from r12 import evalu,add_extra
from r10 import load_u
V={'CUR':dict(me=True,ftd=True,m='cur')}
for x in ['WEIN','TURT','MINV','HI52']:
    V[x]=dict(me=True,ftd=True,m=x); V[x+'+R']=dict(me=True,ftd=True,m=x+'+R')
    V['CUR&'+x]=dict(me=True,ftd=True,m='and'+x); V['CUR|'+x]=dict(me=True,ftd=True,m='or'+x)
def streak(b,k):
    s=np.zeros(len(b),int)
    for i in range(len(b)): s[i]=(s[i-1]+1 if i else 1) if b[i] else 0
    return s>=k
def sysx(D,name,reg):
    c=pd.Series(D['c']);n=len(c);ok=np.zeros(n,bool);pos=0
    s50=pd.Series(D['s50']);s200=pd.Series(D['s200']);s150=c.rolling(150).mean();vr=D['vr'];hi52=pd.Series(D['hi52']);lo52c=c.rolling(252).min()
    if name=='WEIN':
        h40=c.shift(1).rolling(40).max().values;rise=(s150>s150.shift(20)).values;ab=(c<s150).values;b2=streak(ab,2);c_=c.values;s=s150.values
        for i in range(n):
            if pos:
                if b2[i]: pos=0
            elif c_[i]>h40[i] and vr[i]>=1.5 and c_[i]>s[i] and rise[i] and (reg[i] if reg is not None else True): pos=1
            ok[i]=pos
    elif name=='TURT':
        h55=c.shift(1).rolling(55).max().values;l20=c.shift(1).rolling(20).min().values;c_=c.values
        for i in range(n):
            if pos:
                if c_[i]<l20[i]: pos=0
            elif c_[i]>h55[i] and (reg[i] if reg is not None else True): pos=1
            ok[i]=pos
    elif name=='MINV':
        tt=((c>s50)&(s50>s150)&(s150>s200)&(s200>s200.shift(22))&(c>=1.25*lo52c)&(c>=0.75*hi52)).values&np.asarray(D['momOk'],bool)
        b3=streak((c<s50).values,3)
        for i in range(n):
            if pos:
                if b3[i] or np.isnan(tt[i]): pos=0
            elif tt[i] and (reg[i] if reg is not None else True): pos=1
            ok[i]=pos
    elif name=='HI52':
        c_=c.values;h=hi52.values;s=s200.values
        for i in range(n):
            if pos:
                if c_[i]<0.85*h[i]: pos=0
            elif c_[i]>=0.95*h[i] and c_[i]>s[i] and (reg[i] if reg is not None else True): pos=1
            ok[i]=pos
    ok[:260]=False
    return ok
def _pos(a):
    D,v=a;m=v['m']
    if m=='cur': return r12.runq(D,dict(r12.BASE,**v))
    idx=D['idx'][260:]; reg=np.asarray(D['regftd'],bool)
    if m.endswith('+R'): return pd.Series(sysx(D,m[:-2],reg)[260:].astype(float),index=idx)
    if m in ('WEIN','TURT','MINV','HI52'): return pd.Series(sysx(D,m,None)[260:].astype(float),index=idx)
    cur=r12.runq(D,dict(r12.BASE,**v,**{})) if False else r12.runq(D,dict(r12.BASE,me=True,ftd=True))
    if m.startswith('and'): x=sysx(D,m[3:],None)[260:]; return pd.Series(cur.values*x,index=cur.index)
    x=sysx(D,m[2:],None)[260:]; return pd.Series(np.maximum(cur.values,x),index=cur.index)
_pos.__module__='r12';_pos.__name__='_pos';_pos.__qualname__='_pos';r12._pos=_pos;r12.V=V
if __name__=='__main__':
    pd.set_option('display.width',250);names=list(V);out={}
    for u in ['U40','U330','U3','U4']:
        U=load_u(u);add_extra(U);t,PP=evalu(U,names);out[u]=t
        print(f'\n== {u}: {len(U)} stocks');print(t[['variant','cagr','dd','sharpe','h1','h2','c2022','inv','trades','win','avgW','avgL','pf']].round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r22_out.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}
    for v in names[1:]:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
        d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
        print('PASS' if p and h else 'fail',v,{u:(round(float(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr']),2),round(float(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe']),3),round(float(T[u].loc[v,'dd']-T[u].loc['CUR','dd']),1)) for u in T})
