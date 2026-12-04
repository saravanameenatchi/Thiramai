# Red-team review: "Fewer filters, wider exits: testing Wyckoff confluence"

Reviewer stance: discretionary chart reader (Wyckoff in the Pruden / Fraser / Weis line, Minervini / O'Neil trend templates) who also runs systematic backtests. Reviewed 2026-12-03 against the report (`reports/Wyckoff indicator confluence evidence.md`), the research notes in this folder, and the repo files the report cites. Every number below names the file it comes from. Where I derive a number myself, I label it as my own arithmetic.

**Bottom line up front.** The report's recommendations for the *existing* LTI system hold up: keep the wide exits, don't add MACD, VIX or RSI>75 trims, and pre-register everything. Its verdict on *Wyckoff* goes further than the evidence. The repo never tested Wyckoff as practitioners use it. It tested a one-bar undercut of a rolling 40-bar low inside an uptrend, with the dip system's 3×ATR stop, scored on portfolio CAGR. The one "positive" Wyckoff finding (Markdown predicts risk) is mostly the SMA200 downtrend definition under a Wyckoff label. Several figures are misattributed or rounded in Wyckoff's disfavour, and the yardstick (portfolio CAGR, 12-month excess return) is the wrong one for a low-risk, tight-stop entry.

---

## 1. Where the paper is unfair to Wyckoff

### 1.1 The repo's "spring" is not a Wyckoff spring. It is a strawman.

The paper itself quotes the engine as "a moving-average and 40-bar breakout state machine, not a Wyckoff structure detector" (`docs/RESEARCH.md:960`). It then draws strong Wyckoff conclusions from that engine anyway: "Spring and backup-after-SOS entries cut return by 0.6 to 6.0 points a year" (Abstract) and "Wyckoff spring / LPS as buy trigger | **Drop**" (§4.1). Here is what was actually tested.

**Round 29 W1** (`tools/audit/PREREG.md`, Round 29 table; `tools/audit/r29.py:31`):
`t_spring = (low < prior 40-bar low) & (close > prior 40-bar low) & (IBS >= 0.5)`

What a Wyckoff practitioner needs, and what the test left out:

| Practitioner requirement | In W1? | Evidence |
|---|---|---|
| A defined trading range (SC, AR, ST) with fixed support | No. The "support" is a rolling 40-bar low that moves every bar | `r29.py:30` (`rolling(40).min().shift(1)`) |
| Prior markdown, so that accumulation is plausible (Phase A–B) | **Excluded by design.** W1 can only fire in state 1 (armed SETUP), which needs close > SMA200, SMA50 > SMA200, SMA200 rising and Wyckoff not Distribution/Markdown | `tools/audit/eng.py:224-229`; `.claude/skills/lti-indicator/SKILL.md` SETUP row |
| Phase B duration / cause built | No | — |
| Volume on the spring (low volume = "no supply"; heavy volume needs a test) | No volume condition at all | `r29.py:31` |
| A successful test of the spring before entry | No. Entry is the next open after the spring bar | `eng.py:228-236` |
| Relative strength vs the market at the spring | No | — |
| Stop under the spring low | **No.** The stop is entry − 3×ATR(20), capped at 15%, the same as the dip trigger | `eng.py:236`; W1 has no `xstop` (`r29.py:15`) |

So W1 is a shakeout-in-an-uptrend trigger, which is closer to a Minervini "undercut and rally" than to a Phase C spring. The canonical accumulation spring happens after a markdown, often below a falling 200-day average. That is exactly the context the SETUP gate rules out. The paper's conclusion should read "a 40-bar-low undercut trigger inside the LTI uptrend template did not beat the dip trigger". It does not show that "the Wyckoff spring failed".

There is also a structural conflict the paper never examines. While the stock is armed, SETUP is cancelled if the engine flips to Distribution (`eng.py:224`). The engine moves Markup → Distribution when `close < SMA50 and 20-day down-volume > 1.3 × up-volume` within 120 bars of a 52-week high (`eng.py:152-153`, `wydnup=1.3` at `eng.py:97`). A real shakeout below a 40-bar low inside an uptrend is very often below the SMA50 on heavy down-volume. So the engine's own veto plausibly suppresses many of the springs W1 was meant to catch. I could not measure this (the price pickles are not in the workspace). The paper should report how many raw W1 bars were blocked by the veto before the trigger was evaluated.

**Round 31 spring event** (`tools/sp500/sig_px.py:51-52`): `(L < rl) & (C > rl) & (V > 1.5 × va50)`, with no trend, range or phase context. It *requires* above-average volume. The paper's own §3.2 spec labels RVOL < 1.0 "low-supply" and RVOL ≥ 1.5 "high-volume, needs test". In Pruden's and Weis's teaching, the low-volume spring is the higher-quality one, and a heavy-volume spring is not actionable until a low-volume test. The round 31 event therefore selected the class of spring a practitioner would *not* buy on the day. Calling it "noise" is accurate for that definition. It says nothing about low-volume springs followed by a test.

**W2 "backup after SOS"** (`r29.py:32-37`): SOS = close above a rolling 40-bar high on 1.5× volume. That is any volume breakout, with no range. It is a reasonable O'Neil pivot-pullback proxy but not a JAC/BU off a mature trading range.

### 1.2 The paper reports the W1 result one-sidedly. W1 behaved like a risk dial, the same as Z1.

The round 29 logs show more than "lost 1.8 to 6.0 points" (`tools/audit/results/r29_dev.log`, `r29_val.log`):

| Metric | CUR DEV | W1 DEV | CUR VAL | W1 VAL |
|---|---|---|---|---|
| Entries | 1,528 | 238 | 2,730 | 436 |
| Win rate | 36.65% | 37.82% | 39.38% | 41.97% |
| Average trade | 7.19% | 5.20% | 10.36% | 9.27% |
| Entries losing ≥10% | 10.01% | 6.72% | 13.15% | 8.94% |
| Worst trade | −40.69% | −24.81% | −40.53% | −23.43% |
| 10-position max DD | −25.9% | −16.37% | −26.09% | −19.78% |
| 10-position Sharpe | 0.86 | 0.54 | 0.93 | 0.90 |

W1 cut 10-position drawdown by **9.5 pts (DEV) and 6.3 pts (VAL)** (`d_s10_dd` in the same logs). It raised the win rate, nearly halved the worst trade, and in VAL kept the 10-position Sharpe within 0.03. The paper presents Z1 volatility sizing, which did much the same thing ("cut drawdown by 7–10 points but cost 1.5–3.9 points of CAGR", §4.2), as a legitimate "information only" risk dial. It does not give the spring the same treatment. That is an inconsistent standard. The honest reading is that W1 is a lower-exposure, lower-drawdown variant whose CAGR loss comes mostly from fewer trades (see §3.1), not that it "failed".

W2 is similar. Its DEV average trade was **8.58% vs 7.19%** for CUR (`r29_dev.log`), better per trade, and its VAL pooled CAGR was **+0.25** (`r29_val.log`). That contradicts the Abstract's "cut return by 0.6 to 6.0 points".

### 1.3 "First panic low undercut 86% of the time" is evidence *for* the Wyckoff schematic.

The paper cites round 5 as negative: "the first panic low was undercut within a year 86% of the time" (§3.1, `docs/RESEARCH.md:350-364`). In Wyckoff terms, a selling climax is *expected* to be retested (ST), and the Schematic 1 spring is by definition a move below the SC/ST low. An 86% undercut rate says "don't buy the SC day", which every Wyckoffian already teaches. It does not undermine the method. The same table shows the most Wyckoff-like trigger, "Close above bounce high (AR), SC? low held", had the **lowest** "fell 20%+ in 6m" rate of the early triggers (37% vs 45–49%) (`docs/RESEARCH.md:355-360`). The paper leaves this out.

### 1.4 The "positive" Wyckoff finding is mostly the SMA200, so Wyckoff gets credit and blame for things that aren't Wyckoff.

The paper says: "Markdown predicts risk ... 18.6 / 13.3 / 14.8% against 9.2 / 10.5 / 10.4% for Markup" (§3.1). But the engine enters Markdown on `wd = close < SMA200 & SMA50 < SMA200 & SMA200 not rising` (`eng.py:142`, `eng.py:149-158`). The death-cross side of the golden cross shows almost the same numbers: **17.6 / 13.8 / 14.2%** 20%+ losers (`docs/SP500_SIGNAL_RESEARCH.md:83`). So the "Wyckoff" risk signal is essentially the 50/200 downtrend. Also:

- **Distribution** (the other half of the proposed veto) had 20%+ loss rates of **11.4 / 11.8 / 11.6%** vs Markup **9.2 / 10.5 / 10.4%** (`tools/sp500/results/t2_devval.log:76-91`, `t2_test.log:41-42`). That is a gap of 1.1–2.2 pts and a weak basis for "No new buy while phase is Distribution or Markdown" (§4.1 step 3).
- Markdown's 12-month excess return was **+0.5 / +1.5 / −0.9** (same logs). Markdown names are higher-variance, not reliably worse. "Predicts risk" is really "predicts dispersion", which fits the round 31 finding that low volatility is "strongly fewer big losers" (`docs/SP500_SIGNAL_RESEARCH.md:78`).
- Inside SETUP (close > SMA200, SMA50 > SMA200), engine Markdown can rarely be active. That is why W_MKDN moved CAGR by only 0.00 / −0.42 / +0.01 / +0.11 (`docs/RESEARCH.md` round 24 table).

The paper should say plainly: "the repo's phase labels add no measured information beyond the trend template". It should not frame Wyckoff as "earning a place as a risk veto".

### 1.5 Missing Wyckoff tools the paper itself lists but never brings into the framework

§1.1 quotes cause-and-effect via the P&F horizontal count, and effort-versus-result. §3.2 puts effort-vs-result and RS into the detector spec but leaves out any P&F cause test, any Phase B minimum length relative to the prior move, and any weekly-bar range identification. §3.1 concedes "never tested weekly-bar Wyckoff" and "never tested a canonical, range-based detector". The Abstract and §4.1 still drop the spring/LPS as a trigger outright, when the evidence supports at most "not proven, untested in canonical form".

### 1.6 The "low prior" is asserted, not earned

§3.1: "The prior for such a test should be low, given that every proxy failed". Every proxy failed *on CAGR inside an uptrend template*, which is a different question. Round 22 also has an omitted counter-signal: adding Weinstein stage-2 entries on top of CUR (CUR|WEINV) passed all four universes as a post-hoc candidate (+0.25 to +1.85 pts CAGR, `docs/RESEARCH.md:917`). That is a structure-based, Wyckoff-adjacent stage method. A fair prior is "modest", not "low".

---

## 2. Where the paper is unfair, or too generous, to the indicators

### 2.1 1.5–2×ATR stop: "Contradicted" applies to the wrong entry

G2 put a tight stop on the **dip** entry: RSI(2) ≤ 10 / IBS ≤ 0.25, i.e. buying a weak close mid-pullback (`eng.py:137`). A tight stop under a falling knife will get hit. A chart reader pairs a tight stop with a *structural* entry (spring low, LPS low, handle low, pivot), where the stop sits where the thesis is wrong. The repo supports this kind of test: round 30's CH4 used "the stop for that entry at least the handle low" (`tools/audit/PREREG.md` Round 30). The spring never got the equivalent. Even on the dip entry, G2 was mixed rather than a clean contradiction: VAL pooled CAGR **+0.41** and Sharpe +0.02, with entries losing ≥10% down 5.2 / 6.4 pts (`r29_val.log`, `r29_dev.log`). The verdict should be "contradicted *for the dip entry*; untested for structural entries."

### 2.2 MACD: "Contradicted" is too strong

The repo evidence is (a) removal from v1 as a duplicate of momentum (an opinion, `docs/RESEARCH.md:75`) and (b) the event "MACD bullish cross below zero" on all S&P members in any trend (`sig_px.py:57`). Neither tests MACD as confirmation of a dip *inside* an uptrend, which is what the stack proposes, and §2.5 admits "MACD as a confirmation filter on the dip entry was never tested". "Redundant / unsupported" is fair. "Contradicted" is not. The practical objection is stronger and goes unstated: a MACD confirmation delays entry, raising the entry price relative to the swing-low stop. That worsens R per trade even when the hit rate rises.

### 2.3 RSI(14) 40–45: the paper misreads how practitioners use it

Cardwell/Brown use the 40–50 floor as a **regime classifier** ("RSI holds 40 in a bull range"), not as a buy trigger. The right test is "uptrend AND RSI(14) has not closed below 40 in N bars" as a quality/regime filter, or "first touch of 40–45 after a bull-range regime". The paper's nearby evidence is "RSI(14) crossing up through 30" (TEST t −3.7, `tools/sp500/results/t2_test.log`), a *bear-range* event and the opposite context. There is also a practical point. In a strong stage-2 leader, RSI(14) at 40 often means a deeper, damaged pullback; Minervini would read it as a warning, not a buy. Before testing it as a "rival trigger", the paper should measure how much it overlaps with RSI(2) ≤ 10 bars. My expectation, untested, is heavy overlap.

### 2.4 Anchored VWAP is graded on the wrong job

The paper frames AVWAP as a "conviction filter". Practitioners use AVWAP anchored at the SC, spring low or earnings gap as a **location and stop** tool: hold above AVWAP-from-the-spring-low and the campaign is intact. "Untested" is right. The proposed test (§6.1, "anchored VWAP as context") should specify the anchor (SC, spring, gap) and measure it as a stop/location rule in R, not as a buy filter.

### 2.5 Too generous: "RSI>70 followed by +3.4% TEST excess"

§4.2 cites "+3.4% TEST excess" as though it supported holding through strength. The TEST t-stat is **1.7**, VAL is **+0.3% (t −1.1)**, and DEV is **+0.1% (t −0.2)** (`t2_test.log`, `t2_devval.log:12,47`). That is noise. The trims conclusion stands on the audit's right-tail data and round 17, not on this row.

### 2.6 Volume: the right test was never run

"Volume minimum on buys" tested *signal-day* volume bands on pullback buys (`docs/RESEARCH.md:329-341`). Wyckoff's effort-vs-result is about **wave-to-wave** comparisons (Weis): pullback waves on contracting volume, rally waves on expanding volume. WY_NOSUPPLY is the closest test. It blocked a buy on a heavy down bar, which is not the same as requiring a contracting-volume pullback wave. "Contradicted" for "volume minimum" is fine. The paper should not let that verdict spill over onto effort-vs-result, which is untested.

---

## 3. Methodology holes

### 3.1 Wrong yardstick for a spring: portfolio CAGR punishes rare, low-risk entries

- The pooled model divides returns by `max(#held, 10)` (`tools/audit/port.py:29-30`). A rare trigger (238 entries vs 1,528) leaves slots in cash, so pooled CAGR falls even if every trade were as good. The 10-position model has the same idle-cash effect. Round 30's CH3 ("cup breakouts only") lost **−10.2 pts** for the same reason (`docs/RESEARCH.md` round 30). That is a measure of exposure, not of skill.
- A spring is a *low-risk* entry. Its claim is a small, defined risk per trade (stop under the spring low) and a favourable R-multiple, not a higher 12-month return. The right measures are expectancy in R, MFE/MAE in ATR units, return per unit of time in the market, and MAR. The paper itself lists "expectancy in R" in §6.6 but judges Wyckoff on CAGR (§3.1) and 12-month excess return (round 31). §3.1 and §6.6 contradict each other.
- The round 31 event study uses 12-month excess return from the t+1 close with no stop (`sig_px.py:66-69`). Its risk metric, "fell 20%+ below the signal close within 12 months", is exactly what a stop under the spring low is designed to prevent. Round 31 springs had dd20 of 40.6 / 46.8 / 34.5% vs 36.7 / 47.1 / 32.1% for all members (`t2_devval.log`, `t2_test.log`). That says nothing about a stopped trade.
- Horizon: the spring's job is to time the turn out of Phase C, and the shorter horizons were not uniformly flat. VAL spring x1/x6 t-stats were 1.5 / 1.5 (`t2_devval.log:39`). Still noise, but the 12-month window is the least relevant one.

### 3.2 Statistical power

W1 had 238 DEV entries. The audit gives a 95% interval of +4.5 to +8.5% for the average trade on 7,463 trades (`docs/AUDIT_2026-12.md:66-76`), a half-width of about 2.0 pts. Scaling by √(7,463/238) ≈ 5.6 suggests a half-width near **±11 pts** for a 238-trade sample (my arithmetic, assuming similar dispersion). The W1 vs CUR gap in average trade (5.20 vs 7.19%) is about 2 pts, well inside that. The paper should not describe W1 as having "earned less" per trade without a confidence interval. The MQL5 gold spring result (§3.1) is the best of **324 variants**, on 30–55 daily trades, "none statistically significant" (`wyckoff_evidence.md:94`). The paper drops both qualifiers, and the decay it reports is what selecting the best of 324 would predict.

### 3.3 Regime dependence: springs were never tested where springs live

Round 29 DEV and VAL are **both 2012–2018** (different stocks, same period; `tools/audit/r29.py:9`), a bull market with no bear phase. W1/W2 failed step 1, so they never reached TEST (2019–2026, with 2020 and 2022). A bottoming tool was judged only in a bull tape and only inside an uptrend gate. §6.3 asks for 2008/2020/2022 slices but does not say the Wyckoff verdict lacks them.

### 3.4 Survivorship cuts both ways

U40–U4 are today's listed stocks (`README.md:174`). Round 31 price coverage is 59% of 2006 members (`docs/SP500_SIGNAL_RESEARCH.md:30`). That *flatters* bottom-fishing events, so it does not rescue Wyckoff. The paper is right not to lean on it. But it also means the Markdown "risk" figures are understated (dead companies are missing), which the risk-veto argument should mention.

### 3.5 Look-ahead and internal inconsistency in the proposed detector (§3.2)

- **Valid TR vs Spring conflict.** Valid TR is "Invalid after 2 closes >0.5×ATR outside without a spring/UT". Spring allows "close back inside within ≤3 bars" and depth up to 1.5×ATR. A spring that closes two bars more than 0.5×ATR below the range and recovers on bar 3 invalidates the range before the spring confirms. The evaluation order must be specified.
- **TR containment** ("after ≥15 bars, ≥80% of closes inside") must be computed only on bars up to the event's confirmation bar. Otherwise the post-spring rally inside the range validates the range retroactively.
- **SC** "CLV ≥ 0.4 on the bar or within 2 bars" and **AR** "confirmed as a k=3 pivot" both confirm late. The text says events are stamped at confirmation, which is right, but the TR bottom/top must also be unknown until the AR pivot is confirmed.
- §3.2 says RS is a candidate only because "momentum-type ranking signals flipped sign" (`docs/SP500_SIGNAL_RESEARCH.md:13`). That conflates cross-sectional 12-1 momentum IC with Wyckoff's *within-range* RS divergence (a higher RS low at the spring than at the SC). They are different hypotheses.

### 3.6 Scope

The work is long-only, mostly large/mid caps, and daily bars only. UTAD/LPSY were never tested as shorts or as exits off a real range, which leaves half of the method unexamined. U5 (1,286 random SEC tickers) was run on price rules only. Wyckoff campaign logic is arguably more plausible in less-followed names. Weekly Wyckoff was never tested. The "Friday check" (§2.9) is a weekly *check* of daily rules, not weekly bars.

### 3.7 Costs

0.07–0.10% per side (`docs/AUDIT_2026-12.md`; `PREREG.md`) is reasonable for this universe, and round 26 shows robustness to 0.40%. No objection, except that a tight-stop structural system has more stop-outs, so its cost sensitivity should be reported separately.

---

## 4. Factual checks (16 figures)

| # | Paper claim (section) | Source checked | Verdict |
|---|---|---|---|
| 1 | W1 spring "lost 1.8 to 6.0 points a year" (§3.1) | `r29_dev.log`/`r29_val.log`: −1.79/−5.99 DEV, −1.76/−2.48 VAL | **Correct**, but it omits DD −9.5/−6.3 pts better (see §1.2) |
| 2 | "Spring and backup-after-SOS entries cut return by 0.6 to 6.0 points a year" (Abstract) | W2 VAL pooled **+0.25** (`r29_val.log`) | **Wrong**: not every value is a cut. Should read "+0.3 to −6.0" |
| 3 | G2 "−0.2 / −1.5 / +0.4 / −0.8" (§2.7) | `docs/RESEARCH.md` round 29 table | Correct |
| 4 | W_OFF "−0.25 / −0.37 / −0.03 / +0.30", DD up to 2 pts on U330 (§3.1) | `docs/RESEARCH.md` round 24 table | Correct |
| 5 | Markdown 18.6/13.3/14.8 vs Markup 9.2/10.5/10.4 (§3.1) | `t2_devval.log`, `t2_test.log` by-phase tables | Correct |
| 6 | "Markdown 1.5–2× big-loss rate" (§4.1 step 3) | 18.6/9.2 = 2.0; 13.3/10.5 = 1.27; 14.8/10.4 = 1.42 | **Overstated**: it is 1.3–2.0× |
| 7 | Round 12 FTD switch "lifted U330 from 7.6% to 10.0% CAGR with drawdown improving from −35.0% to −26.5%" (§2.2) | `docs/RESEARCH.md:614,625`: those are the **A+G** (month-end exit + FTD) totals. G_FTD alone on U330: +1.57 CAGR, +6.2 DD | **Misattributed** |
| 8 | Quality gate step 4: "Round 31 R2 raised 2011–21 CAGR 12.5% → 15.8%" (§4.1) | `docs/RESEARCH.md:1188`: that is a **post-hoc A3 check** of the **R2 composite filter** with the quality gate on, not evidence for the 65% gate. Round 33 restated R2 at 12.7 → 14.3% (`docs/SP500_SIGNAL_RESEARCH.md:268-270`), and the strict 65% gate on members **failed on drawdown in 2022-26** (T9, `docs/RESEARCH.md` round 33) | **Wrong evidence for the row**, and stale |
| 9 | Z1 "cut drawdown by 7–10 points but cost 1.5–3.9 points of CAGR on TEST" (§4.2) | `docs/RESEARCH.md` round 29: TEST DD smaller 0.7 / 8.1 / 7.5 / 9.6; CAGR −2.8 / −3.9 / −1.6 / −2.1 | **Minor error**: DD 0.7–9.6, CAGR 1.6–3.9 |
| 10 | Distribution exits "cost about 1.2 points a year" (§3.1, §4.2) | Round 4 text says "about 1.2" (`docs/RESEARCH.md:325`), but the table vs the adopted rule shows −3.9 / −1.5 / −1.7 pts (U40/U330/U3, lines 312-319) | Understated. Harmless to the conclusion, but the table should be cited |
| 11 | RSI(14) cross-30 TEST t −3.7; MACD cross TEST t −2.2 and +0.2/+0.1/−1.1 (§2.4, §2.5) | `t2_test.log` (t12 −3.7, −2.2), `docs/SP500_SIGNAL_RESEARCH.md:96-97` | Correct |
| 12 | RSI>70 "+0.1% in DEV and +3.4% in TEST" (§2.8) | `t2_devval.log:12` (+0.1, t −0.2), `t2_test.log` (+3.4, **t 1.7**); VAL +0.3, t −1.1 not cited | Correct but selective. It is noise and should not be offered as support |
| 13 | Audit "7,463 round trips", "best 5% carry 94%", "−2.2% without top 10%", median hold 62 days, win 34% (§2.8, §4.3, §4.4) | `docs/AUDIT_2026-12.md:66-76` | Correct |
| 14 | RISK OFF to cash "cost 0.2 to 2.1 pts a year on all five sets" (§2.3) | Audit text line ~116 says so, but the audit's own table says "+0.6 to +0.8 holding every signal; −0.1 to −2.4 with 10 positions; U5 −1.7" (`docs/AUDIT_2026-12.md` §4) | Quotes the repo's text, which conflicts with the repo's table. Flag the inconsistency |
| 15 | Volume bands 61–63%; EARLY ≥2× median 7/4 vs 11–14 (§2.6) | `docs/RESEARCH.md:333-336` | Correct |
| 16 | Round 3: regime filter removal 7.6 → 8.1 CAGR, DD −38 → −47 on U3 (§2.2) | `docs/RESEARCH.md:251,255` (fresh 444 = U3) | Correct |

Verification labels:
- **MQL5 gold spring** is labelled "practitioner, search summary". The note calls it "search summary; unverified" and says it is the best of 324 variants with no significant daily result (`wyckoff_evidence.md:94`). Add "unverified" and both caveats.
- **Bessembinder 4.3%** is listed in §7 as "Secondary ... confirmed by a detailed CXO Advisory or university summary". `primary_source_verification.md` claim 4 says the CXO text "did not contain the 4% or T-bill statements" and calls it UNVERIFIABLE. Only the ASU page (`exits_and_validation.md:53`) carries it, and it is not stated whether that page was fetched or seen as a search snippet. Label it "university summary (ASU), not CXO".
- **Bulkowski** "adds only about 1.8 points": the note records that his quiz found above-average breakout volume helped in 79% of patterns and that the two results conflict (`wyckoff_evidence.md:93`). The paper cites only the side that fits its argument.

Internal contradictions:
- §3.1 judges Wyckoff on CAGR and 12-month excess, while §6.6 says to report "expectancy in R".
- §4.2 treats Z1 (lower DD, lower CAGR) as a valid information-only dial, while §4.1 drops W1, which had the same profile.
- §4.4/§8 say "added filters remove winners", yet §4.1 keeps two filters that passed (the quality gate and R2). The conclusion should say "added *price-derived timing* filters".

---

## 5. What a chart reader would demand before believing the framework (ranked)

1. **Re-run the spring/LPS as an *additional* entry (CUR OR spring), with a structural stop.** Stop = spring low − 0.25×ATR, bounded between 1× and 3×ATR. Report expectancy in R, MFE/MAE in ATR, return per day in the market, MAR, and the CAGR delta. The engine already supports a per-entry stop (`xstop`, `eng.py:195,237`; used by CH4). This is the single test that would change the Wyckoff verdict. Count how many raw spring bars the Distribution veto blocks.
2. **Build the §3.2 range-based detector and run it outside the uptrend gate.** Include ranges that follow a markdown (below SMA200), require a minimum Phase B duration, and split springs by volume (low-volume with a test vs high-volume without one). Run it first as an event study on all three periods, with explicit 2008, 2020 and 2022 slices, logging every TR candidate (failures included). Use the stopped-trade R distribution as the main metric.
3. **Separate Wyckoff phase from the 50/200 trend definition.** Report Markdown/Distribution 20%-loss rates *conditional on* the death-cross state and on volatility (ATR%). If the phase adds nothing, say so, and call the veto a "trend veto".
4. **Weekly range, daily trigger.** Identify TRs and phases on W-FRI bars (shifted one week, as §6.5 says) and take daily triggers only when the weekly structure is in Phase C/D. This is how most practitioners combine timeframes.
5. **RSI(14) bull-range as a regime classifier**, not a trigger. First measure its overlap with RSI(2)/RSI(4)/7-bar triggers, then test "no close below 40 in 60 bars" as a quality filter.
6. **Pair tight stops only with structural entries**, then retest 1.5–2×ATR on those entries.
7. **P&F cause.** Test whether the horizontal count from the LPS line predicts MFE or time-to-target. If it doesn't, drop the "cause" language. If it does, it is a target/hold rule, not an entry.
8. **Effort-vs-result (Weis waves)** as a divergence test at range extremes, with the same R-based scoring.
9. **AVWAP from the SC or spring as a stop/location rule.**
10. **Distribution side.** Test UTAD/LPSY as exits off a real range, not off the rolling 40-bar engine. Round 4 and the X3 exit tested the engine, not the schematic.

---

## 6. Severity-graded findings

### Critical

| # | Section | Issue | Fix |
|---|---|---|---|
| C1 | Abstract, §3.1, §4.1 ("Wyckoff spring / LPS as buy trigger: Drop") | The conclusion "spring failed" rests on a rolling-40-bar-low undercut inside an uptrend gate, with no range, volume, test or structural stop (`r29.py:31`, `eng.py:224-236`), plus a round 31 event that *required* high volume. This is a strawman of the practitioner spring. | Restate as "a 40-bar-undercut trigger inside the LTI uptrend did not beat the dip trigger". Change the spring/LPS status from "Drop" to "Untested in canonical form; candidate". Run test 1 and test 2 in §5. |
| C2 | §3.1, §4.1 step 3, §8 | "Wyckoff earns a place only as a risk veto" credits Wyckoff with what is the SMA200 / death-cross downtrend: Markdown ≈ death cross (18.6/13.3/14.8 vs 17.6/13.8/14.2; `docs/SP500_SIGNAL_RESEARCH.md:80,83`). Distribution is barely different from Markup (11.4/11.8/11.6 vs 9.2/10.5/10.4). | Report conditional rates. Rename the step "trend veto (labelled Markdown)" unless the phase adds information beyond the trend template. Drop "Distribution" from the veto justification. |
| C3 | §3.1, §4.1, §6.6 | The yardstick is wrong for a low-risk entry. Portfolio CAGR with a 10-slot floor (`port.py:29-30`) punishes rare triggers through idle cash, and 12-month unstopped excess return ignores the defining stop. The W1 DD improvements (−9.5/−6.3 pts), better win rate and halved worst trade are omitted. | Report W1/W2 per-trade, exposure-adjusted and R-based metrics, with confidence intervals. Treat W1 under the same "risk dial" rule as Z1. |

### Major

| # | Section | Issue | Fix |
|---|---|---|---|
| M1 | §4.1 step 4 | The quality-gate row cites a post-hoc R2 composite check (12.5 → 15.8%), not the 65% gate. It is superseded by round 33 (R2 12.7 → 14.3%), and the strict gate failed on drawdown on members in 2022-26 (T9). | Cite T9 and round 33 correctly. Mark the gate "kept; passed on non-members, failed DD on members 2022-26". |
| M2 | §2.2 | The FTD switch is credited with the A+G totals (7.6 → 10.0%, −35.0 → −26.5%). | Cite G_FTD alone (+1.57 CAGR, +6.2 DD on U330), or say "A+G". |
| M3 | §3.1, §6.3 | Regime: W1/W2 were judged only on 2012–2018 (DEV and VAL are the same years, `r29.py:9`) and inside an uptrend gate. They were never seen in 2008/2020/2022. | State this limit next to the verdict, and require bear-market slices before any "drop". |
| M4 | §2.7, §4.1, §4.2 | "Tight stops contradicted" is generalised from the dip entry to all entries. Structural-stop entries are untested (CH4 shows the mechanism exists). G2 VAL was positive pooled. | Downgrade to "contradicted for the dip entry". Add a structural-stop test. |
| M5 | §2.5, §2.10 | MACD is graded "Contradicted" from an all-stocks cross-below-zero event and a v1 opinion, while admitting that confirmation was never tested. | Grade it "Unsupported / redundant". Add the R-per-trade argument (confirmation raises the entry vs the stop). |
| M6 | §3.2 | Detector spec: the Valid-TR invalidation conflicts with the 3-bar spring recovery, TR containment risks look-ahead, and there is no Phase B duration, P&F cause or weekly frame. | Define the evaluation order, compute containment only up to the confirmation bar, and add Phase B and weekly parameters. |
| M7 | Abstract, §3.1 | Selective reporting against Wyckoff: the W2 positive values (VAL +0.25 pooled; DEV average trade 8.58 vs 7.19%), the round 5 AR-trigger result (lowest 20%-fall rate), MQL5's 324-variant selection, and the CUR\|WEINV pass are left out. | Report both sides. Fix "0.6 to 6.0". |

### Minor

| # | Section | Issue | Fix |
|---|---|---|---|
| m1 | §4.1 step 3 | "1.5–2×" big-loss rate | 1.3–2.0× |
| m2 | §4.2 | Z1 "7–10 pts DD, 1.5–3.9 CAGR" | 0.7–9.6 pts DD (U40 only 0.7); 1.6–3.9 CAGR |
| m3 | §2.8, §4.2 | RSI>70 "+3.4% TEST" offered as support | Add t = 1.7 and VAL +0.3; call it noise |
| m4 | §2.3 | RISK OFF "0.2–2.1 on all five sets" quotes repo text that conflicts with the repo table (+0.6–0.8 holding every signal) | Quote both, or cite the table |
| m5 | §3.1, §4.2 | Distribution exit "~1.2 pts" vs the round 4 table (1.5–3.9 pts) | Cite the table |
| m6 | §7 | Bessembinder listed as CXO-corroborated; the verification note says CXO lacked the figure | Relabel "ASU summary" |
| m7 | §3.1 | MQL5 gold spring lacks "unverified", "best of 324 variants" and "30–55 daily trades, none significant" | Add them |
| m8 | §2.6 | Bulkowski's 1.8-point figure is cited without the conflicting 79% result | Add it |
| m9 | §3.2 | RS treated as suspect because cross-sectional momentum flipped | Separate within-range RS divergence from 12-1 momentum IC |
| m10 | §4.4 / §8 | "Added filters remove winners" is too broad, since the quality gate and R2 are filters that passed | Say "price-derived timing filters" |

---

## 7. Overall verdict

**Accept with major revisions.**

The report's advice for the existing LTI system is sound and well documented. Keep the wide 3×/10×ATR exits and the month-end SMA200 trend exit, and drop RSI>75 trims, the 21-EMA/50-day trails, VIX gates and MACD confirmation. Its Wyckoff verdict is not sound. Every Wyckoff test it cites used a rolling-40-bar proxy, inside an uptrend gate, without a structural stop, scored on portfolio CAGR or 12-month unstopped returns, and in a bull-only period. The one "robust" Wyckoff output is largely the SMA200 downtrend under another name. The paper should downgrade "spring failed / Wyckoff is only a risk veto" to "canonical Wyckoff untested; repo proxies add nothing beyond the trend template". It should fix the misattributed figures (FTD vs A+G, the quality-gate row, "0.6 to 6.0", "1.5–2×"), and it should make the R-based, structural-stop, range-based spring test the top item in its validation queue.
