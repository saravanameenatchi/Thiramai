# Round 23b: half-sell split (user request, 29 Nov 2026). Pre-registered BEFORE running.
# Position = 0.5 x FAB10 (month-end exit) + 0.5 x an early-exit overlay of round 23 (overlay half re-buys at the next month-end where FAB10 is on).
#   SPLIT_TR10  overlay TR10 (10% trailing stop on closes)   SPLIT_TR7  overlay TR7   SPLIT_S50  overlay S50   SPLIT_DD2  overlay DDAY2
#   SPLIT_SPYV  overlay SPYV (flat while SPY 21d vol > 35%)
# Same 34 ETFs, period, costs as rounds 14 / 21 / 23. Adoption (both sets, medians): max DD at least 2 pts better than FAB10 (half the
# overlay's weight, so half the 4-pt bar of round 23), Sharpe >= FAB10, CAGR >= FAB10 - 0.5, CAGR >= FAB10 - 0.5 in both halves.
import sys,pandas as pd,r23_dd as r
def positions(c,v):
    P=r.positions_all(c,v);out={'FAB10':P['FAB10']}
    for k,o in [('SPLIT_TR10','TR10'),('SPLIT_TR7','TR7'),('SPLIT_S50','S50'),('SPLIT_DD2','DDAY2'),('SPLIT_SPYV','SPYV')]: out[k]=0.5*P['FAB10']+0.5*P[o]
    out['B&H']=P['B&H'];return out
r.positions_all=r.positions;r.positions=positions
V=['FAB10','SPLIT_TR10','SPLIT_TR7','SPLIT_S50','SPLIT_DD2','SPLIT_SPYV']
if __name__=='__main__':
    pd.set_option('display.width',220);res={}
    for name,d in [('DEV',sys.argv[1]),('FRESH',sys.argv[2])]:
        df=r.run_set(d);res[name]=df
        g=df.groupby('v')[['cagr','dd','sh','h1','h2','inv','tpy','win']].median();print(f'\n== {name}: {df.t.nunique()} ETFs, medians');print(g.reindex(V+['B&H']).round(2))
        if name=='DEV':
            q=df[df.t=='QQQ'].set_index('v');print('\nQQQ');print(q.loc[V+['B&H'],['cagr','dd','sh','win']].round(2))
    for k in V[1:]:
        ok=True;why=[]
        for name,df in res.items():
            g=df.groupby('v')[['cagr','dd','sh','h1','h2']].median();f=g.loc['FAB10'];x=g.loc[k]
            c=[x.dd>=f.dd+2,x.sh>=f.sh,x.cagr>=f.cagr-0.5,x.h1>=f.h1-0.5,x.h2>=f.h2-0.5]
            if not all(c): ok=False;why.append(name+':'+''.join('1' if y else '0' for y in c))
        print('PASS' if ok else 'fail',k,why)
