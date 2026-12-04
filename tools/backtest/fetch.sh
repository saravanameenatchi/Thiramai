#!/bin/bash
# Usage: [FRESH=1] bash fetch.sh <out_dir> TICKER ...   (20y daily, Yahoo chart API; FRESH=1 refuses tickers already tested)
H="$(cd "$(dirname "$0")" && pwd)"; out="$1"; shift; mkdir -p "$out"
for t in "$@"; do
  if [ "$FRESH" = 1 ] && [ -f "$H/tickers/round1_2_used.txt" ] && grep -qx "$t" "$H/tickers/round1_2_used.txt"; then echo "USED-SKIP $t"; continue; fi
  f="$out/$t.json"; [ -s "$f" ] && continue
  for a in 1 2 3; do
    code=$(curl -s -A "Mozilla/5.0" -o "$f" -w "%{http_code}" "https://query1.finance.yahoo.com/v8/finance/chart/${t}?range=20y&interval=1d&events=div")
    [ "$code" = 200 ] && break; sleep $((a*2))
  done
  [ "$code" = 200 ] || { echo "FAIL $t $code"; rm -f "$f"; }
  sleep 0.4
done
