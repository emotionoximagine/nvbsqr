# Can Machine Learning Tell Which Breakouts Will Follow Through?

*The Turtle breakout signal on 18 ETFs, 2010-2026*

---

## Abstract

A 20-day breakout, buying when a market closes at its highest level in 20 trading days, is the entry signal of the classic Turtle trading system and of the live bot this study examines. The question is whether machine learning can tell the breakouts that will follow through from those that will fail, using only what is known at the signal close.

Before any modelling, the original backtest was audited and corrected: its entry and exit channels were each one day short, it filled trades at a price nobody could get, and its ticker universe had been chosen by its own backtest profit. The study was then rebuilt on a rule-based universe of 18 ETFs, with dividend-adjusted prices, next-day-open entries and a control group that enters on any day.

Five results. **First**, on this neutral universe, breakouts win about as often as random entries (47.1% against 45.8% in 2010-2017; the difference is within noise). **Second**, three patterns stood out in the design years: breakouts work better in nervous markets, worse after overextended runs, and differently across asset classes. **Third**, none of five models, from logistic regression to a neural network, met the pre-registered bar on 2018-2021 data. The closest, an SVM, reached a validation AUC of 0.545 against a bar of 0.55 and was the only model above a coin flip in all eight walk-forward years. **Fourth**, in a single pre-registered test on 2022-2026, that SVM scored an AUC of 0.515 against a bar of 0.54: within noise of a coin flip. The conclusion is that, with price and volume features, breakout follow-through could not be predicted out of sample. **Fifth**, the complete Turtle system, run unfiltered with pyramiding, stops, shorts and next-open fills under rules fixed in advance, showed no edge on 2022-2026: a Sharpe ratio of +0.02 before costs and −0.45 after 10 bps per fill, with a 95% interval including zero, against +0.67 for simply holding the same 18 ETFs.

---

## Status

| Stage | Status | Page |
|---|---|---|
| Audit of the live backtest | Done; two engine fixes applied | [Audit and fixes](audit_and_fixes.md) |
| Research universe and data | Done | [Data checks](data_checks.md) |
| Labels and control group | Done: 3,200 labelled breakouts | [Breakouts vs every day](breakouts.md) |
| Features | Done: 15 features | [Features](features.md) |
| Model selection | Done: 5 models, none met the bar | [Models](models.md) |
| **Holdout test** | **Done: not passed, AUC 0.515 against a bar of 0.54** | [Holdout test](holdout.md) |
| **Full-system evaluation** | **Done: no demonstrated edge, Sharpe −0.45 after costs against +0.67 for buy-and-hold** | [Full system](system.md) |

---

## Contents

**Background** · [1. Why audit first](#1-why-audit-first) · [2. Study design](#2-study-design)

**Results** · [3. Breakouts vs a random entry](#3-do-breakouts-beat-a-random-entry) · [4. Good vs bad breakouts](#4-what-distinguishes-the-good-breakouts) · [5. Can a model predict them?](#5-can-a-model-predict-them) · [6. Holdout test](#6-the-holdout-test) · [7. The full system](#7-the-full-turtle-system)

**Discussion** · [8. Conclusions](#8-conclusions) · [9. How bias was kept out](#9-how-bias-was-kept-out) · [10. Limitations](#10-limitations)

**Reference** · [11. Reproducing the study](#11-reproducing-the-study) · [12. Glossary](#12-glossary)

*Short on time? The abstract and [section 8](#8-conclusions) give the whole story.*

---

## 1. Why audit first

A model trained on a flawed backtest learns the flaws. The live bot's backtest was therefore checked for anything that makes results look better than reality, before any research was built on it.

| # | Finding | Flatters results? | Outcome |
|---|---|---|---|
| 1 | "20-day" entry channel was really 19 days | No | Fixed in the live engine |
| 2 | "10-day" exit channel was really 9 days | No | Fixed in the live engine |
| 3 | Trades filled at the signal day's close, a price nobody can get | Yes, on the live tickers | Research enters at the next open |
| 4 | Live tickers chosen by backtest profit on the same data | Yes | Research uses a rule-based universe |
| 5 | Close prices ignore dividends | Fake losses on dividend payers | Research uses adjusted prices |
| 6 | Stop and target touched on the same day | Could | Research counts it as a loss |

The two channel fixes were verified against the original on 498 backtests and 54,835 replayed days of the live bot's daily logic. The close-fill bias costs the live tickers about 0.12% per trade and the research universe nothing. Finding 4 is the most consequential: selecting tickers by past profit and then presenting that profit is circular, so neither the live nor the backtest results on those tickers can show that the strategy works. Details: [Audit and fixes](audit_and_fixes.md).

---

## 2. Study design

### Universe

Eighteen US-listed, unleveraged ETFs, one per market, each the most liquid of its market's candidates in 2008. The rules were committed before any result and never refer to performance.

| Stocks and real estate | Bonds | Currencies | Commodities |
|---|---|---|---|
| SPY, IWM, EFA, EEM, IYR | TLT, IEF, LQD, HYG | UUP, FXE, FXY | GLD, SLV, USO, UNG, DBA, DBB |

### Data

Daily bars from Yahoo Finance, 2005-2026, adjusted for splits and dividends. The adjustment matters: a bond fund's monthly payout drops its raw price by more than half the distance to a typical stop. See [Data checks](data_checks.md).

### Signal and label

- **Signal.** Close at or above the highest close of the 20 trading days before. Long side only.
- **Entry.** The next day's open, the earliest price a real trade can get.
- **Label (triple-barrier method).** A win if the price reaches entry + 2 ATR before entry − 1.5 ATR, within 60 trading days. With entry 100 and ATR 2: a win at 104, a loss at 97. If both are touched on the same day, or neither within 60 days, it counts as a loss.
- **One trade at a time** per ticker, like the live bot: breakouts that fire while a trade is open are skipped, so no two labels overlap.
- **Coin flip.** With the stop closer than the target, a directionless market would win 1.5 / (1.5 + 2) = 42.9% of the time.

### Control group

Every breakout statistic is compared with the same rules applied to **every day**. Without it, a breakout win rate cannot be interpreted: in a rising market any long entry wins more often.

### Time split

<br>

<p align="center"><img src="figures/split_timeline.png" width="880" alt="Design 2010-2017, validation 2018-2021, holdout 2022-2026"></p>

<br>

Features are explored and models trained on the design years, models are compared on validation, and the holdout is used once. A 90-day purge at each boundary removes training trades whose outcome depends on later prices. The holdout is stored in a separate file that only the final test reads.

### Features

Fifteen features describe each breakout using data up to its close: seven for trend, three for volatility, one for volume, three for the market as a whole, and the asset class. See [Features](features.md) for definitions.

---

## 3. Do breakouts beat a random entry?

<br>

<p align="center"><img src="figures/breakouts_by_year.png" width="880" alt="Win rate per year: breakouts vs every day"></p>

<br>

| 2010-2017, 18 ETFs | Trades | Win rate |
|---|---:|---:|
| Breakout days | 1,513 | 47.1% |
| Every day (control) | 4,530 | 45.8% |
| Coin flip | | 42.9% |

Breakouts win 1.3 points more often than random days, within the ±1.5 points that luck alone produces, and are ahead in four years and behind in four. The gap between the coin flip and the control group, 2.9 points, is the markets' upward drift over the period.

The same test on SPY alone shows why the control group matters: breakouts win 55.8% there, which looks strong until random days on SPY turn out to win 51.5%. Most of SPY's apparent edge was SPY rising. Details: [Breakouts vs every day](breakouts.md).

**Implication.** If the average breakout is close to a coin flip, any value must come from telling good breakouts from bad ones, which is exactly the question for the models.

---

## 4. What distinguishes the good breakouts

<br>

<p align="center"><img src="figures/features_panels.png" width="880" alt="Win rate by feature bucket for four features"></p>

<br>

Looked at one at a time in the design years:

- **Market nervousness.** The win rate rises steadily with SPY's volatility relative to normal, from 39.9% in the calmest fifth of signals to 52.5% in the most nervous. It is unrelated to every other feature.
- **Overextension.** Breakouts after the steepest and straightest runs fail more often: 38.6% in the top fifth of 3-month returns against 47.1% overall. Several trend features show it, but they are strongly correlated, so it is one finding rather than several.
- **Asset class.** Stocks and bonds won far more often than currencies and commodities, but mostly because stocks and bonds rose in those years.
- **No effect:** volume confirmation, breakouts from a tight range, and the 200-day trend filter.

These are hypotheses from 60 comparisons in one period, not conclusions. Details: [Features](features.md).

---

## 5. Can a model predict them?

Models are scored by **AUC**: the chance that a random winning breakout is ranked above a random losing one (0.50 is a coin flip). The rules were committed before the three course models ran: five models in total, fixed settings, and a bar of validation AUC ≥ 0.55 plus consistency across years.

| Model | AUC on training years | AUC on validation years |
|---|---:|---:|
| Logistic regression | 0.631 | 0.492 |
| Gradient boosting | 0.822 | 0.520 |
| KNN, 50 neighbours | 0.631 | 0.530 |
| **SVM, RBF kernel** | 0.736 | **0.545** |
| Neural net, 16 neurons | 0.739 | 0.542 |

Every model learned patterns in 2010-2017 that largely did not carry into 2018-2021; boosting shows it most clearly. **No model met the bar.** The non-linear models did slightly better than the linear one, consistent with the upside-down-U patterns above.

<br>

<p align="center"><img src="figures/walk_forward_heatmap.png" width="880" alt="Walk-forward AUC by model and year"></p>

<br>

A walk-forward test, training on all earlier years and predicting the next, shows the SVM as the only model above 0.50 in every year from 2014 to 2021. The others alternate between good and bad years. Four clean years out of four would happen by luck for one of five models roughly one time in three, so the result is suggestive rather than conclusive. Details: [Models](models.md).

---

## 6. The holdout test

The last step, fixed in commit `0e5d21e` before the holdout data was used and run once on 2026-09-23:

| | |
|---|---|
| Model | The SVM, chosen by a rule stated in advance (highest validation AUC) |
| Training | All breakouts 2010-2021, with a 90-day purge before 2022 |
| Test | The 882 breakouts of 2022 to mid-2026, scored once |
| Bar | Holdout AUC ≥ 0.54, about two noise-widths above a coin flip |
| **Result** | **AUC 0.515: not passed** |

<br>

<p align="center"><img src="figures/holdout.png" width="880" alt="The SVM's AUC through every stage, and holdout AUC per year"></p>

<br>

The SVM's weak signal faded at each step away from the data it learned from: 0.736 on its training years, 0.545 on validation, 0.515 on the holdout. 0.515 is less than one noise-width (±0.020) above a coin flip. By year the holdout AUC ranged from 0.465 to 0.564, above 0.50 in two of five years, so the walk-forward consistency of 2014-2021 did not continue. Accuracy (52.2%) was below the 54.9% of simply predicting "loss" for every signal.

The page with the full result, written by the test script in its single run and not edited since: [Holdout test](holdout.md).

---

## 7. The full Turtle system

The label in sections 3 to 6 measured one simplified trade per breakout. Trend-following systems earn their returns differently: from a few large winners, captured by adding to winning positions and exiting on a trailing channel. So the complete system was run unfiltered, under rules fixed in `research/docs/PHASE3.md` (commit `258ee66`) before any system code existed:

| | |
|---|---|
| Rules | Textbook Turtle System 1: 20-day breakout entry and 10-day channel exit, both at the next open; pyramiding up to 4 units every 0.5 ATR; a 2 ATR stop that fills at the stop or the open on a gap; long and short |
| Size | Each unit risks 1% of $1,000,000 per ATR; no compounding, no portfolio limits |
| Costs | 0, 5, 10 and 20 bps of traded value per fill; **10 bps is the headline** |
| Control | Equal-weight buy-and-hold of the same 18 ETFs, and SPY |
| Reading | Edge only if the Sharpe ratio after 10 bps has a 95% interval entirely above zero |
| **Result** | **Sharpe −0.45, interval [−1.20, +0.26]: no demonstrated edge** |

<br>

<p align="center"><img src="figures/system.png" width="920" alt="Sharpe ratios with 95% intervals by cost level against buy-and-hold, and cumulative P&L at equal risk"></p>

<br>

Before costs the system roughly broke even: 1,037 trades, one in five a winner, winners almost four times the size of losers, and +0.013 R per trade overall. The longs made money, carried by a few trends (gold, the yen, oil, silver); the shorts gave nearly all of it back in a mostly rising market. Any trading cost turns the result negative: the Sharpe crosses zero at under 1 bp per fill. Simply holding the same 18 ETFs had a Sharpe of +0.67. The 2010-2021 context run gives the same picture: +0.10 before costs, −0.43 after 10 bps.

Volatility-based sizing with no portfolio limit also put up to 87 times the capital at risk, mostly in calm bond and currency funds. That makes the system's returns and drawdowns in % of capital extreme, but it does not change the verdict: scaling every position down leaves the Sharpe ratio unchanged. Every trade was replayed against the raw price bars and matched. Details: [Full system](system.md).

---

## 8. Conclusions

- **The breakout alone is not an edge in win rate.** On a neutral universe of 18 ETFs, 20-day breakouts win about as often as entering on a random day. Trend-following systems traditionally earn their returns from a few large winners, captured with pyramiding and trailing exits, rather than a high hit rate. That is not what this label measures, which is why the full system was run as well (section 7).
- **Follow-through could not be predicted.** Five models, from logistic regression to a neural network, learned patterns in 2010-2017 that did not hold afterwards. The strongest candidate, chosen in advance, scored 0.515 on untouched 2022-2026 data. With price and volume features, telling good breakouts from bad ones did not work out of sample, so there is no validated filter to add to the bot.
- **The design-period patterns were not robust.** Market nervousness, overextension and asset class looked meaningful in 2010-2017, but no model turned them into a prediction that lasted. Without the control group, the time split and the holdout, they would easily have been reported as findings.
- **The full system showed no edge either.** With pyramiding, stops, shorts and realistic fills, textbook Turtle System 1 roughly broke even before costs and lost money after them, in 2022-2026 and in 2010-2021 alike, and it did worse than simply holding the same funds.
- **For the live bot.** Its universe should be chosen by rules rather than backtest profit; its backtest should fill at the next open, charge a cost on every fill, and cap total exposure, before its parameters are optimized again. Claims that the strategy is validated are not supported by this study. The same evaluation methods were then applied to the live system itself, where they identified and fixed three bugs in how it handled subscribers' positions.

---

## 9. How bias was kept out

| Risk | Safeguard |
|---|---|
| Look-ahead | Features stop at the signal close, entries fill at the next open, labels use only later prices |
| A flattering universe | 18 ETFs chosen by liquidity rules, never by performance |
| Fake price moves | Split- and dividend-adjusted prices; each ticker's largest move checked against real events |
| Overlapping labels | One trade at a time per ticker; 90-day purges at every time boundary |
| No point of comparison | A control group of every-day entries, and the coin-flip rate |
| Reading noise as signal | A ± noise figure on every number |
| Trying until something works | Five models, fixed settings, a bar set before the course models ran |
| Tuning on the test | Walk-forward instead of shuffled cross-validation; the holdout in its own file, used once |
| Choosing the holdout test afterwards | Model, bar and reading of each outcome committed before the run |

**Decision record** (branch `research/breakout-filter`):

| Commit | Date | Decision fixed |
|---|---|---|
| `bebbb8f` | 2026-09-22 | Research universe and its rules |
| `a07d725` | 2026-09-22 | Signal, label, control group, one trade at a time |
| `7f54e47` | 2026-09-23 | Features; which near-copy logistic regression drops |
| `e2888ef` | 2026-09-23 | Holdout moved to its own file |
| `c51c464` | 2026-09-23 | Model list, settings and the bar |
| `0e5d21e` | 2026-09-23 | Holdout test plan |
| `11c6633` | 2026-09-23 15:04 | Holdout test script, committed before its single run at 16:26 |
| `258ee66` | 2026-09-23 | Full-system rules, costs, control group and reading, before any system code |
| `4b0257f` | 2026-09-23 | Two pyramiding details, written before the pyramiding code ran, committed with the code |

**Disclosed exceptions.** One pooled 2010-2026 win rate was seen on 2026-09-22 before modelling, and the holdout's summary statistics were printed once during development, before any model existed. No model or setting was chosen using either. The rules for the last three models were written after logistic regression and boosting had been scored. While the full system was being built, its results on SPY alone and before costs were seen step by step; no rule was changed after that.

---

## 10. Limitations

- **Survivorship.** All 18 ETFs still trade today; funds that closed earlier could not be included.
- **Correlated markets.** 18 tickers are not 18 independent bets, so the noise shown is a lower bound.
- **The label is a proxy.** It measures follow-through to +2 ATR, not the profit of a specific bot configuration with pyramiding.
- **Long side only in the ML study.** Breakdowns were not labelled or modelled; the full system (section 7) trades both sides.
- **Full system: one set of rules, no portfolio limits, flat costs, no financing.** See [Full system](system.md).
- **Price and volume only.** No fundamentals, sentiment or intraday data.
- **Free data.** Yahoo Finance can revise its history, so a rerun may differ slightly.

---

## 11. Reproducing the study

```bash
python3 research/src/fetch_history.py SPY IWM EFA EEM IYR TLT IEF LQD HYG UUP FXE FXY GLD SLV USO UNG DBA DBB
python3 research/src/01_count_breakouts.py      # labels and control group
python3 research/src/02_features.py             # features; holdout split into its own file
python3 research/src/03_model.py                # five models, walk-forward
python3 research/src/report_breakouts.py        # results page for the labels
python3 research/src/04_holdout.py              # the final test - run once
python3 research/src/05_system.py               # the full Turtle system, all cost levels (about 30 seconds)
python3 research/src/report_figures.py          # figures
```

Analysis run with Python 3.11, pandas 3.0, scikit-learn 1.9 and matplotlib 3.10. The price download needs yfinance (1.2 was used): `pip install yfinance pandas scikit-learn matplotlib`. All models use a fixed random seed, so reruns on the same data give identical results.

| Folder | Contents |
|---|---|
| `research/src/` | The scripts above, plus `plot_style.py` for the figures |
| `research/experiments/` | Proofs for the audit findings (channel lengths, overnight gap, data checks) |
| `research/results/` | These pages and `figures/` |
| `research/docs/` | The plan (`SPEC.md`), audit log (`AUDIT.md`), universe rules (`UNIVERSE.md`) and full-system rules (`PHASE3.md`) |
| `research/data/` | Downloaded prices and generated datasets; not committed |

---

## 12. Glossary

| Term | Meaning |
|---|---|
| **Breakout** | A close at or above the highest close of the previous 20 trading days |
| **ATR** | Average true range: a market's typical daily movement, used to size the target and stop |
| **Triple-barrier label** | Win if an upper barrier is hit first, loss if a lower barrier or the time limit is hit first |
| **Control group** | The same rules applied to every day, to show what the breakout adds |
| **Noise (±)** | How far a number could move by luck alone; an effect inside it is treated as no effect |
| **AUC** | The chance a model ranks a random winner above a random loser; 0.50 is a coin flip |
| **Overfitting** | Learning patterns specific to the training data that do not hold on new data |
| **Walk-forward** | Train on all earlier years, test on the next, repeat; the time-series form of cross-validation |
| **Purge** | Dropping training trades whose outcome depends on prices in the test period |
| **Holdout** | Data kept aside and used once, at the end, to check the final choice |
| **Pre-registered** | Decided and committed before the result existed |
| **Pyramiding** | Adding to a winning position as it moves further in your favour |
| **Sharpe ratio** | Annual return divided by annual volatility: return per unit of risk. Scaling a strategy up or down does not change it |
| **Basis point (bp)** | 0.01%. A cost of 10 bps on $1,000,000 traded is $1,000 |
| **R** | The first unit's risk, 2 ATR. A trade of +3 R made three times what it risked at the start |
| **Max drawdown** | The largest fall from a previous high |
| **Block bootstrap** | Reshuffling the daily results in 20-day blocks, 10,000 times, to see how much a Sharpe ratio could vary by luck |
