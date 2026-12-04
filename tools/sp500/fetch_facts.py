# SEC XBRL companyfacts (10-K and 10-Q values of the tags below) + SIC code for every member CIK in members.csv.
# Optional argument: a file with one CIK per line (default: every member CIK in members.csv).
# Writes $FACTS_DIR/<cik>.pkl (default facts/) = {tag: [(start,end,val,filed,form)]} and sic.json. Generic User-Agent, no personal data.
import json, os, sys, time, pickle, subprocess, pandas as pd
TAGS = ['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet', 'SalesRevenueGoodsNet',
 'GrossProfit', 'CostOfRevenue', 'CostOfGoodsAndServicesSold', 'CostOfGoodsSold', 'Assets', 'AssetsCurrent', 'LiabilitiesCurrent', 'Liabilities', 'StockholdersEquity',
 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest', 'RetainedEarningsAccumulatedDeficit', 'OperatingIncomeLoss',
 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest', 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments',
 'InterestExpense', 'NetCashProvidedByUsedInOperatingActivities', 'NetCashProvidedByUsedInOperatingActivitiesContinuingOperations', 'PaymentsToAcquirePropertyPlantAndEquipment',
 'PaymentsToAcquireProductiveAssets', 'NetIncomeLoss', 'ProfitLoss', 'WeightedAverageNumberOfDilutedSharesOutstanding', 'WeightedAverageNumberOfSharesOutstandingBasic',
 'EarningsPerShareDiluted', 'EarningsPerShareBasicAndDiluted', 'LongTermDebtNoncurrent', 'LongTermDebt', 'LongTermDebtCurrent', 'ShortTermBorrowings', 'DebtCurrent',
 'LongTermDebtAndCapitalLeaseObligations', 'CashAndCashEquivalentsAtCarryingValue', 'CashCashEquivalentsAndShortTermInvestments', 'DepreciationDepletionAndAmortization',
 'DepreciationAndAmortization', 'AccountsReceivableNetCurrent', 'PaymentsForRepurchaseOfCommonStock', 'PaymentsOfDividends', 'PaymentsOfDividendsCommonStock', 'CommonStockSharesOutstanding',
 # round 33: lenders' revenue, more capex and debt items
 'RevenuesNetOfInterestExpense', 'SalesRevenueServicesNet', 'PaymentsForCapitalImprovements', 'LongTermDebtAndCapitalLeaseObligationsCurrent',
 'DebtLongtermAndShorttermCombinedAmount', 'CommercialPaper', 'WeightedAverageNumberOfShareOutstandingBasicAndDiluted']
UA = 'LTI-backtest research@example.com'
def get(url, tmp):
    for a in range(4):
        r = subprocess.run(['curl', '-s', '-m', '120', '-A', UA, '-o', tmp, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout in ('200', '404'): return r.stdout
        time.sleep(2 * (a + 1))
    return r.stdout
ciks = sorted({int(x) for x in open(sys.argv[1]).read().split()} if len(sys.argv) > 1 else set(pd.read_csv('members.csv').cik) - {0}); SIC = os.environ.get('SIC_FILE', 'sic.json'); sic = json.load(open(SIC)) if os.path.exists(SIC) else {}
for n, cik in enumerate(ciks):
    FD = os.environ.get('FACTS_DIR', 'facts'); out = f'{FD}/{cik}.pkl'
    if not os.path.exists(out):
        code = get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json', f'{FD}/tmp{os.getpid()}.json')
        R = {}
        if code == '200':
            try:
                j = json.load(open(f'{FD}/tmp{os.getpid()}.json'))['facts']
                for k in TAGS:
                    for u, L in j.get('us-gaap', {}).get(k, {}).get('units', {}).items():
                        R.setdefault(k, []).extend((x.get('start'), x['end'], x['val'], x['filed'], x.get('form', '')) for x in L if x.get('form', '')[:4] in ('10-K', '10-Q', '20-F', '40-F'))
                for u, L in j.get('dei', {}).get('EntityCommonStockSharesOutstanding', {}).get('units', {}).items():
                    R.setdefault('DeiShares', []).extend((None, x['end'], x['val'], x['filed'], x.get('form', '')) for x in L)
            except Exception as e: print('BAD', cik, e, flush=True)
        else: print('FAIL', cik, code, flush=True)
        pickle.dump(R, open(out, 'wb')); time.sleep(0.12)
    if str(cik) not in sic:
        code = get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json', f'{FD}/tmp2_{os.getpid()}.json')
        try: j = json.load(open(f'{FD}/tmp2_{os.getpid()}.json')); sic[str(cik)] = (j.get('sic', ''), j.get('sicDescription', ''), j.get('name', ''))
        except Exception: sic[str(cik)] = ('', '', '')
        time.sleep(0.12)
    if n % 50 == 0: json.dump(sic, open(SIC, 'w')); print(n, len(ciks), flush=True)
json.dump(sic, open(SIC, 'w')); print('DONE')
