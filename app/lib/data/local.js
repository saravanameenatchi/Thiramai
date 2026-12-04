// Local price files, used when Yahoo cannot be reached (offline, throttled) or for symbols Yahoo does not have.
// Set LTI_LOCAL_DIR to a folder holding either
//   SYMBOL.json  - a saved Yahoo chart API response (what tools/backtest/fetch.sh downloads), or
//   SYMBOL.csv   - header "date,open,high,low,close,volume" (daily, oldest first; split-adjusted prices)
import fs from 'node:fs';
import path from 'node:path';

const ymd = (s) => new Date(s * 1000).toISOString().slice(0, 10);

export function getLocalPrices(sym) {
  const dir = process.env.LTI_LOCAL_DIR;
  if (!dir) return null;
  const jf = path.join(dir, sym + '.json'), cf = path.join(dir, sym + '.csv');
  const bars = { date: [], o: [], h: [], l: [], c: [], v: [], adj: [] };
  let meta = {}, splits = [];
  if (fs.existsSync(jf)) {
    const res = JSON.parse(fs.readFileSync(jf, 'utf8')).chart.result[0];
    meta = res.meta || {};
    const q = res.indicators.quote[0], adj = res.indicators.adjclose && res.indicators.adjclose[0].adjclose;
    (res.timestamp || []).forEach((t, i) => {
      if ([q.open[i], q.high[i], q.low[i], q.close[i]].some((x) => x == null)) return;
      const d = ymd(t);
      if (bars.date.at(-1) === d) for (const k of Object.keys(bars)) bars[k].pop();
      bars.date.push(d); bars.o.push(q.open[i]); bars.h.push(q.high[i]); bars.l.push(q.low[i]); bars.c.push(q.close[i]);
      bars.v.push(q.volume[i] || 0); bars.adj.push(adj && adj[i] != null ? adj[i] : q.close[i]);
    });
    splits = Object.values((res.events && res.events.splits) || {}).filter((s) => s.denominator > 0).map((s) => ({ date: ymd(s.date), ratio: s.numerator / s.denominator }));
  } else if (fs.existsSync(cf)) {
    const lines = fs.readFileSync(cf, 'utf8').trim().split(/\r?\n/).slice(1);
    for (const ln of lines) {
      const [d, o, h, l, c, v] = ln.split(',');
      if (!/^\d{4}-\d{2}-\d{2}/.test(d) || [o, h, l, c].some((x) => !Number.isFinite(+x))) continue;
      bars.date.push(d.slice(0, 10)); bars.o.push(+o); bars.h.push(+h); bars.l.push(+l); bars.c.push(+c); bars.v.push(+v || 0); bars.adj.push(+c);
    }
  } else return null;
  if (!bars.date.length) return null;
  const t = String(meta.instrumentType || 'EQUITY').toUpperCase();
  return {
    symbol: sym, name: meta.longName || meta.shortName || sym + ' (local file)', currency: meta.currency || 'USD', exchange: meta.fullExchangeName || 'local',
    tz: meta.exchangeTimezoneName || 'America/New_York', type: t === 'ETF' || t === 'MUTUALFUND' ? 'fund' : t === 'INDEX' ? 'index' : 'stock', yahooType: t,
    regularMarketTime: null, bars, splits, fetchedAt: Date.now(),
  };
}
