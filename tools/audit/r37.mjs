// Round 37: Realistic 10-position portfolio selection, orthogonal multi-factor ranking,
// sector concentration caps, inverse-volatility sizing, and market breadth.
// Plan pre-registered in tools/audit/PREREG.md BEFORE running.
// Runs directly on the exact production JS engine (app/lib/engine/lti.js + fundamentals.js).
//
// Usage:
//   node tools/audit/r37.mjs /tmp/bt devval
//   node tools/audit/r37.mjs /tmp/bt test

import fs from 'node:fs';
import path from 'node:path';
import { fyTable, dailyFundamentals } from '../../app/lib/engine/fundamentals.js';
import { runLTI } from '../../app/lib/engine/lti.js';
import { sma, atr as atrF, stdev, highest } from '../../app/lib/engine/ta.js';

const [WORK, PHASE = 'devval'] = process.argv.slice(2);
if (!WORK) { console.error('Usage: node tools/audit/r37.mjs <work_dir> [devval|test]'); process.exit(1); }

const START = '2008-01-01';
const SPLITS = {
  DEV:  ['2008-01-01', '2017-12-31'],
  VAL:  ['2018-01-01', '2021-12-31'],
  TEST: ['2022-01-01', '2026-11-25'],
};

const ymd = (s) => new Date(s * 1000).toISOString().slice(0, 10);
const clamp = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);

function loadYahooRaw(file) {
  const r = JSON.parse(fs.readFileSync(file, 'utf8')).chart.result[0];
  if (!r || !r.timestamp) return null;
  const q = r.indicators.quote[0];
  const adj = r.indicators.adjclose && r.indicators.adjclose[0] && r.indicators.adjclose[0].adjclose;
  const rows = [];
  for (let i = 0; i < r.timestamp.length; i++) {
    const o = q.open[i], h = q.high[i], l = q.low[i], c = q.close[i], v = q.volume[i];
    const a = adj ? adj[i] : c;
    if (o == null || h == null || l == null || c == null || v == null || a == null) continue;
    if (!(c > 0) || !(o > 0) || v < 0) continue;
    const d = ymd(r.timestamp[i]);
    if (rows.length && rows[rows.length - 1].d === d) rows.pop();
    rows.push({ d, o, h, l, c, v, a });
  }
  if (rows.length < 400) return null;
  const n = rows.length;
  const bars = { date: new Array(n), o: new Array(n), h: new Array(n), l: new Array(n), c: new Array(n), v: new Array(n), adj: new Array(n) };
  for (let i = 0; i < n; i++) {
    bars.date[i] = rows[i].d; bars.o[i] = rows[i].o; bars.h[i] = rows[i].h;
    bars.l[i] = rows[i].l; bars.c[i] = rows[i].c; bars.v[i] = rows[i].v; bars.adj[i] = rows[i].a;
  }
  return bars;
}

// Seeded PRNG (mulberry32) for reproducible random tie-breaking
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffleInPlace(arr, rng) {
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
}

// Compute point-in-time daily shChg (share count y/y) from fyTable (strictly filed + 1 day)
function dailyShChg(table, dates) {
  const n = dates.length;
  const out = new Float64Array(n).fill(NaN);
  if (!table || !table.length) return out;
  const DAY = 86400000;
  const addDay = (s) => new Date(Date.parse(s + 'T00:00:00Z') + DAY).toISOString().slice(0, 10);
  const rows = [...table]
    .filter((r) => r.filed)
    .sort((a, b) => (a.filed < b.filed ? -1 : a.filed > b.filed ? 1 : a.end < b.end ? -1 : 1))
    .filter((r, i, arr) => !(i + 1 < arr.length && arr[i + 1].filed === r.filed));
  const usable = rows.map((r) => addDay(r.filed));
  let k = -1;
  for (let i = 0; i < n; i++) {
    while (k + 1 < rows.length && usable[k + 1] <= dates[i]) k++;
    if (k < 0) continue;
    const F = rows[k];
    if (F.shP > 0 && Number.isFinite(F.sh)) out[i] = F.sh / F.shP;
  }
  return out;
}

// Collect all stock files across U40, U330, U3, U4
function collectFiles() {
  const seen = new Map();
  const add = (sym, u, sector, file) => {
    if (sym === 'SPY' || seen.has(sym)) return;
    seen.set(sym, { sym, u, sector, file });
  };
  for (const [u, dir] of [['U330', 'sectors'], ['U3', 'r3'], ['U4', 'r4']]) {
    const base = path.join(WORK, dir);
    if (!fs.existsSync(base)) continue;
    for (const sec of fs.readdirSync(base).sort()) {
      const sd = path.join(base, sec);
      if (!fs.statSync(sd).isDirectory()) continue;
      for (const f of fs.readdirSync(sd).sort()) {
        if (!f.endsWith('.json')) continue;
        add(f.slice(0, -5), u, sec, path.join(sd, f));
      }
    }
  }
  // Add U40 last so stocks already in U330/U3/U4 keep their true GICS sector
  const d40 = path.join(WORK, 'data');
  if (fs.existsSync(d40)) {
    for (const f of fs.readdirSync(d40).sort()) {
      if (!f.endsWith('.json')) continue;
      add(f.slice(0, -5), 'U40', 'U40_MISC', path.join(d40, f));
    }
  }
  return [...seen.values()];
}

console.error('Loading SPY & SEC facts...');
const spyBars = loadYahooRaw(path.join(WORK, 'data/SPY.json'));
const spyInput = { date: spyBars.date, c: spyBars.c, v: spyBars.v };
const secFacts = JSON.parse(fs.readFileSync(path.join(WORK, 'sec_facts.json'), 'utf8'));

// Calendar = SPY trading dates from START onward
const cal = spyBars.date.filter((d) => d >= START);
const calIdx = new Map(cal.map((d, i) => [d, i]));
const T = cal.length;

// SPY benchmark daily returns (dividend-adjusted)
const spyAdjOnCal = new Float64Array(T).fill(NaN);
for (let i = 0; i < spyBars.date.length; i++) {
  const ci = calIdx.get(spyBars.date[i]);
  if (ci !== undefined) spyAdjOnCal[ci] = spyBars.adj[i];
}
const spyRet = new Float64Array(T);
for (let t = 1; t < T; t++) spyRet[t] = spyAdjOnCal[t] / spyAdjOnCal[t - 1] - 1;

// Breadth arrays across calendar
const breadthAbove = new Int32Array(T);
const breadthTotal = new Int32Array(T);
const spyFtdOnCal = new Uint8Array(T);

const files = collectFiles();
console.error(`Processing ${files.length} stocks through production JS engine...`);

const stocks = new Map();
const ordersByDay = Array.from({ length: T }, () => []);
let processed = 0;

for (const meta of files) {
  const b = loadYahooRaw(meta.file);
  if (!b || b.date.length < 400) continue;
  const sf = path.join(WORK, 'splits', meta.sym + '.json');
  const splits = fs.existsSync(sf)
    ? JSON.parse(fs.readFileSync(sf, 'utf8')).filter((x) => x.denominator > 0).map((x) => ({ date: ymd(x.date), ratio: x.numerator / x.denominator }))
    : [];
  const rawR = secFacts[meta.sym];
  let R = rawR;
  if (rawR && typeof rawR === 'object') {
    const k0 = Object.keys(rawR)[0];
    if (k0 && Array.isArray(rawR[k0]) && Array.isArray(rawR[k0][0])) {
      R = {};
      for (const [tag, arr] of Object.entries(rawR)) {
        const rows = [];
        for (const x of arr) if (Array.isArray(x) && /^(10-K|20-F|40-F)/.test(String(x[4] || ''))) rows.push({ start: x[0], end: x[1], val: x[2], filed: x[3] });
        if (rows.length) R[tag] = rows;
      }
    }
  }
  const table = R && Object.keys(R).length ? fyTable(R, splits) : null;
  const fund = dailyFundamentals(table, b.date, b.c);
  const res = runLTI({ bars: b, spy: spyInput, fund, type: 'stock' });

  const n = b.date.length;
  const c = Float64Array.from(b.c), o = Float64Array.from(b.o), h = Float64Array.from(b.h), l = Float64Array.from(b.l), v = Float64Array.from(b.v);
  const volAvg50 = sma(v, 50);
  const atr20 = atrF(h, l, c, 20);
  const hi52 = highest(h, 252);
  const ret = new Float64Array(n).fill(NaN);
  for (let i = 1; i < n; i++) ret[i] = c[i] / c[i - 1] - 1;
  const vol252 = stdev(ret, 252);
  const vol60 = stdev(ret, 60);
  const shChg = dailyShChg(table, b.date);

  // OBV series
  const obv = new Float64Array(n);
  for (let i = 1; i < n; i++) {
    obv[i] = obv[i - 1] + (c[i] > c[i - 1] ? v[i] : c[i] < c[i - 1] ? -v[i] : 0);
  }

  // Track SPY FTD on calendar from first long-history stock
  if (processed === 0) {
    for (let i = 0; i < n; i++) {
      const ci = calIdx.get(b.date[i]);
      if (ci !== undefined && res.series.regime[i] === 2) spyFtdOnCal[ci] = 1;
    }
  }

  // Map dividend-adjusted open & close onto calendar for portfolio accounting
  const openCal = new Float64Array(T).fill(NaN);
  const closeCal = new Float64Array(T).fill(NaN);
  for (let i = 0; i < n; i++) {
    const ci = calIdx.get(b.date[i]);
    if (ci !== undefined) {
      const f = b.adj[i] / b.c[i];
      openCal[ci] = b.o[i] * f;
      closeCal[ci] = b.adj[i];
      if (!Number.isNaN(res.series.sma200[i])) {
        breadthTotal[ci]++;
        if (b.c[i] > res.series.sma200[i]) breadthAbove[ci]++;
      }
    }
  }
  // Forward-fill closeCal for mark-to-market on missing days
  for (let t = 1; t < T; t++) if (Number.isNaN(closeCal[t])) closeCal[t] = closeCal[t - 1];

  stocks.set(meta.sym, { sym: meta.sym, u: meta.u, sector: meta.sector, openCal, closeCal });

  // Index events on NEXT bar (next-open execution)
  for (const ev of res.events) {
    if (!['BUY', 'HALF', 'ADD', 'SELL'].includes(ev.kind)) continue;
    const i = ev.i;
    if (i + 1 >= n) continue;
    const execDate = b.date[i + 1];
    const execT = calIdx.get(execDate);
    if (execT === undefined) continue;

    if (ev.kind === 'SELL') {
      ordersByDay[execT].push({ sym: meta.sym, kind: 'SELL', why: ev.text });
      continue;
    }

    // Entry liquidity & orthogonal features (all strictly known at signal close i)
    const liqOk = c[i] >= 5 && volAvg50[i] * c[i] >= 5e6;
    const mom121 = i >= 252 ? c[i - 21] / c[i - 252] - 1 : NaN;
    const annVol = vol252[i] * Math.sqrt(252);
    const vam = Number.isFinite(mom121) && annVol > 0 ? mom121 / annVol : NaN;
    const buyb = Number.isFinite(shChg[i]) ? 1 - shChg[i] : NaN;
    const obvAcc = i >= 20 && volAvg50[i] > 0 ? (obv[i] - obv[i - 20]) / (20 * volAvg50[i]) - (c[i] / c[i - 20] - 1) : NaN;

    // Loss-risk score (higher = safer): low 60d vol + close to 52w high + small worst daily drop in 60d
    let minRet60 = 0;
    if (i >= 60) {
      for (let k = i - 59; k <= i; k++) if (ret[k] < minRet60) minRet60 = ret[k];
    }
    const annVol60 = vol60[i] * Math.sqrt(252);
    const lrisk = Number.isFinite(annVol60) && hi52[i] > 0
      ? -annVol60 + (c[i] / hi52[i] - 1) + minRet60 * 3
      : NaN;

    const qual = res.series.score[i];
    const core = res.series.core[i];
    const atrPct = atr20[i] / c[i];
    const sizeF = Number.isFinite(atrPct) && atrPct > 0 ? Math.min(1, 0.02 / atrPct) : 1.0;

    // Orthogonal Multi-Factor Composite (strictly skips NaN components, never assumes 0)
    const comps = [];
    if (Number.isFinite(vam)) comps.push(clamp(vam / 1.5, -2, 2));
    if (Number.isFinite(buyb)) comps.push(clamp(buyb / 0.05, -2, 2));
    if (Number.isFinite(obvAcc)) comps.push(clamp(obvAcc / 0.5, -2, 2));
    if (Number.isFinite(core)) comps.push(clamp((core - 0.5) * 4, -2, 2));
    const comp = comps.length ? comps.reduce((a, b2) => a + b2, 0) / comps.length : -99;

    const sigT = calIdx.get(b.date[i]);
    ordersByDay[execT].push({
      sym: meta.sym, sector: meta.sector, u: meta.u, kind: ev.kind, liqOk, sigT,
      vam, buyb, obvAcc, lrisk, qual, core, comp, sizeF,
    });
  }
  processed++;
  if (processed % 250 === 0) console.error(`  ${processed}/${files.length}...`);
}

// Compute daily market breadth (% of stocks > SMA 200)
const breadthPct = new Float64Array(T);
for (let t = 0; t < T; t++) breadthPct[t] = breadthTotal[t] > 0 ? breadthAbove[t] / breadthTotal[t] : 1;
console.error(`Loaded ${stocks.size} stocks, ${T} trading days (${cal[0]} to ${cal[T - 1]}).`);

// ───────────── Portfolio Simulator (K slots, next-open fills, dividend-adjusted) ─────────────
function simulate({ K = 10, cost = 0.001, rankKey = null, sectorCap = Infinity, useSize = false, breadthMin = 0, seed = 0, subUniv = null }) {
  const rng = mulberry32(seed + 101);
  let cash = 1.0, prevEq = 1.0;
  const held = new Map(); // sym -> { sh, costIn, sector, ein }
  const sectorCnt = new Map();
  const dailyRet = new Float64Array(T);
  const trades = [];

  for (let t = 0; t < T; t++) {
    const od = ordersByDay[t];
    // 1. Sells first
    for (const x of od) {
      if (x.kind !== 'SELL') continue;
      const h = held.get(x.sym);
      if (!h) continue;
      const st = stocks.get(x.sym);
      const px = Number.isFinite(st.openCal[t]) ? st.openCal[t] : st.closeCal[t];
      const proceeds = h.sh * px * (1 - cost);
      cash += proceeds;
      trades.push({ sym: x.sym, ein: h.ein, eout: cal[t], ret: proceeds / h.costIn - 1 });
      held.delete(x.sym);
      sectorCnt.set(h.sector, (sectorCnt.get(h.sector) || 1) - 1);
    }

    // 2. ADDs to existing half positions
    for (const x of od) {
      if (x.kind !== 'ADD') continue;
      if (subUniv && x.u !== subUniv) continue;
      const h = held.get(x.sym);
      if (!h) continue;
      const st = stocks.get(x.sym);
      const px = st.openCal[t];
      if (!Number.isFinite(px)) continue;
      const amt = Math.min(0.5 * (prevEq / K) * (useSize ? x.sizeF : 1.0), cash);
      if (amt > 0) {
        h.sh += amt / (px * (1 + cost));
        h.costIn += amt;
        cash -= amt;
      }
    }

    // 3. New BUYs / HALFs
    const free = K - held.size;
    if (free > 0) {
      const cand = [];
      for (const x of od) {
        if (x.kind !== 'BUY' && x.kind !== 'HALF') continue;
        if (subUniv && x.u !== subUniv) continue;
        if (!x.liqOk || held.has(x.sym)) continue;
        if (breadthMin > 0 && x.sigT !== undefined && breadthPct[x.sigT] < breadthMin && !spyFtdOnCal[x.sigT]) continue;
        cand.push(x);
      }
      if (cand.length) {
        if (!rankKey) {
          shuffleInPlace(cand, rng);
        } else {
          // Deterministic tie-break after primary rank key (NaNs sorted last)
          cand.sort((a, b) => {
            const va = Number.isFinite(a[rankKey]) ? a[rankKey] : -1e9;
            const vb = Number.isFinite(b[rankKey]) ? b[rankKey] : -1e9;
            if (vb !== va) return vb - va;
            return a.sym < b.sym ? -1 : 1;
          });
        }
        let filled = 0;
        for (const x of cand) {
          if (filled >= free) break;
          if ((sectorCnt.get(x.sector) || 0) >= sectorCap) continue;
          const st = stocks.get(x.sym);
          const px = st.openCal[t];
          if (!Number.isFinite(px)) continue;
          const baseFrac = x.kind === 'BUY' ? 1.0 : 0.5;
          const amt = Math.min(baseFrac * (prevEq / K) * (useSize ? x.sizeF : 1.0), cash);
          if (amt <= 0) continue;
          held.set(x.sym, { sh: amt / (px * (1 + cost)), costIn: amt, sector: x.sector, ein: cal[t] });
          sectorCnt.set(x.sector, (sectorCnt.get(x.sector) || 0) + 1);
          cash -= amt;
          filled++;
        }
      }
    }

    // 4. Mark-to-market equity
    let eq = cash;
    for (const [sym, h] of held) eq += h.sh * stocks.get(sym).closeCal[t];
    dailyRet[t] = eq / prevEq - 1;
    prevEq = eq;
  }
  return { dailyRet, trades };
}

function calcStats(ret, a, b) {
  let eq = 1, peak = 1, dd = 0, sum = 0, sum2 = 0, n = 0;
  for (let t = 0; t < T; t++) {
    if (cal[t] < a || cal[t] > b) continue;
    const r = ret[t];
    eq *= 1 + r;
    if (eq > peak) peak = eq;
    const d = eq / peak - 1;
    if (d < dd) dd = d;
    sum += r; sum2 += r * r; n++;
  }
  if (n < 20) return { cagr: NaN, dd: NaN, sh: NaN };
  const mean = sum / n;
  const std = Math.sqrt(Math.max(0, sum2 / n - mean * mean) * (n / (n - 1)));
  return {
    cagr: (Math.pow(eq, 252 / n) - 1) * 100,
    dd: dd * 100,
    sh: std > 0 ? (mean / std) * Math.sqrt(252) : 0,
  };
}

function median(arr) {
  const s = [...arr].sort((a, b) => a - b);
  return s[Math.floor(s.length / 2)];
}

const VARIANTS = [
  { id: 'CUR',       cfg: { K: 10 }, seeds: 15 },
  { id: 'R_VAM',     cfg: { K: 10, rankKey: 'vam' }, seeds: 1 },
  { id: 'R_BUYB',    cfg: { K: 10, rankKey: 'buyb' }, seeds: 1 },
  { id: 'R_OBV',     cfg: { K: 10, rankKey: 'obvAcc' }, seeds: 1 },
  { id: 'R_LRISK',   cfg: { K: 10, rankKey: 'lrisk' }, seeds: 1 },
  { id: 'R_QUAL',    cfg: { K: 10, rankKey: 'qual' }, seeds: 1 },
  { id: 'R_COMP',    cfg: { K: 10, rankKey: 'comp' }, seeds: 1 },
  { id: 'CAP2',      cfg: { K: 10, sectorCap: 2 }, seeds: 15 },
  { id: 'COMP_CAP2', cfg: { K: 10, rankKey: 'comp', sectorCap: 2 }, seeds: 1 },
  { id: 'COMP_SIZE', cfg: { K: 10, rankKey: 'comp', useSize: true }, seeds: 1 },
  { id: 'BREADTH',   cfg: { K: 10, breadthMin: 0.40 }, seeds: 15 },
  { id: 'K20_CUR',   cfg: { K: 20 }, seeds: 15 },
  { id: 'K20_COMP',  cfg: { K: 20, rankKey: 'comp', sectorCap: 4 }, seeds: 1 },
];

function runSuite(splits, cost = 0.001, saveCsvPath = null) {
  const dailyMap = {};
  const results = [];
  for (const v of VARIANTS) {
    const runs = [];
    for (let s = 0; s < v.seeds; s++) runs.push(simulate({ ...v.cfg, cost, seed: s }));
    // For multi-seed variants, build the equal-weight average daily return series for SPA/PBO
    const avgRet = new Float64Array(T);
    for (let t = 0; t < T; t++) {
      let s = 0; for (const r of runs) s += r.dailyRet[t];
      avgRet[t] = s / runs.length;
    }
    dailyMap[v.id] = avgRet;
    const row = { id: v.id };
    for (const sp of splits) {
      const [a, b] = SPLITS[sp];
      const st = runs.map((r) => calcStats(r.dailyRet, a, b));
      row[sp] = { cagr: median(st.map((x) => x.cagr)), sh: median(st.map((x) => x.sh)), dd: median(st.map((x) => x.dd)) };
    }
    results.push(row);
  }
  // Add SPY benchmark row
  const spyRow = { id: 'SPY_BH' };
  for (const sp of splits) spyRow[sp] = calcStats(spyRet, ...SPLITS[sp]);
  results.push(spyRow);

  // Print table
  const base = results.find((r) => r.id === 'CUR');
  const hdr = ['Variant'.padEnd(11), ...splits.map((sp) => `${sp} CAGR / Sh / DD  OK`.padEnd(28))].join(' | ');
  console.log(hdr);
  console.log('-'.repeat(hdr.length));
  for (const r of results) {
    const cols = splits.map((sp) => {
      const x = r[sp], b0 = base[sp];
      const ok = r.id === 'CUR' || r.id === 'SPY_BH' ? '   ' : (x.sh >= b0.sh && x.cagr >= b0.cagr - 0.5 && x.dd >= b0.dd - 3.0) ? 'PASS' : 'fail';
      return `${x.cagr.toFixed(2).padStart(6)}% ${x.sh.toFixed(2).padStart(5)} ${x.dd.toFixed(1).padStart(6)}% ${ok.padStart(4)}`;
    });
    console.log([r.id.padEnd(11), ...cols.map((c2) => c2.padEnd(28))].join(' | '));
  }

  if (saveCsvPath) {
    const ids = VARIANTS.slice(0, 11).map((v) => v.id); // CUR + 10 pre-registered K=10 variants
    const lines = [['date', ...ids].join(',')];
    for (let t = 0; t < T; t++) {
      lines.push([cal[t], ...ids.map((id) => dailyMap[id][t].toFixed(7))].join(','));
    }
    fs.writeFileSync(saveCsvPath, lines.join('\n') + '\n');
    console.error(`Saved daily returns for SPA/PBO to ${saveCsvPath}`);
  }
}

if (PHASE === 'devval') {
  console.log('=== Round 37 DEV / VAL (1,124 stocks, K=10 next-open, 0.10%/side, production JS engine) ===');
  runSuite(['DEV', 'VAL'], 0.001, null);
} else if (PHASE === 'test') {
  console.log('=== Round 37 FULL (DEV / VAL / TEST, 1,124 stocks, K=10 next-open, 0.10%/side) ===');
  runSuite(['DEV', 'VAL', 'TEST'], 0.001, path.join(WORK, 'r37_daily.csv'));
  console.log('\n=== Round 37 Stress Test (0.40%/side) ===');
  runSuite(['DEV', 'VAL', 'TEST'], 0.004, null);
}
