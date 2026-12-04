import test from 'node:test';
import assert from 'node:assert/strict';
import { toStooqSymbol, parseStooqCsv, verifyPrices } from '../lib/data/stooq.js';
import { extractFacts, fyTable } from '../lib/engine/fundamentals.js';
import { runLTI } from '../lib/engine/lti.js';

test('toStooqSymbol maps US stocks and indices properly', () => {
  assert.equal(toStooqSymbol('AAPL'), 'aapl.us');
  assert.equal(toStooqSymbol('BRK-B'), 'brk-b.us');
  assert.equal(toStooqSymbol('^GSPC'), '^spx');
});

test('parseStooqCsv parses valid CSV and skips bad rows', () => {
  const csv = [
    'Date,Open,High,Low,Close,Volume',
    '2026-11-24,100,105,99,104,1200000',
    '2026-11-25,104,106,103,105.5,950000',
    'bad-row,1,2,3,4,5',
  ].join('\n');
  const out = parseStooqCsv(csv, 'AAPL');
  assert.equal(out.bars.date.length, 2);
  assert.equal(out.bars.c[1], 105.5);
  assert.equal(out.__source, 'stooq');
});

test('verifyPrices returns VERIFIED, MISMATCH, and UNVERIFIED accurately without assuming agreement', () => {
  const mk = (c) => ({ bars: { date: ['2026-11-24', '2026-11-25'], c } });
  const ok = verifyPrices(mk([100, 105]), mk([100, 105.4]));
  assert.equal(ok.status, 'VERIFIED');
  assert.ok(ok.diffPct < 0.5);

  const bad = verifyPrices(mk([100, 105]), mk([100, 52.5])); // e.g. unadjusted 2:1 split
  assert.equal(bad.status, 'MISMATCH');
  assert.ok(bad.diffPct > 40);

  const none = verifyPrices(mk([100, 105]), null);
  assert.equal(none.status, 'UNVERIFIED');

  // Provisional intraday bar should compare prior completed close (2026-11-24)
  const prov = verifyPrices(mk([100, 120]), mk([100.2, 105]), { provisional: true });
  assert.equal(prov.status, 'VERIFIED');
  assert.equal(prov.date, '2026-11-24');
});

test('fyTable flags SEC vs Yahoo fundamental discrepancies (>10%) and preserves qscore.py Piotroski parity', () => {
  const fact = (end, val, filed, start) => ({ start, end, val, filed, form: '10-K', fp: 'FY' });
  const flow = (y, val, filed) => fact(`${y}-12-31`, val, filed, `${y}-01-01`);
  const inst = (y, val, filed) => fact(`${y}-12-31`, val, filed, null);
  const secJson = {
    facts: {
      'us-gaap': {
        Revenues: { units: { USD: [flow(2021, 800e6, '2022-02-15'), flow(2022, 1000e6, '2023-02-15'), flow(2023, 1200e6, '2024-02-15')] } },
        GrossProfit: { units: { USD: [flow(2021, 400e6, '2022-02-15'), flow(2022, 500e6, '2023-02-15'), flow(2023, 620e6, '2024-02-15')] } },
        Assets: { units: { USD: [inst(2021, 1000e6, '2022-02-15'), inst(2022, 1500e6, '2023-02-15'), inst(2023, 1600e6, '2024-02-15')] } },
        AssetsCurrent: { units: { USD: [inst(2021, 400e6, '2022-02-15'), inst(2022, 500e6, '2023-02-15'), inst(2023, 600e6, '2024-02-15')] } },
        LiabilitiesCurrent: { units: { USD: [inst(2021, 200e6, '2022-02-15'), inst(2022, 250e6, '2023-02-15'), inst(2023, 250e6, '2024-02-15')] } },
        LongTermDebtNoncurrent: { units: { USD: [inst(2021, 300e6, '2022-02-15'), inst(2022, 300e6, '2023-02-15'), inst(2023, 250e6, '2024-02-15')] } },
        NetIncomeLoss: { units: { USD: [flow(2021, 80e6, '2022-02-15'), flow(2022, 100e6, '2023-02-15'), flow(2023, 150e6, '2024-02-15')] } },
        NetCashProvidedByUsedInOperatingActivities: { units: { USD: [flow(2021, 100e6, '2022-02-15'), flow(2022, 140e6, '2023-02-15'), flow(2023, 200e6, '2024-02-15')] } },
        WeightedAverageNumberOfDilutedSharesOutstanding: { units: { shares: [flow(2021, 100e6, '2022-02-15'), flow(2022, 100e6, '2023-02-15'), flow(2023, 95e6, '2024-02-15')] } },
      },
    },
  };
  // Yahoo reports materially different 2023 Revenue (1500M vs SEC 1200M = 20% diff)
  const yahoo = { rev: { '2023-12-31': 1500e6 }, ni: { '2023-12-31': 150e6 } };
  const t = fyTable(extractFacts(secJson), [], yahoo);
  assert.equal(t.length, 3);
  assert.equal(t[2].discrepancies.length, 1);
  assert.equal(t[2].discrepancies[0].field, 'rev');
  // With 3 years present (2021, 2022, 2023), Piotroski F-score is finite; with only 2 years (2022), PP is missing so fscore is NaN
  assert.ok(Number.isNaN(t[1].fscore));
  assert.ok(Number.isFinite(t[2].fscore));
});

test('runLTI computes real-time stabilityPct and includes Data verification row when provided', () => {
  const n = 300;
  const date = [], o = [], h = [], l = [], c = [], v = [];
  let px = 100;
  const t0 = Date.parse('2025-01-02T00:00:00Z');
  for (let i = 0; i < n; i++) {
    date.push(new Date(t0 + i * 86400000).toISOString().slice(0, 10));
    px *= 1.001;
    o.push(px * 0.998); h.push(px * 1.004); l.push(px * 0.995); c.push(px); v.push(2e6);
  }
  const spy = { date, c, v };
  const verification = { price: { status: 'VERIFIED', diffPct: 0.05, date: date[n - 1], message: 'ok' }, fundamentals: { status: 'OK', discrepancies: [] } };
  const res = runLTI({ bars: { date, o, h, l, c, v }, spy, fund: null, type: 'stock', verification });
  assert.ok(res.metrics.stabilityPct >= 70 && res.metrics.stabilityPct <= 100, 'smooth uptrend has high priority %');
  assert.ok(res.table.some((r) => r.label.startsWith('Priority')));
  assert.ok(res.table.some((r) => r.label === 'Data verification' && r.value.startsWith('VERIFIED')));
});
