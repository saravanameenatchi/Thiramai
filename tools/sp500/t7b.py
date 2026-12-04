# T7b (amendment A3, written after T7, labelled post-hoc): is R2 still useful when the indicator's quality gate is ON?
#   QG     current rules WITH the SEC-based quality score (tools/backtest/qscore.py, annual 10-K data), random pick
#   QG+R2  the same plus the R2 composite filter
# Also: share of the 15 seeds in which the variant beats its base on CAGR and on max DD, and two sub-periods.
import sys, os, pickle, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, port
from t7 import F, cal, Sp, CP
def one(s):
    df = pd.DataFrame({k: F[k][s] for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}).dropna()
    if len(df) < 300: return None
    out = {}
    for tag, fund in (('P', None), ('Q', eng.fund_arrays(s, df))):
        D = eng.indicators(df, Sp, fund)
        cp = CP[s].reindex(df.index).values.astype(float) if s in CP else np.full(len(df), np.nan)
        D['v_r2'] = cp < 0.5
        out['ev_' + tag] = eng.lti(D, eng.DEF)[1]; p = dict(eng.DEF); p['veto'] = 'v_r2'; out['ev_' + tag + 'R2'] = eng.lti(D, p)[1]
    out.update(idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], mem=F['mask'][s].reindex(df.index).fillna(False).values)
    return s, out
if __name__ == '__main__':
    with Pool(4) as pool: U = dict(x for x in pool.map(one, list(F['close'].columns), chunksize=8) if x)
    liq = lambda D, i: bool(D['mem'][i]) and D['c'][i] >= 5
    for lo, hi, nm in (('2011-02-01', '2016-12-31', '2011-16'), ('2017-01-01', '2021-12-31', '2017-21'), ('2011-02-01', '2021-12-31', 'DEV+VAL'), ('2022-01-01', None, 'TEST')):
        R = {}
        for v in ('P', 'PR2', 'Q', 'QR2'):
            R[v] = pd.DataFrame([dict(port.stats(port.slots(U, cal, lo, K=10, cost=0.001, evkey='ev_' + v, seed=sd, liq=liq, end=hi)[0])) for sd in range(15)])
        for b, v, lab in (('P', 'PR2', 'price rules     '), ('Q', 'QR2', 'with quality gate')):
            m0 = R[b].median(); m1 = R[v].median()
            print(f"{nm:8s} {lab}  base {m0.cagr:5.1f}% / {m0.dd:6.1f}% / {m0.sharpe:.2f}   +R2 {m1.cagr:5.1f}% / {m1.dd:6.1f}% / {m1.sharpe:.2f}   "
                  f"seeds better: CAGR {(R[v].cagr > R[b].cagr).mean() * 100:.0f}%  DD {(R[v].dd > R[b].dd).mean() * 100:.0f}%  Sharpe {(R[v].sharpe > R[b].sharpe).mean() * 100:.0f}%", flush=True)
