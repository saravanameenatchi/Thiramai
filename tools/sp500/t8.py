# T8 (round 32, PREREG.md): does the R2 research-score filter help on stocks that are NOT S&P 500 members?
# Universe: u5/u5_cik.csv (U5 candidates minus every company ever in the S&P 500). Score: score_any.py (u5/scores.pkl).
#   BASE  current LTI price rules, 10 positions, random pick (median of 15 seeds), next-open fills, 0.10% per side
#   R2    BUY / BUY 1/2 / ADD only when the score is >= 0.5 (no score = allowed)
# A BUY needs close >= $5 and 50-day average dollar volume >= $5M. Pass: Sharpe >= BASE, CAGR >= BASE - 0.5, max DD no
# more than 3 pts worse, in 2011-02..2021-12 and 2022-01..today. Secondary (information only): the same with the SEC
# quality gate on (QG, QG+R2), share of BUYs with no score, 12-month IC of the score.
import sys, os, pickle, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, port, qscore
from scipy.stats import spearmanr
Sp = eng.Spy('px/SPY.json'); cal = eng.load('px/SPY.json').index
SC = pickle.load(open('u5/scores.pkl', 'rb')); L = pd.read_csv('u5/u5_cik.csv')
def fund(t, c, df):
    p = f'facts/{c}.pkl'
    if not os.path.exists(p): return None
    R = {k: [tuple(x) + ('',) for x in v] for k, v in pickle.load(open(p, 'rb')).items()}
    try: d = qscore.fy_table(R, t)
    except Exception: return None
    return tuple(np.asarray(x, float) for x in qscore.daily(d, pd.DataFrame({'close': df.close}), df.close))
def one(tc):
    t, c = tc; p = f'u5px/{t}.json'
    if not os.path.exists(p): return None
    df = eng.load(p)
    if df is None or len(df) < 300 or df.attrs.get('type') not in (None, 'EQUITY'): return None
    df = df[df.index >= cal[0]]
    if len(df) < 300: return None
    cp = SC[t].comp_pct.reindex(cal).ffill(limit=25).reindex(df.index).values.astype(float) if t in SC else np.full(len(df), np.nan)
    out = {}
    for tag, fd in (('B', None), ('Q', fund(t, c, df))):
        D = eng.indicators(df, Sp, fd); D['v'] = cp < 0.5
        out['ev_' + tag] = eng.lti(D, eng.DEF)[1]; q = dict(eng.DEF); q['veto'] = 'v'; out['ev_' + tag + 'R2'] = eng.lti(D, q)[1]
    dv = (df.close * df.volume).rolling(50).mean().values
    out.update(idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], cp=cp, dv=dv)
    return t, out
if __name__ == '__main__':
    with Pool(4) as pool: U = dict(x for x in pool.map(one, list(zip(L.ticker, L.cik)), chunksize=8) if x)
    print(len(U), 'stocks with >= 300 bars;', sum(t in SC for t in U), 'with a score series', flush=True)
    liq = lambda D, i: D['c'][i] >= 5 and D['dv'][i] >= 5e6
    res = {}
    for lo, hi, nm in (('2011-02-01', '2021-12-31', 'DEV+VAL'), ('2022-01-01', None, 'TEST')):
        for v in ('B', 'BR2', 'Q', 'QR2'):
            runs = []
            for sd in range(15):
                r, log, _ = port.slots(U, cal, lo, K=10, cost=0.001, evkey='ev_' + v, seed=sd, liq=liq, end=hi)
                a = port.stats(r); a['trades'] = len(log); a['win'] = (log.ret > 0).mean() * 100 if len(log) else np.nan; runs.append(a)
            m = pd.DataFrame(runs).median(); res[(nm, v)] = m
            print(f"{nm:8s} {v:4s} CAGR {m.cagr:5.1f}%  maxDD {m.dd:6.1f}%  Sharpe {m.sharpe:.2f}  trades {m.trades:.0f}  win {m.win:.0f}%", flush=True)
    print('\nPass rule (primary: BR2 vs B; information: QR2 vs Q) in both periods:')
    for b, v in (('B', 'BR2'), ('Q', 'QR2')):
        ok = [res[(nm, v)].sharpe >= res[(nm, b)].sharpe and res[(nm, v)].cagr >= res[(nm, b)].cagr - 0.5 and res[(nm, v)].dd >= res[(nm, b)].dd - 3 for nm in ('DEV+VAL', 'TEST')]
        print(v, 'vs', b, 'DEV+VAL', 'pass' if ok[0] else 'FAIL', '| TEST', 'pass' if ok[1] else 'FAIL', '=>', 'PASS' if all(ok) else 'not adopted')
    # BUY signals with / without a score (BASE events, liquid, 2011+)
    nb = ns = 0
    for D in U.values():
        for i, k, _ in D['ev_B']:
            if k in ('BUY', 'HALF', 'ADD') and D['idx'][i] >= pd.Timestamp('2011-02-01') and liq(D, i): nb += 1; ns += np.isnan(D['cp'][i])
    print(f'\nBUY / BUY 1/2 / ADD signals 2011+: {nb}, with no score {ns} ({ns / max(nb, 1) * 100:.0f}%)')
    # 12-month IC of the score among the universe each month (information)
    rows = []
    for t, x in SC.items():
        df = eng.load(f'u5px/{t}.json')
        if df is None: continue
        a = df.adj.reindex(cal).ffill(); f12 = a.shift(-253) / a.shift(-1) - 1
        y = x.join(f12.rename('f12'), how='left'); y['key'] = t; rows.append(y[['comp_pct', 'f12', 'key']])
    Y = pd.concat(rows).dropna(); Y = Y[Y.index >= '2011-01-01']
    for nm, lo, hi in (('DEV+VAL', '2011-01-01', '2020-12-31'), ('TEST', '2021-12-31', '2026-12-31')):
        Z = Y[(Y.index >= lo) & (Y.index <= hi)]
        ic = Z.groupby(level=0).apply(lambda g: spearmanr(g.comp_pct, g.f12)[0] if len(g) > 20 else np.nan).dropna()
        top = Z.groupby(level=0).apply(lambda g: g.f12[g.comp_pct >= 0.5].mean() - g.f12[g.comp_pct < 0.5].mean()).dropna()
        print(f'{nm}: 12-month IC {ic.mean():.3f} (t {ic.mean() / ic.std() * np.sqrt(len(ic) / 12):.1f}), top half minus bottom half {top.mean() * 100:.1f} pts, months {len(ic)}, stock-months {len(Z)}')
