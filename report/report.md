---
title: "Can Machine Learning Tell Which Breakouts Will Follow Through?"
subtitle: "The Turtle breakout signal on 18 ETFs, 2010-2026"
author: "David Sheylar"
date: "September 2026"
abstract: |
  A 20-day breakout is the entry signal of the Turtle trading system. This study asks whether machine learning can separate the breakouts that follow through from those that fail, using only information available at the signal close, and whether the complete Turtle system earns a return beyond luck. The backtest the work started from was first audited, which found off-by-one channels, fills at prices only known after the close, unadjusted dividends and a ticker list chosen by its own backtest profit. The study was rebuilt on 18 ETFs chosen by liquidity rules, with next-open entries and a control group. Every model, threshold and rule was committed before the data it was judged on was used. On this universe, breakouts won about as often as random entries (47.1% against 45.8%). None of five models met the pre-registered validation bar, and the model chosen in advance scored an AUC of 0.515 on untouched 2022-2026 data against a bar of 0.54. The complete Turtle system, run unfiltered under fixed rules, had a Sharpe ratio of +0.02 before costs and −0.45 after 10 basis points per fill (95% interval [−1.20, +0.26]), against +0.67 for holding the same funds. Neither the filter nor the system showed an edge out of sample.
geometry: margin=1in
fontsize: 11pt
linkcolor: navy
urlcolor: navy
citecolor: navy
numbersections: true
bibliography: references.bib
header-includes:
  - \usepackage{needspace}
  - \definecolor{navy}{HTML}{1F3A5F}
  - \renewcommand{\floatpagefraction}{0.9}
  - \renewcommand{\topfraction}{0.9}
  - \renewcommand{\bottomfraction}{0.9}
  - \renewcommand{\textfraction}{0.07}
  - \usepackage{float}
  - \floatplacement{figure}{H}
link-citations: true
---

# Introduction

The Turtle system, taught by Richard Dennis and William Eckhardt in the 1980s, enters a market when it closes at its highest level in 20 trading days, adds to the position as the trend continues, and exits on a trailing channel or a stop [@faith2007]. Trend following in general has a long documented history of returns [@moskowitz2012; @hurst2017].

This study starts from a live trading bot that implements the Turtle rules. It asks two questions:

1. **Can machine learning tell good breakouts from bad ones** using only price and volume information available at the signal close?
2. **Does the complete Turtle system**, with pyramiding, stops, shorts and realistic fills, **earn a return beyond luck**?

Two principles run through the design. The first is that a model trained on a flawed backtest learns the flaws, so the backtest was audited before any research was built on it (Section 2). The second is that testing many ideas on the same data and reporting the best one produces convincing results by chance alone [@bailey2014]. Every decision was therefore committed to version control before the result it governs existed, and the final test set was used once (Section 3.6).

# Audit of the original backtest

The live bot's backtest was checked for anything that would make results look better than reality.

| # | Finding | Flatters results? | Outcome |
|:-|:------------------------------------|:-------------|:---------------|
| 1 | The "20-day" entry channel used 19 days | No | Fixed in the engine |
| 2 | The "10-day" exit channel used 9 days | No | Fixed in the engine |
| 3 | Trades filled at the signal day's close, a price only known after the close | Yes, on the live tickers | Research enters at the next open |
| 4 | The live tickers were chosen by backtest profit on the same data | Yes | Research uses a rule-based universe |
| 5 | Close prices ignored dividends | Fake losses on dividend payers | Research uses adjusted prices |
| 6 | A stop and a target touched on the same day | Could | Research counts it as a loss |

The two channel fixes were verified against the original engine on 498 backtests and 54,835 replayed days of the bot's daily logic. The close-fill bias was measured as the extra overnight gap after a signal: about 0.12% per trade in the bot's favour on its live tickers, and none on the research universe. Finding 4 is the most consequential. Selecting tickers by their past profit and then presenting that profit is circular, so no result on those tickers can show that the strategy works.

![The extra overnight gap after a signal: filling at the signal day's close flatters the live tickers, not the research universe.](../research/results/figures/overnight_gap.png){width=100%}

# Data and design

## Universe

Eighteen US-listed, unleveraged ETFs, one per market, each the most liquid of its market's candidates in 2008. The rules refer only to listing, leverage and liquidity, never to performance, and were committed before any result.

| Stocks and real estate | Bonds | Currencies | Commodities |
|---|---|---|---|
| SPY, IWM, EFA, EEM, IYR | TLT, IEF, LQD, HYG | UUP, FXE, FXY | GLD, SLV, USO, UNG, DBA, DBB |

## Data

Daily bars from Yahoo Finance, 2005 to 2026, with open, high, low and close all adjusted for splits and dividends. The adjustment matters: a high-yield bond fund's monthly payout drops its unadjusted price by more than half the distance to a typical stop, which creates false exits.

![HYG, unadjusted and adjusted for dividends: every monthly payout looks like a price drop in the unadjusted series.](../research/results/figures/dividends_hyg.png){width=100%}

## Signal and label

A **signal** is a close at or above the highest close of the 20 trading days before; the study of signals is long-only. The **entry** is the next day's open, the earliest price a real trade can get. Each signal is labelled with the **triple-barrier method** [@lopezdeprado2018]: a win if the price reaches entry + 2 ATR before entry − 1.5 ATR, within 60 trading days. With the stop closer than the target, a directionless market would win 1.5 / (1.5 + 2) = 42.9% of the time. A day that touches both barriers, and a trade that touches neither within 60 days, count as losses. As in the live bot, a ticker holds one trade at a time, so no two labels overlap.

## Control group

Every breakout statistic is compared with the same rules applied to **every day**. Without it a breakout win rate cannot be interpreted: in a rising market, any long entry wins more often.

## Time split and features

Features were explored and models trained on the **design** years (2010-2017), models were compared on **validation** (2018-2021), and the **holdout** (2022 to mid-2026) was used once. A 90-day purge at each boundary removes training trades whose outcome depends on later prices [@lopezdeprado2018]. The holdout was stored in a separate file that only the final test reads.

Fifteen features describe each signal using data up to its close: seven for trend and overextension, three for volatility, one for volume, three for the market as a whole, and the asset class.

![The time split. Design and validation choose the model; the holdout is used once.](../research/results/figures/split_timeline.png){width=100%}

## Pre-registration

Each decision was committed before the result it governs existed: the universe, the label and control group, the features, the model list with its settings and bar, the holdout plan, the holdout script (committed at 15:04 and run once at 16:26 on 2026-09-23) and the rules of the full-system evaluation. The commit times are preserved in the repository. Two exceptions are disclosed: one pooled win rate for 2010-2026 was seen before modelling, and the holdout's summary statistics were printed once before any model existed. No model or setting was chosen using either.

# Results

## Breakouts against a random entry

| 2010-2017, 18 ETFs | Trades | Win rate |
|---|---:|---:|
| Breakout days | 1,513 | 47.1% |
| Every day (control) | 4,530 | 45.8% |
| Coin flip | | 42.9% |

Breakouts won 1.3 points more often than random days, within the ±1.5 points that luck alone produces, and were ahead in four of the eight years. The 2.9-point gap between the coin flip and the control group is the markets' upward drift. SPY alone shows why the control group matters: its breakouts won 55.8%, but random days on SPY won 51.5%.

![Win rate per year of breakouts and of every-day entries, 2010-2017.](../research/results/figures/breakouts_by_year.png){width=100%}

Split by asset class the picture is the same. The largest edge, +5.3 points for stock funds, is just under two noise-widths; currency funds did worse than random days. Breakouts beat the control in 9 of the 18 tickers.

| 2010-2017 | Breakouts | Breakout win rate | Every day | Edge |
|---|---:|---:|---:|---:|
| Stocks and real estate | 441 | 53.3% | 48.0% | +5.3 ± 2.8 |
| Bonds | 386 | 50.8% | 51.5% | −0.7 ± 3.0 |
| Commodities | 441 | 42.0% | 41.3% | +0.6 ± 2.7 |
| Currencies | 245 | 39.6% | 44.0% | −4.4 ± 3.6 |

If the average breakout is close to a coin flip, any value must come from telling good breakouts from bad ones.

## Patterns in the design years

Looked at one feature at a time, three patterns stood out. The win rate rose with the stock market's volatility relative to normal, from 39.9% in the calmest fifth of signals to 52.5% in the most nervous. Breakouts after the steepest runs failed more often: 38.6% in the top fifth of 3-month returns, against 47.1% overall. And stocks and bonds won more often than currencies and commodities, mostly because they rose in those years. Volume confirmation, tight ranges and a 200-day trend filter showed no effect. These came from about 60 comparisons in one period and were treated as hypotheses, not findings.

![Win rate by feature bucket in the design years, with the every-day control and the coin-flip rate.](../research/results/figures/features_panels.png){width=100%}

The features overlap less than their names suggest: only 15 of the 66 pairs are correlated at 0.5 or more, and ten of those fall inside one block of short- and medium-term trend measures (0.56 to 0.92). The overextension pattern is therefore one finding seen through several windows, not five confirmations. The two nearest copies, the 3-month return and the slope of the 50-day average (0.92), were not both given to the linear model, a choice fixed before any model ran. Market nervousness, the cleanest pattern, is nearly independent of all the others (largest correlation 0.35). One more contrast stood out: breakouts won 53.0% when SPY was below its 200-day average and 46.3% when above, which overlaps with the nervous-market effect.

## Model selection

Five models were fixed in advance: logistic regression, gradient boosting, k-nearest neighbours, a support vector machine with an RBF kernel, and a small neural network. The bar for a useful model was a validation AUC of at least 0.55, together with consistency across years.

![AUC of each model on its training years and on the validation years; the gap is the overfitting.](../research/results/figures/model_overfitting.png){width=100%}

Every model learned patterns in 2010-2017 that largely did not carry into 2018-2021, and no model met the bar. In a walk-forward test, training on all earlier years and predicting the next, only the SVM stayed above 0.50 in every year from 2014 to 2021 (mean 0.558). Four clean years out of four would happen by luck for one of five models about one time in three, so this was read as suggestive rather than conclusive.

![Walk-forward AUC by model and year: train on all earlier years, test on the next.](../research/results/figures/walk_forward_heatmap.png){width=100%}

## The holdout test

By a rule stated in advance (the highest validation AUC), the SVM was retrained on all signals of 2010-2021 (2,266 after the purge) and scored once on the 882 signals of 2022 to mid-2026. The pre-registered bar was a holdout AUC of at least 0.54, about two noise-widths above a coin flip.

| Stage | SVM AUC |
|---|---:|
| Training years (2010-2017) | 0.736 |
| Validation (2018-2021) | 0.545 |
| Walk-forward mean (2014-2021) | 0.558 |
| **Holdout (2022-2026)** | **0.515** |

The result, **0.515, did not pass**. It is less than one noise-width (±0.020) above a coin flip. By year it ranged from 0.465 to 0.564 and was above 0.50 in two of five years, so the walk-forward consistency did not continue. Accuracy at a 0.5 threshold (52.2%) was below the 54.9% of always predicting a loss.

![The SVM's AUC at every stage, and on the holdout by year.](../research/results/figures/holdout.png){width=100%}

**How the bar was set.** A model with no skill still produces an AUC that varies around 0.50 by chance. From the null distribution of the Mann-Whitney statistic, its standard error is $\sqrt{(n_1 + n_0 + 1) / (12\, n_1 n_0)}$ for $n_1$ winners and $n_0$ losers: with the holdout's 398 winners and 484 losers, about 0.020. The bar of 0.54 sits two of these above a coin flip. Because a single model was chosen in advance and tested once, no correction for multiple attempts was needed. AUC rather than accuracy was the measure because a filter ranks signals and keeps the best-ranked ones; accuracy is reported only for completeness.

## The full Turtle system

The label above measures one simplified trade per signal, while trend-following systems earn their returns from a few large winners, captured by adding to positions and exiting on a trailing channel. The complete system was therefore run, unfiltered, under rules committed before any system code existed:

| | |
|:-------|:------------------------------------------------|
| Rules | Textbook Turtle System 1: 20-day breakout entry and 10-day channel exit, both at the next open; one unit added every 0.5 ATR up to four; a 2 ATR stop that fills at the stop, or at the open on a gap; long and short |
| Size | A 1 ATR move in a unit equals 1% of $1,000,000; no compounding, no portfolio limits |
| Costs | 0, 5, 10 and 20 basis points of traded value per fill; 10 is the headline |
| Control | Equal-weight buy-and-hold of the same 18 ETFs, and SPY |
| Reading | An edge only if the Sharpe ratio after 10 bps has a 95% interval entirely above zero |

The 95% intervals are from a block bootstrap of daily returns: 20-day blocks, 10,000 resamples [@kunsch1989].

| 2022 to mid-2026 | Sharpe | 95% interval |
|---|---:|---:|
| System, 0 bps | +0.02 | [−0.71, +0.72] |
| System, 5 bps | −0.22 | [−0.95, +0.49] |
| **System, 10 bps** | **−0.45** | **[−1.20, +0.26]** |
| System, 20 bps | −0.92 | [−1.69, −0.19] |
| Buy and hold, 18 ETFs | +0.67 | [−0.15, +1.62] |
| Buy and hold, SPY | +0.74 | [−0.01, +1.71] |

The interval after 10 bps includes zero, so by the rule fixed in advance the system showed **no demonstrated edge**, and it did worse than holding the same funds at every cost level. Before costs it roughly broke even: 1,037 trades, about one in five a winner, the average win almost four times the average loss, and +0.013 R per trade overall. Longs made money, carried by a few trends in gold, the yen, oil and silver; shorts gave nearly all of it back in a mostly rising market. The Sharpe ratio crosses zero at under 1 bp per fill.

**Why costs decide the result.** Every fill pays a share of its traded value: the bid-ask spread, slippage and any commission. At 10 bps the system paid about $6.5 million over the period, roughly 0.31 R per trade, more than twenty times its edge of 0.013 R before costs. For ETFs this liquid a realistic cost is probably 2 to 5 bps per fill, but the conclusion does not depend on the exact level: the Sharpe ratio is already negative at 5 bps.

![Sharpe ratios with 95% intervals by cost level against buy-and-hold (left), and cumulative P&L with the system scaled to buy-and-hold's volatility (right).](../research/results/figures/system.png){width=100%}

Volatility-based sizing with no portfolio limit put up to 87 times the capital at risk, mostly in calm bond and currency funds. This makes returns and drawdowns in percent of capital extreme but leaves the verdict unchanged, since scaling every position by the same factor does not change a Sharpe ratio.

**Where the result came from.** Before costs, in units of R, the first unit's initial risk:

| 2022 to mid-2026, before costs | Trades | Hit rate | Sum | Per trade |
|---|---:|---:|---:|---:|
| Longs | 545 | 24% | +280.7 R | +0.52 R |
| Shorts | 492 | 18% | −266.8 R | −0.54 R |
| **All** | **1,037** | **21%** | **+13.9 R** | **+0.013 R** |

**The earlier years.** The same rules on 2010-2021, run for context only, give the same picture: close to zero before costs, negative after, and below buy-and-hold.

| 2010-2021, context | Sharpe | 95% interval |
|---|---:|---:|
| System, 0 bps | +0.10 | [−0.34, +0.56] |
| System, 10 bps | −0.43 | [−0.93, +0.05] |
| Buy and hold, 18 ETFs | +0.41 | [−0.17, +0.97] |
| Buy and hold, SPY | +0.91 | [+0.37, +1.51] |

# Discussion

**The breakout alone is not an edge in win rate.** On a neutral universe, a 20-day breakout wins about as often as a random entry, once the markets' drift is accounted for by the control group.

**Follow-through could not be predicted.** Every model learned something in the design years that did not survive, and the gap between training and validation AUC was largest for the most flexible model, gradient boosting (0.302). The patterns that looked meaningful in 2010-2017, market nervousness and overextension, did not become a prediction that lasted. Without the control group, the time split and the single-use holdout, they would easily have been reported as findings.

**The full system showed no edge either.** Its small positive result before costs is well inside the noise, and any realistic trading cost removes it. The system's large positions in calm funds make its costs high relative to its edge.

**The value of the negative result.** Each question was set up so that a positive answer could have been believed, with a bar, a single test and a reading fixed in advance. That is what makes the negative answers informative rather than inconclusive.

# Limitations

- **Survivorship.** All 18 ETFs still trade today; funds that closed earlier could not be candidates.
- **Correlated markets.** 18 tickers are not 18 independent bets, so the noise figures shown are lower bounds.
- **The label is a proxy.** It measures follow-through to +2 ATR, not the profit of a system with pyramiding; the full-system evaluation addresses this directly.
- **Long side only in the model study.** Breakdowns were not labelled or modelled; the full system trades both sides.
- **One set of system rules.** Textbook settings only, with no portfolio limits, flat costs per fill and no financing costs.
- **Price and volume only.** No fundamentals, sentiment or intraday data.
- **Free data.** Yahoo Finance can revise its history, so a rerun may differ slightly.

# Conclusion

With price and volume features, telling good 20-day breakouts from bad ones did not work out of sample: the model chosen in advance scored 0.515 against a bar of 0.54 on data it had never seen. The complete Turtle system, run under fixed rules with realistic fills, showed no edge after costs and did worse than holding the same funds. Both results come from a design in which every decision was committed before its result existed, and in which the final test was used once.

This study is a first step rather than a final word on the subject. Further studies are planned under the same discipline, extending to features beyond price and volume, portfolio-level exposure limits, alternative exits and position sizing, and data that becomes available only after this publication.

# Reproducibility {-}

All code, the pre-registration documents and the detailed results are in the repository, with the history of every decision. The study runs from a clean checkout with the commands in the README; all models use a fixed random seed.

# References {-}

::: {#refs}
:::


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
