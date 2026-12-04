# Round 17: adding to winners ("pyramiding") and trimming on weakness. Pre-registered 29 Nov 2026, BEFORE running on any universe.
# Question (user, after the MU chart: BUY 181.60, full position, no ADD all the way to ~1000): can we add during a rally and
# cut back sooner when momentum turns, without giving up the risk control? The user is a swing trader on top of long-term
# holdings in quality stocks (TSM, GOOG, AVGO ...), so the result is also reported for those names and as lot-level
# statistics (every extra lot: win rate, average and worst return, holding days).
# Baseline CUR = the published defaults as in rounds 12-16 (month-end trend exit + follow-through-day regime, 10xATR trail,
# 65% gate, Wyckoff veto, BUY 1/2 -> ADD tops it up to 1.0). Position size in "units": a normal BUY is 1.0 unit.
# New, optional rules (everything else unchanged). An extra lot is 1.0 unit and needs ALL of these common conditions:
#   in position with >= 1.0 unit and below the cap, market regime ON, no Wyckoff Distribution/Markdown, quality gate passes,
#   close > SMA 50, the position is in profit (close >= 1.05 x average cost: never average down), >= 20 bars since the last
#   extra lot, and the stop is within 25% of the close (risk of the whole position stays bounded).
#   A  pullback add : the original pullback trigger (RSI(2)<=10 or RSI(4)<25 or 7-bar low, weak close, no gap) fires.
#   B  breakout add : close above the highest close of the prior 252 bars (new 52-week closing high) and close <= 1.25 x SMA 50
#                     (not chasing an extended move).
#   AB both triggers. Caps: 2 = base + 1 extra lot, 3 = base + 2 extra lots.
# Trims (applied only when the position is larger than 1.0 unit unless noted):
#   T   cut back to 1.0 unit when the Wyckoff phase turns to Distribution/Markdown OR 2 closes in a row below the SMA 50.
#   S   also cut the BASE position to 0.5 when Distribution/Markdown AND close < SMA 50 (the existing ADD rule buys the
#       missing half back on the next pullback trigger in a healthy phase). Original SELL rules are untouched.
# Variants: CUR, A2, A3, B2, B3, AB2, AB3, A2T, B2T, AB2T, AB3T, S_only, AB2TS, AB3TS.
# Portfolio: as rounds 10-16 (equal weight among held names, min 10 slots, 0.07% cost per unit traded) with one change needed
# for sizes above 1.0: the denominator is max(10, number held, total units held), so the portfolio can never be more than
# 100% invested (no leverage). CUR is unaffected by this.
# Universes: U40, U330, U3, U4 (fresh), 2012-01-01 .. 27 Nov 2026.
# Adoption rule (same as rounds 10-16): a variant is adopted only if on ALL FOUR Sharpe >= CUR's, CAGR >= CUR's - 0.5 pt,
# max DD no more than 3 pts worse; on U4 also CAGR >= CUR's in at least one of the halves 2012-18 / 2019-26 and no more than
# 0.5 pt below in the other. Passing variants are then combined and the combination must pass the same rule.
# Amendment (29 Nov 2026, after the first run showed adds help on the hand-picked U40 but hurt on U330 / U3 / U4; written BEFORE running it):
#   Q   an extra lot additionally needs a quality leader: core quality >= 75% AND 12-1 momentum above SPY's (momOk). This is the
#       "quality names like TSM / GOOG / AVGO" case. Variants: A2Q, AB2Q, AB3Q, AB2QT (T = the trim above). Same adoption rule.
# Extra (information only): lot statistics, CAGR 2020-22, results for the quality names, and the same table restricted to
# names that were in the top 20% of 12-1 momentum when bought (the "winners" the user wants to add to).
import os,sys,pickle,numpy as np,pandas as pd
from multiprocessing import Pool
import r10,r12
from r10 import BASE,load_u
from qtest import stats,START
CAP=dict(A2=2,A3=3,B2=2,B3=3,AB2=2,AB3=3,A2T=2,B2T=2,AB2T=2,AB3T=3,AB2TS=2,AB3TS=3)
V={'CUR':{},'A2Q':dict(a=True,cap=2,q=True),'AB2Q':dict(a=True,b=True,cap=2,q=True),'AB3Q':dict(a=True,b=True,cap=3,q=True),'AB2QT':dict(a=True,b=True,cap=2,q=True,t=True),
   'A2':dict(a=True,cap=2),'A3':dict(a=True,cap=3),'B2':dict(b=True,cap=2),'B3':dict(b=True,cap=3),
   'AB2':dict(a=True,b=True,cap=2),'AB3':dict(a=True,b=True,cap=3),
   'A2T':dict(a=True,cap=2,t=True),'B2T':dict(b=True,cap=2,t=True),'AB2T':dict(a=True,b=True,cap=2,t=True),'AB3T':dict(a=True,b=True,cap=3,t=True),
   'S_only':dict(s=True),'AB2TS':dict(a=True,b=True,cap=2,t=True,s=True),'AB3TS':dict(a=True,b=True,cap=3,t=True,s=True)}
if os.environ.get('R17_EXTRA'): V.update(eval(os.environ['R17_EXTRA']))
CUSH=1.05; GAP=20; RISK=0.25; EXT=1.25
def add_x(U):
    r12.add_extra(U)
    for D in U.values():
        c=pd.Series(D['c']); D['hc252']=c.shift(1).rolling(252,min_periods=252).max().values
def runq(D,P,log=False):
    c=D['c'];n=len(c);sc=D['score_nd'];co=D['core_nd'];fm=np.asarray(D['fmax_nd'],float);s200=D['s200'];s50=D['s50']
    with np.errstate(invalid='ignore'):
        lead=D['momOk']&(c>=0.9*D['hi52'])&(co>=P['lcore']); ld=fm<6
        qok=ld|(sc>=P['thr'])|lead; exq=np.where(np.isnan(co),sc,co); low=(exq<0.4)&~ld
    trig=D['trig'];block=D['block'];trend=D['trend'];reg=D['regftd'];ME=D['me'];hc=D['hc252']
    cap=P.get('cap',1);state=0;arm=0;stop=hic=np.nan;lastbuy=-99;lastadd=-99;below=0;below50=0;lowc=0
    lots=[];POS=[];ev=[];LOTS=[]   # lots: [units,price,idx,kind]
    def tot(): return sum(l[0] for l in lots)
    def avg(): t=tot(); return sum(l[0]*l[1] for l in lots)/t if t else np.nan
    def reduce(to,i):
        while lots and tot()>to+1e-9:
            l=lots[-1]; cut=min(l[0],tot()-to)
            if l[3]=='X': LOTS.append((l[2],i,l[1],c[i],cut))
            l[0]-=cut
            if l[0]<=1e-9: lots.pop()
    for i in range(260,n):
        below=below+1 if c[i]<s200[i] else 0
        below50=below50+1 if c[i]<s50[i] else 0
        lowc=lowc+1 if low[i] else 0
        okBuy=reg[i] and not block[i] and qok[i]
        entered=False
        if state==2:
            hic=max(hic,c[i]); stop=max(stop,hic-P['trail']*D['atr'][i])
            tx=(c[i]<s200[i]*(1-P['tbuf']) or below>=P['tdays']) and ME[i]
            if c[i]<stop or lowc>=5 or tx:
                reduce(0,i); state=0
                if log: ev.append((D['idx'][i],'SELL',c[i]))
            else:
                pos=tot()
                if P.get('t') and pos>1.0 and (block[i] or below50>=2):
                    reduce(1.0,i)
                    if log: ev.append((D['idx'][i],'TRIM',c[i]))
                elif P.get('s') and pos>=1.0 and block[i] and c[i]<s50[i]:
                    reduce(0.5,i)
                    if log: ev.append((D['idx'][i],'TRIM_HALF',c[i]))
                pos=tot()
                if pos<1 and trig[i] and reg[i] and not block[i] and qok[i] and c[i]>s50[i] and i-lastbuy>=10:
                    lots.append([1.0-pos,c[i],i,'T']);lastbuy=i
                elif pos>=1.0 and pos<cap-1e-9 and (P.get('a') or P.get('b')):
                    common=reg[i] and not block[i] and qok[i] and c[i]>s50[i] and c[i]>=CUSH*avg() and i-lastadd>=GAP and (c[i]-stop)/c[i]<=RISK and (not P.get('q') or (co[i]>=0.75 and D['momOk'][i]))
                    ta=P.get('a') and trig[i]
                    tb=P.get('b') and hc[i]==hc[i] and c[i]>hc[i] and c[i]<=EXT*s50[i]
                    if common and (ta or tb):
                        lots.append([1.0,c[i],i,'X']);lastadd=i;lastbuy=i
                        if log: ev.append((D['idx'][i],'ADD_A' if ta else 'ADD_B',c[i]))
        else:
            if state==1:
                bad=not(c[i]>s200[i] and s50[i]>s200[i] and reg[i] and not block[i]) or not qok[i] or low[i]
                if bad: state=0
                elif trig[i]: lots=[[1.0,c[i],i,'B']];entered=True
                elif i-arm>=P['wait']: lots=[[P['starter'],c[i],i,'B']];entered=True
            elif trend[i] and okBuy and not low[i]: state=1;arm=i
        if entered:
            state=2;hic=c[i];lastbuy=i;lowc=0;lastadd=i
            stop=max(c[i]-P['init']*D['atr'][i],c[i]*(1-P['maxi']))
            if log: ev.append((D['idx'][i],'BUY',c[i]))
        POS.append(tot())
    s=pd.Series(POS,index=D['idx'][260:])
    return (s,ev,LOTS) if log else s
def _pos(a): D,v=a; return runq(D,dict(BASE,**v))
def _log(a): D,v=a; return runq(D,dict(BASE,**v),log=True)
def evalu(U,names,mom=None):
    keys=list(U); rets=pd.DataFrame({k:pd.Series(U[k]['c'],index=U[k]['idx']).pct_change() for k in keys}).loc[START:]
    ew=rets.mean(axis=1); s=stats(ew)
    rows=[dict(variant='EW buy&hold',**s,h1=stats(ew[:'2018'])['cagr'],h2=stats(ew['2019':])['cagr'],inv=100)];PP={};LL={}
    with Pool(4) as pl:
        for k in names:
            R=pl.map(_log,[(U[kk],V[k]) for kk in keys])
            P=pd.DataFrame({kk:r[0] for kk,r in zip(keys,R)}).reindex(rets.index).shift(1).fillna(0)
            den=np.maximum(np.maximum((P>0).sum(axis=1),10),P.sum(axis=1))
            pr=(P*rets.fillna(0)).sum(axis=1)/den-0.0007*(P.diff().abs().sum(axis=1)/den)
            s=stats(pr)
            lots=[(kk,)+l for kk,r in zip(keys,R) for l in r[2] if pd.Timestamp(U[kk]['idx'][l[0]])>=pd.Timestamp(START)]
            lr=np.array([l[4]/l[3]-1 for l in lots]) if lots else np.array([])
            hd=np.array([l[2]-l[1] for l in lots]) if lots else np.array([])
            rows.append(dict(variant=k,**s,h1=stats(pr[:'2018'])['cagr'],h2=stats(pr['2019':])['cagr'],c2022=stats(pr['2020':'2022'])['cagr'],
                inv=(P.sum(axis=1)/den).mean()*100,lots=len(lr),lot_win=100*(lr>0).mean() if len(lr) else np.nan,lot_avg=100*lr.mean() if len(lr) else np.nan,
                lot_med=100*np.median(lr) if len(lr) else np.nan,lot_worst=100*lr.min() if len(lr) else np.nan,lot_days=hd.mean() if len(hd) else np.nan))
            PP[k]=P;LL[k]=R
    return pd.DataFrame(rows),PP,LL
QUALITY=['TSM','GOOGL','GOOG','AVGO','NVDA','MSFT','AAPL','META','AMZN','MU','ASML','LLY','V','COST']
def quality_table(U,PP,names):
    keys=list(U);rows=[]
    for kk in keys:
        t=os.path.basename(kk).replace('.json','')
        if t not in QUALITY: continue
        c=pd.Series(U[kk]['c'],index=U[kk]['idx']).loc[START:];r=c.pct_change()
        for k in names:
            pos=PP[k][kk].reindex(r.index).fillna(0)
            pnl=(pos*r.fillna(0)).cumsum()      # additive P&L in base-position units (1 unit = a full normal BUY)
            rows.append(dict(ticker=t,variant=k,pnl_units=pnl.iloc[-1],maxdd_units=(pnl-pnl.cummax()).min(),max_units=pos.max()))
    return pd.DataFrame(rows)
if __name__=='__main__':
    pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
    us=sys.argv[1:] or ['U40','U330','U3','U4']; names=list(V); out={};QT=[]
    for u in us:
        U=load_u(u); add_x(U); t,PP,LL=evalu(U,names); out[u]=t
        print(f'\n== {u}: {len(U)} stocks'); print(t.round(2).to_string(index=False),flush=True)
        qt=quality_table(U,PP,names)
        if len(qt): QT.append(qt)
    pickle.dump(out,open('r17_out_'+'_'.join(us)+'.pkl','wb'))
    if QT:
        q=pd.concat(QT);print('\n== quality names: P&L in base-position units (1.0 = a full normal position gaining +100%), maxDD in the same units')
        for col in ['pnl_units','maxdd_units']:
            print(col);print(q.pivot_table(index='ticker',columns='variant',values=col)[names].round(2).to_string())
    if len(us)==4:
        T={u:t.set_index('variant') for u,t in out.items()}
        for v in names[1:]:
            p=all(T[u].loc[v,'sharpe']>=T[u].loc['CUR','sharpe'] and T[u].loc[v,'cagr']>=T[u].loc['CUR','cagr']-0.5 and T[u].loc[v,'dd']>=T[u].loc['CUR','dd']-3 for u in T)
            d1=T['U4'].loc[v,'h1']-T['U4'].loc['CUR','h1'];d2=T['U4'].loc[v,'h2']-T['U4'].loc['CUR','h2'];h=max(d1,d2)>=0 and min(d1,d2)>=-0.5
            print('PASS' if p and h else 'fail',v,{u:(round(T[u].loc[v,'cagr']-T[u].loc['CUR','cagr'],2),round(T[u].loc[v,'sharpe']-T[u].loc['CUR','sharpe'],3),round(T[u].loc[v,'dd']-T[u].loc['CUR','dd'],1)) for u in T})
