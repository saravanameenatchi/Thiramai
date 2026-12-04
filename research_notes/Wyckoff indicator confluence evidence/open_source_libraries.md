# Free / open-source libraries for a Wyckoff + indicator confluence system (US equities) — status as of 2026-12-03

**How to read these notes.**
- **Checked live:** the latest release version, release date and stated license for every Python package. They come from the PyPI JSON API (`https://pypi.org/pypi/<pkg>/json`), which I queried on 2026-12-03. The PyPI link for each package is given in the tables.
- **Not checked live:** GitHub star counts and last-commit dates. In this session, the GitHub API and HTML returned "access not enabled" (HTTP 403 to the session proxy). Mirror sites such as ecosyste.ms and libraries.io did not resolve. The star counts below are approximate figures from background knowledge before 2026, marked "~(unverified)". Treat them as an order of magnitude only.
- **Activity proxy:** the PyPI release date stands in for "last activity". A repository can have newer commits than its last release.
- **Untagged items:** anything not followed by a source is background knowledge that I did not re-check this session.

---

## 1. Market data (free): which source should feed daily/weekly OHLCV for US equities, and how do you get point-in-time S&P 500 membership?

### Takeaway
- **Pick:** yfinance as the bulk free OHLCV source for prototyping. Cross-check it against Stooq through pandas-datareader, and keep a keyed free API (Tiingo, or Massive/Polygon end-of-day) as a second source to reconcile against.
- **Membership:** take point-in-time S&P 500 membership from fja05680/sp500.
- **Bias:** no free source gives true survivorship-bias-free data. Delisted tickers mostly disappear from Yahoo, so any backtest on the current membership list is biased upward.

### Cited Findings
| Name | URL | License / terms | Lang | Latest release (PyPI) | Notes |
|---|---|---|---|---|---|
| yfinance | https://github.com/ranaroussi/yfinance · https://pypi.org/project/yfinance/ | Apache-2.0 (the code). Yahoo data is for personal use under Yahoo's ToS; it is not an official API | Python | 1.8.0, 2026-11-03 ([PyPI](https://pypi.org/pypi/yfinance/json)) | ~(unverified) 15k+ stars. Actively released. It scrapes unofficial endpoints, so it breaks or rate-limits from time to time. Adjusted prices are recomputed after the fact (not point-in-time). Delisted symbols are mostly unavailable. |
| pandas-datareader (Stooq, FRED, Fama-French readers) | https://github.com/pydata/pandas-datareader · https://pypi.org/project/pandas-datareader/ | BSD-3-Clause | Python | 0.11.1, 2026-06-24, requires Py>=3.11 ([PyPI](https://pypi.org/pypi/pandas-datareader/json)) | Was dormant for years (0.10.0 came out in 2021), but has been revived with a 2026 release. Many readers (Yahoo, IEX, etc.) are long broken. Stooq and FRED are the useful ones. |
| Stooq (data site, via pandas-datareader or direct CSV) | https://stooq.com | Free website; no formal API ToS | – | – | Free daily US EOD history in bulk. Quality is reasonable but not audited. Useful as a second source to reconcile yfinance against. |
| Alpha Vantage (free tier) | https://www.alphavantage.co · Python client https://github.com/RomelTorres/alpha_vantage | Freemium. Client is MIT | Python client | Client 3.0.0, 2024-07-18 ([PyPI](https://pypi.org/pypi/alpha_vantage/json)) | Free tier is about 25 requests/day and 5/min, which is useless for scanning 500 names daily ([macroption](https://www.macroption.com/alpha-vantage-api-limits/); [multiples.vc 2026](https://multiples.vc/compare/alpha-vantage-api-alternatives)). Those are third-party figures, not AV's own page. The client library is stale. |
| Tiingo (free tier) | https://api.tiingo.com · client https://github.com/hydrosquall/tiingo-python | Freemium. Client is MIT | Python client | Client 0.16.1, 2025-04-05 ([PyPI](https://pypi.org/pypi/tiingo/json)) | Free plan: 50 requests/hour, 1,000/day, 1 GB/month ([Tiingo IEX product page](https://api.tiingo.com/products/iex-api)). A 500 unique symbols/month cap is claimed only by a third-party review ([daytradereview](https://daytradereview.com/tiingo-review)), not verified. Redistribution licensing is restricted ([Tiingo docs](https://api.tiingo.com/documentation)). |
| Massive (formerly Polygon.io), free "Basic" tier | https://massive.com · clients `polygon-api-client` and `massive` on PyPI | Freemium. Clients are MIT | Python | `massive` 2.12.1, 2026-12-02 ([PyPI](https://pypi.org/pypi/massive/json)). `polygon-api-client` 1.16.3, 2025-10-30 ([PyPI](https://pypi.org/pypi/polygon-api-client/json)) | Polygon rebranded to Massive. Existing keys and api.polygon.io keep working ([apicostcalc](https://apicostcalc.com/blog/polygon-massive-rebrand-api-pricing.html)). Free tier is 5 requests/min ([Massive KB](https://massive.com/knowledge-base/article/what-is-the-request-limit-for-massives-restful-apis)), end-of-day data, about 2 years of history per third-party sources ([apis.io](https://apis.io/plans/polygon/polygon-plans-pricing/)). One source says 15-min delayed data instead, so sources conflict. Grouped-daily endpoints make whole-market EOD possible within 5 calls/min. |
| OpenBB Platform | https://github.com/OpenBB-finance/OpenBB · https://pypi.org/project/openbb/ | Apache-2.0 (code, per PyPI). Each data provider has its own ToS and keys | Python | 5.0.0, 2026-09-29 ([PyPI](https://pypi.org/pypi/openbb/json)) | ~(unverified) 30k+ stars. A unified wrapper over many providers (yfinance, FMP, Polygon, Tiingo, FRED, SEC…). Heavy install. Major versions change the API. Adds no data of its own. |
| SEC EDGAR via edgartools | https://github.com/dgunning/edgartools · https://pypi.org/project/edgartools/ | MIT. EDGAR data is public domain (SEC fair-access rule: declared User-Agent, ≤10 req/s) | Python | 6.5.0, 2026-11-30, very active ([PyPI](https://pypi.org/pypi/edgartools/json)) | Filings, XBRL financials, Form 4 insider and 13F data. Good for fundamental or insider confluence filters. Not a price source. |
| FRED (VIX = VIXCLS, rates) via fredapi or pandas-datareader | https://fred.stlouisfed.org · https://github.com/mortada/fredapi | fredapi license field blank on PyPI. FRED is free with an API key | Python | fredapi 0.5.2, 2024-05-05 ([PyPI](https://pypi.org/pypi/fredapi/json)) | Stable, low-maintenance. pandas-datareader's FRED reader needs no key. Some FRED series carry third-party copyright notices. |
| Nasdaq Data Link (ex-Quandl) | https://data.nasdaq.com · https://github.com/Nasdaq/data-link-python | Client MIT. Most equity datasets are paid | Python | 1.0.4, 2022-08-29 ([PyPI](https://pypi.org/pypi/nasdaq-data-link/json)) | Stale client. The free WIKI prices dataset stopped updating in 2018. Today it is mostly a paid route (e.g. Sharadar). |
| fja05680/sp500 (point-in-time S&P 500 constituents) | https://github.com/fja05680/sp500 | Repo license not verified | CSV + Python notebooks | Not on PyPI. Commit activity not verifiable this session | Historical S&P 500 membership back to 1996 as dated ticker lists, built from Wikipedia change tables. Known issues: ticker changes and renames, and gaps before about 2000. |

### Inferences
- **Survivorship bias.** A survivorship-bias-free US universe really needs delisted prices. Free sources (Yahoo, Stooq, Tiingo free) are patchy for delisted names. Truly bias-free sets (CRSP, Norgate, Sharadar) are paid. A practical approach:
  - point-in-time membership from fja05680
  - prices from yfinance/Stooq
  - an explicit count of membership-days with missing price data
  - stating that bias as a limitation of every backtest
- **Weekly bars.** Resample daily bars locally with W-FRI, and use only fully closed weeks for signals. Do not rely on vendor weekly bars, whose last bar is partial.

### Gaps
- Live GitHub stars and commit dates for all repos (GitHub blocked in this session).
- fja05680/sp500 license and its latest update date were not verified.
- Massive free-tier history depth (2 years?) and whether delisted tickers are included were not confirmed on massive.com/pricing.
- Tiingo's monthly symbol cap is unverified.
- The current text of Yahoo's ToS was not fetched.

---

## 2. Indicators: which library should compute RSI/MACD/ATR/OBV/MFI/ADX/VWAP-style confluence inputs?

### Takeaway
- **Pick:** TA-Lib (BSD, C core, fast, very stable and still releasing) as the reference implementation.
- **Fallback:** pandas-ta-classic (MIT, active) when pandas-native or pure-Python is needed.
- **Original pandas-ta:** avoid it. Its GitHub repo returned 404 to my fetch this session, its last PyPI release is a Sept 2025 beta, and a maintainer archive threat has been reported.
- **Live scanning:** talipp, for incremental updates.

### Cited Findings
| Name | URL | License | Lang | Latest release (PyPI) | Strengths / caveats |
|---|---|---|---|---|---|
| TA-Lib (C library + Python wrapper) | https://github.com/TA-Lib/ta-lib-python · https://github.com/TA-Lib/ta-lib · https://pypi.org/project/TA-Lib/ | BSD-2 (license field blank on PyPI) | C core, Cython wrapper | 0.8.3.post1, 2026-11-21, requires Py>=3.9 ([PyPI](https://pypi.org/pypi/TA-Lib/json)) | ~(unverified) 10k+ stars (wrapper). About 150 indicators plus 61 candlestick patterns. The de facto standard and fast. Historically a pain to install because it needs the C library, though recent versions ship wheels. Some indicators have unstable warm-up periods (EMA-based, e.g. RSI/ADX), so you need lookback padding. |
| pandas-ta (original, twopirllc) | https://github.com/twopirllc/pandas-ta · https://pypi.org/project/pandas-ta/ | License moved to pandas-ta.dev (not fetched). Earlier versions were MIT | Python | 0.4.71b0, 2025-09-14, a pre-release / "4 - Beta", requires Py>=3.12 ([PyPI](https://pypi.org/project/pandas-ta/)) | **Status risk.** The GitHub URL returned HTTP 404 to WebFetch on 2026-12-03, so the repo may be deleted, moved or private (not independently confirmed). A fork's PyPI page quotes the maintainer: "unless significant additional support is provided by July 1st, 2026, this widely used library will be archived" ([search summary of pandas-ta-openbb PyPI](https://pypi.org/project/pandas-ta-openbb/)). Only beta releases are left, and they require Python 3.12+. |
| pandas-ta-classic (community fork) | https://github.com/xgboosted/pandas-ta-classic · https://pypi.org/project/pandas-ta-classic/ | MIT | Python | 0.9.0, 2026-10-28 ([PyPI](https://pypi.org/pypi/pandas-ta-classic/json)) | Keeps the pandas-ta `df.ta.*` API, is MIT-licensed and actively released. The best pandas-native replacement. Smaller community. |
| ta (bukosabino) | https://github.com/bukosabino/ta · https://pypi.org/project/ta/ | MIT | Python | 0.11.0, 2023-11-02 ([PyPI](https://pypi.org/pypi/ta/json)) | Simple pandas API with about 40 indicators, including volume ones (OBV, CMF, MFI, VPT, EoM, VWAP). No release for 3 years, so it is effectively in maintenance. |
| tulipy | https://github.com/cirla/tulipy · https://pypi.org/project/tulipy/ | LGPL-3.0 | C (Tulip Indicators) + Python | 0.4.0, 2019-04-11 ([PyPI](https://pypi.org/pypi/tulipy/json)) | Fast, but unmaintained since 2019, so wheels may fail on modern Python. Avoid. |
| finta | https://github.com/peerchemist/finta · https://pypi.org/project/finta/ | LGPLv3+ | Python | 1.3, 2021-04-03 ([PyPI](https://pypi.org/pypi/finta/json)) | Unmaintained since 2021. Some indicator formulas are known to differ from TA-Lib. Avoid. |
| talipp (incremental) | https://github.com/nardew/talipp · https://pypi.org/project/talipp/ | MIT (license field blank on PyPI) | Python | 2.7.0, 2025-09-09 ([PyPI](https://pypi.org/pypi/talipp/json)) | Updates indicators in O(1) per new bar. Good for a streaming or daily scanner, and naturally free of look-ahead. Smaller indicator set and slower in bulk. |
| polars_ta (wukan1986) | https://github.com/wukan1986/polars_ta · https://pypi.org/project/polars-ta/ | MIT | Python / Polars expressions | 0.5.18, 2026-10-20 ([PyPI](https://pypi.org/pypi/polars-ta/json)) | Native Polars expressions that run fast across many symbols with `over("ticker")`. Docs are partly in Chinese. Has a TA-Lib-compatible namespace. |
| polars-talib (polars_ta_extension, Yvictor) | https://github.com/Yvictor/polars_ta_extension · https://pypi.org/project/polars-talib/ | License field blank on PyPI | Rust/Python Polars plugin wrapping TA-Lib | 0.2.1, 2026-10-18, requires Py>=3.10 ([PyPI](https://pypi.org/pypi/polars-talib/json)) | TA-Lib numbers at Polars speed. Version 0.x with a small user base. |
| vectorbt IndicatorFactory | https://github.com/polakowo/vectorbt · https://pypi.org/project/vectorbt/ | **Apache-2.0 + Commons Clause** (not OSI open source; no selling of products or services whose value derives substantially from it) ([README](https://raw.githubusercontent.com/polakowo/vectorbt/master/README.md); [vectorbt.dev/terms](https://vectorbt.dev/terms)) | Python + Numba | 1.2.2, 2026-11-28, requires Py 3.11–3.14 ([PyPI](https://pypi.org/pypi/vectorbt/json)) | Wraps TA-Lib, pandas-ta and ta indicators into vectorized, parameter-grid-able objects. Great for parameter sweeps. The license restriction matters only if you would sell a product built on it. |

### Inferences
- **Pin a reference implementation.** Use TA-Lib to compute indicators. If any are reimplemented in Polars or pandas, check they match TA-Lib on a fixture, because libraries differ on RSI/ATR smoothing (Wilder vs EMA vs SMA seeds).
- **Volume indicators for Wyckoff confirmation** (OBV, A/D, CMF, MFI, VWAP, relative volume) are available in TA-Lib plus a few lines of custom code. None of the libraries above implement Weis Wave.

### Gaps
- Whether the twopirllc/pandas-ta repo is deleted, private or renamed could not be confirmed (404 only). The current pandas-ta license text could not be fetched (pandas-ta.dev is blocked in this session).
- Star counts are unverified.

---

## 3. Pattern / structure detection for Wyckoff: what exists for swings, ranges, phases, P&F, volume profile?

### Takeaway
- **No mature open-source Wyckoff detection library exists.** My search returned only generated tutorial pages and TradingView Pine scripts, not credible GitHub libraries. Wyckoff logic (trading range, SC/AR/ST, Spring/UTAD, SOS/LPS) will have to be custom-built.
- **Pick these building blocks:**
  - `scipy.signal.find_peaks` or a custom ATR-based zigzag for swings
  - `ruptures` for range and regime breaks
  - `hmmlearn` (or a simple volatility/trend state model) for regime context
  - `stumpy` for "find similar historical structures"
  - `pypnf` for Point-and-Figure counts (GPL-2)

### Cited Findings
| Name | URL | License | Latest release (PyPI) | Relevance / caveats |
|---|---|---|---|---|
| scipy.signal.find_peaks | https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html | BSD-3 | (SciPy itself is actively released) | Has prominence, distance and width filters, which is enough for pivot highs/lows. **Look-ahead trap:** a peak at bar t is only confirmed `distance` bars later. Signals must be lagged to the confirmation bar. |
| zigzag (jbn) | https://github.com/jbn/ZigZag · https://pypi.org/project/zigzag/ | BSD-3-Clause | 0.3.2, 2022-08-06 ([PyPI](https://pypi.org/pypi/zigzag/json)) | Small Cython zigzag on % thresholds. Stale, and wheels for new Python versions may be missing. Easy to reimplement in about 30 lines. |
| smartmoneyconcepts (joshyattridge) | https://github.com/joshyattridge/smartmoneyconcepts · https://pypi.org/project/smartmoneyconcepts/ | License field blank on PyPI | 0.0.27, 2026-04-03 ([PyPI](https://pypi.org/pypi/smartmoneyconcepts/json)) | Swing highs/lows, BOS/CHoCH, order blocks, liquidity sweeps. Closest in spirit to Wyckoff springs and upthrusts (liquidity grabs), but it is ICT/SMC, not Wyckoff. Early version (0.0.x). Check its swing function for future-bar usage. |
| ruptures (change-point detection) | https://github.com/deepcharles/ruptures · https://pypi.org/project/ruptures/ | BSD-2-Clause | 1.1.10, 2025-09-10, Py<3.14 ([PyPI](https://pypi.org/pypi/ruptures/json)) | PELT, Binseg, window and kernel methods for detecting when a trend ends and a trading range starts. Offline segmentation uses the whole series, so it has look-ahead. For backtests, run it in an expanding window only. Not yet supported on Py 3.14. |
| hmmlearn | https://github.com/hmmlearn/hmmlearn · https://pypi.org/project/hmmlearn/ | BSD (license field blank on PyPI) | 0.3.3, 2024-10-31 ([PyPI](https://pypi.org/pypi/hmmlearn/json)) | Gaussian HMM for regimes. Releases are infrequent, and as far as I know (not re-checked) the README says it is in "limited maintenance mode". Smoothed state probabilities (predict) use future data, so use filtered or forward probabilities only. |
| tsfresh | https://github.com/blue-yonder/tsfresh · https://pypi.org/project/tsfresh/ | MIT | 0.21.2, 2026-05-31 ([PyPI](https://pypi.org/pypi/tsfresh/json)) | Bulk feature extraction (hundreds of features) for ML classification of a range as accumulation or distribution. Heavy, and carries a large overfitting risk. |
| stumpy (matrix profile) | https://github.com/TDAmeritrade/stumpy · https://pypi.org/project/stumpy/ | BSD-3-Clause | 1.14.1, 2026-02-08 ([PyPI](https://pypi.org/pypi/stumpy/json)) | Motif and anomaly discovery, i.e. finding past windows that look like a Spring→SOS shape. Well maintained (it has moved under a stumpy-dev organisation). |
| pypnf (Point & Figure) | https://github.com/swaschke/pypnf · https://pypi.org/project/pypnf/ | **GPL-2** | 0.9, 2026-06-20 ([PyPI](https://pypi.org/pypi/pypnf/json)) | P&F charts, signals, and box and reversal settings. Useful for Wyckoff horizontal "cause" counts. GPL is copyleft and matters only if you distribute code. |
| py-market-profile (bfolkens) | https://github.com/bfolkens/py-market-profile · https://pypi.org/project/marketprofile/ | BSD | 0.2.0, 2020-01-19 ([PyPI](https://pypi.org/pypi/marketprofile/json)) | Market and volume profile (POC, value area). Stale and needs intraday data. |
| market-profile (pranshu0210) | https://pypi.org/project/market-profile/ | MIT | 0.1.1, 2018-06-23 ([PyPI](https://pypi.org/pypi/market-profile/json)) | Abandoned. |
| GitHub / TradingView "Wyckoff" projects | e.g. [Wyckoff Event Detection (Alpha Extract), open-source Pine](https://www.tradingview.com/script/CReJpjHe-Wyckoff-Event-Detection-Alpha-Extract) | TradingView House Rules / MPL-2.0 by default for open scripts | – | Search results showed no credible Python GitHub Wyckoff library, only generated tutorials ([codepal](https://codepal.ai/chat/query/CUrC54pc/wyckoff-method-stock-analysis-python)) and Pine scripts. They use pivot high/low trading-range detection with variable lookback, relative-volume spikes, and Spring/Upthrust labels ([TradingView search](https://www.tradingview.com/scripts/search/Wyckoff)). Use them for rule ideas only. Many repaint (they use future pivots). |

### Inferences
- **Weis Wave and volume-by-wave** need no library. They can be computed from the zigzag legs, cumulative volume per leg, in pandas or Polars.
- **Volume-by-price on daily data** can be approximated with `numpy.histogram` weighted by volume. True market profile needs intraday data.
- **Look-ahead is the central risk** for every structure detector here: pivots, change points and HMM smoothing all see future bars. The scanner must timestamp each detected event at its confirmation bar, not at the pivot bar.

### Gaps
- A direct GitHub search for "wyckoff" repos (stars, quality) was not possible because GitHub is blocked in this session. Do a manual GitHub topic search (`topic:wyckoff`) before concluding nothing reusable exists.
- Licenses for smartmoneyconcepts and hmmlearn were not confirmed (PyPI field blank).

---

## 4. Backtesting: which engines handle multi-symbol portfolios, partial exits, and weekly+daily timeframes without look-ahead?

### Takeaway
- **Default pick:**
  - vectorbt (open version) for fast research sweeps. It is Commons Clause, which is fine for personal or internal use.
  - zipline-reloaded (Apache-2.0, active) or a small custom event loop for the canonical portfolio backtest.
- **Avoid for anything you might distribute or sell:**
  - backtesting.py (AGPL, and single-asset only)
  - PyBroker (Commons Clause)
  - backtrader (GPLv3, no release since 2023)
- **Lean** (Apache-2.0) is the most complete, but needs a heavy C#/Docker stack.

### Cited Findings
| Name | URL | License | Latest release | Multi-symbol portfolio / partial exits / MTF notes |
|---|---|---|---|---|
| backtrader | https://github.com/mementum/backtrader · https://pypi.org/project/backtrader/ | GPLv3+ | 1.9.78.123, 2023-04-19 ([PyPI](https://pypi.org/pypi/backtrader/json)) | Event-driven, multi-data and multi-timeframe (resampledata with correct alignment), with partial order sizes. The author stopped active development years ago. It still works but is slow, and community forks exist. |
| backtesting.py | https://github.com/kernc/backtesting.py · https://pypi.org/project/backtesting/ | **AGPL-3.0** ([PyPI](https://pypi.org/pypi/backtesting/json)) | 0.6.6, 2026-07-22 | Single instrument per run (no portfolio). Supports partial closes (`trade.close(portion)`). Has `resample_apply` for higher-timeframe indicators. Nice HTML plots. AGPL means a network-served app must release its source. |
| vectorbt (open) | https://github.com/polakowo/vectorbt | Apache-2.0 + Commons Clause | 1.2.2, 2026-11-28 ([PyPI](https://pypi.org/pypi/vectorbt/json)) | Vectorized multi-symbol portfolios with cash sharing (`group_by` / `cash_sharing`). Partial exits through `from_orders` or `from_order_func`. Very fast parameter sweeps. Multi-timeframe is manual: resample, `shift(1)`, reindex with forward fill. License caveat above. |
| vectorbt PRO | https://vectorbt.pro | **Paid, closed** (sponsorship / subscription) | – | Superset with MTF helpers, better partial-order handling, etc. Not free. |
| zipline-reloaded | https://github.com/stefan-jansen/zipline-reloaded · https://pypi.org/project/zipline-reloaded/ | Apache-2.0 | 3.2.1, 2026-10-25, Py 3.11–3.14 ([PyPI](https://pypi.org/pypi/zipline-reloaded/json)) | Event-driven, multi-asset, Pipeline API. Daily bars natively. Weekly logic is done through schedule_function and Pipeline factors, which are look-ahead-safe by design. Data bundle ingestion has a learning curve. |
| bt | https://github.com/pmorissette/bt · https://pypi.org/project/bt/ | MIT | 1.4.1, 2026-10-10 ([PyPI](https://pypi.org/pypi/bt/json)) | Portfolio allocation and rebalancing trees. Not suited to discretionary entries/exits with partial stops on individual trades. |
| QuantConnect Lean engine | https://github.com/QuantConnect/Lean · CLI https://pypi.org/project/lean/ | Apache-2.0 | lean CLI 1.0.234, 2026-11-18 ([PyPI](https://pypi.org/pypi/lean/json)) | Institutional-grade: multi-asset, consolidators for weekly bars, fills and fees, partial liquidation. C# core with Python algorithms, and local running needs Docker plus your own data. QuantConnect cloud data is free in-browser only, not downloadable. |
| nautilus_trader | https://github.com/nautechsystems/nautilus_trader · https://pypi.org/project/nautilus_trader/ | LGPL-3.0-or-later | 1.231.0, 2026-08-02, Py 3.12–3.14 ([PyPI](https://pypi.org/pypi/nautilus_trader/json)) | Rust core with high performance and realistic event-driven multi-venue simulation. Overkill and complex for a daily EOD equity swing system. |
| freqtrade | https://github.com/freqtrade/freqtrade | GPL-3.0-only | 2026.11, 2026-11-30 ([PyPI](https://pypi.org/pypi/freqtrade/json)) | Crypto exchanges only, so not usable for US equities. Its `informative` multi-timeframe merge pattern is a good look-ahead-safe design reference. |
| PyBroker | https://github.com/edtechre/pybroker · https://pypi.org/project/lib-pybroker/ | **Apache 2.0 with Commons Clause** ([PyPI](https://pypi.org/pypi/lib-pybroker/json)) | 2.0.3, 2026-11-15 | Multi-symbol, built-in walk-forward and bootstrap metrics, Alpaca/yfinance data. Commons Clause restricts selling. |
| fastquant | https://github.com/enzoampil/fastquant | License field blank | 0.1.8.1, 2023-01-04 ([PyPI](https://pypi.org/pypi/fastquant/json)) | A thin backtrader wrapper. Stale. Avoid. |

### Inferences
- **Weekly + daily without look-ahead**, in any engine:
  1. Compute weekly features on W-FRI bars.
  2. Shift them by one week (or align them to the Friday close).
  3. Forward-fill them onto daily bars dated after the weekly close.
  - Only backtrader (resampledata), Lean (consolidators) and zipline (Pipeline) enforce this structurally. vectorbt and backtesting.py rely on the user doing it right.
- **Partial exits** (e.g. take half at 2R, trail the rest) are cleanest in backtrader, Lean, backtesting.py (single symbol) and vectorbt `from_order_func`.
- **Simplest license-clean, free and active stack:** zipline-reloaded or a custom pandas/Polars event loop, plus a vectorbt-style vectorized pre-screen.

### Gaps
- The current backtrader GitHub commit activity could not be checked (PyPI shows no release since 2023).
- vectorbt PRO pricing was not fetched.

---

## 5. Validation / statistics: what tools support robust out-of-sample testing, multiple-testing correction and the deflated Sharpe ratio?

### Takeaway
- **Pick:**
  - `arch` (NCSA, active, v9.0.0) for SPA / StepM / MCS and block bootstrap
  - skfolio (BSD-3) or scikit-learn TimeSeriesSplit for purged or walk-forward CV
  - quantstats or empyrical-reloaded for metrics and tearsheets
- **Deflated Sharpe:** no maintained free package. Implement the Bailey & López de Prado formula directly (about 20 lines).
- **mlfinlab** is now a paid, all-rights-reserved product.

### Cited Findings
| Name | URL | License | Latest release | Notes |
|---|---|---|---|---|
| quantstats | https://github.com/ranaroussi/quantstats · https://pypi.org/project/quantstats/ | Apache-2.0 | 0.0.86, 2026-09-27 ([PyPI](https://pypi.org/pypi/quantstats/json)) | HTML tearsheets and metrics versus a benchmark (SPY). Still 0.0.x, and there have been occasional pandas-version breakages. |
| empyrical-reloaded | https://github.com/stefan-jansen/empyrical-reloaded · https://pypi.org/project/empyrical-reloaded/ | Apache-2.0 | 0.7.3, 2026-11-16 ([PyPI](https://pypi.org/pypi/empyrical-reloaded/json)) | Maintained fork of Quantopian empyrical. Core risk and return metrics. |
| pyfolio-reloaded | https://github.com/stefan-jansen/pyfolio-reloaded · https://pypi.org/project/pyfolio-reloaded/ | Apache-2.0 | 0.10.3, 2026-12-02 ([PyPI](https://pypi.org/pypi/pyfolio-reloaded/json)) | Tearsheets including round-trip trade analysis. Works with zipline-reloaded. |
| alphalens-reloaded | https://github.com/stefan-jansen/alphalens-reloaded · https://pypi.org/project/alphalens-reloaded/ | Apache-2.0 | 0.5.1, 2026-10-26 ([PyPI](https://pypi.org/pypi/alphalens-reloaded/json)) | Factor and signal IC, quantile forward returns. Good for testing whether a confluence score predicts 1/5/20-day returns cross-sectionally. |
| mlfinlab (Hudson & Thames) | https://github.com/hudson-and-thames/mlfinlab · https://hudsonthames.org | **Proprietary, "all rights reserved", paid subscription.** Not on PyPI (the JSON API returned an error). Old BSD forks exist but are frozen ([QuantConnect docs on purchase flow](https://www.quantconnect.com/docs/v2/drafts/mlfinlab); [search summary of repo license](https://github.com/snowr/mlfinlab)) | – | Triple-barrier labeling, purged k-fold, DSR. Not free. |
| arch (Kevin Sheppard) | https://github.com/bashtage/arch · https://pypi.org/project/arch/ | NCSA (permissive, BSD-like) | 9.0.0, 2026-11-11 ([PyPI](https://pypi.org/pypi/arch/json)) | `arch.bootstrap.SPA` (Hansen's Superior Predictive Ability), `StepM` (Romano-Wolf), `MCS`, and the stationary, circular-block and moving-block bootstraps. The right tool for testing whether the best rule variant beats the benchmark after data snooping. |
| skfolio | https://github.com/skfolio/skfolio · https://pypi.org/project/skfolio/ | BSD-3-Clause | 1.15.10, 2026-12-02 ([PyPI](https://pypi.org/pypi/skfolio/json)) | Portfolio optimization on scikit-learn. Includes `WalkForward` and `CombinatorialPurgedCV` model-selection splitters, a free alternative to mlfinlab's purged CV. Not checked this session. |
| scikit-learn TimeSeriesSplit | https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html | BSD-3 | (active) | Expanding-window CV with a `gap` parameter for embargo. No purging of overlapping labels. |
| Deflated Sharpe Ratio | Paper: Bailey & López de Prado (2014), SSRN 2460551 | – | – | I found no maintained standalone OSS package (not searched exhaustively). Implement it from the paper using skew, kurtosis, number of trials and the variance of trial Sharpes. Some small gists and blog implementations exist. |

### Inferences
- **Validation stack:**
  1. walk-forward or purged CV (skfolio or TimeSeriesSplit)
  2. per-variant out-of-sample returns, run through arch SPA/StepM across all tried parameter sets
  3. a self-coded DSR using the count of trials
  4. block bootstrap of trade returns for confidence intervals
  5. quantstats or pyfolio for reporting

### Gaps
- Not verified this session: skfolio's CombinatorialPurgedCV API surface, and whether any PyPI package (e.g. `pypbo`) provides DSR or PBO with active maintenance.

---

## 6. Charting / visual review: what is best for reviewing detected Wyckoff structures on charts?

### Takeaway
- **Pick:**
  - plotly (MIT, very active) for interactive annotated review notebooks and HTML
  - mplfinance for static batch PNGs (stale but stable)
  - TradingView lightweight-charts (Apache-2.0) for a custom web review UI
- **Pine Script** is free to use on TradingView's free tier and good for visual cross-checking. It is not open source and cannot be run offline or in bulk.

### Cited Findings
| Name | URL | License | Latest release | Notes |
|---|---|---|---|---|
| mplfinance | https://github.com/matplotlib/mplfinance · https://pypi.org/project/mplfinance/ | BSD-style | 0.12.10b0, 2023-08-02 ([PyPI](https://pypi.org/pypi/mplfinance/json)) | Candles plus volume panels, `addplot`, `hlines` and `alines` for TR boxes and event markers. No release in about 3 years, still beta. Static only. |
| plotly | https://github.com/plotly/plotly.py · https://pypi.org/project/plotly/ | MIT | 7.2.0, 2026-11-24 ([PyPI](https://pypi.org/pypi/plotly/json)) | Interactive candlestick charts with shapes and annotations, which suit range boxes and SC/ST/Spring labels. Exports to HTML. Slower with many bars and subplots. Dash (MIT) is available for a review app. |
| lightweight-charts (TradingView JS) | https://github.com/tradingview/lightweight-charts | Apache-2.0. Requires TradingView attribution or logo | JS/TS | Not on PyPI. Activity not verifiable this session | Very fast, TradingView-like canvas charts with markers and price lines. |
| lightweight-charts-python (louisnw01) | https://github.com/louisnw01/lightweight-charts-python · https://pypi.org/project/lightweight-charts/ | MIT | 2.1, 2024-09-28 ([PyPI](https://pypi.org/pypi/lightweight-charts/json)) | Python wrapper (pywebview, Jupyter, Streamlit). No release since Sept 2024, so the maintenance risk is moderate. |
| bokeh | https://github.com/bokeh/bokeh · https://pypi.org/project/bokeh/ | BSD-3-Clause | 3.10.2, 2026-11-05 ([PyPI](https://pypi.org/pypi/bokeh/json)) | Interactive, server-capable. Candlesticks need manual glyphs, and there are fewer finance helpers than plotly. backtesting.py's plots use it. |
| TradingView Pine Script | https://www.tradingview.com/pine-script-docs/ | Proprietary platform. Open-source scripts published under TradingView House Rules (MPL-2.0 default) | Pine v6 | The free tier limits indicators per chart and alerts. No bulk export of signals or backtests via API. Useful for visual parity checks against Python output. |

### Inferences
- Use plotly HTML per detected candidate: TR box, labeled events, volume colored by Weis wave. Batch-render to a folder for human review.

### Gaps
- Not checked: the lightweight-charts JS release cadence and star count (GitHub blocked), and the TradingView free-tier limits as of Dec 2026.

---

## 7. Screening / orchestration: how should the nightly multi-symbol scan be run?

### Takeaway
- **Pick:**
  - Polars (fast, lazy and multi-symbol `over("ticker")` windows) plus DuckDB (SQL over Parquet) on a local Parquet store of EOD bars
  - OpenBB optional as a provider abstraction
- **Avoid finviz scraping** for anything beyond personal manual use, because of ToS and fragility.

### Cited Findings
| Name | URL | License | Latest release | Notes |
|---|---|---|---|---|
| Polars | https://github.com/pola-rs/polars · https://pypi.org/project/polars/ | MIT | 2.2.0, 2026-11-24, Py>=3.11 ([PyPI](https://pypi.org/pypi/polars/json)) | Polars is now on 2.x, so APIs changed versus 1.x tutorials. Combine with polars_ta or polars-talib for indicators. |
| DuckDB | https://github.com/duckdb/duckdb · https://pypi.org/project/duckdb/ | MIT (license field blank on PyPI) | 2.0.1, 2026-11-20 ([PyPI](https://pypi.org/pypi/duckdb/json)) | DuckDB is now 2.x. Window functions and ASOF JOIN, which is ideal for point-in-time joins (membership, fundamentals by filing date) without look-ahead. Reads Parquet directly. |
| OpenBB Platform | https://github.com/OpenBB-finance/OpenBB | Apache-2.0 | 5.0.0, 2026-09-29 ([PyPI](https://pypi.org/pypi/openbb/json)) | Has screener endpoints, but they rely on provider keys (e.g. FMP, which is freemium). A useful abstraction, but adds dependency weight. |
| finviz (mariostoev) / finvizfinance (lit26) | https://github.com/mariostoev/finviz · https://github.com/lit26/finvizfinance | MIT both | finviz 2.1.0, 2026-11-01 ([PyPI](https://pypi.org/pypi/finviz/json)). finvizfinance 1.7.1, 2026-11-18 ([PyPI](https://pypi.org/pypi/finvizfinance/json)) | HTML scrapers. Finviz's terms prohibit automated scraping (background knowledge, terms page not fetched). Results are current-snapshot only (no history), so they cannot be used for backtests. Liable to break or IP-block. |

### Inferences
- **Proposed pipeline:**
  1. Nightly yfinance or Massive grouped-daily pull.
  2. Store it in Parquet partitioned by year.
  3. Run a Polars scan (indicators, swing pivots, TR detection, confluence score).
  4. Use DuckDB ASOF joins to S&P membership and EDGAR fundamentals.
  5. Write the candidate list to the plotly charts for review.
- **Scheduler:** cron or a simple Python scheduler is enough. Prefect or Dagster would be overkill (not researched).

### Gaps
- The current text of the Finviz ToS was not fetched.
- Polars 2.x and DuckDB 2.x breaking changes were not reviewed.
