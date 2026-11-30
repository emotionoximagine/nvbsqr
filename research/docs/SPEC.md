# Breakout Follow-Through Filter — Project Spec

**Goal:** turn the existing Turtle bot + screener into a supervised learning study that predicts which breakout signals follow through, and measure honestly whether filtering on that prediction improves the system.

**Deliverable:** a public GitHub repo (`breakout-filter`) with a README, reproducible scripts, a results table, three plots, and a 2-page write-up.

**Timeline:** ~6 weeks part-time. Phase 0 is independent of the ML and is worth doing even if you stop there.

---

## Phase 0 — Honest baseline for the existing bots (3–4 days)

Nothing below is meaningful without this. You need a number the filter has to beat, obtained without hindsight.

### 0.1 Split the history once, and don't look back

| Period | Name | Use |
|---|---|---|
| 2010-01-01 → 2017-12-31 | **Design sample** | parameter choice, feature design, everything |
| 2018-01-01 → 2021-12-31 | **Validation** | model/threshold selection |
| 2022-01-01 → 2026-06-30 | **Holdout** | touched ONCE, at the very end |

Write the holdout dates in the README before you start. The whole value of this project is being able to say you fixed them in advance.

### 0.2 Re-run the 912-configuration sweep on the design sample only

Record, for every configuration, the full result — not just the winner:
- annualized return, annualized volatility, Sharpe, max drawdown, number of trades
- store as `results/sweep_design.csv`, one row per configuration

Then produce a histogram of the 912 Sharpe ratios. This plot alone is worth a paragraph in an essay.

### 0.3 Deflated Sharpe ratio — the key number

The problem: if you test N configurations that all have **zero** true edge, the best one still looks good by luck. The deflated Sharpe ratio (Bailey & López de Prado) asks whether your winner beats what luck alone would produce.

**Step 1 — expected maximum Sharpe under no edge.**

$$SR_0 = \hat{\sigma}_{SR}\left[(1-\gamma)\,\Phi^{-1}\!\left(1-\frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1-\frac{1}{N e}\right)\right]$$

- $N$ = number of configurations tried = **912**
- $\hat{\sigma}_{SR}$ = standard deviation of the Sharpe ratios **across** those 912 configurations (from `sweep_design.csv`)
- $\gamma$ = Euler–Mascheroni constant = 0.5772
- $e$ = 2.71828
- $\Phi^{-1}$ = inverse normal CDF (`scipy.stats.norm.ppf`)

**Worked example** (replace with your real numbers). Say the 912 Sharpes have $\hat{\sigma}_{SR} = 0.30$ (annualized):

- $\Phi^{-1}(1 - 1/912) = \Phi^{-1}(0.998904) = 3.06$
- $N e = 912 \times 2.71828 = 2479.1$, so $\Phi^{-1}(1 - 1/2479.1) = \Phi^{-1}(0.999597) = 3.35$
- bracket $= (1 - 0.5772)(3.06) + (0.5772)(3.35) = 0.4228 \times 3.06 + 0.5772 \times 3.35 = 1.294 + 1.934 = 3.227$
- $SR_0 = 0.30 \times 3.227 = \mathbf{0.97}$

Read that out loud: **with 912 trials and that spread, a completely edgeless strategy family would still hand you a best-in-class Sharpe near 0.97.** That is the sentence that explains your live results.

**Step 2 — deflate your actual Sharpe.**

$$DSR = \Phi\!\left(\frac{(\hat{SR} - SR_0)\sqrt{T-1}}{\sqrt{1 - \gamma_3 \hat{SR} + \frac{\gamma_4 - 1}{4}\hat{SR}^2}}\right)$$

- $\hat{SR}$, $SR_0$ and $T$ must all be in the **same frequency**. Use daily: $\hat{SR}_{daily} = \hat{SR}_{annual}/\sqrt{252}$.
- $T$ = number of daily return observations
- $\gamma_3$ = skewness of the daily returns, $\gamma_4$ = kurtosis (not excess)

**Worked example.** Best configuration shows annualized Sharpe 1.20 over 10 years of daily data, returns with skew −0.2 and kurtosis 6:

1. $\hat{SR}_{daily} = 1.20 / \sqrt{252} = 1.20 / 15.875 = 0.0756$
2. $SR_{0,daily} = 0.97 / 15.875 = 0.0611$
3. $T = 2520$, so $\sqrt{T-1} = \sqrt{2519} = 50.19$
4. numerator $= (0.0756 - 0.0611) \times 50.19 = 0.0145 \times 50.19 = 0.728$
5. denominator $= \sqrt{1 - (-0.2)(0.0756) + \frac{6-1}{4}(0.0756)^2} = \sqrt{1 + 0.0151 + 1.25 \times 0.005715} = \sqrt{1 + 0.0151 + 0.0071} = \sqrt{1.0222} = 1.011$
6. $z = 0.728 / 1.011 = 0.720$
7. $DSR = \Phi(0.720) = \mathbf{0.76}$

Interpretation: about 76% confidence the true Sharpe is above zero — short of the 95% you'd want. Honest, publishable, and far more impressive than a raw "Sharpe 1.2".

### 0.4 Confidence interval by block bootstrap

Daily returns are autocorrelated, so resample **blocks**, not days.

1. Take the daily return series of the chosen configuration, length $T$.
2. Pick block length $b = 20$ (one trading month).
3. Draw $\lceil T/b \rceil$ blocks at random with replacement, concatenate, truncate to $T$.
4. Compute the Sharpe of that synthetic series.
5. Repeat 10,000 times → the 2.5th and 97.5th percentiles are your 95% interval.

Report: `Sharpe 1.20, 95% CI [0.41, 1.93]` — whatever it turns out to be.

### 0.5 Cost sensitivity

Re-run with round-trip costs of 0, 5, 10, 20 and 50 basis points. Plot Sharpe against cost. Note where it crosses zero. Trend systems often die between 10 and 30 bps, and knowing your break-even is an interview-grade answer.

### 0.6 Screener check

Your screener picks the tradeable universe, which is itself a selection decision:
- **Survivorship:** if the universe is today's listed names, delisted losers are missing. State this in the README even if you can't fix it.
- **Random baseline:** run the same strategy on 50 random draws of the same number of tickers from the same starting universe. Compare the screener's Sharpe to that distribution. Where does it fall — 90th percentile, or the middle?

---

## Phase 1 — Build the signal dataset (1.5 weeks)

### 1.1 Event definition

One row per breakout signal your engine fires, long side only for version 1. Across the **research universe** (`research/docs/UNIVERSE.md`: 18 rule-based ETFs, not the screener's picks - see AUDIT finding 5), 2010 → 2026. Expect a few thousand rows.

### 1.2 Label

Two prices, never mixed up:
- $C_0$ = the signal day's **close**. Known when the signal fires. Used for **features**.
- $P_0$ = the **next day's open**. The earliest price a trade can really get (AUDIT finding 4). Used for **labels**.

At the signal bar's close, define $ATR_{20}$. Enter at $P_0$, then walk forward bar by bar from the entry day (its high and low count), up to 60 trading days:

- **y = 1** if the price reaches $P_0 + 2 \times ATR_{20}$ before touching $P_0 - 1.5 \times ATR_{20}$
- **y = 0** if the stop is touched first, or neither is touched within 60 bars

Rules that keep it honest:
- if both levels are crossed within the same bar, count it as **0** (assume the worse fill)
- record `days_to_resolution` and `exit_reason` for diagnostics
- record the raw return too, so you can later check whether the filter kills big winners

### 1.3 Features — all computed from data up to and including the signal bar, nothing after

| # | Feature | Formula |
|---|---|---|
| 1 | `atr_pct` | $ATR_{20} / C_0$ |
| 2 | `dist_ma50` | $(C_0 - MA_{50}) / MA_{50}$ |
| 3 | `dist_ma200` | $(C_0 - MA_{200}) / MA_{200}$ |
| 4 | `ma_slope_50` | $(MA_{50} - MA_{50}^{[t-20]}) / MA_{50}^{[t-20]}$ |
| 5 | `vol_ratio` | breakout-day volume / mean volume over prior 20 days |
| 6 | `efficiency_60` | $\lvert C_0 - C_{-60}\rvert \big/ \sum_{i=1}^{60}\lvert C_{-i+1} - C_{-i}\rvert$ |
| 7 | `ret_63` | 3-month return |
| 8 | `ret_252` | 12-month return |
| 9 | `channel_width` | (20-day high − 20-day low) / $C_0$ |
| 10 | `rvol_20_60` | 20-day realized vol / 60-day realized vol |
| 11 | `mkt_above_200` | 1 if SPY > its 200-day MA, else 0 |
| 12 | `mkt_vol_ratio` | SPY 20-day realized vol / its 1-year median |
| 13 | `sector_mom` | sector ETF 63-day return |
| 14 | `rel_strength` | `ret_63` − SPY's 63-day return |

Two rules to state explicitly in the README, because a reviewer will look for them:
- **No forward data.** Every feature uses bars up to $t$ (prices as of $C_0$); the label uses bars after $t$ (entry at $P_0$). Nothing else crosses that line.
- **No point-in-time fundamentals.** Price and volume only, so there's no restatement problem.

### 1.4 Sanity checks before modeling

- base rate of y = 1 overall, and by year — if it swings wildly, say so
- feature distributions per class (box plots)
- correlation matrix; drop or note any pair above 0.9
- count of signals per year, to see whether 2020 or 2022 dominates the sample

---

## Phase 2 — Model (1 week)

### 2.1 Splitting

Train on the design sample, select the threshold on validation, touch the holdout once. Because a trade occupies up to 60 days, **purge** any training sample whose 60-day window overlaps the start of the validation period, and likewise at the validation/holdout boundary. A 60-day gap at each boundary is enough.

Never shuffle. Never use k-fold on rows.

### 2.2 Models, in this order

1. **Majority-class baseline** — predicts everything as the base rate. Any model must beat this.
2. **Logistic regression** with standardized features, L2 penalty. Report the coefficients — this is where the interpretable finding lives ("breakouts with high `vol_ratio` and positive `rel_strength` follow through more often").
3. **Gradient boosting** (`sklearn.ensemble.HistGradientBoostingClassifier`), shallow: `max_depth=3`, `learning_rate=0.05`, early stopping on validation. Report permutation importances.

Report for each: AUC, precision and recall at the chosen threshold, and a calibration plot (predicted probability vs. realized frequency in 10 bins). A well-calibrated 0.6 should win about 60% of the time.

### 2.3 Threshold

Pick the probability cut-off on the **validation** period only. Choose by expected value, not accuracy:

$$EV(p) = p \times (\text{avg win}) - (1-p) \times (\text{avg loss}) - \text{costs}$$

Take the smallest threshold whose EV is positive with a reasonable trade count. Record it, then freeze it.

---

## Phase 3 — Strategy evaluation (2–3 days)

Run the full system on the **holdout**, unfiltered vs. filtered, once.

| Metric | Unfiltered | Filtered | Δ |
|---|---|---|---|
| Annualized return | | | |
| Annualized volatility | | | |
| Sharpe | | | |
| Max drawdown | | | |
| Number of trades | | | |
| Hit rate | | | |
| Average win / average loss | | | |
| Time in market (%) | | | |
| Sharpe after 10 bps costs | | | |

Plus: equity curves on one chart, and a bar chart of Sharpe by year to see whether any improvement is broad or comes from one lucky year.

**Write the conclusion honestly.** Fewer trades with a similar Sharpe is still a result — it means the same performance with less capital at risk. No improvement is also a result.

---

## Repo layout

```
breakout-filter/
├── README.md              # question, method, results table, honest limitations
├── data/                  # cached OHLCV (gitignored), fetch script
├── src/
│   ├── universe.py        # screener logic, point-in-time notes
│   ├── signals.py         # Turtle breakout events → event table
│   ├── labels.py          # triple-barrier labeling
│   ├── features.py        # the 14 features, all as-of-signal
│   ├── model.py           # train / select threshold / predict
│   ├── backtest.py        # filtered vs unfiltered, costs
│   └── stats.py           # deflated Sharpe, block bootstrap
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_baseline_rigor.ipynb   # Phase 0
│   └── 03_results.ipynb
├── results/               # csv outputs + figures
└── report.md              # 2 pages: question, method, results, limits
```

The README is what admissions readers actually open. Lead with the question, the holdout dates, the headline table, and a "Limitations" section naming survivorship bias, the single asset class, and the number of effective independent trades.

---

## Schedule (from Sep 18)

| Dates | Work |
|---|---|
| Sep 18 – Sep 25 | Phase 0: sweep, deflated Sharpe, bootstrap, cost curve, screener vs random |
| Sep 26 – Oct 9 | Phase 1: event table, labels, 14 features, EDA |
| Oct 10 – Oct 16 | Phase 2: logistic → boosting, calibration, threshold on validation |
| Oct 17 – Oct 24 | Phase 3: holdout run, tables, plots |
| Oct 25 – Oct 31 | README, report.md, repo cleanup |
| November | Fold into resume, GT project essay, programming essay |

Target Georgia Tech's **Standard round, December 5**, not the October 15 early round.

---

## What it gives you in the application

**Resume (Projects), once results exist:**

> **ML Signal Filter for a Breakout System** — trained logistic-regression and gradient-boosting classifiers on [N] historical breakout events (2010–2026) to predict follow-through; walk-forward evaluation with purged splits raised out-of-sample Sharpe from [X] to [Y] after costs, on [Z]% fewer trades.

**GT project essay structure (750 words):**
1. The system and the live-vs-backtest gap — the question, not the brag.
2. The diagnosis: 912 configurations, and the expected best Sharpe under no edge (~0.97 in the example above).
3. The response: reframing signal selection as a supervised classification problem.
4. Results, whatever they are, with the holdout stated as fixed in advance.
5. Lessons: pre-registering the test period, purging overlapping labels, and pinning code versions so a backtest is reproducible.

**Programming essay (500 words):** Python (pandas, NumPy, scikit-learn), the backtesting engine, AWS deployment, MongoDB, REST data pipelines, Git.
