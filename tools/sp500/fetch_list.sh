#!/bin/bash
# fetch_list.sh <dir>  : downloads every URL path in <dir>/urls.txt from www.sec.gov
cd "$1"; UA="LTI-backtest research@example.com"
while read u; do f=$(basename "$u"); [ -s "$f" ] && continue
  for a in 1 2 3; do code=$(curl -s -m 900 -A "$UA" -o "$f" -w "%{http_code}" "https://www.sec.gov$u"); [ "$code" = 200 ] && break; sleep 5; done
  [ "$code" = 200 ] || { echo "FAIL $f $code"; rm -f "$f"; }; sleep 0.3
done < urls.txt; echo DONE
