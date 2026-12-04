# Round 8: data-coverage rule (item 1) and backup gross-profit field (item 2). Pre-registered, Nov 2026, before running.
# Baseline CUR50 = published defaults (score >= 50%, leader route core >= 50%, cancel if gate fails or core < 40%,
# SCORE exit core < 40% for 5 closes). Score uses the reported GrossProfit only (as the indicator does today).
# Variants:
#   FB      gross profit falls back to revenue - cost of revenue when GrossProfit is not reported
#   COVP    LOW DATA (< 6 of 12 business points available): quality gate ignored, price rules decide; no quality cancel/exit
#   COVL    LOW DATA: buy only via the momentum-leader route (beats SPY, within 10% of 52w high), no core requirement
#   COVB    LOW DATA: no new buys
#   FB_COVP / FB_COVL / FB_COVB  combinations
#   CUR65   old 65% threshold (reference, and for the signal-loss check)
# Adoption rule (same as round 7): a variant replaces CUR50 only if on ALL THREE universes (2012-2026):
#   Sharpe >= CUR50's, CAGR >= CUR50's - 0.5 pt, max drawdown no more than 3 pts worse. Several pass -> highest mean Sharpe.
import glob,os,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import qscore
from sysim import load
from qtest import GL,universe,stats,START
BASE=dict(trail=10.0,tbuf=0.02,tdays=2,wait=20,starter=0.5,thr=0.50,lcore=0.5,ver='nd',cov=None)
V={'CUR50':{},'CUR65':dict(thr=0.65),'FB':dict(ver='fb'),'COVP':dict(cov='p'),'COVL':dict(cov='l'),'COVB':dict(cov='b'),
   'FB_COVP':dict(ver='fb',cov='p'),'FB_COVL':dict(ver='fb',cov='l'),'FB_COVB':dict(ver='fb',cov='b')}
def _nd(p):
    qscore.DERIVE_GP=False
    b=load(p); a=qscore.score_arrays(os.path.basename(p)[:-5],b); return p,(a['score'],a['core'],a['fmax'])
def universe2(u):
    f=f'q2_{u}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    U=universe(u)
    with Pool(4) as pl: R=dict(pl.map(_nd,list(U)))
    for p,D in U.items():
        D['score_fb'],D['core_fb'],D['fmax_fb']=D['score'],D['core'],D['fmax']
        D['score_nd'],D['core_nd'],D['fmax_nd']=R[p]
    pickle.dump(U,open(f,'wb')); return U
def runq(D,P):
    c=D['c'];n=len(c);v=P['ver'];sc=D['score_'+v];co=D['core_'+v];fm=np.asarray(D['fmax_'+v])
    with np.errstate(invalid='ignore'):
        near=D['momOk']&(c>=0.9*D['hi52'])
        lead=near&(co>=P['lcore'])
        qok=(sc>=P['thr'])|lead
        exq=np.where(np.isnan(co),sc,co); low=exq<0.4
        if P['cov']:
            ld=fm<6
            if P['cov']=='p': qok=np.where(ld,True,qok); low=np.where(ld,False,low)
            elif P['cov']=='l': qok=np.where(ld,near,qok)
            elif P['cov']=='b': qok=np.where(ld,False,qok)
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[]
    for i in range(260,n):
        below=below+1 if c[i]<D['s200'][i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=D['reg'][i] and not D['block'][i] and qok[i]
        newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=c[i]<D['s200'][i]*(1-P['tbuf']) or below>=P['tdays']
            if c[i]<stop or tx or lowc>=5: newpos=0;state=0
            elif D['trig'][i] and okBuy and c[i]>D['s50'][i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        elif state==1:
            bad=not(c[i]>D['s200'][i] and D['s50'][i]>D['s200'][i] and D['reg'][i] and not D['block'][i]) or not qok[i] or low[i]
            if bad: state=0
            elif D['trig'][i]: newpos=1.0;entered=True
            elif i-arm>=P['wait']: newpos=P['starter'];entered=True
        elif D['trend'][i] and okBuy: state=1;arm=i
        if entered: state=2;hic=c[i];stop=max(c[i]-3*D['atr'][i],c[i]*0.85);lastbuy=i;lowc=0
        pos=newpos; POS.append(pos)
    return pd.Series(POS,index=D['idx'][260:])
def _pos(a): D,v=a; return runq(D,dict(BASE,**v))
def evalu(U):
    keys=list(U); rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    rows=[];PP={}
    with Pool(4) as pl:
        for k,v in V.items():
            S=pl.map(_pos,[(U[kk],v) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0); PP[k]=P
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            s=stats(pr); rows.append(dict(variant=k,**s,held=(P>0).sum(axis=1).mean(),invested=(P.sum(axis=1)/n).mean()*100))
    return pd.DataFrame(rows).round(2),PP
def trades(pos,c):
    """list of (entry_date, exit_date, return) from a position series"""
    out=[];on=None;p=pos.values;idx=pos.index
    for i in range(len(p)):
        if p[i]>0 and on is None: on=i
        elif p[i]==0 and on is not None: out.append((idx[on],idx[i],c.loc[idx[i]]/c.loc[idx[on]]-1)); on=None
    if on is not None: out.append((idx[on],idx[-1],c.loc[idx[-1]]/c.loc[idx[on]]-1))
    return out
if __name__=='__main__':
    pd.set_option('display.width',250); out={};LOSS={}
    for u in ['U40','U330','U3']:
        U=universe2(u); t,PP=evalu(U); out[u]=t
        print(f'\n== {u}: {len(U)} stocks, {START[:4]}-2026'); print(t.to_string(index=False),flush=True)
        # signal-loss check: CUR65 trades not overlapped (>=50% of days) by any CUR50 trade, and vice versa
        L=[];G=[]
        for k in U:
            c=pd.Series(U[k]['c'],index=U[k]['idx'])
            a=trades(PP['CUR65'][k],c); b=trades(PP['CUR50'][k],c)
            def cov(t,others): 
                d=(t[1]-t[0]).days or 1
                return max([max(0,(min(t[1],o[1])-max(t[0],o[0])).days)/d for o in others]+[0])
            L+=[(os.path.basename(k)[:-5],)+x for x in a if cov(x,b)<0.5]
            G+=[(os.path.basename(k)[:-5],)+x for x in b if cov(x,a)<0.5]
        nA=sum(len(trades(PP['CUR65'][k],pd.Series(U[k]['c'],index=U[k]['idx']))) for k in U)
        L=pd.DataFrame(L,columns=['sym','entry','exit','ret']); G=pd.DataFrame(G,columns=['sym','entry','exit','ret']); LOSS[u]=(L,G,nA)
        print(f'-- 65% trades: {nA}. Lost at 50%: {len(L)} (mean {L.ret.mean()*100:.1f}%, wins>50%: {(L.ret>0.5).sum()}). New at 50%: {len(G)} (mean {G.ret.mean()*100:.1f}%, wins>50%: {(G.ret>0.5).sum()})')
        print('   biggest lost:'); print(L.sort_values('ret',ascending=False).head(8).to_string(index=False))
    os.makedirs('r8',exist_ok=True); pickle.dump((out,LOSS),open('r8/qtest2.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}; ok=[]
    for v in V:
        if v in('CUR50','CUR65'): continue
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR50','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR50','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR50','dd']-3 for u in T)
        print('PASS' if p else 'fail',v); ok+=[v] if p else []
    if ok: print('CHOSEN:',max(ok,key=lambda v:np.mean([T[u].loc[v,'sharpe'] for u in T])))
