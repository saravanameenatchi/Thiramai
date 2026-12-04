# Round 30: cup with handle. Part A event study, part B as an entry in the system.
# Usage: python3 r30.py AU_DIR PHASE [A|B]   (PHASE = dev | val | test | u5)     Plan: PREREG.md "Round 30"
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port, cwh
from multiprocessing import Pool
AU, PH = sys.argv[1], sys.argv[2]; PART = sys.argv[3] if len(sys.argv) > 3 else 'AB'
SETS = dict(dev=[('DEV', ['U40', 'U330'])], val=[('VAL', ['U3', 'U4'])], test=[(u, [u]) for u in ('U40', 'U330', 'U3', 'U4')], u5=[('U5', ['U5'])])[PH]
A, B = dict(dev=('2012-01-01', '2018-12-31'), val=('2012-01-01', '2018-12-31'), test=('2019-01-01', '2026-11-25'), u5=('2012-01-01', '2026-11-25'))[PH]
NS = int(os.environ.get('SEEDS', 60))
S = eng.Spy(); cal = S.df.index; pd.set_option('display.width', 250)
SPYO = (S.df.open * S.df.adj / S.df.close); SPYC = S.df.adj
V = {'CUR': {}, 'CH1 CWH entry': dict(xbuy='cwh'), 'CH2 CWH no volume': dict(xbuy='cwh_nv'), 'CH3 CWH only': dict(xbuy='cwh', xonly=True),
     'CH4 CWH + handle stop': dict(xbuy='cwh', xstop='cwh_hlow'), 'BOX control': dict(xbuy='bo')}
KS = (20, 60, 120, 250)


def events(D, a, b):
    """part A rows for one stock"""
    n = D['n']; c, o, l = D['c'], D['o'], D['l']; f = D['adj'] / c; idx = D['idx']
    ac = D['adj']; ao = o * f
    so = SPYO.reindex(idx).values; sc = SPYC.reindex(idx).values
    hh = np.full(n, np.nan)
    from numpy.lib.stride_tricks import sliding_window_view as sw
    if n > 131: hh[130:] = sw(D['h'], 130).max(axis=1)[:n - 130]
    with np.errstate(invalid='ignore'):
        liq = (c >= 5) & (D['va'] * c >= 5e6)
        s200p = np.roll(D['s200'], 20); s200p[:20] = np.nan
        tday = (c > D['s200']) & (D['s200'] > s200p) & (D['s50'] > D['s200'])
    rows = []; a, b = pd.Timestamp(a), pd.Timestamp(b)
    import zlib; rng = np.random.default_rng(zlib.crc32(D['sym'].encode()))
    kinds = [('CWH', D['cwh']), ('CWH_NV', D['cwh_nv']), ('BO', D['bo']), ('TREND', tday & (rng.random(n) < 0.05))]
    for kind, sig in kinds:
        for t in np.nonzero(sig & liq)[0]:
            if t + 1 >= n or not (a <= idx[t] <= b) or np.isnan(ao[t + 1]): continue
            e = ao[t + 1]; r = dict(kind=kind, sym=D['sym'], date=idx[t], u=D['u'])
            for k in KS:
                j = t + k
                if j < n:
                    r[f'r{k}'] = ac[j] / e - 1
                    if not np.isnan(so[t + 1]) and not np.isnan(sc[j]): r[f'x{k}'] = r[f'r{k}'] - (sc[j] / so[t + 1] - 1)
            cc = c[t + 1:min(n, t + 61)]; ec = o[t + 1]            # unadjusted, short windows
            piv = D['cwh_piv'][t] if kind.startswith('CWH') else hh[t]
            if len(cc) >= 10: r['f_piv10'] = bool((cc[:10] < piv).any())
            if len(cc) >= 60:
                r['f_hl60'] = bool((cc < D['cwh_hlow'][t]).any()) if kind.startswith('CWH') else np.nan
                d8 = np.nonzero(cc <= ec * 0.92)[0]; u20 = np.nonzero(cc >= ec * 1.20)[0]
                r['f_8first'] = bool(len(d8) and (not len(u20) or d8[0] < u20[0]))
            if t + 250 < n: r['big50'] = bool(ac[t + 1:t + 251].max() >= e * 1.5)
            rows.append(r)
    return rows


def work(D):
    cwh.detect(D); out = dict(cwh=D['cwh'], cwh_nv=D['cwh_nv'], cwh_hlow=D['cwh_hlow'], cwh_piv=D['cwh_piv'], bo=D['bo'])
    out['rows'] = events(D, A, B) if 'A' in PART else []
    if 'B' in PART:
        for k, p in V.items():
            P = dict(eng.DEF, **p)
            if D['u'] == 'U5': P.update(gate=False, sx=False, liqmin=5e6)
            out['pos_' + k], out['ev_' + k] = eng.lti(D, P)
    return D['sym'], out


def cboot(df, col, n=2000, seed=1):
    """mean and 95% interval, bootstrap by calendar month (overlapping events in one month move together)"""
    x = df[[col, 'date']].dropna()
    if len(x) < 5: return np.nan, np.nan, np.nan
    g = x.groupby(x.date.dt.to_period('M'))[col]; s = g.sum().values; k = g.count().values; m = len(s)
    rng = np.random.default_rng(seed); bs = []
    for _ in range(n):
        j = rng.integers(0, m, m); bs.append(s[j].sum() / k[j].sum())
    return x[col].mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def cdiff(df, col, k1, k2, n=2000, seed=1):
    x = df[df.kind.isin([k1, k2])][['kind', col, 'date']].dropna(); x['m'] = x.date.dt.to_period('M')
    a = x[x.kind == k1].groupby('m')[col].agg(['sum', 'count']); b = x[x.kind == k2].groupby('m')[col].agg(['sum', 'count'])
    M = a.join(b, how='outer', lsuffix='1', rsuffix='2').fillna(0).values; m = len(M); rng = np.random.default_rng(seed); bs = []
    for _ in range(n):
        Z = M[rng.integers(0, m, m)].sum(axis=0)
        if Z[1] > 0 and Z[3] > 0: bs.append(Z[0] / Z[1] - Z[2] / Z[3])
    d = x[x.kind == k1][col].mean() - x[x.kind == k2][col].mean()
    return d, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def partA(rows, name):
    df = pd.DataFrame(rows)
    if df.empty: print('no events'); return
    print(f'\n--- Part A {name}: events from the signal close, entry next open (returns in %, 95% interval by month)')
    out = []
    for kind in ('CWH', 'CWH_NV', 'BO', 'TREND'):
        d = df[df.kind == kind]; r = dict(kind=kind, events=len(d), stocks=d.sym.nunique())
        for k in KS:
            m, lo, hi = cboot(d, f'x{k}'); r[f'xs{k}'] = f'{m * 100:+.1f} [{lo * 100:+.1f},{hi * 100:+.1f}]' if not np.isnan(m) else ''
        r['r120'] = d['r120'].mean() * 100 if 'r120' in d else np.nan
        r['win120'] = (d['r120'] > 0).mean() * 100 if 'r120' in d else np.nan
        for f in ('f_piv10', 'f_hl60', 'f_8first', 'big50'):
            r[f] = d[f].dropna().astype(float).mean() * 100 if f in d and d[f].notna().any() else np.nan
        out.append(r)
    print(pd.DataFrame(out).round(1).to_string(index=False))
    for k1, k2 in (('CWH', 'BO'), ('CWH', 'TREND'), ('CWH_NV', 'BO'), ('CWH', 'CWH_NV')):
        s = '  '.join(f'x{k}: {d * 100:+.2f} [{lo * 100:+.2f},{hi * 100:+.2f}]' for k in KS for d, lo, hi in [cdiff(df, f'x{k}', k1, k2)])
        print(f'{k1} minus {k2}: {s}')
    return df


def legs(U, k):
    R = []; a, b = pd.Timestamp(A), pd.Timestamp(B)
    for sym, D in U.items():
        n = D['n']; adjf = D['adj'] / D['c']; o = D['o']; L = []
        for i, kk, why in D['ev_' + k]:
            if i + 1 >= n: break
            if kk != 'SELL': L.append(i); continue
            px = o[i + 1] * adjf[i + 1]
            R += [px / (o[j + 1] * adjf[j + 1]) - 1 for j in L if a <= D['idx'][j] <= b]; L = []
    r = np.array(R)
    return dict(legs=len(r), win=(r > 0).mean() * 100, avg=r.mean() * 100, med=np.median(r) * 100) if len(r) else dict(legs=0)


liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
for name, us in SETS:
    U = {}
    for u in us: U.update(pickle.load(open(f'{AU}/{u}.pkl', 'rb')))
    rows = []
    with Pool(4) as pl:
        for s, o in pl.imap_unordered(work, list(U.values()), chunksize=8): rows += o.pop('rows'); U[s].update(o)
    ss = port.stats(S.df.adj.pct_change().loc[A:B])
    print(f'\n===== {name}: {len(U)} stocks, {A} .. {B}   SPY: CAGR {ss["cagr"]:.1f}%  maxDD {ss["dd"]:.1f}%  Sharpe {ss["sharpe"]:.2f}', flush=True)
    if 'A' in PART:
        df = partA(rows, name)
        if df is not None: df.to_pickle(f'{AU}/r30_events_{name}.pkl')
    if 'B' not in PART: continue
    print(f'\n--- Part B {name}: pooled = hold every signal; s10 = 10 positions, median of {NS} seeds', flush=True)
    res = []
    for k in V:
        p = port.stats(port.pooled(U, cal, A, poskey='pos_' + k)[0].loc[:B])
        R = [port.slots(U, cal, A, K=10, evkey='ev_' + k, seed=sd, liq=liq, end=B)[0] for sd in range(NS)]
        st = pd.DataFrame([port.stats(x) for x in R]).median()
        ncw = sum(1 for D in U.values() for i, kk, w in D['ev_' + k] if w == 'CWH' and pd.Timestamp(A) <= D['idx'][i] <= pd.Timestamp(B))
        res.append(dict(variant=k, **legs(U, k), xentries=ncw, pool_cagr=p['cagr'], pool_dd=p['dd'], pool_sh=p['sharpe'],
                        s10_cagr=st.cagr, s10_dd=st.dd, s10_sh=st.sharpe))
        print(pd.DataFrame(res[-1:]).round(2).to_string(index=False, header=len(res) == 1), flush=True)
    t = pd.DataFrame(res).set_index('variant')
    for c_ in ('pool_cagr', 'pool_sh', 'pool_dd', 's10_cagr', 's10_dd', 's10_sh'): t['d_' + c_] = t[c_] - t[c_]['CUR']
    t['pass'] = (t.d_pool_sh >= 0) & (t.d_pool_cagr >= (-0.3 if PH in ('dev', 'val') else -0.5)) & \
                (t.d_s10_cagr >= (0 if PH in ('dev', 'val') else -0.5)) & (t.d_s10_dd >= -1)
    if PH == 'u5': t['pass'] = (t.d_s10_cagr >= 0) & (t.d_s10_sh >= 0)
    print('\ndifference to CUR'); print(t[[c for c in t if c.startswith('d_')] + ['pass']].round(2).to_string(), flush=True)
