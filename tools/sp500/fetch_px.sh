#!/bin/bash
# Usage: fetch_px.sh <out_dir> < tickers   (Yahoo chart API, daily from 1999, dividends + splits)
out="$1"; mkdir -p "$out"; P2=$(date +%s)
while read t; do
  [ -z "$t" ] && continue
  y=$(echo "$t" | tr '.' '-'); f="$out/$t.json"; [ -s "$f" ] && continue
  for a in 1 2 3; do
    code=$(curl -s -m 60 -A "Mozilla/5.0" -o "$f" -w "%{http_code}" "https://query1.finance.yahoo.com/v8/finance/chart/${y}?period1=915148800&period2=${P2}&interval=1d&events=div%2Csplits")
    [ "$code" = 200 ] && break; [ "$code" = 404 ] && break; sleep $((a*3))
  done
  [ "$code" = 200 ] || { echo "FAIL $t $code"; rm -f "$f"; }
  sleep 0.25
done
echo DONE
