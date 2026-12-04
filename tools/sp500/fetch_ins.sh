#!/bin/bash
# SEC Insider Transactions Data Sets (Forms 3/4/5), quarterly zips 2006q1..2026q3
cd "$1"; UA="LTI-backtest research@example.com"
for y in $(seq 2006 2026); do for q in 1 2 3 4; do
  f=${y}q${q}_form345.zip; [ -s "$f" ] && continue
  for base in structureddata datastandardsinnovation; do
    code=$(curl -s -m 300 -A "$UA" -o "$f" -w "%{http_code}" "https://www.sec.gov/files/$base/data/insider-transactions-data-sets/$f")
    [ "$code" = 200 ] && break
  done
  [ "$code" = 200 ] || { echo "FAIL $f $code"; rm -f "$f"; }
  sleep 0.3
done; done; echo DONE
