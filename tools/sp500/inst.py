# 13F features per stock and quarter: number of managers holding it, shares they hold (rebased for later splits).
# A quarter is usable 50 days after its end. Writes inst.pkl: (date=month-end, key, n, dn, sh, dsh_raw)
import pickle, numpy as np, pandas as pd
F = pickle.load(open('px.pkl', 'rb')); C = F['close']; cal = C.index; keys = list(C.columns)
D = pd.read_pickle('inst_all.pkl'); D = D[D.per >= '2013-06-30']; M = pd.read_pickle('cusip_sym.pkl')
S = pd.read_csv('spells.csv', keep_default_na=False, parse_dates=['start', 'end']); S = S[S.key != '']
norm = lambda s: s.replace('.', '').replace('-', '')
k2 = {norm(k): k for k in keys}; k2.update({norm(r.ticker): r.key for r in S.itertuples()})
M['key'] = M.sym.map(k2); M = M.dropna(subset=['key'])
X = D.merge(M, left_on='CUSIP', right_on='cusip')
X = X[(X.per >= X['min'] - pd.Timedelta(days=500)) & (X.per <= X['max'] + pd.Timedelta(days=500))]
G = X.groupby(['per', 'key']).agg(n=('n', 'max'), sh=('sh', 'sum')).reset_index()
def rebase(r):
    a = 1.0
    for d, ratio in F['splits'].get(r.key, []):
        if d > r.per: a *= ratio
    return r.sh * a
G['sh'] = [rebase(r) for r in G.itertuples()]
G = G.sort_values(['key', 'per']); g = G.groupby('key')
prev = g.per.shift(1); okp = (G.per - prev).dt.days.between(85, 95)
G['dn'] = np.where(okp, G.n / g.n.shift(1) - 1, np.nan); G['dsh_raw'] = np.where(okp, G.sh - g.sh.shift(1), np.nan)
G['avail'] = G.per + pd.Timedelta(days=50)
me = pd.DatetimeIndex(pd.Series(cal, index=cal).groupby([cal.year, cal.month]).last().values); out = []
for k, x in G.groupby('key'):
    pos = np.searchsorted(x.avail.values, me.values, side='left') - 1; ok = pos >= 0
    y = x.iloc[pos[ok]].copy(); y['date'] = me[ok]; y = y[(y.date - y.per).dt.days <= 150]; out.append(y)
R = pd.concat(out)[['date', 'key', 'per', 'n', 'dn', 'sh', 'dsh_raw']]; R.to_pickle('inst.pkl')
print(len(R), R.key.nunique(), R.date.min(), R.date.max()); print(R.groupby(R.date.dt.year).key.nunique().to_string()); print(R[R.key == 'AAPL'].drop_duplicates('per').tail(6).to_string())
