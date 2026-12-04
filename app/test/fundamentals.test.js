import test from 'node:test';
import assert from 'node:assert/strict';
import { extractFacts, fyTable, dailyFundamentals } from '../lib/engine/fundamentals.js';

// One company, two fiscal years, built as SEC "companyfacts" JSON.
const fact = (end, val, filed, { start, form = '10-K' } = {}) => ({ start, end, val, filed, form, fp: 'FY' });
const flow = (y, val, filed) => fact(`${y}-12-31`, val, filed, { start: `${y}-01-01` });
const inst = (y, val, filed) => fact(`${y}-12-31`, val, filed);
const facts = {
  facts: { 'us-gaap': {
    Revenues: { units: { USD: [flow(2022, 1000, '2023-02-15'), flow(2023, 1200, '2024-02-15'), fact('2023-09-30', 999, '2023-11-01', { start: '2023-07-01', form: '10-Q' })] } },
    GrossProfit: { units: { USD: [flow(2022, 500, '2023-02-15'), flow(2023, 620, '2024-02-15')] } },
    Assets: { units: { USD: [inst(2022, 1500, '2023-02-15'), inst(2023, 1600, '2024-02-15')] } },
    NetIncomeLoss: { units: { USD: [flow(2022, 100, '2023-02-15'), flow(2023, 150, '2024-02-15')] } },
    NetCashProvidedByUsedInOperatingActivities: { units: { USD: [flow(2022, 140, '2023-02-15'), flow(2023, 200, '2024-02-15')] } },
    PaymentsToAcquirePropertyPlantAndEquipment: { units: { USD: [flow(2022, 40, '2023-02-15'), flow(2023, 50, '2024-02-15')] } },
    WeightedAverageNumberOfDilutedSharesOutstanding: { units: { shares: [flow(2022, 100, '2023-02-15'), flow(2023, 95, '2024-02-15')] } },
    EarningsPerShareDiluted: { units: { 'USD/shares': [flow(2022, 1.0, '2023-02-15'), flow(2023, 1.58, '2024-02-15')] } },
  } },
};

test('extractFacts keeps annual forms only', () => {
  const R = extractFacts(facts);
  assert.equal(R.Revenues.length, 2, '10-Q row is dropped');
});

test('fyTable derives FCF, gross profit and the previous-year links', () => {
  const t = fyTable(extractFacts(facts));
  assert.equal(t.length, 2);
  const y = t[1];
  assert.equal(y.fcf, 150); assert.equal(y.gp, 620); assert.equal(y.revP, 1000); assert.equal(y.shP, 100); assert.equal(y.taP, 1500);
});

test('dailyFundamentals is point-in-time: a filing is usable only from the day AFTER it was filed', () => {
  const t = fyTable(extractFacts(facts));
  const dates = ['2024-02-14', '2024-02-15', '2024-02-16'], close = [20, 20, 20];
  const f = dailyFundamentals(t, dates, close);
  // 14th & 15th still see FY2022 (no previous year -> fewer points), the 16th sees FY2023
  assert.ok(f.fundMax[2] > f.fundMax[1], 'FY2023 adds checks that need a prior year (share change, asset growth, revenue growth)');
  assert.equal(f.fundMax[0], f.fundMax[1]);
});

test('score points follow the rules (FY2023)', () => {
  const t = fyTable(extractFacts(facts));
  const f = dailyFundamentals(t, ['2024-03-01'], [20]);
  const d = f.detail;
  // gross profit / assets = 620/1600 = 38.75% -> 2 pts ; FCF>0 and CFO>NI -> 2/2 ; shares 95/100 -> shrank 5% -> 2 pts ;
  // asset growth 6.7% < 20% -> 1 ; earnings yield 1.58/20 = 7.9% -> 1 ; FCF yield 150/(95*20)=7.9% -> 1 ; revenue growth 20% -> 1
  assert.deepEqual(d.p.slice(0, 5), [2, 2, 2, 1, 2]);
  assert.equal(d.p[6], 1);
  assert.ok(Math.abs(d.revG - 0.2) < 1e-9);
});

test('no data -> zero points available (the indicator then falls back to price rules)', () => {
  const f = dailyFundamentals(null, ['2024-01-01'], [10]);
  assert.equal(f.fundMax[0], 0);
});

test('split fix: share counts and EPS are rebased to today', () => {
  const t = fyTable(extractFacts(facts), [{ date: '2024-06-01', ratio: 2 }]);
  assert.equal(t[1].sh, 190); assert.ok(Math.abs(t[1].eps - 0.79) < 1e-9);
});
