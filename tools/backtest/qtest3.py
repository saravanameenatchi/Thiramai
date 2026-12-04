# Round 9: faster momentum check (prompted by CAKE's June-July 2026 recovery). Pre-registered, Nov 2026, before running.
# Baseline CUR = published defaults: score >= 65% or leader (core >= 50%), low-data rule on, SCORE exit, momentum check =
# 12-1 month return beats SPY's (2 score points, and required for the leader route).
# Variants (momentum check only; everything else unchanged):
#   M6       6-1 month return beats SPY's
#   M12OR6   12-1 OR 6-1 month return beats SPY's (score points and leader route)
#   M12OR6P  12-1 OR 6-1 for the score points only; leader route keeps 12-1
# Each also run at a 50% threshold for information (suffix _50). Adoption is judged at the 65% default:
# replace CUR only if on ALL THREE universes Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max DD no more than 3 pts worse.
import os,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
from sysim import spy
from qtest import stats,START
from qtest2 import universe2,trades
SP=spy.close
BASE=dict(trail=10.0,tbuf=0.02,tdays=2,wait=20,starter=0.5,thr=0.65,lcore=0.5,mom='m12',lead='same')
V={'CUR':{},'M6':dict(mom='m6'),'M12OR6':dict(mom='or'),'M12OR6P':dict(mom='or',lead='m12')}
V.update({k+'_50':dict(v,thr=0.50) for k,v in list(V.items())})
def moms(D):
    idx=pd.DatetimeIndex(D['idx']); c=pd.Series(D['c'],idx); s=SP.reindex(idx).ffill()
    r=lambda x,L:(x.shift(21)/x.shift(L)-1)
    m12=(r(c,252)>r(s,252)).values; m6=(r(c,126)>r(s,126)).values
    return dict(m12=m12,m6=m6,**{'or':m12|m6})
def runq(D,P):
    c=D['c'];n=len(c);sc0=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float)
    M=moms(D); m=M[P['mom']]; base=M['m12']; ml=M['m12'] if P['lead']=='m12' else m
    with np.errstate(invalid='ignore'):
        sc=sc0+2*(m.astype(int)-base.astype(int))/(fm+4)
        lead=ml&(c>=0.9*D['hi52'])&(co>=P['lcore'])
        ld=fm<6
        qok=ld|(sc>=P['thr'])|lead
        exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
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
            ntr=sum(len(trades(P[kk],pd.Series(U[kk]['c'],index=U[kk]['idx']).loc[START:])) for kk in keys)
            s=stats(pr); rows.append(dict(variant=k,**s,c1219=stats(pr[:'2019'])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],c2326=stats(pr['2023':])['cagr'],held=(P>0).sum(axis=1).mean(),trades=ntr))
    return pd.DataFrame(rows).round(2),PP
if __name__=='__main__':
    pd.set_option('display.width',250); out={}
    for u in ['U40','U330','U3']:
        U=universe2(u); t,PP=evalu(U); out[u]=t
        print(f'\n== {u}: {len(U)} stocks, {START[:4]}-2026'); print(t.to_string(index=False),flush=True)
        ck=[k for k in U if k.endswith('/CAKE.json')]
        for k in ck:
            c=pd.Series(U[k]['c'],index=U[k]['idx'])
            for v in V: print('   CAKE',v,[(str(a.date()),round(c[a],2),str(b.date()),round(r*100,1)) for a,b,r in trades(PP[v][k],c) if a>=pd.Timestamp('2025-06-01')])
    os.makedirs('r9',exist_ok=True); pickle.dump(out,open('r9/qtest3.pkl','wb'))
    T={u:t.set_index('variant') for u,t in out.items()}; ok=[]
    for v in ['M6','M12OR6','M12OR6P']:
        p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
        print('PASS' if p else 'fail',v); ok+=[v] if p else []
    if ok: print('CHOSEN:',max(ok,key=lambda v:np.mean([T[u].loc[v,'sharpe'] for u in T])))
