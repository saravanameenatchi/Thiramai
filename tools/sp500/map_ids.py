# Membership spells (ticker, start, end) -> issuer CIK (from Form 4 filings in that period) -> today's ticker (SEC list).
# Writes members.csv: ticker,start,end,cik,now  and  tickers_alias.txt (today's tickers we still need prices for).
import pandas as pd, json, os
se = pd.read_csv('se.csv', parse_dates=['start_date', 'end_date']); se['end_date'] = se.end_date.fillna(pd.Timestamp('2099-01-01'))
se = se[se.end_date >= '2005-01-01'].reset_index(drop=True)
M = pd.read_pickle('cik_sym.pkl')
tj = json.load(open('tickers.json')); now = {}
for v in tj.values(): now.setdefault(int(v['cik_str']), v['ticker'].upper())   # first listed = primary share class
rows = []
for r in se.itertuples():
    s = r.ticker.upper(); c = M[M.sym.isin([s, s.replace('.', ''), s.replace('.', '-'), s.replace('.', '/')])]
    lo = max(r.start_date, pd.Timestamp('2005-06-01')) - pd.Timedelta(days=365); hi = min(r.end_date, pd.Timestamp('2026-12-01')) + pd.Timedelta(days=365)
    c = c[(c['max'] >= lo) & (c['min'] <= hi)]
    cik = int(c.sort_values('count').cik.iloc[-1]) if len(c) else 0
    rows.append((r.ticker, r.start_date.date(), r.end_date.date(), cik, now.get(cik, '')))
D = pd.DataFrame(rows, columns=['ticker', 'start', 'end', 'cik', 'now']); D.to_csv('members.csv', index=False)
print(len(D), 'spells;', (D.cik == 0).sum(), 'without CIK;', (D.now == '').sum(), 'CIK no longer listed;', ((D.now != '') & (D.now != D.ticker.str.replace('.', '-'))).sum(), 'renamed')
al = sorted(set(D.now[(D.now != '')]) - set(D.ticker))
open('tickers_alias.txt', 'w').write('\n'.join(al) + '\n'); print(len(al), 'alias tickers to fetch')
print(D[(D.now != '') & (D.now != D.ticker.str.replace('.', '-'))].head(25).to_string())
