# Round 30: cup-with-handle detector (rules from O'Neil, "How to Make Money in Stocks"), written BEFORE any result was seen.
# Causal: everything is decided at the close of the breakout bar t from bars <= t. Fills are at the next open.
#
# At bar t (breakout day):
#   right lip R   = highest high of bars t-25 .. t-5 (so the handle is 4 .. 24 bars long); pivot P = high[R]
#   handle        = bars R+1 .. t-1: every high below P; handle low >= middle of the cup; handle depth 3% .. 15% below P
#   breakout      = close[t] > P (first close above P since R, because the handle highs are below P)
#   left lip L    = the latest bar j in R-300 .. R-30 with high >= 0.95 x P, then the highest high of j-10 .. j;
#                   high[L] <= 1.10 x P (the right side recovered to within about 10% of the left lip)
#   right side    = bars R-29 .. R-1 all have high <= P (R is the top of the right side)
#   cup           = bars L+1 .. R-1; bottom B = lowest low; depth = 1 - low[B] / high[L] in 12% .. 40%
#   U shape       = B in the middle 20% .. 80% of the cup, and >= 30% of cup closes in the lower half of the cup
#   prior uptrend = high[L] >= 1.30 x lowest low of the 250 bars before L
#   volume        = volume[t] >= 1.4 x 50-day average volume (of the bars before t)   ('cwh'; 'cwh_nv' = without this check)
# Control 'bo'   = plain breakout: first close above the highest high of the prior 130 bars, volume >= 1.4 x average.
import numpy as np


def detect(D):
    h, l, c, v = D['h'], D['l'], D['c'], D['v']; n = D['n']
    va = D['va']; vap = np.concatenate([[np.nan], va[:-1]])
    cwh = np.zeros(n, bool); cwh_nv = np.zeros(n, bool); hlow = np.full(n, np.nan); piv = np.full(n, np.nan)
    info = {}
    with np.errstate(invalid='ignore'):
        volok = v >= 1.4 * vap
    for t in range(60, n):
        if t - 25 < 0: continue
        w = h[t - 25:t - 4]
        R = t - 25 + int(np.argmax(w)); P = h[R]
        if not c[t] > P: continue
        hb = h[R + 1:t]
        if len(hb) < 4 or hb.max() >= P: continue
        if R - 30 < 1: continue
        if h[max(0, R - 29):R].max() > P: continue
        a = max(0, R - 300); win = h[a:R - 29]                      # bars a .. R-30
        idx = np.nonzero(win >= 0.95 * P)[0]
        if len(idx) == 0: continue
        j = a + int(idx[-1]); L = max(0, j - 10) + int(np.argmax(h[max(0, j - 10):j + 1]))
        if h[L] > 1.10 * P or R - L < 30: continue
        cl = l[L + 1:R]; B = L + 1 + int(np.argmin(cl)); lowB = l[B]
        depth = 1 - lowB / h[L]
        if not 0.12 <= depth <= 0.40: continue
        fr = (B - L) / (R - L)
        if not 0.2 <= fr <= 0.8: continue
        mid = lowB + 0.5 * (P - lowB)
        if (c[L + 1:R] < mid).mean() < 0.30: continue
        hl = l[R + 1:t].min()
        if hl < mid or not 0.03 <= 1 - hl / P <= 0.15: continue
        if L < 20: continue
        if h[L] < 1.30 * l[max(0, L - 250):L].min(): continue
        cwh_nv[t] = True; cwh[t] = bool(volok[t]); hlow[t] = hl; piv[t] = P
        info[t] = (L, B, R)
    with np.errstate(invalid='ignore'):
        hh = np.full(n, np.nan)
        from numpy.lib.stride_tricks import sliding_window_view as sw
        if n > 131: hh[130:] = sw(h, 130).max(axis=1)[:n - 130]    # max of bars t-130 .. t-1
        new = c > hh; prev = np.concatenate([[False], new[:-1]])
        bo = new & ~prev & volok
    D.update(cwh=cwh, cwh_nv=cwh_nv, cwh_hlow=hlow, cwh_piv=piv, bo=bo)
    D['cwh_info'] = info
    return D
