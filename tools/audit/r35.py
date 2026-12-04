# Round 35: the paper's work orders (plan: PREREG.md "Round 35", committed before this ran).
# Usage (cwd = backtest data folder, after build.py wrote AU_DIR/U*.pkl and fetch_earn.py wrote earn.json):
#   python3 r35.py AU_DIR run          per-stock work for all variants + event studies -> AU_DIR/r35_*.pkl
#   python3 r35.py AU_DIR devval       Part A and Part B on DEV and VAL only
#   python3 r35.py AU_DIR test         TEST (open once), stock-set check, 0.40% stress, SPA / PBO / DSR, calibration family
import sys, os, pickle, json, itertools, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port, wy_fsm
from multiprocessing import Pool

AU, PH = sys.argv[1], sys.argv[2]
UNIV = ('U40', 'U330', 'U3', 'U4')
SPL = dict(DEV=('2008-01-01', '2017-12-31'), VAL=('2018-01-01', '2021-12-31'), TEST=('2022-01-01', '2026-11-25'))
SLICE = {'2008': ('2008-01-01', '2008-12-31'), '2020': ('2020-01-01', '2020-12-31'), '2022': ('2022-01-01', '2022-12-31')}
START = '2008-01-01'
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
FAM = ['S6A', 'S6B', 'S18', 'S9W', 'R10', 'E12', 'X11', 'K15A', 'K15B', 'K16A', 'K16B', 'K16C', 'D17', 'Z19A', 'Z19B', 'B20']
CAL = ['F1', 'F2', 'F5', 'F6', 'G2', 'G3']          # round 29 family for the gate calibration
SLOTV = ['CUR', 'S6A', 'S6B', 'S18', 'S9W', 'R10', 'E12', 'K16A', 'B20']   # variants without partial sales: 10-slot model too
S = eng.Spy(); SPYDF = S.df
EARN = json.load(open('earn.json')) if os.path.exists('earn.json') else {}


def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().values


def run_flag(cond):
    """number of consecutive True values ending at each bar"""
    out = np.zeros(len(cond), int); k = 0
    for i, f in enumerate(cond):
        k = k + 1 if f else 0; out[i] = k
    return out


def sized(pos, size):
    """fix each position's size at its first bar: pos x size[entry bar]"""
    out = pos.copy(); f = 1.0
    for i in range(len(pos)):
        if pos[i] > 0 and (i == 0 or pos[i - 1] == 0): f = size[i] if np.isfinite(size[i]) else 1.0
        out[i] = pos[i] * f
    return out


def r_trade(o, c, adjf, i, stop, hold=60):
    """R of a trade entered at the open after bar i with a close-based stop, else out at the hold-th close"""
    n = len(c)
    if i + 1 >= n or not np.isfinite(stop): return np.nan
    e = o[i + 1]
    if e <= stop: return np.nan
    for j in range(i + 1, min(i + hold + 1, n)):
        if c[j] < stop:
            x = o[j + 1] if j + 1 < n else c[j]; return (x - e) / (e - stop)
        if j == i + hold: return (c[j] - e) / (e - stop)
    return np.nan


def work(D):
    rng = np.random.default_rng(zlib.crc32(D["sym"].encode()))
    n = D['n']; idx = D['idx']; o, h, l, c, v = D['o'], D['h'], D['l'], D['c'], D['v']; s200 = D['s200']
    spc = SPYDF.close.reindex(idx).ffill().values; rs = c / spc
    ws = wy_fsm.detect(o, h, l, c, v, rs); ww = wy_fsm.weekly(idx, o, h, l, c, v, rs)
    E = ws['E']; a14 = ws['atr']; pc = np.r_[np.nan, c[:-1]]
    ok = D['qok'] & ~D['qbad']
    with np.errstate(invalid='ignore', divide='ignore'):
        D['x6a'] = E['SPRING'] & ok; D['xs6'] = ws['spring_low'] - 0.1 * a14
        D['x6b'] = E['SPRING'] & (c > s200)
        D['x18'] = D['x6a'] & ws['thrust'] & ws['rshl']
        D['x9w'] = ww['E']['SPRING'] & ok; D['xs9'] = ww['spring_low'] - 0.1 * ww['atr_w']
        r14 = eng.rsi(c, 14); m3 = pd.Series(r14).shift(1).rolling(3).min().values
        D['t_r10'] = (m3 >= 38) & (m3 <= 45) & (c > pc) & (c > s200) & ~D['gapb']
        e50, e200 = ema(c, 50), ema(c, 200); e200p = np.r_[np.full(20, np.nan), e200[:-20]]
        D['tr_e'] = (c > e200) & (e50 > e200) & (e200 > e200p) & (c >= D['hi52'] * 0.75) & ~np.isnan(s200)
        # earnings bars
        ed = EARN.get(D['sym']) or []
        eb = np.searchsorted(idx.values, pd.to_datetime(ed).values) if ed else np.array([], int)
        eb = eb[eb < n]; near = np.zeros(n, bool); soon = np.zeros(n, bool)
        for b in eb:
            near[max(b - 1, 0):b + 2] = True; soon[max(b - 5, 0):b] = True
        D['k15'] = (c / pc - 1 >= 0.10) & ~near; D['v20'] = soon
        e21, e8 = ema(c, 21), ema(c, 8)
        a21 = run_flag(c > e21); D['k16'] = (c < e21) & (np.r_[0, a21[:-1]] >= 35)
        a8 = run_flag(c > e8); touch = (l <= e8) & (c > e8); tc = np.zeros(n, int); k = 0
        for i in range(n):
            k = (k + int(touch[i])) if c[i] > e8[i] else 0; tc[i] = k
        D['k16c'] = (c < e8) & (np.r_[0, a8[:-1]] >= 35) & (np.r_[0, tc[:-1]] >= 3)
        top = E['BC'] | E['UTAD']; hh = pd.Series(h); rr = pd.Series(r14)
        d17 = top & (hh.rolling(21).max().values > hh.shift(21).rolling(40).max().values) & (rr.rolling(21).max().values < rr.shift(21).rolling(40).max().values)
        D['d17'] = d17
        rv60 = pd.Series(c).pct_change().rolling(60).std().values * np.sqrt(252)
        sz_a = np.minimum(1.0, 0.30 / rv60); sz_b = np.minimum(1.0, 0.16 / D['rv21'])
        # round 29 calibration family inputs
        atrp = D['atr'] / c; ext = c / s200 - 1
        D['v_vol'] = atrp > 0.027; D['v_ext'] = ext > 0.19
    V = {'CUR': {}, 'S6A': dict(xbuy='x6a', xstop='xs6', xfree=True, xgrace=True), 'S6B': dict(xbuy='x6b', xstop='xs6'),
         'S18': dict(xbuy='x18', xstop='xs6', xfree=True, xgrace=True), 'S9W': dict(xbuy='x9w', xstop='xs9', xfree=True, xgrace=True),
         'R10': dict(trigkey='t_r10'), 'E12': dict(trendkey='tr_e'), 'X11': dict(half_trend=True),
         'K15A': dict(trimkey='k15', trimfrac=0.10), 'K15B': dict(trimkey='k15', trimfrac=0.20),
         'K16A': dict(xsell='k16'), 'K16B': dict(stopkey='k16'), 'K16C': dict(stopkey='k16c'), 'D17': dict(halfkey='d17'),
         'Z19A': {}, 'Z19B': {}, 'B20': dict(veto='v20'),
         'F1': dict(veto='v_vol'), 'F2': dict(veto='v_ext'), 'F5': dict(nostarter=True), 'F6': dict(noadd=True),
         'G2': dict(init=2.0, maxinit=0.10), 'G3': dict(be=3.0)}
    out = dict(sym=D['sym'], u=D['u'], idx=idx, o=o, c=c, adj=D['adj'], n=n, va=D['va'])
    for k, p in V.items():
        pos, ev = eng.lti(D, dict(eng.DEF, **p))
        if k == 'Z19A': pos = sized(pos, sz_a)
        if k == 'Z19B': pos = sized(pos, sz_b)
        out['pos_' + k] = pos.astype(np.float32)
        if k in SLOTV or k in ('Z19A', 'Z19B'): out['ev_' + k] = ev
        if k in ('CUR', 'S6A', 'S6B', 'S18', 'S9W', 'R10', 'K16A', 'B20', 'E12'):
            out['tr_' + k] = [dict(t, u=D['u']) for t in eng.trades_from(dict(D, sym=D['sym']), pos, ev, cost=0.0007)]
    out['size_a'] = sz_a; out['size_b'] = sz_b
    p_rnd = []
    zone = c > s200; f = D['trig'][zone].mean() if zone.any() else 0
    for sd in range(5):
        r = np.random.default_rng(sd * 7919 + zlib.crc32(D["sym"].encode()) % 1000)
        D['t_rnd'] = (r.random(n) < f) & zone
        p_rnd.append(eng.lti(D, dict(eng.DEF, trigkey='t_rnd'))[0].astype(np.float32))
    out['pos_RND'] = p_rnd
    # Part A rows
    adjf = D['adj'] / c; rows = []
    spa = SPYDF.adj.reindex(idx).ffill().values; spo = (SPYDF.open * SPYDF.adj / SPYDF.close).reindex(idx).ffill().values
    trend_up = D['s50'] > s200

    def fwd(i):
        if i + 1 >= n: return None
        e = o[i + 1] * adjf[i + 1]; se = spo[i + 1]; r = {}
        for H in (20, 60, 120):
            j = i + H
            r['x%d' % H] = (D['adj'][j] / e - spa[j] / se) * 100 if j < n else np.nan
        r['loss20'] = float(l[i + 1:min(i + 121, n)].min() <= 0.8 * o[i + 1]) if i + 120 < n else np.nan
        return r
    elig = np.where(~np.isnan(s200) & ~np.isnan(a14))[0]
    for frame, EE in (('D', E), ('W', ww['E'])):
        for k in wy_fsm.EV:
            for i in np.where(EE[k])[0]:
                f_ = fwd(i)
                if f_ is None: continue
                Rr = np.nan
                if k == 'SPRING': Rr = r_trade(o, c, adjf, i, (ws['spring_low'][i] - 0.1 * a14[i]) if frame == 'D' else (ww['spring_low'][i] - 0.1 * ww['atr_w'][i]))
                if k == 'LPS' and frame == 'D': Rr = r_trade(o, c, adjf, i, ws['lps_low'][i] - 0.1 * a14[i])
                rows.append(dict(sym=D['sym'], u=D['u'], frame=frame, ev=k, date=idx[i], up=bool(trend_up[i]), R=Rr,
                                 thrust=bool(ws['thrust'][i]) if frame == 'D' else bool(ww['thrust'][i]),
                                 rshl=bool(ws['rshl'][i]) if frame == 'D' else bool(ww['rshl'][i]), **f_))
                same = elig[trend_up[elig] == trend_up[i]]
                for j in rng.choice(same, size=min(3, len(same)), replace=False) if len(same) else []:
                    g = fwd(j)
                    if g is not None: rows.append(dict(sym=D['sym'], u=D['u'], frame=frame, ev='CTRL_' + k, date=idx[j], up=bool(trend_up[j]), R=np.nan, thrust=False, rshl=False, **g))
    # random-range control for spring R: random bars >= 20 bars into a valid accumulation range
    cand = np.where((ws['in_rng'] == 1) & (ws['rng_age'] >= 20))[0]
    nsp = int(E['SPRING'].sum())
    for i in rng.choice(cand, size=min(len(cand), 3 * max(nsp, 1)), replace=False) if len(cand) else []:
        f_ = fwd(i)
        if f_ is None: continue
        rows.append(dict(sym=D['sym'], u=D['u'], frame='D', ev='RANGE_CTRL', date=idx[i], up=bool(trend_up[i]),
                         R=r_trade(o, c, adjf, i, ws['rng_bot'][i] - 0.1 * a14[i]), thrust=False, rshl=False, **f_))
    out['rows'] = rows
    # Part A2: month-end phase samples
    me = np.where(D['me'] & ~np.isnan(s200))[0]; ph = []
    for i in me:
        if i + 252 >= n: break
        ph.append(dict(date=idx[i], u=D['u'], up=bool(trend_up[i]), W=int(D['W'][i]),
                       x12=(D['adj'][i + 252] / D['adj'][i] - spa[i + 252] / spa[i]) * 100, loss=float(c[i + 1:i + 253].min() <= 0.8 * c[i])))
    out['ph'] = ph
    out['ranges'] = [dict(r, sym=D['sym'], start=str(idx[r['start']].date()), end=str(idx[r['end']].date())) for r in ws['log']]
    return out


def load_all():
    return pickle.load(open(f'{AU}/r35_out.pkl', 'rb'))


def pooled_r(O, key, start=START, cost=0.0007, sub=None):
    U = {}
    for s, x in O.items():
        if sub and x['u'] not in sub: continue
        pos = x[key] if not isinstance(key, tuple) else x[key[0]][key[1]]
        U[s] = dict(idx=x['idx'], o=x['o'], c=x['c'], adj=x['adj'], pos=pos)
    return port.pooled(U, SPYDF.index, start, cost=cost)


def st(r, a, b):
    x = port.stats(r.loc[a:b]); return dict(cagr=x['cagr'], sh=x['sharpe'], dd=x['dd'])


def trade_stats(T):
    if not len(T): return {}
    r = T.ret.values; w = r[r > 0]; srt = np.sort(r)[::-1]; k = max(1, int(round(len(r) * 0.05)))
    lo, hi = port.boot_ci(r, T.eout.dt.to_period('M').astype(str).values)
    return dict(trades=len(r), win=(r > 0).mean() * 100, avg=r.mean() * 100, ci=f'{lo * 100:+.2f}..{hi * 100:+.2f}',
                top5=srt[:k].sum() / r.sum() * 100 if r.sum() > 0 else np.nan, med_bars=T.bars.median())


def cluster_ci(x, d):
    x = np.asarray(x, float); m = ~np.isnan(x)
    if m.sum() < 5: return np.nan, np.nan, np.nan
    lo, hi = port.boot_ci(x[m], pd.to_datetime(np.asarray(d)[m]).to_period('M').astype(str))
    return x[m].mean(), lo, hi


def part_a(R, PH_, splits):
    R = R.copy(); R['split'] = pd.cut(R.date, [pd.Timestamp('1900'), pd.Timestamp('2017-12-31'), pd.Timestamp('2021-12-31'), pd.Timestamp('2100')], labels=['DEV', 'VAL', 'TEST'])
    R = R[R.date >= START]
    for frame in ('D', 'W'):
        print(f'\n--- A1 event study, {"daily" if frame == "D" else "weekly"} frame: 60-bar return minus SPY (%), 95% CI by month; 20%-loss rate; control = random bars, same stock and trend state ---')
        rows = []
        for sp in splits:
            g = R[(R.split == sp) & (R.frame == frame)]
            for k in wy_fsm.EV:
                e = g[g.ev == k]; ct = g[g.ev == 'CTRL_' + k]
                if len(e) < 5: continue
                m, lo, hi = cluster_ci(e.x60, e.date); mc = ct.x60.mean()
                rows.append(dict(split=sp, ev=k, n=len(e), x20=e.x20.mean(), x60=m, ci60=f'{lo:+.1f}..{hi:+.1f}', x120=e.x120.mean(),
                                 loss20=e.loss20.mean() * 100, ctrl_x60=mc, ctrl_loss20=ct.loss20.mean() * 100, diff60=m - mc))
        print(pd.DataFrame(rows).round(2).to_string(index=False))
    print('\n--- A1 spring and LPS in R (stop under the low, 60-bar time exit) vs random bars >= 20 bars into a valid range ---')
    rows = []
    for sp in splits:
        g = R[R.split == sp]
        for name, e in (('SPRING daily', g[(g.ev == 'SPRING') & (g.frame == 'D')]), ('SPRING weekly', g[(g.ev == 'SPRING') & (g.frame == 'W')]),
                        ('SPRING + thrust + RS HL', g[(g.ev == 'SPRING') & (g.frame == 'D') & g.thrust & g.rshl]),
                        ('LPS daily', g[(g.ev == 'LPS') & (g.frame == 'D')]), ('RANGE_CTRL', g[g.ev == 'RANGE_CTRL'])):
            m, lo, hi = cluster_ci(e.R, e.date)
            rows.append(dict(split=sp, what=name, n=int(e.R.notna().sum()), meanR=m, ci=f'{lo:+.2f}..{hi:+.2f}', winR=(e.R > 0).mean() * 100 if len(e) else np.nan))
        ctrl = g[g.ev == 'RANGE_CTRL'].R.dropna().values; sp_ = g[(g.ev == 'SPRING') & (g.frame == 'D')]
        if len(ctrl) and sp_.R.notna().sum() > 5:
            rng = np.random.default_rng(3); x = sp_.R.dropna().values
            d = [rng.choice(x, len(x)).mean() - rng.choice(ctrl, len(ctrl)).mean() for _ in range(2000)]
            rows.append(dict(split=sp, what='SPRING minus RANGE_CTRL', n=len(x), meanR=x.mean() - ctrl.mean(), ci=f'{np.percentile(d, 2.5):+.2f}..{np.percentile(d, 97.5):+.2f}', winR=np.nan))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    for nm, (a, b) in SLICE.items():
        g = R[(R.date >= a) & (R.date <= b) & (R.frame == 'D')]
        print(f'slice {nm}: ' + ', '.join(f'{k} n={int((g.ev == k).sum())} x60={g[g.ev == k].x60.mean():+.1f} vs ctrl {g[g.ev == "CTRL_" + k].x60.mean():+.1f}' for k in ('SC', 'SPRING', 'SOS', 'BC', 'UTAD', 'SOW') if (g.ev == k).sum()))
    print('\n--- A2 phase within trend state: 12-month return minus SPY (%) and 20%-loss rate; gap = Distribution+Markdown minus Markup+Accumulation, t clustered by month ---')
    P = PH_.copy(); P['split'] = pd.cut(P.date, [pd.Timestamp('1900'), pd.Timestamp('2017-12-31'), pd.Timestamp('2021-12-31'), pd.Timestamp('2100')], labels=['DEV', 'VAL', 'TEST'])
    P = P[P.date >= START]; rows = []
    for sp in splits:
        for up in (True, False):
            g = P[(P.split == sp) & (P.up == up)]; g = g.assign(bad=g.W >= 3)
            m = g.groupby([g.date, 'bad']).x12.mean().unstack()
            if True not in m or False not in m: continue
            d = (m[True] - m[False]).dropna(); t = d.mean() / (d.std() / np.sqrt(len(d))) if len(d) > 2 else np.nan
            ml = g.groupby([g.date, 'bad']).loss.mean().unstack(); dl = (ml[True] - ml[False]).dropna()
            rows.append(dict(split=sp, trend='SMA50>SMA200' if up else 'SMA50<SMA200', n_bad=int(g.bad.sum()), n_good=int((~g.bad).sum()),
                             x12_bad=g[g.bad].x12.mean(), x12_good=g[~g.bad].x12.mean(), gap=d.mean(), t=t,
                             loss_bad=g[g.bad].loss.mean() * 100, loss_good=g[~g.bad].loss.mean() * 100, loss_gap_t=dl.mean() / (dl.std() / np.sqrt(len(dl))) if len(dl) > 2 else np.nan))
    print(pd.DataFrame(rows).round(2).to_string(index=False))


def part_b(O, splits, cost=0.0007, fam=FAM):
    base = pooled_r(O, 'pos_CUR', cost=cost)[0]
    rnd = [pooled_r(O, ('pos_RND', k), cost=cost)[0] for k in range(5)]
    rows = []; Rs = {'CUR': base}
    for k in fam:
        r = pooled_r(O, 'pos_' + k, cost=cost)[0]; Rs[k] = r
    for k in ['CUR'] + fam + ['RND']:
        row = dict(variant=k)
        for sp in splits:
            a, b = SPL[sp]
            x = st(Rs[k], a, b) if k != 'RND' else pd.DataFrame([st(r, a, b) for r in rnd]).median().to_dict()
            row.update({f'{sp}_cagr': x['cagr'], f'{sp}_sh': x['sh'], f'{sp}_dd': x['dd']})
        rows.append(row)
    t = pd.DataFrame(rows).set_index('variant')
    for sp in splits:
        c0 = t.loc['CUR']
        t[f'{sp}_ok'] = (t[f'{sp}_sh'] >= c0[f'{sp}_sh'] - 1e-9) & (t[f'{sp}_cagr'] >= c0[f'{sp}_cagr'] - 0.5) & (t[f'{sp}_dd'] >= c0[f'{sp}_dd'] - 3)
    return t, Rs


def slot_table(O, splits, keys=SLOTV, seeds=5):
    liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
    U = {s: dict(idx=x['idx'], o=x['o'], c=x['c'], adj=x['adj'], n=x['n'], va=x['va'], **{('ev_' + k): x['ev_' + k] for k in keys + ['Z19A', 'Z19B']},
                 size_a=x['size_a'], size_b=x['size_b']) for s, x in O.items()}
    rows = []
    for k in keys + ['Z19A', 'Z19B']:
        ek = 'ev_' + k; sz = None
        if k == 'Z19A': sz = lambda D, i: float(D['size_a'][i]) if np.isfinite(D['size_a'][i]) else 1.0
        if k == 'Z19B': sz = lambda D, i: float(D['size_b'][i]) if np.isfinite(D['size_b'][i]) else 1.0
        R = [port.slots(U, SPYDF.index, START, K=10, evkey=ek, seed=sd, liq=liq, size=sz)[0] for sd in range(seeds)]
        row = dict(variant=k)
        for sp in splits:
            a, b = SPL[sp]; x = pd.DataFrame([st(r, a, b) for r in R]).median()
            row.update({f'{sp}_cagr': x.cagr, f'{sp}_sh': x.sh, f'{sp}_dd': x.dd})
        rows.append(row); print(pd.DataFrame(rows[-1:]).round(2).to_string(index=False, header=len(rows) == 1), flush=True)


def gates(Rs, fam, label):
    from arch.bootstrap import SPA
    from scipy.stats import norm, skew, kurtosis
    M = pd.DataFrame(Rs).loc[START:].fillna(0)
    spa = SPA(-M['CUR'].values, -M[fam].values, block_size=10, reps=2000, bootstrap='stationary', seed=35); spa.compute()
    print(f'\n--- gates, {label} family ({len(fam)} variants, 2008-2026 daily pooled returns) ---')
    print('Hansen SPA p (no variant beats CUR): consistent %.3f, lower %.3f, upper %.3f' % (spa.pvalues['consistent'], spa.pvalues['lower'], spa.pvalues['upper']))
    # PBO by CSCV, 16 blocks, Sharpe
    X = M[['CUR'] + fam].values; T, N = X.shape; S_ = 16; bl = np.array_split(np.arange(T), S_)
    s1 = np.array([X[b].sum(0) for b in bl]); s2 = np.array([(X[b] ** 2).sum(0) for b in bl]); nb = np.array([len(b) for b in bl])
    lam = []
    for comb in itertools.combinations(range(S_), S_ // 2):
        ins = np.zeros(S_, bool); ins[list(comb)] = True
        def sh(m):
            n_ = nb[m].sum(); mu = s1[m].sum(0) / n_; var = s2[m].sum(0) / n_ - mu ** 2; return mu / np.sqrt(var)
        si, so = sh(ins), sh(~ins); best = np.argmax(si); rank = (so < so[best]).sum() / (N - 1)   # 0 = worst OOS, 1 = best
        w = min(max(rank, 1e-6), 1 - 1e-6); lam.append(np.log(w / (1 - w)))
    pbo = (np.array(lam) <= 0).mean()
    print('PBO (CSCV, 16 blocks, %d splits): %.3f' % (len(lam), pbo))
    srs = M[fam].mean() / M[fam].std(); v = srs.var(); n_ = len(fam); g = 0.5772156649
    sr0 = np.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_) + g * norm.ppf(1 - 1 / (n_ * np.e)))
    rows = []
    for k in fam:
        x = M[k].values; sr = x.mean() / x.std(); sk = skew(x); ku = kurtosis(x, fisher=False)
        dsr = norm.cdf((sr - sr0) * np.sqrt(T - 1) / np.sqrt(1 - sk * sr + (ku - 1) / 4 * sr ** 2))
        one = SPA(-M['CUR'].values, -M[[k]].values, block_size=10, reps=1000, bootstrap='stationary', seed=35); one.compute()
        rows.append(dict(variant=k, sharpe_ann=sr * np.sqrt(252), DSR=dsr, spa_p_alone=one.pvalues['consistent']))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    return spa.pvalues['consistent'], pbo


if __name__ == '__main__':
    if PH == 'run':
        O = {}
        for u in UNIV:
            U = pickle.load(open(f'{AU}/{u}.pkl', 'rb'))
            with Pool(4) as pl:
                for x in pl.imap_unordered(work, list(U.values()), chunksize=4): O[x['sym']] = x
            print(u, len(U), flush=True)
        pickle.dump(O, open(f'{AU}/r35_out.pkl', 'wb'))
        pd.DataFrame([r for x in O.values() for r in x['ranges']]).to_csv(f'{AU}/r35_ranges.csv', index=False)
        print('saved', len(O))
    else:
        O = load_all()
        R = pd.DataFrame([r for x in O.values() for r in x['rows']]); PH_ = pd.DataFrame([r for x in O.values() for r in x['ph']])
        splits = ['DEV', 'VAL'] if PH == 'devval' else ['TEST']
        Rg = pd.DataFrame([r for x in O.values() for r in x['ranges']])
        print('ranges logged: %d; end reasons: %s' % (len(Rg), Rg.why.value_counts().to_dict()))
        part_a(R, PH_, splits)
        print('\n--- B: pooled model (decides), 0.07% a side; ok = Sharpe >= CUR, CAGR >= CUR - 0.5, DD <= CUR + 3 ---')
        t, Rs = part_b(O, splits)
        print(t.round(2).to_string())
        print('\n--- B: trade statistics, entries in these splits (pooled engine, 0.07%) ---')
        T = {k: pd.DataFrame([tr for x in O.values() for tr in x.get('tr_' + k, [])]) for k in ('CUR', 'S6A', 'S6B', 'S18', 'S9W', 'R10', 'K16A', 'B20', 'E12')}
        rows = []
        for sp in splits:
            a, b = SPL[sp]
            for k, d in T.items():
                if len(d): rows.append(dict(split=sp, variant=k, **trade_stats(d[(d.ein >= a) & (d.ein <= b)])))
        print(pd.DataFrame(rows).round(2).to_string(index=False))
        for nm, (a, b) in SLICE.items():
            if (PH == 'devval') == (nm != '2022'):
                print(f'slice {nm}: ' + ', '.join(f'{k} {port.stats(Rs[k].loc[a:b])["cagr"]:+.1f}%' for k in ['CUR'] + FAM))
        print('\n--- B: 10-slot model (reported), median of 5 seeds, 0.10% a side ---')
        slot_table(O, splits)
        if PH == 'test':
            print('\n--- TEST by stock set (pooled) ---')
            rows = []
            for u in UNIV:
                base = st(pooled_r(O, 'pos_CUR', sub=[u])[0], *SPL['TEST'])
                for k in FAM:
                    x = st(pooled_r(O, 'pos_' + k, sub=[u])[0], *SPL['TEST'])
                    rows.append(dict(u=u, variant=k, cagr=x['cagr'], d_cagr=x['cagr'] - base['cagr'], d_sh=x['sh'] - base['sh'], d_dd=x['dd'] - base['dd'],
                                     ok=(x['sh'] >= base['sh']) and (x['cagr'] >= base['cagr'] - 0.5) and (x['dd'] >= base['dd'] - 3)))
            r = pd.DataFrame(rows); print(r.round(2).to_string(index=False)); print(r.groupby('variant').ok.sum())
            print('\n--- item 22: 0.40% a side, all splits ---')
            t4, _ = part_b(O, ['DEV', 'VAL', 'TEST'], cost=0.004)
            print(t4.round(2).to_string())
            Rall = dict(Rs)
            for sp in ('DEV', 'VAL'):
                pass
            # gates on the full 2008-2026 series (positions are full-history runs; slicing only changes the window)
            gates({k: Rs[k] for k in ['CUR'] + FAM}, FAM, 'round 35')
            Rc = {'CUR': Rs['CUR'], **{k: pooled_r(O, 'pos_' + k)[0] for k in CAL}}
            gates(Rc, CAL, 'calibration (round 29)')
