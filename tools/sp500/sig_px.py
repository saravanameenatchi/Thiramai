# Price, Wyckoff / volume and indicator signals + daily event flags + forward returns, from px.pkl. Writes sigpx.pkl.
# Everything at day t uses data up to the close of day t only. Forward returns run from the close of t+1.
import os, sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng
F = pickle.load(open('px.pkl', 'rb')); C, A, H, L, O, V, mask = (F[k] for k in ('close', 'adj', 'high', 'low', 'open', 'volume', 'mask'))
cal = C.index; ret = A.pct_change(fill_method=None)
spy = eng.load('px/SPY.json'); sret = spy.adj.pct_change().reindex(cal)
S = {}
S['mom12_1'] = A.shift(21) / A.shift(252) - 1; S['mom6_1'] = A.shift(21) / A.shift(126) - 1; S['rev1m'] = A / A.shift(21) - 1
hi252 = H.rolling(252, min_periods=200).max(); lo252 = L.rolling(252, min_periods=200).min()
S['hi52'] = C / hi252; S['lo52'] = C / lo252
hi3 = H.rolling(756, min_periods=504).max(); lo3 = L.rolling(756, min_periods=504).min()
S['dd3y'] = C / hi3; S['rng3y'] = (C - lo3) / (hi3 - lo3)
s200 = C.rolling(200).mean(); s50 = C.rolling(50).mean()
S['ext200'] = C / s200; S['slope200'] = s200 / s200.shift(126) - 1
S['ltrev'] = A.shift(252) / A.shift(1260) - 1
S['vol252'] = ret.rolling(252, min_periods=200).std()
S['beta'] = ret.rolling(252, min_periods=200).cov(sret) / sret.rolling(252).var().values[:, None]
S['maxret'] = ret.rolling(21).max()
dC = C.diff(); up = V.where(dC > 0, 0.0); dn = V.where(dC < 0, 0.0)
S['udvol'] = up.rolling(50).sum() / dn.rolling(50).sum().replace(0, np.nan)
mfm = ((C - L) - (H - C)) / (H - L).replace(0, np.nan)
S['cmf'] = (mfm.fillna(0) * V).rolling(63).sum() / V.rolling(63).sum().replace(0, np.nan)
obv = (np.sign(dC).fillna(0) * V).cumsum()
S['_obvtr'] = (obv - obv.shift(126)) / V.rolling(126).sum().replace(0, np.nan); S['_prtr'] = C / C.shift(126) - 1
va50 = V.rolling(50).mean()
S['voldry'] = V.rolling(20).mean() / V.rolling(250).mean()
g = dC.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean(); l_ = (-dC.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
rsi = 100 - 100 / (1 + g / l_.replace(0, np.nan)); S['rsi14'] = rsi
macd = C.ewm(span=12, adjust=False).mean() - C.ewm(span=26, adjust=False).mean(); sig = macd.ewm(span=9, adjust=False).mean()
S['macdh'] = (macd - sig) / C
S['gcross'] = (s50 > s200).astype(float).where(s200.notna())
m20 = C.rolling(20).mean(); sd20 = C.rolling(20).std()
S['bbpct'] = (C - (m20 - 2 * sd20)) / (4 * sd20).replace(0, np.nan)
pc = C.shift(1); tr = np.maximum(H - L, np.maximum((H - pc).abs(), (L - pc).abs()))
upm = H.diff(); dnm = -L.diff()
pdm = upm.where((upm > dnm) & (upm > 0), 0.0); ndm = dnm.where((dnm > upm) & (dnm > 0), 0.0)
ew = lambda x: x.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
atr = ew(tr); pdi = 100 * ew(pdm) / atr; ndi = 100 * ew(ndm) / atr
adx = ew(100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)); S['adx'] = adx * np.sign(pdi - ndi)
# repo Wyckoff phase (tools/audit/eng.py). Score: Markup 4, Accumulation 3, Distribution 2, Markdown 1
Sp = eng.Spy('px/SPY.json'); WY = pd.DataFrame(np.nan, index=cal, columns=C.columns); mp = {0: np.nan, 1: 3, 2: 4, 3: 2, 4: 1}
for s in C.columns:
    df = pd.DataFrame({k: F[k][s] for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}).dropna()
    if len(df) < 300: continue
    D = eng.indicators(df, Sp, None); WY.loc[df.index, s] = pd.Series(D['W']).map(mp).values
S['wy'] = WY
# events (daily flags)
E = {}
rl = L.rolling(40).min().shift(1); rh = H.rolling(40).max().shift(1); big = V > 1.5 * va50
E['spring'] = (L < rl) & (C > rl) & big
E['sos'] = (C > rh) & big
E['golden'] = (s50 > s200) & (s50.shift(1) <= s200.shift(1)); E['death'] = (s50 < s200) & (s50.shift(1) >= s200.shift(1))
E['rsi30up'] = (rsi > 30) & (rsi.shift(1) <= 30)
E['macdbull'] = (macd > sig) & (macd.shift(1) <= sig.shift(1)) & (macd < 0)
nh = H >= hi252; E['newhigh'] = nh & (nh.shift(1).rolling(126).sum() == 0)
E['sc'] = (L <= lo252) & (V > 2.5 * va50)
E['rsi70'] = (rsi > 70) & (rsi.shift(1) <= 70)
E['wy_markup'] = (WY == 4) & (WY.shift(1) != 4) & WY.shift(1).notna(); E['wy_dist'] = (WY == 2) & (WY.shift(1) == 4)
E['wy_markdown'] = (WY == 1) & (WY.shift(1) != 1) & WY.shift(1).notna(); E['wy_accum'] = (WY == 3) & (WY.shift(1) == 1)
# zone inputs
Z = dict(s200=s200, s50=s50, hi252=hi252, hi3=hi3, low126=C.rolling(126).min(), udratio=dn.rolling(50).sum() / up.rolling(50).sum().replace(0, np.nan), va50=va50, atr=atr)
# forward returns (from the close of t+1), stock that stops trading keeps its last price (acquired for cash)
Af = A.ffill(); FW = {}
last = A.apply(lambda x: x.last_valid_index())
for k in (21, 63, 126, 252):
    f = Af.shift(-k - 1) / Af.shift(-1) - 1
    FW[k] = f.where(A.shift(-1).notna())
rev = lambda X, n, fn: getattr(X[::-1].rolling(n, min_periods=n), fn)()[::-1].shift(-1)
FW['up504'] = rev(Af, 504, 'max') / A - 1; FW['dn252'] = rev(Af, 252, 'min') / A - 1
pickle.dump(dict(S=S, E=E, Z=Z, FW=FW), open('sigpx.pkl', 'wb')); print('done', len(S), 'signals', {k: int((v & mask).sum().sum()) for k, v in E.items()})
