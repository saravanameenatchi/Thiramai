# Round 32: the research score for ANY stock, ranked against S&P 500 members (reference for app/lib/data/scoreLive.js).
# Same signals, frozen weights and legs as round 31 (comp.py); each signal is a percentile against the members' values of
# the same month-end, stored as 51 quantiles per signal and month (the "member distribution", exported to the app).
#   python3 score_any.py dist                 -> dist.pkl from panel2.pkl (member distributions)
#   python3 score_any.py check [n]            -> implementation check on n member stocks vs panel2.comp_pct
#   python3 score_any.py u5 <tickers.csv>     -> u5/scores.pkl for the round 32 universe
import os, sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng
from fund import table
from comp import LEG, SAFE
NQ = 51; QS = np.linspace(0, 1, NQ)
V = pd.read_csv('verdicts.csv').set_index('signal'); W = V.weight[V.weight > 0].to_dict(); DIR = V.dir.to_dict()
DSIG = sorted(set(W) | set(SAFE) | {'_obvtr', '_prtr', 'valz', 'comp', 'safe', 'leg_value', 'leg_quality', 'leg_trend', 'leg_smart'})
LEGW = {leg: [s for s in L if s in W] for leg, L in LEG.items()}

def sector_of(sic):
    try: s = int(sic)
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

def build_dist(P):
    """member distributions per month-end: {'months': [...], 'q': {sig: array(months, NQ)}, 'gpa_med': {sector: array(months)}}"""
    d = P.index.get_level_values('date'); months = sorted(d.unique())
    g = P.groupby(level='date'); out = dict(months=[str(m.date()) for m in months], q={}, gpa_med={})
    for s in DSIG:
        Q = g[s].quantile(QS).unstack().reindex(months)
        out['q'][s] = Q.values.astype(float)
    raw = (P.gp / P.ta).where(~P.sector.isin(['Financials', 'RealEstate']))
    med = raw.groupby([d, P.sector]).median().unstack().reindex(months)
    out['gpa_med'] = {c: med[c].values.astype(float) for c in med.columns}
    return out

def pct(x, q):
    """percentile of x within a distribution given by NQ quantiles (mid-point of ties); NaN in -> NaN out"""
    if x is None or not np.isfinite(x) or not np.isfinite(q).all(): return np.nan
    lo = np.searchsorted(q, x, 'left'); hi = np.searchsorted(q, x, 'right')
    if lo < hi: return ((lo + hi - 1) / 2) / (NQ - 1)
    if lo == 0: return 0.0
    if lo >= NQ: return 1.0
    a, b = q[lo - 1], q[lo]; return (lo - 1 + (x - a) / (b - a)) / (NQ - 1)

def month_ends(cal):
    return pd.DatetimeIndex(pd.Series(cal, index=cal).groupby([cal.year, cal.month]).last().values)

def price_signals(df, spy):
    """df: one stock's daily bars on the SPY calendar (NaN rows allowed); returns a DataFrame of the daily inputs"""
    C, A, H, L, Vo = df.close, df.adj, df.high, df.low, df.volume
    ret = A.pct_change(fill_method=None); sret = spy.adj.pct_change().reindex(df.index)
    S = pd.DataFrame(index=df.index)
    S['rev1m'] = A / A.shift(21) - 1
    hi252 = H.rolling(252, min_periods=200).max(); S['hi52'] = C / hi252
    hi3 = H.rolling(756, min_periods=504).max(); lo3 = L.rolling(756, min_periods=504).min()
    S['dd3y'] = C / hi3; S['rng3y'] = (C - lo3) / (hi3 - lo3)
    S['vol252'] = ret.rolling(252, min_periods=200).std()
    S['beta'] = ret.rolling(252, min_periods=200).cov(sret) / sret.rolling(252).var()
    S['maxret'] = ret.rolling(21).max()
    dC = C.diff(); obv = (np.sign(dC).fillna(0) * Vo).cumsum()
    S['_obvtr'] = (obv - obv.shift(126)) / Vo.rolling(126).sum().replace(0, np.nan); S['_prtr'] = C / C.shift(126) - 1
    s200 = C.rolling(200).mean(); s50 = C.rolling(50).mean()
    up = Vo.where(dC > 0, 0.0); dn = Vo.where(dC < 0, 0.0)
    nl63 = (C <= C.rolling(126).min()).rolling(63).sum() > 0; up200 = s200 > s200.shift(20)
    deep = (C / hi3).rolling(126).min() <= 0.75; cross = (C > s200) & (C.shift(1) <= s200.shift(1)) & deep
    ix = pd.Series(np.arange(len(C), dtype=float), index=C.index); since = ix - ix.where(cross).ffill()
    S['_below'] = C < s200; S['_nl63'] = nl63; S['_up200'] = up200; S['_since'] = since; S['_dd3'] = C / hi3; S['_x200'] = C / s200
    S['_b50'] = C < s50; S['_h52'] = C / hi252; S['_udr'] = dn.rolling(50).sum() / up.rolling(50).sum().replace(0, np.nan)
    S['close'] = C
    return S

def fund_monthly(R, splits, me):
    d = table(R, splits) if R else None
    if d is None or not len(d): return pd.DataFrame(index=me)
    d = d.sort_values('filed'); d = d[~d.filed.duplicated(keep='last')]
    pos = np.searchsorted(d.filed.values, me.values, side='left') - 1; ok = pos >= 0
    x = d.iloc[pos[ok]].copy(); x.index = me[ok]; x = x[(x.index - x.filed).dt.days <= 200]
    return x.reindex(me)

def ins_monthly(T, me):
    """T: Form 4 rows of one company (code P/S, officers and directors, plan flag), as in ins.py"""
    out = pd.DataFrame(index=me, columns=['ins_nb6', 'ins_npr6', 'bval', 'ins_ns3'], dtype=float)
    live = me >= pd.Timestamp('2006-06-30')
    out.loc[live, ['ins_nb6', 'bval', 'ins_ns3']] = 0.0
    if T is None or not len(T): return out
    f = T.filed.values; isP = (T.code == 'P').values; isS = ~isP; npl = isS & ~T.plan.values; ow = T.owner.values; v = T.val.values
    for t in me[live]:
        t6 = (f > np.datetime64(t - pd.Timedelta(days=182))) & (f <= np.datetime64(t))
        if not t6.any(): continue
        t3 = (f > np.datetime64(t - pd.Timedelta(days=91))) & (f <= np.datetime64(t))
        nb = len(set(ow[t6 & isP])); ns = len(set(ow[t6 & isS]))
        out.loc[t] = (nb, (nb - ns) / (nb + ns), v[t6 & isP].sum(), len(set(ow[t3 & npl])))
    return out

def clean_ins(A):
    A = A[(A.val < 5e9) & A.filed.notna()]
    rel = A.rel.fillna(''); A = A[rel.str.contains('Officer') | rel.str.contains('Director')].copy()
    A['td'] = A.td.fillna(A.filed); return A[(A.filed - A.td).dt.days.between(-1, 400)]

def raw_monthly(df, spy, R, splits, T, sector, upto=None):
    """one stock -> raw signals per month-end (unranked). df on the SPY calendar."""
    cal = df.index; me = month_ends(cal)
    if upto is not None: me = me[me <= upto]
    S = price_signals(df, spy).reindex(me)
    Fm = fund_monthly(R, splits, me); M = S.join(Fm, how='left'); M['sector'] = sector
    fin = sector in ('Financials', 'RealEstate')
    with np.errstate(all='ignore'):
        for c in ('sh', 'ni', 'cfo', 'fcf', 'rev', 'gp', 'ta', 'ebit', 'debt', 'equity', 'ac', 'lc', 're', 'tl', 'nsi', 'agr', 'revg', 'fscore'):
            if c not in M: M[c] = np.nan
        M['mcap'] = M.sh * M.close
        M['ey'] = M.ni / M.mcap
        M['gpa_raw'] = np.nan if fin else M.gp / M.ta
        cap = M.debt + M.equity; M['roic'] = np.nan if fin else np.where(cap > 0, M.ebit / cap, np.nan)
        M['accr'] = np.nan if fin else (M.ni - M.cfo) / M.ta
        z = 1.2 * (M.ac - M.lc) / M.ta + 1.4 * M.re / M.ta + 3.3 * M.ebit / M.ta + 0.6 * M.mcap / M.tl + 1.0 * M.rev / M.ta
        M['altz'] = np.nan if fin else z
        av = lambda x: x.notna().astype(float); de = np.where(M.equity > 0, M.debt / M.equity, np.inf); gpa_ = M.gp / M.ta
        pts = np.where(gpa_ > 0.30, 2, np.where(gpa_ > 0.20, 1, 0)) * av(gpa_) + (M.fcf > 0) * 1 + (M.cfo > M.ni) * 1 + np.where(M.nsi <= -0.02, 2, np.where(M.nsi <= 0, 1, 0)) * av(M.nsi) \
            + (M.agr < 0.20) * 1 + (M.ey > 0.04) * 1 + (M.fcf / M.mcap > 0.04) * 1 + np.where(z.notna(), z > 1.8, de < 1.5) * av(M.ta) + (M.revg > 0.05) * 1 + (M.fscore >= 7) * 1
        mx = 2 * av(gpa_) + av(M.fcf) + av(M.cfo) * av(M.ni) + 2 * av(M.nsi) + av(M.agr) + av(M.ey) + av(M.fcf) * av(M.mcap) + av(M.ta) + av(M.revg) + av(M.fscore)
        M['lti_q'] = np.where(mx >= 6, pts / mx, np.nan)
        ps = np.log((M.mcap / M.rev).where((M.rev > 0) & (M.mcap > 0)))
        M['valz'] = (ps - ps.rolling(60, min_periods=36).mean()) / ps.rolling(60, min_periods=36).std()
    I = ins_monthly(T, me); M = M.join(I)
    shfb = M.sh.dropna().iloc[0] if M.sh.notna().any() else np.nan
    M['ins_bval'] = M.bval / (M.sh.fillna(shfb) * M.close)
    return M

def score(M, D):
    """rank raw monthly signals against the member distributions -> legs, composite percentile, loss risk, zone"""
    mi = {m: i for i, m in enumerate(D['months'])}; last = len(D['months']) - 1; rows = []
    for t, r in M.iterrows():
        k = str(pd.Timestamp(t).date()); i = mi.get(k)
        if i is None: continue
        q = lambda s: D['q'][s][i]
        R = {}
        o = pct(r._obvtr, q('_obvtr')) - pct(r._prtr, q('_prtr'))
        val = dict(r); val['obvdiv'] = o
        med = D['gpa_med'].get(r.sector, np.full(last + 1, np.nan))[i]
        val['gpa'] = r.gpa_raw - med if np.isfinite(med) else np.nan
        for s in W:
            p = pct(val.get(s, np.nan), q(s)); R[s] = p if DIR[s] > 0 or not np.isfinite(p) else 1 - p
        legs = {}
        for leg, L in LEGW.items():
            w = np.array([W[s] for s in L]); x = np.array([R[s] for s in L]); ok = np.isfinite(x)
            legs[leg] = (x[ok] * w[ok]).sum() / w[ok].sum() if ok.any() else np.nan
        comp = np.nanmean([v for v in legs.values() if np.isfinite(v)]) if np.isfinite(legs['quality']) else np.nan
        sf = [pct(r[s], q(s)) for s in SAFE]; sf = [p if SAFE[s] > 0 else 1 - p for p, s in zip(sf, SAFE)]
        safe = np.mean(sf) if all(np.isfinite(sf)) else np.nan
        vz = pct(r.valz, q('valz'))
        below, nl, up = bool(r._below), bool(r._nl63), bool(r._up200)
        zone = 'OTHER'
        if not below and up and r._x200 <= 1.25: zone = 'MIDDLE'
        if not below and up and r._since <= 252: zone = 'EARLY'
        if r._x200 > 1.25 or (np.isfinite(vz) and vz > 0.8 and r._h52 >= 0.95): zone = 'LATE'
        if bool(r._b50) and not below and r._h52 >= 0.85 and r._udr > 1.3: zone = 'TOP'
        if below and r._dd3 <= 0.75 and not nl: zone = 'BOTTOM'
        if below and nl: zone = 'DECLINE'
        if not np.isfinite(r._x200): zone = 'NA'
        rows.append(dict(date=t, comp=comp, comp_pct=pct(comp, q('comp')), safe_pct=pct(safe, q('safe')), zone=zone, **{'leg_' + k: v for k, v in legs.items()}))
    return pd.DataFrame(rows).set_index('date') if rows else pd.DataFrame()

def on_cal(df, cal):
    df = df[df.index >= cal[0]]; return df.reindex(cal[cal >= df.index[0]]) if len(df) else df

def splits_of(path):
    j = json.load(open(path))['chart']['result'][0].get('events', {}).get('splits', {})
    return sorted((pd.Timestamp(int(v['date']), unit='s').normalize(), v['numerator'] / v['denominator']) for v in j.values() if v.get('denominator'))

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'dist':
        P = pd.read_pickle('panel2.pkl'); D = build_dist(P); pickle.dump(D, open('dist.pkl', 'wb')); print('dist months', len(D['months'])); sys.exit()
    D = pickle.load(open('dist.pkl', 'rb')); spy = eng.load('px/SPY.json'); cal = spy.index
    sic = json.load(open('sic.json')); A = clean_ins(pd.read_pickle('insider_all.pkl')); AG = dict(tuple(A.groupby('cik')))
    def one(sym, cik, path):
        df = eng.load(path)
        if df is None or len(df) < 300: return None
        df = on_cal(df, cal); fp = f'facts/{cik}.pkl'
        R = pickle.load(open(fp, 'rb')) if os.path.exists(fp) else {}
        M = raw_monthly(df, spy, R, splits_of(path), AG.get(int(cik)), sector_of(sic.get(str(cik), ('',))[0]), upto=cal[-1] - pd.Timedelta(days=0))
        M = M[M.index < month_ends(cal)[-1]]                    # drop the unfinished month, as panel.py
        return score(M, D)
    if mode == 'check':
        P = pd.read_pickle('panel2.pkl'); F = pickle.load(open('px.pkl', 'rb'))
        keys = sorted(F['cik']); rng = np.random.default_rng(32); n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
        out = []
        for s in rng.choice(keys, n, replace=False):
            x = one(s, F['cik'][s], f'px/{s}.json')
            if x is None or not len(x): continue
            ref = P.xs(s, level='key')[['comp_pct', 'safe_pct', 'zone', 'leg_quality', 'leg_trend', 'leg_smart', 'leg_value']]
            j = x.join(ref, rsuffix='_ref', how='inner'); j['key'] = s; out.append(j)
        J = pd.concat(out); J = J[J.index >= '2011-01-01']
        for c in ('comp_pct', 'safe_pct', 'leg_quality', 'leg_trend', 'leg_smart', 'leg_value'):
            ok = J[c].notna() & J[c + '_ref'].notna()
            print(f"{c:12s} n {ok.sum():6d}  corr {np.corrcoef(J[c][ok], J[c + '_ref'][ok])[0, 1]:.4f}  mean abs diff {(J[c] - J[c + '_ref'])[ok].abs().mean():.4f}  "
                  f"same half {((J[c][ok] >= .5) == (J[c + '_ref'][ok] >= .5)).mean():.3f}  only one has it {(J[c].notna() ^ J[c + '_ref'].notna()).sum()}")
        print('zone agreement', (J.zone == J.zone_ref).mean().round(4))
    if mode == 'u5':
        L = pd.read_csv(sys.argv[2]); out = {}
        for t, c in zip(L.ticker, L.cik):
            p = f'u5px/{t}.json'
            if not os.path.exists(p): continue
            try: x = one(t, c, p)
            except Exception as e: print('ERR', t, e); continue
            if x is not None and len(x): out[t] = x
        pickle.dump(out, open('u5/scores.pkl', 'wb')); print('scored', len(out))
