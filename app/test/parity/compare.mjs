// Compare the JS engine with the repo's Python replica on the same cached price files.
// Usage: node compare.mjs <work_dir> <oracle.json> [TICKER ...]     (see dump_oracle.py)
import fs from 'node:fs';
import path from 'node:path';
import { fyTable, dailyFundamentals } from '../../lib/engine/fundamentals.js';
import { runLTI } from '../../lib/engine/lti.js';

const [work, oraclePath, ...only] = process.argv.slice(2);
const oracle = JSON.parse(fs.readFileSync(oraclePath, 'utf8'));
const ymd = (s) => new Date(s * 1000).toISOString().slice(0, 10);

// LTI_ADJ=0 -> raw (split-adjusted only) prices, which is what TradingView and this app use; default = dividend-adjusted like sysim.py
function loadYahoo(file, adjust = process.env.LTI_ADJ !== '0') {
  const r = JSON.parse(fs.readFileSync(file, 'utf8')).chart.result[0];
  const q = r.indicators.quote[0], adj = r.indicators.adjclose && r.indicators.adjclose[0].adjclose;
  const rows = [];
  r.timestamp.forEach((t, i) => {
    const row = { date: ymd(t), o: q.open[i], h: q.high[i], l: q.low[i], c: q.close[i], v: q.volume[i], adj: adj ? adj[i] : null };
    if ([row.o, row.h, row.l, row.c, row.v].some((x) => x == null) || (adjust && adj && row.adj == null)) return;
    if (!(row.c > 0) || row.v < 0) return;
    if (rows.length && rows[rows.length - 1].date === row.date) rows.pop();
    rows.push(row);
  });
  const bars = { date: [], o: [], h: [], l: [], c: [], v: [], raw: [] };
  for (const r2 of rows) {
    const f = adjust && r2.adj ? r2.adj / r2.c : 1;
    bars.date.push(r2.date); bars.o.push(r2.o * f); bars.h.push(r2.h * f); bars.l.push(r2.l * f); bars.c.push(r2.c * f); bars.v.push(r2.v); bars.raw.push(r2.c);
  }
  return bars;
}
const find = (t) => [`data/${t}.json`, ...['sectors', 'r3', 'r4'].flatMap((d) => (fs.existsSync(path.join(work, d)) ? fs.readdirSync(path.join(work, d)).map((s) => `${d}/${s}/${t}.json`) : []))]
  .map((p) => path.join(work, p)).find((p) => fs.existsSync(p));

const spyB = loadYahoo(path.join(work, 'data/SPY.json'));
const spy = { date: spyB.date, c: spyB.c, v: spyB.v };
let totEv = 0, totMatch = 0, bad = 0;

for (const t of only.length ? only : Object.keys(oracle)) {
  const o = oracle[t]; if (!o) continue;
  const b = loadYahoo(find(t));
  const sf = path.join(work, 'splits', t + '.json');
  const splits = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')).filter((x) => x.denominator > 0).map((x) => ({ date: ymd(x.date), ratio: x.numerator / x.denominator })) : [];
  const table = Object.keys(o.R).length ? fyTable(o.R, splits) : null;
  const fund = dailyFundamentals(table, b.date, b.raw);
  const res = runLTI({ bars: b, spy, fund, type: 'stock' });

  // 1) quality score arrays
  let sMis = 0, cMis = 0, sN = 0, sMax = 0;
  const same = b.date.length === o.dates.length && b.date.every((d, i) => d === o.dates[i]);
  if (same) {
    for (let i = 260; i < b.date.length; i++) {
      // Python score_arrays has no Pine-style NaN handling for score; compare where both defined
      const js = res.series.score[i], py = o.score[i], jc = res.series.core[i], pc = o.core[i];
      if (py != null && !Number.isNaN(js)) { sN++; const d = Math.abs(js - py); sMax = Math.max(sMax, d); if (d > 1e-6) sMis++; } else if ((py == null) !== Number.isNaN(js)) sMis++;
      if ((pc == null) !== Number.isNaN(jc) || (pc != null && Math.abs(jc - pc) > 1e-6)) cMis++;
    }
  }
  // 2) BUY / SELL sequence (the replica logs a starter as BUY; it does not log ADDs or SETUPs)
  const jsEv = res.events.filter((e) => e.i >= 260 && ['BUY', 'HALF', 'SELL'].includes(e.kind)).map((e) => [e.date, e.kind === 'SELL' ? 'SELL' : 'BUY']);
  const pyEv = o.events.filter((e) => e[1] === 'SELL' || e[1] === 'BUY').map((e) => [e[0], e[1]]);
  let k = 0; while (k < jsEv.length && k < pyEv.length && jsEv[k][0] === pyEv[k][0] && jsEv[k][1] === pyEv[k][1]) k++;
  const firstDiff = k < Math.max(jsEv.length, pyEv.length) ? `first diff #${k}: JS ${JSON.stringify(jsEv[k])} vs PY ${JSON.stringify(pyEv[k])}` : 'identical';
  const pySet = new Set(pyEv.map((e) => e.join(' ')));
  const match = jsEv.filter((e) => pySet.has(e.join(' '))).length;
  totEv += pyEv.length; totMatch += match; if (k < Math.max(jsEv.length, pyEv.length)) bad++;
  console.log(`${t.padEnd(6)} dates ${same ? 'same' : 'DIFFER ' + b.date.length + '/' + o.dates.length}  score: ${sMis} mismatches/${sN} (max |d| ${sMax.toExponential(1)}) core ${cMis} mism | events JS ${jsEv.length} PY ${pyEv.length} matching ${match} | ${firstDiff}`);
}
console.log(`\nreplica events matched by JS: ${totMatch}/${totEv}; tickers with any difference: ${bad}`);
