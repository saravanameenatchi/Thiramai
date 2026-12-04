# The user's own prior backtest evidence (repo /home/user/demo, rounds 1-33)

Scope: local files only. Every citation is a repo path with line numbers (paths are relative to `/home/user/demo`).
Main sources: `docs/RESEARCH.md` (all rounds), `docs/SP500_SIGNAL_RESEARCH.md` (round 31), `docs/AUDIT_2026-12.md`
(round 28), `tools/audit/PREREG.md` (rounds 28-30 plans and results), `tools/sp500/results/t2_*.log` (event tables),
`.claude/skills/*/SKILL.md`, `README.md`.

Universes used throughout: U40 (40 hand-picked large caps), U330 (330 stocks, 11 sectors), U3 (444 fresh stocks),
U4 (310 fresh stocks from round 10), U5 (1,286 random SEC tickers, round 28), and point-in-time S&P 500 members
2006-2026 (round 31) — [lti-indicator SKILL.md:90](.claude/skills/lti-indicator/SKILL.md), [AUDIT_2026-12.md:16-19](docs/AUDIT_2026-12.md), [SP500_SIGNAL_RESEARCH.md:33](docs/SP500_SIGNAL_RESEARCH.md).

---

## Q1. Wyckoff structure / event tests (phases, spring, UTAD/upthrust, SOS, LPS/backup, climax)

### Takeaway
Every Wyckoff test in the repo failed to add return. The phase veto is worth about −0.4 to +0.3 pts/yr either way (its main benefit is ~2 pts less drawdown on U330); spring and SOS events are noise on S&P 500 members; spring and SOS-backup entries cut return; a selling climax gives big average rebounds but 40-56% fall 20%+ further. Markdown phase reliably predicts **risk** (more 20%+ losers), not return. Wyckoff stays a buy-veto only, never a buy trigger.

### Cited Findings
- **How the repo's Wyckoff engine works:** a moving-average and 40-bar breakout state machine, "not a Wyckoff structure detector". Markup → Distribution: 32% by one close below the SMA 200, 68% by the volume rule. No BC/AR/ST/UTAD ranges, no fixed support/resistance (range = rolling 40-bar high/low), no effort-vs-result test; Spring, UT, BC?, SC? are labels only — [docs/RESEARCH.md:960](docs/RESEARCH.md). Phase rules (SOS = close above 40-bar range high on ≥1.5× volume; SOW = close below range low on ≥1.5× volume; Distribution via close < 50 SMA with 20-bar down-volume > 1.3× up-volume after a 52w high) — [docs/RESEARCH.md:101-110](docs/RESEARCH.md).
- Stated evidence basis: "no peer-reviewed out-of-sample test" of Wyckoff phases, springs or upthrusts exists (vendor numbers only); hence used only as a veto that removes buys — [docs/RESEARCH.md:110](docs/RESEARCH.md), [docs/RESEARCH.md:961](docs/RESEARCH.md), [docs/RESEARCH.md:851](docs/RESEARCH.md).
- **Round 3 (444 fresh + 330 + 40 stocks, 2008-2026), "No Wyckoff veto":** 7.3/−38 vs cur 7.6/−38 (U3), 7.3/−38 vs 7.5/−39 (U330), 15.9/−26 vs 15.5/−26 (U40) CAGR%/maxDD%. Not adopted. Sector note: veto "helps most in boom-bust energy names" — [docs/RESEARCH.md:251-254](docs/RESEARCH.md), [docs/RESEARCH.md:288](docs/RESEARCH.md).
- **Round 4 Wyckoff exits (814 stocks):** Markdown exit 15.4/−24.2, 7.3/−37.3, 7.1/−36.9 (U40/U330/U3) — rejected. Distribution exit (± SMA 50) 11.6/−24.9, 6.0/−34.1, 5.9/−43.3 — rejected; "40-47% of these exits were bought back higher within 60 days"; Distribution exits "lose about 1.2 points of CAGR a year" — [docs/RESEARCH.md:318-325](docs/RESEARCH.md).
- **Round 10:** faster Wyckoff Distribution → Markup re-entry (18.6/−21/1.13; 7.5/−35/0.55; 10.4/−34/0.72; 13.1/−35/0.84) and a 2%/2-close buffer before Distribution — both rejected — [docs/RESEARCH.md:485](docs/RESEARCH.md), [docs/RESEARCH.md:493-495](docs/RESEARCH.md).
- **Rounds 19-20:** BCX = Wyckoff distribution day (vol ≥ 2.5×, near 52w high, down close) caps position at 0.5 — "Failed everywhere: CAGR −0.3 to −0.6 pt" — [docs/RESEARCH.md:857](docs/RESEARCH.md).
- **Round 24 Wyckoff red-team (1,124 stocks, U40/U330/U3/U4, 2012-01 to 27 Nov 2026, all variants pre-written in script header), CAGR change vs CUR:** W_OFF (no veto) −0.25/−0.37/−0.03/+0.30, max DD −0.7/−2.0/−0.1/−0.4 → fail; W_MKDN, W_DIST, W_NOSMA, W_NOVOL, WY_MDEXIT fail; WY_FROZEN (fixed ice/creek, volume-confirmed exit) +0.70/−0.07/−0.01/+0.68, Sharpe +0.035/−0.006/−0.005/+0.035 → fail, "closest"; WY_CHURN (upthrust/churning bar at a high blocks 20 bars) +0.07/+0.14/−0.07/+0.21 → fail; WY_UDV50, WY_NOSUPPLY (no pullback buy on heavy-volume down bar) +0.35/−0.02/−0.23/−0.38 → fail; W_SOW200 → fail. Only a one-bar bug fix (W_FIX1) adopted as code fix — [docs/RESEARCH.md:953-982](docs/RESEARCH.md). Verdict: "Treat the phase names as labels for a trend / breakout filter, not as a pattern prediction" — [docs/RESEARCH.md:982](docs/RESEARCH.md).
- **Round 29 Wyckoff entries (DEV 2012-18, 1,528 entries; 60 seeds), pre-registered:** W1 spring entry (low below prior 40-bar low, close back above it, close in upper half of bar) — DEV pooled −1.8, DEV 10-pos −6.0, VAL pooled −1.8, VAL 10-pos −2.5 pts/yr → fail. W2 backup after SOS (within 30 bars of a close above prior 40-bar high on > 1.5× volume, pullback trigger with 3-day volume below average and close above old high) — −0.6 / −3.0 / +0.3 / −2.6 → fail. "The two Wyckoff entries fire rarely (238 and 528 entries vs 1,528 on DEV) and earn less" — [docs/RESEARCH.md:1101-1102](docs/RESEARCH.md), [docs/RESEARCH.md:1111](docs/RESEARCH.md); definitions [tools/audit/PREREG.md:131-132](tools/audit/PREREG.md); result [tools/audit/PREREG.md:150](tools/audit/PREREG.md).
- **Round 31 event study, S&P 500 members (excess 12-month return over all members, % that beat):** spring (new 40-bar low, close back inside, 1.5× vol) DEV +0.2%/47%, VAL +1.6%/48%, TEST −0.3%/46% → Noise. Sign of strength (close above 40-bar high on 1.5× vol) +0.2%/46%, −0.5%/46%, +4.0%/48% → Noise. Selling climax (52w low on 2.5× vol) +7.0%/45%, +14.9%/55%, +0.8%/48% → "Big average from a few rebounds: 40-56% fell 20%+ below the climax-day close within a year". Engine enters Markup / Distribution: −0.3%/−0.3%, −2.6%/−2.3%, +0.8%/−1.3% → Noise — [docs/SP500_SIGNAL_RESEARCH.md:89-98](docs/SP500_SIGNAL_RESEARCH.md). Event counts (n12): spring 8,510 DEV / 4,026 TEST; SOS 11,291 / 4,539; SC 1,577 / 944 — [tools/sp500/results/t2_devval.log:3-4,10](tools/sp500/results/t2_devval.log), [tools/sp500/results/t2_test.log:3-4,10](tools/sp500/results/t2_test.log).
- **Round 31 phase as a ranking signal:** IC DEV −0.9, VAL +0.5, TEST +4.1 → weight 0 ("Flipped for return"). "Markdown had the most 20%+ losers in all three periods (18.6 / 13.3 / 14.8% vs Markup 9.2 / 10.5 / 10.4%)" — [docs/SP500_SIGNAL_RESEARCH.md:80](docs/SP500_SIGNAL_RESEARCH.md); skill: Wyckoff Markdown/DECLINE ≈ 1.5-2× big-loss rate — [stock-signal-research SKILL.md:34-35](.claude/skills/stock-signal-research/SKILL.md).
- **Selling Climax bottom entries (40 large caps, 2006-2026, 167 SC? events):** SC? day median 12m +15.4%, 69% up, 41% fell another 20%+ in 6m; Markdown → Accumulation (close above 50 SMA) +17.7%, 77%, 23%; first MARKUP +16.5%, 71%, 19%. SC? low held within 5% for 12 months only 25% of the time — [docs/RESEARCH.md:148-163](docs/RESEARCH.md).
- **Round 5 (fresh 444, 2,250 SC? episodes):** SC? day close 60% up, +11.3%, 49% fell 20%+, 86% closed below SC? low within 12m; close above bounce high (AR) 59% / +9.1% / 37%; current EARLY BUY ⅓ 64% / +12.7% / 40%. "No trigger passed." "The first panic low was undercut within a year 86% of the time" — [docs/RESEARCH.md:350-364](docs/RESEARCH.md).
- **Round 27:** EARLY BUY ⅓ as model position (E3) CAGR −2.5/−2.0/−2.4/−3.7 → fail; TURN (core ≥ 60%, SC? within 250 bars, phase MARKUP) −0.37/+0.63/−0.04/+0.24 → fail (closest) — [docs/RESEARCH.md:1045-1059](docs/RESEARCH.md).
- **Round 22 (rival pattern systems):** Weinstein stage 2, Turtle 55/20, Minervini template, 52w high — all fail as standalone/filters; "CUR&anything −1 to −6 … a filter removes the winners". Post-hoc CUR|WEINV passed only as an amendment after seeing results; "Status: not in the app" — [docs/RESEARCH.md:897-921](docs/RESEARCH.md).

### Inferences
- The repo has never tested a genuine Wyckoff structure detector (BC/AR/ST/UTAD/LPS ranges with fixed support/resistance); its own red-team says so. UTAD and LPS as such were never tested; the nearest proxies are WY_CHURN (upthrust/churn block, fail) and W2 (backup after SOS ≈ LPS, fail).
- Across 4 separate test families (veto ablations, exits, entries, event studies) the consistent result is: Wyckoff labels work as a risk/avoid flag, not as a timing edge.

### Gaps
- No test of a canonical, range-based Wyckoff schematic (fixed trading range, UTAD, LPS, LPSY). No test of weekly-timeframe Wyckoff.

---

## Q2. Trend / regime filters (200/50 SMA, EMA, SPY regime, VIX, volatility, breadth)

### Takeaway
The SPY > 200-SMA regime filter is kept because it cuts drawdown (removing it raised CAGR slightly but deepened DD 9 pts); the trend template (close > SMA200, SMA50 > SMA200, SMA200 rising) is the SETUP base. Adopted add-ons: follow-through-day regime ON (round 12) and SPY 21-day vol > 35% "RISK OFF" warning (rounds 19-20). VIX itself was never backtested in-repo; it is display-only based on an external study. Breadth, ZBT, SMH regime, death-cross exit, golden cross, EMA-based rules: not adopted.

### Cited Findings
- Current SETUP: close > SMA200, SMA50 > SMA200, SMA200 rising 20 bars, close within 25% of 52w high + SPY regime ON (SPY > 200 SMA; OFF after 3 closes > 2% below) or FTD — [lti-indicator SKILL.md:24](.claude/skills/lti-indicator/SKILL.md).
- **Round 3 "No SPY regime filter":** 8.1/−47 vs 7.6/−38 (U3), 8.2/−44 vs 7.5/−39 (U330), 15.9/−26 vs 15.5/−26 (U40) → not adopted "(much deeper drawdown)"; per stock, dropping the regime filter lost on ~75% of stocks — [docs/RESEARCH.md:255](docs/RESEARCH.md), [docs/RESEARCH.md:264](docs/RESEARCH.md). Earlier 40-stock tuning: removing Wyckoff veto or SPY regime "did not improve results" — [docs/RESEARCH.md:190](docs/RESEARCH.md).
- **Round 10:** SETUP without "SMA 200 rising" → 18.1/−20/1.11, 7.4/−35/0.54, 10.4/−33/0.73, 13.1/−35/0.84 → rejected; SELL when regime turns OFF → DD −26 (U3), −25 (U4) but cost 0.3-1.3 pts/yr → rejected as default — [docs/RESEARCH.md:484](docs/RESEARCH.md), [docs/RESEARCH.md:488](docs/RESEARCH.md), [docs/RESEARCH.md:501](docs/RESEARCH.md).
- **Round 12 G_FTD (follow-through day regime ON):** +0.92/+1.57/+0.20/+0.98 CAGR pts → PASS; adopted with month-end exit as A+G (+1.65/+2.38/+1.03/+1.59; U330 7.6 → 10.0% CAGR, DD −35.0 → −26.5) — [docs/RESEARCH.md:614-627](docs/RESEARCH.md), [docs/RESEARCH.md:651](docs/RESEARCH.md). Robust to FTD gain 1.0/1.5/1.7%, correction 5/10%: all within ±0.15 pt — [docs/RESEARCH.md:633-639](docs/RESEARCH.md).
- **Round 13 breadth:** H_THR thrust ≈ 0 effect; I_FILT (breadth ≥ 50% to buy) −0.60/−0.26/−0.08/−0.47 → fail — [docs/RESEARCH.md:688-698](docs/RESEARCH.md). **Round 18 ZBT:** no improvement — [docs/RESEARCH.md:843-847](docs/RESEARCH.md). **Round 15 SMH regime:** +0.1 pt only, regimes agree 96% of days; recommended no change — [docs/RESEARCH.md:765-779](docs/RESEARCH.md).
- **VIX:** never backtested in the repo. "VIX and put/call stay on the dashboard as context only. Buying when VIX > 30 did not beat a static allocation on a risk-adjusted basis: Elm Wealth reports a Sharpe ratio of 0.47 vs 0.50" — [docs/RESEARCH.md:79](docs/RESEARCH.md). Pine shows VIX > 30 "Panic", > 20 "Elevated" as text only — [pine/long_term_investor_v2.pine:459](pine/long_term_investor_v2.pine).
- **Volatility regime instead (rounds 19-20):** VOL35F (flat while SPY 21-day annualised vol > 35%) "PASSED all four universes and both semi sets": CAGR +0.0 to +0.9 pt, max DD 3.7-9.1 pts better on U330/U3/U4, win rate +1.0 to +1.6 pts. 2008 re-run: U330 8.5/−45.9 → 9.9/−28.0; U3 8.3/−47.0 → 10.4/−28.1; U4 11.5/−43.5 → 14.0/−27.0. Fires ~4% of days — [docs/RESEARCH.md:855-875](docs/RESEARCH.md). MREL (SPY vol > 1.5× median and SPY < SMA 50) failed (Sharpe up, CAGR −1.1 to −1.2) — [docs/RESEARCH.md:859](docs/RESEARCH.md).
- **Correction by audit (round 28):** RISK OFF to cash with 10 positions since 2012 "cost 0.2 to 2.1 pts a year on all five sets and did not reduce the worst drawdown"; stays a warning (markers only) — [docs/AUDIT_2026-12.md:107](docs/AUDIT_2026-12.md), [docs/AUDIT_2026-12.md:114-116](docs/AUDIT_2026-12.md).
- **50/200 crosses:** death-cross exit rejected in round 3 (7.5/−40, 7.8/−43, 15.6/−27) and is sector-dependent (helps utilities/REITs, hurts health care/materials) — [docs/RESEARCH.md:258](docs/RESEARCH.md), [docs/RESEARCH.md:289](docs/RESEARCH.md). "Hold while SMA 50 > SMA 200" on 40 stocks: 8.0%/−52.5% vs B&H 10.7%/−68.8% — [docs/RESEARCH.md:185-186](docs/RESEARCH.md). Round 31: golden cross IC −0.5/−0.6/+3.3 → weight 0; death-cross side had more 20%+ losers (17.6/13.8/14.2% vs 10.2/10.3/10.9%) — [docs/SP500_SIGNAL_RESEARCH.md:83](docs/SP500_SIGNAL_RESEARCH.md).
- **EMA:** only tested as "Close above 20 EMA" bottom trigger in round 5 (61% up, +11.1%, 46% fell 20%+) — did not pass — [docs/RESEARCH.md:355](docs/RESEARCH.md). No 50/200 EMA rule tested anywhere (grep).
- **Round 28 E1 earlier setup** (drop SMA50 > SMA200 and SMA200 rising): passed DEV/VAL, failed TEST (−0.6 to −1.8 pts on 3 of 4) — [tools/audit/PREREG.md:62](tools/audit/PREREG.md), [tools/audit/PREREG.md:97](tools/audit/PREREG.md).

### Inferences
- In this user's evidence, a SPY-200 regime + stock trend template is the stable core; a volatility (SPY realized vol) regime is the proven "fear" filter, whereas VIX thresholds are unvalidated in-repo.

### Gaps
- No in-repo backtest of VIX-level filters or EMA(50/200) vs SMA(50/200).

---

## Q3. Pullback entry (RSI) — including the proposed RSI(14) 40-45 band

### Takeaway
The adopted entry is a short-term oversold trigger in an uptrend — RSI(2) ≤ 10, or RSI(4) < 25, or 7-bar lowest close, with weak close IBS ≤ 0.25 and no gap > 5% — plus a 20-bar timeout starter (BUY ½). RSI(14) in a 40-45 pullback zone has **never been tested** in the repo. RSI(14) as a cross-sectional signal and "RSI(14) crossing up through 30" were noise on S&P 500 members. The swing version of the RSI(2) pullback had a real per-trade edge in DEV/VAL but failed the 2019-26 TEST.

### Cited Findings
- Current BUY trigger and BUY ½ timeout — [lti-indicator SKILL.md:26-27](.claude/skills/lti-indicator/SKILL.md). Literature basis: Connors RSI(2) "Nasdaq-100 stocks, 2006–2025: 64% win rate, profit factor 1.45 … as a standalone strategy it lags buy & hold"; "buying the dip beat buying the turn-up in 17 of 18 RSI zones"; dip-only buying lost to DCA in > 70% of 40-year periods (hence the timeout) — [docs/RESEARCH.md:91-97](docs/RESEARCH.md) (external sources, not repo tests).
- **Round 10:** no IBS filter 18.0/−22/1.09, 7.8/−36/0.56, 10.5/−32/0.72, 13.8/−35/0.87 → rejected; buy on SETUP bar at once 17.9/−20/1.10, 8.2/−32/0.59, 10.4/−33/0.73, 13.4/−35/0.86 → rejected; BUY ½ after 10 bars → rejected — [docs/RESEARCH.md:483-487](docs/RESEARCH.md).
- **Round 3:** full position instead of ½ starter 7.6/−39, 7.6/−40, 15.7/−26 → "no gain" — [docs/RESEARCH.md:252](docs/RESEARCH.md).
- **Round 29 F7 "wait for demand"** (after trigger, buy only on close above prior day's high within 5 bars): DEV pooled −0.1, DEV 10-pos −2.8, VAL −0.4/−0.4 → fail — [docs/RESEARCH.md:1097](docs/RESEARCH.md).
- **Round 28 swing rules (370 stocks DEV 2008-18; 754 other stocks VAL; TEST 2019-26):** best (SW8: close > SMA200, RSI(2) ≤ 10, quality gate, regime ON, limit 0.5 ATR below close): DEV +0.46%/trade, 67% winners, PF 1.41; VAL +0.43%; TEST +0.18 to +0.34%, interval includes zero → **failed**; 10-pos portfolio TEST 0.6-4.6%/yr, DD 24-30%. SW10 DEV: 2,958 trades, +0.58%, PF 1.46, t 7.0 — [docs/AUDIT_2026-12.md:85-96](docs/AUDIT_2026-12.md), [tools/audit/PREREG.md:31-35](tools/audit/PREREG.md), [tools/audit/PREREG.md:80-96](tools/audit/PREREG.md). SW1 (RSI(2) ≤ 10 above SMA 200, exit close > SMA 5 or 10 bars) DEV mean +0.18%, PF 1.16 — [tools/audit/PREREG.md:71](tools/audit/PREREG.md).
- **Round 31 (S&P 500 members):** RSI(14) as a ranking signal: "RSI(14), MACD histogram, ADX, Bollinger %B | −2.1 to +3.0 | −0.5 to +2.1 | 0 | −0.5 to +4.5 | Noise" — [docs/SP500_SIGNAL_RESEARCH.md:84](docs/SP500_SIGNAL_RESEARCH.md). RSI(14) crossing up through 30: +1.1% DEV, 0.0% VAL, −2.2% TEST → Noise — [docs/SP500_SIGNAL_RESEARCH.md:96](docs/SP500_SIGNAL_RESEARCH.md); n12 10,241 DEV, 6,066 TEST, TEST t12 −3.7 — [tools/sp500/results/t2_devval.log:7](tools/sp500/results/t2_devval.log), [tools/sp500/results/t2_test.log:7](tools/sp500/results/t2_test.log).
- Removed from v1: "RSI > 50 and MACD histogram > 0: these duplicate momentum" — [docs/RESEARCH.md:75](docs/RESEARCH.md).
- Pullback volume showed "no link to the losers" (round 29 diagnosis) — [docs/RESEARCH.md:1084](docs/RESEARCH.md).

### Inferences
- An RSI(14) 40-45 pullback zone is a different, slower trigger than the adopted RSI(2)/RSI(4)/7-bar-low; the repo's tests of slower/confirmation-style entries (F7, W2) tended to lose return, consistent with "buy the dip, not the turn-up".

### Gaps
- RSI(14) 40-45 pullback entry: untested in the repo.

---

## Q4. MACD (and other oscillators)

### Takeaway
MACD was tested only in round 31 (S&P 500 members 2006-2026) and was noise, both as a ranking signal (weight 0) and as an event (bullish cross below zero). It was deliberately removed from the v1 score as redundant with momentum. No MACD entry/exit rule in the trading system was ever backtested.

### Cited Findings
- MACD histogram / price (pre-set sign +) in the 50-signal test → weight 0, "Noise" — [tools/sp500/PREREG.md:51-53](tools/sp500/PREREG.md), [docs/SP500_SIGNAL_RESEARCH.md:84](docs/SP500_SIGNAL_RESEARCH.md); summary "Everything else, including momentum, value, Piotroski, Wyckoff phase, golden cross, RSI and MACD, flipped sign between periods" — [docs/SP500_SIGNAL_RESEARCH.md:13](docs/SP500_SIGNAL_RESEARCH.md).
- MACD bullish cross below zero: excess 12m +0.2% DEV, +0.1% VAL, −1.1% TEST → Noise — [docs/SP500_SIGNAL_RESEARCH.md:97](docs/SP500_SIGNAL_RESEARCH.md); n12 21,281 DEV, 11,168 TEST, win12 47.6% / 44.5%, TEST t12 −2.2 — [tools/sp500/results/t2_devval.log:8](tools/sp500/results/t2_devval.log), [tools/sp500/results/t2_test.log:8](tools/sp500/results/t2_test.log).
- Skill weight table puts RSI, MACD, ADX, Bollinger, golden cross, volume measures at "0 for return … Do not cite as a reason to buy" — [stock-signal-research SKILL.md:29](.claude/skills/stock-signal-research/SKILL.md).
- Bollinger "buy the lower band" worked in DEV (t 2.7) and reversed after — [docs/SP500_SIGNAL_RESEARCH.md:84](docs/SP500_SIGNAL_RESEARCH.md).

### Inferences
- Adding MACD confluence is not supported by the user's own data; it would be a new, pre-registered test.

### Gaps
- MACD as a confirmation filter on the LTI pullback entry: untested.

---

## Q5. Volume and anchored VWAP

### Takeaway
A volume minimum on buy days does not help; ≥2× volume on bottom (EARLY) buys is actually weaker; volume-based Wyckoff refinements (up/down volume, no-supply, churn) failed; OBV-rising-faster-than-price is the only volume measure that held weakly (weight ½, context only). VWAP / anchored VWAP appears nowhere in the repo (untested).

### Cited Findings
- **Volume on buy days (814 stocks):** pullback BUY % up after 6m by volume band <0.7× / 0.7-1× / 1-1.5× / 1.5-2× / ≥2×: 61/61, 62/62, 62/63, 62/62, 63/63 (U3/U330) → "A volume minimum does not improve buy signals." EARLY BUY ⅓ on ≥2×: 57/54% up, median 7/4% vs 11-14% in other bands → caution flag, not filter; not seen on U40 (n = 31) — [docs/RESEARCH.md:329-341](docs/RESEARCH.md). Skill: "Rejected: … volume minimum on buys" — [lti-indicator SKILL.md:48](.claude/skills/lti-indicator/SKILL.md).
- 52w-high breakout volume variants (1.2×/1.5×/2×) all within ±0.5% CAGR of each other — [docs/RESEARCH.md:189](docs/RESEARCH.md). Breakout entry reverted (failed 330 sample) — [docs/RESEARCH.md:232](docs/RESEARCH.md), [docs/RESEARCH.md:260](docs/RESEARCH.md).
- Round 24: W_NOVOL, WY_UDV50, WY_NOSUPPLY, WY_CHURN all failed — [docs/RESEARCH.md:973-978](docs/RESEARCH.md).
- Round 31: OBV rising faster than price IC +2.0/+1.4/+1.0 → weight ½ "Weak, but held in all three"; up/down volume, Chaikin money flow, volume dry-up −1.1 to +0.8 / −2.4 to +2.0 / +1.6 to +5.0 → "Noise / flipped" — [docs/SP500_SIGNAL_RESEARCH.md:81-82](docs/SP500_SIGNAL_RESEARCH.md).
- v1 removed CMF, OBV vs SMA, up/down volume: "no peer-reviewed evidence that they help pick stocks" — [docs/RESEARCH.md:74](docs/RESEARCH.md).
- Round 30 cup-with-handle breakout on ≥1.4× volume vs plain breakout: −0.7 (DEV), −1.1 (VAL), −2.7/−0.6/−0.2/−0.1 (TEST), +0.7 (U5) pts, none significant; fakeouts 42-57%; CH2 (no volume check) also failed — [docs/RESEARCH.md:1139-1150](docs/RESEARCH.md).
- VWAP: grep of all .md/.py/.pine/.js files for "vwap"/"anchored" returned no matches (searched this session).

### Gaps
- Anchored VWAP (from swing low, earnings, SC or spring) — completely untested in the repo.

---

## Q6. ATR stops and trailing exits (ATR trail, 50-day / 200-day MA exits)

### Takeaway
Adopted: initial stop entry − 3×ATR(20) capped at 15%, trailing stop = highest close − 10×ATR, trend exit when close > 2% below SMA200 or 2 closes below, checked only at month-end (stops stay daily). Tighter trails (5×, 6×, 8×ATR), 2×ATR initial stops, break-even stops, time stops, 50-day-MA trims and death-cross exits all failed. Wide stops let a holding fall 25-30% before SELL.

### Cited Findings
- Current SELL rule — [lti-indicator SKILL.md:30](.claude/skills/lti-indicator/SKILL.md).
- **Rounds 1-2:** 40 stocks: 5×ATR, 3%/3d 3.3%/−35.5%; 8×ATR 4.9%/−39.5%; 10×ATR, 5%/5d 5.7%/−40.8%; death cross exit 6.2%/−42.5%; B&H 10.7%/−68.8% — [docs/RESEARCH.md:178-186](docs/RESEARCH.md). 330 stocks: old 5×ATR 4.7%/−36.2%/0.38 vs 10×ATR 5.6%/−35.5%/0.41; own-all 10.1%/−52.7%/0.53 → "Wider trailing stop (10×ATR): kept" — [docs/RESEARCH.md:212-233](docs/RESEARCH.md). Literature basis: Wilcox & Crittenden / Zarattini et al. wide ratcheting ATR stop, "Tight stops (e.g. a 3×ATR chandelier) cut off the winners" — [docs/RESEARCH.md:87](docs/RESEARCH.md).
- **Round 3:** trail 15×ATR / no trail → fails fresh sample; "With 15×ATR the trail almost never fires before the trend exit" — [docs/RESEARCH.md:257](docs/RESEARCH.md), [docs/RESEARCH.md:265](docs/RESEARCH.md).
- **Round 4 (after NVDA; 814 stocks):** 2%/2 closes adopted (15.8/−25.2, 7.5/−38.5, 7.7/−37.9; beats cur on MAR for 60% of U3); "gain is small, about 0.04-0.21 points a year … paired t 0.2-0.9"; first close below SMA 200 rejected; trail 6×ATR 14.5/−22.4, 6.3/−35.1, 6.8/−36.4 rejected; trail 8×ATR rejected — [docs/RESEARCH.md:313-323](docs/RESEARCH.md).
- **Round 10:** initial stop 5×ATR/20% rejected; no initial stop (10×ATR trail only) looked good on U330/U3 but failed fresh U4 (−0.6 pts, deeper DD) → "The 3×ATR / 15% initial stop stays"; trend exit 2%/5 closes closest (+0.1 to +0.3 pts on 3 of 4) but within noise — [docs/RESEARCH.md:489-500](docs/RESEARCH.md). Exit diagnostics (U3): STOP 52% of exits, avg −1.0%, stock +6.5% 120 days later; TREND 46%, avg +13.0%; re-bought median +12.7%/+13.4% above exit — [docs/RESEARCH.md:470-476](docs/RESEARCH.md).
- **Round 28 audit:** trailing 6×ATR −1.1 pts DEV, −0.1 to −2.8 TEST → rejected; tighten to 5×ATR after +30% gain → rejected; wider first stop → rejected — [docs/AUDIT_2026-12.md:100-111](docs/AUDIT_2026-12.md). "Every faster exit sold stocks that then recovered."
- **Round 29:** G1 time stop 20 bars (−0.1/−0.3/−0.1/−2.7), G2 stop 2×ATR max 10% (−0.2/−1.5/+0.4/−0.8), G3 break-even at +3×ATR (−0.3/−3.5/+0.2/−2.0) → all fail; "Tight, time and break-even stops turn one large loss into several small ones and sell positions that later recover" — [docs/RESEARCH.md:1098-1110](docs/RESEARCH.md). After a STOP sell, stock higher 60 bars later 64% of the time (avg +4.6%) — [docs/RESEARCH.md:1085](docs/RESEARCH.md).
- **50-day MA exits:** Round 17 trims "T = cut back to 1.0 on Distribution/Markdown or 2 closes under the SMA 50" removed most of the extra return; S_only (base to 0.5 on Distribution + close < SMA 50): U330 6.8/−18.5 vs CUR 10.0/−26.5 → fail — [docs/RESEARCH.md:817-832](docs/RESEARCH.md). Round 28 X3 sell on Distribution/Markdown and close < SMA 50: −3.7 DEV, −1.0 to −8.5 TEST → rejected — [docs/AUDIT_2026-12.md:103](docs/AUDIT_2026-12.md). Round 23 S50 (2 closes below SMA50 × 0.97) on ETFs → fail — [docs/RESEARCH.md:933](docs/RESEARCH.md).
- Volatility sizing Z1 (slot × min(1, 2%/ATR%)): DD 7-10 pts smaller but CAGR −1.5 to −3.9 pts on TEST → fails; shipped as information-only "size N%" — [docs/RESEARCH.md:1103-1122](docs/RESEARCH.md).
- Limit: "The 10×ATR trail plus the month-end trend check can let a holding fall 25-30% before a SELL" — [README.md:177](README.md).

### Inferences
- The user's evidence strongly favors wide (10×ATR) ratcheting trails + 200-SMA trend exit over 50-day-MA exits or tight ATR stops for multi-month/multi-year holds.

### Gaps
- No test of a 50-day-MA trailing exit as the sole exit for a full position (only as trims/combined with Distribution).

---

## Q7. Partial profit-taking (RSI > 75 or otherwise) and scaling

### Takeaway
No RSI-overbought partial-profit rule was ever tested in the trading system. Related tests: D_HALF (sell half on trend exit, core half held) passed round 12 but adds less and was not built; trims on weakness (round 17) and half-position caps (BCX) failed; pyramiding adds failed on broad universes. RSI(14) crossing above 70 as an event was noise on S&P 500 members (no sign that overbought predicts underperformance).

### Cited Findings
- Round 12 D_HALF: −0.15/+0.65/−0.29/+0.25 CAGR pts, Sharpe up on all four → PASS; "D_HALF (sell half) also passed but adds less. It is not implemented" — [docs/RESEARCH.md:612](docs/RESEARCH.md), [docs/RESEARCH.md:656](docs/RESEARCH.md). Literature lever listed: "Scale out instead of all-or-nothing (ensemble / partial exits)" — [docs/RESEARCH.md:589](docs/RESEARCH.md).
- Round 17 (18 variants): adds/trims — "nothing passed (0 of 18 variants)"; trim T "removes most of the extra drawdown but also most of the extra return"; trimming base S cuts DD 7-10 pts and return 3-5 pts/yr — [docs/RESEARCH.md:819-836](docs/RESEARCH.md).
- Round 23b half-sell split on ETFs → all fail — [docs/RESEARCH.md:941-951](docs/RESEARCH.md).
- RSI(14) crossing above 70 event (`rsi70` in [tools/sp500/sig_px.py:59](tools/sp500/sig_px.py)): excess 12m DEV +0.1% (n 16,775, win 46.9%), TEST +3.4% (n 7,822, win 47.8%, t 1.7); dd20 24.0% vs 24.2% all, 32.1% vs 34.1% — [tools/sp500/results/t2_devval.log:12](tools/sp500/results/t2_devval.log), [tools/sp500/results/t2_test.log:12](tools/sp500/results/t2_test.log). (Not in the doc's event table; raw log only.)
- Swing rule SW2 used "RSI(2) > 70" as an exit; swing mode failed TEST — [tools/audit/PREREG.md:32](tools/audit/PREREG.md).
- Audit: "the best 5% of trades carry 94% of the profit"; "average trade without the best 10%: −2.2%"; "Skipping signals, or selling a winner early, removes the profit" — [docs/AUDIT_2026-12.md:68-76](docs/AUDIT_2026-12.md).
- UI text only: RSI(14) > 70 "overbought, don't chase" — [docs/HOW_TO_USE.md:206-207](docs/HOW_TO_USE.md).

### Inferences
- Because profit is concentrated in a few large winners (94% from top 5%), an RSI>75 partial sale risks cutting exactly those trades; the rsi70 event data shows no subsequent underperformance (TEST +3.4% excess). Any such rule needs its own pre-registered test.

### Gaps
- RSI > 75 partial profit-taking: untested.

---

## Q8. Weekly vs daily closes / check frequency

### Takeaway
Checking the trend exit only on month-end closes (stops stay daily) was adopted (round 12); a Friday (weekly) check was 0.1-0.6 pt weaker. Index mode uses month-end Faber 10-month rule. The indicator is meant for Daily charts only. No weekly-bar signal system was tested.

### Cited Findings
- A_ME month-end trend exit +0.75/+2.04/+0.64/+0.45 CAGR pts → PASS; Friday check "0.1-0.6 pt weaker, so the month-end check matters" — [docs/RESEARCH.md:596](docs/RESEARCH.md), [docs/RESEARCH.md:609](docs/RESEARCH.md), [docs/RESEARCH.md:637-639](docs/RESEARCH.md). Literature: month-end rules beat daily (Clare, Seaton, Smith & Thomas 2013) — [docs/RESEARCH.md:587](docs/RESEARCH.md).
- Mid-month trend breaks (3,585 cases): 32% recovered above SMA200 by month-end (+5.2%), 35% still below (−0.3%), 33% hit stop first (−3.6%) — [docs/RESEARCH.md:659-667](docs/RESEARCH.md).
- Round 14 index mode: Faber month-end 10-month SMA chosen; QQQ LTI 5.1%, Faber 11.1%, B&H 15.2% — [docs/RESEARCH.md:733-747](docs/RESEARCH.md).
- "Use it on the Daily (1D) chart only" — [lti-indicator SKILL.md:18](.claude/skills/lti-indicator/SKILL.md).
- Round 26: next-open fills change CAGR +0.1 to +0.8 pts; 0.40% cost −0.8 to −1.7 pts — [docs/RESEARCH.md:1016-1027](docs/RESEARCH.md).

### Gaps
- No weekly-timeframe entry/Wyckoff test.

---

## Q9. Whole-system accuracy and vs buy-and-hold (1-day to multi-year holds)

### Takeaway
The adopted system wins only 34-41% of trades; winners are 4-6× losers; it trails buy-and-hold of the same stocks by 2-5 pts/yr while cutting drawdown 7-15 pts; it does not beat SPY reliably. Short holds (swing, days) failed out-of-sample. Value = loss avoidance.

### Cited Findings
- Round 10 (2012-2026): U40 405 trades, win 41%, +44%/−6.5%, PF 4.7, 18.1% CAGR (B&H 23.1%); U330 2,493 trades, 35%, PF 1.9, 7.6% (13.1%); U3 3,298, 36%, PF 2.3, 10.5% (15.0%); U4 2,218, 39%, PF 2.8, 13.6% (18.0%) — [docs/RESEARCH.md:458-466](docs/RESEARCH.md).
- Round 28 audit (7,463 round trips): 34% win, median −4.9%, average +6.5% (95% +4.5 to +8.5), win/loss +34%/−8%, median hold 62 trading days; 10-position CAGR 15.1/10.0/7.4/10.4% vs SPY 14.4%; U5 7.2%; verdict "conditionally approved for paper trading. Not approved as a proven way to beat the market" — [docs/AUDIT_2026-12.md:3](docs/AUDIT_2026-12.md), [docs/AUDIT_2026-12.md:40-76](docs/AUDIT_2026-12.md).
- Round 3 per-stock: laggards (B&H < 3%/yr, 131 stocks) system beat B&H on 69%; winners (B&H > 8%, 198 stocks) on 1% — [docs/RESEARCH.md:283-284](docs/RESEARCH.md).
- Round 31 R2 (app only): with quality gate 12.5 → 15.8% (2011-21), 4.8 → 6.5% (2022-26), SPY 10.9% in 2022-26 — [docs/RESEARCH.md:1178-1189](docs/RESEARCH.md); "No signal set … beat SPY reliably after costs" — [docs/SP500_SIGNAL_RESEARCH.md:276-277](docs/SP500_SIGNAL_RESEARCH.md).
- Recurring lessons: "fewer false sells and a faster 'market is healthy' switch" helped; faster re-entry and earlier bottom buys did not; "Simple rules held up; added complexity rarely did" — [README.md:163-166](README.md).

---

## Q10. Methodology rules the user already adopted

### Cited Findings
- **Pre-registration:** "Always write the rule in the script header before running, and report honestly when nothing passes" — [lti-indicator SKILL.md:92](.claude/skills/lti-indicator/SKILL.md); commits titled "plan written before any result" (e.g., round 33 commit 403c824, round 30 b523c4c — `git log`). New idea → PREREG file committed before running; TEST opened once; post-result changes are dated amendments that cannot decide adoption — [stock-signal-research SKILL.md:86-91](.claude/skills/stock-signal-research/SKILL.md).
- **Adoption rule (rounds 7-9, then all four universes from round 10):** Sharpe ≥ baseline, CAGR ≥ baseline − 0.5 pt, max DD no more than 3 pts worse — [lti-indicator SKILL.md:90-92](.claude/skills/lti-indicator/SKILL.md). Round 12 added half-period checks on fresh U4 — [docs/RESEARCH.md:603](docs/RESEARCH.md). T7 rule for app changes, in both periods, plus check with quality gate on — [stock-signal-research SKILL.md:89-90](.claude/skills/stock-signal-research/SKILL.md).
- **DEV/VAL/TEST splits:** round 28-30 DEV 2008/2012-18, VAL other stocks, TEST 2019-26 + U5 — [docs/AUDIT_2026-12.md:21-22](docs/AUDIT_2026-12.md); round 31 DEV 2006-17, VAL 2018-21, TEST 2022-26 — [docs/SP500_SIGNAL_RESEARCH.md:33](docs/SP500_SIGNAL_RESEARCH.md). Multiple-testing caution: "50 signals tested. About 2-3 reach t ≥ 2 by luck" — [docs/SP500_SIGNAL_RESEARCH.md:297](docs/SP500_SIGNAL_RESEARCH.md); "13 tries: one lucky pass is likely, hence the three stages" — [tools/audit/PREREG.md:144](tools/audit/PREREG.md).
- **Walk-forward:** stated limit "There is no untouched final test set and no formal walk-forward test" — [README.md:175](README.md); the wyckoff-institutional-quant skill mandates 60/20/20 split and rolling/expanding walk-forward, "Never optimize … on the complete historical dataset" — [wyckoff-institutional-quant SKILL.md:463-504](.claude/skills/wyckoff-institutional-quant/SKILL.md); final decision categories APPROVED FOR PAPER TRADING / CONDITIONALLY APPROVED / REJECTED / INSUFFICIENT EVIDENCE — [wyckoff-institutional-quant SKILL.md:650-655](.claude/skills/wyckoff-institutional-quant/SKILL.md).
- **STRICT missing-data rule (round 33):** "never assume a missing value": SEC (all tags) → derived from same filing → Yahoo same fiscal year (app only) → n/a, check leaves the denominator; no SPY and no ^GSPC → regime UNKNOWN, no new buys. T9 members 2022-26 7.0%/−22.6% vs legacy 6.1%/−18.8% (fails only drawdown limit); adopted as correctness fix; 65% not re-tuned — [docs/RESEARCH.md:1206-1228](docs/RESEARCH.md), [lti-indicator SKILL.md:55](.claude/skills/lti-indicator/SKILL.md).
- **Execution realism:** next-open fills, 0.07-0.40% costs, liquidity rule close ≥ $5 and 50-day $ vol ≥ $5M — [docs/RESEARCH.md:1010-1027](docs/RESEARCH.md), [tools/audit/PREREG.md:19-20](tools/audit/PREREG.md). Repainting: markers repaint only on unfinished live bar; alerts need confirmed bar — [docs/AUDIT_2026-12.md:31](docs/AUDIT_2026-12.md).
- **Evidence stance:** "Evidence beats authority … a hypothesis until it holds on our data in DEV, VAL and TEST"; "Risk is predictable; return mostly is not"; "The hurdle is the index"; "Never invent numbers" — [stock-signal-research SKILL.md:13-18](.claude/skills/stock-signal-research/SKILL.md).

---

## Q11. Case studies and user preferences

### Cited Findings
- **NVDA:** peaked 239 on 6 Oct 2026; SELL TREND 5 Nov at 181.60 (11% below SMA200); 2%/2-close rule would have sold 4 Nov at 200.13; "No tested rule sold near the top, except the Distribution exits" — [docs/RESEARCH.md:303-327](docs/RESEARCH.md). SC? 20 Nov 2026 low 124.50, EARLY BUY trigger ~203 — [docs/RESEARCH.md:345](docs/RESEARCH.md).
- **RH:** "sells" were EARLY BUY ⅓ starters whose base-low stop broke; not model positions — [lti-indicator SKILL.md:96](.claude/skills/lti-indicator/SKILL.md). Round 6 tighter EARLY BUY exits rejected — [lti-indicator SKILL.md:66](.claude/skills/lti-indicator/SKILL.md).
- **UNH:** BUY 17 Nov 2026 at 389.68; next day 3× volume drop → SELL STOP+TREND at 349.91; Markdown via SOW — [lti-indicator SKILL.md:97](.claude/skills/lti-indicator/SKILL.md).
- **CAKE:** SELL 22 Sep 2025 (~54); doubled to ~110; blocked by quality gate (8/16 = 50%) and Wyckoff Distribution (Mar-May; 15 Sep-12 Oct); leader-route vs pullback contradiction; round 25 variants all fail; "A known, accepted miss" — [lti-indicator SKILL.md:98](.claude/skills/lti-indicator/SKILL.md), [docs/RESEARCH.md:368](docs/RESEARCH.md), [docs/RESEARCH.md:986-1006](docs/RESEARCH.md).
- **TSM / ZS / QQQ / HNST:** re-entry premium 11-14% (round 11); ZS SELL avoided further −53% but missed rebound (round 27); QQQ model −1.2% vs B&H +36.2% (Aug 2024-Nov 2026) — [docs/RESEARCH.md:506-548](docs/RESEARCH.md), [docs/RESEARCH.md:1033-1034](docs/RESEARCH.md), [README.md:168](README.md).
- **Preferences:** investor not programmer; plain language, short tables, concrete dates/prices; they decide settings; give evidence + recommendation then follow their choice and log as "user decision"; prefers exiting sooner over sitting in dips (trend exit stays 2%/2 closes); buys after the daily close at next open; swing trader on top of long-term quality holdings (TSM, GOOG, AVGO); 65% threshold; EARLY BUY ⅓ off ("stop too wide, ~25% median"); privacy — no email in external requests — [lti-indicator SKILL.md:32](.claude/skills/lti-indicator/SKILL.md), [lti-indicator SKILL.md:45-54](.claude/skills/lti-indicator/SKILL.md), [lti-indicator SKILL.md:110](.claude/skills/lti-indicator/SKILL.md), [lti-indicator SKILL.md:121-126](.claude/skills/lti-indicator/SKILL.md), [docs/RESEARCH.md:504](docs/RESEARCH.md), [docs/RESEARCH.md:815](docs/RESEARCH.md). Wyckoff skill: "Wyckoff remains the primary methodology"; prefer robustness, risk-adjusted, simplicity; "moderately profitable strategy with … strong out-of-sample validation is preferable to a spectacular historical backtest" — [wyckoff-institutional-quant SKILL.md:508](.claude/skills/wyckoff-institutional-quant/SKILL.md), [wyckoff-institutional-quant SKILL.md:640-646](.claude/skills/wyckoff-institutional-quant/SKILL.md), [wyckoff-institutional-quant SKILL.md:902](.claude/skills/wyckoff-institutional-quant/SKILL.md).

### Inferences
- Any proposed "confluence" combo (Wyckoff + EMA + RSI 40-45 + MACD + VWAP + RSI>75 partial + 50/200 trail) would, by the user's own rules, need a pre-registered plan, all-universe (or DEV/VAL/TEST) testing and the Sharpe/CAGR/DD adoption rule; prior rounds show that added filters usually remove winners ("CUR&anything −1 to −6").

### Gaps (overall, untested in repo)
- RSI(14) 40-45 pullback; MACD as entry confirmation; anchored VWAP; RSI > 75 partial profit; 50/200 EMA versions; VIX-level filters; weekly-bar signals; canonical range-based Wyckoff (UTAD/LPS); formal walk-forward.
