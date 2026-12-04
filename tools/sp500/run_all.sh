#!/bin/bash
# Round 31 pipeline: S&P 500 members 2006-today, prices + SEC fundamentals + Form 4 insiders + 13F, monthly panel,
# composite research score. (The app no longer uses the score.) Needs network access to query1.finance.yahoo.com,
# raw.githubusercontent.com, www.sec.gov and data.sec.gov. First run about 1.5-2 hours and ~4 GB of disk.
#   bash tools/sp500/run_all.sh <work_dir>            refresh the data and the composite (frozen weights)
#   STUDY=1 bash tools/sp500/run_all.sh <work_dir>    also re-run the study tables (t1, t2, t5, t7, t7b, t7c)
# The verdicts / weights stay FROZEN (results/verdicts.csv from Dec 2026). Do not re-derive them on new data
# without a new pre-registered round.
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; W="$1"; [ -z "$W" ] && { echo "usage: run_all.sh <work_dir>"; exit 1; }
mkdir -p "$W/code" "$W/code/data" "$W/px" "$W/ins" "$W/f13" "$W/ftd" "$W/facts" "$W/ins_p" "$W/f13_p" "$W/logs"
cp "$REPO"/tools/sp500/*.py "$REPO"/tools/sp500/*.sh "$W/code/"
cp "$REPO"/tools/audit/eng.py "$REPO"/tools/audit/port.py "$REPO"/tools/backtest/qscore.py "$REPO"/tools/backtest/sysim.py "$W/code/"
cp "$REPO/tools/sp500/results/verdicts.csv" "$W/verdicts.csv"
cd "$W"; UA="LTI-backtest research@example.com"
curl -s -o se.csv https://raw.githubusercontent.com/fja05680/sp500/master/sp500_ticker_start_end.csv
curl -s -A "$UA" -o tickers.json https://www.sec.gov/files/company_tickers.json
python3 code/make_lists.py
rm -f px/*.json; bash code/fetch_px.sh px < tickers_direct.txt > logs/px.log 2>&1      # prices are re-downloaded each run
bash code/fetch_ins.sh "$W/ins" > logs/ins.log 2>&1; rm -f ins_p/*.pkl                # quarterly zips are kept; the last one is re-checked
python3 code/parse_ins.py > logs/parse_ins.log
python3 code/map_ids.py
bash code/fetch_px.sh px < tickers_alias.txt >> logs/px.log 2>&1
cp px/SPY.json code/data/SPY.json
python3 code/build_px.py
python3 code/sig_px.py
rm -f facts/*.pkl; python3 code/fetch_facts.py > logs/facts.log 2>&1
python3 code/fund.py
curl -s -A "$UA" https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets | grep -o 'href="[^"]*13f[^"]*zip"' | sed 's/href="//;s/"//' > f13/urls.txt
curl -s -A "$UA" https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data | grep -o 'href="[^"]*cnsfails[^"]*"' | sed 's/href="//;s/"//' | grep -E 'cnsfails20[0-9]{2}(03|09)a' > ftd/urls.txt
bash code/fetch_list.sh "$W/f13" > logs/f13.log 2>&1; bash code/fetch_list.sh "$W/ftd" > logs/ftd.log 2>&1
python3 code/parse_13f.py > logs/parse_13f.log
python3 code/inst.py; python3 code/ins.py; python3 code/panel.py
python3 code/comp.py
# export_app.py is no longer run: the app stopped using the research score (Dec 2026)
if [ "$STUDY" = 1 ]; then
  python3 code/t1.py dev val > logs/t1_devval.log; python3 code/t1.py test > logs/t1_test.log
  python3 code/t2.py dev val > logs/t2_devval.log; python3 code/t2.py test > logs/t2_test.log
  python3 code/t5.py dev val > logs/t5_devval.log; python3 code/t5.py test > logs/t5_test.log
  python3 code/t7.py > logs/t7.log; python3 code/t7b.py > logs/t7b.log; python3 code/t7c.py > logs/t7c.log
fi
echo "done"
