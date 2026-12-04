# Round 35: causal Wyckoff range detector (paper Section 3.2 + the round 35 spec in PREREG.md, item 23).
# Every event is dated at its CONFIRMATION bar: nothing here reads a bar after the one it is evaluating.
#   detect(o, h, l, c, v, rs=None) -> dict of per-bar arrays + the range log
#   weekly(df, rs=None)            -> the same detector on Friday bars, mapped to the first daily bar after that week
import numpy as np, pandas as pd

K = 3  # pivot bars each side


def _rma(x, n):
    out = np.full(len(x), np.nan); i0 = 0
    while i0 < len(x) and np.isnan(x[i0]): i0 += 1
    if i0 + n > len(x): return out
    s = np.nanmean(x[i0:i0 + n]); out[i0 + n - 1] = s; a = 1.0 / n
    for i in range(i0 + n, len(x)):
        s = a * x[i] + (1 - a) * s; out[i] = s
    return out


EV = ('SC', 'AR', 'ST', 'SPRING', 'TEST', 'SOS', 'LPS', 'BC', 'UTAD', 'SOW')


def detect(o, h, l, c, v, rs=None):
    n = len(c); S = pd.Series
    pc = np.r_[np.nan, c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
    atr = _rma(tr, 14)
    with np.errstate(invalid='ignore', divide='ignore'):
        va = S(v).rolling(50).mean().values; rvol = v / va
        spread = h - l; clv = np.where(spread > 0, (c - l) / np.where(spread > 0, spread, 1), 0.5)
        s50 = S(c).rolling(50).mean().values; s50p = np.r_[np.full(20, np.nan), s50[:-20]] if n > 20 else np.full(n, np.nan)
        lo50c = S(c).rolling(50).min().values; hi50c = S(c).rolling(50).max().values
        hi20 = S(h).rolling(20).max().values; lo20 = S(l).rolling(20).min().values
        down = (c < s50) & (s50 < s50p); up = (c > s50) & (s50 > s50p)
        sc_c = down & ((c <= lo50c) | (c <= hi20 - 3 * atr)) & (spread >= 2 * atr) & (rvol >= 2.5)
        bc_c = up & ((c >= hi50c) | (c >= lo20 + 3 * atr)) & (spread >= 2 * atr) & (rvol >= 2.5)
    E = {k: np.zeros(n, bool) for k in EV}
    spring_low = np.full(n, np.nan); lps_low = np.full(n, np.nan); utad_high = np.full(n, np.nan)
    thrust = np.zeros(n, bool); rshl = np.zeros(n, bool); in_rng = np.zeros(n, np.int8)    # 1 acc range, 2 dist range
    rng_bot = np.full(n, np.nan); rng_age = np.full(n, -1)
    log = []
    R = None; pend = []                    # pending climaxes: (kind, bar)
    post = None                            # after an SOS: LPS watch
    zz_dir = 0; zz_ext = np.nan; zz_ext_i = 0; waves = []      # completed down-waves (size in ATR)
    last_spring = None
    for i in range(n):
        a = atr[i]
        if np.isnan(a) or np.isnan(va[i]): continue
        # zigzag on closes (Weis waves), reversal 2 ATR
        if zz_dir == 0: zz_dir, zz_ext, zz_ext_i = 1, c[i], i
        elif zz_dir == 1:
            if c[i] > zz_ext: zz_ext, zz_ext_i = c[i], i
            elif c[i] < zz_ext - 2 * a: zz_dir, zz_top, zz_ext, zz_ext_i = -1, zz_ext, c[i], i
        else:
            if c[i] < zz_ext: zz_ext, zz_ext_i = c[i], i
            elif c[i] > zz_ext + 2 * a:
                waves.append((zz_top - zz_ext) / a); zz_dir, zz_ext, zz_ext_i = 1, c[i], i
        # (2) open spring / UT window
        if R is not None and R['ar'] is not None:
            age = i - R['start']
            if R['win'] is None and age >= 20 and R['valid']:
                if R['kind'] == 'acc' and R['bot'] - 1.5 * a <= l[i] < R['bot'] - 0.1 * a: R['win'] = dict(s=i, ext=l[i], a=a)
                if R['kind'] == 'dist' and R['top'] + 0.1 * a < h[i] <= R['top'] + 1.5 * a: R['win'] = dict(s=i, ext=h[i], a=a)
            W = R['win']
            if W is not None:
                if R['kind'] == 'acc':
                    W['ext'] = min(W['ext'], l[i])
                    if W['ext'] < R['bot'] - 1.5 * W['a']: R['win'] = None
                    elif c[i] > R['bot'] and clv[i] >= 0.4:
                        E['SPRING'][i] = True; spring_low[i] = W['ext']; R['win'] = None; R['springs'] += 1
                        thrust[i] = len(waves) >= 2 and waves[-1] < waves[-2]
                        if rs is not None and not np.isnan(rs[i]): rshl[i] = rs[np.argmin(l[W['s']:i + 1]) + W['s']] > rs[R['clim_i']]
                        last_spring = (i, W['ext'], v[np.argmin(l[W['s']:i + 1]) + W['s']])
                    elif i - W['s'] >= 2: R['win'] = None
                else:
                    W['ext'] = max(W['ext'], h[i])
                    if W['ext'] > R['top'] + 1.5 * W['a']: R['win'] = None
                    elif c[i] < R['top'] and clv[i] <= 0.6:
                        E['UTAD'][i] = True; utad_high[i] = W['ext']; R['win'] = None; R['springs'] += 1
                    elif i - W['s'] >= 2: R['win'] = None
        # (3) SOS / SOW
        if R is not None and R['ar'] is not None:
            if c[i] > R['top'] + 0.25 * a and spread[i] >= 1.2 * a and rvol[i] >= 1.5 and clv[i] >= 2 / 3:
                E['SOS'][i] = True
                if R['kind'] == 'acc': post = dict(s=i, bot=R['bot'], mid=(R['top'] + R['bot']) / 2, hi=h[i], done=False)
                R['end'] = (i, 'SOS'); log.append(R); R = None
            elif c[i] < R['bot'] - 0.25 * a and spread[i] >= 1.2 * a and rvol[i] >= 1.5 and clv[i] <= 1 / 3:
                E['SOW'][i] = True; R['end'] = (i, 'SOW'); log.append(R); R = None
        # (4) invalidation
        if R is not None and R['ar'] is not None and R['win'] is None:
            out = c[i] > R['top'] + 0.5 * a or c[i] < R['bot'] - 0.5 * a
            R['out'] = R['out'] + 1 if out else 0
            seg = c[R['clim_i']:i + 1]; inside = ((seg >= R['bot']) & (seg <= R['top'])).mean()
            if R['out'] >= 2: R['end'] = (i, 'invalid: broke out'); log.append(R); R = None
            elif i - R['start'] >= 15 and inside < 0.8: R['end'] = (i, 'invalid: containment'); log.append(R); R = None
            elif i - R['start'] >= 15: R['valid'] = True
        # (5) pivots confirmed on this bar
        p = i - K
        if p >= K:
            win = slice(p - K, p + K + 1)
            ph = h[p] >= h[win].max(); pl = l[p] <= l[win].min()
            if R is not None and R['ar'] is None:
                if R['start'] + 3 <= p <= R['start'] + 15:
                    if R['kind'] == 'acc' and ph and h[p] >= R['ext'] + 1.5 * atr[p]: R['ar'] = p; R['top'] = h[p]; R['bot'] = R['ext']
                    if R['kind'] == 'dist' and pl and l[p] <= R['ext'] - 1.5 * atr[p]: R['ar'] = p; R['bot'] = l[p]; R['top'] = R['ext']
                    if R['ar'] is not None:
                        E['AR'][i] = True
                        if not (1.5 * a <= R['top'] - R['bot'] <= 0.25 * c[i]): R['end'] = (i, 'invalid: width'); log.append(R); R = None
                if R is not None and R['ar'] is None and i > R['start'] + 18: R['end'] = (i, 'no AR'); log.append(R); R = None
            elif R is not None and R['kind'] == 'acc' and pl and p > R['ar']:
                if abs(l[p] - R['ext']) <= 0.5 * atr[p] and v[p] <= 0.7 * R['cv'] and spread[p] <= 0.7 * R['csp']: E['ST'][i] = True
            if pl and last_spring is not None and 0 < p - last_spring[0] <= 10 and l[p] > last_spring[1] and v[p] <= 0.6 * last_spring[2]:
                E['TEST'][i] = True; last_spring = None
            if post is not None:
                post['hi'] = max(post['hi'], h[i])
                if i - post['s'] > 30 or post['done']: post = None
                elif pl and p > post['s'] and l[p] > post['mid'] and rvol[p] < 1 and (post['hi'] - l[p]) <= 0.5 * (post['hi'] - post['bot']):
                    E['LPS'][i] = True; lps_low[i] = l[p]; post['done'] = True
        # (6) new climaxes (CLV confirmation on the bar or the next 2)
        if sc_c[i]: pend.append(('acc', i))
        if bc_c[i]: pend.append(('dist', i))
        keep = []
        for kind, s in pend:
            ok = clv[i] >= 0.4 if kind == 'acc' else clv[i] <= 0.6
            if ok:
                if R is None or R['win'] is None:
                    if R is not None: R['end'] = (i, 'replaced'); log.append(R)
                    ext = l[s:i + 1].min() if kind == 'acc' else h[s:i + 1].max()
                    R = dict(kind=kind, start=i, clim_i=s, ext=ext, cv=v[s], csp=spread[s], ar=None, top=np.nan, bot=np.nan,
                             win=None, out=0, valid=False, springs=0, end=None)
                    E['SC' if kind == 'acc' else 'BC'][i] = True
            elif i - s < 2: keep.append((kind, s))
        pend = keep
        if R is not None and R['ar'] is not None:
            in_rng[i] = 1 if R['kind'] == 'acc' else 2; rng_bot[i] = R['bot'] if R['kind'] == 'acc' else R['top']
            rng_age[i] = i - R['start'] if R['valid'] else -1
    if R is not None: R['end'] = (n - 1, 'open'); log.append(R)
    return dict(E=E, spring_low=spring_low, lps_low=lps_low, utad_high=utad_high, thrust=thrust, rshl=rshl, atr=atr,
                in_rng=in_rng, rng_bot=rng_bot, rng_age=rng_age,
                log=[dict(kind=r['kind'], start=r['start'], climax=r['clim_i'], ar=r['ar'], top=r['top'], bot=r['bot'],
                          springs=r['springs'], end=r['end'][0], why=r['end'][1]) for r in log])


def weekly(idx, o, h, l, c, v, rs=None):
    """detector on Friday bars; each event is moved to the first daily bar after the week that confirmed it"""
    df = pd.DataFrame(dict(o=o, h=h, l=l, c=c, v=v), index=idx)
    w = df.resample('W-FRI').agg(dict(o='first', h='max', l='min', c='last', v='sum')).dropna()
    rsw = None
    if rs is not None: rsw = pd.Series(rs, index=idx).resample('W-FRI').last().reindex(w.index).values
    R = detect(w.o.values, w.h.values, w.l.values, w.c.values, w.v.values, rsw)
    pos = np.searchsorted(idx.values, (w.index + pd.Timedelta(days=1)).values)     # first daily bar after the week
    n = len(idx); out = dict(E={k: np.zeros(n, bool) for k in EV}, spring_low=np.full(n, np.nan), thrust=np.zeros(n, bool),
                             rshl=np.zeros(n, bool), atr_w=np.full(n, np.nan))
    for j, p in enumerate(pos):
        if p >= n: continue
        for k in EV:
            if R['E'][k][j]: out['E'][k][p] = True
        if R['E']['SPRING'][j]:
            out['spring_low'][p] = R['spring_low'][j]; out['thrust'][p] = R['thrust'][j]; out['rshl'][p] = R['rshl'][j]; out['atr_w'][p] = R['atr'][j]
    return out
