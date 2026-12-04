# Round 11: faster RE-ENTRY after a SELL. Pre-registered 27 Nov 2026, BEFORE running on any universe.
# Question (user, TSM Nov 2026): after a SELL the model re-buys a median 11-14% higher 3-5 months later (round 10).
# Can a re-entry rule buy back closer to the bottom without hurting the results?
# Baseline CUR = published defaults (identical to round 10 CUR).
# A re-entry window opens on every model SELL and lasts 250 bars (closes when the normal model buys again).
# Inside the window, every rule also needs: market regime ON, quality gate passes, core quality not low.
# The Wyckoff Distribution / Markdown veto is IGNORED for re-entries (that veto is what makes the model wait).
#   R_EXIT  close back above the SELL close -> BUY (full). "The exit was wrong."
#   R_200   2 closes in a row above the SMA 200 while SMA 50 > SMA 200 -> BUY (full). Skips the slope / 52w / Wyckoff waits.
#   R_BASE  higher-low base: after the SELL, a capitulation close (lowest close since the SELL on volume >= 2x its
#           50-day average); then at least 5 bars with no lower close; then a close above the highest close of the
#           previous 10 bars -> BUY 1/2 (normal ADD rules can complete it). Uses closes only.
# Re-entry positions get the normal initial stop (3 x ATR, at most 15%) and 10 x ATR trail, SCORE exit as usual.
# The TREND exit (2% / 2 closes under SMA 200) is suspended for a re-entry until the first close above the SMA 200
# (otherwise R_EXIT / R_BASE buys below the SMA 200 would be sold the next day); after that it works as usual.
# Universes: U40, U330, U3, U4, 2012-01-01 .. 2026-11.
# Adoption rule (same as round 10): adopted only if on ALL FOUR Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt,
#   max drawdown no more than 3 pts worse (compared unrounded). Passing rules are then combined and the
#   combination must pass the same rule. Information only: trades, win rate, profit factor, number of re-entries,
#   median re-entry price vs the SELL price, and vs the price of the next normal model BUY.
import os,sys,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import r10
from r10 import BASE,load_u,tstats
from qtest import stats,START
V={'CUR':{},'R_EXIT':dict(re='exit'),'R_200':dict(re='200'),'R_BASE':dict(re='base')}
if os.environ.get('R11_EXTRA'): V.update(eval(os.environ['R11_EXTRA']))
def runq(D,P,log=False):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float);vr=D['vr'];s200=D['s200'];s50=D['s50']
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&(co>=P['lcore']); ld=fm<6
        qok=ld|(sc>=P['thr'])|lead; exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
    trig=D['trig'];block=D['block'];trend=D['trend'];reg=D['reg']
    RE=P.get('re'); RES=RE if isinstance(RE,(list,tuple)) else [RE] if RE else []
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[];ev=[]
    win=-1;sellc=np.nan;minc=np.inf;capi=-1;above=0;reent=False
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        above=above+1 if c[i]>s200[i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=reg[i] and not block[i] and qok[i]
        newpos=pos;entered=False;how=None
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            if reent and c[i]>s200[i]: reent=False
            tx=(not reent) and (c[i]<s200[i]*(1-P['tbuf']) or below>=P['tdays'])
            if c[i]<stop or tx or lowc>=5:
                newpos=0;state=0;win=i;sellc=c[i];minc=c[i];capi=-1;reent=False
                if log: ev.append((D['idx'][i],'SELL',c[i]))
            elif trig[i] and reg[i] and not block[i] and qok[i] and c[i]>s50[i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        else:
            # re-entry window bookkeeping (closes)
            if win>=0 and i-win>250: win=-1
            if win>=0 and i>win:
                if c[i]<minc:
                    minc=c[i]
                    capi=i if vr[i]>=2 else -1   # a new lower close without capitulation volume resets the base
            rok=win>=0 and i>win and reg[i] and qok[i] and not low[i]
            if rok and state==0:
                if 'exit' in RES and c[i]>sellc: newpos=1.0;how='R_EXIT'
                elif '200' in RES and above>=2 and s50[i]>s200[i]: newpos=1.0;how='R_200'
                elif 'base' in RES and capi>=0 and i-capi>=5 and c[i]>c[i-10:i].max(): newpos=0.5;how='R_BASE'
            if how:
                entered=True;reent=True
            elif state==1:
                bad=not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not block[i]) or not qok[i] or low[i]
                if bad: state=0
                elif trig[i]: newpos=1.0;entered=True;how='BUY'
                elif i-arm>=P['wait']: newpos=P['starter'];entered=True;how='BUY'
            elif trend[i] and okBuy and not low[i]: state=1;arm=i
        if entered:
            if log: ev.append((D['idx'][i],how,c[i],sellc if win>=0 else np.nan))
            state=2;hic=c[i];lastbuy=i;lowc=0;win=-1
            if how=='BUY': reent=False
            stop=max(c[i]-P['init']*D['atr'][i],c[i]*(1-P['maxi']))
        pos=newpos; POS.append(pos)
    s=pd.Series(POS,index=D['idx'][260:])
    return (s,ev) if log else s
def _pos(a): D,v=a; return runq(D,dict(BASE,**v))
def _ev(a): D,v=a; return runq(D,dict(BASE,**v),log=True)[1]
def evalu(U,names):
    keys=list(U); rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    ew=rets.mean(axis=1); s=stats(ew)
    rows=[dict(variant='EW buy&hold',**s,inv=100)]
    with Pool(4) as pl:
        for k in names:
            S=pl.map(_pos,[(U[kk],V[k]) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            s=stats(pr)
            E=pl.map(_ev,[(U[kk],V[k]) for kk in keys])
            re_=[];vsell=[];vnext=[]
            for ev in E:
                ev=[e for e in ev if pd.Timestamp(e[0])>=pd.Timestamp(START)]
                for j,e in enumerate(ev):
                    if e[1].startswith('R_'):
                        re_.append(e); vsell.append(e[2]/e[3]-1)
            rows.append(dict(variant=k,**s,c2022=stats(pr['2020':'2022'])['cagr'],inv=(P.sum(axis=1)/n).mean()*100,
                             reent=len(re_),re_vs_sell=100*np.median(vsell) if vsell else np.nan,**tstats(P,U,keys)))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    us=sys.argv[1:] or ['U40','U330','U3','U4']; names=list(V); out={}
    for u in us:
        U=load_u(u); t=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks'); print(t.round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r11_out_'+'_'.join(us)+'.pkl','wb'))
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            print('PASS' if p else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
