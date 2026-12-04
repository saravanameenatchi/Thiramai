# Round 31: S&P 500 signal research (Dec 2026)

Report: `docs/SP500_SIGNAL_RESEARCH.md`. Plan written before the tests, with dated amendments: `PREREG.md`.
Agent skill: `.claude/skills/stock-signal-research/SKILL.md`.

**One command** (data + composite + the app's score file; ~1.5-2 h, ~4 GB):

```bash
bash tools/sp500/run_all.sh /path/to/work_dir
```

Add `STUDY=1` to also re-run every study table. Network: Yahoo chart API, raw.githubusercontent.com (index
membership list), www.sec.gov and data.sec.gov (generic User-Agent, no personal data). The weights in
`results/verdicts.csv` are frozen; a refresh only re-ranks stocks with them.

| File | What it does |
|---|---|
| `make_lists.py`, `fetch_px.sh` | Index members since 2005 (fja05680/sp500), Yahoo daily prices from 1999 |
| `fetch_ins.sh`, `parse_ins.py` | SEC Form 4 data sets 2006-2026: open-market buys / sells, role, 10b5-1 plan flag |
| `map_ids.py` | Membership spell -> SEC company id (CIK) -> today's ticker (renames such as FB -> META) |
| `build_px.py` | Price matrices + point-in-time member mask; `coverage.csv` (share of members with prices, by year) |
| `sig_px.py` | Price, Wyckoff (from `tools/audit/eng.py`), volume and indicator signals; events; forward returns |
| `fetch_facts.py`, `fund.py` | SEC XBRL 10-K + 10-Q, trailing 12 months, usable from the day after filing |
| `fetch_list.sh`, `parse_13f.py`, `inst.py` | SEC 13F data sets 2013-2026, CUSIP -> ticker via SEC fails-to-deliver files; holders per quarter, usable 50 days after quarter end |
| `ins.py` | Insider features, routine / opportunistic (Cohen-Malloy-Pomorski), insider track record, clusters |
| `panel.py` | Monthly panel, one row per member and month-end, ~101,000 rows |
| `t1.py`, `t2.py`, `verdict.py` | T1 one signal at a time, T2 event studies, T3 verdicts and weights |
| `comp.py`, `t5.py` | T4 composite, T5 cycle zones, A1 loss-risk score, T6 monthly portfolio |
| `t7.py`, `t7b.py`, `t7c.py` | T7 current LTI rules + composite (R1-R4), the R2 check with the quality gate on, the leg ablation |
| `export_app.py` | (Unused since Dec 2026: the app no longer reads a score.) Wrote `app/data/r31_composite.json` (monthly member scores + the member distributions the app needs to score any stock) |
| `score_any.py` | Round 32: the score for ANY stock, ranked against members (reference for `app/lib/engine/score32.js`); `check` mode compares it with the panel |
| `parity_fixtures.py` | Inputs + expected output for the app parity test `app/test/score32.parity.mjs` |
| `t8.py` | Round 32 T8: the R2 filter on 1,735 non-S&P stocks |
| `results/` | Every table that the report quotes |
