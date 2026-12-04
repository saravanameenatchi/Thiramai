# Audit step 1: load every instrument with the independent engine, check data integrity, compute indicators + LTI signals.
# Usage (cwd = backtest data folder, so the SEC cache is found):  python3 <repo>/tools/audit/build.py OUT_DIR U40 U330 ...
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
from multiprocessing import Pool
import numpy as np, pandas as pd
import eng
S = None
def one(a):
    u, p = a; global S
    if S is None: S = eng.Spy()
    sym = os.path.basename(p)[:-5]
    try:
        df = eng.load(p)
        if df is None or len(df) < (1000 if u == 'U5' else 800): return None
        if u == 'U5' and df.attrs.get('type') != 'EQUITY': return None
        q = eng.quality_report(df); q.update(sym=sym, u=u)
        fund = None if u == 'U5' else eng.fund_arrays(sym, df)
        D = eng.indicators(df, S, fund); D['sym'] = sym; D['u'] = u; D['hasfund'] = fund is not None
        D['pos'], D['ev'] = eng.lti(D)
        P = dict(eng.DEF, gate=False, sx=False); D2 = eng.indicators(df, S, None, P)   # price rules only
        D['pos_nq'], D['ev_nq'] = eng.lti(D2, P)
        return q, D
    except Exception as e:
        return dict(sym=sym, u=u, err=repr(e)), None
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:]:
        F = eng.files(u)
        with Pool(4) as pl: R = [r for r in pl.map(one, [(u, p) for p in F], chunksize=4) if r]
        Q = pd.DataFrame([r[0] for r in R]); U = {r[1]['sym']: r[1] for r in R if r[1] is not None}
        pickle.dump(U, open(f'{out}/{u}.pkl', 'wb')); Q.to_csv(f'{out}/quality_{u}.csv', index=False)
        print(u, 'files', len(F), 'kept', len(U), 'bars', int(Q.bars.sum()) if 'bars' in Q else 0, 'errors', int(Q.err.notna().sum()) if 'err' in Q else 0, flush=True)
