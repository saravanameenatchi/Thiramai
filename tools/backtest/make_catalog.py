"""Write stocks.csv: one row per stock we have backtest data for (rebuild it after adding stocks).

Usage (from the work dir set up by fetch_all.sh, where data/ sectors/ r3/ r4/ sec/ splits/ live):
    python3 make_catalog.py [out.csv]        default: stocks.csv next to this script's copy in the repo if given, else ./stocks.csv

Columns:
  ticker      Yahoo ticker (e.g. BRK-B)
  universe    U40 / U330 / U3 / U4 (the test set it belongs to; a new set = a new universe name)
  sector      GICS sector folder name (U40 has no sector folders: "MIXED_LARGE_CAP")
  round       backtest round in which the stock was first used
  folder      price file path inside the work dir
  first_date, last_date, bars   daily price history covered by the cached file
  sec_10k     yes / no: SEC 10-K fundamentals available (no = ADR / 20-F filer / not found; the quality score is then LOW DATA)
  sec_years   number of fiscal years with net income or revenue in the SEC data
  splits      number of stock splits in the split history
To add new stocks: put a list in tickers/roundN_<SECTOR>.txt, download with fetch.sh into rN/<SECTOR>/, fetch splits and
SEC data, add the folder pattern to the GL dicts (qtest.py / r10.py) and to UNIVERSES below, then re-run this script.
"""
import csv, glob, json, os, pickle, sys
import pandas as pd

UNIVERSES = [  # (universe, glob, round)
    ("U40", "data/*.json", "1"),
    ("U330", "sectors/*/*.json", "2"),
    ("U3", "r3/*/*.json", "3"),
    ("U4", "r4/*/*.json", "10"),
]


def sec_info(t):
    f = f"sec/f/{t}.pkl"
    if not os.path.exists(f):
        return "no", 0
    R = pickle.load(open(f, "rb"))
    ends = set()
    for k in ("NetIncomeLoss", "ProfitLoss", "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
        for st, en, v, filed, form, fp in R.get(k, []):
            if st and 330 <= (pd.Timestamp(en) - pd.Timestamp(st)).days <= 380:
                ends.add(en[:7])
    return ("yes" if ends else "no"), len(ends)


rows = []
for uni, g, rnd in UNIVERSES:
    for p in sorted(glob.glob(g)):
        t = os.path.basename(p)[:-5]
        if t == "SPY":
            continue
        r = json.load(open(p))["chart"]["result"][0]
        ts = pd.to_datetime(r["timestamp"], unit="s")
        sp = f"splits/{t}.json"
        nspl = len(json.load(open(sp))) if os.path.exists(sp) else ""
        has, yrs = sec_info(t)
        rows.append(dict(ticker=t, universe=uni, sector=p.split("/")[1] if p.count("/") == 2 else "MIXED_LARGE_CAP",
                         round=rnd, folder=p, first_date=ts.min().date(), last_date=ts.max().date(), bars=len(ts),
                         sec_10k=has, sec_years=yrs, splits=nspl))
out = sys.argv[1] if len(sys.argv) > 1 else "stocks.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {out}: {len(rows)} stocks, {len({r['ticker'] for r in rows})} unique tickers")
