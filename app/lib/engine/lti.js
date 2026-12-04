// Long-Term Investor Dashboard v2 - JavaScript port of pine/long_term_investor_v2.pine
// Same rules, same order of evaluation, bar by bar. NaN plays the role of Pine's `na`.
// Daily bars only. Source of truth for the rules is the Pine file; keep the two in sync.

import { sma, rsi, atr as atrF, stdev, highest, lowest, rsum, shift, pivot } from './ta.js';
import { srcLabel } from './fundamentals.js';

export const DEFAULTS = {
  // Engine architecture (Round 41-42 blind 495-stock + U478 winner: Weinstein Stage 2 + VCP + Wyckoff, SPA p=0.044, PBO=0.196)
  engineMode: 'Weinstein + VCP + Wyckoff',
  // Quality score
  entryThr: 0.50, avoidThr: 0.40, useLeader: true, leaderNear: 10, leaderStay: 10, useLowData: true, idxMode: 'Auto (ETFs)',
  // Market regime
  useRegime: true, regBuf: 2.0, regDays: 3, useFTD: true, ftdCorr: 7.0, ftdGain: 1.25, ftdDay: 4,
  // Entry triggers (Weinstein + VCP + Wyckoff uses 10-bar full entry & VCP tightness breakout)
  rsi2Lvl: 10, rsi4Lvl: 25, useD7: true, ibsMax: 0.25, gapSkip: 5.0, maxWait: 10, useBrk: false, brkVol: 2.0, useVcp: true, useAvwap: false, timeoutAct: 'Buy full',
  // Exits (4.5×ATR / 18% anti-whipsaw initial stop + 10×ATR trail + month-end SMA 200)
  atrLen: 20, initMult: 4.5, maxInitPct: 18.0, trailMult: 10.0, useWyTrail: false, wyTrailMult: 5.0, trendBuf: 2.0, trendDays: 2, trendME: true,
  exitOnScore: true, scoreBasis: 'Core quality', scoreDays: 5,
  // Wyckoff (Round 38 useWyConf disabled by default after Round 39 audit showed stepping-stone whipsaws & K=10 TEST degradation)
  useWyck: true, useWyConf: false, showWyck: true, wyLen: 40, wyVol: 1.5, wyDnUp: 1.3, useEarly: false, earlyWin: 250, baseLen: 120,
  ebVolLo: 0.7, ebVolHi: 2.0,
  // Fundamental Base-to-Rally starter signals (1,124-stock backtest, 2012-26; see docs/FUND_BASE_RALLY_PROOF.md).
  // Markers & optional 1/3 starter reference only; core LTI v2 BUY / SELL state machine is unchanged.
  useFundBase: true,
  // Risk filters (volatility rule ON by default, correction rule OFF; round 19-20 backtests, see docs/RESEARCH.md). They only add RISK OFF / RISK ON markers; BUY / SELL logic is unchanged.
  riskVolOn: true, riskVolThr: 35, riskCorrOn: false,
  // Display
  // Suggested size on BUY / BUY ½ / ADD (round 29): information only, the signals do not change
  showSize: true,
  showWatch: true, showGaps: true, gapMinPct: 1.0, gapMax: 8, gapFar: 25, showSR: true, srLen: 10, srCount: 3, srMerge: 1.5,
};

export const PALETTE = {
  SELL: '#D50000', CANCEL: '#616161', UT: '#FFC400', SOW: '#4E342E', BC: '#8E24AA', BUY: '#00C853', HALF: '#AEEA00',
  ADD: '#00897B', EARLY: '#00B8D4', FSPRING: '#00E5FF', FEP: '#76FF03', SETUP: '#2962FF', SPRING: '#80D8FF', SOS: '#827717', SC: '#0D47A1',
  WY: { 1: '#5C6BC0', 2: '#1B5E20', 3: '#EF6C00', 4: '#880E4F' },
};

const WY_NAME = { 1: 'ACCUMULATION', 2: 'MARKUP', 3: 'DISTRIBUTION', 4: 'MARKDOWN' };
const wyName = (w) => WY_NAME[w] || 'unknown';
const WY_TIP = {
  1: "ACCUMULATION = a base is forming after a fall (the 'cause').\nDon't own it: WAIT. No buy yet. Buy only after MARKUP and a BUY / BUY ½ signal.\nOwn it: HOLD; follow the model's stop / SMA 200 SELL. No adding until MARKUP.",
  2: "MARKUP = uptrend (the 'effect'). The normal phase for buy signals (BUY / BUY ½ / ADD).\nDon't own it: buy on the next BUY or BUY ½ signal (wait for SETUP first).\nOwn it: HOLD, ADD on ADD signals, SELL on a SELL signal.",
  3: "DISTRIBUTION = AVOID. Topping range after a rise, selling volume is heavier than buying.\nDon't own it: do NOT buy.\nOwn it: no adding. Keep following the model: HOLD until its SELL (stop or SMA 200 rule). Selling on Distribution itself was tested and lost about 1.2 pts a year (40-47% of those sales were bought back higher).",
  4: "MARKDOWN = AVOID. Downtrend (price below a falling SMA 200), or a Sign of Weakness: a close below the 40-bar low on heavy volume, which can happen while the SMA 200 is still rising.\nDon't own it: do NOT buy, not even dips.\nOwn it: you should already be out (SELL TREND). If still holding, sell or use a tight stop.",
};

// ───────────── formatting helpers ─────────────
const trim = (x, d) => String(+x.toFixed(d));
const isNa = Number.isNaN;
const fPx = (x) => (isNa(x) || x === undefined ? 'n/a' : Math.abs(x) < 1 ? x.toFixed(4) : x.toFixed(2));
const fPct = (x) => (isNa(x) ? 'n/a' : trim(x * 100, 1) + '%');
const fNum = (x) => (isNa(x) ? 'n/a' : trim(x, 2));
const fVol = (v) => (isNa(v) ? 'n/a' : v >= 1e9 ? trim(v / 1e9, 2) + 'B' : v >= 1e6 ? trim(v / 1e6, 1) + 'M' : v >= 1e3 ? trim(v / 1e3, 1) + 'K' : String(Math.round(v)));
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const fDate = (d) => `${d.slice(8, 10)} ${MON[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`;
const nz = (x, r = 0) => (isNa(x) ? r : x);
const cat = (a, b, sep) => (a === '' ? b : a + sep + b);
const TIPSEP = '\n\n────────\n';

const mkF = (n) => new Float64Array(n).fill(NaN);

const SPY_CACHE = new WeakMap();

function precomputeSpy(spy) {
  const m = spy.c.length;
  const hit = SPY_CACHE.get(spy);
  if (hit && hit.m === m && hit.lastDate === spy.date[m - 1] && hit.lastC === spy.c[m - 1]) return hit;
  const sc = Float64Array.from(spy.c), sv = Float64Array.from(spy.v);
  const s200 = sma(sc, 200), hi = highest(sc, 252);
  const ret = mkF(m);
  for (let i = 1; i < m; i++) ret[i] = sc[i] / sc[i - 1] - 1;
  const vol = stdev(ret, 252);
  // market stress: 21-day realised vol (annualised, sample st.dev) and a relative-vol correction flag (vol > 1.5 x its 252-day median and close < SMA 50)
  const rv21 = stdev(ret, 21).map((x) => x * Math.sqrt(252 * 21 / 20)), s50 = sma(sc, 50);
  const corr = new Uint8Array(m);
  for (let i = 252 + 21; i < m; i++) {
    const w = Array.from(rv21.subarray(i - 251, i + 1)).filter((x) => !isNa(x)).sort((a, b) => a - b);
    if (w.length < 126) continue;
    const med = w.length % 2 ? w[(w.length - 1) / 2] : (w[w.length / 2 - 1] + w[w.length / 2]) / 2;
    corr[i] = rv21[i] > 1.5 * med && sc[i] < s50[i] ? 1 : 0;
  }
  const val = { m, lastDate: spy.date[m - 1], lastC: spy.c[m - 1], sc, sv, s200, hi, vol, rv21, corr };
  SPY_CACHE.set(spy, val);
  return val;
}

/** Align a benchmark (SPY) daily series onto the stock's bars: last SPY bar with date <= stock date (no look-ahead). */
function alignBenchmark(dates, spy) {
  const n = dates.length;
  const out = { rv: mkF(n), corr: new Uint8Array(n), c: mkF(n), s: mkF(n), mom: mkF(n), vol: mkF(n), c1: mkF(n), v: mkF(n), v1: mkF(n), hi: mkF(n), have: false };
  if (!spy || !spy.date || spy.date.length < 2) return out;
  const { m, sc, sv, s200, hi, vol, rv21, corr } = precomputeSpy(spy);
  let j = -1;
  for (let i = 0; i < n; i++) {
    while (j + 1 < m && spy.date[j + 1] <= dates[i]) j++;
    if (j < 0) continue;
    out.c[i] = sc[j]; out.s[i] = s200[j]; out.rv[i] = rv21[j]; out.corr[i] = corr[j];
    out.mom[i] = j >= 252 ? sc[j - 21] / sc[j - 252] - 1 : NaN;
    out.vol[i] = vol[j]; out.c1[i] = j >= 1 ? sc[j - 1] : NaN;
    out.v[i] = sv[j]; out.v1[i] = j >= 1 ? sv[j - 1] : NaN; out.hi[i] = hi[j];
  }
  out.have = true;
  return out;
}

function dow(date) { return new Date(date + 'T00:00:00Z').getUTCDay(); } // 0 Sun .. 6 Sat
function nextWeekdayMonth(date) {
  const d = dow(date), add = d === 5 ? 3 : d === 6 ? 2 : 1;
  return new Date(Date.parse(date + 'T00:00:00Z') + add * 86400000).toISOString().slice(5, 7);
}

/**
 * Run the indicator.
 * @param {object} input  { bars:{date[],o[],h[],l[],c[],v[]}, spy:{date[],c[],v[]}|null, fund: dailyFundamentals()|null, type:'stock'|'fund'|'index', provisional:boolean }
 * @param {object} userParams overrides of DEFAULTS
 */
export function runLTI(input, userParams = {}) {
  const P = { ...DEFAULTS, ...userParams };
  const { bars } = input;
  const n = bars.date.length;
  const dates = bars.date;
  const o = Float64Array.from(bars.o), h = Float64Array.from(bars.h), l = Float64Array.from(bars.l), c = Float64Array.from(bars.c), v = Float64Array.from(bars.v);
  const fund = input.fund || { fundPts: new Float64Array(n), fundMax: new Float64Array(n), corePts: new Float64Array(n), coreMax: new Float64Array(n), detail: null, fy: null };

  // ───────────── series ─────────────
  const sma50 = sma(c, 50), sma150 = sma(c, 150), sma200 = sma(c, 200), hi52 = highest(h, 252), lo52 = lowest(l, 252), lo60 = lowest(l, 60);
  const atr = atrF(h, l, c, P.atrLen);
  const atr14 = atrF(h, l, c, 14);
  const fortress = fund.fortress || new Uint8Array(n);
  const atr10 = atrF(h, l, c, 10), atr50 = atrF(h, l, c, 50);
  const hi10p = shift(highest(h, 10), 1);
  // ATR(10, 4.0) Supertrend (used when engineMode === 'Supertrend + Wyckoff')
  const stDir = new Int8Array(n);
  const stBand = mkF(n);
  {
    let upper = NaN, lower = NaN, d = 1;
    for (let i = 0; i < n; i++) {
      if (isNa(atr10[i])) continue;
      const mid = (h[i] + l[i]) / 2, bU = mid + 4.0 * atr10[i], bL = mid - 4.0 * atr10[i];
      upper = isNa(upper) || bU < upper || (i > 0 && c[i - 1] > upper) ? bU : upper;
      lower = isNa(lower) || bL > lower || (i > 0 && c[i - 1] < lower) ? bL : lower;
      if (i > 0 && !isNa(stBand[i - 1])) {
        if (d === -1 && c[i] > upper) d = 1;
        else if (d === 1 && c[i] < lower) d = -1;
      }
      stDir[i] = d; stBand[i] = d === 1 ? lower : upper;
    }
  }
  // Causal Anchored VWAP from the 252-bar lowest-low bar (Brian Shannon institutional cost basis; zero look-ahead)
  const avwap = mkF(n);
  let ancIdx = 0, cumPV = 0, cumV = 0;
  for (let i = 0; i < n; i++) {
    const tp = (h[i] + l[i] + c[i]) / 3;
    if (i === 0 || l[i] <= lo52[i] || i - ancIdx > 252) {
      let loI = i, loV = l[i];
      for (let k = Math.max(0, i - 251); k < i; k++) if (l[k] < loV) { loV = l[k]; loI = k; }
      ancIdx = loI; cumPV = 0; cumV = 0;
      for (let k = ancIdx; k <= i; k++) { const tk = (h[k] + l[k] + c[k]) / 3; cumPV += tk * v[k]; cumV += v[k]; }
    } else {
      cumPV += tp * v[i]; cumV += v[i];
    }
    avwap[i] = cumV > 0 ? cumPV / cumV : c[i];
  }
  const ret = mkF(n);
  for (let i = 1; i < n; i++) ret[i] = c[i] / c[i - 1] - 1;
  const vol = stdev(ret, 252);
  const mom121 = mkF(n);
  for (let i = 252; i < n; i++) mom121[i] = c[i - 21] / c[i - 252] - 1;
  const spy = alignBenchmark(dates, input.spy);
  const rs = mkF(n);
  for (let i = 0; i < n; i++) if (!isNa(spy.c[i]) && spy.c[i] > 0) rs[i] = c[i] / spy.c[i];
  const rsSma50 = sma(rs, 50);
  const rsi2s = rsi(c, 2), rsi4s = rsi(c, 4), rsi14s = rsi(c, 14);
  const lowest7 = lowest(c, 7), lowest6 = lowest(c, 6);
  const volAvg = sma(v, 50);
  const hi252p = shift(highest(h, 252), 1);
  const rngHiS = shift(highest(h, P.wyLen), 1), rngLoS = shift(lowest(l, P.wyLen), 1);
  const upv = new Float64Array(n), dnv = new Float64Array(n);
  for (let i = 1; i < n; i++) { upv[i] = c[i] > c[i - 1] ? v[i] : 0; dnv[i] = c[i] < c[i - 1] ? v[i] : 0; }
  const upVolS = rsum(upv, 20), dnVolS = rsum(dnv, 20);
  const baseLoS = lowest(l, P.baseLen);
  const hi60 = highest(h, 60);
  const phS = pivot(h, P.srLen, P.srLen, true), plS = pivot(l, P.srLen, P.srLen, false);

  const isIdx = P.idxMode === 'On' || (P.idxMode === 'Auto (ETFs)' && (input.type === 'fund' || input.type === 'index'));

  // ───────────── outputs ─────────────
  const out = {
    sma50, sma200, rsi14: rsi14s, rsi2: rsi2s,
    stop: mkF(n), risk: new Int8Array(n), idxLevel: mkF(n), wy: new Int8Array(n), zone: new Int8Array(n), state: new Int8Array(n),
    score: mkF(n), core: mkF(n), regime: new Int8Array(n),
  };
  const events = [];
  let riskPrev = false;
  const addEv = (i, pos, kind, text, tip, color) => events.push({ i, date: dates[i], pos, kind, text, tip, color });

  // ───────────── persistent state (Pine `var`) ─────────────
  let regimeOn = true, regBelow = 0;
  let ftdOn = false, ftdLow = NaN, ftdD = -1, inCorr = false, ftdTime = null;
  let wy = 0, lastSC = NaN, scTime = null, clxBar = NaN, clxHi = NaN;
  let state = 0, armBar = NaN, armPx = NaN, entryPx = NaN, stopLvl = NaN, hiClose = NaN, lastBuy = NaN, belowCnt = 0, posU = 0, lowQCnt = 0;
  let lastExitTime = null, lastExitPx = NaN, lastExitWhy = '';
  const meCl = [];
  let gaps = [];           // {left, top, bottom, up}
  const pivLvls = [];

  // per-bar variables kept in outer scope so the last bar's values can build the plan after the loop
  let score = NaN, coreScore = NaN, exitQ = NaN, totalPts = 0, totalMax = 0, fundPts = 0, fundMax = 0;
  let momOk = false, leaderOk = false, qualHold = false, lowData = false, qualOk = false, qBad = false;
  let regimeLive = true, regimeOk = true, trendOk = false, zoneB = false, trigger = false, ibs = NaN, brkUp = false, vsaKnife = false, clxBlock = false;
  let wyBlock = false, wyPrev = 0, wyEvt = '', rngHi = NaN, rngLo = NaN, scRecent = false, earlyZone = false, earlyBuy = false;
  let lastFundSpring = -999, lastFundEP = -999, lastFundBase = null;
  let setupOk = false, trendChk = false, meCheck = false, isME = false, idxLvl = NaN;
  let armSig = false, buySig = false, starterSig = false, addSig = false, cancelSig = false, exitSig = false, exitWhy = '';
  let sellLvl = NaN, stopTxt = '', sellTxt = '', sizeTxt = '', sizeLbl = '', sizeF = 1, thinStk = false;
  let s200Up = false, volAvgI = NaN, baseLo = NaN;
  let prevIsME = false;
  let dispWyEvt = '';

  for (let i = 0; i < n; i++) {
    const close = c[i], high = h[i], low = l[i], open = o[i];
    const vA = volAvg[i];
    volAvgI = vA;

    // ── quality score ──
    fundPts = fund.fundPts[i]; fundMax = fund.fundMax[i];
    const corePts = fund.corePts[i], coreMax = fund.coreMax[i];
    momOk = isNa(spy.mom[i]) ? mom121[i] > 0 : mom121[i] > spy.mom[i];
    const q1 = momOk ? 2 : 0, n1 = isNa(mom121[i]) ? 0 : 2;
    const q2 = close > sma200[i] ? 1 : 0, n2 = isNa(sma200[i]) ? 0 : 1;
    const q3 = vol[i] < spy.vol[i] * 1.5 ? 1 : 0, n3 = !isNa(vol[i]) && !isNa(spy.vol[i]) ? 1 : 0;
    totalPts = fundPts + q1 + q2 + q3; totalMax = fundMax + n1 + n2 + n3;
    score = totalMax > 0 ? totalPts / totalMax : NaN;
    coreScore = coreMax > 0 ? corePts / coreMax : NaN;
    leaderOk = P.useLeader && momOk && !isNa(mom121[i]) && close >= hi52[i] * (1 - P.leaderNear / 100) && coreScore >= 0.5;
    lowData = P.useLowData && fundMax < 6;
    qualOk = lowData || score >= P.entryThr || leaderOk;
    const leaderHold = P.useLeader && momOk && !isNa(mom121[i]) && close >= hi52[i] * (1 - Math.max(P.leaderNear, P.leaderStay) / 100) && coreScore >= 0.5;
    qualHold = lowData || score >= P.entryThr || leaderHold;
    exitQ = P.scoreBasis === 'Core quality' && !isNa(coreScore) ? coreScore : score;
    qBad = !lowData && exitQ < P.avoidThr;
    out.score[i] = score; out.core[i] = coreScore;

    // ── market regime ──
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
          if (ftdD >= P.ftdDay && spyC / spyC1 - 1 >= P.ftdGain / 100 && spy.v[i] > spy.v1[i] && !ftdOn) { ftdOn = true; ftdTime = dates[i]; }
        }
      }
      if (spyC >= spyHi) { inCorr = false; ftdLow = NaN; ftdD = -1; ftdOn = false; }
    }
    regimeLive = regimeOn || (P.useFTD && ftdOn);
    regimeOk = !P.useRegime || (spy.have && regimeLive);   // no market data at all = regime unknown: no new buys (never assumed ON)
    out.regime[i] = isNa(spyS) ? -1 : regimeOn ? 1 : regimeLive ? 2 : 0;

    // ── trend template, Weinstein Stage 2 turn, pullback & VCP ──
    const isWeinMode = P.engineMode === 'Weinstein + VCP + Wyckoff';
    const isSuperMode = P.engineMode === 'Supertrend + Wyckoff';
    const isClassic = P.engineMode === 'Classic 8787';
    const s150Up = sma150[i] > (i >= 20 ? sma150[i - 20] : NaN);
    const rsUp = !isNa(rs[i]) && !isNa(rsSma50[i]) && rs[i] > rsSma50[i];
    const volStress = !isNa(spy.rv[i]) && spy.rv[i] > 0.35;
    const classicTrendOk = close > sma200[i] && sma50[i] > sma200[i] && sma200[i] > (i >= 20 ? sma200[i - 20] : NaN) && close >= hi52[i] * 0.75;
    const weinTurn = isWeinMode && !isNa(sma150[i]) && close > sma150[i] && sma50[i] > sma150[i] && s150Up && rsUp && close > sma200[i] && !volStress;
    trendOk = isSuperMode ? (!isNa(sma200[i]) && close > sma200[i] && sma50[i] > sma200[i] && stDir[i] === 1) : (classicTrendOk || weinTurn);
    ibs = high === low ? 0.5 : (close - low) / (high - low);
    const d7 = close <= lowest7[i];
    const gapBar = Math.abs(open / (i ? c[i - 1] : NaN) - 1) > P.gapSkip / 100;
    zoneB = close > sma200[i] && (rsi2s[i] <= P.rsi2Lvl || rsi4s[i] < P.rsi4Lvl || (P.useD7 && d7));
    vsaKnife = P.useWyConf && !isNa(vA) && vA > 0 && v[i] > vA * 1.5 && i > 0 && close < c[i - 1];
    const avwapOk = !P.useAvwap || (!isNa(avwap[i]) && close > avwap[i]);
    const vcpTrig = (P.useVcp && !isClassic) && !isNa(atr10[i]) && !isNa(atr50[i]) && atr10[i] < 0.85 * atr50[i] && close > hi10p[i] && v[i] > vA * 1.2;
    trigger = ((zoneB && ibs <= P.ibsMax && !gapBar && !vsaKnife) || vcpTrig) && avwapOk;

    // ── Wyckoff ──
    brkUp = P.useBrk && close > hi252p[i] && v[i] > vA * P.brkVol;
    rngHi = rngHiS[i]; rngLo = rngLoS[i];
    const upVol = upVolS[i], dnVol = dnVolS[i];
    const bigVol = v[i] > vA * P.wyVol;
    s200Up = sma200[i] > (i >= 20 ? sma200[i - 20] : NaN);
    const wyUp = close > sma200[i] && sma50[i] > sma200[i] && s200Up;
    const wyDn = close < sma200[i] && sma50[i] < sma200[i] && !s200Up;
    // bars since the last new 252-bar high
    let nearTop = false;
    for (let k = i, cnt = 0; k >= 0 && cnt <= 120; k--, cnt++) { if (h[k] >= hi52[k]) { nearTop = true; break; } }
    wyEvt = ''; wyPrev = wy;
    if (!isNa(sma200[i])) {
      if (wy === 0) wy = wyUp ? 2 : wyDn ? 4 : close > (hi52[i] + lo52[i]) / 2 ? 3 : 1;
      else if (wy === 1) {
        if (close > rngHi && bigVol && close > sma200[i]) { wy = 2; wyEvt = 'SOS'; }
        else if (wyUp) wy = 2;
        else if (wyDn && close < rngLo) wy = 4;
      } else if (wy === 2) {
        if (wyDn) wy = 4;
        else if (close < sma200[i] || (close < sma50[i] && dnVol > upVol * P.wyDnUp && nearTop)) wy = 3;
      } else if (wy === 3) {
        if (close < rngLo && bigVol) { wy = 4; wyEvt = 'SOW'; }
        else if (wyDn) wy = 4;
        else if (wyUp && close > rngHi && (!P.useWyConf || upVol >= dnVol)) wy = 2;
      } else if (wy === 4) {
        if (!wyDn && close > sma50[i]) wy = wyUp ? 2 : 1; // round 24 fix
      }
    }
    const wyChg = wy !== wyPrev && wyPrev !== 0;
    wyBlock = P.useWyck && (wy === 3 || wy === 4);
    const spring = wy === 1 && low < rngLo && close > rngLo;
    const upthr = wy === 3 && high > rngHi && close < rngHi;
    const sellClx = wy === 4 && v[i] > vA * 2.5 && low <= lo52[i];
    const buyClx = wy === 2 && v[i] > vA * 2.5 && high >= hi52[i];
    if (P.useWyConf && ((buyClx && ibs < 0.5) || upthr)) { clxBar = i; clxHi = high; }
    if (!isNa(clxBar) && close > clxHi) { clxBar = NaN; clxHi = NaN; }
    clxBlock = P.useWyConf && !isNa(clxBar) && i - clxBar <= 15;
    if (sellClx) { lastSC = i; scTime = dates[i]; }
    scRecent = !isNa(lastSC) && i - lastSC <= P.earlyWin;
    baseLo = baseLoS[i];
    earlyBuy = P.useEarly && wyChg && (wy === 1 || wy === 2) && wyPrev === 4 && scRecent && !qBad;
    earlyZone = P.useEarly && wy === 1 && scRecent && close > baseLo;

    setupOk = trendOk && qualOk && !qBad && regimeOk && !wyBlock && !clxBlock && avwapOk;

    // ── state machine ──
    lowQCnt = qBad ? lowQCnt + 1 : 0;
    belowCnt = close < sma200[i] ? belowCnt + 1 : 0;
    isME = nextWeekdayMonth(dates[i]) !== dates[i].slice(5, 7);
    const newMonth = i > 0 && dates[i].slice(5, 7) !== dates[i - 1].slice(5, 7);
    meCheck = isME || (newMonth && !prevIsME);
    trendChk = !P.trendME || meCheck;
    const nMe = meCl.length;
    idxLvl = nMe >= 9 ? meCl.slice(Math.max(nMe - 9, 0), nMe).reduce((a, b) => a + b, 0) / Math.min(9, nMe) : NaN;

    armSig = buySig = starterSig = addSig = cancelSig = exitSig = false; exitWhy = '';

    const doExit = (why) => {
      exitSig = true; exitWhy = why; state = 0; posU = 0;
      lastExitTime = dates[i]; lastExitPx = close; lastExitWhy = why;
    };

    if (isIdx) {
      if (meCheck && !isNa(idxLvl)) {
        if (state !== 2 && close > idxLvl) buySig = true;
        else if (state === 2 && close <= idxLvl) doExit('10-MONTH');
      }
    } else if (isSuperMode) {
      if (state === 2) {
        hiClose = Math.max(hiClose, close);
        if (stDir[i] === 1 && !isNa(stBand[i])) stopLvl = Math.max(stopLvl, stBand[i]);
        const stBreak = stDir[i] !== 1;
        const trendBreak = trendChk && (close < sma200[i] * (1 - P.trendBuf / 100) || belowCnt >= P.trendDays);
        const scoreBreak = P.exitOnScore && lowQCnt >= P.scoreDays;
        if (stBreak || trendBreak || scoreBreak) {
          doExit((stBreak ? 'STOP' : '') + (trendBreak ? (stBreak ? '+' : '') + 'TREND' : '') + (scoreBreak ? (stBreak || trendBreak ? '+' : '') + 'SCORE' : ''));
        }
      } else if (setupOk) {
        armSig = true; buySig = true; armBar = i; armPx = close;
      }
    } else if (state === 2) {
      hiClose = Math.max(hiClose, close);
      const effTrail = P.useWyTrail && (wy === 3 || wy === 4) ? Math.min(P.trailMult, P.wyTrailMult) : P.trailMult;
      stopLvl = Math.max(stopLvl, hiClose - effTrail * atr[i]);
      const stopHit = close < stopLvl;
      const trendBreak = trendChk && (close < sma200[i] * (1 - P.trendBuf / 100) || belowCnt >= P.trendDays);
      const scoreBreak = P.exitOnScore && lowQCnt >= P.scoreDays;
      const safeAdd = !P.useWyConf || (close <= entryPx * 1.10 && close <= sma50[i] * 1.12 && !clxBlock);
      if (stopHit || trendBreak || scoreBreak) {
        doExit((stopHit ? 'STOP' : '') + (trendBreak ? (stopHit ? '+' : '') + 'TREND' : '') + (scoreBreak ? (stopHit || trendBreak ? '+' : '') + 'SCORE' : ''));
      } else if (posU < 1 && (trigger || brkUp) && regimeOk && !wyBlock && close > sma50[i] && qualHold && (isNa(lastBuy) || i - lastBuy >= 10) && safeAdd) {
        addSig = true; lastBuy = i; posU = 1.0;
      }
    } else if (state === 1) {
      const maCancel = isWeinMode ? (close < sma200[i] || (sma50[i] < sma200[i] && (isNa(sma150[i]) || sma50[i] < sma150[i]))) : (close < sma200[i] || sma50[i] < sma200[i]);
      if (maCancel || qBad || !qualHold || !regimeOk || wyBlock) { cancelSig = true; state = 0; }
      else if ((trigger || brkUp) && !clxBlock) buySig = true;
      else if (i - armBar >= (isClassic && userParams.maxWait === undefined ? 20 : P.maxWait)) {
        const act = isClassic && userParams.timeoutAct === undefined ? 'Buy starter' : P.timeoutAct;
        if (act === 'Buy full') {
          if (!clxBlock) buySig = true;
        } else if (act === 'Buy starter') {
          if (!P.useWyConf || (close <= armPx * 1.08 && close <= sma50[i] * 1.12 && !clxBlock)) starterSig = true;
          else { armBar = i; armPx = close; }
        } else if (act === 'Cancel') { cancelSig = true; state = 0; }
      }
    } else if (setupOk) {
      armSig = true; armBar = i; armPx = close; state = 1;
      if (brkUp || (isWeinMode && trigger && !clxBlock)) buySig = true;
    }

    if (buySig || starterSig) {
      lastExitTime = null; lowQCnt = 0; state = 2;
      posU = buySig ? 1.0 : 0.5;
      entryPx = close; hiClose = close;
      const effInitM = isClassic && userParams.initMult === undefined ? 3.0 : P.initMult;
      const effMaxP = isClassic && userParams.maxInitPct === undefined ? 15.0 : P.maxInitPct;
      stopLvl = isIdx ? NaN : isSuperMode && stDir[i] === 1 && !isNa(stBand[i]) ? stBand[i] : Math.max(close - effInitM * atr[i], close * (1 - effMaxP / 100));
      lastBuy = i;
    }
    if (meCheck) { meCl.push(close); if (meCl.length > 12) meCl.shift(); }
    prevIsME = isME;

    // ── optional risk filters (information only: the state machine above is not touched) ──
    const riskNow = (P.riskVolOn && spy.rv[i] > P.riskVolThr / 100) || (P.riskCorrOn && spy.corr[i] === 1);
    if (riskNow && !riskPrev && state === 2) addEv(i, 'above', 'RISKOFF', 'RISK OFF',
      `RISK OFF: market stress. ${P.riskVolOn && spy.rv[i] > P.riskVolThr / 100 ? `SPY 21-day volatility is ${fPct(spy.rv[i])}, above ${P.riskVolThr}%` : 'SPY volatility is far above its normal level and SPY is below its 50-day average'}.\nEvidence is mixed (independent audit, Dec 2026, next-open fills): going to cash between RISK OFF and RISK ON helped a lot in 2008-09, and since 2012 it helped the hold-every-signal portfolio on the four older stock sets (+0.3 to +0.5 pts a year, worst drawdown 0 to 8 pts smaller) but not on 1,286 fresh stocks (-0.9 pts a year). In a 10-position portfolio since 2012 it COST 0.2 to 2.1 pts a year on all five stock sets and did not reduce the worst drawdown: the buy-back is often above the sale.\nWhat to do: no NEW positions until RISK ON. Selling what you hold and buying back after RISK ON is optional; the model keeps the position and its SELL rules still apply.`, '#ff9f1c');
    if (!riskNow && riskPrev && state === 2) addEv(i, 'below', 'RISKON', 'RISK ON',
      'RISK ON: the market stress ended and the model position is still valid (no SELL came). If you went to cash on RISK OFF, buy back at the next open.', '#2ee6a6');
    riskPrev = riskNow;
    out.risk[i] = riskNow ? 1 : 0;

    // ── per-bar chart series ──
    out.stop[i] = state === 2 || exitSig ? stopLvl : NaN;
    out.idxLevel[i] = isIdx ? idxLvl : NaN;
    out.wy[i] = wy; out.state[i] = state;
    out.zone[i] = state === 1 ? 1 : qBad ? 2 : 0;

    // ── signal text ──
    sellLvl = isIdx ? idxLvl : P.trendME ? nz(stopLvl, sma200[i] * (1 - P.trendBuf / 100)) : Math.max(nz(stopLvl), sma200[i] * (1 - P.trendBuf / 100));
    const meTxt = `at the month-end close, also below ${fPx(sma200[i] * (1 - P.trendBuf / 100))} (SMA 200 - ${P.trendBuf}%) or ${P.trendDays}+ closes below the SMA 200 (${fPx(sma200[i])})`;
    sellTxt = isIdx ? `${fPx(idxLvl)} at a month-end close (index mode: the 10-month level, it moves once a month)`
      : P.trendME ? `${fPx(sellLvl)} (stop, any day); ${meTxt}`
        : `${fPx(sellLvl)} (or after ${P.trendDays} closes below the SMA 200, now ${fPx(sma200[i])})`;
    stopTxt = (isIdx ? 'SELL if a month-end close is below ' : 'SELL if a daily close is below ') + sellTxt;
    // suggested size (round 29): normal position x min(1, 2% / ATR%). Lowers risk, not a return booster.
    const atrPct = atr[i] / c[i];
    sizeF = isNa(atrPct) || atrPct <= 0 ? 1 : Math.min(1, 0.02 / atrPct);
    thinStk = c[i] < 5 || nz(volAvg[i]) * c[i] < 5e6;
    sizeTxt = `Suggested size: ${Math.round(sizeF * 100)}% of a normal position (ATR ${(atrPct * 100).toFixed(1)}% of price; full size at 2% or less). Lowers the loss on a bad trade; in the tests it also lowered the yearly return.`
      + (isNa(sma200[i]) ? '' : ` Price is ${Math.round((c[i] / sma200[i] - 1) * 100)}% from the SMA 200` + (c[i] > sma200[i] * 1.19 ? ' (stretched: losses of 10%+ were more common above +19%)' : '') + '.')
      + (thinStk ? '\nCAUTION: price under 5 or 50-day trading value under 5M a day. The tests excluded such stocks; spreads and gaps are larger.' : '');
    sizeLbl = P.showSize && !isIdx ? (sizeF < 0.995 ? ` · size ${Math.round(sizeF * 100)}%` : '') + (thinStk ? ' ⚠' : '') : '';
    const sizeTip = P.showSize && !isIdx ? '\n' + sizeTxt : '';

    if (exitSig) {
      addEv(i, 'above', 'SELL', 'SELL ' + exitWhy,
        `SELL (${exitWhy})\nOwn it: sell at this close (or next open).\nDon't own it: do not buy.\n\nSTOP = close fell below the stop (initial stop, or highest close - ${P.trailMult} x ATR, whichever is higher).\nTREND = close more than ${P.trendBuf}% below SMA 200, or ${P.trendDays} closes below it${P.trendME ? ' (checked at the month-end close only)' : ''}.\nSCORE = ${P.scoreBasis === 'Core quality' ? 'core business quality' : 'quality score'} below ${fPct(P.avoidThr)} for ${P.scoreDays} closes in a row.\n10-MONTH = index mode: the month-end close fell below the 10-month average.`, PALETTE.SELL);
    }
    if (cancelSig) addEv(i, 'above', 'CANCEL', 'setup cancelled', 'SETUP CANCELLED: a check failed before a pullback came (trend, score, market or Wyckoff).\nDon\'t buy. Wait for a new SETUP.', PALETTE.CANCEL);
    if (P.showWyck && wyChg && (wy === 3 || wy === 4)) addEv(i, 'above', 'WY', wyName(wy) + ' (avoid)', WY_TIP[wy], PALETTE.WY[wy]);
    if (P.showWyck && upthr) addEv(i, 'above', 'UT', 'UT', 'UT = Upthrust: price poked above the distribution range high and closed back inside (failed breakout).\nDon\'t buy. Owners: do not add; watch the stop.', PALETTE.UT);
    if (P.showWyck && wyEvt === 'SOW') addEv(i, 'above', 'SOW', 'SOW', "SOW = Sign Of Weakness ('break the ice'): close below the distribution range low on heavy volume. Distribution -> Markdown.\nDon't buy. Owners: no adding; the model sells on its stop / SMA 200 rule (often the same day or soon after).", PALETTE.SOW);
    if (P.showWyck && buyClx) addEv(i, 'above', 'BC', 'BC?', 'BC? = possible Buying Climax: very heavy volume (over 2.5x average) at a 52-week high. Often near a top.\nDon\'t chase. Owners: hold with the stop, no adding here.', PALETTE.BC);

    if (armSig) {
      const lead = leaderOk && score < P.entryThr;
      addEv(i, 'below', 'SETUP', lead ? 'SETUP leader' : 'SETUP',
        `SETUP${lead ? ' (momentum leader)' : ''} = the stock passed the checks (quality score ${fPct(P.entryThr)}+ or momentum leader, ${isWeinMode ? 'Weinstein Stage 2 / uptrend' : 'uptrend'}, market, Wyckoff).\n\nDon't own it: WAIT for a pullback or VCP breakout. If none comes within ${P.maxWait} bars, ${P.timeoutAct === 'Buy full' ? 'BUY (full position)' : 'BUY ½'}.\nOwn it: HOLD.`, PALETTE.SETUP);
    }
    if (buySig) {
      const isBrk = brkUp && !trigger;
      addEv(i, 'below', 'BUY', (isBrk ? 'BUY breakout' : 'BUY') + sizeLbl,
        isIdx ? `BUY (index mode) = the month-end close is above the 10-month average. Buy a full position at this close (or next open).\n${stopTxt}\nNothing happens between month-ends.`
          : (isBrk ? `BUY (BREAKOUT) = the setup passed and price closed at a new 52-week high on ${P.brkVol}x+ normal volume. Strong stocks often don't pull back, so buy now (this close or next open).\n` : 'BUY = entry trigger inside an armed setup (pullback dip, VCP tightness breakout, or Stage 2 confirmation). Buy at this close (or next open).\n') + stopTxt + '\n\nAlready own it: this is a good point to ADD.' + sizeTip, PALETTE.BUY);
    }
    if (starterSig) addEv(i, 'below', 'HALF', 'BUY ½' + sizeLbl, `BUY ½ = no pullback came within ${P.maxWait} bars. Buy HALF a position now; buy the other half on the next ADD.\n${stopTxt}` + (sizeTip ? sizeTip + ' (Half of that now.)' : ''), PALETTE.HALF);
    if (addSig) {
      const brk = brkUp && !trigger;
      addEv(i, 'below', 'ADD', (brk ? 'ADD breakout' : 'ADD') + sizeLbl,
        (brk ? 'ADD (BREAKOUT) = new 52-week high on heavy volume while holding.' : 'ADD = dip inside an uptrend you are holding after a BUY ½.') + `\nOwn it: buy the second half (the model never goes above one full position).\nDon't own it: also a fair first entry.\n${stopTxt}` + (sizeTip ? sizeTip + ' (For the second half: half of that.)' : ''), PALETTE.ADD);
    }
    if (earlyBuy) {
      const ebVr = v[i] / vA;
      addEv(i, 'below', 'EARLY', 'EARLY BUY ⅓' + (ebVr >= P.ebVolHi ? ' (vol spike: caution)' : ebVr < P.ebVolLo ? ' (low vol)' : ''),
        `EARLY BUY ⅓ = bottom confirmed: a Selling Climax (SC?) happened in the last ${P.earlyWin} bars and Markdown has now ended (close back above the 50 SMA).\nDon't own it: OPTIONAL starter, buy 1/3 of a normal position. Stop: a close below ${fPx(baseLo)} (the base low).\nBuy the other 2/3 on the MARKUP BUY / ADD signals.\nOwn it: hold; no adding until MARKUP.\nVolume today: ${trim(ebVr, 1)}x average. Best band ${P.ebVolLo}-${P.ebVolHi}x.`, PALETTE.EARLY);
    }
    if (P.showWyck && wyChg && (wy === 1 || wy === 2)) addEv(i, 'below', 'WY', wyName(wy), WY_TIP[wy], PALETTE.WY[wy]);
    if (P.showWyck && spring) addEv(i, 'below', 'SPRING', 'Spring', 'SPRING (Wyckoff): price dipped under the accumulation range low and closed back inside. Sellers may be exhausted.\nEarly sign only: do NOT buy on it alone. Wait for MARKUP and a BUY signal.', PALETTE.SPRING);
    if (P.showWyck && wyEvt === 'SOS') addEv(i, 'below', 'SOS', 'SOS', "SOS = Sign Of Strength ('jump the creek'): close above the range high on heavy volume. Accumulation -> Markup.\nDon't buy the breakout day itself; wait for SETUP and the BUY (pullback) or BUY ½.", PALETTE.SOS);
    if (P.showWyck && sellClx) addEv(i, 'below', 'SC', 'SC?', 'SC? = possible Selling Climax: very heavy volume (over 2.5x average) at a 52-week low, i.e. panic selling.\nOften the START of a base, but NOT a buy: the low is usually undercut. Wait for EARLY BUY ⅓ (close back above the 50 SMA) or the MARKUP BUY.', PALETTE.SC);
    // ── Fundamental Base-to-Rally signals (strictly causal SEC Fundamental Fortress + Base Maturity + Spring / EP) ──
    // Base maturity (1,124-stock backtest, passes strict 4-universe rule): SMA50 flattening (>= -1% over 15 bars) OR Selling Climax (SC?) within 120 bars.
    const fbS50Flat = i >= 15 && !isNa(sma50[i]) && !isNa(sma50[i - 15]) && sma50[i - 15] > 0 && sma50[i] >= sma50[i - 15] * 0.99;
    const fbScRecent = !isNa(lastSC) && i - lastSC <= 120;
    if (P.useFundBase && !isIdx && state !== 2 && i >= 252 && fortress[i] === 1 && (fbS50Flat || fbScRecent) && !isNa(sma200[i]) && !isNa(sma50[i]) && volAvgI > 0) {
      const dd52 = hi52[i] > 0 ? (hi52[i] - close) / hi52[i] : 0;
      const rvol = v[i] / volAvgI;
      const rngB = high - low;
      const closePos = rngB > 0 ? (close - low) / rngB : 0.5;
      const gapPct = i > 0 && c[i - 1] > 0 ? (open - c[i - 1]) / c[i - 1] : 0;
      const chgPct = i > 0 && c[i - 1] > 0 ? (close - c[i - 1]) / c[i - 1] : 0;
      const fbStop = Math.max(!isNa(atr14[i]) ? close - 3.5 * atr14[i] : close * 0.85, close * 0.85, lo60[i] * 0.98);
      const isFundSpring = dd52 >= 0.20 && low <= lo60[i] * 1.05 && close > open && closePos >= 0.50 && rvol >= 1.8 && i - lastFundSpring >= 15;
      const isFundEP = dd52 >= 0.15 && close < sma200[i] * 1.05 && ((gapPct >= 0.03 && close > open) || (chgPct >= 0.06 && closePos >= 0.65)) && rvol >= 2.0 && close > sma50[i] && i - lastFundEP >= 15;
      if (isFundSpring) {
        lastFundSpring = i;
        lastFundBase = { kind: 'FUND SPRING ⅓', date: dates[i], px: close, stop: fbStop, bar: i };
        addEv(i, 'below', 'FSPRING', 'FUND SPRING ⅓',
          `FUND SPRING ⅓ = Fundamental Fortress + Mature Base bottom reversal (1,124-stock backtest, 2012-26: +19.9% 1y mean, +2.29% vs SPY, passed 4-universe rule).\nFundamentals PASS (FCF > 0, Safe balance sheet, RevG > 0%, Core >= 55%) + ${fbScRecent ? 'recent SC?' : 'flattening 50 SMA'} while down ${trim(dd52 * 100, 1)}% off 52w high, reversing off 60d lows on ${trim(rvol, 1)}x avg volume.\nDon't own it: OPTIONAL 1/3 starter entry at ${fPx(close)}. Stop: close < ${fPx(fbStop)} (max of 3.5xATR / -15% / 60d low). Scale to full on MARKUP BUY.`, PALETTE.FSPRING);
      }
      if (isFundEP) {
        lastFundEP = i;
        lastFundBase = { kind: 'FUND EP ⅓', date: dates[i], px: close, stop: fbStop, bar: i };
        addEv(i, 'below', 'FEP', 'FUND EP ⅓',
          `FUND EP ⅓ = Fundamental Episodic Pivot / PEAD catalyst (1,124-stock backtest, 2012-26: +19.9% 1y mean, +2.29% vs SPY, passed 4-universe rule).\nFundamentals PASS (FCF > 0, Safe balance sheet, RevG > 0%, Core >= 55%) + ${fbScRecent ? 'recent SC?' : 'flattening 50 SMA'} with a ${gapPct >= 0.03 ? '+' + trim(gapPct * 100, 1) + '% gap-up' : '+' + trim(chgPct * 100, 1) + '% thrust'} on ${trim(rvol, 1)}x avg volume above the 50 SMA.\nDon't own it: OPTIONAL 1/3 starter entry at ${fPx(close)}. Stop: close < ${fPx(fbStop)}. Scale to full on MARKUP BUY.`, PALETTE.FEP);
      }
    }
    dispWyEvt = wyEvt;

    // ── unfilled gaps ──
    if (P.showGaps && i > 0) {
      for (let g = gaps.length - 1; g >= 0; g--) {
        const gp = gaps[g];
        const filled = gp.up ? low <= gp.bottom : high >= gp.top;
        const far = Math.abs((gp.top + gp.bottom) / 2 / close - 1) * 100 > P.gapFar;
        if (filled || far) gaps.splice(g, 1);
        else {
          if (gp.up && low < gp.top) gp.top = low;
          if (!gp.up && high > gp.bottom) gp.bottom = high;
        }
      }
      if (low > h[i - 1] && (low / h[i - 1] - 1) * 100 >= P.gapMinPct) gaps.push({ left: i - 1, top: low, bottom: h[i - 1], up: true });
      if (high < l[i - 1] && (l[i - 1] / high - 1) * 100 >= P.gapMinPct) gaps.push({ left: i - 1, top: l[i - 1], bottom: high, up: false });
      while (gaps.length > P.gapMax) gaps.shift();
    }

    // ── pivots for support / resistance ──
    if (!isNa(phS[i])) pivLvls.push(phS[i]);
    if (!isNa(plS[i])) pivLvls.push(plS[i]);
    while (pivLvls.length > 80) pivLvls.shift();
  }

  // ═════════════ After the loop: everything below describes the LAST bar ═════════════
  const L = n - 1;
  const last = {
    close: c[L], date: dates[L], sma50: sma50[L], sma200: sma200[L], hi52: hi52[L], lo52: lo52[L],
    rsi14: rsi14s[L], rsi2: rsi2s[L], atr: atr[L],
  };

  // support / resistance
  const sr = { resistance: [], support: [] };
  if (P.showSR && n) {
    const above = [], below = [];
    for (const p of pivLvls) (p > c[L] ? above : below).push(p);
    if (hi52[L] > c[L]) above.push(hi52[L]);
    above.sort((a, b) => a - b); below.sort((a, b) => b - a);
    let lastR = NaN; for (const p of above) if (sr.resistance.length < P.srCount && (isNa(lastR) || (p / lastR - 1) * 100 >= P.srMerge)) { sr.resistance.push(p); lastR = p; }
    let lastS = NaN; for (const p of below) if (sr.support.length < P.srCount && (isNa(lastS) || (lastS / p - 1) * 100 >= P.srMerge)) { sr.support.push(p); lastS = p; }
  }

  // ── what to do NOW ──
  const close = c[L];
  const d7Next = lowest6[L];
  const ownExit = trendChk && (close < sma200[L] * (1 - P.trendBuf / 100) || belowCnt >= P.trendDays);
  const trendSell = isIdx ? `${fPx(idxLvl)} at a month-end close (10-month level)` : fPx(sma200[L] * (1 - P.trendBuf / 100)) + (P.trendME ? ' at a month-end close' : '');
  const waitWhy = wyBlock ? `Wyckoff ${wyName(wy)} - avoid` : clxBlock ? `Wyckoff climax / upthrust cooldown (${15 - (L - clxBar)} bars or close > ${fPx(clxHi)})` : !regimeOk ? 'market regime off' : !trendOk ? 'trend not confirmed' : !qualOk ? 'score below setup level, not a momentum leader' : 'waiting for setup';
  let actKey = 'WAIT', actNew = '', actNote = '', actOwn = '', actTone = 'orange';
  const lastSellMsg = () => `Model SOLD on ${fDate(lastExitTime)} at ${fPx(lastExitPx)}`;
  if (exitSig) { actKey = 'SELL'; actTone = 'red'; actNew = 'Do not buy'; actOwn = `SELL now (${exitWhy})`; }
  else if (buySig || starterSig) {
    actKey = buySig ? (brkUp && !trigger ? 'BUY (breakout)' : 'BUY') : 'BUY ½ (half position)'; actTone = 'green';
    actNew = (buySig ? 'BUY now' : 'BUY HALF now') + '. ' + stopTxt;
    actOwn = (isIdx ? 'BUY now (full position). ' : 'ADD now. ') + stopTxt;
  } else if (isIdx) {
    actKey = state === 2 ? 'HOLD (index mode)' : 'WAIT (index mode: cash)'; actTone = state === 2 ? 'green' : 'orange';
    actNew = isNa(idxLvl) ? 'Not enough history yet (needs 9 month-end closes)' : state === 2 ? `Model is invested. Buying now is fine: ${stopTxt}` : `No buy yet: BUY at a month-end close above ${fPx(idxLvl)} (10-month level)`;
    actOwn = isNa(idxLvl) ? 'No signal yet' : state === 2 ? `HOLD. ${stopTxt}. Ignore dips between month-ends`
      : lastExitTime ? `${lastSellMsg()} (month-end close below the 10-month average). Re-enter at a month-end close above ${fPx(idxLvl)}` : `Model is in cash. Re-enter at a month-end close above ${fPx(idxLvl)}`;
  } else if (addSig) {
    actKey = 'ADD / BUY'; actTone = 'teal';
    actNew = `BUY now (dip in an uptrend). ${stopTxt}`; actOwn = `ADD the second half now (up to one full position). ${stopTxt}`;
  } else if (state === 2) {
    actKey = 'HOLD'; actTone = 'green';
    actNew = wyBlock ? `Do not buy (Wyckoff ${wyName(wy)})` : !regimeOk ? 'Do not buy (market regime off)' : !qualOk ? 'Do not buy (quality gate fails)'
      : posU >= 1 ? `Model is fully invested, so no ADD marker will show. A fair entry for you: a close <= ${fPx(d7Next)} near the day's low, above the 50 SMA`
        : `WAIT for a dip: BUY if close <= ${fPx(d7Next)} near the day's low (and above the 50 SMA, no gap, 10+ bars since the last buy)`;
    actOwn = `HOLD. SELL if close < ${sellTxt}` + (wyBlock ? '. No adding' : posU >= 1 ? '. Full position: no more adding' : '');
  } else if (state === 1) {
    actKey = 'WAIT for pullback (setup armed)'; actTone = 'blue';
    actNew = `BUY if close <= ${fPx(d7Next)} near the day's low (bar ${L - armBar} of ${P.maxWait})`;
    actOwn = lastExitTime ? `Model is OUT since its SELL on ${fDate(lastExitTime)} (${lastExitWhy}). Re-enter on the next BUY / BUY ½` : `HOLD. ADD when BUY appears. SELL if close < ${trendSell}`;
  } else {
    const avoid = wyBlock || qBad;
    actKey = avoid ? 'AVOID' : 'WAIT (no buy)'; actTone = avoid ? 'red' : 'orange';
    actNew = avoid ? `Do NOT buy (${wyBlock ? 'Wyckoff ' + wyName(wy) : 'low business quality'})` : `No buy yet: ${waitWhy}`;
    actOwn = ownExit ? `SELL: below the SMA 200 rule (${trendSell})` : wy === 3 ? `HOLD, no adding. SELL on the model's stop or SMA 200 rule (${trendSell})` : `HOLD, no adding. SELL if close < ${trendSell}`;
    if (P.useEarly && wy === 4 && scRecent) {
      actNote = `SC? ${fDate(scTime)}: possible bottom forming. EARLY BUY ⅓ on a close above ` + (sma50[L] < sma200[L] && !s200Up ? `both the 50 SMA and the falling 200 SMA (${fPx(Math.max(sma50[L], sma200[L]))})` : `the 50 SMA (${fPx(sma50[L])})`);
    }
    if (earlyZone && !qBad) {
      actKey = earlyBuy ? 'EARLY BUY ⅓' : 'EARLY ZONE (bottom confirmed)'; actTone = 'teal';
      actNew = `${earlyBuy ? 'Optional: buy 1/3 now' : 'Optional 1/3 starter allowed'}, SELL it if close < ${fPx(baseLo)} (base low). Buy the rest on the MARKUP BUY`;
      actOwn = `HOLD. SELL if close < ${fPx(baseLo)}. Add only on MARKUP BUY / ADD`;
    }
    if (lastExitTime && !earlyZone) actOwn = `${lastSellMsg()} (${lastExitWhy}). If you still hold, you are past the exit: sell, or keep only under your own stop. Re-enter on a new BUY`;
    if (P.useFundBase && lastFundBase && L - lastFundBase.bar <= 10 && close >= lastFundBase.stop) {
      const fbMsg = `${lastFundBase.kind} on ${fDate(lastFundBase.date)} @ ${fPx(lastFundBase.px)} (optional 1/3 starter, stop < ${fPx(lastFundBase.stop)}).`;
      actNote = actNote ? `${actNote} | ${fbMsg}` : fbMsg;
    }
  }

  // ── WATCH level: the price (and volume) that would fire the NEXT buy-type signal ──
  const watch = { key: '', lvl: NaN, op: '>', cond: '', vol: '', volShort: '', note: '', tone: 'gray' };
  const needBoth = sma50[L] < sma200[L] && !s200Up;
  if (isIdx) {
    if (state === 2) Object.assign(watch, { note: `Index mode: HOLD. SELL only if a month-end close is below ${fPx(idxLvl)}`, lvl: idxLvl, key: 'SELL (index mode)', op: '<=', cond: `the month-end close <= ${fPx(idxLvl)} (10-month level)`, tone: 'SELL' });
    else Object.assign(watch, { key: 'BUY (index mode)', lvl: idxLvl, cond: `the month-end close > ${fPx(idxLvl)} (10-month level; checked only on the last trading day of the month)`, vol: 'any volume', tone: 'BUY' });
  } else if (state === 2) {
    const addCapLvl = P.useWyConf ? Math.min(entryPx * 1.10, sma50[L] * 1.12) : Infinity;
    if (posU >= 1) watch.note = `Full position: no more ADDs. HOLD until SELL (close < ${fPx(sellLvl)})`;
    else if (wyBlock || clxBlock || !regimeOk || !qualOk) watch.note = `No ADD now (${wyBlock ? 'Wyckoff ' + wyName(wy) : clxBlock ? 'climax / upthrust cooldown' : !regimeOk ? 'market regime off' : 'quality gate fails'})`;
    else if (P.useWyConf && d7Next > addCapLvl) watch.note = `Starter in profit (+${trim((close / entryPx - 1) * 100, 1)}%): Safe-ADD caps averaging up above ${fPx(addCapLvl)} (entry + 10% / SMA50 + 12%) to protect cost basis. HOLD starter until SELL`;
    else Object.assign(watch, { key: 'ADD', lvl: Math.min(d7Next, addCapLvl), op: '<=', cond: `close <= ${fPx(Math.min(d7Next, addCapLvl))} (or RSI(2) <= ${P.rsi2Lvl}), near the day's low, still above the 50 SMA ${fPx(sma50[L])}` + (!isNa(lastBuy) && L - lastBuy < 10 ? `; earliest in ${10 - (L - lastBuy)} bars` : ''), vol: P.useWyConf ? `<= 1.5x avg (${fVol(volAvgI * 1.5)}) on down days (VSA no-supply dip)` : 'any volume (pullback results did not depend on volume)', tone: 'ADD' });
  } else if (state === 1) {
    Object.assign(watch, { key: 'BUY', lvl: d7Next, op: '<=', cond: `close <= ${fPx(d7Next)} (or RSI(2) <= ${P.rsi2Lvl}), near the day's low, but above the SMA 200 ${fPx(sma200[L])} (a close below it cancels the setup)`, vol: P.useWyConf ? `<= 1.5x avg (${fVol(volAvgI * 1.5)}) on down days (VSA no-supply pullback)` : 'any volume (pullback results did not depend on volume)', note: `If no dip: BUY ½ in ${Math.max(P.maxWait - (L - armBar), 0)} bars` + (P.useWyConf ? ` only if tight (<= ${fPx(Math.min(armPx * 1.08, sma50[L] * 1.12))}); else re-anchors without chasing` : ''), tone: 'BUY' });
  } else if (P.useWyck && wy === 4 && P.useEarly && scRecent) {
    Object.assign(watch, {
      key: 'EARLY BUY ⅓', lvl: needBoth ? Math.max(sma50[L], sma200[L]) : sma50[L], cond: `close > ${fPx(needBoth ? Math.max(sma50[L], sma200[L]) : sma50[L])}` + (needBoth ? ' (above both the 50 and the falling 200 SMA)' : ' (50 SMA, it moves daily)'),
      vol: `${P.ebVolLo}-${P.ebVolHi}x avg = ${fVol(volAvgI * P.ebVolLo)} to ${fVol(volAvgI * P.ebVolHi)} shares`, volShort: `${fVol(volAvgI * P.ebVolLo)} - ${fVol(volAvgI * P.ebVolHi)}`,
      note: `Bottom watch after SC? on ${fDate(scTime)}. Optional 1/3 starter, stop below base low ${fPx(baseLo)}`, tone: 'EARLY',
    });
  } else if (P.useWyck && wy === 4 && !P.useEarly) {
    Object.assign(watch, { key: 'Markdown ends (NOT a buy)', lvl: needBoth ? Math.max(sma50[L], sma200[L]) : sma50[L], cond: `close > ${fPx(needBoth ? Math.max(sma50[L], sma200[L]) : sma50[L])}` + (needBoth ? ' (above both the 50 and the falling 200 SMA)' : ' (50 SMA, it moves daily)'), note: 'Then ACCUMULATION -> MARKUP -> SETUP -> BUY. No buying before that', tone: 'WY1' });
  } else if (P.useWyck && wy === 4) {
    Object.assign(watch, { key: 'SC? (bottom START, not a buy)', lvl: lo52[L], op: '<=', cond: `a new 52-week low (low <= ${fPx(lo52[L])})`, vol: `> 2.5x avg = ${fVol(volAvgI * 2.5)} shares (panic selling)`, volShort: `> ${fVol(volAvgI * 2.5)}`, note: 'Then wait for EARLY BUY ⅓ (close back above the 50 SMA)', tone: 'SC' });
  } else if (P.useWyck && wy === 1) {
    const lv = Math.max(rngHi, sma200[L]);
    Object.assign(watch, { key: 'SOS -> MARKUP', lvl: lv, cond: `close > ${fPx(lv)} (range high${sma200[L] > rngHi ? ' and the 200 SMA' : ''})`, vol: `>= ${P.wyVol}x avg = ${fVol(volAvgI * P.wyVol)} shares`, volShort: `>= ${fVol(volAvgI * P.wyVol)}`, note: 'Or MARKUP on any volume once the 50 SMA is above a rising 200 SMA. SOS is not a buy: then SETUP -> BUY on the next dip', tone: 'SOS' });
  } else if (P.useWyck && wy === 3) {
    const lv = Math.max(rngHi, sma200[L]);
    Object.assign(watch, { key: 'back to MARKUP', lvl: lv, cond: `close > ${fPx(lv)} (range high), with the 50 SMA above a rising 200 SMA` + (P.useWyConf ? ' and 20-bar up-vol >= down-vol' : ''), vol: P.useWyConf ? '20-bar up-vol >= down-vol (demand absorbs supply)' : 'no minimum (heavier is better)', note: 'No buys while in Distribution', tone: 'WY2' });
  } else {
    const tLvl = Math.max(sma200[L], hi52[L] * 0.75);
    watch.key = 'SETUP'; watch.tone = 'SETUP'; watch.vol = 'no minimum';
    if (!trendOk) { watch.lvl = tLvl; watch.cond = `close > ${fPx(tLvl)} (200 SMA / 75% of 52w high), 50 SMA > 200 SMA and 200 SMA rising`; }
    else if (!regimeOk) watch.cond = 'market: SPY back above its 200 SMA' + (P.useFTD ? `, or a follow-through day (SPY up >= ${P.ftdGain}% on higher volume, rally day ${P.ftdDay}+)` : '');
    else if (clxBlock) { watch.lvl = clxHi; watch.cond = `climax / upthrust cooldown ends (${15 - (L - clxBar)} bars left, or close > ${fPx(clxHi)})`; }
    else if (!qualOk) {
      watch.lvl = P.useLeader && momOk && coreScore >= 0.5 ? hi52[L] * (1 - P.leaderNear / 100) : NaN;
      watch.cond = P.useLeader ? `momentum-leader zone: close >= ${fPx(hi52[L] * (1 - P.leaderNear / 100))} (within ${P.leaderNear}% of the 52w high) while beating SPY; or quality score >= ${fPct(P.entryThr)}` : `quality score >= ${fPct(P.entryThr)}`;
    } else if (qBad) watch.cond = `core quality back to >= ${fPct(P.avoidThr)} (now ${fPct(exitQ)})`;
    else watch.cond = 'all checks pass: SETUP on this close';
    watch.note = 'SETUP is not a buy: then BUY on the next dip';
  }
  if (P.useBrk && !isIdx && state <= 1 && !wyBlock && (state === 1 || setupOk || trendOk)) watch.note = cat(watch.note, `Breakout BUY: close > ${fPx(hi52[L])} on >= ${P.brkVol}x avg (${fVol(volAvgI * P.brkVol)})`, '. ');
  const watchTxt = watch.key === '' ? watch.note : watch.key + ' if ' + watch.cond + (watch.vol ? ' | volume: ' + watch.vol : '') + (watch.note ? ' | ' + watch.note : '');

  const rsi14 = rsi14s[L], rsi2 = rsi2s[L];

  // ── Real-time complementary signal metrics (Round 37: strictly causal, zero assumptions) ──
  // Combines the Round 37 / Round 31 surviving orthogonal tie-breakers (Buybacks, OBV Accumulation, Quality Score, Low Loss-Risk).
  // Missing components are skipped (never assumed 0). Informational ranking only: never alters or blocks BUY/SELL signals.
  const clamp = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);
  const vol60s = stdev(ret, 60);
  const annVol60 = L >= 60 && !isNa(vol60s[L]) ? vol60s[L] * Math.sqrt(252) : NaN;
  const dist52 = L >= 0 && hi52[L] > 0 ? c[L] / hi52[L] - 1 : NaN;
  let worstDrop60 = NaN;
  if (L >= 60) {
    let mn = 0;
    for (let k = L - 59; k <= L; k++) if (!isNa(ret[k]) && ret[k] < mn) mn = ret[k];
    worstDrop60 = mn;
  }
  const lriskRaw = !isNa(annVol60) && !isNa(dist52) && !isNa(worstDrop60)
    ? -annVol60 + dist52 + worstDrop60 * 3
    : NaN;
  const annVol252 = !isNa(vol[L]) ? vol[L] * Math.sqrt(252) : NaN;
  const vam = !isNa(mom121[L]) && annVol252 > 0 ? mom121[L] / annVol252 : NaN;
  let obvAcc = NaN;
  if (L >= 20 && volAvg[L] > 0) {
    let dObv = 0;
    for (let k = L - 19; k <= L; k++) dObv += c[k] > c[k - 1] ? v[k] : c[k] < c[k - 1] ? -v[k] : 0;
    obvAcc = dObv / (20 * volAvg[L]) - (c[L] / c[L - 20] - 1);
  }
  const shChgLast = fund.detail && !isNa(fund.detail.shChg) ? fund.detail.shChg : NaN;
  const zBuyb = !isNa(shChgLast) ? clamp((1 - shChgLast) / 0.04, -2, 2) : NaN;
  const zObv = !isNa(obvAcc) ? clamp(obvAcc / 0.4, -2, 2) : NaN;
  const zQual = !isNa(score) ? clamp((score - 0.5) * 4, -2, 2) : NaN;
  const zLrisk = !isNa(lriskRaw) ? clamp((lriskRaw + 0.75) / 0.4, -2, 2) : NaN;
  const priParts = [zBuyb, zObv, zQual, zLrisk].filter((x) => !isNa(x));
  const priRaw = priParts.length ? priParts.reduce((a, b2) => a + b2, 0) / priParts.length : NaN;
  const priorityPct = isNa(priRaw) ? NaN : Math.round(clamp((priRaw + 1.5) / 3.0 * 100, 0, 100));
  const stabilityPct = priorityPct; // preserved alias for UI & tests

  const metrics = {
    priorityPct: isNa(priorityPct) ? null : priorityPct,
    stabilityPct: isNa(stabilityPct) ? null : stabilityPct,
    legsUsed: priParts.length,
    shChg: isNa(shChgLast) ? null : Number((shChgLast - 1).toFixed(4)),
    lriskRaw: isNa(lriskRaw) ? null : Number(lriskRaw.toFixed(4)),
    annVol60: isNa(annVol60) ? null : Number(annVol60.toFixed(4)),
    dist52: isNa(dist52) ? null : Number(dist52.toFixed(4)),
    worstDrop60: isNa(worstDrop60) ? null : Number(worstDrop60.toFixed(4)),
    vam: isNa(vam) ? null : Number(vam.toFixed(3)),
    obvAcc: isNa(obvAcc) ? null : Number(obvAcc.toFixed(3)),
  };

  const planTxt = `NOW (${fDate(dates[L])}): ${actKey}\nDon't own it -> ${actNew}\nOwn it -> ${actOwn}` + (actNote ? `\nBottom watch -> ${actNote}` : '') + `\nWATCH -> ${watchTxt}\nWyckoff ${wyName(wy)}${wy === 3 || wy === 4 ? ' (AVOID)' : ''}  |  Score ${fPct(score)}  |  RSI14 ${fNum(rsi14)}  RSI2 ${fNum(rsi2)}`
    + (isIdx ? `\nIndex mode: only the 10-month rule decides (month-end close vs ${fPx(idxLvl)}). Score, regime, Wyckoff and RSI are information only. Leveraged ETFs decay.` : fundMax === 0 ? '\nNote: no company fundamentals (ETF / fund / foreign filer). Leveraged ETFs decay; this tool is built for stocks.' : '');

  // ── dashboard table (same rows as the Pine table) ──
  const D = fund.detail;
  const okTone = (good, avail) => (!avail ? 'gray' : good ? 'good' : 'bad');
  const rows = [];
  const row = (label, value, tone, full = false, tip = '') => rows.push({ label, value, tone, full, tip });
  row('NOW', actKey + (input.provisional ? '  (intraday: final at the close)' : ''), actTone, false, planTxt);
  row("Don't own it", actNew, actTone);
  row('Own it', actOwn, actTone);
  if (P.showSize && !isIdx && (buySig || starterSig || addSig)) row('Suggested size', sizeTxt, thinStk ? 'orange' : 'gray');
  if (P.showWatch && watchTxt) row('WATCH (next buy)', watchTxt, watch.tone);
  if (actNote) row('Bottom watch', actNote, 'teal');
  row('Quality score', `${totalPts} / ${totalMax}  (${fPct(score)})` + (score < P.entryThr && qualOk ? (lowData ? '  gate passes: low data' : '  gate passes: momentum leader') : ''), okTone(qualOk, !isNa(score) || lowData));
  row('Data coverage', `${fundMax} / 12 business points` + (lowData ? '  LOW DATA: price rules decide' : fundMax < 6 ? '  LOW DATA' : ''), okTone(fundMax >= 6, true));
  if (isIdx) row('Index mode', `ON (${input.type}): 10-month rule, level ${fPx(idxLvl)}. The rows below are information only`, 'aqua');
  row('Momentum leader', leaderOk ? `Yes (core quality ${fPct(coreScore)})` : !P.useLeader ? 'off' : `No (core ${fPct(coreScore)}, ${fPct(close / hi52[L] - 1)} from 52w high)`, okTone(leaderOk, !isNa(coreScore)));
  const spyS = spy.s[L];
  row('Market regime', !spy.have ? 'UNKNOWN (no SPY / S&P 500 data): no new buys' : isNa(spyS) ? 'n/a (under 200 days of SPY data)' : regimeOn ? 'ON (SPY above 200 SMA)' : regimeLive ? `ON (follow-through day ${fDate(ftdTime)})` : 'OFF (no new buys)', okTone(regimeLive, !isNa(spyS)));
  row('Wyckoff phase', wyName(wy) + (wy === 3 || wy === 4 ? '  (AVOID)' : clxBlock ? '  (climax cooldown)' : ''), 'wy' + wy);
  row('Trend template', trendOk ? 'Pass' : 'Fail', okTone(trendOk, !isNa(sma200[L])));
  if (D) {
    const [p1, p2, p3, p4, p5, p6, p7, p8] = D.p, [m1, m2, m3, m4, m5, m6, m7, m8] = D.m;
    // n/a = not in the SEC filing, not derivable from it and not in Yahoo's statements: the check is left out (never 0)
    const src = D.src || {}, tag = (...ks) => { const s = [...new Set(ks.map((k) => src[k]).filter(Boolean))]; return s.length ? `  (${s.map(srcLabel).join(', ')})` : ''; };
    row('  Gross profit/assets', isNa(D.gpa) ? 'n/a: not reported' : fPct(D.gpa) + tag('gp', 'ta'), okTone(p1 >= 1, m1 > 0), true);
    row('  FCF>0, CFO>NI', m2 ? `${p2} / ${m2}` + (isNa(D.fcf) ? '  (no capex figure: FCF n/a)' : '') + tag('cfo', 'capex', 'ni') : 'n/a: not reported', okTone(p2 === m2, m2 > 0), true);
    row('  Share count y/y', isNa(D.shChg) ? 'n/a: not reported' : fPct(D.shChg - 1) + (D.shChg > 2 || D.shChg < 0.5 ? '  (share count changed >2x: merger or share-class change?)' : ''), okTone(p3 >= 1, m3 > 0), true);
    row('  Asset growth', isNa(D.agr) ? 'n/a: not reported' : fPct(D.agr) + tag('ta'), okTone(p4 === 1, m4 > 0), true);
    row('  Earn / FCF yield', `${fPct(D.ey)} / ${fPct(D.fcfy)}` + tag('eps', 'capex', 'cfo'), okTone(p5 >= 1, m5 > 0), true);
    row('  Safety', !isNa(D.z) ? `Altman Z ${fNum(D.z)}` + tag('ac', 'lc', 're', 'ebit', 'tl', 'rev', 'ta') : !isNa(D.de) ? `D/E ${fNum(D.de)}` + tag('debt', 'ltd', 'equity') : 'n/a: no Altman Z inputs and no debt figure', okTone(p6 === 1, m6 > 0), true);
    row('  Revenue growth', isNa(D.revG) ? 'n/a: not reported' : fPct(D.revG) + tag('rev'), okTone(p7 === 1, m7 > 0), true);
    row('  Piotroski F', isNa(D.fscore) ? `n/a: ${D.fscoreMiss || 'some'} of its inputs not reported` : String(D.fscore), okTone(p8 === 1, m8 > 0), true);
  }
  row('  12-1m momentum', `${fPct(mom121[L])} vs SPY ${fPct(spy.mom[L])}`, okTone(momOk, !isNa(mom121[L])), true);
  row('  Volatility (yearly)', `${fPct(vol[L] * Math.sqrt(252))} vs SPY ${fPct(spy.vol[L] * Math.sqrt(252))}`, okTone(vol[L] < spy.vol[L] * 1.5, !isNa(vol[L]) && !isNa(spy.vol[L])), true);
  row('Pullback now?', `${zoneB ? (vsaKnife ? 'HIGH-VOL SUPPLY (wait dry-up)' : 'IN ZONE') : 'no'}  RSI2 ${fNum(rsi2)}  IBS ${fNum(ibs)}`, zoneB ? (vsaKnife ? 'orange' : 'teal') : 'gray');
  row('Priority (4-factor rank)', isNa(priorityPct) ? 'n/a' : `${priorityPct}%  (${priParts.length}/4 legs: OBV ${fNum(obvAcc)}, 60d vol ${fPct(annVol60)})`, isNa(priorityPct) ? 'gray' : priorityPct >= 70 ? 'good' : priorityPct < 45 ? 'orange' : 'gray', false,
    'Round 37 10-slot tie-breaker (informational only, never blocks signals): equal-weight composite of the 4 surviving Round 37 factors (Buybacks, OBV Accumulation, Quality Score, Low Loss-Risk; missing legs skipped). Lifted K=10 CAGR from 10.5% to 12.3% at thr=0.65 and 13.7% at thr=0.50 (2012-26).');
  row('  Vol-adj momentum / OBV', `VAM ${fNum(vam)}  |  OBV acc ${fNum(obvAcc)}`, 'gray', true);
  if (P.useFundBase && !isIdx) {
    const fbOk = fortress[L] === 1;
    const fbLast = lastFundBase ? ` | Last: ${lastFundBase.kind} ${fDate(lastFundBase.date)} @ ${fPx(lastFundBase.px)} (stop ${fPx(lastFundBase.stop)})` : '';
    row('Fund base-to-rally', `${fbOk ? 'Fortress PASS' : 'Fortress FAIL'}${fbLast}`, fbOk ? 'good' : 'gray', false,
      '1,124-stock backtest (2012-26; docs/FUND_BASE_RALLY_PROOF.md): FCF > 0, Safe balance sheet (Altman Z > 1.8 or D/E < 1.5), Revenue YoY > 0%, Core >= 55%. Pairs with Spring (bottom reversal) or EP (catalyst gap/thrust) for optional 1/3 starter entries.');
  }
  if (input.verification && input.verification.price) {
    const pv = input.verification.price;
    const fv = input.verification.fundamentals;
    const fNote = fv && fv.status === 'MISMATCH' ? ` | SEC vs Yahoo: ${fv.discrepancies.length} mismatch(es)` : '';
    row('Data verification', `${pv.status}${pv.diffPct != null ? ` (${pv.diffPct}% diff vs Stooq on ${pv.date})` : ''}${fNote}`, pv.status === 'MISMATCH' || (fv && fv.status === 'MISMATCH') ? 'bad' : pv.status === 'VERIFIED' ? 'good' : 'gray', false, pv.message);
  }
  row('RSI(14)', fNum(rsi14) + (rsi14 > 70 ? '  overbought' : rsi14 < 30 ? '  oversold' : rsi14 > 50 ? '  momentum up' : '  momentum down'), rsi14 > 70 ? 'orange' : rsi14 < 30 ? 'blue' : 'gray');
  if (input.vix !== undefined && input.vix !== null) {
    const vx = input.vix;
    row('Market fear (VIX)', vx > 30 ? `Panic (${fNum(vx)})` : vx > 20 ? `Elevated (${fNum(vx)})` : `Calm (${fNum(vx)})`, 'gray', true);
  }

  return {
    params: P, isIdx, n,
    series: out, events, gaps: gaps.map((g) => ({ ...g, leftDate: dates[g.left] })), sr,
    last,
    state: { code: state, posU, stop: stopLvl, entryPx, lastExit: lastExitTime ? { date: lastExitTime, px: lastExitPx, why: lastExitWhy } : null, regimeLive, wy, wyName: wyName(wy), ftdTime },
    size: { factor: sizeF, thin: thinStk, text: sizeTxt },
    metrics,
    now: { key: actKey, tone: actTone, dontOwn: actNew, own: actOwn, note: actNote, watch, watchText: watchTxt, plan: planTxt },
    table: rows,
    fundamentals: { fy: fund.fy, fundMax, fundPts, score, coreScore, lowData, qualOk, leaderOk },
  };
}
