# Swing candidates SW1..SW5 (see PREREG.md). Signals at the close, orders at the next open.
import numpy as np, pandas as pd
def swing_events(D, rule, stop=None, liqmin=10e6):
    c, h, l, o, v = D['c'], D['h'], D['l'], D['o'], D['v']; n = D['n']; cs = pd.Series(c)
    s5 = cs.rolling(5).mean().values; s20 = cs.rolling(20).mean().values; sd20 = cs.rolling(20).std(ddof=0).values
    s200, s50, r2, ibs, va = D['s200'], D['s50'], D['r2'], D['ibs'], D['va']
    ph = np.roll(h, 1); ph[0] = np.nan; pc = np.roll(c, 1); pc[0] = np.nan
    with np.errstate(invalid='ignore'):
        liq = (c >= 5) & (va * c >= liqmin)
        if rule == 'SW1': ent = (c > s200) & (r2 <= 10); ex = c > s5; mx = 10
        elif rule == 'SW2': ent = (c > s200) & (s50 > s200) & D['trig'] & D['reg']; ex = (c > ph) | (r2 > 70); mx = 7
        elif rule == 'SW3':
            dn = c < pc; d3 = dn & np.roll(dn, 1) & np.roll(dn, 2)
            ent = (c > s200) & d3 & (ibs <= 0.20); ex = c > ph; mx = 5
        elif rule == 'SW4': ent = (c < s200) & (r2 <= 5) & (c <= s20 - 2.5 * sd20); ex = c > s5; mx = 10
        elif rule == 'SW5':
            hh = pd.Series(h).rolling(20).max().shift(1).values
            below = pd.Series((c < s200).astype(float)).rolling(60).max().values > 0
            ent = (c > hh) & (v >= 1.5 * va) & ((s50 < s200) | below) & ~np.isnan(s200); ex = c < s20; mx = 40
        lim = None
        if rule in ('SW6', 'SW7', 'SW8', 'SW9', 'SW10'):
            ent = (c > s200) & (r2 <= (5 if rule == 'SW6' else 10)); ex = c > s5; mx = 10
            if rule in ('SW8', 'SW10'): ent = ent & D['qok'] & ~D['qbad'] & D['reg']
            lim = c - (1.0 if rule in ('SW9', 'SW10') else 0.5) * D['atr']
        ent = ent & liq & ~np.isnan(s200)
    ev = []; px = {}; i = 0; inpos = False; e = -1; ep = np.nan
    while i < n - 1:
        if not inpos:
            if ent[i]:
                if lim is None: ev.append((i, 'BUY', '')); inpos = True; e = i + 1; ep = o[i + 1]
                else:
                    L = lim[i]; f = o[i + 1] if o[i + 1] <= L else L if l[i + 1] < L else None
                    ev.append((i, 'BUY', '')); px[i] = f
                    if f is not None: inpos = True; e = i + 1; ep = f
        elif i >= e:
            bars = i - e + 1
            if ex[i] or bars >= mx or (stop is not None and c[i] < ep * (1 - stop)):
                ev.append((i, 'SELL', 'X' if ex[i] else 'TIME' if bars >= mx else 'STOP')); inpos = False
        i += 1
    return ev, px
