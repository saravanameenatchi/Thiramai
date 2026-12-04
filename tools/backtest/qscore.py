# Point-in-time replica of the indicator's quality score from SEC 10-K data (values usable from their filing date).
import pickle,numpy as np,pandas as pd
from sysim import spy
REV=['Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','RevenueFromContractWithCustomerIncludingAssessedTax','SalesRevenueNet','SalesRevenueGoodsNet']
# Round 33 missing-data rule: STRICT (default) never assumes a missing value (debt / capex not 0, Piotroski needs all
# nine tests' inputs, extra SEC tags for lenders' revenue, capex and debt). QLEGACY=1 reproduces rounds 7-32 exactly.
LEGACY=__import__('os').environ.get('QLEGACY')=='1'
if not LEGACY: REV=REV+['RevenuesNetOfInterestExpense','SalesRevenueServicesNet']
COST=['CostOfRevenue','CostOfGoodsAndServicesSold','CostOfGoodsSold']
def _ser(R,tags,flow):
    """dict end->(val,filed) using the earliest filing; flow items need ~1y duration."""
    out={}
    for t in tags:
        for st,en,v,f,form,fp in R.get(t,[]):
            if flow:
                if not st: continue
                d=(pd.Timestamp(en)-pd.Timestamp(st)).days
                if d<330 or d>380: continue
            if en in out and out[en][1]<=f and out[en][2]<=tags.index(t): continue
            if en not in out or f<out[en][1] or (f==out[en][1] and tags.index(t)<out[en][2]): out[en]=(v,f,tags.index(t))
    return {k:(v[0],v[1]) for k,v in out.items()}
DERIVE_GP=True
SPLIT_FIX=True   # put SEC EPS / share counts on today's share basis (Yahoo prices are split-adjusted to today)
import json as _json,glob as _glob,os as _os
def _splits(sym):
    """list of (date, ratio) from splits/<sym>.json (fetch_splits.sh); [] if none"""
    f=f'splits/{sym}.json'
    if not _os.path.exists(f):
        if SPLIT_FIX and _glob.glob('splits/*.json'): print('WARNING no split file for',sym,flush=True)
        return []
    return [(pd.Timestamp(x['date'],unit='s').normalize(),x['numerator']/x['denominator']) for x in _json.load(open(f)) if x['denominator']>0]
def _after(spl,filed):
    """product of split ratios dated after the filing date (a filing already reflects splits before it)"""
    f=1.0
    for d,r in spl:
        if d>pd.Timestamp(filed): f*=r
    return f
def split_close(sym,b):
    """split-adjusted, NOT dividend-adjusted close (TradingView chart default) for valuation yields; falls back to b.close"""
    L=_glob.glob(f'data/{sym}.json')+_glob.glob(f'sectors/*/{sym}.json')+_glob.glob(f'r3/*/{sym}.json')+_glob.glob(f'r4/*/{sym}.json')
    if not L: return b.close
    r=_json.load(open(L[0]))['chart']['result'][0]
    c=pd.Series(r['indicators']['quote'][0]['close'],index=pd.to_datetime(r['timestamp'],unit='s').normalize(),dtype=float)
    c=c[~c.index.duplicated(keep='last')]
    return c.reindex(b.index).ffill().fillna(b.close)
def fy_table(R,sym=None):
    S=dict(rev=_ser(R,REV,1),gp=_ser(R,['GrossProfit'],1),cost=_ser(R,COST,1),cfo=_ser(R,['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations'],1),
      capex=_ser(R,['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets']+([] if LEGACY else ['PaymentsForCapitalImprovements']),1),ni=_ser(R,['NetIncomeLoss','ProfitLoss'],1),
      sh=_ser(R,['WeightedAverageNumberOfDilutedSharesOutstanding']+([] if LEGACY else ['WeightedAverageNumberOfShareOutstandingBasicAndDiluted']),1),eps=_ser(R,['EarningsPerShareDiluted','EarningsPerShareBasicAndDiluted'],1),
      ebit=_ser(R,['OperatingIncomeLoss'],1),ta=_ser(R,['Assets'],0),ac=_ser(R,['AssetsCurrent'],0),lc=_ser(R,['LiabilitiesCurrent'],0),tl=_ser(R,['Liabilities'],0),
      equity=_ser(R,['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'],0),re=_ser(R,['RetainedEarningsAccumulatedDeficit'],0),
      ltd=_ser(R,['LongTermDebtNoncurrent','LongTermDebt']+([] if LEGACY else ['LongTermDebtAndCapitalLeaseObligations']),0),
      cd=_ser(R,['DebtCurrent','LongTermDebtCurrent']+([] if LEGACY else ['LongTermDebtAndCapitalLeaseObligationsCurrent']),0),
      stb=_ser(R,['ShortTermBorrowings']+([] if LEGACY else ['CommercialPaper']),0),dtot=_ser(R,[] if LEGACY else ['DebtLongtermAndShorttermCombinedAmount'],0))
    if SPLIT_FIX and sym:
        spl=_splits(sym)
        S['sh']={e:(v*_after(spl,f),f) for e,(v,f) in S['sh'].items()}
        S['eps']={e:(v/_after(spl,f),f) for e,(v,f) in S['eps'].items()}
    ends=sorted(set(S['ni'])|set(S['rev']))
    if not ends: return None
    rows=[]
    for e in ends:
        fl=[S[k][e][1] for k in ('ni','rev','cfo','ta') if e in S[k]]
        r={k:(S[k][e][0] if e in S[k] else np.nan) for k in S}; r['end']=pd.Timestamp(e); r['filed']=pd.Timestamp(min(fl)); rows.append(r)
    d=pd.DataFrame(rows).set_index('end').sort_index()
    d=d[~d.index.duplicated()]
    if DERIVE_GP: d['gp']=d.gp.where(d.gp.notna(),d.rev-d.cost)
    d['tl']=d.tl.where(d.tl.notna(),d.ta-d.equity)
    if LEGACY:
        d['fcf']=d.cfo-d.capex.fillna(0)
        d['debt']=d.ltd.fillna(0)+d.cd.fillna(0)+d.stb.fillna(0)
    else:   # no capex figure -> FCF n/a; debt = total tag, else the reported items, else n/a
        d['eps']=d.eps.where(d.eps.notna(),np.where(d.sh>0,d.ni/d.sh,np.nan))
        d['fcf']=d.cfo-d.capex
        parts=d[['ltd','cd','stb']]
        d['debt']=d.dtot.where(d.dtot.notna(),parts.sum(axis=1,min_count=1))
    d['de']=np.where(d.equity>0,d.debt/d.equity,np.where(d.equity.notna(),np.inf,np.nan))  # negative equity fails (as in Pine)
    if not LEGACY: d['de']=np.where(d.debt.isna(),np.nan,d['de'])   # no debt figure -> D/E n/a
    # previous FY (end 300-430 days earlier)
    prev=[]
    for e in d.index:
        c=d[(d.index<=e-pd.Timedelta(days=300))&(d.index>=e-pd.Timedelta(days=430))]
        prev.append(c.index[-1] if len(c) else pd.NaT)
    P=d.reindex(prev); P.index=d.index
    # Piotroski F (9 tests; a test needing missing data scores 0)
    roa=d.ni/P.ta; roaP=P.ni/P.ta
    lev=(d.ltd.fillna(0) if LEGACY else d.ltd)/d.ta; levP=(P.ltd.fillna(0) if LEGACY else P.ltd)/P.ta
    cr=d.ac/d.lc; crP=P.ac/P.lc; gm=d.gp/d.rev; gmP=P.gp/P.rev; at=d.rev/P.ta
    P2=d.reindex([ (x if pd.notna(x) else pd.NaT) for x in prev]); 
    atP=pd.Series(np.nan,index=d.index)
    for i,e in enumerate(d.index):
        pe=prev[i]
        if pd.notna(pe):
            pp=d[(d.index<=pe-pd.Timedelta(days=300))&(d.index>=pe-pd.Timedelta(days=430))]
            if len(pp): atP.iloc[i]=d.rev[pe]/pp.ta.iloc[-1]
    f=(roa>0).astype(int)+(d.cfo>0)+(roa>roaP)+(d.cfo>d.ni)+(lev<levP)+(cr>crP)+(d.sh<=P.sh)+(gm>gmP)+(at>atP)
    if LEGACY: d['fscore']=np.where(d.ni.notna()&d.ta.notna()&d.cfo.notna()&P.ta.notna(),f,np.nan)
    else:      # every test needs its inputs; otherwise F is n/a (a missing test is not a failed test)
        allin=pd.concat([roa,roaP,d.cfo,d.ni,lev,levP,cr,crP,d.sh,P.sh,gm,gmP,at,atP],axis=1).notna().all(axis=1)
        d['fscore']=np.where(allin,f,np.nan)
    d['shP']=P.sh; d['taP']=P.ta; d['revP']=P.rev
    return d
def daily(d,b,cy=None):
    """per-day fundamentals (fund points need price for yields / Altman Z) -> arrays fundPts,fundMax,corePts,coreMax"""
    idx=b.index; c=(b.close if cy is None else cy).values; n=len(idx)
    if d is None or not len(d): z=np.zeros(n); return z,z,z,z
    dd=d.sort_values('filed'); dd=dd[~dd.filed.duplicated(keep='last')]
    pos=np.searchsorted(dd.filed.values+np.timedelta64(1,'D'),idx.values,side='right')-1
    F={k:np.where(pos>=0,dd[k].values[np.clip(pos,0,None)],np.nan) for k in dd.columns if k!='filed'}
    with np.errstate(all='ignore'):
        gpa=np.where(F['ta']>0,F['gp']/F['ta'],np.nan)
        shChg=np.where(F['shP']>0,F['sh']/F['shP'],np.nan); agr=np.where(F['taP']>0,F['ta']/F['taP']-1,np.nan)
        revG=np.where(F['revP']>0,F['rev']/F['revP']-1,np.nan); ey=F['eps']/c; mcap=F['sh']*c; fcfy=np.where(mcap>0,F['fcf']/mcap,np.nan)
        z=1.2*(F['ac']-F['lc'])/F['ta']+1.4*F['re']/F['ta']+3.3*F['ebit']/F['ta']+0.6*mcap/F['tl']+1.0*F['rev']/F['ta']
        av=lambda x:~np.isnan(x)
        safeAv=av(z)|av(F['de']); safeOk=np.where(av(z),z>1.8,(F['de']>=0)&(F['de']<1.5))
        p1=np.where(gpa>0.30,2,np.where(gpa>0.20,1,0))*av(gpa); m1=2*av(gpa)
        p2=(F['fcf']>0)*1+(F['cfo']>F['ni'])*1; m2=av(F['fcf'])*1+(av(F['cfo'])&av(F['ni']))*1
        p3=np.where(shChg<=0.98,2,np.where(shChg<=1.0,1,0))*av(shChg); m3=2*av(shChg)
        p4=(agr<0.20)*1; m4=av(agr)*1
        p5=(ey>0.04)*1+(fcfy>0.04)*1; m5=av(ey)*1+av(fcfy)*1
        p6=(safeAv&safeOk)*1; m6=safeAv*1
        p7=(revG>0.05)*1; m7=av(revG)*1
        p8=(F['fscore']>=7)*1; m8=av(F['fscore'])*1
    fund=p1+p2+p3+p4+p5+p6+p7+p8; fmax=m1+m2+m3+m4+m5+m6+m7+m8
    core=p1+p2+p3+p6+p7+p8; cmax=m1+m2+m3+m6+m7+m8
    return fund,fmax,core,cmax
def score_arrays(sym,b):
    try: R=pickle.load(open(f'sec/f/{sym}.pkl','rb')); d=fy_table(R,sym)
    except FileNotFoundError: d=None
    fund,fmax,core,cmax=daily(d,b,split_close(sym,b) if SPLIT_FIX else None)
    c=b.close; sp=spy.close.reindex(b.index).ffill()
    mom=c.shift(21)/c.shift(252)-1; smom=sp.shift(21)/sp.shift(252)-1; momOk=(mom>smom).values
    vol=c.pct_change().rolling(252).std(); svol=sp.pct_change().rolling(252).std()
    s200=c.rolling(200).mean()
    q1=momOk*2; n1=mom.notna().values*2; q2=(c>s200).values*1; n2=s200.notna().values*1; q3=(vol<svol*1.5).values*1; n3=(vol.notna()&svol.notna()).values*1
    tot=fund+q1+q2+q3; mx=fmax+n1+n2+n3
    with np.errstate(all='ignore'):
        score=np.where(mx>0,tot/mx,np.nan); coreS=np.where(cmax>0,core/cmax,np.nan)
    return dict(score=score,core=coreS,momOk=momOk&mom.notna().values,hi52=b.high.rolling(252).max().values,fmax=fmax)
