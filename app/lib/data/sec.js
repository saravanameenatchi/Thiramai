// SEC EDGAR XBRL "companyfacts" (public domain, free). Needs a descriptive User-Agent: set SEC_USER_AGENT to
// "YourApp you@example.com" (SEC fair-access policy asks for a contact). The default is a placeholder that works but
// please set your own for regular use.
import { cached } from './cache.js';
import { extractFacts } from '../engine/fundamentals.js';

const UA = process.env.SEC_USER_AGENT || 'lti-local-chart/1.0 contact@example.com';
const DAY = 86400000;
let lastCall = 0;

export async function secFetch(url, { text = false } = {}) {
  const wait = Math.max(0, lastCall + 150 - Date.now()); // stay well under SEC's 10 requests / second
  lastCall = Date.now() + wait;
  if (wait) await new Promise((r) => setTimeout(r, wait));
  let err;
  for (let a = 0; a < 3; a++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': UA, Accept: text ? '*/*' : 'application/json' }, signal: AbortSignal.timeout(30000) });
      if (r.ok) return text ? await r.text() : await r.json();
      if (r.status === 404) throw Object.assign(new Error('not found'), { notFound: true });
      err = new Error(`SEC HTTP ${r.status}`);
    } catch (e) { if (e.notFound) throw e; err = e; }
    await new Promise((res) => setTimeout(res, 1000 * (a + 1)));
  }
  throw err;
}

async function tickerMap(refresh) {
  return cached('sec', 'company_tickers', 30 * DAY, async () => {
    const j = await secFetch('https://www.sec.gov/files/company_tickers.json');
    const m = {};
    for (const v of Object.values(j)) m[String(v.ticker).toUpperCase()] = v.cik_str;
    return m;
  }, { refresh });
}

export async function cikFor(symbol) {
  const sym = symbol.toUpperCase();
  const map = await tickerMap(false);
  return map[sym] || map[sym.replace('-', '.')] || map[sym.replace('.', '-')] || null;
}

/** -> { R, cik, gaap }: annual facts for the quality score (R), or null when the company is not an SEC filer. */
export async function getFacts(symbol, { refresh = false } = {}) {
  const cik = await cikFor(symbol);
  if (!cik) return null;
  return cached('sec', 'facts3_' + cik, 3 * DAY, async () => {
    const j = await secFetch(`https://data.sec.gov/api/xbrl/companyfacts/CIK${String(cik).padStart(10, '0')}.json`);
    return { cik, R: extractFacts(j), gaap: !!(j.facts && j.facts['us-gaap']) };
  }, { refresh });
}
