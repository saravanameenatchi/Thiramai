#!/bin/bash
# Set up ALL backtest data (U40, U330, U3, U4) in one command: prices, split histories, SEC fundamentals.
# Usage: bash fetch_all.sh <work_dir>              unpack the cached data from cache/ (seconds; prices end Nov 2026)
#        REFRESH=1 bash fetch_all.sh <work_dir>    download fresh prices + splits from Yahoo instead (~25 minutes)
# Afterwards run the tests from <work_dir>, e.g.:  cd <work_dir> && python3 r10.py U40 U330 U3 U4
set -e
H="$(cd "$(dirname "$0")" && pwd)"; W="$1"; [ -z "$W" ] && { echo "usage: [REFRESH=1] bash fetch_all.sh <work_dir>"; exit 1; }
mkdir -p "$W"; cp "$H"/*.py "$H"/*.sh "$W"/; cp -r "$H/tickers" "$W"/; cd "$W"
tar xzf "$H/cache/sec_fundamentals.tgz"           # SEC 10-K data (public domain), Nov 2026
if [ "$REFRESH" = 1 ]; then
  rm -rf data sectors r3 r4 splits
else
  for f in prices_U40 prices_U330 prices_U3 prices_U4 splits; do tar xzf "$H/cache/$f.tgz"; done
fi
# Fills in anything missing (all of it with REFRESH=1); existing files are skipped.
bash fetch.sh data SPY $(cat tickers/round1_40.txt)
for f in tickers/round2_*.txt; do s=${f#tickers/round2_}; bash fetch.sh "sectors/${s%.txt}" $(cat "$f"); done
for f in tickers/round3_*.txt; do s=${f#tickers/round3_}; bash fetch.sh "r3/${s%.txt}" $(cat "$f"); done
for f in tickers/round4_*.txt; do s=${f#tickers/round4_}; bash fetch.sh "r4/${s%.txt}" $(cat "$f"); done
bash fetch_splits.sh data/*.json sectors/*/*.json r3/*/*.json r4/*/*.json
echo "prices: $(find data sectors r3 r4 -name '*.json' | wc -l) files, splits: $(ls splits | wc -l), SEC: $(ls sec/f | wc -l)"
echo "To refresh SEC data too: rm -rf sec/f && python3 fetch_sec.py (then the same with the glob set to r4/[A-Z]*/*.json)"
