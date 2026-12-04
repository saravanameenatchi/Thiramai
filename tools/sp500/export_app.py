# Export the round-31 research score for the local app: app/data/r31_composite.json
#   months   month-end dates (2011 onward)
#   pct      per ticker: composite percentile among S&P 500 members at each month-end (0..1, null = unknown)
#   latest   per ticker: leg percentiles, cycle zone, loss-risk percentile, sector, at the last month-end
#   dist     round 32: the members' distribution of every scored signal per month-end (51 quantiles) + the scoring
#            config, so the app can score ANY stock live (app/lib/data/scoreLive.js, reference: score_any.py)
# Usage (work folder): python3 export_app.py <repo>/app/data/r31_composite.json
import sys, json, numpy as np, pandas as pd
P = pd.read_pickle('panel2.pkl')
pct = P.comp_pct.unstack('key'); pct = pct[pct.index >= '2011-01-01']
last = P.index.get_level_values('date').max(); L = P.xs(last, level='date')
rk = lambda c: L[c].rank(pct=True).where(L.comp.notna())
legs = {c: rk('leg_' + c) for c in ('value', 'quality', 'trend', 'smart')}
r2 = lambda x: None if pd.isna(x) else round(float(x), 3)
out = dict(round=31, asof=str(last.date()), months=[str(d.date()) for d in pct.index], members=int(len(L)),
           note='Composite percentile among S&P 500 members (tools/sp500, docs/SP500_SIGNAL_RESEARCH.md). R2 rule: BUY / BUY 1/2 / ADD only when >= 0.5.',
           pct={k: [r2(x) for x in pct[k].values] for k in pct.columns if pct[k].notna().any()},
           latest={k: dict(comp=r2(L.comp_pct.get(k)), value=r2(legs['value'].get(k)), quality=r2(legs['quality'].get(k)), trend=r2(legs['trend'].get(k)),
                           smart=r2(legs['smart'].get(k)), zone=str(L.zone.get(k)), lossRisk=r2(1 - L.safe_pct.get(k)) if pd.notna(L.safe_pct.get(k)) else None,
                           sector=str(L.sector.get(k))) for k in L.index})
import score_any as SA
D = SA.build_dist(P); keep = [i for i, m in enumerate(D['months']) if m >= '2011-01-01']
sig = lambda a: [[None if not np.isfinite(v) else float(f'{v:.5g}') for v in row] for row in a]
out['dist'] = dict(months=[D['months'][i] for i in keep], nq=SA.NQ, q={k: sig(v[keep]) for k, v in D['q'].items()},
                   gpa_med={k: [None if not np.isfinite(v) else float(f'{v:.5g}') for v in a[keep]] for k, a in D['gpa_med'].items()},
                   cfg=dict(weights=SA.W, dir={k: int(SA.DIR[k]) for k in SA.W}, legs=SA.LEGW, safe=SA.SAFE))
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
print('wrote', sys.argv[1], 'asof', out['asof'], 'tickers', len(out['pct']), 'latest', len(out['latest']))
