# Price matrices (days x stocks) for S&P 500 members, with the membership mask. Run from the work folder.
# A membership spell is matched to a Yahoo file by today's ticker of the same SEC company (CIK) or by its own ticker,
# and accepted only if the price history starts before the spell does (a re-used ticker of another company is rejected).
import json, os, sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng
spy = eng.load('px/SPY.json'); cal = spy.index
M = pd.read_csv('members.csv', parse_dates=['start', 'end'], keep_default_na=False)
M['end'] = M.end.clip(upper=cal[-1] + pd.Timedelta(days=1))
cache = {}
def get(t):
    if t not in cache:
        p = f'px/{t}.json'; cache[t] = eng.load(p) if os.path.exists(p) else None
    return cache[t]
rows = []; D = {}; spl = {}
for r in M.itertuples():
    key = None
    for t in ([r.now.replace('-', '.')] if r.now and '-P' not in r.now else []) + [r.ticker]:
        for tt in (t, t.replace('.', '-')):
            df = get(tt)
            if df is None or len(df) < 260: continue
            if df.index[0] <= max(r.start, cal[0]) + pd.Timedelta(days=10) and df.index[-1] >= min(r.start + pd.Timedelta(days=30), cal[-1]):
                key = tt; break
        if key: break
    rows.append((r.ticker, r.start, r.end, r.cik, key or ''))
    if key: D[key] = cache[key]
S = pd.DataFrame(rows, columns=['ticker', 'start', 'end', 'cik', 'key']); S.to_csv('spells.csv', index=False)
keys = sorted(D)
F = {k: pd.DataFrame({s: D[s][k] for s in keys}).reindex(cal) for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}
mask = pd.DataFrame(False, index=cal, columns=keys)
allm = pd.Series(0, index=cal)
for r in S.itertuples():
    sel = (cal >= r.start) & (cal < r.end); allm[sel] += 1
    if r.key: mask.loc[sel, r.key] = True
mask &= F['close'].notna()
F['mask'] = mask; F['cik'] = S[S.key != ''].groupby('key').cik.last().to_dict()
for s in keys:                                    # split history (date, ratio) for rebasing SEC share counts
    j = json.load(open(f'px/{s}.json'))['chart']['result'][0].get('events', {}).get('splits', {})
    spl[s] = sorted((pd.Timestamp(int(v['date']), unit='s').normalize(), v['numerator'] / v['denominator']) for v in j.values() if v.get('denominator'))
F['splits'] = spl
pickle.dump(F, open('px.pkl', 'wb'))
cov = pd.DataFrame({'members': allm, 'with_prices': mask.sum(axis=1)}); cov['pct'] = (cov.with_prices / cov.members * 100).round(1)
y = cov.groupby(cov.index.year).mean().round(1); y.to_csv('coverage.csv'); print(y.to_string()); print(len(keys), 'price series;', (S.key == '').sum(), 'of', len(S), 'spells without prices')
