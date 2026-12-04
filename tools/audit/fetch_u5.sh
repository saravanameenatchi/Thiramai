#!/bin/bash
# Audit (Dec 2026): fresh out-of-sample universe. Random draw (seed 20261201) from the SEC ticker list, excluding every
# ticker used in rounds 1-27. Usage: bash fetch_u5.sh <out_dir> < u5_candidates.txt   (1,800 drawn; the 1,286 kept are in u5_tickers.txt)
out="$1"; mkdir -p "$out"
f1(){ t="$1"; f="$out/$t.json"; [ -s "$f" ] && return
  for a in 1 2 3; do code=$(curl -s -m 30 -A "Mozilla/5.0" -o "$f" -w "%{http_code}" "https://query1.finance.yahoo.com/v8/finance/chart/${t}?range=20y&interval=1d&events=div%2Csplits"); [ "$code" = 200 ] && break; [ "$code" = 404 ] && break; sleep $((a*3)); done
  [ "$code" = 200 ] || rm -f "$f"; sleep 0.3; }
export -f f1; export out
xargs -P 3 -I{} bash -c 'f1 {}'
