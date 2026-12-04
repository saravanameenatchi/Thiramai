# Audit step 2: the current long-term rules under independent accounting.
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port
AU = sys.argv[1]; START = '2012-01-01'
S = eng.Spy(); cal = S.df.index; spr = S.df.adj.pct_change().loc[START:]
pd.set_option('display.width', 220)
liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
rows = []; TR = []
for u in sys.argv[2:]:
    U = pickle.load(open(f'{AU}/{u}.pkl', 'rb'))
    for name, r in (('repo model, close fill', port.pooled(U, cal, START, fill='close')[0]), ('repo model, next open', port.pooled(U, cal, START)[0]),
                    ('repo model, next open, 0.2%', port.pooled(U, cal, START, cost=0.002)[0]),
                    ('price rules only (no quality gate)', port.pooled(U, cal, START, poskey='pos_nq')[0])):
        s = port.stats(r); rows.append(dict(u=u, model=name, **s, h1=port.stats(r[:'2018'])['cagr'], h2=port.stats(r['2019':])['cagr']))
    held = port.pooled(U, cal, START)[1]
    for K in (10, 20):
        R = [port.slots(U, cal, START, K=K, seed=sd, liq=liq) for sd in range(25)]
        st = pd.DataFrame([dict(**port.stats(r), h1=port.stats(r[:'2018'])['cagr'], h2=port.stats(r['2019':])['cagr']) for r, _, _ in R])
        for q, nm in ((0.5, 'median'), (0.1, 'worst 10%'), (0.9, 'best 10%')):
            rows.append(dict(u=u, model=f'{K} slots, random pick, 0.1%/side: {nm}', **st.quantile(q).to_dict()))
        print(u, K, 'slots: signals taken %d, skipped (no free slot) %d' % (R[0][2]['taken'], R[0][2]['skipped']), flush=True)
    for s, D in U.items():
        for T in eng.trades_from(D, D['pos'], D['ev']):
            if T['ein'] >= pd.Timestamp(START): T['u'] = u; TR.append(T)
    print(u, 'names held at once in the repo model: median %d, max %d' % (held.median(), held.max()), flush=True)
s = port.stats(spr); rows.append(dict(u='-', model='SPY buy & hold (dividends in)', **s, h1=port.stats(spr[:'2018'])['cagr'], h2=port.stats(spr['2019':])['cagr']))
print(pd.DataFrame(rows).round(2).to_string(index=False))
T = pd.DataFrame(TR); T.to_pickle(f'{AU}/lti_trades.pkl')
for u, g in list(T.groupby('u')) + [('ALL', T)]:
    w = g.ret[g.ret > 0]; l = g.ret[g.ret <= 0]; lo, hi = port.boot_ci(g.ret.values, g.eout.dt.to_period('M').astype(str).values)
    print('%-5s trades %5d  win %.1f%%  avg %+.2f%% (95%% CI %+.2f..%+.2f)  median %+.2f%%  avg win %+.1f%% avg loss %+.1f%%  profit factor %.2f  median bars %d  worst %.0f%%' % (
        u, len(g), (g.ret > 0).mean() * 100, g.ret.mean() * 100, lo * 100, hi * 100, g.ret.median() * 100, w.mean() * 100, l.mean() * 100, w.sum() / -l.sum(), g.bars.median(), g.ret.min() * 100))
print(T.groupby('why').ret.agg(['count', 'mean', 'median']).round(3))
