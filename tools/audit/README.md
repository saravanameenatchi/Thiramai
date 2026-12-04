# Independent audit tools (Dec 2026)

A second, separately written test engine. Report: `docs/AUDIT_2026-12.md`. Plan written before the tests: `PREREG.md`.

| File | What it does |
|---|---|
| `eng.py` | Loader, indicators, market regime, Wyckoff phases and the BUY / SELL state machine, written from the Pine source |
| `port.py` | Portfolio accounting: the repo's "hold every signal" model and a 10-position model with cash |
| `swing.py` | The ten swing candidates |
| `build.py` | Runs the engine over a stock set and writes the data-quality table |
| `a1_lti.py` | Current rules: both portfolio models, per-trade statistics |
| `a2.py` | Swing, long-term and portfolio candidates on DEV / VAL / TEST / U5 |
| `a3.py` | Benchmarks, RISK OFF cross-checks, year table, profit concentration |
| `fetch_u5.sh`, `u5_candidates.txt`, `u5_tickers.txt` | The fresh random stock set (prices are not stored in the repo: about 460 MB) |
| `results/` | The printed output of every run, and `data_quality.csv` |

Reproduce (from the unpacked data folder, see `tools/backtest/README.md`):

```bash
bash tools/audit/fetch_u5.sh u5 < tools/audit/u5_candidates.txt
```

```bash
LTI_BT=$PWD LTI_U5=$PWD/u5 python3 tools/audit/build.py au U40 U330 U3 U4 U5
```

```bash
LTI_BT=$PWD python3 tools/audit/a1_lti.py au U40 U330 U3 U4
```

```bash
LTI_BT=$PWD SW_SET=SW8 python3 tools/audit/a2.py au test
```
