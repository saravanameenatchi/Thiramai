# Round 35: earnings announcement dates from SEC EDGAR (8-K filings with item 2.02 "Results of Operations").
# Usage (cwd = backtest data folder with sec/tickers.json):  python3 fetch_earn.py OUT.json TICKER ...
# Public-domain SEC data; generic User-Agent, no personal data; <= 8 requests a second (SEC fair-access limit is 10).
import json, sys, time, os, urllib.request

UA = 'LTI-backtest research@example.com'
last = [0.0]


def get(url):
    for k in range(4):
        dt = time.time() - last[0]
        if dt < 0.13: time.sleep(0.13 - dt)
        last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            if getattr(e, 'code', None) == 404: return None
            time.sleep(2 * (k + 1))
    return None


def dates_from(block):
    return [d for f, d, it in zip(block['form'], block['filingDate'], block['items']) if f in ('8-K', '8-K/A') and '2.02' in str(it)]


if __name__ == '__main__':
    out = sys.argv[1]; want = sys.argv[2:]
    T = json.load(open('sec/tickers.json'))
    cik = {v['ticker'].upper(): v['cik_str'] for v in (T.values() if isinstance(T, dict) else T)}
    res = json.load(open(out)) if os.path.exists(out) else {}
    for n, t in enumerate(want):
        if t in res: continue
        c = cik.get(t) or cik.get(t.replace('-', '.')) or cik.get(t.replace('.', '-'))
        if not c: res[t] = None; continue
        j = get(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json')
        if not j: res[t] = None; continue
        d = dates_from(j['filings']['recent'])
        for f in j['filings'].get('files', []):
            if f.get('filingTo', '9999') < '2006-01-01': continue
            k = get('https://data.sec.gov/submissions/' + f['name'])
            if k: d += dates_from(k)
        res[t] = sorted(set(d))
        if n % 50 == 0:
            json.dump(res, open(out, 'w')); print(n, t, len(res[t]), flush=True)
    json.dump(res, open(out, 'w'))
    print('done', sum(1 for v in res.values() if v), 'of', len(res), 'tickers with dates')
