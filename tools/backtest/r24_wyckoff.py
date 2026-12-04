# Round 24: red-team review of the Wyckoff phase engine. Pre-registered 29 Nov 2026, BEFORE running on any universe.
# Question (user): is the Wyckoff logic sound? If not, change it, but only with backtest proof on 500+ stocks.
# Baseline CUR = adopted rules (round 12 A_ME + G_FTD: month-end trend exit, follow-through-day regime), quality gate 65%
# (SEC point-in-time score), Wyckoff veto as in the Pine file. Every variant changes ONLY the Wyckoff block array
# (which bars forbid SETUP / BUY / ADD); entries, exits, stops, regime and gate are untouched.
#
# BATCH A (red-team ablations: does each part of the engine earn its place?)
#   W_OFF    no Wyckoff veto at all
#   W_MKDN   veto only in Markdown (Distribution allowed)
#   W_DIST   veto only in Distribution (Markdown allowed)
#   W_NOSMA  Markup -> Distribution only by the volume rule (close < SMA50, 20-bar down-vol > 1.3x up-vol, 52w high in last
#            120 bars); the plain "close < SMA200" path is removed (the trend template already covers it)
#   W_NOVOL  Markup -> Distribution only by close < SMA200 (volume rule removed)
# BATCH B (expert proposals) is appended below its own dated header BEFORE it is run.
#
# Universes U40, U330, U3, U4 (about 1,100 stocks), 2012-01-01 .. 27 Nov 2026, portfolio and 0.07% cost as rounds 10-23.
# Adoption rule (as rounds 10-23): on ALL FOUR universes Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt, max DD no more than 3 pts
# worse; and on U4 one half (2012-18 / 2019-26) >= CUR's and the other no more than 0.5 pt below.
# A "simplify" variant (W_OFF, W_MKDN, W_DIST, W_NOSMA, W_NOVOL) is adopted on the same rule: if removing a part does not
# hurt, the part is noise and goes (fewer rules = less overfitting).
# Information only: trades, win rate, profit factor, % of stocks whose own CAGR is >= CUR's ("breadth"), CAGR 2020-22.
import os,sys,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import r12
from r12 import add_extra,runq,BASE
from r10 import load_u,tstats
from qtest import stats,START
from sysim import load

def wyck(b,f):
    """Wyckoff phase engine with switches f (dict). Defaults = the Pine indicator."""
    c=b.close;h=b.high;l=b.low;v=b.volume
    s200=c.rolling(200).mean();s50=c.rolling(50).mean();hi52=h.rolling(252).max();lo52=l.rolling(252).min()
    va=v.rolling(50).mean();L=f.get('len',40);rh=h.rolling(L).max().shift(1);rl=l.rolling(L).min().shift(1)
    up=(v*(c>c.shift())).rolling(20).sum();dn=(v*(c<c.shift())).rolling(20).sum()
    s200u=s200>s200.shift(20);wu=(c>s200)&(s50>s200)&s200u;wd=(c<s200)&(s50<s200)&~s200u
    X=f.get('extra',lambda b,c,h,l,v:{})(b,c,h,l,v)
    A=lambda s:np.asarray(s,dtype=float) if not isinstance(s,np.ndarray) else s
    C_,S2,S5,VA,V_,RH,RL,UP,DN,WU,WD,H5,L5=[A(x) for x in (c,s200,s50,va,v,rh,rl,up,dn,wu,wd,hi52,lo52)]
    newhi=(h>=hi52).values;last=-9999;wy=0;W=np.zeros(len(b),int);FZ=(np.nan,np.nan)
    for i in range(len(b)):
        if newhi[i]: last=i
        if np.isnan(S2[i]): continue
        C=C_[i];big=V_[i]>VA[i]*1.5;near=i-last<=120
        smaP=C<S2[i] and f.get('sma',True)
        volP=(C<S5[i] and DN[i]>UP[i]*1.3 and near) and f.get('vol',True)
        if 'dist_in' in f: smaP,volP=f['dist_in'](i,X,locals()),False
        if wy==0: wy=2 if WU[i] else 4 if WD[i] else (3 if C>(H5[i]+L5[i])/2 else 1)
        elif wy==1:
            if (C>RH[i] and big and C>S2[i]) or WU[i]: wy=2
            elif WD[i] and C<RL[i]: wy=4
        elif wy==2:
            if WD[i]: wy=4
            elif smaP or volP: wy=3
        elif wy==3:
            ice=FZ[0] if f.get('frozen') else RL[i]; creek=FZ[1] if f.get('frozen') else RH[i]
            if (C<ice and big and (C<S2[i] or not f.get('sow200'))) or WD[i]: wy=4
            elif WU[i] and C>creek and (big or not f.get('frozen')): wy=2
        elif wy==4:
            if not WD[i] and C>S5[i] and (C>RH[i] or not f.get('mdx')): wy=2 if (f.get('fix1') and WU[i]) else 1
        if wy==3 and W[i-1]!=3: FZ=(RL[i],RH[i])
        W[i]=wy
    out=np.isin(W,f.get('blk',[3,4]))
    if f.get('xb'): out=out|xblock(b,f['xb'])
    if f.get('nosup'):   # returned as (block, trigger veto); the trigger veto does not cancel a SETUP
        sup=((v>1.5*va)&(c<c.shift())).values; return np.stack([out,sup])
    return out

WV={'CUR':{},'W_OFF':dict(blk=[]),'W_MKDN':dict(blk=[4]),'W_DIST':dict(blk=[3]),'W_NOSMA':dict(sma=False),'W_NOVOL':dict(vol=False)}
# ---- BATCH B: pre-registered 29 Nov 2026 from the Wyckoff-expert agent's proposals, written BEFORE batch A results were seen.
#   WY_MDEXIT   Markdown -> Accumulation also needs close > the prior 40-bar high (same proof Distribution needs to end)
#   WY_FROZEN   on entering Distribution freeze ice = 40-bar low and creek = 40-bar high (prior bars). SOW = close < ice on 1.5x
#               volume; Distribution -> Markup = uptrend and close > creek on 1.5x volume (volume-confirmed jump of the creek)
#   WY_CHURN    extra block: a bar with high >= prior 52w high, volume >= 2x avg and IBS < 0.33 (upthrust / churning) blocks buys
#               until a close above that bar's high, at most 20 bars
#   WY_UDV50    extra block while close >= 0.90 x 52w high and 50-bar up-volume < down-volume
#   WY_NOSUPPLY a BUY / ADD pullback trigger does not fire on a bar with volume > 1.5x avg and a down close (it may fire on a later
#               bar). Does not cancel the SETUP.
# Same adoption rule as batch A. WY_NOS200 (expert variant 1) is identical to W_NOSMA and is not run twice.
WV.update({'WY_MDEXIT':dict(mdx=True),'WY_FROZEN':dict(frozen=True),'WY_CHURN':dict(xb='churn'),'WY_UDV50':dict(xb='udv50'),'WY_NOSUPPLY':dict(nosup=True)})
# ---- BATCH C: pre-registered 29 Nov 2026 from the code-audit agent, after batch A/B results (they do not touch these rules).
#   W_FIX1   bug fix: when Markdown ends on a bar that already meets the uptrend (wyUp), go straight to Markup instead of
#            spending one bar in Accumulation (22% of Markdown exits). Adopted as a CODE FIX if on all four universes
#            |CAGR change| <= 0.2 pt, Sharpe >= CUR - 0.01 and max DD no more than 1 pt worse (it is not required to improve).
#   W_SOW200 Distribution -> Markdown by Sign of Weakness also needs close < SMA200 (30% of SOWs fire above a rising SMA200).
#            Standard adoption rule.
WV.update({'W_FIX1':dict(fix1=True),'W_SOW200':dict(sow200=True)})
def xblock(b,kind):
    c=b.close;h=b.high;l=b.low;v=b.volume;va=v.rolling(50).mean();hi52=h.rolling(252).max()
    if kind=='udv50':
        up=(v*(c>c.shift())).rolling(50).sum();dn=(v*(c<c.shift())).rolling(50).sum()
        return ((c>=0.9*hi52)&(up<dn)).values
    ibs=((c-l)/(h-l)).fillna(0.5);ev=((h>=hi52.shift(1))&(v>=2*va)&(ibs<0.33)).values
    H=h.values;C=c.values;out=np.zeros(len(b),bool);lvl=np.nan;k=-99
    for i in range(len(b)):
        if ev[i]: lvl=H[i];k=i
        if i-k<=20 and not (C[i]>lvl): out[i]=True
        if ev[i]: out[i]=True
    return out

def _blocks(a):
    p,names=a; b=load(p); return p,{k:wyck(b,WV[k]) for k in names}
def _pos(a):
    D,blk=a
    if blk.ndim==2: return runq(dict(D,block=blk[0],trig=D['trig']&~blk[1]),dict(BASE,me=True,ftd=True))
    return runq(dict(D,block=blk),dict(BASE,me=True,ftd=True))
def per_stock(P,rets):
    r=(P*rets.fillna(0)); return (1+r).prod()
def evalu(U,names,tag):
    keys=list(U);f=f'r24_blk_{tag}.pkl'
    B=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
    need=[k for k in names if not all(k in B.get(p,{}) for p in keys)]
    if need:
        with Pool(4) as pl:
            for p,d in pl.map(_blocks,[(p,need) for p in keys]): B.setdefault(p,{}).update(d)
        pickle.dump(B,open(f,'wb'))
    rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    rows=[];PS={}
    with Pool(4) as pl:
        for k in names:
            S=pl.map(_pos,[(U[p],B[p][k]) for p in keys])
            P=pd.DataFrame(dict(zip(keys,S))).reindex(rets.index).shift(1).fillna(0)
            n=(P>0).sum(axis=1).clip(lower=10)
            pr=(P*rets.fillna(0)).sum(axis=1)/n-0.0007*(P.diff().abs().sum(axis=1)/n)
            PS[k]=per_stock(P,rets)
            rows.append(dict(variant=k,**stats(pr),h1=stats(pr[:'2018'])['cagr'],h2=stats(pr['2019':])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],
                             inv=(P.sum(axis=1)/n).mean()*100,blk=100*np.mean([np.atleast_2d(B[p][k])[0][-3700:].mean() for p in keys]),
                             breadth=100*np.mean(PS[k]>=PS['CUR']-1e-9) if 'CUR' in PS else np.nan,**tstats(P,U,keys)))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',250);pd.set_option('display.max_columns',30)
    names=os.environ.get('R24',','.join(WV)).split(',')
    if names[0]!='CUR': names=['CUR']+names
    us=sys.argv[1:] or ['U40','U330','U3','U4'];out={}
    for u in us:
        U=load_u(u);add_extra(U);t=evalu(U,names,u);out[u]=t
        print(f'\n== {u}: {len(U)} stocks');print(t.round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r24_out_'+'_'.join(names[1:3])+'.pkl','wb'))
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
            print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
