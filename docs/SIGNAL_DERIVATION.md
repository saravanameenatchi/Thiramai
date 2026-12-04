# Signal Derivation, Data Verification & Architecture Reference (LTI v2 + Round 38)

A single-source technical reference explaining **how every signal, score, Wyckoff VSA confluence rule, and percentage is derived**, **how multi-source data verification prevents bad quotes/numbers**, and **what the 38 rounds of backtests (capped `< 500` stocks from Round 38+) actually proved**.

---

## 1. End-to-End Application Flow

```
Yahoo Finance (Primary OHLCV) ──┐
                                ├─▶ Multi-Source Price Verification (app/lib/data/stooq.js)
Stooq Free CSV (Backup OHLCV)  ──┘     • Cross-checks latest completed close (flags >1.5% diff as MISMATCH)
                                       • Auto-falls back to Stooq if Yahoo fails / HTTP 429
                                       • Never assumes VERIFIED if backup is unreachable (-> UNVERIFIED)

SEC EDGAR XBRL 10-K (Primary) ──┐
                                ├─▶ Strict Fundamentals Engine (app/lib/engine/fundamentals.js)
Yahoo Annual Statements (2nd)  ──┘     • Point-in-time: filing usable only from filed_date + 1 day
                                       • Cross-checks Rev, NI, Assets, Equity, CFO (>10% diff flagged)
                                       • Zero assumptions: missing items stay n/a (never 0, never auto-pass)

SPY / ^GSPC / Stooq SPY       ───▶ Market Regime Engine (UNKNOWN if all 3 fail -> blocks new BUYs)
                                         │
                                         ▼
                       LTI v2 State Machine (app/lib/engine/lti.js)
                       Parity-checked with pine/long_term_investor_v2.pine
                                         │
                                         ▼
             Chart + Dashboard Table + Watchlist + Real-Time Priority % + Optional AI Check
```

---

## 2. Exact Signal Derivation Formulas

All signals are evaluated on the **daily close** (split-adjusted, non-dividend-adjusted, matching TradingView). Act at the **next open** (Round 26 confirmed next-open fills match close fills). Unfinished intraday bars are marked `provisional`.

### A. Market Regime (`regimeOk`)
- **Primary ON/OFF:** SPY vs its `SMA(200)`.
  - Turns **OFF** after `3` consecutive closes `> 2.0%` below `SMA(200)`.
  - Turns **ON** when SPY closes above `SMA(200)`.
- **Early ON — O'Neil Follow-Through Day (`ftdOn`, Round 12):**
  - Activates after SPY drops `≥ 7.0%` below its 252-day closing high.
  - Day 1 = first up close after the rally low. From Day `4+`, a close up `≥ 1.25%` on higher volume than the prior day turns the regime **ON** early. Resets OFF if SPY undercuts the rally low.
- **Zero-assumption rule:** If `SPY`, `^GSPC`, and `Stooq:SPY` are all unavailable, regime is **UNKNOWN** and all new BUYs are blocked.

### B. Stock Trend Template (`trendOk`)
All 4 conditions must hold on the daily close:
1. `close > SMA(200)`
2. `SMA(50) > SMA(200)`
3. `SMA(200) > SMA(200)[20]` (200-day average rising over 20 trading days)
4. `close >= 0.75 × highest(high, 252)` (within 25% of 52-week high)

### C. 16-Point Quality Gate (`qualOk`) & Stay-Away (`qBad`)
Each check counts **only when its inputs exist** (`totalPts / totalMax`; missing inputs are excluded from both numerator and denominator — never assumed 0):
- **Core Business Quality (8 of 12 business points, price-independent):**
  1. Gross Profitability (`GP / Assets`): `> 30%` = 2 pts, `> 20%` = 1 pt (Novy-Marx).
  2. Cash Flow Quality: `FCF > 0` (1 pt, requires explicit CapEx) + `CFO > Net Income` (1 pt).
  3. Shareholder Yield / Buybacks (`Shares_t / Shares_{t-1}`): `≤ 0.98` = 2 pts, `≤ 1.00` = 1 pt (Round 31 #1 surviving factor).
  4. Balance-Sheet Safety: `Altman Z > 1.8` (or fallback `0 ≤ D/E < 1.5`) = 1 pt.
  5. Revenue Growth YoY `> 5%` = 1 pt.
  6. Piotroski F-Score `≥ 7` = 1 pt (strict: all 9 tests must have finite inputs; prior-year ROA uses `PP.ta`, never `P.ta`).
- **Value & Growth Checks (4 business points):**
  7. Asset Growth YoY `< 20%` = 1 pt.
  8. Earnings Yield (`EPS / close > 4%`) = 1 pt + FCF Yield (`FCF / mcap > 4%`) = 1 pt.
- **Price Checks (4 points):**
  9. `12-1m Momentum > SPY 12-1m Momentum` = 2 pts.
  10. `close > SMA(200)` = 1 pt.
  11. `252d Volatility < 1.5 × SPY 252d Volatility` = 1 pt.
- **Passing the gate (`qualOk`):** `score ≥ 50%` (Round 40 default; configurable via `entryThr`) **OR** `Momentum Leader` (12-1m momentum beats SPY, within `10%` of 52w high, `coreScore ≥ 50%`) **OR** `Low Data` (`< 6` of 12 business points available, e.g. ETFs / IFRS / new listings).
- **Stay-Away / Quality Exit (`qBad`):** `!lowData && coreScore < 40%`.
  - *(Note on Piotroski parity: `fundamentals.js` matches `qscore.py` `roaP = P.ni / P.ta`, verified 0-diff in Red-Team audit.)*

### D. Wyckoff Risk Phase & Optional VSA Confluence (`wy`, `wyBlock`, `useWyTrail`, `useWyConf`)
Four-state machine (`1 = ACCUMULATION`, `2 = MARKUP`, `3 = DISTRIBUTION`, `4 = MARKDOWN`):
- `wyBlock = (wy === 3 || wy === 4)` blocks new `SETUP`s, `BUY`s, `BUY ½`s, and `ADD`s.
- **Distribution / Markdown Trail Tightening (`useWyTrail = true`, Round 39 default):** While holding an open position (`state === 2`), entering `DISTRIBUTION (wy === 3)` or `MARKDOWN (wy === 4)` tightens the trailing stop from `10×ATR(20)` to **`5×ATR(20)`** (`wyTrailMult`), closing the gap where Distribution blocked new buys but was ignored on open winners.
- **Optional Round 38 VSA Confluence (`useWyConf = false` by default):** Off by default after Round 39 showed the stepping-stone re-anchor caused late top-tick whipsaws (e.g. `ZS`) and halved K=10 TEST returns; still available as an opt-in toggle in Inputs.

### A. Signal Engine Modes (`engineMode` — Round 42 Blind 495-Stock Validated)
Selectable in **Inputs → Engine mode**:
1. **`Weinstein + VCP + Wyckoff` (Default — `A7`, passed blind `SPA p = 0.044`, `PBO = 0.196` across 495 fresh stocks + beat `SPY` on `U478`):**
   - **Trend / Stage 2 Gate (`trendOk`):** Classic Trend Template (`close > SMA50 > rising SMA200` & within `25%` of 52w high) **OR** **Stan Weinstein Stage 2 Early Turn** (`close > SMA50 > rising SMA150`, `RS > SMA(RS, 50)`, `close > SMA200`, `SPY 21d vol ≤ 35%`).
   - **Entry:** Immediate full `BUY` on pullback dip or **Minervini VCP breakout**, or full `BUY` after **`10` bars** (`timeoutAct = 'Buy full'`).
   - **Anti-Whipsaw Initial Stop:** **`max(entry - 4.5×ATR(20), entry × 0.82)`**, ratcheted by `10×ATR(20)` trail + month-end `SMA(200) - 2%` + Wyckoff `DISTRIBUTION / MARKDOWN` veto.
2. **`Supertrend + Wyckoff` (`A2` — `12.60%` CAGR on 495 fresh stocks, `+47.8%` on 1Y 200-stock):**
   - Enters on bullish `ATR(10, 4.0)` Supertrend above `SMA50 > SMA200` when Quality, SPY Regime, and Wyckoff pass; ratchets stop along the Supertrend lower band and exits cleanly when Supertrend flips bearish.
3. **`Classic 8787` (`CUR`):**
   - Original rules (`entryThr` configurable, `3.0×ATR` / `15%` initial stop, 20-bar `BUY ½` starter timeout, no Weinstein/VCP).

### F. Exit Rules (`SELL`)
Any of three triggers exits the position at the next open:
1. **`SELL STOP` (daily):** Close below `stopLvl`, where initial stop = `max(entry - 3×ATR(20), entry × 0.85)`, ratcheted daily to `max(stopLvl, highestClose - 10×ATR(20))` (optional `useWyTrail` drawdown dial tightens to `5×ATR` in Distribution/Markdown; OFF by default).
2. **`SELL TREND` (month-end close only, Round 12):** Close `> 2%` below `SMA(200)`, OR `2` consecutive closes below `SMA(200)`.
3. **`SELL SCORE` (daily):** `coreScore < 40%` for `5` consecutive closes (skipped when `lowData`).
- **Index / ETF Mode (Round 14):** ETFs and indices use ONLY the Faber 10-month SMA checked at month-end (`BUY` above, `SELL 10-MONTH` below).

---

## 3. Real-Time Priority % & Suggested Sizing (Complementary Layers)

Because real investors hold **10–15 stocks** rather than all 70+ simultaneous signals, Round 37 (`tools/audit/r37.mjs`) tested 10 orthogonal tie-breakers, sector caps, volatility sizing, and market breadth across 1,124 stocks (2008–2026) using the exact production JS engine:

| Real-Time Metric in App | Formula | Status & Evidence |
|---|---|---|
| **Priority (4-factor rank) %** | Equal-weight z-average of **Buybacks** (`(1-shChg)/0.04`), **OBV Acc** (`obvAcc/0.4`), **Quality** (`(score-0.5)×4`), and **Low Loss-Risk** (`(lrisk+0.75)/0.4`), skipping `n/a` legs, mapped to `0–100%` | **Informational 10-slot tie-breaker.** Combines all 4 Round 37 winners (`R_BUYB`, `R_OBV`, `R_QUAL`, `R_LRISK`). Lifted `K=10` CAGR (`2012–26`) from `10.46% → 12.27%` at `entryThr = 0.65`, and **`13.71%` (TEST `+11.69%` vs SPY `10.22%`)** at `entryThr = 0.50`. Never silently blocks signals. |
| **Suggested Size %** | `min(100%, 2% / ATR(20)%)` | **Drawdown dial (Rounds 29 & 37).** Cuts worst drawdowns by `7–14 pts` (DEV `-32.6% → -19.0%`) at a CAGR cost. |
| **Growth-Stock Early-Markup Setting (`entryThr = 0.50`)** | Set `Setup needs score ≥ 0.50` in `⚙ Inputs` (persisted across ports via `/api/prefs`) | **Optional high-return setting.** Prevents value/low-vol checks from locking out high-growth compounders (`CRWD` `$168.86` early-Markup buy vs `$213.90`/`$263.01` late whipsaws at `0.65`); best used **together** with `Priority %` ranking. |

---

## 4. Multi-Source Data Verification Rules (Zero Assumptions)

1. **Prices (`app/lib/data/yahoo.js` + `app/lib/data/stooq.js`):**
   - Primary: Yahoo Finance daily chart API (15-min cache).
   - Backup & Cross-Check: Stooq free daily CSV (30-min cache).
   - On every chart analysis (`analyze()`), the latest **completed** daily close is compared between Yahoo and Stooq:
     - `diff ≤ 1.5%` → **`VERIFIED`**
     - `diff > 1.5%` → **`MISMATCH`** (loud warning: check for unadjusted split or corrupted quote before placing real orders)
     - Backup unreachable / offline → **`UNVERIFIED`** (never falsely claims verified)
   - If Yahoo fails (e.g. HTTP 429), the app automatically falls back to Stooq with a warning.
2. **Fundamentals (`app/lib/engine/fundamentals.js`):**
   - Primary: SEC EDGAR XBRL `companyfacts` (as-reported, usable `filed + 1 day`).
   - Secondary: Yahoo annual statements for the same fiscal year.
   - Whenever **both** sources report `rev`, `ni`, `ta`, `equity`, or `cfo` (`> $1M`) and disagree by **`> 10%`**, the app flags a `SEC vs Yahoo fundamental mismatch` warning while keeping SEC's as-reported figure.
   - Missing inputs stay `n/a` (never `0`). Piotroski F-score requires all 9 inputs including 2-year-prior assets (`PP.ta`) for prior-year ROA.
