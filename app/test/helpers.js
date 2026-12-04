// Synthetic price data for tests (seeded, deterministic).
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** Business-day dates starting at `start`. */
export function bdays(start, n) {
  const out = []; const d = new Date(start + 'T00:00:00Z');
  while (out.length < n) { const w = d.getUTCDay(); if (w !== 0 && w !== 6) out.push(d.toISOString().slice(0, 10)); d.setUTCDate(d.getUTCDate() + 1); }
  return out;
}

/** Random-walk OHLCV with drift and volatility regimes. */
export function walk({ n = 1500, seed = 1, start = '2015-01-02', drift = 0.0004, vol = 0.012, p0 = 50 } = {}) {
  const r = rng(seed), date = bdays(start, n), o = [], h = [], l = [], c = [], v = [];
  let p = p0;
  for (let i = 0; i < n; i++) {
    const shock = (r() + r() + r() - 1.5) * 2 * vol * (1 + (Math.sin(i / 90) > 0.8 ? 1.5 : 0));
    const open = p * (1 + (r() - 0.5) * vol * 0.6);
    const close = Math.max(0.5, p * (1 + drift + shock));
    const hi = Math.max(open, close) * (1 + r() * vol * 0.5), lo = Math.min(open, close) * (1 - r() * vol * 0.5);
    o.push(open); h.push(hi); l.push(lo); c.push(close); v.push(Math.round(1e6 * (0.6 + r())));
    p = close;
  }
  return { date, o, h, l, c, v };
}
export const slice = (b, k) => ({ date: b.date.slice(0, k), o: b.o.slice(0, k), h: b.h.slice(0, k), l: b.l.slice(0, k), c: b.c.slice(0, k), v: b.v.slice(0, k) });
export const asSpy = (b) => ({ date: b.date, c: b.c, v: b.v });
