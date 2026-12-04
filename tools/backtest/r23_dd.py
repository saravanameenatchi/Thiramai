# Round 23: cutting the drawdown of Index mode (Faber month-end exit) with EARLY-WARNING overlays. Pre-registered 29 Nov 2026, BEFORE running.
# Question (user, QQQ case): index mode only sells at a month-end close, so a crash that starts mid-month or right after a month-end is
# fully taken (e.g. 2008, 2025-26: bought 667.74, peak ~762, now ~651). Can an early exit lower the drawdown without losing return?
# Sets: DEV = SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU EFA SMH XLB; FRESH = VTI MDY IJR IWF IWD RSP EEM EWJ EWG EWU EWC EWA EWZ
#   IBB KRE XHB ITB VNQ GDX. 2008-01 .. Nov 2026, dividend-adjusted, 0.07% cost, cash earns 0 (same as rounds 14 and 21).
# Base FAB10 = hold while the month-end close > 10-month SMA. Overlays only ADD exits to FAB10 (position = FAB10 AND NOT flat). After an
# overlay exit the ETF is re-bought at the next month-end where FAB10 is on (default) unless the variant says otherwise.
#   TR10   flat when close < 0.90 x highest close since the last buy (10% trailing stop on closes)
#   TR7    same, 7%
#   S50    flat after 2 closes in a row below SMA50 x 0.97 and SMA50 below its level 10 bars ago
#   DDAY   O'Neil distribution days: a close down >= 0.2% on volume above the prior day; >= 5 such days in the last 25 sessions AND close
#          within 8% of the 252-bar high -> flat (the "stalling at the top" warning). Not applied once a month-end exit has happened.
#   VOLF   flat while the ETF's own 21-day annualised volatility > 30% AND close below SMA50
#   SPYV   flat while SPY 21-day annualised volatility > 35% (the VOL35F rule of round 19, here on its own for ETFs)
#   DDCOMB first-fired of DDAY, S50 and VOLF
#   DDCOMB_RB as DDCOMB but re-buy daily when close > SMA50 and FAB10 is on and the warning has cleared (fewer than 3 distribution days)
#   AMENDMENT (written after seeing the first run, where DDAY fired so often the ETFs were invested only 20% of the time):
#   DDAY2 / DDAY2_RB  stricter distribution day = close down >= 0.4% on volume above the prior day AND >= 1.2x its 50-day average;
#          >= 5 in 25 sessions and close within 8% of the 252-bar high -> flat; _RB re-buys daily when close > SMA50 and fewer than 3 such days.
# Adoption rule (both sets, medians across ETFs): max DD at least 4 pts better than FAB10; Sharpe >= FAB10; CAGR >= FAB10 - 0.5;
#   CAGR >= FAB10 - 0.5 in both halves (2008-16, 2017-26). QQQ is reported in detail (max DD, lead time vs each major peak).
# Information: trades/yr, win rate, % invested. Nothing passes -> Index mode stays as is.
import sys,glob,os,numpy as np,pandas as pd,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sysim,r21_index as r21
from r21_index import stats,me_frame,trades
def spy_vol():
    r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();df=df[~df.index.duplicated(keep='last')]
    return df.close.pct_change().rolling(21).std()*np.sqrt(252)
SV=None
def overlays(c,v,fab):
    n=len(c);cv=c.values;vv=v.values;ix=c.index
    ret=c.pct_change().values;s50=c.rolling(50).mean().values;hi=c.rolling(252,min_periods=1).max().values
    dd=((ret<=-0.002)&(vv>np.r_[np.nan,vv[:-1]])).astype(int);dcnt=pd.Series(dd).rolling(25).sum().values
    va50=pd.Series(vv).rolling(50).mean().values
    dd2=((ret<=-0.004)&(vv>np.r_[np.nan,vv[:-1]])&(vv>=1.2*va50)).astype(int);dcnt2=pd.Series(dd2).rolling(25).sum().values
    vol=(c.pct_change().rolling(21).std()*np.sqrt(252)).values
    mev=np.zeros(n,bool);mev[[ix.get_loc(d) for d in me_frame(c).index]]=True
    fv=fab.values
    below=0;ownvol=np.zeros(n,bool)
    def run(kind):
        pos=0;peak=np.nan;flat=False;out=np.zeros(n);bel=0
        for i in range(n):
            if i>=10 and cv[i]<s50[i]*0.97 and s50[i]<s50[i-10]: bel+=1
            else: bel=0
            if kind=='SPYV': out[i]=fv[i]*(0.0 if SVa[i]>0.35 else 1.0);continue
            if fv[i]==0: pos=0;flat=False;out[i]=0;continue
            if flat:
                if kind=='DDAY2_RB':
                    if cv[i]>s50[i] and dcnt2[i]<3: flat=False
                elif kind=='DDCOMB_RB':
                    if cv[i]>s50[i] and dcnt[i]<3: flat=False
                elif mev[i]: flat=False
            if not flat:
                if pos==0: pos=1;peak=cv[i]
                peak=max(peak,cv[i]);w=False
                if kind=='TR10': w=cv[i]<0.90*peak
                if kind=='TR7': w=cv[i]<0.93*peak
                if kind=='S50': w=bel>=2
                if kind=='DDAY': w=dcnt[i]>=5 and cv[i]>=0.92*hi[i]
                if kind=='VOLF': w=vol[i]>0.30 and cv[i]<s50[i]
                if kind in('DDAY2','DDAY2_RB'): w=dcnt2[i]>=5 and cv[i]>=0.92*hi[i]
                if kind in('DDCOMB','DDCOMB_RB'): w=(dcnt[i]>=5 and cv[i]>=0.92*hi[i]) or bel>=2 or (vol[i]>0.30 and cv[i]<s50[i])
                if w: pos=0;flat=True
            else: pos=0
            out[i]=pos
        return out
    return run
def positions(c,v):
    global SV
    if SV is None: SV=spy_vol()
    P=r21.positions(c,v);fab=P['FAB10'];out={'FAB10':fab}
    global SVa;SVa=SV.reindex(c.index).ffill().fillna(0).values
    run=overlays(c,v,fab)
    for k in ['TR10','TR7','S50','DDAY','VOLF','SPYV','DDCOMB','DDCOMB_RB','DDAY2','DDAY2_RB']: out[k]=pd.Series(run(k),index=c.index)
    out['B&H']=pd.Series(1.0,index=c.index);return out
V=['FAB10','TR10','TR7','S50','DDAY','VOLF','SPYV','DDCOMB','DDCOMB_RB','DDAY2','DDAY2_RB']
def run_set(d,detail=None):
    rows=[]
    for pth in sorted(glob.glob(d+'/*.json')):
        t=os.path.basename(pth)[:-5];b=sysim.load(pth);D=sysim.prep(b);idx=D['idx']
        c=pd.Series(D['c'],index=idx);v=pd.Series(b.volume.reindex(idx).values,index=idx);P=positions(c,v);r=c.pct_change()
        for k,x in P.items():
            ps=x.shift(1).fillna(0);rr=(r*ps-ps.diff().abs().fillna(0)*0.0007)['2008':];pp=ps['2008':]
            tr=trades(x['2008':],c['2008':]) if k!='B&H' else []
            rows.append(dict(t=t,v=k,**stats(rr),h1=stats(rr[:'2016'])['cagr'],h2=stats(rr['2017':])['cagr'],inv=pp.mean()*100,
                             tpy=len(tr)/(len(pp)/252),win=100*np.mean([q>0 for q in tr]) if tr else np.nan))
        if t==detail:
            print('\nQQQ equity drawdown episodes (price peak -> worst trough, and what each rule did)')
            for k in ['FAB10','DDAY2','DDAY2_RB','S50','TR10']:
                ps=P[k].shift(1).fillna(0);rr=(r*ps-ps.diff().abs().fillna(0)*0.0007)['2008':];e=(1+rr.fillna(0)).cumprod();dd=e/e.cummax()-1
                print(k,'max DD',round(dd.min()*100,1),'on',dd.idxmin().date())
            for a,b2 in [('2008-01-01','2009-03-31'),('2018-09-01','2018-12-31'),('2020-02-01','2020-04-30'),('2021-11-01','2022-12-31'),('2025-02-01','2025-06-30'),('2025-10-01','2026-11-27')]:
                seg=c[a:b2];pk=seg.idxmax();tr_=seg[pk:].idxmin()
                print(f'-- peak {pk.date()} {seg.max():.1f} trough {tr_.date()} {seg[pk:].min():.1f} ({(seg[pk:].min()/seg.max()-1)*100:.0f}%)')
                for k in ['FAB10','DDAY2','DDAY2_RB','S50','TR10']:
                    p=P[k][pk:tr_];ex=p[p==0];print(f'   {k:10s} sold at',(f"{ex.index[0].date()} {c[ex.index[0]]:.1f} ({(c[ex.index[0]]/seg.max()-1)*100:.0f}% from peak)" if len(ex) else 'did not sell before the trough'))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',220);res={}
    for name,d in [('DEV',sys.argv[1]),('FRESH',sys.argv[2])]:
        df=run_set(d,detail='QQQ' if name=='DEV' else None);res[name]=df
        g=df.groupby('v')[['cagr','dd','sh','h1','h2','inv','tpy','win']].median();print(f'\n== {name}: {df.t.nunique()} ETFs, medians');print(g.reindex(V+['B&H']).round(2))
    for k in V[1:]:
        ok=True;why=[]
        for name,df in res.items():
            g=df.groupby('v')[['cagr','dd','sh','h1','h2']].median();f=g.loc['FAB10'];x=g.loc[k]
            c=[x.dd>=f.dd+4,x.sh>=f.sh,x.cagr>=f.cagr-0.5,x.h1>=f.h1-0.5,x.h2>=f.h2-0.5]
            if not all(c): ok=False;why.append(name+':'+''.join('1' if y else '0' for y in c))
        print('PASS' if ok else 'fail',k,why)
