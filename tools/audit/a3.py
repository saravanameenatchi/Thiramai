# Audit step 3: supporting numbers for the report (benchmarks, RISK OFF to cash in both portfolio models, concentration).
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port
AU = sys.argv[1]; S = eng.Spy(); cal = S.df.index; spr = S.df.adj.pct_change(); pd.set_option('display.width', 250)
liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
def risk_events(D):
    """model events + RISK OFF to cash: SELL 'RISK' at RISK OFF, BUY/HALF 'BACK' at RISK ON, buys during stress wait"""
    risk = D['rv21'] > 0.35; pos = D['pos']; ev = []; base = {i: (k, w) for i, k, w in D['ev']}
    for i in range(1, D['n']):
        b = base.get(i)
        if b and (b[0] == 'SELL' or not risk[i]): ev.append((i, b[0], b[1]))
        if risk[i] and not risk[i - 1] and pos[i] > 0 and not (b and b[0] in ('BUY', 'HALF')): ev.append((i, 'SELL', 'RISK'))
        if not risk[i] and risk[i - 1] and pos[i] > 0 and not (b and b[0] in ('BUY', 'HALF')): ev.append((i, 'BUY' if pos[i] >= 1 else 'HALF', 'BACK'))
    return ev
rows = []; yrs = {}
for u in sys.argv[2:] or ['U40', 'U330', 'U3', 'U4', 'U5']:
    U = pickle.load(open(f'{AU}/{u}.pkl', 'rb'))
    if u == 'U5':
        P = dict(eng.DEF, gate=False, sx=False, liqmin=5e6)
        for D in U.values(): D['pos'], D['ev'] = eng.lti(D, P)
    for D in U.values():
        D['pos_x1'] = np.where(D['rv21'] > 0.35, 0.0, D['pos']); D['ev_x1'] = risk_events(D)
    O, C, _ = port.frames(U, cal)
    r = C.pct_change(fill_method=None)
    if u == 'U5':          # buy & hold benchmark of liquid names only (liquidity known the day before)
        L = pd.DataFrame({s: pd.Series((D['c'] >= 5) & (D['va'] * D['c'] >= 5e6), index=D['idx']) for s, D in U.items()}).reindex(cal).fillna(False).shift(1, fill_value=False)
        r = r.where(L)
    bh = r.mean(axis=1)
    for st in ('2008-01-01', '2012-01-01', '2019-01-01'):
        a = port.pooled(U, cal, st)[0]; b = port.pooled(U, cal, st, poskey='pos_x1')[0]
        s0 = [port.slots(U, cal, st, K=10, seed=sd, liq=liq)[0] for sd in range(15)]
        s1 = [port.slots(U, cal, st, K=10, seed=sd, liq=liq, evkey='ev_x1')[0] for sd in range(15)]
        med = lambda R: pd.DataFrame([port.stats(x) for x in R]).median().to_dict()
        for nm, x in (('all signals, equal weight (repo model)', port.stats(a)), ('  + RISK OFF to cash', port.stats(b)), ('10 positions, random pick', med(s0)),
                      ('  + RISK OFF to cash', med(s1)), ('buy & hold every stock in the set', port.stats(bh.loc[st:])), ('SPY buy & hold', port.stats(spr.loc[st:]))):
            rows.append(dict(u=u, start=st[:4], model=nm, **x))
        if st.startswith('2012'):
            y = pd.DataFrame([(1 + x).groupby(x.index.year).prod() - 1 for x in s1]).median() * 100
            yrs[u] = y
    print(u, 'done', flush=True)
yrs['SPY'] = ((1 + spr.loc['2012':]).groupby(spr.loc['2012':].index.year).prod() - 1) * 100
print(pd.DataFrame(rows).round(2).to_string(index=False))
print('\nyear by year, 10 positions + RISK OFF to cash (median of 15 random picks), %'); print(pd.DataFrame(yrs).round(1).to_string())
T = pd.read_pickle(f'{AU}/lti_trades.pkl'); g = T.ret.sort_values(ascending=False); tot = g.sum()
print('\nprofit concentration (7,463 long-term round trips 2012-2026): top 5%% of trades = %.0f%% of the summed return, top 10%% = %.0f%%; without the top 10%% the average trade is %+.2f%%' % (
    g.iloc[:len(g) // 20].sum() / tot * 100, g.iloc[:len(g) // 10].sum() / tot * 100, g.iloc[len(g) // 10:].mean() * 100))
x = (T.ret > 0).astype(int).values; print('longest losing streak per stock (median / max): ', end='')
ls = T.sort_values('ein').groupby('sym').ret.apply(lambda s: max((len(list(v)) for k, v in __import__('itertools').groupby(s <= 0) if k), default=0)); print(ls.median(), ls.max())
days = S.t.rv21.loc['2008':] > 0.35; print('RISK OFF days since 2008: %.1f%% ; episodes: %d' % (days.mean() * 100, (days & ~days.shift(1, fill_value=False)).sum()))
print((days & ~days.shift(1, fill_value=False))[lambda s: s].index.strftime('%Y-%m-%d').tolist())
