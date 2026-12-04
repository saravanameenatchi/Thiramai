# T7c (post-hoc, information only): R2 with one leg of the composite at a time, quality gate ON.
import sys, os, pickle, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, port
from t7 import F, cal, Sp, P
LEGS = ['comp', 'leg_value', 'leg_quality', 'leg_trend', 'leg_smart']
PCT = {l: P.groupby(level='date')[l].rank(pct=True).where(P.comp.notna()).unstack('key').reindex(cal).ffill(limit=25) for l in LEGS}
def one(s):
    df = pd.DataFrame({k: F[k][s] for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}).dropna()
    if len(df) < 300: return None
    D = eng.indicators(df, Sp, eng.fund_arrays(s, df)); out = dict(idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], mem=F['mask'][s].reindex(df.index).fillna(False).values)
    out['ev_base'] = eng.lti(D, eng.DEF)[1]
    for l in LEGS:
        x = PCT[l][s].reindex(df.index).values.astype(float) if s in PCT[l] else np.full(len(df), np.nan)
        D['v'] = x < 0.5; p = dict(eng.DEF); p['veto'] = 'v'; out['ev_' + l] = eng.lti(D, p)[1]
    return s, out
if __name__ == '__main__':
    with Pool(4) as pool: U = dict(x for x in pool.map(one, list(F['close'].columns), chunksize=8) if x)
    liq = lambda D, i: bool(D['mem'][i]) and D['c'][i] >= 5
    for lo, hi, nm in (('2011-02-01', '2021-12-31', 'DEV+VAL'), ('2022-01-01', None, 'TEST')):
        for v in ['base'] + LEGS:
            m = pd.DataFrame([port.stats(port.slots(U, cal, lo, K=10, cost=0.001, evkey='ev_' + v, seed=sd, liq=liq, end=hi)[0]) for sd in range(15)]).median()
            print(f"{nm:8s} {v:12s} CAGR {m.cagr:5.1f}%  maxDD {m.dd:6.1f}%  Sharpe {m.sharpe:.2f}", flush=True)
