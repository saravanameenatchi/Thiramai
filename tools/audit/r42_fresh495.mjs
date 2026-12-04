// Round 41: Deep Architectural Study — With vs Without Wyckoff & Alternative Indicator Principles vs SPY and 8787
// Strictly < 500 stocks (U478: 346 cached US equities + 132 balanced 11-sector U330 stocks w/ laggards).
// Tests genuinely distinct entry/exit architectures (not minor parameter tweaks) across:
//   - DEV (2008-17), VAL (2018-21), TEST (2022-26), Last 1Y (2025-12-03..2026-12-03)
//   - Pooled All-Signals AND Realistic K=10 Slot Portfolio (next-open dividend-adjusted, 0.10%/side)
//   - Exact Random 200-Stock 1Y benchmark + Case-study chart diffs (ZS, AMD, CRWD, NVDA)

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

const secBt = fs.existsSync(path.join(BT, 'sec_facts.json')) ? JSON.parse(fs.readFileSync(path.join(BT, 'sec_facts.json'), 'utf8')) : {};
const tickerToCik = JSON.parse(fs.readFileSync(path.join(CACHE, 'sec/company_tickers.json'), 'utf8'));
const spyBars = JSON.parse(fs.readFileSync(path.join(CACHE, 'prices/SPY.json'), 'utf8')).bars;

const u478 = JSON.parse(fs.readFileSync(path.join(__dirname, 'u478_tickers.json'), 'utf8'));
const u478Set = new Set([...u478.cohorts.CACHE_346, ...u478.cohorts.U330_132.map((x) => x.sym), 'SPY']);

// Collect all completely fresh, zero-overlap stocks by GICS sector across r3, r4, and unused sectors
const bySector = new Map();
for (const rootName of ['r3', 'r4', 'sectors']) {
  const rootDir = path.join(BT, rootName);
  if (!fs.existsSync(rootDir)) continue;
  for (const sec of fs.readdirSync(rootDir).sort()) {
    const sd = path.join(rootDir, sec);
    if (!fs.statSync(sd).isDirectory()) continue;
    if (!bySector.has(sec)) bySector.set(sec, []);
    for (const f of fs.readdirSync(sd).sort()) {
      if (!f.endsWith('.json')) continue;
      const sym = f.slice(0, -5);
      if (u478Set.has(sym)) continue;
      bySector.get(sec).push({ sym, sec, file: path.join(sd, f), src: rootName });
      u478Set.add(sym); // prevent duplicates across r3/r4/sectors
    }
  }
}

const universe = [];
for (const [sec, items] of [...bySector.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
  let added = 0;
  for (let k = 0; k < items.length && added < 45; k++) {
    const it = items[k];
    const bars = loadBtYahoo(it.file);
    if (!bars) continue;
    const sf = path.join(BT, 'splits', it.sym + '.json');
    const splits = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')).filter((x) => x.denominator > 0).map((x) => ({ date: ymd(x.date), ratio: x.numerator / x.denominator })) : [];
    universe.push({ sym: it.sym, cohort: it.src.toUpperCase(), sector: sec, bars, splits, R: secBt[it.sym] || null, Y: null });
    added++;
  }
}
if (universe.length >= 500) throw new Error(`Universe >= 500: ${universe.length}`);

const mSpy = spyBars.date.length;
const sc = Float64Array.from(spyBars.c), sv = Float64Array.from(spyBars.v);
const spyS200 = sma(sc, 200), spyHi252 = highest(sc, 252);
const spyRet = new Float64Array(mSpy).fill(NaN);
for (let i = 1; i < mSpy; i++) spyRet[i] = sc[i] / sc[i - 1] - 1;
const spyVol252 = stdev(spyRet, 252), spyVol21 = stdev(spyRet, 21);

function alignSpy(dates) {
  const n = dates.length;
  const out = { c: new Float64Array(n).fill(NaN), s: new Float64Array(n).fill(NaN), mom: new Float64Array(n).fill(NaN), mom6: new Float64Array(n).fill(NaN), vol: new Float64Array(n).fill(NaN), rv21: new Float64Array(n).fill(NaN), c1: new Float64Array(n).fill(NaN), v: new Float64Array(n).fill(NaN), v1: new Float64Array(n).fill(NaN), hi: new Float64Array(n).fill(NaN), have: true };
  let j = -1;
  for (let i = 0; i < n; i++) {
    while (j + 1 < mSpy && spyBars.date[j + 1] <= dates[i]) j++;
    if (j < 0) continue;
    out.c[i] = sc[j]; out.s[i] = spyS200[j]; out.vol[i] = spyVol252[j]; out.rv21[i] = spyVol21[j] * Math.sqrt(252); out.hi[i] = spyHi252[j];
    out.c1[i] = j >= 1 ? sc[j - 1] : NaN; out.v[i] = sv[j]; out.v1[i] = j >= 1 ? sv[j - 1] : NaN;
    out.mom[i] = j >= 252 ? sc[j - 21] / sc[j - 252] - 1 : NaN;
    out.mom6[i] = j >= 126 ? sc[j - 5] / sc[j - 126] - 1 : NaN;
  }
  return out;
}
function dailyShChg(table, dates) {
  const n = dates.length, out = new Float64Array(n).fill(NaN);
  if (!table || !table.length) return out;
  const addDay = (s) => new Date(Date.parse(s + 'T00:00:00Z') + 86400000).toISOString().slice(0, 10);
  const rows = [...table].filter((r) => r.filed).sort((a, b) => (a.filed < b.filed ? -1 : a.filed > b.filed ? 1 : a.end < b.end ? -1 : 1)).filter((r, i, arr) => !(i + 1 < arr.length && arr[i + 1].filed === r.filed));
  const usable = rows.map((r) => addDay(r.filed));
  let k = -1;
  for (let i = 0; i < n; i++) {
    while (k + 1 < rows.length && usable[k + 1] <= dates[i]) k++;
    if (k < 0) continue;
    if (rows[k].shP > 0 && Number.isFinite(rows[k].sh)) out[i] = rows[k].sh / rows[k].shP;
  }
  return out;
}
function nextWeekdayMonth(date) {
  const d = new Date(date + 'T00:00:00Z').getUTCDay(), add = d === 5 ? 3 : d === 6 ? 2 : 1;
  return new Date(Date.parse(date + 'T00:00:00Z') + add * 86400000).toISOString().slice(5, 7);
}
function nextWeekdayWeek(date) {
  const d = new Date(date + 'T00:00:00Z').getUTCDay();
  return d === 5; // Friday
}

// Compute Supertrend (period, mult)
function calcSupertrend(h, l, c, atrArr, mult) {
  const n = c.length;
  const dir = new Int8Array(n); // 1 = bullish, -1 = bearish
  const st = new Float64Array(n).fill(NaN);
  let upper = NaN, lower = NaN, d = 1;
  for (let i = 0; i < n; i++) {
    if (isNa(atrArr[i])) continue;
    const mid = (h[i] + l[i]) / 2;
    const basicU = mid + mult * atrArr[i];
    const basicL = mid - mult * atrArr[i];
    upper = isNa(upper) || basicU < upper || c[i - 1] > upper ? basicU : upper;
    lower = isNa(lower) || basicL > lower || c[i - 1] < lower ? basicL : lower;
    if (i > 0 && !isNa(st[i - 1])) {
      if (d === -1 && c[i] > upper) d = 1;
      else if (d === 1 && c[i] < lower) d = -1;
    }
    dir[i] = d;
    st[i] = d === 1 ? lower : upper;
  }
  return { dir, st };
}

// Compute Kaufman Adaptive Moving Average (KAMA, erLen=20, fast=2, slow=30)
function calcKama(c, erLen = 20) {
  const n = c.length, out = new Float64Array(n).fill(NaN);
  const fastSC = 2 / (2 + 1), slowSC = 2 / (30 + 1);
  for (let i = erLen; i < n; i++) {
    if (isNa(out[i - 1])) { out[i] = c[i]; continue; }
    const change = Math.abs(c[i] - c[i - erLen]);
    let volSum = 0;
    for (let k = i - erLen + 1; k <= i; k++) volSum += Math.abs(c[k] - c[k - 1]);
    const er = volSum > 0 ? change / volSum : 0;
    const sc = Math.pow(er * (fastSC - slowSC) + slowSC, 2);
    out[i] = out[i - 1] + sc * (c[i] - out[i - 1]);
  }
  return out;
}

const START = '2008-01-01';
const cal = spyBars.date.filter((d) => d >= START);
const calIdx = new Map(cal.map((d, i) => [d, i]));
const T = cal.length;
const spyAdjOnCal = new Float64Array(T).fill(NaN);
for (let i = 0; i < spyBars.date.length; i++) { const ci = calIdx.get(spyBars.date[i]); if (ci !== undefined) spyAdjOnCal[ci] = spyBars.adj[i]; }
const spyCalRet = new Float64Array(T);
for (let t = 1; t < T; t++) spyCalRet[t] = spyAdjOnCal[t] / spyAdjOnCal[t - 1] - 1;

console.error(`Precomputing ${universe.length} stocks (<500 cap)...`);
const prepped = [];
for (const st of universe) {
  const b = st.bars, n = b.date.length;
  const c = Float64Array.from(b.c), o = Float64Array.from(b.o), h = Float64Array.from(b.h), l = Float64Array.from(b.l), v = Float64Array.from(b.v);
  const table = st.R && Object.keys(st.R).length ? fyTable(st.R, st.splits, st.Y) : null;
  const fund = dailyFundamentals(table, b.date, b.c);
  const shChg = dailyShChg(table, b.date);
  const spy = alignSpy(b.date);

  const sma50 = sma(c, 50), sma150 = sma(c, 150), sma200 = sma(c, 200);
  const hi52 = highest(h, 252), lo52 = lowest(l, 252), hi50p = shift(highest(h, 50), 1);
  const atr = atrF(h, l, c, 20), atr10 = atrF(h, l, c, 10), atr50 = atrF(h, l, c, 50);
  const st4 = calcSupertrend(h, l, c, atr10, 4.0);
  const kama = calcKama(c, 20);
  const ret = new Float64Array(n).fill(NaN);
  for (let i = 1; i < n; i++) ret[i] = c[i] / c[i - 1] - 1;
  const vol = stdev(ret, 252), vol60 = stdev(ret, 60);
  const mom121 = new Float64Array(n).fill(NaN), mom61 = new Float64Array(n).fill(NaN);
  for (let i = 252; i < n; i++) mom121[i] = c[i - 21] / c[i - 252] - 1;
  for (let i = 126; i < n; i++) mom61[i] = c[i - 5] / c[i - 126] - 1;
  const rsi2s = rsi(c, 2), rsi4s = rsi(c, 4), rsi14s = rsi(c, 14);
  const lowest7 = lowest(c, 7), volAvg = sma(v, 50), hi10p = shift(highest(h, 10), 1);
  const rngHiS = shift(highest(h, 40), 1), rngLoS = shift(lowest(l, 40), 1);
  const upv = new Float64Array(n), dnv = new Float64Array(n);
  for (let i = 1; i < n; i++) { upv[i] = c[i] > c[i - 1] ? v[i] : 0; dnv[i] = c[i] < c[i - 1] ? v[i] : 0; }
  const upVolS = rsum(upv, 20), dnVolS = rsum(dnv, 20);
  const obv = new Float64Array(n);
  for (let i = 1; i < n; i++) obv[i] = obv[i - 1] + (c[i] > c[i - 1] ? v[i] : c[i] < c[i - 1] ? -v[i] : 0);
  const rs = new Float64Array(n).fill(NaN);
  for (let i = 0; i < n; i++) if (spy.c[i] > 0) rs[i] = c[i] / spy.c[i];
  const rsSma50 = sma(rs, 50);
  const avwap = new Float64Array(n).fill(NaN);
  let ancIdx = 0, cumPV = 0, cumV = 0;
  for (let i = 0; i < n; i++) {
    const tp = (h[i] + l[i] + c[i]) / 3;
    if (i === 0 || l[i] <= lo52[i] || i - ancIdx > 252) {
      let loI = i, loV = l[i];
      for (let k = Math.max(0, i - 251); k < i; k++) if (l[k] < loV) { loV = l[k]; loI = k; }
      ancIdx = loI; cumPV = 0; cumV = 0;
      for (let k = ancIdx; k <= i; k++) { const tk = (h[k] + l[k] + c[k]) / 3; cumPV += tk * v[k]; cumV += v[k]; }
    } else { cumPV += tp * v[i]; cumV += v[i]; }
    avwap[i] = cumV > 0 ? cumPV / cumV : c[i];
  }

  const openCal = new Float64Array(T).fill(NaN), closeCal = new Float64Array(T).fill(NaN), adjRetCal = new Float64Array(T);
  for (let i = 0; i < n; i++) {
    const ci = calIdx.get(b.date[i]);
    if (ci !== undefined) { const f = b.adj[i] / b.c[i]; openCal[ci] = b.o[i] * f; closeCal[ci] = b.adj[i]; }
  }
  for (let t = 1; t < T; t++) {
    if (isNa(closeCal[t])) closeCal[t] = closeCal[t - 1];
    if (closeCal[t - 1] > 0) adjRetCal[t] = closeCal[t] / closeCal[t - 1] - 1;
  }
  prepped.push({
    ...st, n, dates: b.date, o, h, l, c, v, adj: b.adj, fund, shChg, spy,
    sma50, sma150, sma200, hi52, lo52, hi50p, atr, atr10, atr50, st4, kama,
    ret, vol, vol60, mom121, mom61, rsi2s, rsi4s, rsi14s, lowest7, volAvg, hi10p, rngHiS, rngLoS, upVolS, dnVolS, obv, rs, rsSma50, avwap,
    openCal, closeCal, adjRetCal,
  });
}
const stockMap = new Map(prepped.map((s) => [s.sym, s]));

function runStock(S, cfg) {
  const P = { ...DEFAULTS, useVcp: false, useAvwap: false, entryThr: 0.65, ...cfg };
  const { n, dates, o, h, l, c, v, fund, shChg, spy, sma50, sma150, sma200, hi52, lo52, hi50p, atr, atr10, atr50, st4, kama, ret, vol, vol60, mom121, mom61, rsi2s, rsi4s, lowest7, volAvg, hi10p, rngHiS, rngLoS, upVolS, dnVolS, obv, rs, rsSma50, avwap } = S;

  let regimeOn = true, regBelow = 0, ftdOn = false, ftdLow = NaN, ftdD = -1, inCorr = false;
  let wy = 0, state = 0, armBar = NaN, entryPx = NaN, stopLvl = NaN, hiClose = NaN, lastBuy = NaN, belowCnt = 0, posU = 0, lowQCnt = 0, prevIsME = false;
  const orders = [], logEvents = [];
  const posByCal = new Float64Array(T);
  let curPosNext = 0;

  const mode = cfg.mode || 'LTI'; // 'LTI', 'FABER_10M', 'WEINSTEIN', 'SUPERTREND', 'MOM_HOLD', 'HYBRID_WEIN', 'KAMA_TREND', 'CLENOW_50D'

  for (let i = 0; i < n; i++) {
    const ciNext = i + 1 < n ? calIdx.get(dates[i + 1]) : undefined;
    if (ciNext !== undefined) posByCal[ciNext] = curPosNext;

    const close = c[i], high = h[i], low = l[i], open = o[i], vA = volAvg[i];
    const s200Up = sma200[i] > (i >= 20 ? sma200[i - 20] : NaN);
    const s150Up = sma150[i] > (i >= 20 ? sma150[i - 20] : NaN);

    // Wyckoff phase (only active if P.useWyck is true)
    const rngHi = rngHiS[i], rngLo = rngLoS[i], upVol = upVolS[i], dnVol = dnVolS[i], bigVol = v[i] > vA * P.wyVol;
    const wyUp = close > sma200[i] && sma50[i] > sma200[i] && s200Up;
    const wyDn = close < sma200[i] && sma50[i] < sma200[i] && !s200Up;
    let nearTop = false;
    for (let k = i, cnt = 0; k >= 0 && cnt <= 120; k--, cnt++) { if (h[k] >= hi52[k]) { nearTop = true; break; } }
    if (!isNa(sma200[i])) {
      if (wy === 0) wy = wyUp ? 2 : wyDn ? 4 : close > (hi52[i] + lo52[i]) / 2 ? 3 : 1;
      else if (wy === 1) { if (close > rngHi && bigVol && close > sma200[i]) wy = 2; else if (wyUp) wy = 2; else if (wyDn && close < rngLo) wy = 4; }
      else if (wy === 2) { if (wyDn) wy = 4; else if (close < sma200[i] || (close < sma50[i] && dnVol > upVol * P.wyDnUp && nearTop)) wy = 3; }
      else if (wy === 3) { if (close < rngLo && bigVol) wy = 4; else if (wyDn) wy = 4; else if (wyUp && close > rngHi) wy = 2; }
      else if (wy === 4) { if (!wyDn && close > sma50[i]) wy = wyUp ? 2 : 1; }
    }
    const wyBlock = P.useWyck && (wy === 3 || wy === 4);

    // Fundamentals & Quality
    const obvAcc = i >= 20 && vA > 0 ? (obv[i] - obv[i - 20]) / (20 * vA) - (close / c[i - 20] - 1) : NaN;
    const fundPts = fund.fundPts[i], fundMax = fund.fundMax[i], corePts = fund.corePts[i], coreMax = fund.coreMax[i];
    const coreScore = coreMax > 0 ? corePts / coreMax : NaN;
    const momOk = isNa(spy.mom[i]) ? mom121[i] > 0 : mom121[i] > spy.mom[i];
    const mom6Ok = isNa(spy.mom6[i]) ? mom61[i] > 0 : mom61[i] > spy.mom6[i];
    const q1 = momOk ? 2 : 0, n1 = isNa(mom121[i]) ? 0 : 2;
    const q2 = close > sma200[i] ? 1 : 0, n2 = isNa(sma200[i]) ? 0 : 1;
    const q3 = vol[i] < spy.vol[i] * 1.5 ? 1 : 0, n3 = !isNa(vol[i]) && !isNa(spy.vol[i]) ? 1 : 0;
    const score = (fundMax + n1 + n2 + n3) > 0 ? (fundPts + q1 + q2 + q3) / (fundMax + n1 + n2 + n3) : NaN;
    const leaderOk = P.useLeader && momOk && !isNa(mom121[i]) && close >= hi52[i] * 0.90 && coreScore >= 0.5;
    const lowData = P.useLowData && fundMax < 6;
    const qualOk = lowData || score >= P.entryThr || leaderOk;
    const exitQ = !isNa(coreScore) ? coreScore : score;
    const qBad = !lowData && exitQ < P.avoidThr;

    // Market regime
    const spyC = spy.c[i], spyS = spy.s[i], spyHi = spy.hi[i], spyC1 = spy.c1[i];
    if (!isNa(spyC) && !isNa(spyS)) {
      regBelow = spyC < spyS * (1 - P.regBuf / 100) ? regBelow + 1 : 0;
      if (regBelow >= P.regDays) regimeOn = false; else if (spyC > spyS) regimeOn = true;
    }
    if (P.useFTD && !isNa(spyC) && !isNa(spyHi) && !isNa(spyC1)) {
      if (spyC <= spyHi * (1 - P.ftdCorr / 100)) inCorr = true;
      if (inCorr) {
        if (isNa(ftdLow) || spyC < ftdLow) { ftdLow = spyC; ftdD = 0; ftdOn = false; }
        else if (ftdD >= 0) {
          if (ftdD === 0 && spyC > spyC1) ftdD = 1; else if (ftdD >= 1) ftdD += 1;
          if (ftdD >= P.ftdDay && spyC / spyC1 - 1 >= P.ftdGain / 100 && spy.v[i] > spy.v1[i] && !ftdOn) ftdOn = true;
        }
      }
      if (spyC >= spyHi) { inCorr = false; ftdLow = NaN; ftdD = -1; ftdOn = false; }
    }
    const regimeOk = !P.useRegime || (spy.have && (regimeOn || (P.useFTD && ftdOn)));
    const volStress = spy.rv21[i] > 0.35;

    const isME = nextWeekdayMonth(dates[i]) !== dates[i].slice(5, 7);
    const newMonth = i > 0 && dates[i].slice(5, 7) !== dates[i - 1].slice(5, 7);
    const meCheck = isME || (newMonth && !prevIsME);
    const isFri = nextWeekdayWeek(dates[i]);

    lowQCnt = qBad ? lowQCnt + 1 : 0;
    belowCnt = close < sma200[i] ? belowCnt + 1 : 0;

    let armSig = false, buySig = false, starterSig = false, addSig = false, exitSig = false, exitWhy = '';

    // ─── ARCHITECTURE SWITCH ───
    if (mode === 'FABER_10M') {
      // Meb Faber Monthly Trend + Quality/Momentum (NO Wyckoff, NO daily 3xATR noise whipsaws; disaster -20% stop only)
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        const disaster = close < entryPx * 0.80 || close < hiClose - 12 * atr[i];
        const meBreak = meCheck && close < sma200[i] * 0.98;
        const scoreBrk = lowQCnt >= 5;
        if (disaster || meBreak || scoreBrk) { exitSig = true; exitWhy = disaster ? 'STOP' : '10M-TREND'; state = 0; posU = 0; }
      } else if (meCheck && !isNa(sma200[i])) {
        if (close > sma200[i] && s200Up && qualOk && !qBad && regimeOk) { buySig = true; }
      }
    } else if (mode === 'WEINSTEIN') {
      // Pure Stan Weinstein Stage 2 (30w / 150d MA rising + RS > RS_SMA50 + Stress filter; NO Wyckoff, Stage 4 weekly/monthly exit)
      const rsUp = !isNa(rs[i]) && !isNa(rsSma50[i]) && rs[i] > rsSma50[i];
      const stage2 = !isNa(sma150[i]) && close > sma150[i] && sma50[i] > sma150[i] && s150Up && rsUp && close >= hi52[i] * 0.70;
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        stopLvl = Math.max(stopLvl, hiClose - 10 * atr[i]);
        const stage4 = (isFri || meCheck) && close < sma150[i] * 0.97 && !s150Up;
        const hardBreak = meCheck && close < sma200[i] * 0.97;
        if (close < stopLvl || stage4 || hardBreak || lowQCnt >= 5) { exitSig = true; exitWhy = 'STAGE4'; state = 0; posU = 0; }
      } else if (stage2 && qualOk && !qBad && regimeOk && !volStress) {
        buySig = true;
      }
    } else if (mode === 'SUPERTREND') {
      const stUp = st4.dir[i] === 1;
      if (state === 2) {
        if (!stUp || (meCheck && close < sma200[i] * 0.97) || lowQCnt >= 5) { exitSig = true; exitWhy = 'SUPERTREND'; state = 0; posU = 0; }
      } else if (stUp && !isNa(sma200[i]) && close > sma200[i] && sma50[i] > sma200[i] && qualOk && !qBad && regimeOk && !wyBlock) {
        buySig = true;
      }
    } else if (mode === 'KAMA_TREND') {
      // Perry Kaufman Adaptive Moving Average (KAMA 20) + Momentum + Wide Trail (NO Wyckoff)
      const kamaUp = !isNa(kama[i]) && i >= 5 && kama[i] > kama[i - 5];
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        stopLvl = Math.max(stopLvl, hiClose - 10 * atr[i]);
        const kamaBreak = meCheck && close < sma200[i] * 0.98;
        const hardKama = close < kama[i] * 0.92 && close < sma50[i];
        if (close < stopLvl || kamaBreak || hardKama || lowQCnt >= 5) { exitSig = true; exitWhy = 'KAMA'; state = 0; posU = 0; }
      } else if (close > kama[i] && kamaUp && close > sma200[i] && (momOk || mom6Ok) && qualOk && !qBad && regimeOk) {
        buySig = true;
      }
    } else if (mode === 'CLENOW_50D') {
      // Andreas Clenow / Donchian 50-Day Breakout + Dual Momentum + No Tight 3xATR Stop (10xATR + Month-End SMA200 only; NO Wyckoff)
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        stopLvl = Math.max(stopLvl, hiClose - 10 * atr[i]);
        const meBreak = meCheck && (close < sma200[i] * 0.98 || belowCnt >= 2);
        if (close < stopLvl || meBreak || lowQCnt >= 5) { exitSig = true; exitWhy = 'TREND'; state = 0; posU = 0; }
      } else if (!isNa(hi50p[i]) && close > hi50p[i] && close > sma200[i] && sma50[i] > sma200[i] && (momOk || mom6Ok) && qualOk && !qBad && regimeOk && !volStress) {
        buySig = true;
      }
    } else if (mode === 'MOM_HOLD') {
      // Institutional Compounder Hold (NO Wyckoff, NO 3xATR daily whipsaw! Enter Full immediately when Uptrend + Quality + Regime align; exit ONLY on 10xATR from peak or Month-End SMA200)
      const trendOk = close > sma200[i] && sma50[i] > sma200[i] && s200Up && close >= hi52[i] * 0.75;
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        // Disaster stop at -18% (no 3xATR noise shakeout!), ratcheted by 10xATR trail + Month-End SMA200
        stopLvl = Math.max(stopLvl, hiClose - 10 * atr[i]);
        const meBreak = meCheck && (close < sma200[i] * 0.98 || belowCnt >= 2);
        if (close < stopLvl || meBreak || lowQCnt >= 5) { exitSig = true; exitWhy = close < stopLvl ? 'STOP' : 'TREND'; state = 0; posU = 0; }
      } else if (trendOk && qualOk && !qBad && regimeOk && !volStress) {
        buySig = true;
      }
    } else if (mode === 'HYBRID_WEIN') {
      // Round 22's CUR | Weinstein Stage 2 Early Turn + Wyckoff Tail-Risk Veto + Wider 5xATR (18% cap) initial stop to kill whipsaws
      const rsUp = !isNa(rs[i]) && !isNa(rsSma50[i]) && rs[i] > rsSma50[i];
      const weinTurn = !isNa(sma150[i]) && close > sma150[i] && sma50[i] > sma150[i] && s150Up && rsUp && close > sma200[i] && !volStress;
      const trendOk = (close > sma200[i] && sma50[i] > sma200[i] && s200Up && close >= hi52[i] * 0.75) || weinTurn;
      const ibs = high === low ? 0.5 : (close - low) / (high - low);
      const gapBar = Math.abs(open / (i ? c[i - 1] : NaN) - 1) > 0.05;
      const zoneB = close > sma200[i] && (rsi2s[i] <= 10 || rsi4s[i] < 25 || close <= lowest7[i]);
      const vcpTrig = !isNa(atr10[i]) && !isNa(atr50[i]) && atr10[i] < 0.85 * atr50[i] && close > hi10p[i] && v[i] > vA * 1.2;
      const trigger = (zoneB && ibs <= 0.25 && !gapBar) || vcpTrig;
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        stopLvl = Math.max(stopLvl, hiClose - 10 * atr[i]);
        const meBreak = meCheck && (close < sma200[i] * 0.98 || belowCnt >= 2);
        if (close < stopLvl || meBreak || lowQCnt >= 5) { exitSig = true; exitWhy = close < stopLvl ? 'STOP' : 'TREND'; state = 0; posU = 0; }
        else if (posU < 1 && trigger && regimeOk && !wyBlock && close > sma50[i] && qualOk && (isNa(lastBuy) || i - lastBuy >= 10)) { addSig = true; lastBuy = i; posU = 1.0; }
      } else if (state === 1) {
        if (close < sma200[i] || qBad || !qualOk || !regimeOk || wyBlock) state = 0;
        else if (trigger) buySig = true;
        else if (i - armBar >= 10) buySig = true; // Full buy after 10 bars instead of half-size 20-bar lag!
      } else if (trendOk && qualOk && !qBad && regimeOk && !wyBlock) {
        armSig = true; armBar = i; state = 1;
        if (trigger) buySig = true;
      }
    } else {
      // Standard LTI (8787 / R40)
      const trendOk = close > sma200[i] && sma50[i] > sma200[i] && s200Up && close >= hi52[i] * 0.75;
      const ibs = high === low ? 0.5 : (close - low) / (high - low);
      const gapBar = Math.abs(open / (i ? c[i - 1] : NaN) - 1) > P.gapSkip / 100;
      const zoneB = close > sma200[i] && (rsi2s[i] <= P.rsi2Lvl || rsi4s[i] < P.rsi4Lvl || close <= lowest7[i]);
      const avwapOk = !cfg.avwap || (!isNa(avwap[i]) && close > avwap[i]);
      const vcpTrig = Boolean(cfg.vcp && !isNa(atr10[i]) && !isNa(atr50[i]) && atr10[i] < 0.85 * atr50[i] && close > hi10p[i] && v[i] > vA * 1.2);
      const trigger = ((zoneB && ibs <= P.ibsMax && !gapBar) || vcpTrig) && avwapOk;
      const setupOk = trendOk && qualOk && !qBad && regimeOk && !wyBlock && avwapOk;
      const trendChk = !P.trendME || meCheck;
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        stopLvl = Math.max(stopLvl, hiClose - P.trailMult * atr[i]);
        if (close < stopLvl || (trendChk && (close < sma200[i] * 0.98 || belowCnt >= 2)) || lowQCnt >= 5) {
          exitSig = true; exitWhy = close < stopLvl ? 'STOP' : 'TREND'; state = 0; posU = 0;
        } else if (posU < 1 && trigger && regimeOk && !wyBlock && close > sma50[i] && qualOk && (isNa(lastBuy) || i - lastBuy >= 10)) {
          addSig = true; lastBuy = i; posU = 1.0;
        }
      } else if (state === 1) {
        if (close < sma200[i] || sma50[i] < sma200[i] || qBad || !qualOk || !regimeOk || wyBlock) state = 0;
        else if (trigger) buySig = true;
        else if (i - armBar >= P.maxWait) starterSig = true;
      } else if (setupOk) { armSig = true; armBar = i; state = 1; }
    }

    if (buySig || starterSig) {
      lowQCnt = 0; state = 2;
      posU = buySig ? 1.0 : 0.5;
      entryPx = close; hiClose = close;
      const initM = mode === 'MOM_HOLD' ? 6.0 : mode === 'HYBRID_WEIN' ? 4.5 : P.initMult;
      const maxP = (mode === 'MOM_HOLD' || mode === 'HYBRID_WEIN' || mode === 'WEINSTEIN' || mode === 'CLENOW_50D' || mode === 'KAMA_TREND') ? 18.0 : P.maxInitPct;
      stopLvl = Math.max(close - initM * atr[i], close * (1 - maxP / 100));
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
      orders.push({ execT: ciNext, sym: S.sym, kind: 'SELL' });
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
      const pri = zParts.length ? zParts.reduce((a, b) => a + b, 0) / zParts.length : 0;
      orders.push({ execT: ciNext, sym: S.sym, kind: buySig ? 'BUY' : starterSig ? 'HALF' : 'ADD', liqOk, pri });
    }
  }
  return { orders, posByCal, logEvents, finalState: state };
}

function makeRng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

function evaluateVariant(cfg, { K = 10, cost = 0.001, useRank = false, seeds = 15 } = {}) {
  const byDay = Array.from({ length: T }, () => []);
  const allPos = [], trades = [];
  for (const S of prepped) {
    const { orders, posByCal } = runStock(S, cfg);
    allPos.push({ S, posByCal });
    let entryT = -1, entryOpen = NaN;
    for (const o of orders) {
      byDay[o.execT].push(o);
      if ((o.kind === 'BUY' || o.kind === 'HALF') && entryT < 0 && o.liqOk) {
        entryT = o.execT; entryOpen = S.openCal[o.execT] * (1 + cost);
      } else if (o.kind === 'SELL' && entryT >= 0) {
        const exitOpen = S.openCal[o.execT] * (1 - cost);
        if (entryOpen > 0 && exitOpen > 0) trades.push({ ret: exitOpen / entryOpen - 1 });
        entryT = -1;
      }
    }
  }
  const pooledRet = new Float64Array(T);
  for (let t = 1; t < T; t++) {
    let sumW = 0, sumR = 0;
    for (const { S, posByCal } of allPos) {
      const w = posByCal[t], wPrev = posByCal[t - 1];
      const dw = Math.abs(w - wPrev);
      if (w > 0 || dw > 0) { sumW += w; sumR += w * S.adjRetCal[t] - dw * cost; }
    }
    pooledRet[t] = sumW > 0 ? sumR / Math.max(10, sumW) : 0;
  }

  const nSeeds = useRank ? 1 : seeds;
  const runs = [];
  for (let sd = 0; sd < nSeeds; sd++) {
    const rng = makeRng(20260401 + sd * 9973);
    let cash = 1.0, prevEq = 1.0;
    const held = new Map();
    const dailyRet = new Float64Array(T);
    for (let t = 1; t < T; t++) {
      const todays = byDay[t];
      for (const o of todays) {
        if (o.kind !== 'SELL') continue;
        const h = held.get(o.sym); if (!h) continue;
        const st = stockMap.get(o.sym);
        const px = st.openCal[t] > 0 ? st.openCal[t] : st.closeCal[t];
        cash += h.sh * px * (1 - cost); held.delete(o.sym);
      }
      let eqOpen = cash;
      for (const [sym, h] of held) { const st = stockMap.get(sym); eqOpen += h.sh * (st.openCal[t] > 0 ? st.openCal[t] : st.closeCal[t]); }
      const slotVal = eqOpen / K;
      for (const o of todays) {
        if (o.kind !== 'ADD' || !o.liqOk) continue;
        const h = held.get(o.sym); if (!h || h.u >= 1) continue;
        const st = stockMap.get(o.sym), px = st.openCal[t];
        if (!(px > 0)) continue;
        const spend = Math.min(cash, slotVal * 0.5);
        if (spend > slotVal * 0.05) { h.sh += (spend * (1 - cost)) / px; cash -= spend; h.u = 1.0; }
      }
      if (held.size < K && cash > slotVal * 0.1) {
        const entries = todays.filter((o) => (o.kind === 'BUY' || o.kind === 'HALF') && o.liqOk && !held.has(o.sym) && stockMap.get(o.sym).openCal[t] > 0);
        if (entries.length) {
          if (useRank) entries.sort((a, b) => (b.pri - a.pri) || (a.sym < b.sym ? -1 : 1));
          else for (let i = entries.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [entries[i], entries[j]] = [entries[j], entries[i]]; }
          for (const e of entries) {
            if (held.size >= K) break;
            const u = e.kind === 'HALF' ? 0.5 : 1.0;
            const spend = Math.min(cash, slotVal * u);
            if (spend < slotVal * 0.1) continue;
            held.set(e.sym, { sh: (spend * (1 - cost)) / stockMap.get(e.sym).openCal[t], u });
            cash -= spend;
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
  for (let t = 0; t < T; t++) { let sm = 0; for (const r of runs) sm += r[t]; avgK10[t] = sm / runs.length; }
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
  const mean = sum / n, std = Math.sqrt(Math.max(0, sum2 / n - mean * mean) * (n / (n - 1)));
  return { cagr: annualize ? (Math.pow(eq, 252 / n) - 1) * 100 : (eq - 1) * 100, dd: dd * 100, sh: std > 0 ? (mean / std) * Math.sqrt(252) : 0 };
}
const median = (arr) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };

const COST = Number(process.argv[2] || 0.001);
const FAMILY = [
  { id: 'CUR',           cfg: { mode: 'LTI', entryThr: 0.65, useWyck: true },  rank: false },
  { id: 'R40_VCP_AV',    cfg: { mode: 'LTI', entryThr: 0.50, useWyck: true, vcp: true, avwap: true }, rank: false },
  { id: 'A0_NO_WYCK',    cfg: { mode: 'LTI', entryThr: 0.65, useWyck: false }, rank: false },
  { id: 'A1_FABER_10M',  cfg: { mode: 'FABER_10M', entryThr: 0.50, useWyck: false }, rank: false },
  { id: 'A1_FABER_PR',   cfg: { mode: 'FABER_10M', entryThr: 0.50, useWyck: false }, rank: true },
  { id: 'A2_SUPER_WY',   cfg: { mode: 'SUPERTREND', entryThr: 0.50, useWyck: true }, rank: false },
  { id: 'A2_SUPER_PR',   cfg: { mode: 'SUPERTREND', entryThr: 0.50, useWyck: true }, rank: true },
  { id: 'A3_WEINSTEIN',  cfg: { mode: 'WEINSTEIN', entryThr: 0.50, useWyck: false }, rank: false },
  { id: 'A5_CLENOW_50D', cfg: { mode: 'CLENOW_50D', entryThr: 0.50, useWyck: false }, rank: false },
  { id: 'A5_CLENOW_PR',  cfg: { mode: 'CLENOW_50D', entryThr: 0.50, useWyck: false }, rank: true },
  { id: 'A7_HYB_WEIN',   cfg: { mode: 'HYBRID_WEIN', entryThr: 0.50, useWyck: true }, rank: false },
  { id: 'A7_HYB_WEIN_PR',cfg: { mode: 'HYBRID_WEIN', entryThr: 0.50, useWyck: true }, rank: true },
];

console.log(`=== Round 42 BLIND FRESH VALIDATION (${universe.length} fresh stocks, 0% overlap w/ U478, ${(COST * 100).toFixed(2)}%/side) ===\n`);
const cache = new Map(), pooledCsv = {}, k10Csv = {};
for (const v of FAMILY) {
  const res = evaluateVariant(v.cfg, { K: 10, cost: COST, useRank: v.rank, seeds: 15 });
  cache.set(v.id, res);
  pooledCsv[v.id] = res.pooledRet;
  k10Csv[v.id] = res.avgK10;
}

console.log('--- A. POOLED ALL-SIGNALS (478 Stocks) ---');
console.log('System         | DEV 2008-17 (CAGR/Sh/DD) | VAL 2018-21 (CAGR/Sh/DD) | TEST 2022-26 (CAGR/Sh/DD) | Last 1Y Ret/Sh | Trades | Win% | L>=10%');
console.log('-'.repeat(142));
for (const v of FAMILY) {
  const { pooledRet, trades } = cache.get(v.id);
  const sD = calcStats(pooledRet, '2008-01-01', '2017-12-31'), sV = calcStats(pooledRet, '2018-01-01', '2021-12-31'), sT = calcStats(pooledRet, '2022-01-01', '2026-12-03'), s1 = calcStats(pooledRet, '2025-12-03', '2026-12-03', false);
  const winP = (trades.filter(x => x.ret > 0).length / trades.length * 100).toFixed(1);
  const l10 = (trades.filter(x => x.ret <= -0.10).length / trades.length * 100).toFixed(1);
  console.log([
    v.id.padEnd(14),
    `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`,
    `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`,
    `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`,
    `${s1.cagr.toFixed(2).padStart(6)}%  ${s1.sh.toFixed(2)}`,
    String(trades.length).padStart(6),
    `${winP}%`,
    `${l10.padStart(5)}%`,
  ].join(' | '));
}
{
  const sD = calcStats(spyCalRet, '2008-01-01', '2017-12-31'), sV = calcStats(spyCalRet, '2018-01-01', '2021-12-31'), sT = calcStats(spyCalRet, '2022-01-01', '2026-12-03'), s1 = calcStats(spyCalRet, '2025-12-03', '2026-12-03', false);
  console.log(['SPY_BH'.padEnd(14), `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`, `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`, `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`, `${s1.cagr.toFixed(2).padStart(6)}%  ${s1.sh.toFixed(2)}`, 'benchmark'].join(' | '));
}

console.log('\n--- B. REALISTIC K=10 POSITION PORTFOLIO (vs SPY 14.59% and 8787 10.95%) ---');
console.log('System         | DEV 2008-17 (CAGR/Sh/DD) | VAL 2018-21 (CAGR/Sh/DD) | TEST 2022-26 (CAGR/Sh/DD) | Last 1Y Ret/Sh | 2012-26 Full (CAGR/Sh/DD)');
console.log('-'.repeat(142));
for (const v of FAMILY) {
  const { runs } = cache.get(v.id);
  const fmt = (a, b, ann = true) => { const st = runs.map(r => calcStats(r, a, b, ann)); return `${median(st.map(x=>x.cagr)).toFixed(2).padStart(6)}% ${median(st.map(x=>x.sh)).toFixed(2)} ${median(st.map(x=>x.dd)).toFixed(1).padStart(6)}%`; };
  const st1 = runs.map(r => calcStats(r, '2025-12-03', '2026-12-03', false));
  console.log([
    v.id.padEnd(14),
    fmt('2008-01-01', '2017-12-31'),
    fmt('2018-01-01', '2021-12-31'),
    fmt('2022-01-01', '2026-12-03'),
    `${median(st1.map(x=>x.cagr)).toFixed(2).padStart(6)}%  ${median(st1.map(x=>x.sh)).toFixed(2)}`,
    fmt('2012-01-01', '2026-12-03'),
  ].join(' | '));
}
{
  const sD = calcStats(spyCalRet, '2008-01-01', '2017-12-31'), sV = calcStats(spyCalRet, '2018-01-01', '2021-12-31'), sT = calcStats(spyCalRet, '2022-01-01', '2026-12-03'), s1 = calcStats(spyCalRet, '2025-12-03', '2026-12-03', false), sF = calcStats(spyCalRet, '2012-01-01', '2026-12-03');
  console.log(['SPY_BH'.padEnd(14), `${sD.cagr.toFixed(2).padStart(6)}% ${sD.sh.toFixed(2)} ${sD.dd.toFixed(1).padStart(6)}%`, `${sV.cagr.toFixed(2).padStart(6)}% ${sV.sh.toFixed(2)} ${sV.dd.toFixed(1).padStart(6)}%`, `${sT.cagr.toFixed(2).padStart(6)}% ${sT.sh.toFixed(2)} ${sT.dd.toFixed(1).padStart(6)}%`, `${s1.cagr.toFixed(2).padStart(6)}%  ${s1.sh.toFixed(2)}`, `${sF.cagr.toFixed(2).padStart(6)}% ${sF.sh.toFixed(2)} ${sF.dd.toFixed(1).padStart(6)}%`].join(' | '));
}

const saveCsv = (p, map) => {
  const ids = Object.keys(map), lines = [['date', ...ids].join(',')];
  for (let t = 0; t < T; t++) lines.push([cal[t], ...ids.map((id) => map[id][t].toFixed(7))].join(','));
  fs.writeFileSync(p, lines.join('\n') + '\n');
};
if (COST === 0.001 && fs.existsSync(BT)) {
  saveCsv(path.join(BT, 'r42_pooled_daily.csv'), pooledCsv);
  saveCsv(path.join(BT, 'r42_k10_daily.csv'), k10Csv);
}
