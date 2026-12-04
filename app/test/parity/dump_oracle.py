"""Dump what the repo's Python replica (tools/backtest, rounds 10-16 'A+G' defaults) says for some tickers, so the
JavaScript engine can be compared with it (compare.mjs).

Usage:  python3 dump_oracle.py <work_dir> <out.json> [TICKER ...]
<work_dir> = folder made by `bash tools/backtest/fetch_all.sh <work_dir>` (prices, splits, SEC data unpacked).
Writes per ticker: replica events (BUY / SELL), quality-score arrays, raw SEC annual facts.
"""
import sys, os, json, pickle, glob
work, out = sys.argv[1], sys.argv[2]
want = sys.argv[3:]
os.chdir(work); sys.path.insert(0, work)
import numpy as np, pandas as pd
import sysim, qscore, r12
from r10 import BASE

def find(t):
    for pat in (f'data/{t}.json', f'sectors/*/{t}.json', f'r3/*/{t}.json', f'r4/*/{t}.json'):
        g = glob.glob(pat)
        if g: return g[0]

res = {}
for t in want:
    p = find(t)
    if not p: print('missing', t); continue
    b = sysim.load(p)
    D = sysim.prep(b); Q = qscore.score_arrays(t, b); D['idx'] = b.index
    D.update(score_nd=Q['score'], core_nd=Q['core'], fmax_nd=Q['fmax'], momOk=Q['momOk'], hi52=Q['hi52'])
    r12.add_extra({t: D})
    _, ev = r12.runq(D, dict(BASE, me=True, ftd=True), log=True)
    R = {}
    f = f'sec/f/{t}.pkl'
    if os.path.exists(f):
        for k, L in pickle.load(open(f, 'rb')).items():
            R[k] = [dict(start=a, end=e, val=float(v), filed=fl) for a, e, v, fl, form, fp in L]
    res[t] = dict(
        events=[[str(e[0].date()), e[1], float(e[2])] for e in ev],
        dates=[str(d.date()) for d in b.index],
        score=[None if np.isnan(x) else float(x) for x in Q['score']],
        core=[None if np.isnan(x) else float(x) for x in Q['core']],
        fmax=[float(x) for x in np.asarray(Q['fmax'], float)],
        R=R,
    )
    print(t, len(ev), 'events', flush=True)
json.dump(res, open(out, 'w'))
