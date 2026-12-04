// Yahoo Finance public chart API (no key). Unofficial: it can change or rate-limit without notice.
import { cached } from './cache.js';
import { getLocalPrices } from './local.js';

// Same header the repo's tools/backtest/fetch.sh uses. Override with YAHOO_USER_AGENT if you prefer.
const UA = process.env.YAHOO_USER_AGENT || 'Mozilla/5.0';
const HOSTS = ['query1.finance.yahoo.com', 'query2.finance.yahoo.com'];
const PRICE_TTL = 15 * 60 * 1000;

/** BRK.B -> BRK-B (Yahoo's spelling for share classes). */
export function normalizeSymbol(s) {
  s = String(s || '').trim().toUpperCase();
  return /^[A-Z]{1,5}\.[A-Z]$/.test(s) ? s.replace('.', '-') : s;
}

// Yahoo throttles bursts per IP (HTTP 429). Space requests out and back off, honouring Retry-After.
let nextSlot = 0;
async function gate() {
  const now = Date.now();
  const at = Math.max(now, nextSlot);
  nextSlot = at + 350;
  if (at > now) await new Promise((r) => setTimeout(r, at - now));
}

async function getJson(path) {
  let lastErr;
  for (let attempt = 0; attempt < 5; attempt++) {
    const host = HOSTS[attempt % HOSTS.length];
    await gate();
    try {
      const r = await fetch(`https://${host}${path}`, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(20000) });
      if (r.status === 404) throw Object.assign(new Error('Symbol not found'), { notFound: true });
      if (r.ok) return await r.json();
      lastErr = new Error(r.status === 429 ? 'Yahoo is rate-limiting this IP (HTTP 429). Wait a minute and retry.' : `Yahoo HTTP ${r.status}`);
      if (r.status === 429) {
        const ra = Number(r.headers.get('retry-after'));
        await new Promise((res) => setTimeout(res, Math.min(Number.isFinite(ra) && ra > 0 ? ra * 1000 : 4000 * (attempt + 1), 20000)));
        continue;
      }
    } catch (e) {
      if (e.notFound) throw e;
      lastErr = e;
    }
    await new Promise((res) => setTimeout(res, 800 * (attempt + 1)));
  }
  throw lastErr;
}

/** Annual income statement / balance sheet / cash flow items from Yahoo (second source for missing SEC items).
 *  types: { field: YahooType } -> { field: { 'YYYY-MM-DD' (fiscal year end): value } }. Cached 3 days. */
export async function getYahooAnnual(symbol, types, { refresh = false } = {}) {
  const sym = normalizeSymbol(symbol);
  return cached('yfund', sym, 3 * 86400000, async () => {
    const q = Object.values(types).map((t) => 'annual' + t).join(',');
    const now = Math.floor(Date.now() / 1000);
    const j = await getJson(`/ws/fundamentals-timeseries/v1/finance/timeseries/${encodeURIComponent(sym)}?type=${q}&period1=946684800&period2=${now}`);
    const byType = {};
    for (const x of (j.timeseries && j.timeseries.result) || []) {
      const t = x.meta && x.meta.type && x.meta.type[0]; if (!t) continue;
      const m = {}; for (const v of x[t] || []) if (v && v.asOfDate && v.reportedValue && Number.isFinite(v.reportedValue.raw)) m[v.asOfDate] = v.reportedValue.raw;
      byType[t.replace(/^annual/, '')] = m;
    }
    const out = {}; for (const [f, t] of Object.entries(types)) if (byType[t] && Object.keys(byType[t]).length) out[f] = byType[t];
    return out;
  }, { refresh });
}

const ymdIn = (tsSec, tz) => new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(tsSec * 1000));

/** Daily bars (split-adjusted, not dividend-adjusted: the same prices a default TradingView chart shows). */
export async function getPrices(symbol, { refresh = false } = {}) {
  const sym = normalizeSymbol(symbol);
  if (process.env.LTI_OFFLINE === '1') { // never touch the network
    const local = getLocalPrices(sym);
    if (!local) throw Object.assign(new Error(`Offline mode: no local file for ${sym} in LTI_LOCAL_DIR`), { notFound: true });
    local.__local = true; return local;
  }
  try {
    return await fetchPrices(sym, refresh);
  } catch (e) {
    // Offline / throttled: fall back to files in LTI_LOCAL_DIR (Yahoo-format JSON or CSV), if any
    const local = getLocalPrices(sym);
    if (local) { local.__local = true; return local; }
    throw e;
  }
}

async function fetchPrices(sym, refresh) {
  return cached('prices', sym, PRICE_TTL, async () => {
    const j = await getJson(`/v8/finance/chart/${encodeURIComponent(sym)}?range=20y&interval=1d&events=div%7Csplit&includeAdjustedClose=true`);
    const res = j && j.chart && j.chart.result && j.chart.result[0];
    if (!res) throw Object.assign(new Error((j && j.chart && j.chart.error && j.chart.error.description) || 'No data'), { notFound: true });
    const m = res.meta || {};
    // range=max silently returns 3-month bars: never accept anything but daily data
    if (m.dataGranularity && m.dataGranularity !== '1d') throw new Error(`Yahoo returned ${m.dataGranularity} bars instead of daily`);
    const tz = m.exchangeTimezoneName || 'America/New_York';
    const q = res.indicators.quote[0];
    const adj = res.indicators.adjclose && res.indicators.adjclose[0] && res.indicators.adjclose[0].adjclose;
    const bars = { date: [], o: [], h: [], l: [], c: [], v: [], adj: [] };
    (res.timestamp || []).forEach((t, i) => {
      if (q.close[i] == null || q.open[i] == null || q.high[i] == null || q.low[i] == null) return;
      const d = ymdIn(t, tz);
      if (bars.date.length && bars.date[bars.date.length - 1] === d) { // duplicate day: keep the later one
        for (const k of Object.keys(bars)) bars[k].pop();
      }
      bars.date.push(d); bars.o.push(q.open[i]); bars.h.push(q.high[i]); bars.l.push(q.low[i]); bars.c.push(q.close[i]);
      bars.v.push(q.volume[i] == null ? 0 : q.volume[i]); bars.adj.push(adj && adj[i] != null ? adj[i] : q.close[i]);
    });
    const splits = Object.values((res.events && res.events.splits) || {})
      .filter((s) => s.denominator > 0)
      .map((s) => ({ date: new Date(s.date * 1000).toISOString().slice(0, 10), ratio: s.numerator / s.denominator }));
    const t = String(m.instrumentType || 'EQUITY').toUpperCase();
    return {
      symbol: m.symbol || sym, name: m.longName || m.shortName || sym, currency: m.currency || 'USD',
      exchange: m.fullExchangeName || m.exchangeName || '', tz,
      type: t === 'ETF' || t === 'MUTUALFUND' ? 'fund' : t === 'INDEX' ? 'index' : 'stock', yahooType: t,
      regularMarketTime: m.regularMarketTime || null, bars, splits, fetchedAt: Date.now(),
    };
  }, { refresh });
}

/** Is the last bar still forming? (its date is today in the exchange timezone and the session has not closed) */
export function isProvisional(p) {
  const last = p.bars.date[p.bars.date.length - 1];
  if (!last) return false;
  const now = Date.now() / 1000;
  const today = ymdIn(now, p.tz);
  if (last !== today) return false;
  const hm = new Intl.DateTimeFormat('en-GB', { timeZone: p.tz, hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date());
  const [h, m] = hm.split(':').map(Number);
  const dayOfWeek = new Date(today + 'T00:00:00Z').getUTCDay();
  return dayOfWeek >= 1 && dayOfWeek <= 5 && h * 60 + m < 16 * 60 + 5;
}

export async function searchSymbols(q) {
  const j = await getJson(`/v1/finance/search?q=${encodeURIComponent(q)}&quotesCount=8&newsCount=0&listsCount=0`);
  return (j.quotes || []).filter((x) => x.symbol && x.quoteType !== 'OPTION').map((x) => ({
    symbol: x.symbol, name: x.shortname || x.longname || '', exchange: x.exchDisp || x.exchange || '', type: x.quoteType || '',
  }));
}
