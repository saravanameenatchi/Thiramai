# Index membership since 2005 (fja05680/sp500 se.csv) -> tickers_direct.txt (ETFs first, then every member ticker)
import pandas as pd
d = pd.read_csv('se.csv'); d['end_date'] = d.end_date.fillna('2099-01-01')
t = sorted(set(d[d.end_date >= '2005-01-01'].ticker))
open('tickers_direct.txt', 'w').write('\n'.join(['SPY', 'RSP', '^GSPC', 'IWM'] + t) + '\n'); print(len(t), 'member tickers since 2005')
