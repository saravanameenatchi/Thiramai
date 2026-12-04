// Orchestrates data fetch + multi-source verification + engine run and shapes the JSON the UI (and the scanner) consume.
import { getPrices, isProvisional, normalizeSymbol, getYahooAnnual } from './data/yahoo.js';
import { getStooqPrices, verifyPrices } from './data/stooq.js';
import { getFacts } from './data/sec.js';
import { fyTable, dailyFundamentals, YAHOO_TYPES } from './engine/fundamentals.js';
import { runLTI, PALETTE, DEFAULTS } from './engine/lti.js';

const r4 = (x) => (Number.isFinite(x) ? Math.round(x * 1e4) / 1e4 : null);
const arr = (a, from) => { const o = new Array(a.length - from); for (let i = from; i < a.length; i++) o[i - from] = r4(a[i]); return o; };

export function cleanParams(p) {
  const out = {};
  for (const [k, v] of Object.entries(p || {})) if (k in DEFAULTS && typeof v === typeof DEFAULTS[k] && !(typeof v === 'number' && !Number.isFinite(v))) out[k] = v;
  return out;
}

/** Build engine input for a symbol with multi-source price & fundamental verification. Exposed for tests / scripts. */
export async function loadInput(symbol, { refresh = false, verify = true } = {}) {
  const warnings = [];
  const sym = normalizeSymbol(symbol);
  let px = null;
  let backupPx = null;
  try {
    px = await getPrices(sym, { refresh });
  } catch (e) {
    // Automatic fallback to independent backup provider (Stooq) if Yahoo fails or rate-limits
    backupPx = await getStooqPrices(sym, { refresh });
    if (backupPx) {
      px = backupPx;
      warnings.push(`Yahoo Finance unavailable (${e.message}): using Stooq backup daily prices. Verify splits before acting.`);
    } else {
      throw e;
    }
  }
  if (px.__stale) warnings.push('Yahoo is unreachable: showing cached prices.');
  if (px.__local) warnings.push('Using local price files (LTI_LOCAL_DIR), not live data. Last bar: ' + px.bars.date[px.bars.date.length - 1] + '.');
  if (px.bars.date.length < 260) warnings.push(`Only ${px.bars.date.length} daily bars: needs ~1 year of history for the 200-day / 252-day rules.`);

  const provisional = isProvisional(px);
  // Multi-source price cross-verification (Yahoo vs Stooq): never trust a single unofficial feed blindly
  let priceVerification = null;
  if (verify && !px.__local && px.__source !== 'stooq') {
    backupPx = await getStooqPrices(sym, { refresh });
    priceVerification = verifyPrices(px, backupPx, { provisional });
    if (priceVerification.status === 'MISMATCH') warnings.push(priceVerification.message);
  } else {
    priceVerification = verifyPrices(px, null, { provisional });
  }

  // market regime needs SPY. Second source: the S&P 500 index itself (^GSPC; same 200-day rule, no dividends), third: Stooq spy.us.
  // If all are missing the regime is UNKNOWN and the engine allows no new buys (it is never assumed ON).
  let spy = null;
  for (const b of sym === 'SPY' ? ['SPY'] : ['SPY', '^GSPC']) {
    try {
      const s = b === sym ? px : await getPrices(b, { refresh });
      if (s && s.bars && s.bars.date.length > 200) { spy = { date: s.bars.date, c: s.bars.c, v: s.bars.v, src: b }; break; }
    } catch { /* try the next source */ }
  }
  if (!spy) {
    const sb = await getStooqPrices('SPY', { refresh });
    if (sb && sb.bars && sb.bars.date.length > 200) {
      spy = { date: sb.bars.date, c: sb.bars.c, v: sb.bars.v, src: 'STOOQ:SPY' };
    }
  }
  if (!spy) warnings.push('No market data (SPY, ^GSPC and Stooq all unavailable): market regime unknown, so no new BUY signals until it is back.');
  else if (spy.src !== 'SPY') warnings.push(`SPY unavailable on Yahoo: market regime and SPY comparisons use ${spy.src} instead.`);

  let vix = null;
  try { const v = await getPrices('^VIX', { refresh }); vix = v.bars.c[v.bars.c.length - 1]; } catch { /* context only */ }

  let fund = null, fundNote = '', fundDiscrepancies = [];
  if (px.type === 'stock') {
    try {
      const f = await getFacts(sym, { refresh });
      if (!f) fundNote = 'No SEC filings found for this ticker (foreign or new listing): price rules decide.';
      else if (!f.gaap) fundNote = 'Company reports under IFRS (no US-GAAP data): price rules decide.';
      else {
        // second source for items the SEC filings lack + cross-verification of core items
        let Y = null; try { Y = await getYahooAnnual(sym, YAHOO_TYPES, { refresh }); } catch (e) { warnings.push('Yahoo statements unavailable (' + e.message + '): SEC data only, missing items stay n/a.'); }
        const table = fyTable(f.R, px.splits, Y);
        fund = dailyFundamentals(table, px.bars.date, px.bars.c);
        if (!table) fundNote = 'No annual fundamentals found: price rules decide.';
        else if (fund.detail && fund.detail.discrepancies && fund.detail.discrepancies.length) {
          fundDiscrepancies = fund.detail.discrepancies;
          const desc = fundDiscrepancies.map((d) => `${d.field} (${d.diffPct}% diff)`).join(', ');
          warnings.push(`SEC vs Yahoo fundamental mismatch for FY ${fund.fy.end}: ${desc}. SEC as-reported value is used; verify before acting.`);
        }
      }
    } catch (e) { fundNote = 'SEC fundamentals unavailable (' + e.message + '): price rules decide.'; }
  } else fundNote = `${px.yahooType} has no company fundamentals.`;
  if (fundNote) warnings.push(fundNote);
  if (px.type === 'fund' && /\b[234]X\b|ultra|inverse|leverage|\bbull\b|\bbear\b/i.test(px.name)) warnings.push('Leveraged / inverse ETF: it decays over time and reverse splits make old prices look huge (log scale is used). The rules are built for stocks, so treat signals here with extra caution.');

  const verification = { price: priceVerification, fundamentals: { status: fundDiscrepancies.length ? 'MISMATCH' : (fund && fund.detail ? 'OK' : 'UNVERIFIED'), discrepancies: fundDiscrepancies } };
  return { px, input: { bars: px.bars, spy, fund, type: px.type, vix, provisional, verification }, warnings, verification };
}

export async function analyze(symbol, params = {}, { refresh = false, maxBars = 3000 } = {}) {
  const { px, input, warnings, verification } = await loadInput(symbol, { refresh, verify: true });
  const res = runLTI(input, cleanParams(params));
  const n = res.n, from = Math.max(0, n - maxBars);
  const S = res.series;
  const b = px.bars;
  const bars = [];
  for (let i = from; i < n; i++) bars.push([b.date[i], r4(b.o[i]), r4(b.h[i]), r4(b.l[i]), r4(b.c[i]), b.v[i]]);
  const prevClose = n > 1 ? b.c[n - 2] : NaN;
  return {
    meta: {
      symbol: px.symbol, name: px.name, currency: px.currency, exchange: px.exchange, type: px.type, yahooType: px.yahooType,
      lastDate: b.date[n - 1], close: r4(b.c[n - 1]), change: r4(b.c[n - 1] / prevClose - 1), provisional: input.provisional, isIndexMode: res.isIdx,
      fetchedAt: px.fetchedAt,
    },
    bars,
    series: {
      sma50: arr(S.sma50, from), sma200: arr(S.sma200, from), stop: arr(S.stop, from), idxLevel: arr(S.idxLevel, from),
      rsi14: arr(S.rsi14, from), rsi2: arr(S.rsi2, from), score: arr(S.score, from), core: arr(S.core, from),
      wy: Array.from(S.wy.slice(from)), zone: Array.from(S.zone.slice(from)), state: Array.from(S.state.slice(from)), regime: Array.from(S.regime.slice(from)),
    },
    events: res.events.filter((e) => e.i >= from).map((e) => ({ date: e.date, pos: e.pos, kind: e.kind, text: e.text, tip: e.tip, color: e.color })),
    gaps: res.gaps.filter((g) => g.left >= from - 1).map((g) => ({ from: b.date[Math.max(g.left, from)], top: r4(g.top), bottom: r4(g.bottom), up: g.up })),
    sr: { resistance: res.sr.resistance.map(r4), support: res.sr.support.map(r4) }, last: res.last, state: res.state, now: res.now, table: res.table, fundamentals: res.fundamentals,
    metrics: res.metrics, verification,
    palette: PALETTE, params: res.params, defaults: DEFAULTS, warnings,
  };
}

/** Compact row for the watchlist scanner. */
export async function scanOne(symbol, params = {}, opts = {}) {
  try {
    const { px, input, verification } = await loadInput(symbol, { ...opts, verify: false });
    const res = runLTI(input, cleanParams(params));
    const b = px.bars, n = res.n;
    const lastEv = [...res.events].reverse().find((e) => ['BUY', 'HALF', 'ADD', 'SELL', 'SETUP', 'EARLY', 'FSPRING', 'FEP'].includes(e.kind));
    return {
      symbol: px.symbol, name: px.name, type: px.type, close: b.c[n - 1], change: b.c[n - 1] / b.c[n - 2] - 1, date: b.date[n - 1],
      key: res.now.key, tone: res.now.tone, wy: res.state.wy, wyName: res.state.wyName, score: res.fundamentals.score, core: res.fundamentals.coreScore,
      lowData: res.fundamentals.lowData, leader: res.fundamentals.leaderOk, regime: res.series.regime[n - 1], inPosition: res.state.code === 2,
      watch: res.now.watchText, stop: res.state.stop, lastSignal: lastEv ? { date: lastEv.date, kind: lastEv.kind, text: lastEv.text } : null,
      rsi14: res.last.rsi14, provisional: input.provisional,
      metrics: res.metrics, dataStatus: verification.price.status,
    };
  } catch (e) { return { symbol: normalizeSymbol(symbol), error: e.message }; }
}
