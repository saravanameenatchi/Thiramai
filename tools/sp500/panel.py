# Monthly panel: one row per (month-end, S&P 500 member with prices). Signals known at that close, forward returns after it.
# Writes panel.pkl. Run after build_px.py, sig_px.py, fund.py, ins.py, inst.py.
import os, pickle, json, numpy as np, pandas as pd
F = pickle.load(open('px.pkl', 'rb')); C = F['close']; cal = C.index; mask = F['mask']
sp = pickle.load(open('sigpx.pkl', 'rb')); S, Z, FW = sp['S'], sp['Z'], sp['FW']
me = pd.DatetimeIndex(pd.Series(cal, index=cal).groupby([cal.year, cal.month]).last().values)[:-1]   # drop the unfinished month
me = me[me >= '2005-12-01']
st = lambda X: X.reindex(me).stack(future_stack=True)
P = pd.DataFrame({'mem': st(mask)}); P = P[P.mem.fillna(False).astype(bool)].drop(columns='mem'); P.index.names = ['date', 'key']
def add(name, X): P[name] = st(X).reindex(P.index)
for k, X in S.items(): add(k, X)
add('close', C)
for k, n in ((21, 'f1'), (63, 'f3'), (126, 'f6'), (252, 'f12')): add(n, FW[k])
add('up24', FW['up504']); add('dn12', FW['dn252'])
# ---- cycle zones (rules fixed in PREREG.md T5; order when two apply: DECLINE, BOTTOM, TOP, LATE, EARLY, MIDDLE)
s200, s50, hi252, hi3 = Z['s200'], Z['s50'], Z['hi252'], Z['hi3']
newlow = (C <= C.rolling(126).min()); nl63 = newlow.rolling(63).sum() > 0
up200 = s200 > s200.shift(20)
deep = ((C / hi3).rolling(126).min() <= 0.75)
cross = (C > s200) & (C.shift(1) <= s200.shift(1)) & deep
idx = pd.DataFrame(np.arange(len(cal))[:, None] * np.ones(len(C.columns)), index=cal, columns=C.columns)
since = idx - idx.where(cross).ffill()
for n, X in (('below', C < s200), ('nl63', nl63), ('up200', up200), ('since', since), ('dd3', C / hi3), ('x200', C / s200), ('b50', C < s50), ('h52', C / hi252), ('udr', Z['udratio'])): add('_' + n, X)
# ---- fundamentals
fd = pd.read_pickle('fund.pkl').set_index(['date', 'key']); fd = fd[~fd.index.duplicated()]
P = P.join(fd, how='left')
sic = json.load(open('sic.json')); kc = F['cik']
def sector(k):
    try: s = int(sic.get(str(kc.get(k, 0)), ('', '', ''))[0])
    except Exception: return 'NA'
    if 1300 <= s <= 1399 or 2900 <= s <= 2999 or s in (1311, 1381, 1382, 1389, 4922, 4923): return 'Energy'
    if 4900 <= s <= 4999: return 'Utilities'
    if s == 6798 or 6500 <= s <= 6599: return 'RealEstate'
    if 6000 <= s <= 6799: return 'Financials'
    if 2830 <= s <= 2836 or 3840 <= s <= 3851 or 8000 <= s <= 8099 or s in (5122, 6324): return 'Health'
    if 3570 <= s <= 3579 or 3600 <= s <= 3699 or 7370 <= s <= 7379 or s in (3825, 3827): return 'Tech'
    if 4800 <= s <= 4899 or 2700 <= s <= 2799 or 7800 <= s <= 7899: return 'Comm'
    if 2000 <= s <= 2199 or 5400 <= s <= 5499 or s in (2840, 2842, 2844, 5912): return 'Staples'
    if 5000 <= s <= 5999 or 7000 <= s <= 7999 or 2300 <= s <= 2399 or 3700 <= s <= 3716 or s in (3140, 3630): return 'Discretionary'
    if 1000 <= s <= 1499 or 2600 <= s <= 2699 or 2800 <= s <= 2899 or 3300 <= s <= 3399: return 'Materials'
    return 'Industrials'
key = P.index.get_level_values('key'); P['sector'] = key.map({k: sector(k) for k in C.columns})
fin = P.sector.isin(['Financials', 'RealEstate']).values
with np.errstate(all='ignore'):
    P['mcap'] = P.sh * P.close
    LEGACY = os.environ.get('FLEGACY') == '1'                          # round 33: STRICT = no assumed values (see fund.py)
    ev = P.mcap + P.debt - (P.cash.fillna(0) if LEGACY else P.cash)
    P['ey'] = P.ni / P.mcap; P['fcfy'] = P.fcf / P.mcap; P['ebitev'] = np.where(ev > 0, P.ebit / ev, np.nan); P['bp'] = P.equity / P.mcap; P['sp'] = P.rev / P.mcap
    P['gpa'] = P.gp / P.ta; cap = P.debt + P.equity; P['roic'] = np.where(cap > 0, P.ebit / cap, np.nan); P['accr'] = (P.ni - P.cfo) / P.ta; P['lev'] = P.debt / P.ta
    P['altz'] = 1.2 * (P.ac - P.lc) / P.ta + 1.4 * P.re / P.ta + 3.3 * P.ebit / P.ta + 0.6 * P.mcap / P.tl + 1.0 * P.rev / P.ta
    for c in ('ebitev', 'gpa', 'roic', 'accr', 'lev', 'altz', 'opm_chg', 'fcfy'): P.loc[fin, c] = np.nan
    # the repo's quality score, business points only (same thresholds as the indicator, on trailing-12-month data)
    av = lambda x: x.notna().astype(float); de = np.where(P.equity > 0, P.debt / P.equity, np.inf)
    zraw = 1.2 * (P.ac - P.lc) / P.ta + 1.4 * P.re / P.ta + 3.3 * P.ebit / P.ta + 0.6 * P.mcap / P.tl + 1.0 * P.rev / P.ta
    gpa_ = P.gp / P.ta
    pts = np.where(gpa_ > 0.30, 2, np.where(gpa_ > 0.20, 1, 0)) * av(gpa_) + (P.fcf > 0) * 1 + (P.cfo > P.ni) * 1 + np.where(P.nsi <= -0.02, 2, np.where(P.nsi <= 0, 1, 0)) * av(P.nsi) \
        + (P.agr < 0.20) * 1 + (P.ey > 0.04) * 1 + (P.fcf / P.mcap > 0.04) * 1 + np.where(zraw.notna(), zraw > 1.8, de < 1.5) * av(P.ta) + (P.revg > 0.05) * 1 + (P.fscore >= 7) * 1
    if not LEGACY:   # safety point only when Altman Z or a real D/E exists (no debt figure is not "no debt")
        deok = (P.equity.notna() & P.debt.notna()).astype(float); safeav = np.maximum(av(zraw), deok)
        pts = pts - np.where(zraw.notna(), zraw > 1.8, de < 1.5) * av(P.ta) + np.where(zraw.notna(), zraw > 1.8, de < 1.5) * safeav
    mx = 2 * av(gpa_) + av(P.fcf) + av(P.cfo) * av(P.ni) + 2 * av(P.nsi) + av(P.agr) + av(P.ey) + av(P.fcf) * av(P.mcap) + (av(P.ta) if LEGACY else safeav) + av(P.revg) + av(P.fscore)
    P['lti_q'] = np.where(mx >= 6, pts / mx, np.nan)
# valuation against the stock's own 5-year history (log price-to-sales, z-score over the previous 60 months, at least 36)
ps = np.log((P.mcap / P.rev).where((P.rev > 0) & (P.mcap > 0))).unstack('key')
P['valz'] = ((ps - ps.rolling(60, min_periods=36).mean()) / ps.rolling(60, min_periods=36).std()).stack(future_stack=True).reindex(P.index)
# sector-neutral versions of the value and level-type quality ratios: value minus the sector median of the month
for c in ('ey', 'fcfy', 'ebitev', 'bp', 'sp', 'gpa', 'lev'):
    P[c] = P[c] - P.groupby(['date', 'sector'])[c].transform('median')
rk = lambda c: P.groupby('date')[c].rank(pct=True)
P['magic'] = rk('ebitev') + rk('roic'); P['obvdiv'] = rk('_obvtr') - rk('_prtr')
# ---- insiders
I = pickle.load(open('ins.pkl', 'rb'))['month'].set_index(['date', 'key'])
P = P.join(I, how='left'); d = P.index.get_level_values('date'); live = d >= '2006-06-30'
shfb = P.sh.groupby('key').transform('first'); mc = (P.sh.fillna(shfb) * P.close)
for c in ('ins_nb6', 'ins_ns3', 'bval', 'sval'): P[c] = np.where(live, P[c].fillna(0), np.nan)
P['ins_bval'] = P.bval / mc; P['ins_sval'] = P.sval / mc
# ---- institutions
N = pd.read_pickle('inst.pkl').set_index(['date', 'key']); N = N[~N.index.duplicated()]
P = P.join(N[['n', 'dn', 'sh', 'dsh_raw']].rename(columns={'n': 'inst_n', 'dn': 'inst_dn', 'sh': 'inst_sh'}), how='left')
P['inst_dsh'] = P.dsh_raw / P.sh.fillna(shfb); P['inst_own'] = P.inst_sh / P.sh.fillna(shfb)
P.to_pickle('panel.pkl')
print(P.shape, P.index.get_level_values('date').min(), P.index.get_level_values('date').max())
cov = P.groupby(P.index.get_level_values('date').year)[['mom12_1', 'wy', 'ey', 'gpa', 'valz', 'fscore', 'epsacc', 'lti_q', 'ins_nb6', 'ins_npr6', 'inst_dn']].count()
cov.insert(0, 'rows', P.groupby(P.index.get_level_values('date').year).size()); print(cov.to_string()); print(P.sector.value_counts().to_dict())
