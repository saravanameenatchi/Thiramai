# Round 16: can STOCK SELECTION (value + quality + momentum ranking) beat SPY? Pre-registered 28 Nov 2026, BEFORE running.
# Question (user): the goal is to beat SPY's return; finding undervalued, solid stocks is the key. What is practical?
# Background: the LTI timing rules mostly cut drawdowns; on the stock sets their CAGR is below equal-weight buy & hold.
# Literature for selection: Asness-Moskowitz-Pedersen 2013 (value + momentum everywhere), Novy-Marx 2013 (gross
# profitability), Piotroski 2000, Asness-Frazzini-Pedersen 2019 (quality), Greenblatt (cheap + good), Faber 2007 (trend).
# Pool: U330 + U3 + U4 (about 1,080 stocks; U40 left out because it was hand-picked with hindsight). These are TODAY's
# survivors, so every result is too high (survivorship). The fair test is therefore selection vs the SAME pool held equally
# (EW pool); SPY (dividend-adjusted) is shown too.
# Method: at each month-end close rank the eligible stocks, hold the top N=30 equally weighted from the next bar,
# 0.07% cost per unit of turnover. Fundamentals are SEC annual (10-K) data, point in time (from the filing date).
# Factors: MOM = 12-1 month return; VAL = average rank of earnings yield and FCF yield; QUAL = average rank of gross
#   profit / assets, share count change (lower better), Piotroski-type business points (fund pts / max, as in the score).
# Eligible for VAL/QUAL ranks: >= 6 business points of data and price >= $5. Variants:
#   S_MOM top MOM | S_VAL top VAL | S_QUAL top QUAL | S_QV average of QUAL and VAL ranks | S_QVM average of QUAL, VAL, MOM
#   S_QVM_T  S_QVM among stocks with close > SMA 200 only (empty slots = cash)
#   S_QVM_TR S_QVM_T, and all cash while SPY's month-end close < its 10-month average (Faber on SPY, as Index mode)
# "Practical" pass rule: over 2012-2026 AND in both halves (2012-18, 2019-26) CAGR above BOTH the EW pool and SPY, and
# Sharpe >= the EW pool's. Robustness (information): N = 15 and 50.
import os,sys,glob,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import sysim,qscore
CSV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stocks.csv')
def feats(row):
    t,p=row
    try:
        b=sysim.load(p); R=pickle.load(open(f'sec/f/{t}.pkl','rb')) if os.path.exists(f'sec/f/{t}.pkl') else None
        d=qscore.fy_table(R,t) if R is not None else None
        fund,fmax,_,_=qscore.daily(d,b,qscore.split_close(t,b) if qscore.SPLIT_FIX else None)
        c=b.close; idx=b.index; raw=qscore.split_close(t,b) if qscore.SPLIT_FIX else c
        out=pd.DataFrame(index=idx); out['c']=c; out['s200']=c.rolling(200).mean(); out['mom']=c.shift(21)/c.shift(252)-1
        out['fr']=np.where(fmax>0,fund/np.maximum(fmax,1),np.nan); out['fmax']=fmax; out['px']=np.asarray(raw)
        if d is not None and len(d):
            dd=d.sort_values('filed'); dd=dd[~dd.filed.duplicated(keep='last')]
            pos=np.searchsorted(dd.filed.values+np.timedelta64(1,'D'),idx.values,side='right')-1
            F={k:np.where(pos>=0,dd[k].values[np.clip(pos,0,None)],np.nan) for k in ['gp','ta','sh','eps','fcf']}
            prevsh=pd.Series(F['sh'],index=idx).shift(252).values
            with np.errstate(all='ignore'):
                out['gpa']=np.where(F['ta']>0,F['gp']/F['ta'],np.nan); out['ey']=F['eps']/out['px'].values
                out['fcfy']=F['fcf']/(F['sh']*out['px'].values); out['shc']=F['sh']/prevsh-1
        else:
            for k in ['gpa','ey','fcfy','shc']: out[k]=np.nan
        me=out.groupby([idx.year,idx.month]).tail(1)
        return t,me,c.pct_change()
    except Exception as e:
        return t,None,None
def build():
    f='r16_feats.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    s=pd.read_csv(CSV); s=s[s.universe.isin(['U330','U3','U4'])].drop_duplicates('ticker')
    with Pool(4) as pl: X=pl.map(feats,list(zip(s.ticker,s.folder)))
    ME={t:m for t,m,_ in X if m is not None}; RET=pd.DataFrame({t:r for t,_,r in X if r is not None})
    pickle.dump((ME,RET),open(f,'wb')); return ME,RET
def panel(ME,k):
    return pd.DataFrame({t:m[k].set_axis(m.index.to_period('M')) for t,m in ME.items()})
def rk(x): return x.rank(axis=1,pct=True)
def run(name,ME,RET,N=30):
    P={k:panel(ME,k) for k in ['c','s200','mom','fr','fmax','px','gpa','ey','fcfy','shc']}
    ok=(P['fmax']>=6)&(P['px']>=5)
    val=(rk(P['ey'].where(ok))+rk(P['fcfy'].where(ok)))/2
    qual=(rk(P['gpa'].where(ok))+rk(-P['shc'].where(ok))+rk(P['fr'].where(ok)))/3
    mom=rk(P['mom'].where(P['px']>=5))
    sc={'S_MOM':mom,'S_VAL':val,'S_QUAL':qual,'S_QV':(qual+val)/2,'S_QVM':(qual+val+mom.where(ok))/3}
    sc['S_QVM_T']=sc['S_QVM'].where(P['c']>P['s200']); sc['S_QVM_TR']=sc['S_QVM_T']
    s=name; S_=sc[s]
    spy=sysim.spy.close; sm=spy.groupby([spy.index.year,spy.index.month]).last(); sm.index=pd.PeriodIndex([pd.Period(f'{y}-{m:02d}','M') for y,m in sm.index])
    spy_on=sm>sm.rolling(10).mean()
    W={}
    for per,row in S_.iterrows():
        top=row.dropna().nlargest(N).index
        w=pd.Series(1.0/N,index=top)
        if s=='S_QVM_TR' and not spy_on.get(per,True): w=w*0
        W[per]=w
    W=pd.DataFrame(W).T.fillna(0)
    days=RET.index; per=days.to_period('M')
    # weights decided at month-end close apply from the next bar: shift the period by one month
    Wd=W.reindex(per-1).set_axis(days).fillna(0)
    Wd=Wd.reindex(columns=RET.columns).fillna(0)
    to=Wd.diff().abs().sum(axis=1).fillna(0)
    r=(Wd*RET.fillna(0)).sum(axis=1)-to*0.0007
    return r['2012':]
def stats(r):
    r=r.dropna(); e=(1+r).cumprod(); y=len(r)/252
    return dict(cagr=e.iloc[-1]**(1/y)*100-100,dd=(e/e.cummax()-1).min()*100,sharpe=r.mean()/r.std()*np.sqrt(252))
if __name__=='__main__':
    pd.set_option('display.width',220)
    ME,RET=build(); print('stocks',len(ME))
    rows=[];ser={}
    spy=sysim.spy.close.pct_change()['2012':]; ser['SPY']=spy
    ew=RET['2012':].mean(axis=1); ser['EW pool']=ew
    for v in ['S_MOM','S_VAL','S_QUAL','S_QV','S_QVM','S_QVM_T','S_QVM_TR']:
        ser[v]=run(v,ME,RET)
        for n in (15,50): ser[f'{v} N{n}']=run(v,ME,RET,n)
    for k,r in ser.items():
        rows.append(dict(v=k,**stats(r),h1=stats(r[:'2018'])['cagr'],h2=stats(r['2019':])['cagr'],c2022=stats(r['2022'])['cagr'],c2026=stats(r['2026'])['cagr']))
    T=pd.DataFrame(rows).set_index('v'); print(T.round(2).to_string())
    pickle.dump(T,open('r16_out.pkl','wb'))
    for v in ['S_MOM','S_VAL','S_QUAL','S_QV','S_QVM','S_QVM_T','S_QVM_TR']:
        ok=all(T.loc[v,h]>max(T.loc['SPY',h],T.loc['EW pool',h]) for h in ['cagr','h1','h2']) and T.loc[v,'sharpe']>=T.loc['EW pool','sharpe']
        print('PASS' if ok else 'fail',v)
