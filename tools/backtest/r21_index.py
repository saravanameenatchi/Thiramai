# Round 21: improving "Index mode" (Faber 10-month SMA). Pre-registered 29 Nov 2026, BEFORE running.
# Question (user, QQQ case): index mode made +564% on QQQ vs +1232% buy & hold, 44% win rate, many one-month whipsaws.
# Is there a simple rule that raises return / win rate while keeping the drawdown benefit?
# Sets: DEV = SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU EFA SMH XLB; FRESH = the 19 ETFs of round 14
#   (VTI MDY IJR IWF IWD RSP EEM EWJ EWG EWU EWC EWA EWZ IBB KRE XHB ITB VNQ GDX). 2008-01 .. Nov 2026, adjusted closes,
#   0.07% cost per unit of turnover, cash earns 0 (as in round 14). Signal at the close, position from the next bar.
# Baseline FAB10: month-end close > SMA of 10 month-end closes -> hold next month, else cash.
# Variants (position series only; one data source per ETF, close prices only):
#   SMA8 / SMA12   other lengths.            BAND   enter > SMA10 x 1.00, exit only < SMA10 x 0.97 (hysteresis).
#   MOM12          hold if 12-month return > 0.          OR2   FAB10 or MOM12 on.     AND2  both on.
#   FASTIN         FAB10 exit at month-end; while out, re-enter on any daily close > SMA10 level x 1.02 AND > SMA200.
#   HALF           1.0 if month-end close > SMA10 and > SMA200 daily; 0.5 if only one; 0 if neither.
#   DEEPX          FAB10 but exits only if also close < SMA10 x 0.97 (skip shallow-dip exits); entries unchanged.
#   CONF           exit at a month-end only if close < SMA10 level AND close < SMA200; re-enter when close > SMA10 level OR > SMA200 (month-end).
#   VOTE3          weight = (month-end > SMA10) + (> SMA200) + (12m return > 0), divided by 3.
#   VOLX           FAB10 exit ignored when 21d vol of the ETF < 12% annualised and drawdown from 252d high < 10%.
# Adoption rule (both sets, medians across ETFs): Sharpe >= FAB10; CAGR >= FAB10 + 0.5 pt; max DD no more than 3 pts
#   worse; beats FAB10's CAGR on >= 60% of the ETFs; CAGR >= FAB10 - 0.3 in both halves (2008-16, 2017-26).
# Information: win rate of trades, trades/yr, % invested, buy & hold. Results reported honestly either way.
import sys,glob,os,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sysim
def stats(r):
    r=r.dropna(); e=(1+r).cumprod(); y=len(r)/252
    return dict(cagr=e.iloc[-1]**(1/y)*100-100,dd=(e/e.cummax()-1).min()*100,sh=r.mean()/r.std()*np.sqrt(252) if r.std()>0 else 0)
def me_frame(c):
    s=pd.Series(c.values,index=c.index); g=s.groupby([s.index.year,s.index.month])
    last=g.tail(1); return last
def monthly_signal(c,fn):
    last=me_frame(c); f=fn(last).astype(float); return f.reindex(c.index).ffill().fillna(0)
def sma_m(n): return lambda m:(m>m.rolling(n).mean())
def hyst(m,n,lo):
    s=m.rolling(n).mean(); out=[];on=False
    for a,b in zip(m.values,s.values):
        if np.isnan(b): on=False
        elif on and a<b*lo: on=False
        elif (not on) and a>b: on=True
        out.append(on)
    return pd.Series(out,index=m.index)
def positions(c,v):
    last=me_frame(c); n=len(c); P={}
    fab=(last>last.rolling(10).mean()); P['FAB10']=fab.astype(float).reindex(c.index).ffill().fillna(0)
    P['SMA8']=monthly_signal(c,sma_m(8)); P['SMA12']=monthly_signal(c,sma_m(12))
    P['BAND']=hyst(last,10,0.97).astype(float).reindex(c.index).ffill().fillna(0)
    mom=(last>last.shift(12)); P['MOM12']=mom.astype(float).reindex(c.index).ffill().fillna(0)
    P['OR2']=np.maximum(P['FAB10'],P['MOM12']); P['AND2']=np.minimum(P['FAB10'],P['MOM12'])
    s200=c.rolling(200).mean(); lvl=last.rolling(10).mean().reindex(c.index).ffill()
    # FASTIN: state machine
    fi=[];on=0
    fabv=P['FAB10'].values; mev=pd.Series(False,index=c.index); mev[last.index]=True
    for i in range(n):
        if mev.iloc[i]: on=fabv[i]
        elif on==0 and fabv[i]==0 and c.iloc[i]>lvl.iloc[i]*1.02 and c.iloc[i]>s200.iloc[i]: on=1
        fi.append(on)
    P['FASTIN']=pd.Series(fi,index=c.index)
    # HALF: evaluated at month-end using both
    both=(last>last.rolling(10).mean()).astype(float)+(c.reindex(last.index)>s200.reindex(last.index)).astype(float)
    P['HALF']=(both/2).reindex(c.index).ffill().fillna(0)
    # DEEPX
    s10=last.rolling(10).mean(); on=False; out=[]
    for a,b in zip(last.values,s10.values):
        if np.isnan(b): on=False
        elif on and a<b*0.97: on=False
        elif (not on) and a>b: on=True
        out.append(on)
    P['DEEPX']=pd.Series(out,index=last.index).astype(float).reindex(c.index).ffill().fillna(0)
    # DEEPX as written = BAND with lo .97 and enter >SMA10; identical logic by design -> keep only BAND, drop duplicate
    del P['DEEPX']
    # VOLX
    r=c.pct_change(); vol=r.rolling(21).std()*np.sqrt(252); dd=c/c.rolling(252,min_periods=1).max()-1
    on=0.0;out=[]
    for i in range(n):
        if mev.iloc[i]:
            f=fabv[i]
            if on==1 and f==0 and vol.iloc[i]<0.12 and dd.iloc[i]>-0.10: f=1
            on=f
        out.append(on)
    P['VOLX']=pd.Series(out,index=c.index)
    s200m=c.reindex(last.index).rolling(1).mean()*0+s200.reindex(last.index)
    a=(last>s10); b=(c.reindex(last.index)>s200.reindex(last.index)); on=False;out=[]
    for x,y,z in zip(a.values,b.values,s10.values):
        if np.isnan(z): on=False
        elif on and (not x) and (not y): on=False
        elif (not on) and (x or y): on=True
        out.append(on)
    P['CONF']=pd.Series(out,index=last.index).astype(float).reindex(c.index).ffill().fillna(0)
    P['VOTE3']=((a.astype(float)+b.astype(float)+mom.astype(float))/3).reindex(c.index).ffill().fillna(0)
    P['B&H']=pd.Series(1.0,index=c.index)
    return P
V=['FAB10','SMA8','SMA12','BAND','MOM12','OR2','AND2','FASTIN','HALF','CONF','VOTE3','VOLX']
def trades(pos,c):
    p=pos.shift(1).fillna(0).values;px=c.values;res=[];ent=None
    for i in range(1,len(p)):
        if p[i]>0 and p[i-1]==0: ent=px[i-1]
        if p[i]==0 and p[i-1]>0 and ent: res.append(px[i-1]/ent-1);ent=None
    return res
def run_set(d):
    rows=[]
    for pth in sorted(glob.glob(d+'/*.json')):
        t=os.path.basename(pth)[:-5]; b=sysim.load(pth); D=sysim.prep(b); idx=D['idx']
        c=pd.Series(D['c'],index=idx); P=positions(c,b.volume)
        r=c.pct_change()
        for k,x in P.items():
            ps=x.shift(1).fillna(0); rr=(r*ps-ps.diff().abs().fillna(0)*0.0007)['2008':]; pp=ps['2008':]
            tr=trades(x['2008':],c['2008':]) if k!='B&H' else []
            rows.append(dict(t=t,v=k,**stats(rr),h1=stats(rr[:'2016'])['cagr'],h2=stats(rr['2017':])['cagr'],inv=pp.mean()*100,
                             tpy=len(tr)/(len(pp)/252),win=100*np.mean([q>0 for q in tr]) if tr else np.nan))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',220); res={}
    for name,d in [('DEV',sys.argv[1]),('FRESH',sys.argv[2])]:
        df=run_set(d); res[name]=df
        g=df.groupby('v')[['cagr','dd','sh','h1','h2','inv','tpy','win']].median()
        base=df[df.v=='FAB10'].set_index('t').cagr
        g['beatsFAB%']=[100*(df[df.v==k].set_index('t').cagr>base).mean() for k in g.index]
        print(f'\n== {name}: {df.t.nunique()} ETFs, medians'); print(g.reindex(V+['B&H']).round(2))
    for k in V[1:]:
        ok=True;why=[]
        for name,df in res.items():
            g=df.groupby('v')[['cagr','dd','sh','h1','h2']].median(); base=df[df.v=='FAB10'].set_index('t').cagr
            b=100*(df[df.v==k].set_index('t').cagr>base).mean()
            c=[g.loc[k,'sh']>=g.loc['FAB10','sh'],g.loc[k,'cagr']>=g.loc['FAB10','cagr']+0.5,g.loc[k,'dd']>=g.loc['FAB10','dd']-3,b>=60,
               g.loc[k,'h1']>=g.loc['FAB10','h1']-0.3,g.loc[k,'h2']>=g.loc['FAB10','h2']-0.3]
            if not all(c): ok=False;why.append(name+':'+''.join('1' if x else '0' for x in c))
        print('PASS' if ok else 'fail',k,why)
