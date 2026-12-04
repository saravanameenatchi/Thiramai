# Round 14: "Index mode" for ETFs. Pre-registered 28 Nov 2026, BEFORE running.
# Question (user, after the QQQ / VTI cases): the LTI rules beat buy & hold on 0 of 15 index/sector ETFs (sell dips that
# recover, re-enter late). Is there a simple, literature-based rule set that does better on ETFs, as an optional mode?
# Sets: DEV = the 15 ETFs of the QQQ case study (already seen); FRESH = 19 ETFs never tested: VTI MDY IJR IWF IWD RSP EEM
#   EWJ EWG EWU EWC EWA EWZ IBB KRE XHB ITB VNQ GDX. Period 2008-01-01 .. 27 Nov 2026, dividend-adjusted daily data.
# Execution: signal on the close, held from the next bar; 0.07% cost per unit of turnover; cash earns 0 (no T-bill yield).
# Variants (all full position in/out; no quality gate, no Wyckoff, no SPY regime; each ETF's own price only unless noted):
#   LTI_AG    current indicator defaults (price-only, LOW DATA path), incl. round 12 month-end trend exit + SPY FTD regime.
#   IX1_FAB   Faber: at each month-end, hold if close > 10-month SMA of month-end closes, else cash.
#   IX2_FAST  fast in, slow out: BUY on any daily close > SMA 200; SELL only on a month-end close < SMA 200 x 0.98.
#   IX3_STOP  IX2 + daily safety stop: 10 x ATR(20) below the highest close since entry. After a stop exit, the daily entry
#             is blocked until a month-end close > SMA 200.
#   IX4_FTD   IX3 + follow-through-day re-entry on the ETF itself while out: after a close >= 7% below the 252-bar closing
#             high, day 1 = first up close after the lowest close; on day >= 4 a close up >= 1.25% on higher volume than the
#             prior day -> BUY. That position sells on a close below the rally low (or 15% below entry, whichever is higher)
#             or the 10 x ATR trail; the SMA 200 month-end exit applies only after its first close above the SMA 200.
# Adoption rule: a variant passes only if, on BOTH sets (medians across ETFs, 2008-2026):
#   (a) Sharpe >= LTI_AG's and CAGR >= LTI_AG's + 1.0 pt;  (b) CAGR beats LTI_AG on >= 60% of the ETFs;
#   (c) median CAGR >= LTI_AG's in both halves 2008-2016 and 2017-2026.
# Among passing variants the one with the best FRESH median Sharpe is proposed as "Index mode". Information only:
# buy & hold and daily SMA 200 (hold while close > SMA 200), max DD, time invested, trades per year.
import sys,glob,os,json,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sysim,numpy as np,pandas as pd
def stats(r):
    r=r.dropna(); e=(1+r).cumprod(); y=len(r)/252
    return dict(cagr=e.iloc[-1]**(1/y)*100-100,dd=(e/e.cummax()-1).min()*100,sh=r.mean()/r.std()*np.sqrt(252) if r.std()>0 else 0)
def ftd_series(c,v,corr_=0.07,gain=0.0125,dmin=4):
    hi=pd.Series(c).rolling(252,min_periods=1).max().values; on=np.zeros(len(c),bool); low_at=np.full(len(c),np.nan)
    low=np.inf;d=-1;corr=False
    for i in range(1,len(c)):
        if c[i]<=(1-corr_)*hi[i]: corr=True
        if corr:
            if c[i]<low: low=c[i];d=0
            elif d>=0:
                if c[i]>c[i-1] and d==0: d=1
                elif d>=1: d+=1
                if d>=dmin and c[i]/c[i-1]-1>=gain and v[i]>v[i-1]: on[i]=True; low_at[i]=low
        if c[i]>=hi[i]: corr=False;low=np.inf;d=-1
    return on,low_at
SPY=sysim.spy; _f,_=ftd_series(SPY.close.values,SPY.volume.values)
# SPY FTD regime latch exactly as r12.ftd_reg: ON from an FTD until a new lower low / new high
def spy_ftd_reg():
    c=SPY.close.values;v=SPY.volume.values;hi=SPY.close.rolling(252,min_periods=1).max().values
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
    return pd.Series(out,index=SPY.index)
SPYFTD=spy_ftd_reg()
def month_end(idx):
    m=pd.Series(idx.month,index=idx); me=(m!=m.shift(-1)).values.copy(); me[-1]=False; return me
def lti_ag(D):
    c=D['c'];n=len(c);s200=D['s200'];s50=D['s50'];atr=D['atr'];ME=month_end(D['idx'])
    reg=D['reg']|SPYFTD.reindex(D['idx']).ffill().fillna(False).values.astype(bool)
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;POS=np.zeros(n)
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        okBuy=reg[i] and not D['block'][i]; newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-10*atr[i])
            tx=ME[i] and (c[i]<s200[i]*0.98 or below>=2)
            if c[i]<stop or tx: newpos=0;state=0
            elif D['trig'][i] and okBuy and c[i]>s50[i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        elif state==1:
            if not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not D['block'][i]): state=0
            elif D['trig'][i]: newpos=1.0;entered=True
            elif i-arm>=20: newpos=0.5;entered=True
        elif D['trend'][i] and okBuy: state=1;arm=i
        if entered: state=2;hic=c[i];stop=max(c[i]-3*atr[i],c[i]*0.85);lastbuy=i
        pos=newpos;POS[i]=pos
    return POS
def faber(D):
    c=pd.Series(D['c'],index=D['idx']); me=c.resample('ME').last(); f=(me>me.rolling(10).mean()).astype(float)
    f.index=[c.index[c.index<=d][-1] for d in f.index]; return f.reindex(c.index).ffill().fillna(0).values
def ix(D,b,stopon,ftdon):
    c=D['c'];n=len(c);s200=D['s200'];atr=D['atr'];ME=month_end(D['idx'])
    fo,fl=ftd_series(c,b.volume.values)
    pos=0;hic=np.nan;stop=-np.inf;blocked=False;ftdpos=False;seen=False;POS=np.zeros(n)
    for i in range(260,n):
        if pos:
            hic=max(hic,c[i])
            if stopon: stop=max(stop,hic-10*atr[i])
            if ftdpos and c[i]>s200[i]: seen=True
            tx=ME[i] and c[i]<s200[i]*0.98 and (not ftdpos or seen)
            if c[i]<stop: pos=0;blocked=True
            elif tx: pos=0
        else:
            if blocked and ME[i] and c[i]>s200[i]: blocked=False
            if c[i]>s200[i] and not blocked: pos=1;ftdpos=False;hic=c[i];stop=-np.inf
            elif ftdon and fo[i]: pos=1;ftdpos=True;seen=False;hic=c[i];stop=max(fl[i],c[i]*0.85);blocked=False
        POS[i]=pos
    return POS
def sma(D):
    return (D['c']>D['s200']).astype(float)
V=['LTI_AG','IX1_FAB','IX2_FAST','IX3_STOP','IX4_FTD']
def run_set(d):
    rows=[];ser={}
    for p in sorted(glob.glob(d+'/*.json')):
        t=os.path.basename(p)[:-5]
        if t=='SPY' and 'etf2' in d: continue
        b=sysim.load(p); D=sysim.prep(b); idx=D['idx']; r=pd.Series(D['c'],index=idx).pct_change()
        P={'LTI_AG':lti_ag(D),'IX1_FAB':faber(D),'IX2_FAST':ix(D,b,False,False),'IX3_STOP':ix(D,b,True,False),'IX4_FTD':ix(D,b,True,True),
           'SMA200':sma(D),'B&H':np.ones(len(idx))}
        for k,x in P.items():
            ps=pd.Series(x,index=idx).shift(1).fillna(0)
            rr=(r*ps-ps.diff().abs().fillna(0)*0.0007)['2008':]
            ser[(t,k)]=rr; pp=ps['2008':]
            rows.append(dict(t=t,v=k,**stats(rr),h1=stats(rr[:'2016'])['cagr'],h2=stats(rr['2017':])['cagr'],
                             inv=pp.mean()*100,tpy=(pp.diff().abs()>0).sum()/2/(len(pp)/252)))
    return pd.DataFrame(rows),ser
if __name__=='__main__':
    pd.set_option('display.width',220); res={}
    for name,d in [('DEV',sys.argv[1]),('FRESH',sys.argv[2])]:
        df,ser=run_set(d); res[name]=df
        g=df.groupby('v')[['cagr','dd','sh','h1','h2','inv','tpy']].median()
        base=df[df.v=='LTI_AG'].set_index('t').cagr
        g['beatsLTI%']=[100*(df[df.v==k].set_index('t').cagr>base).mean() for k in g.index]
        g['beatsBH%']=[100*(df[df.v==k].set_index('t').cagr>df[df.v=='B&H'].set_index('t').cagr).mean() for k in g.index]
        print(f'\n== {name}: {df.t.nunique()} ETFs, 2008-2026, medians'); print(g.reindex(V+['SMA200','B&H']).round(2))
        print(df.pivot(index='t',columns='v',values='cagr')[V+['SMA200','B&H']].round(1))
    pickle.dump(res,open('r14_out.pkl','wb'))
    for k in V[1:]:
        ok=True
        for name,df in res.items():
            g=df.groupby('v')[['cagr','sh','h1','h2']].median(); base=df[df.v=='LTI_AG'].set_index('t').cagr
            b=(100*(df[df.v==k].set_index('t').cagr>base).mean())
            ok&=g.loc[k,'sh']>=g.loc['LTI_AG','sh'] and g.loc[k,'cagr']>=g.loc['LTI_AG','cagr']+1 and b>=60 and g.loc[k,'h1']>=g.loc['LTI_AG','h1'] and g.loc[k,'h2']>=g.loc['LTI_AG','h2']
        print('PASS' if ok else 'fail',k)
