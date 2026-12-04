# Round 10: BUY / SELL timing. Pre-registered 27 Nov 2026, BEFORE running on any universe.
# Baseline CUR = published defaults (score >= 65% or leader with core >= 50%, low-data rule, SCORE exit, 10xATR trail,
# trend exit 2% / 2 closes, BUY 1/2 after 20 bars, Wyckoff veto, SPY regime).
# Candidate timing changes (each alone; everything else unchanged):
#   E_IBS      BUY trigger without the weak-close (IBS <= 0.25) requirement: any pullback-zone bar, no gap
#   E_SLOPE    SETUP / re-arm does not need the SMA 200 to be rising over 20 bars (close > SMA200, SMA50 > SMA200 still needed)
#   E_WYRE     Wyckoff Distribution -> Markup as soon as the uptrend is back (close > rising SMA200, SMA50 > SMA200),
#              without waiting for a new 40-bar high. Faster re-entry after a shake-out below the SMA 200.
#   E_WAIT10   BUY 1/2 after 10 bars instead of 20
#   E_ARMBUY   a pullback trigger on the SETUP bar itself buys at once (today it must wait for the next bar)
#   X_REG      SELL when the market regime turns OFF (SPY 3 closes > 2% below its 200 SMA)
#   X_T2_5     trend exit 2% / 5 closes (keeps the 2% buffer, more patience on shallow dips just under the SMA 200)
# Amendment (added after a U40-only smoke test showed 134 of 412 trades stopped out within 60 days, avg -7.6%, and the
# stock +8.5% 120 days later; added BEFORE running U330 / U3 / U4):
#   X_INIT5    initial stop 5 x ATR, at most 20% below entry (now 3 x ATR, at most 15%)
#   X_INIT0    no initial stop: only the 10 x ATR trail (from the entry close) and the trend / score exits
# Amendment 2 (from the code review; added BEFORE running U330 / U3 / U4; the replica score split bug was fixed first):
#   E_LATCH    the quality gate is checked at SETUP only: an armed setup is not cancelled and a BUY 1/2 can still ADD when
#              the gate later fails (e.g. a leader pulling back more than 10% from its high). Core < 40% still cancels.
#   E_WYBUF    Wyckoff Markup -> Distribution on the SMA 200 break only with the exit buffer (close > 2% below or 2 closes)
# Universes: U40, U330, U3 (seen before) and U4 (fresh ~330 stocks never used in rounds 1-9). Period 2012-01-01 .. 2026-11.
# Adoption rule (same as rounds 7-9, now on FOUR universes): a variant is adopted only if on ALL FOUR
#   Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max drawdown no more than 3 pts worse.
#   Passing variants are then combined; the combination is adopted only if it passes the same rule vs CUR.
# Also reported (information only): trade count, win rate, average win / loss, profit factor, % invested.
import os,sys,glob,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import qtest
qtest.GL['U4']=['r4/[A-Z]*/*.json']
from qtest import stats,START
from qtest2 import universe2,trades
from sysim import load,spy
BASE=dict(trail=10.0,tbuf=0.02,tdays=2,wait=20,starter=0.5,thr=0.65,lcore=0.5,ibs=True,slope=True,wyre=False,armbuy=False,xreg=False,init=3.0,maxi=0.15,latch=False,wybuf=False)
V={'CUR':{},'E_IBS':dict(ibs=False),'E_SLOPE':dict(slope=False),'E_WYRE':dict(wyre=True),'E_WAIT10':dict(wait=10),
   'E_ARMBUY':dict(armbuy=True),'X_REG':dict(xreg=True),'X_T2_5':dict(tdays=5),'X_INIT5':dict(init=5.0,maxi=0.20),'X_INIT0':dict(init=None),'E_LATCH':dict(latch=True),'E_WYBUF':dict(wybuf=True)}
if os.environ.get('R10_EXTRA'): V.update(eval(os.environ['R10_EXTRA']))
def extra(p):
    """arrays not stored in q2 pickles: trigger without IBS, Wyckoff block with fast re-entry, SMA200 slope"""
    b=load(p); c=b.close;h=b.high;l=b.low;v=b.volume;o=b.open
    from sysim import rsi
    s200=c.rolling(200).mean(); s50=c.rolling(50).mean(); hi52=h.rolling(252).max(); lo52=l.rolling(252).min()
    r2=rsi(c,2);r4=rsi(c,4); d7=c<=c.rolling(7).min(); gap=(o/c.shift()-1).abs()>0.05
    trig_noibs=((c>s200)&((r2<=10)|(r4<25)|d7)&~gap).values
    va=v.rolling(50).mean(); rh=h.rolling(40).max().shift(1); rl=l.rolling(40).min().shift(1)
    up=(v*(c>c.shift())).rolling(20).sum(); dn=(v*(c<c.shift())).rolling(20).sum()
    s200u=s200>s200.shift(20); wu=(c>s200)&(s50>s200)&s200u; wd=(c<s200)&(s50<s200)&~s200u
    def wyck(fast,buf):
        newhi=(h>=hi52).values; last=-9999; wy=0; W=[]; bel=0
        C_=c.values;S2=s200.values;S5=s50.values;VA=va.values;V_=v.values;RH=rh.values;RL=rl.values;UP=up.values;DN=dn.values;WU=wu.values;WD=wd.values;H5=hi52.values;L5=lo52.values
        for i in range(len(b)):
            if newhi[i]: last=i
            bel=bel+1 if C_[i]<S2[i] else 0
            if np.isnan(S2[i]): W.append(0); continue
            C=C_[i]; big=V_[i]>VA[i]*1.5; near=i-last<=120
            brk=(C<S2[i]*0.98 or bel>=2) if buf else C<S2[i]
            if wy==0: wy=2 if WU[i] else 4 if WD[i] else (3 if C>(H5[i]+L5[i])/2 else 1)
            elif wy==1:
                if (C>RH[i] and big and C>S2[i]) or WU[i]: wy=2
                elif WD[i] and C<RL[i]: wy=4
            elif wy==2:
                if WD[i]: wy=4
                elif brk or (C<S5[i] and DN[i]>UP[i]*1.3 and near): wy=3
            elif wy==3:
                if (C<RL[i] and big) or WD[i]: wy=4
                elif WU[i] and (fast or C>RH[i]): wy=2
            elif wy==4:
                if not WD[i] and C>S5[i]: wy=2 if WU[i] else 1   # round 24 fix (same as sysim.py / Pine)
            W.append(wy)
        return np.isin(np.array(W),[3,4])
    return p,dict(trig_noibs=trig_noibs,block_wyre=wyck(True,False),block_wybuf=wyck(False,True),block_chk=wyck(False,False),s200up=s200u.values,
                  trend_noslope=((c>s200)&(s50>s200)&(c>=0.75*hi52)).values)
def runq(D,P,log=False):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float)
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&(co>=P['lcore'])
        ld=fm<6
        qok=ld|(sc>=P['thr'])|lead
        exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
    trig=D['trig'] if P['ibs'] else D['trig_noibs']
    block=D['block_wyre'] if P['wyre'] else D['block_wybuf'] if P['wybuf'] else D['block']
    qg=np.ones(n,bool) if P['latch'] else qok
    trend=D['trend'] if P['slope'] else D['trend_noslope']
    reg=D['reg']
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[];why=[]
    for i in range(260,n):
        below=below+1 if c[i]<D['s200'][i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=reg[i] and not block[i] and qok[i]
        newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=c[i]<D['s200'][i]*(1-P['tbuf']) or below>=P['tdays']
            rx=P['xreg'] and not reg[i]
            if c[i]<stop or tx or lowc>=5 or rx:
                newpos=0;state=0
                if log: why.append((D['idx'][i],'STOP' if c[i]<stop else 'TREND' if tx else 'SCORE' if lowc>=5 else 'REG'))
            elif trig[i] and reg[i] and not block[i] and qg[i] and c[i]>D['s50'][i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        elif state==1:
            bad=not(c[i]>D['s200'][i] and D['s50'][i]>D['s200'][i] and reg[i] and not block[i]) or not qg[i] or low[i]
            if bad: state=0
            elif trig[i]: newpos=1.0;entered=True
            elif i-arm>=P['wait']: newpos=P['starter'];entered=True
        elif trend[i] and okBuy and not low[i]:   # Pine: SETUP needs core >= stay-away level
            state=1;arm=i
            if P['armbuy'] and trig[i]: newpos=1.0;entered=True
        if entered:
            state=2;hic=c[i];lastbuy=i;lowc=0
            stop=max(c[i]-P['init']*D['atr'][i],c[i]*(1-P['maxi'])) if P['init'] else c[i]-P['trail']*D['atr'][i]
        pos=newpos; POS.append(pos)
    s=pd.Series(POS,index=D['idx'][260:])
    return (s,why) if log else s
def _pos(a): D,v=a; return runq(D,dict(BASE,**v))
def tstats(PP,U,keys):
    R=[]
    for kk in keys:
        c=pd.Series(U[kk]['c'],index=U[kk]['idx']).loc[START:]
        R+=[r for a,b,r in trades(PP[kk].loc[START:],c)]
    R=np.array(R); w=R[R>0]; l=R[R<=0]
    return dict(trades=len(R),win=100*len(w)/max(len(R),1),avgW=100*w.mean() if len(w) else 0,avgL=100*l.mean() if len(l) else 0,
                pf=w.sum()/-l.sum() if len(l) and l.sum()<0 else np.nan,avgT=100*R.mean() if len(R) else 0)
def evalu(U,names):
    keys=list(U); rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    ew=rets.mean(axis=1); s=stats(ew)
    rows=[dict(variant='EW buy&hold',**s,c1219=stats(ew[:'2019'])['cagr'],c2022=stats(ew['2020':'2022'])['cagr'],c2326=stats(ew['2023':])['cagr'],inv=100)]
    PPs={}
    with Pool(4) as pl:
        for k in names:
            S=pl.map(_pos,[(U[kk],V[k]) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0); PPs[k]=P
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            s=stats(pr)
            rows.append(dict(variant=k,**s,c1219=stats(pr[:'2019'])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],c2326=stats(pr['2023':])['cagr'],
                             inv=(P.sum(axis=1)/n).mean()*100,held=(P>0).sum(axis=1).mean(),**tstats(P,U,keys)))
    return pd.DataFrame(rows),PPs
def load_u(u):
    f=f'r10_{u}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    U=universe2(u)
    with Pool(4) as pl: X=dict(pl.map(extra,list(U)))
    for p,D in U.items():
        x=X[p]; m=len(D['c'])
        assert len(x['trig_noibs'])==m, p
        D.update(x)
        assert (x['block_chk']==D['block']).all(), 'wyckoff replica mismatch '+p
    pickle.dump(U,open(f,'wb')); return U
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    us=sys.argv[1:] or ['U40','U330','U3','U4']; names=list(V); out={}
    for u in us:
        U=load_u(u); t,PP=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks, {START[:4]}-2026'); print(t.round(2).to_string(index=False),flush=True)
        pickle.dump(PP,open(f'r10_pos_{u}.pkl','wb'))
    pickle.dump(out,open('r10_out_'+'_'.join(us)+'.pkl','wb'))
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            print('PASS' if p else 'fail',v)
