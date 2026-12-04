# Round 27: bottom / early-rally entries. Pre-registered 1 Dec 2026, BEFORE running on any universe.
# Question (user, after ZS: SELL 251.97 on 26 Nov 2025, low 118 in Apr 2026, back to 260 in Dec 2026 with no BUY): can the
# model catch more of the first leg up after a crash without giving back what the SELL saved?
# Prior evidence: round 5 (earlier SC? triggers no better over 12 months), rounds 9/11/12 (faster momentum / re-entry lanes
# lost 1-2 pts a year). Neither idea below was tested at PORTFOLIO level before.
# Baseline CUR = adopted rules (A_ME month-end trend exit + G_FTD regime, 65% gate, SEC point-in-time score, Wyckoff veto).
#   E3     EARLY BUY 1/3 becomes a model position: on the Pine EARLY BUY bar (Markdown ends: phase 4 -> 1 or 2, an SC? within
#          the last 250 bars, core quality not < 40%) while the model is flat or armed, buy 1/3. Stop = lowest low of the last
#          120 bars (the Pine "base low"), checked on the close; the SCORE exit (core < 40% for 5 closes) also applies. No
#          regime or Wyckoff condition (as Pine). The normal machine keeps running: a later BUY / BUY 1/2 lifts the position
#          to max(1/3, its size) and from then on the normal stop / trail / trend exit rule it.
#   TURN   turnaround route for strong businesses: the quality gate (SETUP and armed / BUY / ADD) also passes when core quality
#          >= 60%, an SC? happened within the last 250 bars and the Wyckoff phase is MARKUP. Trend template, regime, Wyckoff
#          veto, pullback trigger and all exits unchanged (this only removes the 12-1 momentum / total-score lag).
#   TURNM  as TURN, but "Markdown within the last 250 bars" instead of an SC? (broader).
#   E3+TURN  combination, run for information; it is adopted only if both parts pass on their own and the combination passes.
# Universes U40, U330, U3, U4 (about 1,100 stocks), 2012-01-01 .. 27 Nov 2026, portfolio and 0.07% cost as rounds 10-26,
# fills at the signal close (round 26: next-open fills differ by +0.1 to +0.8 pt, so the comparison is unaffected).
# Adoption rule (as rounds 10-26): on ALL FOUR Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max DD no more than 3 pts worse;
# on U4 one half (2012-18 / 2019-26) >= CUR's and the other no more than 0.5 pt below.
# AMENDMENT 1 Dec 2026, written AFTER seeing the U40 run (so it cannot decide adoption): the portfolio model gives every
# held name a full slot (weight P/n, n = names held), so a 1/3 position squeezes the full positions. Sensitivity column
# 'cagrU' / 'shU' / 'ddU' uses n = sum of position units (a 1/3 position takes 1/3 of a slot), min 10. Information only.
# Information: trades, win rate, profit factor, CAGR 2020-22, number of E3 / TURN entries and their 12-month result.
import os,sys,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
from r12 import add_extra,BASE
from r10 import load_u,tstats
from qtest import stats,START
from sysim import load

def phases(p,D):
    """Wyckoff phase (Pine engine incl. round 24 fix), SC? flags and the 120-bar base low. Parity-checked vs D['block']."""
    b=load(p);c=b.close;h=b.high;l=b.low;v=b.volume
    s200=c.rolling(200).mean();s50=c.rolling(50).mean();hi52=h.rolling(252).max();lo52=l.rolling(252).min();va=v.rolling(50).mean()
    rh=h.rolling(40).max().shift(1);rl=l.rolling(40).min().shift(1)
    up=(v*(c>c.shift())).rolling(20).sum();dn=(v*(c<c.shift())).rolling(20).sum()
    s2u=s200>s200.shift(20);wu=((c>s200)&(s50>s200)&s2u).values;wd=((c<s200)&(s50<s200)&~s2u).values
    C,S2,S5,VA,V,RH,RL,UP,DN,LO,L5=[np.asarray(x,float) for x in (c,s200,s50,va,v,rh,rl,up,dn,l,lo52)]
    newhi=(h>=hi52).values;last=-9999;wy=0;n=len(b);W=np.zeros(n,int);SC=np.zeros(n,bool)
    H5=np.asarray(hi52,float)
    for i in range(n):
        if newhi[i]: last=i
        if np.isnan(S2[i]): continue
        x=C[i];big=V[i]>VA[i]*1.5
        if wy==0: wy=2 if wu[i] else 4 if wd[i] else (3 if x>(H5[i]+L5[i])/2 else 1)
        elif wy==1:
            if (x>RH[i] and big and x>S2[i]) or wu[i]: wy=2
            elif wd[i] and x<RL[i]: wy=4
        elif wy==2:
            if wd[i]: wy=4
            elif x<S2[i] or (x<S5[i] and DN[i]>UP[i]*1.3 and i-last<=120): wy=3
        elif wy==3:
            if (x<RL[i] and big) or wd[i]: wy=4
            elif wu[i] and x>RH[i]: wy=2
        elif wy==4:
            if not wd[i] and x>S5[i]: wy=2 if wu[i] else 1
        W[i]=wy;SC[i]=wy==4 and V[i]>VA[i]*2.5 and LO[i]<=L5[i]
    assert len(W)==len(D['c']) and (np.isin(W,[3,4])==D['block']).all(),'phase parity '+p
    base=np.asarray(l.rolling(120).min(),float)
    return W,SC,base

def runq(D,P,X):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float);s200=D['s200'];s50=D['s50']
    W,SC,base=X
    lsc=np.full(n,-9999);lmd=np.full(n,-9999);a=b_=-9999
    for i in range(n):
        if SC[i]: a=i
        if W[i]==4: b_=i
        lsc[i]=a;lmd[i]=b_
    idx=np.arange(n)
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&(co>=P['lcore']);ld=fm<6
        turn=np.zeros(n,bool)
        if P.get('turn'):
            rec=(idx-lsc<=250) if P['turn']=='sc' else (idx-lmd<=250)
            turn=(co>=0.6)&rec&(W==2)
        qok=ld|(sc>=P['thr'])|lead|turn
        exq=np.where(np.isnan(co),sc,co);low=(exq<0.4)&~ld
    early=np.zeros(n,bool)
    for i in range(1,n): early[i]=W[i-1]==4 and W[i] in (1,2) and i-lsc[i]<=250 and not low[i]
    trig=D['trig'];block=D['block'];trend=D['trend'];reg=D['regftd'];ME=D['me']
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[];EV=[]
    ep=False;estop=np.nan
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        lowc=lowc+1 if low[i] else 0
        newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]);stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=(c[i]<s200[i]*(1-P['tbuf']) or below>=P['tdays']) and ME[i]
            if c[i]<stop or lowc>=5 or tx: newpos=0;state=0
            elif trig[i] and reg[i] and not block[i] and qok[i] and c[i]>s50[i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        else:
            if ep and (c[i]<estop or lowc>=5): ep=False;newpos=0
            if state==1:
                bad=not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not block[i]) or not qok[i] or low[i]
                if bad: state=0
                elif trig[i]: newpos=max(1.0,newpos);entered=True;EV.append(('BUY',i))
                elif i-arm>=P['wait']: newpos=max(P['starter'],newpos);entered=True;EV.append(('BUY',i))
            elif trend[i] and reg[i] and not block[i] and qok[i] and not low[i]:
                state=1;arm=i
                if turn[i] and not ((sc[i]>=P['thr'])|lead[i]|ld[i]): EV.append(('TURN',i))
            if not entered and P.get('e3') and early[i] and not ep and newpos==0:
                ep=True;estop=base[i];newpos=1/3;EV.append(('E3',i))
        if entered:
            ep=False;state=2;hic=c[i];lastbuy=i;lowc=0
            stop=max(c[i]-P['init']*D['atr'][i],c[i]*(1-P['maxi']))
        pos=newpos;POS.append(pos)
    fw=[(k,c[min(i+252,n-1)]/c[i]-1) for k,i in EV if k!='BUY' and D['idx'][i]>=pd.Timestamp(START)]
    return pd.Series(POS,index=D['idx'][260:]),fw

V={'CUR':{},'E3':dict(e3=True),'TURN':dict(turn='sc'),'TURNM':dict(turn='md'),'E3+TURN':dict(e3=True,turn='sc')}
def _ph(a): p,D=a; return p,phases(p,D)
def _run(a): D,X,v=a; return runq(D,dict(BASE,me=True,ftd=True,**v),X)
def evalu(u):
    U=load_u(u);add_extra(U);keys=list(U);f=f'r27_ph_{u}.pkl'
    if os.path.exists(f): XX=pickle.load(open(f,'rb'))
    else:
        with Pool(4) as pl: XX=dict(pl.map(_ph,[(p,U[p]) for p in keys]))
        pickle.dump(XX,open(f,'wb'))
    rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    rows=[]
    with Pool(4) as pl:
        for name,v in V.items():
            R=pl.map(_run,[(U[k],XX[k],v) for k in keys]);S=[r[0] for r in R];fw=[x for r in R for x in r[1]]
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            nu=P.sum(axis=1).clip(lower=10);pu=(P*rets.fillna(0)).sum(axis=1)/nu-0.0007*(P.diff().abs().sum(axis=1)/nu);su=stats(pu)
            ex=np.array([r for k,r in fw])
            rows.append(dict(variant=name,**stats(pr),h1=stats(pr[:'2018'])['cagr'],h2=stats(pr['2019':])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],
                             inv=(P.sum(axis=1)/n).mean()*100,cagrU=su['cagr'],ddU=su['dd'],shU=su['sharpe'],new_entries=len(ex),up12=100*(ex>0).mean() if len(ex) else np.nan,
                             med12=100*np.median(ex) if len(ex) else np.nan,**tstats(P,U,keys)))
    t=pd.DataFrame(rows);print(f'\n== {u}: {len(U)} stocks');print(t.round(2).to_string(index=False),flush=True);return t
if __name__=='__main__':
    pd.set_option('display.width',250);pd.set_option('display.max_columns',30)
    us=sys.argv[1:] or ['U40','U330','U3','U4'];T={u:evalu(u).set_index('variant') for u in us}
    pickle.dump(T,open('r27_out.pkl','wb'))
    if len(us)==4:
        for v in list(V)[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
            print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
