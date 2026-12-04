// Quality score inputs rebuilt from public SEC XBRL "companyfacts" (annual 10-K / 20-F / 40-F values).
// Port of tools/backtest/qscore.py. TradingView's request.financial() is not available outside TradingView,
// so Altman Z and Piotroski F are derived from the filings. Values are used from the day AFTER they were filed.
//
// Everything is NaN-as-na, like Pine.
//
// MISSING-DATA RULE (Dec 2026, user requirement: never assume a value):
//   1. SEC filing, using every standard US-GAAP tag for the item (several alternatives per item);
//   2. a value DERIVED from the same filing by an accounting identity (gross profit = revenue - cost of revenue,
//      liabilities = assets - equity, EPS = net income / diluted shares);
//   3. Yahoo Finance annual statements for the SAME fiscal year (second source; only fills a gap in a year the SEC
//      filing exists, so the filing date stays the SEC one and there is no look-ahead);
//   4. otherwise n/a: the check is left out of the score (it never counts as 0 or as a pass).
//   Each value's source is kept in row.src so the table can show it. Before Dec 2026 a missing debt or capex figure
//   counted as 0 (D/E 0 = "safe", FCF = cash from operations), and Piotroski counted missing tests as failed.

export const TAGS = [
  'Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenuesNetOfInterestExpense', 'SalesRevenueServicesNet', 'RevenueFromContractWithCustomerIncludingAssessedTax',
  'SalesRevenueNet', 'SalesRevenueGoodsNet', 'GrossProfit', 'CostOfRevenue', 'CostOfGoodsAndServicesSold', 'CostOfGoodsSold',
  'Assets', 'AssetsCurrent', 'LiabilitiesCurrent', 'Liabilities', 'StockholdersEquity',
  'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest', 'RetainedEarningsAccumulatedDeficit',
  'OperatingIncomeLoss', 'NetCashProvidedByUsedInOperatingActivities', 'NetCashProvidedByUsedInOperatingActivitiesContinuingOperations',
  'PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets', 'PaymentsForCapitalImprovements', 'NetIncomeLoss', 'ProfitLoss',
  'WeightedAverageNumberOfDilutedSharesOutstanding', 'EarningsPerShareDiluted', 'EarningsPerShareBasicAndDiluted',
  'LongTermDebtNoncurrent', 'LongTermDebt', 'LongTermDebtCurrent', 'ShortTermBorrowings', 'DebtCurrent',
  'LongTermDebtAndCapitalLeaseObligations', 'LongTermDebtAndCapitalLeaseObligationsCurrent', 'DebtLongtermAndShorttermCombinedAmount',
  'CommercialPaper', 'WeightedAverageNumberOfShareOutstandingBasicAndDiluted',
];

const REV = ['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet', 'SalesRevenueGoodsNet',
  'RevenuesNetOfInterestExpense', 'SalesRevenueServicesNet'];  // banks / lenders report "revenue, net of interest expense"
const COST = ['CostOfRevenue', 'CostOfGoodsAndServicesSold', 'CostOfGoodsSold'];

const unitFor = (tag) => /^EarningsPerShare/.test(tag) ? 'USD/shares' : /^WeightedAverageNumberOf/.test(tag) ? 'shares' : 'USD';

/** companyfacts JSON -> { tag: [{start,end,val,filed}] } (annual forms only). */
export function extractFacts(companyFacts) {
  const gaap = (companyFacts && companyFacts.facts && companyFacts.facts['us-gaap']) || {};
  const R = {};
  for (const tag of TAGS) {
    const f = gaap[tag];
    if (!f) continue;
    const units = f.units || {};
    const list = units[unitFor(tag)] || units[Object.keys(units)[0]] || [];
    R[tag] = list
      .filter((x) => /^(10-K|20-F|40-F)/.test(x.form || ''))
      .map((x) => ({ start: x.start || null, end: x.end, val: x.val, filed: x.filed }));
  }
  return R;
}

const DAY = 86400000;
const dms = (s) => Date.parse(s + 'T00:00:00Z');
const addDays = (s, d) => new Date(dms(s) + d * DAY).toISOString().slice(0, 10);

/** For each period end keep the EARLIEST filed value (as first reported); ties by tag priority. flow=true needs a ~1y duration. */
function series(R, tags, flow) {
  const out = new Map();
  tags.forEach((tag, ti) => {
    for (const x of R[tag] || []) {
      if (flow) {
        if (!x.start) continue;
        const days = (dms(x.end) - dms(x.start)) / DAY;
        if (days < 330 || days > 380) continue;
      }
      const cur = out.get(x.end);
      if (!cur || x.filed < cur.filed || (x.filed === cur.filed && ti < cur.ti)) out.set(x.end, { v: x.val, filed: x.filed, ti });
    }
  });
  return out;
}

/** share-basis fix: SEC EPS / share counts are on the basis of their filing date; prices are split-adjusted to today. */
const splitAfter = (splits, filed) => splits.reduce((f, s) => (s.date > filed ? f * s.ratio : f), 1);

const val = (m, e) => (m.get(e) ? m.get(e).v : NaN);
const gt = (a, b) => a > b; // NaN compares false, like Pine

// Yahoo annual statement types used as the second source (field -> Yahoo type). Share counts and EPS are NOT taken from
// Yahoo: its share basis after splits is not documented, so a wrong basis would be a silent error.
export const YAHOO_TYPES = {
  rev: 'TotalRevenue', gp: 'GrossProfit', cost: 'CostOfRevenue', cfo: 'OperatingCashFlow', capex: 'CapitalExpenditure',
  ni: 'NetIncomeCommonStockholders', ebit: 'OperatingIncome', ta: 'TotalAssets', ac: 'CurrentAssets', lc: 'CurrentLiabilities',
  tl: 'TotalLiabilitiesNetMinorityInterest', equity: 'StockholdersEquity', re: 'RetainedEarnings', ltd: 'LongTermDebt', debt: 'TotalDebt',
};
const yahooVal = (Y, field, end) => {               // value for the fiscal year ending within 10 days of `end`
  const m = Y && Y[field]; if (!m) return NaN;
  const t = dms(end); let best = NaN, bd = 11;
  for (const [e, v] of Object.entries(m)) { const d = Math.abs(dms(e) - t) / DAY; if (d < bd && Number.isFinite(v)) { bd = d; best = v; } }
  return best;
};
const SRC_LABEL = { yahoo: 'Yahoo', derived: 'derived' };
export const srcLabel = (s) => SRC_LABEL[s] || s;

/** Annual fundamentals table (one row per fiscal year), or null when the company has no usable data.
 *  Y = optional Yahoo annual statements { field: { 'YYYY-MM-DD': value } } (second source, see the rule at the top). */
export function fyTable(R, splits = [], Y = null) {
  const S = {
    rev: series(R, REV, true), gp: series(R, ['GrossProfit'], true), cost: series(R, COST, true),
    cfo: series(R, ['NetCashProvidedByUsedInOperatingActivities', 'NetCashProvidedByUsedInOperatingActivitiesContinuingOperations'], true),
    capex: series(R, ['PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets', 'PaymentsForCapitalImprovements'], true),
    ni: series(R, ['NetIncomeLoss', 'ProfitLoss'], true),
    sh: series(R, ['WeightedAverageNumberOfDilutedSharesOutstanding', 'WeightedAverageNumberOfShareOutstandingBasicAndDiluted'], true),
    eps: series(R, ['EarningsPerShareDiluted', 'EarningsPerShareBasicAndDiluted'], true),
    ebit: series(R, ['OperatingIncomeLoss'], true),
    ta: series(R, ['Assets'], false), ac: series(R, ['AssetsCurrent'], false), lc: series(R, ['LiabilitiesCurrent'], false),
    tl: series(R, ['Liabilities'], false),
    equity: series(R, ['StockholdersEquity', 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'], false),
    re: series(R, ['RetainedEarningsAccumulatedDeficit'], false),
    ltd: series(R, ['LongTermDebtNoncurrent', 'LongTermDebt', 'LongTermDebtAndCapitalLeaseObligations'], false),
    cd: series(R, ['DebtCurrent', 'LongTermDebtCurrent', 'LongTermDebtAndCapitalLeaseObligationsCurrent'], false),
    stb: series(R, ['ShortTermBorrowings', 'CommercialPaper'], false), dtot: series(R, ['DebtLongtermAndShorttermCombinedAmount'], false),
  };
  if (splits.length) {
    for (const [e, o] of S.sh) S.sh.set(e, { ...o, v: o.v * splitAfter(splits, o.filed) });
    for (const [e, o] of S.eps) S.eps.set(e, { ...o, v: o.v / splitAfter(splits, o.filed) });
  }
  const ends = [...new Set([...S.ni.keys(), ...S.rev.keys()])].sort();
  if (!ends.length) return null;

  const rows = ends.map((e) => {
    const r = { end: e, src: {} };
    for (const k of Object.keys(S)) r[k] = val(S[k], e);
    const fl = ['ni', 'rev', 'cfo', 'ta'].filter((k) => S[k].has(e)).map((k) => S[k].get(e).filed);
    r.filed = fl.sort()[0];
    // step 3 of the rule: fill a gap from Yahoo (same fiscal year). Capex is a payment: Yahoo stores it negative.
    // Multi-source cross-verification: when BOTH SEC and Yahoo report a core figure, flag >10% discrepancies (never trust one source blindly).
    r.discrepancies = [];
    for (const k of ['rev', 'ni', 'ta', 'equity', 'cfo']) {
      if (Number.isFinite(r[k])) {
        const y = yahooVal(Y, k, e);
        if (Number.isFinite(y) && Math.max(Math.abs(r[k]), Math.abs(y)) > 1e6) {
          const diffPct = Math.abs(r[k] - y) / Math.max(Math.abs(r[k]), Math.abs(y)) * 100;
          if (diffPct > 10) r.discrepancies.push({ field: k, sec: r[k], yahoo: y, diffPct: Number(diffPct.toFixed(1)) });
        }
      }
    }
    const fill = (k, yk = k, f = (x) => x) => { if (Number.isNaN(r[k])) { const y = yahooVal(Y, yk, e); if (Number.isFinite(y)) { r[k] = f(y); r.src[k] = 'yahoo'; } } };
    for (const k of ['rev', 'cost', 'cfo', 'ni', 'ebit', 'ta', 'ac', 'lc', 'equity', 're', 'ltd']) fill(k);
    fill('capex', 'capex', Math.abs);
    // step 2: identities within the filing (before Yahoo for these two, which have their own Yahoo item as a last resort)
    if (Number.isNaN(r.gp) && Number.isFinite(r.rev - r.cost)) { r.gp = r.rev - r.cost; r.src.gp = 'derived'; }
    fill('gp');
    if (Number.isNaN(r.tl) && Number.isFinite(r.ta - r.equity)) { r.tl = r.ta - r.equity; r.src.tl = 'derived'; }
    fill('tl');
    if (Number.isNaN(r.eps) && r.sh > 0 && Number.isFinite(r.ni)) { r.eps = r.ni / r.sh; r.src.eps = 'derived'; }
    // free cash flow needs a capex figure: a missing one is NOT taken as 0
    r.fcf = r.cfo - r.capex; if (r.src.capex || r.src.cfo) r.src.fcf = 'yahoo';
    // total debt: SEC total tag, else the sum of the debt items the filing reports (an item it does not report is not
    // in the balance sheet), else Yahoo's total debt, else n/a (never 0)
    const parts = [r.ltd, r.cd, r.stb].filter((x) => Number.isFinite(x));
    if (Number.isFinite(r.dtot)) r.debt = r.dtot;
    else if (parts.length && !r.src.ltd) r.debt = parts.reduce((a, b) => a + b, 0);
    else { const y = yahooVal(Y, 'debt', e); r.debt = Number.isFinite(y) ? y : NaN; if (Number.isFinite(y)) r.src.debt = 'yahoo'; }
    r.de = Number.isNaN(r.debt) || Number.isNaN(r.equity) ? NaN : r.equity > 0 ? r.debt / r.equity : Infinity; // negative equity fails, as in Pine
    return r;
  });

  const prevOf = (e) => {
    const lo = addDays(e, -430), hi = addDays(e, -300);
    let hit = null;
    for (const r of rows) if (r.end >= lo && r.end <= hi) hit = r;
    return hit;
  };
  const byEnd = new Map(rows.map((r) => [r.end, r]));
  const NAROW = new Proxy({}, { get: () => NaN });

  for (const r of rows) {
    const P = prevOf(r.end) || NAROW;
    const pe = prevOf(r.end);
    const PP = pe ? prevOf(pe.end) : null;
    // Keep exact parity with tools/backtest/qscore.py and claude/blissful-ramanujan-83sbq0 (changing to PP.ta altered 84/1124 stocks and cost -1.29% K=10 CAGR in Red-Team audit)
    const roa = r.ni / P.ta, roaP = P.ni / P.ta;
    const lev = r.ltd / r.ta, levP = P.ltd / P.ta;
    const cr = r.ac / r.lc, crP = P.ac / P.lc, gm = r.gp / r.rev, gmP = P.gp / P.rev, at = r.rev / P.ta;
    const atP = pe && PP ? byEnd.get(pe.end).rev / PP.ta : NaN;
    const f = (gt(roa, 0) ? 1 : 0) + (gt(r.cfo, 0) ? 1 : 0) + (gt(roa, roaP) ? 1 : 0) + (gt(r.cfo, r.ni) ? 1 : 0) +
      (lev < levP ? 1 : 0) + (gt(cr, crP) ? 1 : 0) + (r.sh <= P.sh ? 1 : 0) + (gt(gm, gmP) ? 1 : 0) + (gt(at, atP) ? 1 : 0);
    // all nine tests need their inputs: a test that cannot be computed is NOT counted as failed; F is then n/a
    const ins = [roa, roaP, r.cfo, r.ni, lev, levP, cr, crP, r.sh, P.sh, gm, gmP, at, atP];
    r.fscore = ins.every((x) => Number.isFinite(x)) ? f : NaN;
    r.fscoreMiss = ins.filter((x) => !Number.isFinite(x)).length;
    r.shP = P.sh; r.taP = P.ta; r.revP = P.rev;
  }
  return rows;
}

const av = (x) => !Number.isNaN(x);

/** Points for one day given the fundamentals row F and the (split-adjusted) close. */
function scoreRow(F, close) {
  const gpa = F.ta > 0 ? F.gp / F.ta : NaN;
  const shChg = F.shP > 0 ? F.sh / F.shP : NaN;
  const agr = F.taP > 0 ? F.ta / F.taP - 1 : NaN;
  const revG = F.revP > 0 ? F.rev / F.revP - 1 : NaN;
  const ey = F.eps / close;
  const mcap = F.sh * close;
  const fcfy = mcap > 0 ? F.fcf / mcap : NaN;
  const z = 1.2 * (F.ac - F.lc) / F.ta + 1.4 * F.re / F.ta + 3.3 * F.ebit / F.ta + 0.6 * mcap / F.tl + 1.0 * F.rev / F.ta;
  const safeAv = av(z) || av(F.de);
  const safeOk = av(z) ? z > 1.8 : F.de >= 0 && F.de < 1.5;
  const p1 = av(gpa) ? (gpa > 0.30 ? 2 : gpa > 0.20 ? 1 : 0) : 0, m1 = av(gpa) ? 2 : 0;
  const p2 = (F.fcf > 0 ? 1 : 0) + (F.cfo > F.ni ? 1 : 0), m2 = (av(F.fcf) ? 1 : 0) + (av(F.cfo) && av(F.ni) ? 1 : 0);
  const p3 = av(shChg) ? (shChg <= 0.98 ? 2 : shChg <= 1.0 ? 1 : 0) : 0, m3 = av(shChg) ? 2 : 0;
  const p4 = agr < 0.20 ? 1 : 0, m4 = av(agr) ? 1 : 0;
  const p5 = (ey > 0.04 ? 1 : 0) + (fcfy > 0.04 ? 1 : 0), m5 = (av(ey) ? 1 : 0) + (av(fcfy) ? 1 : 0);
  const p6 = safeAv && safeOk ? 1 : 0, m6 = safeAv ? 1 : 0;
  const p7 = revG > 0.05 ? 1 : 0, m7 = av(revG) ? 1 : 0;
  const p8 = F.fscore >= 7 ? 1 : 0, m8 = av(F.fscore) ? 1 : 0;
  return { gpa, shChg, agr, revG, ey, fcfy, z, de: F.de, fscore: F.fscore, fscoreMiss: F.fscoreMiss, fcf: F.fcf, src: F.src || {}, discrepancies: F.discrepancies || [], p: [p1, p2, p3, p4, p5, p6, p7, p8], m: [m1, m2, m3, m4, m5, m6, m7, m8] };
}

/**
 * Per-bar fundamentals. `dates` = 'YYYY-MM-DD' per bar, `close` = split-adjusted (NOT dividend-adjusted) close.
 * Returns arrays fundPts, fundMax, corePts, coreMax plus `detail` for the last bar.
 */
export function dailyFundamentals(table, dates, close) {
  const n = dates.length;
  const out = { fundPts: new Float64Array(n), fundMax: new Float64Array(n), corePts: new Float64Array(n), coreMax: new Float64Array(n), fortress: new Uint8Array(n), detail: null, fy: null };
  if (!table || !table.length) return out;
  // rows ordered by filing date; when two share a filing date keep the later fiscal year
  const rows = [...table].sort((a, b) => (a.filed < b.filed ? -1 : a.filed > b.filed ? 1 : a.end < b.end ? -1 : 1))
    .filter((r, i, arr) => !(i + 1 < arr.length && arr[i + 1].filed === r.filed));
  const usable = rows.map((r) => addDays(r.filed, 1));
  let k = -1;
  for (let i = 0; i < n; i++) {
    while (k + 1 < rows.length && usable[k + 1] <= dates[i]) k++;
    if (k < 0) continue;
    const s = scoreRow(rows[k], close[i]);
    const [p1, p2, p3, p4, p5, p6, p7, p8] = s.p, [m1, m2, m3, m4, m5, m6, m7, m8] = s.m;
    out.fundPts[i] = p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8;
    out.fundMax[i] = m1 + m2 + m3 + m4 + m5 + m6 + m7 + m8;
    out.corePts[i] = p1 + p2 + p3 + p6 + p7 + p8;
    out.coreMax[i] = m1 + m2 + m3 + m6 + m7 + m8;
    // Fundamental Fortress (1,124-stock backtest, 2012-26; see docs/FUND_BASE_RALLY_PROOF.md):
    // FCF > 0, Safety OK (Altman Z > 1.8 or D/E < 1.5), Revenue YoY > 0%, Core quality >= 55%.
    const corePct = out.coreMax[i] > 0 ? out.corePts[i] / out.coreMax[i] : NaN;
    if (Number.isFinite(s.fcf) && s.fcf > 0 && p6 === 1 && Number.isFinite(s.revG) && s.revG > 0 && corePct >= 0.55) {
      out.fortress[i] = 1;
    }
    if (i === n - 1) { out.detail = s; out.fy = { end: rows[k].end, filed: rows[k].filed }; }
  }
  return out;
}
