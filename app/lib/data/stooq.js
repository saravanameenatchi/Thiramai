// Independent backup daily price provider (Stooq free CSV, no API key) + multi-source price verification.
// Purpose: never trust a single unofficial price feed (Yahoo) blindly when real money is involved.
//   1. Cross-verify Yahoo's latest completed daily close against Stooq (flag > 1.5% discrepancies).
//   2. Act as an automatic backup price source if Yahoo fails or rate-limits (HTTP 429).
import { cached } from './cache.js';

const TTL = 30 * 60 * 1000;
let nextSlot = 0;

async function gate() {
  const now = Date.now();
  const at = Math.max(now, nextSlot);
  nextSlot = at + 400;
  if (at > now) await new Promise((r) => setTimeout(r, at - now));
}

/** Map a Yahoo-style ticker to Stooq's symbol format (e.g. AAPL -> aapl.us, BRK-B -> brk-b.us, ^GSPC -> ^spx). */
export function toStooqSymbol(symbol) {
  const s = String(symbol || '').trim().toUpperCase();
  if (s === '^GSPC') return '^spx';
  if (s === '^VIX') return '^vix';
  if (s.startsWith('^')) return s.toLowerCase();
  if (/^[A-Z0-9.\-]+$/.test(s) && !s.includes('.')) return s.toLowerCase() + '.us';
  return s.toLowerCase();
}

/** Parse Stooq daily CSV (`Date,Open,High,Low,Close,Volume`) into the same bars structure as yahoo.js. */
export function parseStooqCsv(csvText, symbol) {
  const lines = String(csvText || '').trim().split(/\r?\n/);
  if (lines.length < 2 || !/^Date,Open,High,Low,Close/i.test(lines[0])) return null;
  const bars = { date: [], o: [], h: [], l: [], c: [], v: [], adj: [] };
  for (let i = 1; i < lines.length; i++) {
    const parts = lines[i].split(',');
    if (parts.length < 5) continue;
    const d = parts[0].trim();
    const o = Number(parts[1]), h = Number(parts[2]), l = Number(parts[3]), c = Number(parts[4]);
    const v = parts.length >= 6 && parts[5].trim() !== '' ? Number(parts[5]) : 0;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d)) continue;
    if (!Number.isFinite(o) || !Number.isFinite(h) || !Number.isFinite(l) || !Number.isFinite(c) || c <= 0 || o <= 0) continue;
    if (bars.date.length && bars.date[bars.date.length - 1] === d) {
      for (const k of Object.keys(bars)) bars[k].pop();
    }
    bars.date.push(d); bars.o.push(o); bars.h.push(h); bars.l.push(l); bars.c.push(c);
    bars.v.push(Number.isFinite(v) && v >= 0 ? v : 0); bars.adj.push(c);
  }
  if (!bars.date.length) return null;
  return {
    symbol: String(symbol || '').toUpperCase(),
    name: String(symbol || '').toUpperCase(),
    currency: 'USD',
    exchange: 'US',
    tz: 'America/New_York',
    type: String(symbol || '').startsWith('^') ? 'index' : 'stock',
    yahooType: 'STOOQ_BACKUP',
    regularMarketTime: null,
    bars,
    splits: [],
    fetchedAt: Date.now(),
    __source: 'stooq',
  };
}

/** Fetch daily bars from Stooq (returns null when unavailable or offline). */
export async function getStooqPrices(symbol, { refresh = false } = {}) {
  if (process.env.LTI_OFFLINE === '1' || process.env.LTI_NO_BACKUP === '1') return null;
  const stooqSym = toStooqSymbol(symbol);
  try {
    return await cached('stooq', stooqSym, TTL, async () => {
      await gate();
      const url = `https://stooq.com/q/d/l/?s=${encodeURIComponent(stooqSym)}&i=d`;
      const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(12000) });
      if (!r.ok) throw new Error(`Stooq HTTP ${r.status}`);
      const txt = await r.text();
      const parsed = parseStooqCsv(txt, symbol);
      if (!parsed) throw new Error('Stooq returned no usable daily bars');
      return parsed;
    }, { refresh });
  } catch {
    return null;
  }
}

/**
 * Cross-verify primary bars against backup bars on the latest common completed trading day.
 * Never assumes agreement when backup is missing; flags MISMATCH if close differs by > maxDiffPct.
 */
export function verifyPrices(primary, backup, { provisional = false, maxDiffPct = 1.5 } = {}) {
  const pSrc = primary && primary.__local ? 'local' : (primary && primary.__source) || 'yahoo';
  if (!primary || !primary.bars || !primary.bars.date.length) {
    return { status: 'UNVERIFIED', primarySource: pSrc, backupSource: null, date: null, primaryClose: null, backupClose: null, diffPct: null, message: 'No primary price bars.' };
  }
  if (!backup || !backup.bars || !backup.bars.date.length) {
    return { status: 'UNVERIFIED', primarySource: pSrc, backupSource: null, date: null, primaryClose: null, backupClose: null, diffPct: null, message: `Single source only (${pSrc}): backup verification unavailable.` };
  }

  const pb = primary.bars, bb = backup.bars;
  const bMap = new Map();
  for (let i = Math.max(0, bb.date.length - 30); i < bb.date.length; i++) bMap.set(bb.date[i], bb.c[i]);

  // Skip today's unfinished bar when checking completed closes
  const startIdx = provisional && pb.date.length >= 2 ? pb.date.length - 2 : pb.date.length - 1;
  for (let i = startIdx; i >= Math.max(0, startIdx - 10); i--) {
    const d = pb.date[i];
    if (!bMap.has(d)) continue;
    const pC = pb.c[i], bC = bMap.get(d);
    if (!(pC > 0) || !(bC > 0)) continue;
    const diffPct = Math.abs(pC - bC) / pC * 100;
    const status = diffPct <= maxDiffPct ? 'VERIFIED' : 'MISMATCH';
    const message = status === 'VERIFIED'
      ? `Verified on ${d}: ${pSrc} (${pC.toFixed(2)}) vs Stooq (${bC.toFixed(2)}), diff ${diffPct.toFixed(2)}%.`
      : `DATA MISMATCH on ${d}: ${pSrc} close ${pC.toFixed(2)} vs Stooq ${bC.toFixed(2)} (${diffPct.toFixed(2)}% apart > ${maxDiffPct}%). Check for an unadjusted split or bad quote before acting.`;
    return {
      status, primarySource: pSrc, backupSource: 'stooq', date: d,
      primaryClose: Number(pC.toFixed(4)), backupClose: Number(bC.toFixed(4)), diffPct: Number(diffPct.toFixed(3)),
      message,
    };
  }
  return { status: 'UNVERIFIED', primarySource: pSrc, backupSource: 'stooq', date: null, primaryClose: null, backupClose: null, diffPct: null, message: 'No overlapping recent trading date found between Yahoo and Stooq.' };
}
