# T7 (PREREG.md): the current LTI rules (tools/audit/eng.py, price rules only: no SEC score in this round) on S&P 500
# members, 10-position portfolio, next-open fills, 0.10% per side, BUYs only while the stock is an index member.
#   BASE  current rules, random pick when more BUYs than free places (median of 15 seeds)
#   R1    pick the highest composite instead of random
#   R2    BUY / starter / ADD only if the composite is in the top half of members (unknown composite = allowed)
#   R3    SELL when the zone is TOP, or LATE with the composite in the bottom half ("sell zone")
#   R4    extra BUY in BOTTOM / EARLY when the composite is in the top fifth ("buy zone")
# Pass: Sharpe >= BASE, CAGR >= BASE - 0.5 pt, max DD no more than 3 pts worse, in DEV+VAL (2011-21) and in TEST (2022-26).
import sys, os, pickle, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, port
F = pickle.load(open('px.pkl', 'rb')); cal = F['close'].index; Sp = eng.Spy('px/SPY.json')
P = pd.read_pickle('panel2.pkl')
CP = P.comp_pct.unstack('key').reindex(cal).ffill(limit=25)
ZN = P.zone.unstack('key').reindex(cal).ffill(limit=25)
VAR = dict(BASE={}, R2=dict(veto='v_r2'), R3=dict(xsell='s_r3'), R4=dict(xbuy='b_r4', xfree=True))
def one(s):
    df = pd.DataFrame({k: F[k][s] for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}).dropna()
    if len(df) < 300: return None
    D = eng.indicators(df, Sp, None)
    cp = CP[s].reindex(df.index).values.astype(float) if s in CP else np.full(len(df), np.nan)
    zn = ZN[s].reindex(df.index).fillna('NA').values if s in ZN else np.full(len(df), 'NA', dtype=object)
    D['cp'] = cp; D['mem'] = F['mask'][s].reindex(df.index).fillna(False).values
    D['v_r2'] = cp < 0.5
    D['s_r3'] = (zn == 'TOP') | ((zn == 'LATE') & (cp < 0.5))
    D['b_r4'] = np.isin(zn, ['BOTTOM', 'EARLY']) & (cp >= 0.8)
    out = dict(idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], cp=cp, mem=D['mem'])
    for v, opt in VAR.items():
        p = dict(eng.DEF); p.update(opt); out['ev_' + v] = eng.lti(D, p)[1]
    return s, out
if __name__ == '__main__':
    with Pool(4) as pool: R = [x for x in pool.map(one, list(F['close'].columns), chunksize=8) if x]
    U = dict(R); print(len(U), 'stocks', flush=True)
    liq = lambda D, i: bool(D['mem'][i]) and D['c'][i] >= 5
    rk = lambda D, i: 0.5 if np.isnan(D['cp'][i]) else D['cp'][i]
    res = {}
    for lo, hi, nm in (('2011-02-01', '2021-12-31', 'DEV+VAL'), ('2022-01-01', None, 'TEST')):
        for v in ('BASE', 'R1', 'R2', 'R3', 'R4'):
            ek = 'ev_' + ('BASE' if v == 'R1' else v); runs = []
            for sd in (range(1) if v == 'R1' else range(15)):
                r, log, _ = port.slots(U, cal, lo, K=10, cost=0.001, evkey=ek, seed=sd, rank=rk if v == 'R1' else None, liq=liq, end=hi)
                a = port.stats(r); a['trades'] = len(log); a['win'] = (log.ret > 0).mean() * 100 if len(log) else np.nan; runs.append(a)
            m = pd.DataFrame(runs).median(); res[(nm, v)] = m
            print(f"{nm:8s} {v:5s} CAGR {m.cagr:5.1f}%  maxDD {m.dd:6.1f}%  Sharpe {m.sharpe:.2f}  trades {m.trades:.0f}  win {m.win:.0f}%", flush=True)
    print('\nPass rule vs BASE (Sharpe >= base, CAGR >= base - 0.5, DD no more than 3 pts worse) in both periods:')
    for v in ('R1', 'R2', 'R3', 'R4'):
        ok = []
        for nm in ('DEV+VAL', 'TEST'):
            b = res[(nm, 'BASE')]; x = res[(nm, v)]
            ok.append(x.sharpe >= b.sharpe and x.cagr >= b.cagr - 0.5 and x.dd >= b.dd - 3)
        print(v, 'DEV+VAL', 'pass' if ok[0] else 'FAIL', '| TEST', 'pass' if ok[1] else 'FAIL', '=>', 'PASS' if all(ok) else 'not adopted')
    spy = eng.load('px/SPY.json').adj.pct_change()
    for lo, hi in (('2011-02-01', '2021-12-31'), ('2022-01-01', None)):
        a = port.stats(spy.loc[lo:hi]); print(f"SPY {lo[:4]}-{(hi or '2026')[:4]} CAGR {a['cagr']:.1f}%  maxDD {a['dd']:.1f}%  Sharpe {a['sharpe']:.2f}")
