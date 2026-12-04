// Round 38: Wyckoff + VSA Confluence, Stepping-Stone Anti-Chase & Early SOS Turnaround
// Strictly < 500 stocks (478 US equities: 346 cached US equities A..Z + 132 balanced 11-sector U330 stocks w/ laggards).
// Plan pre-registered in tools/audit/PREREG.md BEFORE running TEST (2022-2026).
//
// Usage:
//   node tools/audit/r38.mjs

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { fyTable, dailyFundamentals } from '../../app/lib/engine/fundamentals.js';
import { DEFAULTS } from '../../app/lib/engine/lti.js';
import { sma, rsi, atr as atrF, stdev, highest, lowest, rsum, shift } from '../../app/lib/engine/ta.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, '../..');
const BT = process.env.LTI_BT_DIR || '/tmp/bt';
const CACHE = path.join(REPO, 'app/.cache');

const ymd = (s) => new Date(s * 1000).toISOString().slice(0, 10);
const clamp = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);
const isNa = Number.isNaN;

function loadBtYahoo(file) {
  const r = JSON.parse(fs.readFileSync(file, 'utf8')).chart.result[0];
  if (!r || !r.timestamp) return null;
  const q = r.indicators.quote[0];
  const adj = r.indicators.adjclose?.[0]?.adjclose;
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

const secBt = fs.existsSync(path.join(BT, 'sec_facts.json'))
  ? JSON.parse(fs.readFileSync(path.join(BT, 'sec_facts.json'), 'utf8'))
  : {};
const tickerMapPath = path.join(CACHE, 'sec/company_tickers.json');
const tickerToCik = fs.existsSync(tickerMapPath)
  ? JSON.parse(fs.readFileSync(tickerMapPath, 'utf8'))
  : {};
const spyCache = JSON.parse(fs.readFileSync(path.join(CACHE, 'prices/SPY.json'), 'utf8'));
const spyBars = spyCache.bars;

const universe = [];
const seen = new Set(['SPY']);

for (const f of fs.readdirSync(path.join(CACHE, 'prices')).sort()) {
  if (!f.endsWith('.json')) continue;
  const sym = f.slice(0, -5);
  if (seen.has(sym) || sym.startsWith('^') || sym.includes('.')) continue;
  const pj = JSON.parse(fs.readFileSync(path.join(CACHE, 'prices', f), 'utf8'));
  if (pj.type !== 'stock' || !pj.bars || pj.bars.date.length < 400) continue;
  let R = secBt[sym] || null;
  if (!R) {
    const cik = tickerToCik[sym] || tickerToCik[sym.replace('-', '.')] || tickerToCik[sym.replace('.', '-')];
    if (cik) {
      const sf = path.join(CACHE, 'sec', `facts3_${cik}.json`);
      if (fs.existsSync(sf)) {
        const sj = JSON.parse(fs.readFileSync(sf, 'utf8'));
        if (sj && sj.R && Object.keys(sj.R).length) R = sj.R;
      }
    }
  }
  let Y = null;
  const yf = path.join(CACHE, 'yfund', sym + '.json');
  if (fs.existsSync(yf)) Y = JSON.parse(fs.readFileSync(yf, 'utf8'));
  universe.push({ sym, cohort: 'CACHE_346', sector: 'US_EQ', bars: pj.bars, splits: pj.splits || [], R, Y });
  seen.add(sym);
}

const secDir = path.join(BT, 'sectors');
if (fs.existsSync(secDir)) {
  for (const sec of fs.readdirSync(secDir).sort()) {
    const sd = path.join(secDir, sec);
    if (!fs.statSync(sd).isDirectory()) continue;
    const avail = fs.readdirSync(sd).sort().filter((f) => f.endsWith('.json') && !seen.has(f.slice(0, -5)));
    const take = Math.min(12, avail.length);
    for (let k = 0; k < take; k++) {
      const f = avail[Math.floor((k * avail.length) / take)];
      const sym = f.slice(0, -5);
      const bars = loadBtYahoo(path.join(sd, f));
      if (!bars) continue;
      const sf = path.join(BT, 'splits', sym + '.json');
      const splits = fs.existsSync(sf)
        ? JSON.parse(fs.readFileSync(sf, 'utf8')).filter((x) => x.denominator > 0).map((x) => ({ date: ymd(x.date), ratio: x.numerator / x.denominator }))
        : [];
      universe.push({ sym, cohort: 'U330_132', sector: sec, bars, splits, R: secBt[sym] || null, Y: null });
      seen.add(sym);
    }
  }
}

if (universe.length >= 500) throw new Error(`Universe exceeded 500-stock limit: ${universe.length}`);

// Save deterministic <500-stock catalog in repo for future reference
fs.writeFileSync(
  path.join(__dirname, 'u478_tickers.json'),
  JSON.stringify({
    description: 'Deterministic <500-stock benchmark universe (Round 38+): 346 cached US equities + 132 balanced 11-sector U330 stocks w/ laggards',
    count: universe.length,
    cohorts: {
      CACHE_346: universe.filter((x) => x.cohort === 'CACHE_346').map((x) => x.sym),
      U330_132: universe.filter((x) => x.cohort === 'U330_132').map((x) => ({ sym: x.sym, sector: x.sector })),
    },
  }, null, 2) + '\n'
);

const mSpy = spyBars.c.length;
const sc = Float64Array.from(spyBars.c), sv = Float64Array.from(spyBars.v);
const spyS200 = sma(sc, 200), spyHi252 = highest(sc, 252);
const spyRet = new Float64Array(mSpy).fill(NaN);
for (let i = 1; i < mSpy; i++) spyRet[i] = sc[i] / sc[i - 1] - 1;
const spyVol252 = stdev(spyRet, 252);

function alignSpy(dates) {
  const n = dates.length;
  const out = { c: new Float64Array(n).fill(NaN), s: new Float64Array(n).fill(NaN), mom: new Float64Array(n).fill(NaN), mom6: new Float64Array(n).fill(NaN), vol: new Float64Array(n).fill(NaN), c1: new Float64Array(n).fill(NaN), v: new Float64Array(n).fill(NaN), v1: new Float64Array(n).fill(NaN), hi: new Float64Array(n).fill(NaN), have: true };
  let j = -1;
  for (let i = 0; i < n; i++) {
    while (j + 1 < mSpy && spyBars.date[j + 1] <= dates[i]) j++;
    if (j < 0) continue;
    out.c[i] = sc[j]; out.s[i] = spyS200[j]; out.vol[i] = spyVol252[j]; out.hi[i] = spyHi252[j];
    out.c1[i] = j >= 1 ? sc[j - 1] : NaN; out.v[i] = sv[j]; out.v1[i] = j >= 1 ? sv[j - 1] : NaN;
    out.mom[i] = j >= 252 ? sc[j - 21] / sc[j - 252] - 1 : NaN;
    out.mom6[i] = j >= 126 ? sc[j - 5] / sc[j - 126] - 1 : NaN;
  }
  return out;
}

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

function dow(date) { return new Date(date + 'T00:00:00Z').getUTCDay(); }
function nextWeekdayMonth(date) {
  const d = dow(date), add = d === 5 ? 3 : d === 6 ? 2 : 1;
  return new Date(Date.parse(date + 'T00:00:00Z') + add * 86400000).toISOString().slice(5, 7);
}

const START = '2008-01-01';
const cal = spyBars.date.filter((d) => d >= START);
const calIdx = new Map(cal.map((d, i) => [d, i]));
const T = cal.length;

const spyAdjOnCal = new Float64Array(T).fill(NaN);
for (let i = 0; i < spyBars.date.length; i++) {
  const ci = calIdx.get(spyBars.date[i]);
  if (ci !== undefined) spyAdjOnCal[ci] = spyBars.adj[i];
}
const spyCalRet = new Float64Array(T);
for (let t = 1; t < T; t++) spyCalRet[t] = spyAdjOnCal[t] / spyAdjOnCal[t - 1] - 1;

console.error(`Precomputing ${universe.length} stocks (<500 cap), calendar ${cal[0]}..${cal[T - 1]} (${T} days)...`);
const prepped = [];
for (const st of universe) {
  const b = st.bars;
  const n = b.date.length;
  const c = Float64Array.from(b.c), o = Float64Array.from(b.o), h = Float64Array.from(b.h), l = Float64Array.from(b.l), v = Float64Array.from(b.v);
  const table = st.R && Object.keys(st.R).length ? fyTable(st.R, st.splits, st.Y) : null;
  const fund = dailyFundamentals(table, b.date, b.c);
  const shChg = dailyShChg(table, b.date);
  const spy = alignSpy(b.date);

  const sma50 = sma(c, 50), sma200 = sma(c, 200), hi52 = highest(h, 252), lo52 = lowest(l, 252), hi126 = highest(h, 126);
  const atr = atrF(h, l, c, 20), atr10 = atrF(h, l, c, 10), atr50 = atrF(h, l, c, 50);
  const ret = new Float64Array(n).fill(NaN);
  for (let i = 1; i < n; i++) ret[i] = c[i] / c[i - 1] - 1;
  const vol = stdev(ret, 252), vol60 = stdev(ret, 60);
  const mom121 = new Float64Array(n).fill(NaN), mom61 = new Float64Array(n).fill(NaN);
  for (let i = 252; i < n; i++) mom121[i] = c[i - 21] / c[i - 252] - 1;
  for (let i = 126; i < n; i++) mom61[i] = c[i - 5] / c[i - 126] - 1;
  const rsi2s = rsi(c, 2), rsi4s = rsi(c, 4);
  const lowest7 = lowest(c, 7);
  const volAvg = sma(v, 50);
  const hi252p = shift(highest(h, 252), 1);
  const hi10p = shift(highest(h, 10), 1), hi20p = shift(highest(h, 20), 1);
  const rngHiS = shift(highest(h, 40), 1), rngLoS = shift(lowest(l, 40), 1);
  const upv = new Float64Array(n), dnv = new Float64Array(n);
  for (let i = 1; i < n; i++) { upv[i] = c[i] > c[i - 1] ? v[i] : 0; dnv[i] = c[i] < c[i - 1] ? v[i] : 0; }
  const upVolS = rsum(upv, 20), dnVolS = rsum(dnv, 20);
  const obv = new Float64Array(n);
  for (let i = 1; i < n; i++) obv[i] = obv[i - 1] + (c[i] > c[i - 1] ? v[i] : c[i] < c[i - 1] ? -v[i] : 0);

  // Round 40: Pocket Pivot (max down-day vol in prior 10 bars), Weinstein RS line, Brian Shannon AVWAP from 252-bar low
  const maxDnVol10 = new Float64Array(n).fill(NaN);
  for (let i = 10; i < n; i++) {
    let mx = 0;
    for (let k = i - 10; k < i; k++) if (k > 0 && c[k] < c[k - 1] && v[k] > mx) mx = v[k];
    maxDnVol10[i] = mx;
  }
  const rs = new Float64Array(n).fill(NaN);
  for (let i = 0; i < n; i++) if (spy.c[i] > 0) rs[i] = c[i] / spy.c[i];
  const rsSma50 = sma(rs, 50);

  // Causal AVWAP anchored to the 252-bar lowest-low bar (re-anchors whenever a new 252-bar low prints)
  const avwap = new Float64Array(n).fill(NaN);
  let ancIdx = 0, cumPV = 0, cumV = 0;
  for (let i = 0; i < n; i++) {
    const tp = (h[i] + l[i] + c[i]) / 3;
    if (i === 0 || l[i] <= lo52[i] || i - ancIdx > 252) {
      // find lowest low in [max(0, i-251)..i]
      let loI = i, loV = l[i];
      for (let k = Math.max(0, i - 251); k < i; k++) if (l[k] < loV) { loV = l[k]; loI = k; }
      ancIdx = loI; cumPV = 0; cumV = 0;
      for (let k = ancIdx; k <= i; k++) { const tk = (h[k] + l[k] + c[k]) / 3; cumPV += tk * v[k]; cumV += v[k]; }
    } else {
      cumPV += tp * v[i]; cumV += v[i];
    }
    avwap[i] = cumV > 0 ? cumPV / cumV : c[i];
  }

  const openCal = new Float64Array(T).fill(NaN), closeCal = new Float64Array(T).fill(NaN), adjRetCal = new Float64Array(T);
  for (let i = 0; i < n; i++) {
    const ci = calIdx.get(b.date[i]);
    if (ci !== undefined) {
      const f = b.adj[i] / b.c[i];
      openCal[ci] = b.o[i] * f;
      closeCal[ci] = b.adj[i];
    }
  }
  for (let t = 1; t < T; t++) {
    if (isNa(closeCal[t])) closeCal[t] = closeCal[t - 1];
    if (closeCal[t - 1] > 0) adjRetCal[t] = closeCal[t] / closeCal[t - 1] - 1;
  }

  prepped.push({
    ...st, n, dates: b.date, o, h, l, c, v, adj: b.adj, fund, shChg, spy,
    sma50, sma200, hi52, lo52, hi126, atr, atr10, atr50, ret, vol, vol60, mom121, mom61,
    rsi2s, rsi4s, lowest7, volAvg, hi252p, hi10p, hi20p, rngHiS, rngLoS, upVolS, dnVolS, obv,
    maxDnVol10, rs, rsSma50, avwap,
    openCal, closeCal, adjRetCal,
  });
}

function runStock(S, cfg) {
  const P = { ...DEFAULTS, ...cfg };
  const { n, dates, o, h, l, c, v, fund, shChg, spy, sma50, sma200, hi52, lo52, hi126, atr, atr10, atr50, ret, vol, vol60, mom121, mom61, rsi2s, rsi4s, lowest7, volAvg, hi252p, hi10p, hi20p, rngHiS, rngLoS, upVolS, dnVolS, obv, maxDnVol10, rs, rsSma50, avwap } = S;

  let regimeOn = true, regBelow = 0, ftdOn = false, ftdLow = NaN, ftdD = -1, inCorr = false;
  let wy = 0, state = 0, armBar = NaN, armPx = NaN, entryPx = NaN, stopLvl = NaN, hiClose = NaN, lastBuy = NaN, belowCnt = 0, posU = 0, lowQCnt = 0;
  let prevIsME = false;
  let clxBar = -999, clxHi = NaN;
  let accOrSosBar = -999;

  const orders = [];
  const logEvents = [];
  const posByCal = new Float64Array(T);
  let curPosNext = 0;

  for (let i = 0; i < n; i++) {
    const ciNext = i + 1 < n ? calIdx.get(dates[i + 1]) : undefined;
    if (ciNext !== undefined) posByCal[ciNext] = curPosNext;

    const close = c[i], high = h[i], low = l[i], open = o[i], vA = volAvg[i];
    const s200Up = sma200[i] > (i >= 20 ? sma200[i - 20] : NaN);
    const s50Up = sma50[i] > (i >= 10 ? sma50[i - 10] : NaN);

    // Wyckoff phase & structural cause tracking
    const rngHi = rngHiS[i], rngLo = rngLoS[i];
    const upVol = upVolS[i], dnVol = dnVolS[i];
    const bigVol = v[i] > vA * P.wyVol;
    const wyUp = close > sma200[i] && sma50[i] > sma200[i] && s200Up;
    const wyDn = close < sma200[i] && sma50[i] < sma200[i] && !s200Up;
    let nearTop = false;
    for (let k = i, cnt = 0; k >= 0 && cnt <= 120; k--, cnt++) { if (h[k] >= hi52[k]) { nearTop = true; break; } }
    if (!isNa(sma200[i])) {
      if (wy === 0) wy = wyUp ? 2 : wyDn ? 4 : close > (hi52[i] + lo52[i]) / 2 ? 3 : 1;
      else if (wy === 1) {
        accOrSosBar = i;
        if (close > rngHi && bigVol && close > sma200[i]) { wy = 2; accOrSosBar = i; }
        else if (wyUp) wy = 2;
        else if (wyDn && close < rngLo) wy = 4;
      } else if (wy === 2) {
        if (wyDn) wy = 4;
        else if (close < sma200[i] || (close < sma50[i] && dnVol > upVol * P.wyDnUp && nearTop)) wy = 3;
      } else if (wy === 3) {
        if (close < rngLo && bigVol) wy = 4;
        else if (wyDn) wy = 4;
        else if (wyUp && close > rngHi && (!cfg.distAbsorb || upVol >= dnVol)) wy = 2;
      } else if (wy === 4) {
        if (!wyDn && close > sma50[i]) { wy = wyUp ? 2 : 1; if (wy === 1) accOrSosBar = i; }
      }
    }
    if (wy === 1) accOrSosBar = i;

    const ibs = high === low ? 0.5 : (close - low) / (high - low);
    const upthr = wy === 3 && high > rngHi && close < rngHi;
    const buyClx = wy === 2 && v[i] > vA * 2.5 && high >= hi52[i];
    if (cfg.clx && ((buyClx && ibs < 0.5) || upthr)) { clxBar = i; clxHi = high; }
    if (clxBar >= 0 && close > clxHi) clxBar = -999;
    const clxBlock = cfg.clx && (i - clxBar <= 15);

    const obvAcc = i >= 20 && vA > 0 ? (obv[i] - obv[i - 20]) / (20 * vA) - (close / c[i - 20] - 1) : NaN;
    const fundPts = fund.fundPts[i], fundMax = fund.fundMax[i];
    const corePts = fund.corePts[i], coreMax = fund.coreMax[i];
    const coreScore = coreMax > 0 ? corePts / coreMax : NaN;
    const mom12Ok = isNa(spy.mom[i]) ? mom121[i] > 0 : mom121[i] > spy.mom[i];
    const mom6Ok = isNa(spy.mom6[i]) ? mom61[i] > 0 : mom61[i] > spy.mom6[i];

    // Early Wyckoff Accumulation -> Markup (SOS) turnaround (strictly requires verified coreScore >= 50%, never assumed!)
    const wySosTurn = Boolean(
      cfg.wySos &&
      (i - accOrSosBar <= 90) &&
      wy === 2 &&
      s50Up &&
      mom6Ok &&
      !isNa(obvAcc) && obvAcc >= 0 &&
      close >= hi126[i] * 0.88 &&
      close <= sma200[i] * 1.25 &&
      !isNa(coreScore) && coreScore >= 0.50
    );

    const momOk = mom12Ok || wySosTurn;
    const q1 = momOk ? 2 : 0, n1 = isNa(mom121[i]) && !(wySosTurn && !isNa(mom61[i])) ? 0 : 2;
    const q2 = close > sma200[i] ? 1 : 0, n2 = isNa(sma200[i]) ? 0 : 1;
    const q3 = vol[i] < spy.vol[i] * 1.5 ? 1 : 0, n3 = !isNa(vol[i]) && !isNa(spy.vol[i]) ? 1 : 0;
    const totalPts = fundPts + q1 + q2 + q3, totalMax = fundMax + n1 + n2 + n3;
    const score = totalMax > 0 ? totalPts / totalMax : NaN;

    const leaderOk = P.useLeader && momOk && (!isNa(mom121[i]) || wySosTurn) &&
      (close >= hi52[i] * (1 - P.leaderNear / 100) || wySosTurn) && coreScore >= 0.5;
    const lowData = P.useLowData && fundMax < 6;
    const qualOk = lowData || score >= P.entryThr || leaderOk;
    const leaderHold = P.useLeader && momOk && (!isNa(mom121[i]) || wySosTurn) &&
      (close >= hi52[i] * (1 - Math.max(P.leaderNear, P.leaderStay) / 100) || (cfg.wySos && (i - accOrSosBar <= 110) && close >= hi126[i] * 0.85)) && coreScore >= 0.5;
    const qualHold = lowData || score >= P.entryThr || leaderHold;
    const exitQ = !isNa(coreScore) ? coreScore : score;
    const qBad = !lowData && exitQ < P.avoidThr;

    // Market regime
    const spyC = spy.c[i], spyS = spy.s[i], spyHi = spy.hi[i], spyC1 = spy.c1[i];
    if (!isNa(spyC) && !isNa(spyS)) {
      regBelow = spyC < spyS * (1 - P.regBuf / 100) ? regBelow + 1 : 0;
      if (regBelow >= P.regDays) regimeOn = false;
      else if (spyC > spyS) regimeOn = true;
    }
    if (P.useFTD && !isNa(spyC) && !isNa(spyHi) && !isNa(spyC1)) {
      if (spyC <= spyHi * (1 - P.ftdCorr / 100)) inCorr = true;
      if (inCorr) {
        if (isNa(ftdLow) || spyC < ftdLow) { ftdLow = spyC; ftdD = 0; ftdOn = false; }
        else if (ftdD >= 0) {
          if (ftdD === 0 && spyC > spyC1) ftdD = 1;
          else if (ftdD >= 1) ftdD += 1;
          if (ftdD >= P.ftdDay && spyC / spyC1 - 1 >= P.ftdGain / 100 && spy.v[i] > spy.v1[i] && !ftdOn) ftdOn = true;
        }
      }
      if (spyC >= spyHi) { inCorr = false; ftdLow = NaN; ftdD = -1; ftdOn = false; }
    }
    const regimeOk = !P.useRegime || (spy.have && (regimeOn || (P.useFTD && ftdOn)));

    const earlyRecOk = Boolean(cfg.earlyRec && wy === 2 && sma50[i] > sma200[i] && s50Up && close > sma200[i] && close >= hi52[i] * 0.65);
    const trendOk = (close > sma200[i] && sma50[i] > sma200[i] && s200Up && (close >= hi52[i] * 0.75 || wySosTurn)) || earlyRecOk;
    const d7 = close <= lowest7[i];
    const gapBar = Math.abs(open / (i ? c[i - 1] : NaN) - 1) > P.gapSkip / 100;
    const zoneB = close > sma200[i] && (rsi2s[i] <= P.rsi2Lvl || rsi4s[i] < P.rsi4Lvl || (P.useD7 && d7));

    // Wyckoff VSA No-Supply Pullback & Anti-Parabolic Extension Guard
    const vsaKnife = cfg.nosup && vA > 0 && v[i] > vA * 1.5 && i > 0 && close < c[i - 1];
    const overExt = Boolean(cfg.noExt && (close > sma200[i] * 1.30 || close > sma50[i] * 1.15));
    // Round 40 orthogonal principles combined with Wyckoff
    const rsOk = !cfg.weinstein || (!isNa(rs[i]) && !isNa(rsSma50[i]) && rs[i] > rsSma50[i]);
    const avwapOk = !cfg.avwap || (!isNa(avwap[i]) && close > avwap[i]);
    const pocketTrig = Boolean(cfg.pocket && i > 0 && close > c[i - 1] && close > sma50[i] && ibs >= 0.5 && maxDnVol10[i] > 0 && v[i] > maxDnVol10[i]);
    const vcpTrig = Boolean(cfg.vcp && !isNa(atr10[i]) && !isNa(atr50[i]) && atr10[i] < 0.85 * atr50[i] && close > hi10p[i] && v[i] > vA * 1.2);
    const donchTrig = Boolean(cfg.donch && close > hi20p[i] && v[i] > vA);

    const trigger = ((zoneB && ibs <= P.ibsMax && !gapBar && !vsaKnife && !overExt) || pocketTrig || vcpTrig || donchTrig) && rsOk && avwapOk;
    const brkUp = P.useBrk && close > hi252p[i] && v[i] > vA * P.brkVol;
    const wyBlock = P.useWyck && (wy === 3 || wy === 4);
    const setupOk = trendOk && qualOk && !qBad && regimeOk && !wyBlock && !clxBlock && rsOk && avwapOk;

    lowQCnt = qBad ? lowQCnt + 1 : 0;
    belowCnt = close < sma200[i] ? belowCnt + 1 : 0;
    const isME = nextWeekdayMonth(dates[i]) !== dates[i].slice(5, 7);
    const newMonth = i > 0 && dates[i].slice(5, 7) !== dates[i - 1].slice(5, 7);
    const meCheck = isME || (newMonth && !prevIsME);
    const trendChk = !P.trendME || meCheck;

    let armSig = false, buySig = false, starterSig = false, addSig = false, exitSig = false, exitWhy = '';

    if (state === 2) {
      hiClose = Math.max(hiClose, close);
      let effTrail = P.trailMult;
      if (cfg.wyTrail && (wy === 3 || wy === 4)) effTrail = Math.min(effTrail, 5.0);
      if (cfg.wyWeinEx && (wy === 3 || wy === 4) && close < sma50[i] && !isNa(rs[i]) && !isNa(rsSma50[i]) && rs[i] < rsSma50[i]) effTrail = Math.min(effTrail, 6.0);
      if (cfg.profitLock && hiClose >= entryPx * 1.20) effTrail = Math.min(effTrail, 6.0);
      stopLvl = Math.max(stopLvl, hiClose - effTrail * atr[i]);
      if (cfg.profitLock && hiClose >= entryPx * 1.20) stopLvl = Math.max(stopLvl, entryPx);
      const stopHit = close < stopLvl;
      const trendBreak = trendChk && (close < sma200[i] * (1 - P.trendBuf / 100) || belowCnt >= P.trendDays);
      const scoreBreak = P.exitOnScore && lowQCnt >= P.scoreDays;
      if (stopHit || trendBreak || scoreBreak) {
        exitSig = true; exitWhy = (stopHit ? 'STOP' : '') + (trendBreak ? (stopHit ? '+' : '') + 'TREND' : '') + (scoreBreak ? (stopHit || trendBreak ? '+' : '') + 'SCORE' : '');
        state = 0; posU = 0;
      } else {
        const safeAdd = !cfg.safeAdd || (close <= entryPx * 1.10 && close <= sma50[i] * 1.12 && !clxBlock);
        if (posU < 1 && (trigger || brkUp) && regimeOk && !wyBlock && close > sma50[i] && qualHold && (isNa(lastBuy) || i - lastBuy >= 10) && safeAdd) {
          addSig = true; lastBuy = i; posU = 1.0;
        }
      }
    } else if (state === 1) {
      if (close < sma200[i] || sma50[i] < sma200[i] || qBad || !qualHold || !regimeOk || wyBlock) { state = 0; }
      else if ((trigger || brkUp) && !clxBlock) buySig = true;
      else if (i - armBar >= P.maxWait) {
        if (cfg.noExt) {
          if (!overExt && !clxBlock) starterSig = true;
          else state = 0; // cancel extended setup instead of chasing or re-anchoring at the top
        } else if (cfg.stepCause) {
          if (close <= armPx * 1.08 && close <= sma50[i] * 1.12 && !clxBlock) {
            starterSig = true;
          } else {
            armBar = i; armPx = close;
          }
        } else if (P.timeoutAct === 'Buy starter') {
          starterSig = true;
        }
      }
    } else if (setupOk) {
      armSig = true; armBar = i; armPx = close; state = 1;
      if (brkUp) buySig = true;
    }

    if (buySig || starterSig) {
      lowQCnt = 0; state = 2;
      posU = buySig ? 1.0 : 0.5;
      entryPx = close; hiClose = close;
      stopLvl = Math.max(close - P.initMult * atr[i], close * (1 - P.maxInitPct / 100));
      lastBuy = i;
    }
    prevIsME = isME;

    if (armSig) logEvents.push({ date: dates[i], kind: 'SETUP', px: close });
    if (buySig) logEvents.push({ date: dates[i], kind: 'BUY', px: close });
    if (starterSig) logEvents.push({ date: dates[i], kind: 'HALF', px: close });
    if (addSig) logEvents.push({ date: dates[i], kind: 'ADD', px: close });
    if (exitSig) logEvents.push({ date: dates[i], kind: 'SELL ' + exitWhy, px: close });

    if (i + 1 >= n) continue;
    const liqOk = close >= 5 && vA * close >= 5e6;
    if (exitSig) curPosNext = 0;
    else if ((buySig || starterSig || addSig) && liqOk) curPosNext = posU;
    if (ciNext !== undefined) posByCal[ciNext] = curPosNext;

    if (ciNext === undefined) continue;
    if (exitSig) {
      orders.push({ execT: ciNext, sym: S.sym, cohort: S.cohort, kind: 'SELL', why: exitWhy });
    } else if (buySig || starterSig || addSig) {
      const buyb = Number.isFinite(shChg[i]) ? 1 - shChg[i] : NaN;
      let minRet60 = 0;
      if (i >= 60) { for (let k = i - 59; k <= i; k++) if (ret[k] < minRet60) minRet60 = ret[k]; }
      const annVol60 = vol60[i] * Math.sqrt(252);
      const lrisk = Number.isFinite(annVol60) && hi52[i] > 0 ? -annVol60 + (close / hi52[i] - 1) + minRet60 * 3 : NaN;
      const zParts = [];
      if (Number.isFinite(buyb)) zParts.push(clamp(buyb / 0.04, -2, 2));
      if (Number.isFinite(obvAcc)) zParts.push(clamp(obvAcc / 0.4, -2, 2));
      if (Number.isFinite(score)) zParts.push(clamp((score - 0.5) * 4, -2, 2));
      if (Number.isFinite(lrisk)) zParts.push(clamp((lrisk + 0.75) / 0.4, -2, 2));
      const pri4 = zParts.length ? zParts.reduce((a, b2) => a + b2, 0) / zParts.length : -99;
      orders.push({
        execT: ciNext, sym: S.sym, cohort: S.cohort,
        kind: buySig ? 'BUY' : starterSig ? 'HALF' : 'ADD',
        liqOk, pri4,
      });
    }
  }
  return { orders, posByCal, logEvents, finalState: state };
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const stockMap = new Map(prepped.map((s) => [s.sym, s]));

function evaluateVariant(cfg, { K = 10, cost = 0.001, useRank = false, seeds = 15, cohort = null } = {}) {
  const ordersByDay = Array.from({ length: T }, () => []);
  const posList = [];
  const trades = [];

  for (const S of prepped) {
    if (cohort && S.cohort !== cohort) continue;
    const { orders, posByCal } = runStock(S, cfg);
    posList.push({ S, posByCal });
    let legs = [];
    for (const o of orders) {
      ordersByDay[o.execT].push(o);
      if (o.kind === 'SELL') {
        const pxOut = Number.isFinite(S.openCal[o.execT]) ? S.openCal[o.execT] : S.closeCal[o.execT];
        for (const lg of legs) {
          trades.push({ dateIn: cal[lg.t], dateOut: cal[o.execT], ret: (pxOut * (1 - cost)) / (lg.px * (1 + cost)) - 1 });
        }
        legs = [];
      } else if (o.liqOk && Number.isFinite(S.openCal[o.execT])) {
        legs.push({ t: o.execT, px: S.openCal[o.execT] });
      }
    }
  }

  const pooledRet = new Float64Array(T);
  for (let t = 1; t < T; t++) {
    let sumW = 0, sumWR = 0;
    for (const { S, posByCal } of posList) {
      const w = posByCal[t - 1];
      if (w > 0) { sumW += w; sumWR += w * S.adjRetCal[t]; }
    }
    pooledRet[t] = sumW > 0 ? sumWR / Math.max(10, sumW) : 0;
  }

  const actualSeeds = useRank ? 1 : seeds;
  const runs = [];
  for (let s = 0; s < actualSeeds; s++) {
    const rng = mulberry32(s + 101);
    let cash = 1.0, prevEq = 1.0;
    const held = new Map();
    const dailyRet = new Float64Array(T);
    for (let t = 0; t < T; t++) {
      const od = ordersByDay[t];
      for (const x of od) {
        if (x.kind !== 'SELL') continue;
        const h = held.get(x.sym); if (!h) continue;
        const st = stockMap.get(x.sym);
        const px = Number.isFinite(st.openCal[t]) ? st.openCal[t] : st.closeCal[t];
        cash += h.sh * px * (1 - cost); held.delete(x.sym);
      }
      for (const x of od) {
        if (x.kind !== 'ADD') continue;
        const h = held.get(x.sym); if (!h) continue;
        const px = stockMap.get(x.sym).openCal[t]; if (!Number.isFinite(px)) continue;
        const amt = Math.min(0.5 * (prevEq / K), cash);
        if (amt > 0) { h.sh += amt / (px * (1 + cost)); cash -= amt; }
      }
      const free = K - held.size;
      if (free > 0) {
        const cand = od.filter((x) => (x.kind === 'BUY' || x.kind === 'HALF') && x.liqOk && !held.has(x.sym));
        if (cand.length) {
          if (useRank) cand.sort((a, b) => (b.pri4 !== a.pri4 ? b.pri4 - a.pri4 : a.sym < b.sym ? -1 : 1));
          else for (let i = cand.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [cand[i], cand[j]] = [cand[j], cand[i]]; }
          let filled = 0;
          for (const x of cand) {
            if (filled >= free) break;
            const px = stockMap.get(x.sym).openCal[t]; if (!Number.isFinite(px)) continue;
            const amt = Math.min((x.kind === 'BUY' ? 1.0 : 0.5) * (prevEq / K), cash);
            if (amt <= 0) continue;
            held.set(x.sym, { sh: amt / (px * (1 + cost)) }); cash -= amt; filled++;
          }
        }
      }
      let eq = cash;
      for (const [sym, h] of held) eq += h.sh * stockMap.get(sym).closeCal[t];
      dailyRet[t] = eq / prevEq - 1; prevEq = eq;
    }
    runs.push(dailyRet);
  }

  const avgK10 = new Float64Array(T);
  for (let t = 0; t < T; t++) {
    let sm = 0; for (const r of runs) sm += r[t];
    avgK10[t] = sm / runs.length;
  }
  return { pooledRet, runs, avgK10, trades };
}

function calcStats(ret, a, b, annualize = true) {
  let eq = 1, peak = 1, dd = 0, sum = 0, sum2 = 0, n = 0;
  for (let t = 0; t < T; t++) {
    if (cal[t] < a || cal[t] > b) continue;
    const r = ret[t]; eq *= 1 + r; if (eq > peak) peak = eq;
    const d = eq / peak - 1; if (d < dd) dd = d;
    sum += r; sum2 += r * r; n++;
  }
  const mean = sum / n;
  const std = Math.sqrt(Math.max(0, sum2 / n - mean * mean) * (n / (n - 1)));
  return {
    cagr: annualize ? (Math.pow(eq, 252 / n) - 1) * 100 : (eq - 1) * 100,
    dd: dd * 100,
    sh: std > 0 ? (mean / std) * Math.sqrt(252) : 0,
  };
}
const median = (arr) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };

const SPLITS = {
  DEV:  ['2008-01-01', '2017-12-31', true],
  VAL:  ['2018-01-01', '2021-12-31', true],
  TEST: ['2022-01-01', '2026-12-03', true],
  M6:   ['2026-06-03', '2026-12-03', false], // unannualized 6-month return
};

const DEVVAL_ONLY = process.argv.includes('--devval');
const COST = Number(process.argv.find((a) => /^0\.\d+$/.test(a)) || 0.001);

const FAMILY = [
  { id: 'CUR',           cfg: { entryThr: 0.65 }, rank: false },
  { id: 'CUR_50',        cfg: { entryThr: 0.50 }, rank: false },
  { id: 'P2_VCP_65',     cfg: { entryThr: 0.65, vcp: true }, rank: false },
  { id: 'P2_VCP_50',     cfg: { entryThr: 0.50, vcp: true }, rank: false },
  { id: 'P6_WYWEIN_65',  cfg: { entryThr: 0.65, wyWeinEx: true }, rank: false },
  { id: 'P6_WYWEIN_50',  cfg: { entryThr: 0.50, wyWeinEx: true }, rank: false },
  { id: 'C1_VCP_WW_65',  cfg: { entryThr: 0.65, vcp: true, wyWeinEx: true }, rank: false },
  { id: 'C2_VCP_WW_50',  cfg: { entryThr: 0.50, vcp: true, wyWeinEx: true }, rank: false },
  { id: 'C3_VCP_AV_50',  cfg: { entryThr: 0.50, vcp: true, avwap: true }, rank: false },
  { id: 'C4_ALL3_50',    cfg: { entryThr: 0.50, vcp: true, wyWeinEx: true, avwap: true }, rank: false },
  { id: 'C5_VCP_WW_PR',  cfg: { entryThr: 0.50, vcp: true, wyWeinEx: true }, rank: true },
];

console.log(`=== Round 40 ${DEVVAL_ONLY ? 'DEV+VAL ONLY' : 'Full Evaluation'} (${universe.length} stocks < 500 cap, next-open dividend-adjusted, ${(COST * 100).toFixed(2)}%/side) ===\n`);

const pooledCsv = {};
const k10Csv = {};
const evalCache = new Map();

for (const v of FAMILY) {
  const res = evaluateVariant(v.cfg, { K: 10, cost: COST, useRank: v.rank, seeds: 15 });
  evalCache.set(v.id, res);
  if (v.id !== 'CUR_40') {
    pooledCsv[v.id] = res.pooledRet;
    k10Csv[v.id] = res.avgK10;
  }
}

console.log('--- A. POOLED ALL-SIGNALS PORTFOLIO (Chart-Level Signal Accuracy Across All 478 Stocks) ---');
console.log('Variant       | DEV 2008-17 (CAGR/Sh/DD) | VAL 2018-21 (CAGR/Sh/DD) | TEST 2022-26 (CAGR/Sh/DD) | Last 6M Ret/DD | MeanTr | Win% | Loss>=10%');
console.log('-'.repeat(145));
for (const v of FAMILY) {
  const { pooledRet, trades } = evalCache.get(v.id);
  const sD = calcStats(pooledRet, ...SPLITS.DEV);
  const sV = calcStats(pooledRet, ...SPLITS.VAL);
  const sT = DEVVAL_ONLY ? { cagr: NaN, sh: NaN, dd: NaN } : calcStats(pooledRet, ...SPLITS.TEST);
  const s6 = DEVVAL_ONLY ? { cagr: NaN, dd: NaN } : calcStats(pooledRet, ...SPLITS.M6);
  const meanTr = (trades.reduce((a, x) => a + x.ret, 0) / trades.length * 100).toFixed(2);
  const winP = (trades.filter((x) => x.ret > 0).length / trades.length * 100).toFixed(1);
  const loss10 = (trades.filter((x) => x.ret <= -0.10).length / trades.length * 100).toFixed(1);
  console.log([
    v.id.padEnd(13),
    `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`.padEnd(25),
    `${s6.cagr.toFixed(2).padStart(6)}% ${s6.dd.toFixed(1).padStart(5)}%`,
    `${meanTr.padStart(5)}%`,
    `${winP}%`,
    `${loss10.padStart(5)}%`,
  ].join(' | '));
}
{
  const sD = calcStats(spyCalRet, ...SPLITS.DEV), sV = calcStats(spyCalRet, ...SPLITS.VAL), sT = calcStats(spyCalRet, ...SPLITS.TEST), s6 = calcStats(spyCalRet, ...SPLITS.M6);
  console.log([
    'SPY_BH'.padEnd(13),
    `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`.padEnd(25),
    `${s6.cagr.toFixed(2).padStart(6)}% ${s6.dd.toFixed(1).padStart(5)}%`,
    'benchmark',
  ].join(' | '));
}

console.log('\n--- B. REALISTIC K=10 POSITION PORTFOLIO (10 Slots, Next-Open Fills, 0.10%/side) ---');
console.log('Variant       | DEV 2008-17 (CAGR/Sh/DD) | VAL 2018-21 (CAGR/Sh/DD) | TEST 2022-26 (CAGR/Sh/DD) | Last 6M Ret/DD | 2012-26 Full (CAGR/Sh/DD)');
console.log('-'.repeat(145));
for (const v of FAMILY) {
  const { runs } = evalCache.get(v.id);
  const fmt = (sp) => {
    const st = runs.map((r) => calcStats(r, ...SPLITS[sp]));
    return `${median(st.map((x) => x.cagr)).toFixed(2).padStart(6)}% ${median(st.map((x) => x.sh)).toFixed(2)} ${median(st.map((x) => x.dd)).toFixed(1).padStart(6)}%`;
  };
  const st6 = runs.map((r) => calcStats(r, ...SPLITS.M6));
  const stFull = runs.map((r) => calcStats(r, '2012-01-01', '2026-12-03', true));
  console.log([
    v.id.padEnd(13),
    fmt('DEV').padEnd(24),
    fmt('VAL').padEnd(24),
    (DEVVAL_ONLY ? '         (hidden)        ' : fmt('TEST')).padEnd(25),
    DEVVAL_ONLY ? '   (hidden)  ' : `${median(st6.map((x) => x.cagr)).toFixed(2).padStart(6)}% ${median(st6.map((x) => x.dd)).toFixed(1).padStart(5)}%`,
    DEVVAL_ONLY ? '        (hidden)' : `${median(stFull.map((x) => x.cagr)).toFixed(2).padStart(6)}% ${median(stFull.map((x) => x.sh)).toFixed(2)} ${median(stFull.map((x) => x.dd)).toFixed(1).padStart(6)}%`,
  ].join(' | '));
}
{
  const sD = calcStats(spyCalRet, ...SPLITS.DEV), sV = calcStats(spyCalRet, ...SPLITS.VAL), sT = calcStats(spyCalRet, ...SPLITS.TEST), s6 = calcStats(spyCalRet, ...SPLITS.M6), sF = calcStats(spyCalRet, '2012-01-01', '2026-12-03', true);
  console.log([
    'SPY_BH'.padEnd(13),
    `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`.padEnd(24),
    `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`.padEnd(25),
    `${s6.cagr.toFixed(2).padStart(6)}% ${s6.dd.toFixed(1).padStart(5)}%`,
    `${sF.cagr.toFixed(2).padStart(6)}% ${sF.sh.toFixed(2)} ${sF.dd.toFixed(1).padStart(6)}%`,
  ].join(' | '));
}

if (DEVVAL_ONLY) process.exit(0);

// Sub-cohort check on TEST (CACHE_346 vs U330_132)
console.log('\n--- C. SUB-COHORT CHECK ON TEST 2022-26 (Pooled CAGR / Sharpe / MaxDD) ---');
for (const vid of ['CUR', 'CUR_50', 'P2_VCP_50', 'C1_VCP_WW_65', 'C2_VCP_WW_50', 'C3_VCP_AV_50', 'C4_ALL3_50']) {
  const v = FAMILY.find((x) => x.id === vid);
  if (!v) continue;
  const cA = calcStats(evaluateVariant(v.cfg, { cohort: 'CACHE_346', seeds: 1 }).pooledRet, ...SPLITS.TEST);
  const cB = calcStats(evaluateVariant(v.cfg, { cohort: 'U330_132', seeds: 1 }).pooledRet, ...SPLITS.TEST);
  console.log(`${v.id.padEnd(13)} | CACHE_346: ${cA.cagr.toFixed(2).padStart(6)}% / ${cA.sh.toFixed(2)} / ${cA.dd.toFixed(1)}% | U330_132 (w/ laggards): ${cB.cagr.toFixed(2).padStart(6)}% / ${cB.sh.toFixed(2)} / ${cB.dd.toFixed(1)}%`);
}

// Last 1-Year (2025-12-03 .. 2026-12-03) check on Pooled 478 stocks AND 200-stock random subset
console.log('\n--- D. LAST 1 YEAR (2025-12-03 .. 2026-12-03) POOLED & K=10 ---');
for (const v of FAMILY) {
  const { pooledRet, runs } = evalCache.get(v.id);
  const p1 = calcStats(pooledRet, '2025-12-03', '2026-12-03', false);
  const k1 = runs.map((r) => calcStats(r, '2025-12-03', '2026-12-03', false));
  console.log(`${v.id.padEnd(14)} | Pooled 1Y: ${p1.cagr.toFixed(2).padStart(6)}% (Sh ${p1.sh.toFixed(2)}, DD ${p1.dd.toFixed(1)}%) | K=10 1Y: ${median(k1.map(x=>x.cagr)).toFixed(2).padStart(6)}% (Sh ${median(k1.map(x=>x.sh)).toFixed(2)}, DD ${median(k1.map(x=>x.dd)).toFixed(1)}%)`);
}
{
  const s1 = calcStats(spyCalRet, '2025-12-03', '2026-12-03', false);
  console.log(`${'SPY_BH'.padEnd(14)} | Pooled 1Y: ${s1.cagr.toFixed(2).padStart(6)}% (Sh ${s1.sh.toFixed(2)}, DD ${s1.dd.toFixed(1)}%)`);
}

// Save CSVs for SPA / PBO / DSR gates
const saveCsv = (p, map) => {
  const ids = Object.keys(map);
  const lines = [['date', ...ids].join(',')];
  for (let t = 0; t < T; t++) lines.push([cal[t], ...ids.map((id) => map[id][t].toFixed(7))].join(','));
  fs.writeFileSync(p, lines.join('\n') + '\n');
};
if (COST === 0.001 && fs.existsSync(BT)) {
  saveCsv(path.join(BT, 'r40_pooled_daily.csv'), pooledCsv);
  saveCsv(path.join(BT, 'r40_k10_daily.csv'), k10Csv);
}
