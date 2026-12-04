# Round 32: fixtures for the app parity test (app/test/score32.parity.mjs): the inputs of score_any.py for a few stocks
# and its month-end output. Usage (work folder): python3 parity_fixtures.py <out_dir> TICKER[:CIK:pxdir] ...
import os, sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, score_any as SA
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
D = pickle.load(open('dist.pkl', 'rb')); spy = eng.load('px/SPY.json'); cal = spy.index
sic = json.load(open('sic.json')); A = SA.clean_ins(pd.read_pickle('insider_all.pkl'))
F = pickle.load(open('px.pkl', 'rb'))['cik']
nz = lambda v: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else v
for arg in sys.argv[2:]:
    t, cik, d = (arg.split(':') + [None, None])[:3]
    cik = int(cik or F[t]); path = f'{d or "px"}/{t}.json'
    df = SA.on_cal(eng.load(path), cal); R = pickle.load(open(f'facts/{cik}.pkl', 'rb')) if os.path.exists(f'facts/{cik}.pkl') else {}
    T = A[A.cik == cik]; sec = SA.sector_of(sic.get(str(cik), ('',))[0])
    M = SA.raw_monthly(df, spy, R, SA.splits_of(path), T, sec); M = M[M.index < SA.month_ends(cal)[-1]]
    S = SA.score(M, D); raw = eng.load(path)
    j = dict(ticker=t, sic=sic.get(str(cik), ('',))[0],
             bars=dict(date=[str(x.date()) for x in raw.index], h=raw.high.tolist(), l=raw.low.tolist(), c=raw.close.tolist(), v=raw.volume.tolist(), adj=raw.adj.tolist()),
             spy=dict(date=[str(x.date()) for x in spy.index], adj=spy.adj.tolist()),
             facts={k: [[a, b, c, f] for a, b, c, f, *_ in v if str(_[0] if _ else '')[:4] in ('10-K', '10-Q', '20-F', '40-F')] for k, v in R.items() if k != 'DeiShares'},
             splits=[dict(date=str(a.date()), ratio=b) for a, b in SA.splits_of(path)],
             tx=[dict(code=r.code, val=float(r.val), filed=str(r.filed.date()), owner=str(r.owner), plan=bool(r.plan)) for r in T.itertuples()],
             expected=[dict(date=str(i.date()), comp_pct=nz(r.comp_pct), safe_pct=nz(r.safe_pct), zone=r.zone, **{k: nz(r[k]) for k in ('leg_value', 'leg_quality', 'leg_trend', 'leg_smart')}) for i, r in S.iterrows()])
    json.dump(j, open(f'{out}/{t}.json', 'w')); print(t, len(S), 'months', len(j['tx']), 'insider rows')
