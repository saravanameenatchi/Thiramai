// Technical-analysis primitives with Pine Script v6 semantics.
// `na` is NaN everywhere. Windows that do not have enough bars return NaN, like Pine.
// All functions take plain arrays / Float64Arrays and return Float64Array.

const mk = (n) => new Float64Array(n).fill(NaN);

/** ta.sma - NaN if any value inside the window is NaN. */
export function sma(a, n) {
  const out = mk(a.length);
  let sum = 0, bad = 0;
  for (let i = 0; i < a.length; i++) {
    if (Number.isNaN(a[i])) bad++; else sum += a[i];
    if (i >= n) { if (Number.isNaN(a[i - n])) bad--; else sum -= a[i - n]; }
    if (i >= n - 1 && bad === 0) out[i] = sum / n;
  }
  return out;
}

/** ta.rma (Wilder). Seeded with the SMA of the first n valid values. */
export function rma(a, n) {
  const out = mk(a.length);
  let run = 0, sum = 0, prev = NaN;
  for (let i = 0; i < a.length; i++) {
    const x = a[i];
    if (Number.isNaN(x)) { run = 0; sum = 0; prev = NaN; continue; }
    if (Number.isNaN(prev)) {
      run++; sum += x;
      if (run === n) { prev = sum / n; out[i] = prev; }
    } else {
      prev = (x + (n - 1) * prev) / n;
      out[i] = prev;
    }
  }
  return out;
}

/** ta.rsi */
export function rsi(c, n) {
  const up = mk(c.length), dn = mk(c.length);
  for (let i = 1; i < c.length; i++) {
    const d = c[i] - c[i - 1];
    up[i] = d > 0 ? d : 0;
    dn[i] = d < 0 ? -d : 0;
  }
  const u = rma(up, n), d = rma(dn, n), out = mk(c.length);
  for (let i = 0; i < c.length; i++) {
    if (Number.isNaN(u[i]) || Number.isNaN(d[i])) continue;
    out[i] = d[i] === 0 ? 100 : u[i] === 0 ? 0 : 100 - 100 / (1 + u[i] / d[i]);
  }
  return out;
}

/** ta.atr = rma(true range). First bar's true range is high - low. */
export function atr(h, l, c, n) {
  const tr = mk(h.length);
  for (let i = 0; i < h.length; i++) {
    tr[i] = i === 0 ? h[i] - l[i]
      : Math.max(h[i] - l[i], Math.abs(h[i] - c[i - 1]), Math.abs(l[i] - c[i - 1]));
  }
  return rma(tr, n);
}

/** ta.stdev (population / biased, as Pine's default). */
export function stdev(a, n) {
  const out = mk(a.length);
  for (let i = n - 1; i < a.length; i++) {
    let s = 0, ok = true;
    for (let k = i - n + 1; k <= i; k++) { if (Number.isNaN(a[k])) { ok = false; break; } s += a[k]; }
    if (!ok) continue;
    const m = s / n;
    let q = 0;
    for (let k = i - n + 1; k <= i; k++) q += (a[k] - m) * (a[k] - m);
    out[i] = Math.sqrt(q / n);
  }
  return out;
}

/** ta.highest / ta.lowest (window includes the current bar). */
function extreme(a, n, isMax) {
  const out = mk(a.length);
  for (let i = n - 1; i < a.length; i++) {
    let m = isMax ? -Infinity : Infinity, ok = true;
    for (let k = i - n + 1; k <= i; k++) {
      const x = a[k];
      if (Number.isNaN(x)) { ok = false; break; }
      if (isMax ? x > m : x < m) m = x;
    }
    if (ok) out[i] = m;
  }
  return out;
}
export const highest = (a, n) => extreme(a, n, true);
export const lowest = (a, n) => extreme(a, n, false);

/** math.sum over a rolling window. */
export function rsum(a, n) {
  const out = mk(a.length);
  for (let i = n - 1; i < a.length; i++) {
    let s = 0;
    for (let k = i - n + 1; k <= i; k++) s += a[k];
    out[i] = s;
  }
  return out;
}

/** series[k] : value k bars ago (NaN before the start). */
export function shift(a, k) {
  const out = mk(a.length);
  for (let i = k; i < a.length; i++) out[i] = a[i - k];
  return out;
}

/** ta.pivothigh / ta.pivotlow: value of the pivot bar, reported `right` bars later (at the confirming bar). */
export function pivot(a, left, right, isHigh) {
  const out = mk(a.length);
  for (let i = left + right; i < a.length; i++) {
    const c = i - right, v = a[c];
    let ok = true;
    for (let k = c - left; k < c && ok; k++) if (isHigh ? !(v > a[k]) : !(v < a[k])) ok = false;
    for (let k = c + 1; k <= i && ok; k++) if (isHigh ? !(v >= a[k]) : !(v <= a[k])) ok = false;
    if (ok) out[i] = v;
  }
  return out;
}
