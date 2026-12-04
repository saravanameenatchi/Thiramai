# Point-in-time fundamentals from SEC XBRL company facts (10-K + 10-Q), trailing 12 months.
#   flows  : TTM = fiscal year, or  last fiscal year + year-to-date - same year-to-date a year earlier
#   usable : from the day AFTER the filing date of the period (first filing of each fact, so no restated values)
#   shares : weighted diluted shares of the latest period, rebased for splits after the filing date
# Writes fund.pkl: long table, one row per (month-end, stock) with the raw inputs; signals are made in panel.py.
import pickle, os, json, numpy as np, pandas as pd
# Round 33 missing-data rule: STRICT (default) never assumes a missing value (EBIT from pre-tax income only with a reported
# interest expense, no capex figure -> FCF n/a, debt = total tag or the reported items else n/a, Piotroski needs all inputs).
# FLEGACY=1 reproduces round 31 / 32 exactly.
LEGACY = os.environ.get('FLEGACY') == '1'
TD = pd.Timedelta
FLOW = dict(rev=['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet', 'SalesRevenueGoodsNet']
                + ([] if LEGACY else ['RevenuesNetOfInterestExpense', 'SalesRevenueServicesNet']),
            gp=['GrossProfit'], cost=['CostOfRevenue', 'CostOfGoodsAndServicesSold', 'CostOfGoodsSold'], ebit=['OperatingIncomeLoss'],
            pti=['IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest', 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments'],
            intx=['InterestExpense'], ni=['NetIncomeLoss', 'ProfitLoss'], cfo=['NetCashProvidedByUsedInOperatingActivities', 'NetCashProvidedByUsedInOperatingActivitiesContinuingOperations'],
            capex=['PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets'] + ([] if LEGACY else ['PaymentsForCapitalImprovements']))
INST = dict(ta=['Assets'], ac=['AssetsCurrent'], lc=['LiabilitiesCurrent'], tl=['Liabilities'], equity=['StockholdersEquity', 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'],
            re=['RetainedEarningsAccumulatedDeficit'], ltd=['LongTermDebtNoncurrent', 'LongTermDebt', 'LongTermDebtAndCapitalLeaseObligations'], cd=['DebtCurrent', 'LongTermDebtCurrent'] + ([] if LEGACY else ['LongTermDebtAndCapitalLeaseObligationsCurrent']),
            stb=['ShortTermBorrowings'] + ([] if LEGACY else ['CommercialPaper']), dtot=[] if LEGACY else ['DebtLongtermAndShorttermCombinedAmount'], cash=['CashCashEquivalentsAndShortTermInvestments', 'CashAndCashEquivalentsAtCarryingValue'])
SHR = ['WeightedAverageNumberOfDilutedSharesOutstanding', 'WeightedAverageNumberOfSharesOutstandingBasic'] + ([] if LEGACY else ['WeightedAverageNumberOfShareOutstandingBasicAndDiluted'])
def first(R, tags):
    """{(start,end): (val, filed)} keeping the earliest filing; ties go to the first tag in the list"""
    out = {}
    for ti, t in enumerate(tags):
        for st, en, v, f, form in R.get(t, []):
            k = (st, en); o = out.get(k)
            if o is None or f < o[1] or (f == o[1] and ti < o[2]): out[k] = (v, f, ti)
    return out
def flows(R, tags):
    """returns ttm {end: (val, filed)} and q {end: (single-quarter val, filed)}"""
    X = first(R, tags); fy = {}; ytd = {}
    for (st, en), (v, f, _) in X.items():
        if not st: continue
        s = pd.Timestamp(st); e = pd.Timestamp(en); d = (e - s).days
        if 350 <= d <= 380: fy[e] = (v, f, s)
        elif 80 <= d <= 100 or 170 <= d <= 190 or 260 <= d <= 285: ytd[(s, e)] = (v, f)
    fye = sorted(fy); ttm = {e: (fy[e][0], fy[e][1]) for e in fy}; q = {}
    near = lambda dct, t, tol: next((k for k in dct if abs((k - t).days) <= tol), None)
    for (s, e), (v, f) in ytd.items():
        if e in ttm: continue
        pf = near(fy, s - TD(days=1), 7)                     # fiscal year that ended just before this year-to-date period began
        py = next((k for k in ytd if abs((k[1] - (e - TD(days=365))).days) <= 10 and abs((k[0] - (s - TD(days=365))).days) <= 10), None)
        if pf is not None and py is not None: ttm[e] = (fy[pf][0] + v - ytd[py][0], f)
    for (s, e), (v, f) in ytd.items():                      # single quarters
        d = (e - s).days
        if d <= 100: q[e] = (v, f)
        else:
            pk = next((k for k in ytd if k[0] == s and 80 <= (e - k[1]).days <= 100), None)
            if pk is not None: q[e] = (v - ytd[pk][0], f)
    for e in fye:
        s = fy[e][2]; pk = next((k for k in ytd if abs((k[0] - s).days) <= 7 and 80 <= (e - k[1]).days <= 100), None)
        if pk is not None: q[e] = (fy[e][0] - ytd[pk][0], fy[e][1])
    return ttm, q
def table(R, splits):
    T = {}; Q = {}
    for k, tags in FLOW.items(): T[k], Q[k] = flows(R, tags)
    I = {k: {pd.Timestamp(en): (v, f) for (st, en), (v, f, _) in first(R, tags).items()} for k, tags in INST.items()}
    sh = {}
    for (st, en), (v, f, _) in first(R, SHR).items():       # shortest (latest-quarter) period ending at each date
        e = pd.Timestamp(en); d = (e - pd.Timestamp(st)).days if st else 999
        if e not in sh or d < sh[e][2]: sh[e] = (v, f, d)
    ends = sorted(set(T['ni']) | set(T['rev']))
    rows = []
    for e in ends:
        fl = [T[k][e][1] for k in ('ni', 'rev', 'cfo') if e in T[k]] + [I['ta'][e][1] for _ in [0] if e in I['ta']]
        if not fl: continue
        filed = pd.Timestamp(min(fl)); r = dict(end=e, filed=filed)
        for k in T: r[k] = T[k][e][0] if e in T[k] else np.nan
        for k in I: r[k] = I[k][e][0] if e in I[k] else np.nan
        r['qni'] = Q['ni'][e][0] if e in Q['ni'] else np.nan
        if e in sh:
            adj = 1.0
            for d_, ratio in splits:
                if d_ > pd.Timestamp(sh[e][1]): adj *= ratio
            r['sh'] = sh[e][0] * adj
        else: r['sh'] = np.nan
        rows.append(r)
    if not rows: return None
    d = pd.DataFrame(rows).set_index('end').sort_index(); d = d[~d.index.duplicated()]
    d['gp'] = d.gp.where(d.gp.notna(), d.rev - d.cost)
    d['tl'] = d.tl.where(d.tl.notna(), d.ta - d.equity)
    if LEGACY:
        d['ebit'] = d.ebit.where(d.ebit.notna(), d.pti + d.intx.fillna(0))
        d['fcf'] = d.cfo - d.capex.fillna(0); d['debt'] = d.ltd.fillna(0) + d.cd.fillna(0) + d.stb.fillna(0)
    else:
        d['ebit'] = d.ebit.where(d.ebit.notna(), d.pti + d.intx)
        d['fcf'] = d.cfo - d.capex
        d['debt'] = d.dtot.where(d.dtot.notna(), d[['ltd', 'cd', 'stb']].sum(axis=1, min_count=1))
    def lag(days):                                          # row about `days` earlier
        idx = [d.index[(d.index >= e - TD(days=days + 20)) & (d.index <= e - TD(days=days - 20))] for e in d.index]
        P = d.reindex([x[-1] if len(x) else pd.NaT for x in idx]); P.index = d.index; return P
    P = lag(365); P2 = lag(730); Pq = lag(91); Pq5 = lag(456)
    with np.errstate(all='ignore'):
        roa = d.ni / P.ta; roaP = P.ni / P2.ta; lev_ = (d.ltd.fillna(0) if LEGACY else d.ltd) / d.ta; levP = (P.ltd.fillna(0) if LEGACY else P.ltd) / P.ta
        f = (roa > 0).astype(int) + (d.cfo > 0) + (roa > roaP) + (d.cfo > d.ni) + (lev_ < levP) + (d.ac / d.lc > P.ac / P.lc) + (d.sh <= P.sh) \
            + (d.gp / d.rev > P.gp / P.rev) + (d.rev / P.ta > P.rev / P2.ta)
        if LEGACY: d['fscore'] = np.where(d.ni.notna() & d.ta.notna() & d.cfo.notna() & P.ta.notna(), f, np.nan)
        else:
            allin = pd.concat([roa, roaP, d.cfo, d.ni, lev_, levP, d.ac / d.lc, P.ac / P.lc, d.sh, P.sh, d.gp / d.rev, P.gp / P.rev, d.rev / P.ta, P.rev / P2.ta], axis=1)
            d['fscore'] = np.where(allin.replace([np.inf, -np.inf], np.nan).notna().all(axis=1), f, np.nan)
        d['agr'] = d.ta / P.ta - 1; d['nsi'] = d.sh / P.sh - 1; d['revg'] = d.rev / P.rev - 1
        d['opm_chg'] = d.ebit / d.rev - P.ebit / P.rev
        g1 = (d.qni - P.qni) / P.ta.abs(); g0 = (Pq.qni - Pq5.qni) / Pq5.ta.abs(); d['epsacc'] = g1 - g0
    return d
if __name__ == '__main__':
    F = pickle.load(open('px.pkl', 'rb')); C = F['close']; cal = C.index
    me = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).last().values; me = pd.DatetimeIndex(me)
    out = []; nrows = 0
    for s, cik in F['cik'].items():
        p = f'facts/{cik}.pkl'
        if not cik or not os.path.exists(p): continue
        d = table(pickle.load(open(p, 'rb')), F['splits'].get(s, []))
        if d is None or not len(d): continue
        d = d.sort_values('filed'); d = d[~d.filed.duplicated(keep='last')]
        pos = np.searchsorted(d.filed.values, me.values, side='left') - 1          # last filing strictly before the month-end
        ok = pos >= 0; x = d.iloc[pos[ok]].copy(); x['pend'] = x.index; x.index = me[ok]; x['key'] = s
        x = x[(x.index - x.filed).dt.days <= 200]                                  # stale after 200 days without a new filing
        out.append(x); nrows += len(d)
    D = pd.concat(out).rename_axis('date').reset_index(); D.to_pickle('fund.pkl')
    print('stocks', D.key.nunique(), 'rows', len(D), 'filings', nrows); print(D.groupby(D.date.dt.year).key.nunique().to_string())
    print(D[D.key == 'AAPL'].tail(3).T.to_string())
