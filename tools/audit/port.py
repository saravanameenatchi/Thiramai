# Independent portfolio accounting for the audit. Two models:
#   pooled(...)  the repo's model (equal weight across everything held, at least 10 slots) but with next-open fills + dividends
#   slots(...)   what one investor can do: at most K positions, each bought with equity/K, cash earns nothing, orders at the
#                next open, cost per side; when more BUYs than free slots the pick is random (seeded) or by a rank key
import numpy as np, pandas as pd


def stats(r):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / 252
    if len(r) < 20: return dict(cagr=np.nan, dd=np.nan, sharpe=np.nan, sortino=np.nan)
    neg = r[r < 0]
    return dict(cagr=(eq.iloc[-1] ** (1 / y) - 1) * 100, dd=(eq / eq.cummax() - 1).min() * 100,
                sharpe=r.mean() / r.std() * np.sqrt(252), sortino=r.mean() / neg.std() * np.sqrt(252) if len(neg) > 1 else np.nan)


def frames(U, cal, poskey='pos'):
    C = {}; O = {}; P = {}
    for s, D in U.items():
        f = D['adj'] / D['c']
        C[s] = pd.Series(D['adj'], index=D['idx']); O[s] = pd.Series(D['o'] * f, index=D['idx']); P[s] = pd.Series(D[poskey], index=D['idx'])
    C = pd.DataFrame(C).reindex(cal); O = pd.DataFrame(O).reindex(cal); P = pd.DataFrame(P).reindex(cal).fillna(0)
    return O, C, P


def pooled(U, cal, start, cost=0.0007, poskey='pos', fill='open', minslots=10):
    O, C, P = frames(U, cal, poskey)
    P1 = P.shift(1).fillna(0); P2 = P.shift(2).fillna(0)
    rcc = C.pct_change(fill_method=None); ron = (O / C.shift(1) - 1).where(O.notna(), rcc); rid = (C / O - 1).where(O.notna(), 0)
    n = (P1 > 0).sum(axis=1).clip(lower=minslots); turn = (P1 - P2).abs().sum(axis=1) / n
    g = (P1 * rcc.fillna(0)).sum(axis=1) / n if fill == 'close' else (P2 * ron.fillna(0) + P1 * rid.fillna(0)).sum(axis=1) / n
    return (g - cost * turn).loc[start:], (P1 > 0).sum(axis=1).loc[start:]


def slots(U, cal, start, K=10, cost=0.001, evkey='ev', seed=0, rank=None, liq=None, end=None, late=None, size=None):
    """U[s]: idx, o, c, adj, ev=[(bar, kind, why)], optional rank array (higher = preferred). Returns daily returns, trade log."""
    rng = np.random.default_rng(seed)
    cal = cal[(cal >= pd.Timestamp(start))]
    if end is not None: cal = cal[cal <= pd.Timestamp(end)]
    lim = {}
    orders = {}                                  # execution date -> list of (sym, kind, signal bar)
    px = {}
    for s, D in U.items():
        idx = D['idx']; f = D['adj'] / D['c']
        px[s] = (pd.Series(D['o'] * f, index=idx), pd.Series(D['adj'], index=idx))
        pxo = D.get(evkey + '_px') or {}
        for i, k, why in D[evkey]:
            if i + 1 < D['n']: orders.setdefault(idx[i + 1], []).append((s, k, i, why))
            if i in pxo: lim[(s, i)] = None if pxo[i] is None else pxo[i] * f[i + 1]
    Od = {s: v[0].reindex(cal).values for s, v in px.items()}; Cd = {s: v[1].reindex(cal).ffill().values for s, v in px.items()}
    back = set()                                 # names sold only because of RISK OFF: bought back first at RISK ON
    cash = 1.0; held = {}; eqs = []; log = []; prev_eq = 1.0; skipped = 0; taken = 0
    for t, day in enumerate(cal):
        od = orders.get(day, [])
        for s, k, i, why in od:                   # sells first
            if k == 'SELL' and why != 'RISK': back.discard(s)
            if k == 'SELL' and s in held:
                sh, cost_in, d0 = held.pop(s); p = Od[s][t]
                if np.isnan(p): p = Cd[s][t]
                if why == 'RISK': back.add(s)
                cash += sh * p * (1 - cost); log.append(dict(sym=s, ein=d0, eout=day, ret=sh * p * (1 - cost) / cost_in - 1, why=why))
        buys = [x for x in od if x[1] in ('BUY', 'HALF', 'ADD')]
        cand = []
        for s, k, i, why in buys:
            D = U[s]
            if k == 'ADD':
                if s in held:
                    p = Od[s][t]; amt = min(0.5 * prev_eq / K * (size(D, i) if size else 1.0), cash)
                    if amt > 0 and not np.isnan(p):
                        sh, ci, d0 = held[s]; held[s] = (sh + amt / (p * (1 + cost)), ci + amt, d0); cash -= amt
                continue
            if s in held: continue
            if liq is not None and not liq(D, i): continue
            cand.append((s, k, i, why))
        free = K - len(held)
        if cand:
            if rank is None: rng.shuffle(cand)
            else: cand.sort(key=lambda x: -rank(U[x[0]], x[2]))
            cand.sort(key=lambda x: 0 if (x[3] == 'BACK' and x[0] in back) else 1)      # stable: own names first
            skipped += max(0, len(cand) - free); taken += min(len(cand), max(free, 0))
            for s, k, i, why in cand[:max(free, 0)]:
                back.discard(s)
                p = Od[s][t]
                if (s, i) in lim:
                    p = lim[(s, i)]
                    if p is None: continue        # limit order not filled
                if np.isnan(p): continue
                amt = min((1.0 if k == 'BUY' else 0.5) * prev_eq / K * (size(U[s], i) if size else 1.0), cash)
                if amt <= 0: continue
                held[s] = (amt / (p * (1 + cost)), amt, day); cash -= amt
        if late is not None and len(held) < K and t > 0:
            # free slot: buy a name the model already holds, close within 5% above its model entry, most recent entry first
            pool = []
            for s, L in late.items():
                if s in held: continue
                j = L['pos'].get(cal[t - 1])
                if j is not None and j[0] > 0 and j[2] <= j[1] * 1.05 and j[2] >= 5: pool.append((-j[3], s, j[0]))
            pool.sort()
            for _, s, w in pool[:K - len(held)]:
                p = Od[s][t]
                if np.isnan(p): continue
                amt = min(w * prev_eq / K, cash)
                if amt <= 0: break
                held[s] = (amt / (p * (1 + cost)), amt, day); cash -= amt
        eq = cash + sum(sh * Cd[s][t] for s, (sh, ci, d0) in held.items())
        eqs.append(eq); prev_eq = eq
    e = pd.Series(eqs, index=cal); r = e.pct_change().fillna(e.iloc[0] - 1)
    return r, pd.DataFrame(log), dict(skipped=skipped, taken=taken)


def boot_ci(x, by=None, n=2000, seed=1):
    """bootstrap 95% CI of the mean; clustered by `by` (e.g. exit month) when given"""
    rng = np.random.default_rng(seed); x = np.asarray(x, float)
    if by is None:
        m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    else:
        g = pd.Series(x).groupby(np.asarray(by)); sums = g.sum().values; cnt = g.count().values; k = len(sums); m = []
        for _ in range(n):
            j = rng.integers(0, k, k); m.append(sums[j].sum() / cnt[j].sum())
    return np.percentile(m, 2.5), np.percentile(m, 97.5)
