# Backtest harness (Python replica of the Pine rules)

Not part of the indicator. Used to test rule changes on many stocks before changing defaults.
**All data is cached in `cache/`** (repo made private, Nov 2026; Yahoo's terms do not allow republishing prices, so keep it private): prices for U40 / U330 / U3 / U4 (20 years daily, to 27 Nov 2026), split histories and SEC fundamentals. `bash fetch_all.sh <work_dir>` unpacks everything in seconds; `REFRESH=1` downloads fresh prices instead (`fetch.sh`, Yahoo chart API).

**SEC fundamentals are cached** in `cache/sec_fundamentals.tgz` (public-domain SEC XBRL data for all 1,124 test stocks, Nov 2026). Unpack it in the backtest folder instead of running `fetch_sec.py`: `tar xzf cache/sec_fundamentals.tgz` (creates `sec/f/` and `sec/tickers.json`).

- `sysim.py` — replica of the entry/exit state machine (dividend-adjusted prices; set `LTI_ADJ=0` for raw prices). The quality score is not modelled.
- `variants.py` — current defaults (`cur`) and the candidate changes tested in round 3.
- `evaluate2.py <dir> <out.csv> <SECTOR>` — per-stock results for every variant.
- `port3.py U40 U330 U3` — portfolio test: equal weight among held names (min 10 slots), 0.07% cost, 2008 onward.
- `variants_exit.py`, `volt.py` — round 4 exit rules and volume-on-buy-day study.
- `bottomt.py` — round 5: six bottom-entry triggers after an SC? (pre-registered rule in the file header).
- `fetch_sec.py`, `qscore.py`, `qtest.py` — round 7: SEC 10-K fundamentals (point-in-time), the indicator's quality score rebuilt from them, and the gate test (pre-registered rule in the `qtest.py` header). Run `fetch_sec.py` first (it needs `sec/tickers.json` from sec.gov/files/company_tickers.json).
- `qtest2.py` — round 8: low-data rule and backup gross-profit field (needs round 7's `q_*.pkl`; set `qscore.DERIVE_GP` to switch the backup field).
- `qtest3.py` — round 9: faster momentum check (6-1 month, or 12-1 or 6-1); needs `q2_*.pkl` from `qtest2.py`.
- `fetch_splits.sh <price files...>` — Yahoo split history into `splits/` (needed by `qscore.py` since round 10: SEC EPS and share counts are on the share basis of their filing date and are rebased to today's basis; valuation yields use the split-adjusted, not dividend-adjusted, close). Quality-score results in rounds 7-9 were computed before this fix; on re-run the 65% baseline moved by -0.15 / +0.6 / 0.0 pts CAGR on U40 / U330 / U3.
- **`stocks.csv`** — catalog of every stock we have data for (ticker, universe, sector, round, file, date range, bars, SEC 10-K yes/no, years, splits). Check it before picking new stocks (avoid repeats). After adding stocks, rebuild it from the work dir: `python3 make_catalog.py <repo>/tools/backtest/stocks.csv` (add the new folder to `UNIVERSES` in `make_catalog.py`).
- `fetch_all.sh <work_dir>` — **one command for everything**: copies the scripts and unpacks all cached data (seconds), or with `REFRESH=1` downloads fresh prices and splits (~25 min). Then run tests from `<work_dir>`.
- `r10.py` — round 10: buy / sell timing variants on U40, U330, U3 and the fresh U4 (`r4/<SECTOR>/`, lists in `tickers/round4_*.txt`). Pre-registered rule in the header. `diag.py` — what happened after each exit (by reason).
- `r11.py` — round 11: faster re-entry after a SELL (back above the SELL price / SMA 200 reclaim / higher-low base). Needs the `r10_<U>.pkl` caches from `r10.py`.
- `etf_variants.py`, `etf_bench.py` — index-ETF check (QQQ case): LTI price rules vs buy & hold, SMA 200 and 10-month SMA timing, and entry/exit variants. Pass a folder of Yahoo json for the ETFs.
- `r17.py` — round 17: pyramiding (extra lots on pullback / 52-week-high breakouts) and trimming on weakness, plus a quality-leader-only amendment; also prints P&L for TSM, GOOGL, AVGO, NVDA and other quality names. Needs the `r10_<U>.pkl` caches (`python3 -c "import r10;r10.load_u('U40')"`). Pre-registered rule in the header.
- `r18.py`: round 18, Zweig Breadth Thrust event study and regime test (breadth proxy from our own stocks).
- `r19.py`, `r20.py`: rounds 19-20, volatility / correction filters, Wyckoff distribution cap, buy-back leg, semiconductor sets.
- `fetch.sh <dir> TICKER ...` — download; with `FRESH=1` it refuses tickers in `tickers/round1_2_used.txt`, so a new round stays out-of-sample.
- `tickers/` — the exact stock lists used in rounds 1-3. Folder layout expected by `port3.py`: `data/` (round 1 + SPY.json), `sectors/<SECTOR>/` (round 2), `r3/<SECTOR>/` (round 3).

Example:
```bash
mkdir -p data && bash fetch.sh data SPY $(cat tickers/round1_40.txt)
python3 port3.py U40
```
- `r21_index.py` — round 21: Faber index-mode variants (band, momentum, fast re-entry, partial sizing); none passed.
- `r22.py`, `r22b.py`, `r22x.py` — round 22: Weinstein / Turtle / Minervini / 52-week-high vs Wyckoff; Wyckoff + Weinstein under the volatility rule is a post-hoc candidate.
- `r23_dd.py` — round 23: early-warning exits (trailing stop, SMA50, distribution days, volatility) on Index mode; none passed.
- `r23b_split.py` — round 23b: half Faber / half early-exit split; none passed.
- `r24_wyckoff.py` — round 24: Wyckoff red-team, 12 veto variants (ablations, frozen range, churn, volume, SOW < SMA 200); one-bar bug fix adopted.
- `r25_leader_gate.py` — round 25: leader-route stay zone (`leaderStay`) 15 / 20 vs 10; not adopted.
- `r26_exec.py` — round 26: next-open fills and 0.20 / 0.40% costs vs close fills, plus SPY; execution-robust.
- `r27_bottom.py` — round 27: EARLY BUY ⅓ as a model position and a turnaround quality route (core ≥ 60% after an SC?); none passed. Parity-checks its Wyckoff phases against `D['block']`.
