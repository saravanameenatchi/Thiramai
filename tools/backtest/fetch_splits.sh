#!/bin/bash
# Usage: bash fetch_splits.sh <price_dir_glob...>   Saves Yahoo split history to splits/<TICKER>.json (needed by qscore.py:
# SEC EPS and share counts are on the share basis of their filing date; Yahoo prices are split-adjusted to today).
mkdir -p splits
for f in "$@"; do
  t=$(basename "$f" .json); [ "$t" = SPY ] && continue; o="splits/$t.json"; [ -s "$o" ] && continue
  for a in 1 2 3; do
    code=$(curl -s -A "Mozilla/5.0" -o "$o.tmp" -w "%{http_code}" "https://query1.finance.yahoo.com/v8/finance/chart/${t}?range=max&interval=1mo&events=split")
    [ "$code" = 200 ] && break; sleep $((a*2))
  done
  if [ "$code" = 200 ]; then python3 -c "import json,sys;r=json.load(open(sys.argv[1]))['chart']['result'][0];json.dump(list(r.get('events',{}).get('splits',{}).values()),open(sys.argv[2],'w'))" "$o.tmp" "$o"; else echo "FAIL $t $code"; fi
  rm -f "$o.tmp"; sleep 0.3
done
