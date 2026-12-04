# Independent audit engine (Dec 2026). Written from pine/long_term_investor_v2.pine, NOT from tools/backtest/sysim.py.
# Differences from the repo's backtest, on purpose:
#   * signals are computed on split-adjusted, NOT dividend-adjusted prices (what a TradingView chart and the local app show);
#     the repo's backtest computed them on dividend-adjusted prices
#   * returns include dividends (Yahoo adjclose) and every order fills at the NEXT OPEN
#   * the only thing reused from the repo is the SEC 10-K parser (qscore.fy_table / qscore.daily) for the business points
import json, os, sys, glob, pickle
import numpy as np, pandas as pd

BT = os.environ.get('LTI_BT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backtest'))
U5DIR = os.environ.get('LTI_U5', os.path.join(BT, 'u5'))
GL = {'U40': ['data/*.json'], 'U330': ['sectors/*/*.json'], 'U3': ['r3/*/*.json'], 'U4': ['r4/*/*.json']}


def load(path):
    r = json.load(open(path))['chart']['result'][0]
    if 'timestamp' not in r: return None
    q = r['indicators']['quote'][0]
    df = pd.DataFrame({k: q[k] for k in ('open', 'high', 'low', 'close', 'volume')},
                      index=pd.to_datetime(r['timestamp'], unit='s').normalize(), dtype=float)
    adj = r['indicators'].get('adjclose', [{}])[0].get('adjclose')
    df['adj'] = adj if adj is not None else df['close']
    df = df[~df.index.duplicated(keep='last')]
    df = df.dropna()
    df = df[(df.close > 0) & (df.open > 0) & (df.volume >= 0)]
    df.attrs['type'] = r['meta'].get('instrumentType')
    return df


def quality_report(df):
    """data-integrity counters for one instrument"""
    o, h, l, c = df.open, df.high, df.low, df.close
    gaps = pd.Series(df.index[1:] - df.index[:-1]).dt.days
    ret = c.pct_change().abs()
    return dict(bars=len(df), first=str(df.index[0].date()), last=str(df.index[-1].date()),
                bad_hl=int(((h < np.maximum(o, c) * 0.999) | (l > np.minimum(o, c) * 1.001)).sum()),
                zero_vol=int((df.volume == 0).sum()), gap_gt7d=int((gaps > 7).sum()), jump_gt50=int((ret > 0.5).sum()))


def rma(x, n):
    """Wilder average as TradingView ta.rma: seeded with the SMA of the first n values"""
    out = np.full(len(x), np.nan)
    i0 = 0
    while i0 < len(x) and np.isnan(x[i0]): i0 += 1
    if i0 + n > len(x): return out
    s = x[i0:i0 + n].mean(); out[i0 + n - 1] = s; a = 1.0 / n
    for i in range(i0 + n, len(x)):
        s = a * x[i] + (1 - a) * s; out[i] = s
    return out


def rsi(c, n):
    d = np.diff(c, prepend=np.nan)
    u = rma(np.where(d > 0, d, 0.0) + d * 0, n); dn = rma(np.where(d < 0, -d, 0.0) + d * 0, n)
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.where(dn == 0, 100.0, 100 - 100 / (1 + u / dn)) + u * 0


class Spy:
    """SPY context computed on SPY's own calendar: 200 SMA regime, follow-through day, 12-1 momentum, vol, 21-day vol"""
    def __init__(self, path=None):
        b = load(path or os.path.join(BT, 'data', 'SPY.json')); self.df = b
        c = b.close.values; v = b.volume.values; n = len(c)
        s200 = b.close.rolling(200).mean().values
        hi = b.close.rolling(252).max().values
        reg = np.ones(n, bool); on = True; cnt = 0
        ftd = np.zeros(n, bool); fon = False; low = np.nan; d = -1; corr = False
        for i in range(n):
            if not np.isnan(s200[i]):
                cnt = cnt + 1 if c[i] < s200[i] * 0.98 else 0
                if cnt >= 3: on = False
                elif c[i] > s200[i]: on = True
            reg[i] = on
            if i > 0 and not np.isnan(hi[i]):
                if c[i] <= hi[i] * 0.93: corr = True
                if corr:
                    if np.isnan(low) or c[i] < low:
                        low = c[i]; d = 0; fon = False
                    elif d >= 0:
                        if d == 0 and c[i] > c[i - 1]: d = 1
                        elif d >= 1: d += 1
                        if d >= 4 and c[i] / c[i - 1] - 1 >= 0.0125 and v[i] > v[i - 1] and not fon: fon = True
                if c[i] >= hi[i]:
                    corr = False; low = np.nan; d = -1; fon = False
            ftd[i] = fon
        r = b.close.pct_change()
        self.t = pd.DataFrame(dict(reg=reg, ftd=ftd, live=reg | ftd, mom=(b.close.shift(21) / b.close.shift(252) - 1).values,
                                   vol=r.rolling(252).std(ddof=0).values, rv21=(r.rolling(21).std() * np.sqrt(252)).values,
                                   c=c, s200=s200), index=b.index)

    def on(self, idx):
        return self.t.reindex(idx, method='ffill')


DEF = dict(thr=0.65, avoid=0.40, leader=True, lnear=0.10, lstay=0.10, lowdata=True, gate=True, regime=True, ftd=True,
           rsi2=10, rsi4=25, d7=True, ibs=0.25, gap=0.05, wait=20, atr=20, init=3.0, maxinit=0.15, trail=10.0, tbuf=0.02,
           tdays=2, me=True, sx=True, sdays=5, wyck=True, wylen=40, wyvol=1.5, wydnup=1.3)


def indicators(df, S, fund=None, P=DEF):
    """every per-bar input of the Pine state machine. fund = (fundPts, fundMax, corePts, coreMax) arrays or None"""
    o, h, l, c, v = (df[k].values for k in ('open', 'high', 'low', 'close', 'volume'))
    n = len(c); cs = df.close
    D = dict(n=n, idx=df.index, o=o, h=h, l=l, c=c, v=v, adj=df.adj.values)
    s50 = cs.rolling(50).mean().values; s200 = cs.rolling(200).mean().values
    hi52 = df.high.rolling(252).max().values; lo52 = df.low.rolling(252).min().values
    pc = np.roll(c, 1); pc[0] = np.nan
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
    atr = rma(tr, P['atr'])
    sp = S.on(df.index)
    with np.errstate(invalid='ignore', divide='ignore'):
        mom = np.concatenate([np.full(252, np.nan), c[231:n - 21] / c[:n - 252] - 1]) if n > 252 else np.full(n, np.nan)
        momOk = np.where(np.isnan(sp.mom.values), mom > 0, mom > sp.mom.values) & ~np.isnan(mom)
        vol = cs.pct_change().rolling(252).std(ddof=0).values
        q = momOk * 2 + (c > s200) * 1 + (vol < sp.vol.values * 1.5) * 1
        qm = (~np.isnan(mom)) * 2 + (~np.isnan(s200)) * 1 + (~np.isnan(vol) & ~np.isnan(sp.vol.values)) * 1
        if fund is None: fp = fm = cp = cm = np.zeros(n)
        else: fp, fm, cp, cm = fund
        score = np.where(fm + qm > 0, (fp + q) / np.maximum(fm + qm, 1), np.nan)
        core = np.where(cm > 0, cp / np.maximum(cm, 1), np.nan)
        lowd = (fm < 6) if P['lowdata'] else np.zeros(n, bool)
        lead = momOk & (c >= hi52 * (1 - P['lnear'])) & (core >= 0.5) & P['leader']
        leadH = momOk & (c >= hi52 * (1 - max(P['lnear'], P['lstay']))) & (core >= 0.5) & P['leader']
        if P['gate']:
            qok = lowd | (score >= P['thr']) | lead; qhold = lowd | (score >= P['thr']) | leadH
            exq = np.where(np.isnan(core), score, core); qbad = ~lowd & (exq < P['avoid'])
        else:
            qok = qhold = np.ones(n, bool); qbad = np.zeros(n, bool)
        s200p = np.roll(s200, 20); s200p[:20] = np.nan
        s200up = s200 > s200p
        trend = (c > s200) & (s50 > s200) & s200up & (c >= hi52 * 0.75)
        r2 = rsi(c, 2); r4 = rsi(c, 4)
        ibs = np.where(h == l, 0.5, (c - l) / np.where(h == l, 1, h - l))
        d7 = c <= cs.rolling(7).min().values
        gapb = np.abs(o / pc - 1) > P['gap']
        zone = (c > s200) & ((r2 <= P['rsi2']) | (r4 < P['rsi4']) | (d7 & P['d7']))
        trig = zone & (ibs <= P['ibs']) & ~gapb
        va = df.volume.rolling(50).mean().values
        rh = df.high.rolling(P['wylen']).max().shift(1).values; rl = df.low.rolling(P['wylen']).min().shift(1).values
        up = (df.volume * (cs > cs.shift())).rolling(20).sum().values; dn = (df.volume * (cs < cs.shift())).rolling(20).sum().values
        big = v > va * P['wyvol']
        wu = (c > s200) & (s50 > s200) & s200up; wd = (c < s200) & (s50 < s200) & ~s200up & ~np.isnan(s200p)
    # Wyckoff phase machine (Pine lines 265-298)
    W = np.zeros(n, np.int8); wy = 0; last = -10 ** 9
    for i in range(n):
        if h[i] >= hi52[i]: last = i
        if np.isnan(s200[i]): continue
        C = c[i]
        if wy == 0: wy = 2 if wu[i] else 4 if wd[i] else (3 if C > (hi52[i] + lo52[i]) / 2 else 1)
        elif wy == 1:
            if C > rh[i] and big[i] and C > s200[i]: wy = 2
            elif wu[i]: wy = 2
            elif wd[i] and C < rl[i]: wy = 4
        elif wy == 2:
            if wd[i]: wy = 4
            elif C < s200[i] or (C < s50[i] and dn[i] > up[i] * P['wydnup'] and i - last <= 120): wy = 3
        elif wy == 3:
            if C < rl[i] and big[i]: wy = 4
            elif wd[i]: wy = 4
            elif wu[i] and C > rh[i]: wy = 2
        else:
            if not wd[i] and C > s50[i]: wy = 2 if wu[i] else 1
        W[i] = wy
    # month-end check bar (Pine isME / meCheck)
    idx = df.index; dow = idx.dayofweek.values
    nxt = idx + pd.to_timedelta(np.where(dow == 4, 3, np.where(dow == 5, 2, 1)), unit='D')
    isme = nxt.month.values != idx.month.values
    mo = idx.month.values; newm = np.concatenate([[False], mo[1:] != mo[:-1]]); pme = np.concatenate([[False], isme[:-1]])
    me = isme | (newm & ~pme)
    reg = (sp.live.values if P['ftd'] else sp.reg.values) if P['regime'] else np.ones(n, bool)
    reg = np.where(pd.isna(reg), True, reg).astype(bool)
    D.update(s50=s50, s200=s200, hi52=hi52, lo52=lo52, atr=atr, r2=r2, r4=r4, ibs=ibs, trig=trig, trend=trend, W=W, me=me, reg=reg,
             qok=qok, qhold=qhold, qbad=qbad, score=score, core=core, va=va, rv21=sp.rv21.values, mom=mom, gapb=gapb, d7=d7,
             block=np.isin(W, (3, 4)) & P['wyck'], spy_live=sp.live.values)
    return D


def lti(D, P=DEF):
    """Pine state machine (lines 349-445). Returns target position at each close (0 / 0.5 / 1) and the event list."""
    n = D['n']; c = D['c']; s50 = D['s50']; s200 = D['s200']; atr = D['atr']
    trig = D['trig']; trend = D['trend']; reg = D['reg']; block = D['block']; qok = D['qok']; qhold = D['qhold']; qbad = D['qbad']; me = D['me']
    pos = np.zeros(n); ev = []; e1 = bool(P.get('e1')); entry = np.nan
    if e1:
        s50p = np.roll(s50, 20); s50p[:20] = np.nan
        trend = (c > s200) & (s50 > s50p)
    lq = P.get('liqmin')
    # round-29 research options (all off by default): veto = D key of a bool array that blocks BUY / starter / ADD on that bar,
    # trigkey = D key of another trigger array, nostarter, noadd, tstop = N (sell at bar N after entry if close < entry),
    # be = k (once close >= entry + k x ATR at entry, the stop is at least the entry price)
    veto = D[P['veto']] if P.get('veto') else np.zeros(n, bool)
    if P.get('trigkey'): trig = D[P['trigkey']]
    nost = bool(P.get('nostarter')); noadd = bool(P.get('noadd')); tstop = P.get('tstop'); be = P.get('be'); ebar = 0; eatr = np.nan
    # round-30 options (off by default): xbuy = D key of an extra breakout entry (full BUY when flat or armed),
    # xonly = no pullback / starter / ADD entries at all, xstop = D key of a stop level used by an xbuy entry (stop = the higher one)
    xbuy = D[P['xbuy']] if P.get('xbuy') else None; xonly = bool(P.get('xonly')); xstop = D[P['xstop']] if P.get('xstop') else None
    if xonly: noadd = True
    # round-31 options (off by default): xsell = D key of a bool array that forces a SELL ('ZONE') while in a position,
    # xfree = an xbuy entry needs only "not in a position" and the market regime (no SMA 200 / quality / Wyckoff check)
    xsell = D[P['xsell']] if P.get('xsell') else None; xfree = bool(P.get('xfree'))
    # round-35 options (off by default): xgrace = for an xbuy entry the SMA 200 trend exit starts only after a close above
    # the SMA 200; trendkey = D key of another SETUP trend array; half_trend = the month-end trend exit sells half, the rest
    # goes at the stop or the next month-end trend exit; trimkey / trimfrac = sell that fraction of the position on a bar
    # where D[trimkey] is True; halfkey = sell half once per position when D[halfkey] is True; stopkey = raise the stop to
    # that bar's low when D[stopkey] is True. Partial sales change pos only (no event), so trades_from ignores them.
    if P.get('trendkey'): trend = D[P['trendkey']]
    xgrace = bool(P.get('xgrace')); htr = bool(P.get('half_trend'))
    trk = D[P['trimkey']] if P.get('trimkey') else None; trf = P.get('trimfrac', 0.1)
    hk = D[P['halfkey']] if P.get('halfkey') else None; sk = D[P['stopkey']] if P.get('stopkey') else None
    grace = False; halved = False; khalf = False; cut = False   # cut: a partial sale happened, so no ADD tops it up again
    state = 0; arm = 0; stop = hic = np.nan; lastbuy = -10 ** 9; below = 0; lowq = 0; pu = 0.0
    for i in range(n):
        if np.isnan(s200[i]):
            continue
        lowq = lowq + 1 if qbad[i] else 0
        below = below + 1 if c[i] < s200[i] else 0
        buy = starter = xb = False
        if state != 2 and xfree and xbuy is not None and xbuy[i] and reg[i] and (lq is None or (c[i] >= 5 and D['va'][i] * c[i] >= lq)):
            buy = xb = True
        elif state != 2 and xbuy is not None and xbuy[i] and reg[i] and qok[i] and not qbad[i] and c[i] > s200[i] and (e1 or not block[i]) \
                and (lq is None or (c[i] >= 5 and D['va'][i] * c[i] >= lq)):
            buy = xb = True
        elif state == 2:
            hic = max(hic, c[i])
            tm = 5.0 if P.get('x4') and c[i] >= entry * 1.3 else P['trail']
            stop = max(stop, hic - tm * atr[i])
            if be and c[i] >= entry + be * eatr: stop = max(stop, entry)
            sh = c[i] < stop or (P.get('x3') and D['W'][i] >= 3 and c[i] < s50[i]) or (tstop and i - ebar == tstop and c[i] < entry)
            if sk is not None and sk[i]: stop = max(stop, D['l'][i])
            if grace and c[i] > s200[i]: grace = False
            tb = (me[i] or not P['me']) and (c[i] < s200[i] * (1 - P['tbuf']) or below >= P['tdays']) and not grace
            if tb and htr and not halved and not (c[i] < stop):
                halved = True; cut = True; pu *= 0.5; tb = False
            sb = P['sx'] and lowq >= P['sdays']
            zs = xsell is not None and bool(xsell[i])
            if sh or tb or sb or zs:
                ev.append((i, 'SELL', 'STOP' if sh else 'TREND' if tb else 'SCORE' if sb else 'ZONE')); state = 0; pu = 0.0
            elif trk is not None and trk[i]: pu *= (1 - trf); cut = True
            elif hk is not None and hk[i] and not khalf: pu *= 0.5; khalf = True; cut = True
            elif pu < 1 and not cut and not noadd and not veto[i] and trig[i] and reg[i] and (e1 or not block[i]) and c[i] > s50[i] and qhold[i] and i - lastbuy >= 10:
                ev.append((i, 'ADD', '')); lastbuy = i; pu = 1.0
        elif state == 1:
            if c[i] < s200[i] or (s50[i] < s200[i] and not e1) or qbad[i] or not qhold[i] or not reg[i] or (block[i] and not e1):
                state = 0
            elif xonly: state = 0
            elif trig[i] and not veto[i]: buy = True
            elif i - arm >= P['wait'] and not nost and not veto[i]: starter = True
        else:
            if not xonly and trend[i] and qok[i] and not qbad[i] and reg[i] and (e1 or not block[i]) and (lq is None or (c[i] >= 5 and D['va'][i] * c[i] >= lq)):
                state = 1; arm = i
        if buy or starter:
            lowq = 0; state = 2; pu = 1.0 if buy else 0.5; hic = c[i]; entry = c[i]; ebar = i; eatr = atr[i]
            grace = xgrace and xb; halved = False; khalf = False; cut = False
            stop = max(c[i] - P['init'] * atr[i], c[i] * (1 - P['maxinit'])); lastbuy = i
            if xb and xstop is not None and not np.isnan(xstop[i]): stop = max(stop, xstop[i])
            ev.append((i, 'BUY' if buy else 'HALF', 'CWH' if xb else ''))
        pos[i] = pu
    return pos, ev


def fund_arrays(sym, df):
    """business points from the repo's SEC 10-K parser (the one reused component). Needs cwd = the backtest data folder."""
    import qscore
    try:
        R = pickle.load(open(f'sec/f/{sym}.pkl', 'rb')); d = qscore.fy_table(R, sym)
    except FileNotFoundError:
        return None
    b = pd.DataFrame({'close': df.close})
    return tuple(np.asarray(x, float) for x in qscore.daily(d, b, df.close))


def files(u):
    if u == 'U5': return sorted(glob.glob(os.path.join(U5DIR, '*.json')))
    return sorted(p for g in GL[u] for p in glob.glob(os.path.join(BT, g)) if not p.endswith('SPY.json'))


def trades_from(D, pos, ev, cost=0.001, px=None):
    """round trips with next-open fills, dividends included. cost = per side (commission + slippage)."""
    o = D['o']; adjf = D['adj'] / D['c']; n = D['n']; T = []; legs = []
    for i, k, why in ev:
        j = i + 1
        if j >= n: break
        p = o[j] * adjf[j]
        if k in ('BUY', 'HALF', 'ADD'):
            if px is not None and i in px:
                if px[i] is None: continue
                p = px[i] * adjf[j]
            legs.append((j, p, 0.5 if k in ('HALF', 'ADD') else 1.0))
        else:
            if not legs: continue
            w = sum(x[2] for x in legs); ret = sum(x[2] * (p * (1 - cost) / (x[1] * (1 + cost)) - 1) for x in legs) / w
            T.append(dict(sym=D.get('sym'), ein=D['idx'][legs[0][0]], eout=D['idx'][j], ret=ret, bars=j - legs[0][0], why=why, w=w)); legs = []
    return T
