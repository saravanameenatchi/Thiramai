# Round 7: test the QUALITY SCORE gate (never tested before: earlier rounds had no fundamentals). Pre-registered, Nov 2026.
# Fundamentals: SEC 10-K XBRL (companyfacts), each value usable from the day after its filing date. Score replicated from the
# indicator (16 points; a component counts only when its data exists). Period 2012-01-01 .. 2026-11 (XBRL coverage).
# Variants (all keep the published price rules: trend template, SPY regime, Wyckoff veto, pullback trigger, BUY 1/2 after 20 bars,
# 10x ATR trail, trend exit 2% / 2 closes below SMA200):
#   NOQ      no quality gate, no score exit (= what rounds 1-5 tested)
#   CUR      published: SETUP/ADD need score >= 65% or momentum leader (core >= 50%); cancel if gate fails or core < 40%;
#            SCORE exit when core < 40% for 5 closes
#   CUR_NOSX CUR without the SCORE exit
#   NOQ_SX   no gate, SCORE exit only
#   T55/T50  CUR with the score threshold at 55% / 50%
#   L40      CUR with the leader core requirement at 40%
#   LANY     CUR with no core requirement for leaders
#   CORE50   gate = core quality >= 50% only (no total score, no leader route)
# Adoption rule (fixed before running): a variant replaces CUR only if on ALL THREE universes (2012-2026):
#   Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, and max drawdown no more than 3 pts worse than CUR's.
#   If several pass, take the highest mean Sharpe across the three universes.
import sys,glob,os,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
from sysim import load,prep
from qscore import score_arrays
GL={'U40':['data/*.json'],'U330':['sectors/*/*.json'],'U3':['r3/[A-Z]*/*.json']}
BASE=dict(trail=10.0,tbuf=0.02,tdays=2,wait=20,starter=0.5,gate='none',sx=False,thr=0.65,lcore=0.5)
V={'NOQ':{},'CUR':dict(gate='cur',sx=True),'CUR_NOSX':dict(gate='cur'),'NOQ_SX':dict(sx=True),
   'T55':dict(gate='cur',sx=True,thr=0.55),'T50':dict(gate='cur',sx=True,thr=0.50),'L40':dict(gate='cur',sx=True,lcore=0.40),
   'LANY':dict(gate='cur',sx=True,lcore=None),'CORE50':dict(gate='core50',sx=True)}
START='2012-01-01'
def _prep(p):
    try:
        b=load(p)
        if len(b)<800 or 'SPY' in p: return None
        D=prep(b); D.update(score_arrays(os.path.basename(p)[:-5],b)); return (p,D)
    except Exception as e: return None
def universe(u):
    f=f'q_{u}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    files=sorted(sum([glob.glob(g) for g in GL[u]],[]))
    with Pool(4) as pl: R=[x for x in pl.map(_prep,files) if x]
    d={p:D for p,D in R}; pickle.dump(d,open(f,'wb')); return d
def runq(D,P):
    c=D['c'];n=len(c);sc=D['score'];co=D['core']
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&((co>=P['lcore']) if P['lcore'] is not None else True)
        if P['gate']=='cur': qok=(sc>=P['thr'])|lead
        elif P['gate']=='core50': qok=co>=0.5
        else: qok=np.ones(n,bool)
        exq=np.where(np.isnan(co),sc,co); low=exq<0.4
    state=0;arm=0;pos=0.0;stop=hic=np.nan;lastbuy=-99;below=0;lowc=0;POS=[]
    for i in range(260,n):
        below=below+1 if c[i]<D['s200'][i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=D['reg'][i] and not D['block'][i] and qok[i]
        newpos=pos;entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=c[i]<D['s200'][i]*(1-P['tbuf']) or below>=P['tdays']
            if c[i]<stop or tx or (P['sx'] and lowc>=5): newpos=0;state=0
            elif D['trig'][i] and okBuy and c[i]>D['s50'][i] and i-lastbuy>=10 and pos<1: newpos=1.0;lastbuy=i
        elif state==1:
            bad=not(c[i]>D['s200'][i] and D['s50'][i]>D['s200'][i] and D['reg'][i] and not D['block'][i])
            if P['gate']!='none': bad=bad or not qok[i] or low[i]
            if bad: state=0
            elif D['trig'][i]: newpos=1.0;entered=True
            elif i-arm>=P['wait']: newpos=P['starter'];entered=True
        elif D['trend'][i] and okBuy: state=1;arm=i
        if entered: state=2;hic=c[i];stop=max(c[i]-3*D['atr'][i],c[i]*0.85);lastbuy=i;lowc=0
        pos=newpos; POS.append(pos)
    return pd.Series(POS,index=D['idx'][260:])
def stats(r):
    r=r.dropna(); E=(1+r).cumprod(); y=len(r)/252
    return dict(cagr=(E.iloc[-1]**(1/y)-1)*100,dd=(E/E.cummax()-1).min()*100,sharpe=r.mean()/r.std()*np.sqrt(252))
def _pos(a): D,v=a; return runq(D,dict(BASE,**v))
def evalu(U):
    keys=list(U)
    rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    rows=[]; ew=rets.mean(axis=1); s=stats(ew); rows.append(dict(variant='EW buy&hold',**s,c1219=stats(ew[:'2019'])['cagr'],c2022=stats(ew['2020':'2022'])['cagr'],c2326=stats(ew['2023':])['cagr'],invested=100))
    with Pool(4) as pl:
        for k,v in V.items():
            S=pl.map(_pos,[(U[kk],v) for kk in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            s=stats(pr); rows.append(dict(variant=k,**s,c1219=stats(pr[:'2019'])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],c2326=stats(pr['2023':])['cagr'],invested=(P.sum(axis=1)/n).mean()*100))
    return pd.DataFrame(rows).round(2)
if __name__=='__main__':
    pd.set_option('display.width',250); out={}
    for u in ['U40','U330','U3']:
        U=universe(u); t=evalu(U); out[u]=t; print(f'\n== {u}: {len(U)} stocks, {START[:4]}-2026'); print(t.to_string(index=False),flush=True)
    os.makedirs('r7',exist_ok=True); pickle.dump(out,open('r7/qtest.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}; ok=[]
    for v in V:
        if v=='CUR': continue
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
        print('PASS' if p else 'fail',v); ok+=[v] if p else []
    if ok: print('CHOSEN:',max(ok,key=lambda v:np.mean([T[u].loc[v,'sharpe'] for u in T])))
