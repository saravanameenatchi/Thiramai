# Round 37 data-snooping gates: Hansen SPA (stationary block bootstrap), CSCV PBO (16 blocks), Deflated Sharpe Ratio.
# Pure NumPy implementation (zero pandas/arch dependency).
# Usage: python3 tools/audit/r37_gates.py /tmp/bt/r37_daily.csv

import sys, csv, math, itertools
import numpy as np


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p):
    # Beasley-Springer-Moro approximation (accurate to ~1e-9)
    a = [-3.969683028665376e+01,  2.209460984245205e+02, -2.759285104469687e+02,
          1.383577518672690e+02, -3.066479806614716e+01,  2.506628277459239e+00]
    b = [-5.447609879822406e+01,  1.615858368580409e+02, -1.556989798598866e+02,
          6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00,  4.374664141464968e+00,  2.938163982698783e+00]
    d = [ 7.784695709041462e-03,  3.224671290700398e-01,  2.445134137142996e+00,
          3.754408661907416e+00]
    pl, ph = 0.02425, 1.0 - 0.02425
    if p < pl:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
    if p <= ph:
        q = p - 0.5; r = q * q
        return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)


def load_csv(path):
    with open(path) as f:
        r = list(csv.reader(f))
    cols = r[0][1:]
    data = np.array([[float(x) for x in row[1:]] for row in r[1:]], dtype=np.float64)
    return cols, data


def hansen_spa(base, alts, block_size=10, reps=2000, seed=37):
    """Hansen (2005) consistent SPA p-value via Politis-Romano stationary bootstrap.
    Tests H0: max_k E[alt_k - base] <= 0 (no alternative beats baseline)."""
    d = alts - base[:, None]  # T x M, positive = alt beats base
    T, M = d.shape
    mu = d.mean(axis=0)
    # HAC-like variance via block means
    sd = d.std(axis=0, ddof=1)
    sd = np.where(sd > 1e-12, sd, 1e-12)
    t_obs = np.max(np.sqrt(T) * mu / sd)
    if t_obs <= 0:
        return 1.0, float(t_obs)

    # Consistent recentering (Hansen 2005): zero out models with mu < -sqrt(2*log(log(T))) * sd / sqrt(T)
    thresh = -np.sqrt(2.0 * np.log(np.log(T))) * sd / np.sqrt(T)
    g = np.where(mu >= thresh, mu, 0.0)
    dc = d - g[None, :]

    rng = np.random.default_rng(seed)
    p_new = 1.0 / block_size
    exceed = 0
    for _ in range(reps):
        idx = np.empty(T, dtype=np.int64)
        idx[0] = rng.integers(0, T)
        u = rng.random(T)
        starts = rng.integers(0, T, size=T)
        for t in range(1, T):
            idx[t] = starts[t] if u[t] < p_new else (idx[t - 1] + 1) % T
        mu_b = dc[idx].mean(axis=0)
        t_b = np.max(np.sqrt(T) * mu_b / sd)
        if t_b >= t_obs:
            exceed += 1
    return (exceed + 1.0) / (reps + 1.0), float(t_obs)


def cscv_pbo(X, S=16):
    """Bailey et al. (2014) Probability of Backtest Overfitting via CSCV, 16 blocks."""
    T, N = X.shape
    blocks = np.array_split(np.arange(T), S)
    s1 = np.array([X[b].sum(axis=0) for b in blocks])
    s2 = np.array([(X[b] ** 2).sum(axis=0) for b in blocks])
    nb = np.array([len(b) for b in blocks])
    lam = []
    for comb in itertools.combinations(range(S), S // 2):
        ins = np.zeros(S, dtype=bool); ins[list(comb)] = True
        def sh(m):
            n_ = nb[m].sum(); mu = s1[m].sum(0) / n_; var = np.maximum(s2[m].sum(0) / n_ - mu ** 2, 1e-18)
            return mu / np.sqrt(var)
        si, so = sh(ins), sh(~ins)
        best = int(np.argmax(si))
        rank = (so < so[best]).sum() / (N - 1)
        w = min(max(rank, 1e-6), 1.0 - 1e-6)
        lam.append(math.log(w / (1.0 - w)))
    return float((np.array(lam) <= 0).mean()), len(lam)


def main():
    cols, data = load_csv(sys.argv[1])
    base = data[:, 0]
    alts = data[:, 1:]
    fam = cols[1:]
    T = len(base)

    p_fam, t_fam = hansen_spa(base, alts, block_size=10, reps=2000, seed=37)
    pbo, nsplits = cscv_pbo(data, S=16)
    print(f'=== Round 37 Data-Snooping Gates ({len(fam)} variants, {T} daily bars 2008-2026) ===')
    print(f'Hansen SPA p-value (family vs CUR, consistent): {p_fam:.4f} (max t={t_fam:.2f}; pass < 0.05)')
    print(f'PBO (CSCV, 16 blocks, {nsplits} splits): {pbo:.4f} (pass < 0.50)\n')

    srs = alts.mean(axis=0) / alts.std(axis=0, ddof=1)
    v = np.var(srs, ddof=1); n_ = len(fam); g = 0.5772156649
    sr0 = math.sqrt(v) * ((1 - g) * norm_ppf(1 - 1 / n_) + g * norm_ppf(1 - 1 / (n_ * math.e)))

    print(f'{"Variant":11s} | {"Sharpe":>6s} | {"DSR":>6s} | {"SPA_p(alone)":>12s}')
    print('-' * 45)
    for j, name in enumerate(fam):
        x = alts[:, j]
        mu = x.mean(); sd = x.std(ddof=1); sr = mu / sd
        z = (x - mu) / sd
        sk = float((z ** 3).mean()); ku = float((z ** 4).mean())
        denom = math.sqrt(max(1e-9, 1.0 - sk * sr + (ku - 1.0) / 4.0 * sr * sr))
        dsr = norm_cdf((sr - sr0) * math.sqrt(T - 1) / denom)
        p1, _ = hansen_spa(base, x[:, None], block_size=10, reps=1000, seed=37)
        print(f'{name:11s} | {sr * math.sqrt(252):6.3f} | {dsr:6.3f} | {p1:12.4f}')


if __name__ == '__main__':
    main()
