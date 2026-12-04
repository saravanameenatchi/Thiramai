# Round 12: research-backed ways to cut the RE-ENTRY lag. Pre-registered 28 Nov 2026, BEFORE running on any universe.
# Question (user, after TSM / AVGO / GOOG replays): exits are good, but re-entry is late (median re-buy 11-14% above the
# SELL, 3-5 months later). A literature review (Zakamulin; Clare et al. 2013; Moskowitz-Ooi-Pedersen 2012; Lim-Wang-Yao 2018;
# Han-Zhou-Zhu; Turtle rules; O'Neil follow-through day, independently tested by Quantifiable Edges) gave these candidates.
# Baseline CUR = published defaults (identical to rounds 10/11 CUR). Month-end bar = last bar of a calendar month.
#   A_ME   TREND exit (2% / 2 closes under SMA 200) checked ONLY on month-end bars. Stops (initial, 10xATR trail) stay daily.
#   B_TSM  re-entry lane (250-bar window after a SELL), checked on month-end bars: 252-bar return > 0 AND 63-bar return > 0
#          AND close > SMA 50 -> BUY full.
#   C_RS   re-entry lane (same window), month-end bars: stock in the top 20% of its universe on 12-1 momentum
#          (close[t-21]/close[t-252]) AND close > SMA 50 AND SMA 50 above its value 10 bars ago -> BUY full.
#   D_HALF partial exit: when ONLY the TREND exit fires (not a stop) on a full position, sell half; the core half is kept
#          until a month-end close < SMA 200 x 0.95, or SMA 50 < SMA 200, or the 10xATR trail / initial stop. The sold half
#          is bought back by the normal ADD rule (pullback trigger, close > SMA 50, gate passes). A half position bought
#          as BUY 1/2 that is never topped up is treated as full for this rule (it is sold entirely as today).
#   E_DON  re-entry lane (same window): >= 10 bars after the SELL, close > highest close of the prior 50 bars AND
#          close > SMA 200 -> BUY full.
#   G_FTD  market regime may also turn ON by an O'Neil follow-through day on SPY: after SPY closes >= 7% below its 252-bar
#          closing high, day 1 = first up close after the lowest close; on day >= 4 a close up >= 1.25% on volume above the
#          prior day's, without a lower close than the rally low -> regime ON. It turns OFF again on a close below the
#          rally low. It only adds ON days; the normal regime rule is unchanged otherwise.
# All re-entry lanes (B, C, E) also need: market regime ON and core quality not low (< 40%); the Wyckoff veto and the
# 65% gate are ignored for them. Re-entries get the normal initial stop (3 x ATR, max 15%) and 10 x ATR trail; the TREND
# exit is suspended for a re-entry until the first close above the SMA 200 (as in round 11).
# Universes: U40, U330, U3, U4 (fresh), 2012-01-01 .. 27 Nov 2026, portfolio as rounds 10/11, 0.07% cost per trade.
# Adoption rule (same as rounds 10/11): adopted only if on ALL FOUR Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max DD no more
# than 3 pts worse. Extra (research pitfalls): on the fresh U4 a passing variant's CAGR must be >= CUR's in at least one
# of the halves 2012-2018 / 2019-2026 and no more than 0.5 pt below CUR's in the other. Passing variants are then combined and the combination must pass the same rule.
# Information only: re-entry count, median re-entry vs SELL price, CAGR 2020-22.
import os,sys,pickle,json,numpy as np,pandas as pd
from multiprocessing import Pool
import r10
from r10 import BASE,load_u,tstats
from qtest import stats,START
V={'CUR':{},'A_ME':dict(me=True),'B_TSM':dict(re='tsm'),'C_RS':dict(re='rs'),'D_HALF':dict(half=True),'E_DON':dict(re='don'),'G_FTD':dict(ftd=True)}
if os.environ.get('R12_EXTRA'): V.update(eval(os.environ['R12_EXTRA']))
def ftd_reg():
    r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();df=df[~df.index.duplicated(keep='last')]
    c=df.close.values;v=df.volume.values;hi=df.close.rolling(252,min_periods=1).max().values
    on=False;low=np.inf;d=-1;corr=False;out=[]
    for i in range(len(c)):
        if c[i]<=0.93*hi[i]: corr=True
        if corr:
            if c[i]<low: low=c[i];d=0;on=False
            elif d>=0:
                if c[i]>c[i-1] and d==0: d=1
                elif d>=1: d+=1
                if d>=4 and c[i]/c[i-1]-1>=0.0125 and v[i]>v[i-1]: on=True
        if c[i]>=hi[i]: corr=False;low=np.inf;d=-1;on=False
        out.append(on)
    return pd.Series(out,index=df.index)
FTD=None
def add_extra(U):
    global FTD
    if FTD is None: FTD=ftd_reg()
    keys=list(U)
    M=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']) for k in keys})
    mom=M.shift(21)/M.shift(252)-1; rk=mom.rank(axis=1,pct=True)>=0.8
    for k in keys:
        D=U[k]; idx=D['idx']
        D['rs20']=rk[k].reindex(idx).fillna(False).values
        D['regftd']=D['reg']|FTD.reindex(idx).ffill().fillna(False).values
        m=pd.Series(idx.month,index=idx); me=(m!=m.shift(-1)).values.copy(); me[-1]=False; D['me']=me
def runq(D,P,log=False):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float);s200=D['s200'];s50=D['s50']
    with np.errstate(invalid='ignore'):
        ln=P.get('lnear',0.10); ls=P.get('lstay',ln)   # round 24: leader proximity to set up / to stay armed or add (defaults = old rule)
        lead=D['momOk']&(c>=(1-ln)*D['hi52'])&(co>=P['lcore']); ld=fm<6
        qok=ld|(sc>=P['thr'])|lead
        qokw=ld|(sc>=P['thr'])|(D['momOk']&(c>=(1-max(ln,ls))*D['hi52'])&(co>=P['lcore'])); exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
    trig=D['trig'];block=D['block'];trend=D['trend'];reg=D['regftd'] if P.get('ftd') else D['reg'];ME=D['me']
    RE=P.get('re');state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[];ev=[]
    win=-1;sellc=np.nan;reent=False;core=False
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=reg[i] and not block[i] and qok[i]
        newpos=pos;entered=False;how=None
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            if reent and c[i]>s200[i]: reent=False
            tx=(not reent) and (c[i]<s200[i]*(1-P['tbuf']) or below>=P['tdays'])
            if P.get('me') and not ME[i]: tx=False
            if core:
                tx=(ME[i] and c[i]<s200[i]*0.95) or s50[i]<s200[i]
            if c[i]<stop or lowc>=5 or (tx and not (P.get('half') and not core and pos>=1.0 and c[i]>=stop)):
                newpos=0;state=0;win=i;sellc=c[i];reent=False;core=False
                if log: ev.append((D['idx'][i],'SELL',c[i]))
            elif tx and P.get('half') and not core:
                newpos=0.5;core=True;win=i;sellc=c[i]
                if log: ev.append((D['idx'][i],'HALF',c[i]))
            elif trig[i] and reg[i] and not block[i] and qokw[i] and c[i]>s50[i] and i-lastbuy>=10 and pos<1:
                newpos=1.0;lastbuy=i
                if core:
                    core=False
                    if log: ev.append((D['idx'][i],'R_REFILL',c[i],sellc))
        else:
            if win>=0 and i-win>250: win=-1
            rok=win>=0 and i>win and reg[i] and not low[i]
            if rok and state==0:
                if RE=='tsm' and ME[i] and c[i]>c[i-252] and c[i]>c[i-63] and c[i]>s50[i]: how='R_TSM'
                elif RE=='rs' and ME[i] and D['rs20'][i] and c[i]>s50[i] and s50[i]>s50[i-10]: how='R_RS'
                elif RE=='don' and i-win>=10 and c[i]>c[i-50:i].max() and c[i]>s200[i]: how='R_DON'
            if how: newpos=1.0;entered=True;reent=True
            elif state==1:
                bad=not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not block[i]) or not qokw[i] or low[i]
                if bad: state=0
                elif trig[i]: newpos=1.0;entered=True;how='BUY'
                elif i-arm>=P['wait']: newpos=P['starter'];entered=True;how='BUY'
            elif trend[i] and okBuy and not low[i]: state=1;arm=i
        if entered:
            if log: ev.append((D['idx'][i],how,c[i],sellc if win>=0 else np.nan))
            state=2;hic=c[i];lastbuy=i;lowc=0;win=-1;core=False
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
    rows=[dict(variant='EW buy&hold',**s,h1=stats(ew[:'2018'])['cagr'],h2=stats(ew['2019':])['cagr'],inv=100)];PP={}
    with Pool(4) as pl:
        for k in names:
            S=pl.map(_pos,[(U[kk],V[k]) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            s=stats(pr)
            E=pl.map(_ev,[(U[kk],V[k]) for kk in keys])
            vs=[e[2]/e[3]-1 for ev in E for e in ev if pd.Timestamp(e[0])>=pd.Timestamp(START) and e[1].startswith('R_') and e[3]==e[3]]
            rows.append(dict(variant=k,**s,h1=stats(pr[:'2018'])['cagr'],h2=stats(pr['2019':])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],
                             inv=(P.sum(axis=1)/n).mean()*100,reent=len(vs),re_vs_sell=100*np.median(vs) if vs else np.nan,**tstats(P,U,keys)))
            PP[k]=P
    return pd.DataFrame(rows),PP
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
    us=sys.argv[1:] or ['U40','U330','U3','U4']; names=list(V); out={}
    for u in us:
        U=load_u(u); add_extra(U); t,PP=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks'); print(t.round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r12_out_'+'_'.join(us)+'.pkl','wb'))
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
            print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
