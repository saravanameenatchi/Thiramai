# Round 35, item 21: write the audit engine's signals (eng.py, from build.py's AU_DIR/U*.pkl) in the oracle format of
# app/test/parity/compare.mjs, so the app engine (the JavaScript port of the Pine script) can be compared with it.
# Usage (cwd = backtest data folder):
#   python3 parity_eng.py AU_DIR out.json 15          first 15 stocks of U40 and of U330
#   LTI_ADJ=0 node <repo>/app/test/parity/compare.mjs . out.json      (LTI_ADJ=0: split-adjusted prices, as eng.py)
# Result 3 Dec 2026: 673 / 673 BUY / SELL events identical on 30 stocks; quality score identical on every bar.
import sys, os, pickle, json, numpy as np

au, out = sys.argv[1], sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 15
res = {}
for u in ('U40', 'U330'):
    U = pickle.load(open(f'{au}/{u}.pkl', 'rb'))
    for t in sorted(U)[:per]:
        D = U[t]; R = {}
        f = f'sec/f/{t}.pkl'
        if os.path.exists(f):
            for k, L in pickle.load(open(f, 'rb')).items():
                R[k] = [dict(start=a, end=e, val=float(v), filed=fl) for a, e, v, fl, form, fp in L]
        res[t] = dict(events=[[str(D['idx'][i].date()), 'SELL' if k == 'SELL' else 'BUY', 0.0] for i, k, w in D['ev'] if k in ('BUY', 'HALF', 'SELL') and i >= 260],
                      dates=[str(d.date()) for d in D['idx']], score=[None if np.isnan(x) else float(x) for x in D['score']],
                      core=[None if np.isnan(x) else float(x) for x in D['core']], fmax=[], R=R)
json.dump(res, open(out, 'w')); print(len(res), 'stocks written')
