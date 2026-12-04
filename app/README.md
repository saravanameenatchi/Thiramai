# LTI Chart: run the Long-Term Investor v2 indicator locally

A TradingView-style chart that runs the rules of `pine/long_term_investor_v2.pine` on **free public data**, so you can
analyse signals without TradingView's limits on running Pine scripts.

```bash
cd app
npm install        # only needed once; the chart library is also vendored in public/vendor
npm start          # http://127.0.0.1:8686   (PORT=9000 npm start to change it)
```

Needs Node 20+. Type a symbol (`/` focuses the search box), or open `http://127.0.0.1:8686/#NVDA`.

## What you get

- **Chart** (TradingView's open-source Lightweight Charts): candles, volume, SMA 50 / SMA 200, the ratcheting stop,
  the index-mode 10-month level, RSI 14 + RSI 2 pane, Wyckoff phase ribbon, armed (blue) / stay-away (red) shading,
  unfilled-gap boxes, support / resistance levels and the **WATCH** line (the price that would fire the next buy).
- **Signal markers** exactly as in the Pine script: SETUP, BUY, BUY ½, ADD, SELL (STOP / TREND / SCORE / 10-MONTH),
  setup cancelled, Wyckoff events (SOS, SOW, Spring, Upthrust, climaxes). Hover a bar or click a marker for the full
  explanation; the **Signals** tab lists them all, click to jump there, with a simple closed-trade summary.
- **Analysis tab**: the same dashboard as the Pine table: NOW / Don't own it / Own it / WATCH, quality score and data
  coverage, momentum leader, market regime (SPY, with follow-through days), Wyckoff phase, trend template, pullback
  zone, RSI, VIX. "Show every score component" adds the 8 business checks.
- **Watchlist tab**: scan many symbols and see each one's NOW state, phase and score. Group chips (for example Long-term, Swing) let you segregate the list. A symbol can sit in several groups: use the ＋ in the Group column to add it to another group, and the × on a group tag to take it out. ✕ at the end of a row removes it from the current group only (in All: from the watchlist and every group).
- **AI research tab**: press **Run AI research** to send today's BUY / ADD picks to a small team of Claude agents (one per pick with web search, then a lead agent that ranks them). Needs `ANTHROPIC_API_KEY` (or `ant auth login`) when the server starts; model `claude-opus-5-5` (override with `LTI_AI_MODEL`). It runs only when you press the button, costs API credit, and is not backtested. Recommended picks go to a separate **AI picks** list.
- **Research score removed (Dec 2026, user decision)**: the round 31-32 S&P 500 research score (monthly file, live score, ★ Score button, "score: no buy" filter) is no longer part of the app. BUY / ADD depend only on the LTI rules. The study itself stays in `docs/SP500_SIGNAL_RESEARCH.md` and `tools/sp500/`.
- **Leader zone %** (chart toolbar): quick field for the momentum-leader "stay valid while armed / buying" zone (default 10 = old rule). Raise it (15-20) if pullback triggers keep cancelling a leader's setup (CAKE, Nov 2026); the chart re-runs at once. A new SETUP still uses the "within %" input.
- **Inputs** (top right): every input of the Pine indicator, stored in the browser and applied by re-running the engine.

## Data sources (all free, no API key)

| What | Source | Notes |
|---|---|---|
| Daily prices, splits, instrument type | Yahoo Finance public chart API | Unofficial: it can throttle (HTTP 429) or change. Requests are spaced out, cached for 15 min, and a stale cache is used if Yahoo fails. Set `YAHOO_USER_AGENT` to change the header. |
| Fundamentals (quality score) | SEC EDGAR XBRL `companyfacts` (annual 10-K / 20-F / 40-F) | Public domain. Set `SEC_USER_AGENT="YourApp you@example.com"` (SEC's fair-access policy asks for a contact); the built-in default is a placeholder. Cached 3 days. |
| Market regime, momentum, volatility | SPY via the same Yahoo API; VIX (`^VIX`) for context | |
| Offline / fallback | `LTI_LOCAL_DIR=/path` with `SYMBOL.json` (saved Yahoo response) or `SYMBOL.csv` (`date,open,high,low,close,volume`) | `LTI_OFFLINE=1` never touches the network for prices. |

Prices are **split-adjusted, not dividend-adjusted**, the same as a default TradingView chart. (The Python replica in
`tools/backtest` uses dividend-adjusted prices by default; set `LTI_ADJ=0` there to match.)

## How it differs from TradingView

- Fundamentals come from SEC filings, not TradingView's `request.financial`. Gross profit, cash flow, shares, EPS,
  revenue and assets are the same reported figures; **Altman Z and Piotroski F are recomputed** from the filings
  (the same method the backtests used), so a score can differ by a point or two from TradingView's.
- **IFRS filers and ETFs** have no US-GAAP data (as the Pine script already treats them): "LOW DATA", price rules decide.
- The put/call ratio row (`USI:PCCE`) is omitted: there is no free source.
- Pine's on-chart label styling is replaced by markers + a side panel. The signals themselves are the same.
- Daily timeframe only, like the indicator. The last bar is provisional until the close (the status bar says so).

## Layout

```
app/
  server.js                 local HTTP server (127.0.0.1 only; one dependency, @anthropic-ai/sdk, for the AI tab)
  lib/engine/lti.js         JavaScript port of the Pine state machine (the part to keep in sync with the .pine file)
  lib/engine/fundamentals.js  SEC facts -> 16-point quality score (port of tools/backtest/qscore.py)
  lib/engine/ta.js          Pine-compatible SMA / RMA / RSI / ATR / stdev / pivots
  lib/data/                 Yahoo, SEC, local-file providers and a disk cache (.cache/, git-ignored)
  lib/analyze.js            fetch -> engine -> JSON for the UI and the scanner
  public/                   the web UI (vendor/ = Lightweight Charts, Apache-2.0)
  test/                     unit, property and server tests, UI smoke test, parity tools
```

## Tests

```bash
npm test                      # 33 tests: indicator maths, fundamentals, state-machine properties, no look-ahead, server
node test/ui-smoke.mjs        # drives headless Chrome through the UI against a running server; saves screenshots
```

### Parity with the Python replica and with TradingView-era results

`test/parity/` compares the JS engine with `tools/backtest` (the replica the backtest rounds used):

```bash
bash tools/backtest/fetch_all.sh /tmp/bt            # unpack cached prices / SEC data (no network)
python3 app/test/parity/dump_oracle.py /tmp/bt /tmp/oracle.json AAPL MSFT NVDA   # needs pandas + numpy
LTI_ADJ=0 node app/test/parity/compare.mjs /tmp/bt /tmp/oracle.json
```

Result (Nov 2026, 70 stocks, 2007-2026): the quality score matches on **every bar** (0 differences in ~330,000 bars), and
**99% of BUY / SELL events are identical**. The remaining differences are understood and are not rule differences:
the replica's loop starts at bar 260 (only a stock's very first trade differs), and when a holiday hides the month-end
the Pine script checks on the first bar of the next month (as its comments say) while the replica uses the last bar
present (e.g. Memorial Day 2010). Live check against `docs/scans/2026-11-28_early_stage_buys.md`: all 10 BUY dates and
9 of 10 stop levels match (the 10th is a dividend-adjusted price in that document).

## Keeping it in sync with the Pine file

`pine/long_term_investor_v2.pine` stays the source of truth. After changing a rule there, make the same change in
`lib/engine/lti.js` (the code follows the Pine file's order of evaluation, section by section), add the input to
`DEFAULTS` and to the settings form in `public/app.js`, and run `npm test` plus the parity check.

Not investment advice. Educational tool; free data can be wrong or late.
