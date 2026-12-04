# Download SEC XBRL companyfacts for the 814 test stocks, keep only the tags the quality score needs (annual 10-K values).
import json,glob,os,sys,time,pickle,subprocess
TAGS=['Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','RevenueFromContractWithCustomerIncludingAssessedTax','SalesRevenueNet','SalesRevenueGoodsNet',
 'GrossProfit','CostOfRevenue','CostOfGoodsAndServicesSold','CostOfGoodsSold','Assets','AssetsCurrent','LiabilitiesCurrent','Liabilities','StockholdersEquity',
 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','RetainedEarningsAccumulatedDeficit','OperatingIncomeLoss',
 'NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations','PaymentsToAcquirePropertyPlantAndEquipment',
 'PaymentsToAcquireProductiveAssets','NetIncomeLoss','ProfitLoss','WeightedAverageNumberOfDilutedSharesOutstanding','EarningsPerShareDiluted',
 'EarningsPerShareBasicAndDiluted','LongTermDebtNoncurrent','LongTermDebt','LongTermDebtCurrent','ShortTermBorrowings','DebtCurrent']
m={v['ticker'].upper():v['cik_str'] for v in json.load(open('sec/tickers.json')).values()}
t=sorted({os.path.basename(p)[:-5] for g in ['data/*.json','sectors/*/*.json','r3/[A-Z]*/*.json'] for p in glob.glob(g)}-{'SPY'})
os.makedirs('sec/f',exist_ok=True)
for s in t:
    out=f'sec/f/{s}.pkl'
    if os.path.exists(out): continue
    cik=m.get(s.upper()) or m.get(s.upper().replace('-','.'))
    tmp='sec/tmp.json'
    for a in range(4):
        r=subprocess.run(['curl','-s','-A','LTI-backtest research@example.com','-o',tmp,'-w','%{http_code}',f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json'],capture_output=True,text=True)
        if r.stdout=='200': break
        time.sleep(2*(a+1))
    if r.stdout!='200': print('FAIL',s,r.stdout,flush=True); continue
    try: j=json.load(open(tmp))['facts'].get('us-gaap',{})
    except Exception as e: print('BAD',s,e,flush=True); continue
    R={}
    for k in TAGS:
        if k not in j: continue
        for u,L in j[k]['units'].items():
            R[k]=[(x.get('start'),x['end'],x['val'],x['filed'],x.get('form',''),x.get('fp','')) for x in L if x.get('form','').startswith(('10-K','20-F','40-F'))]
    pickle.dump(R,open(out,'wb')); os.remove(tmp); time.sleep(0.15)
print('done',len(glob.glob('sec/f/*.pkl')))
