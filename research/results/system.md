# The full Turtle system: did it earn a return?

| | |
|---|---|
| **Verdict** | **No demonstrated edge** |
| **Sharpe after 10 bps costs** | **−0.45**, 95% interval [−1.20, +0.26] |
| **Sharpe before costs** | +0.02, 95% interval [−0.71, +0.72] |
| **Buy & hold of the same 18 ETFs** | Sharpe +0.67 |
| **Period** | 2022-01-03 to 2026-06-30, the years no model or setting was chosen on |
| **Trades** | 1,037 (545 long, 492 short) on 18 ETFs |

> Rules fixed in `research/docs/PHASE3.md` (commit `258ee66`) before any system code existed. Numbers from `research/src/05_system.py`; every trade was replayed against the raw price bars and matched.

## Summary

The complete Turtle System 1, with pyramiding, stops, channel exits, shorts and next-open fills, **did not earn a return beyond luck** on the research universe from 2022 to mid-2026. Before costs it roughly broke even (Sharpe +0.02). After the pre-registered 10 bps per fill it lost money (Sharpe −0.45), and the 95% interval includes zero, which by the rule fixed in advance means **no demonstrated edge**. Simply holding the same 18 ETFs did better (Sharpe +0.67), so the system's rules did not add value in this period. The 2010-2021 context run tells the same story.

## The question

The machine-learning study asked whether a model could pick the good breakouts. It could not ([Holdout test](holdout.md)). That study measured one simplified trade per breakout. This page runs the **real strategy**, unfiltered: what did the complete Turtle rules earn, measured honestly?

## The rules

Textbook Turtle System 1, not the live bot's optimized settings. Full rules: `research/docs/PHASE3.md`.

| Rule | Setting |
|---|---|
| Entry | Close ≥ highest close of the previous 20 days → buy at the next open (short: ≤ lowest) |
| Pyramiding | Add a unit every +0.5 ATR, up to 4 units, as a stop order |
| Stop | 2 ATR from the last unit's fill, shared by all units; fills at the stop, or the open on a gap |
| Exit | Close below the lowest close of the previous 10 days → sell at the next open (short: above the highest) |
| Unit size | A 1 ATR move = 1% of $1,000,000 starting capital; no compounding |
| Costs | 0, 5, 10 and 20 bps of the traded value per fill; **10 bps is the headline** |
| Control | Equal-weight buy-and-hold of the 18 ETFs (rebalanced daily), and SPY alone |

## Result

<br>

<p align="center"><img src="figures/system.png" width="920" alt="Sharpe ratios with 95% intervals by cost level against buy-and-hold, and cumulative P&L at equal risk"></p>

<br>

| 2022-01 to 2026-06 | Annual return | Volatility | Sharpe | 95% interval | Max drawdown |
|---|---:|---:|---:|---:|---:|
| System, 0 bps | +6.2% | 306% | +0.02 | [−0.71, +0.72] | −484% |
| System, 5 bps | −66.5% | 306% | −0.22 | [−0.95, +0.49] | −694% |
| **System, 10 bps** | **−139.2%** | 307% | **−0.45** | **[−1.20, +0.26]** | −962% |
| System, 20 bps | −284.6% | 308% | −0.92 | [−1.69, −0.19] | −1,559% |
| Buy & hold, 18 ETFs | +6.6% | 9.9% | +0.67 | [−0.15, +1.62] | −16% |
| Buy & hold, SPY | +13.0% | 17.6% | +0.74 | [−0.01, +1.71] | −26% |

Returns, volatility and drawdowns are in % of starting capital. The system's are extreme because of its size (see *Leverage* below). The Sharpe ratio does not depend on size, so it is the number to compare.

| System, 2022-01 to 2026-06 | 0 bps | 10 bps |
|---|---:|---:|
| Trades | 1,037 | 1,037 |
| Hit rate | 21% | 20% |
| Average win | +6.47 R | +6.48 R |
| Average loss | −1.70 R | −1.95 R |
| Time in market | 100% | 100% |

1 R is the first unit's risk: 2 ATR, which is 2% of capital. The shape is classic trend following: one trade in five wins, and the average win is almost four times the average loss. Before costs the two sides nearly cancel: **+0.013 R per trade**.

## Reading the result

The reading was fixed in `PHASE3.md` before the run:

- **The main question: is the Sharpe after 10 bps above zero, judged by its 95% interval?** No. The interval [−1.20, +0.26] includes zero, and the measured value is negative. **No demonstrated edge.**
- **Compared with buy-and-hold:** the system's Sharpe is below that of simply holding the same 18 ETFs (+0.67) and SPY (+0.74), at every cost level. The rules did not add value in this period.
- **Cost sensitivity:** the Sharpe is +0.02 at 0 bps and −0.22 at 5 bps, so it crosses zero at a cost of well under 1 bp per fill. The system has no margin for any real trading cost.

## Where the P&L came from (before costs)

| | Trades | Hit rate | Sum | P&L |
|---|---:|---:|---:|---:|
| Longs | 545 | 24% | +280.7 R | +$5.61M |
| Shorts | 492 | 18% | −266.8 R | −$5.34M |
| **All** | 1,037 | 21% | **+13.9 R** | **+$0.28M** |

- **The shorts gave back almost all the longs made.** 2022-2026 was mostly a rising market for these funds, so breakdowns tended to reverse.
- **A few trends carried the longs.** GLD (+$1.59M), FXY (+$1.42M), USO (+$0.68M) and SLV (+$0.58M) made more than the whole portfolio; 11 of the 18 ETFs lost money. That is how trend following earns when it earns, and it also means the result rests on a handful of trends.

## Costs

Every fill pays a share of its traded value: the bid-ask spread, slippage and any commission. At 10 bps the system paid **$6.5M** over the period, about **0.31 R per trade**, more than 20 times its edge of 0.013 R before costs.

10 bps was fixed in advance as a conservative headline. For ETFs this liquid, a realistic cost is probably 2 to 5 bps per fill, but the result does not depend on the exact level: the Sharpe is already negative at 5 bps.

## Leverage

Unit size is set by volatility, so calm markets get large positions. HYG moves about 0.48% a day, so one unit is 2.1 times the capital and a full 4-unit position 8.3 times. With no portfolio-level limit (a simplification recorded in `PHASE3.md`), the total exposure reached **87 times the capital**.

- **It explains the extreme % numbers.** The worst single day lost $1.74M: on 2026-01-30, silver fell 28.5% while the system held a full $3.4M long in SLV. A real account would have been wiped out; the backtest continues only because it does not compound.
- **It does not change the verdict.** Scaling every position down by the same factor scales returns and costs alike and leaves the Sharpe unchanged. The right panel of the figure shows the system at 1/31 of its size, where its volatility matches buy-and-hold's.
- **It explains the costs.** Large positions in calm markets trade large amounts, and the costs are charged on those amounts.

## Context: 2010-2021 (same rules, for comparison only)

| 2010-01 to 2021-12 | Sharpe | 95% interval |
|---|---:|---:|
| System, 0 bps | +0.10 | [−0.34, +0.56] |
| **System, 10 bps** | **−0.43** | [−0.93, +0.05] |
| Buy & hold, 18 ETFs | +0.41 | [−0.17, +0.97] |
| Buy & hold, SPY | +0.91 | [+0.37, +1.51] |

Over twelve earlier years the picture is the same: close to zero before costs, negative after, below buy-and-hold. The weak result is not specific to 2022-2026.

## What it means for the live bot

- **Costs belong in every backtest.** The live bot pays spread on every order, but its backtests and optimizer do not charge any cost. At these trade sizes, costs decide the result.
- **Exposure needs a cap.** Volatility sizing without a portfolio limit produces leverage no broker would allow.
- **The textbook rules are not an edge on this universe.** Any claim that the strategy is validated would need evidence beyond this: a different universe, different settings chosen on earlier data and then tested once, or a lower-cost execution.

## Limitations

- **One set of rules.** Textbook settings only, by design; the live bot's optimized settings were not tested (AUDIT finding 5).
- **No portfolio limits.** The original Turtles also capped units across correlated markets; that was left out, as recorded in `PHASE3.md`.
- **Costs are a flat share per fill.** Real spreads vary by fund, day and order size.
- **No financing.** No interest on cash, no borrowing fee for shorts, no margin cost for leverage. At this much leverage, financing would most likely lower the result.
- **Survivorship and correlation.** The same limits as the rest of the study: 18 funds that still trade today, and 18 markets that are not independent bets.
- **Daily bars.** On a day that touches both the stop and a pyramid trigger, the stop is assumed to come first.

## Reproduce

```bash
python3 research/src/05_system.py          # every run and table on this page (about 30 seconds)
python3 research/src/report_figures.py     # the figure
```

## Glossary

- **Sharpe ratio:** annual return divided by annual volatility. Return per unit of risk; it does not change when a strategy is scaled up or down.
- **95% interval:** the range the Sharpe would likely fall in if history were replayed differently. Computed by block bootstrap: 10,000 reshuffles of the daily results in 20-day blocks.
- **Basis point (bp):** 0.01%. A cost of 10 bps on $1,000,000 traded is $1,000.
- **R:** the first unit's risk, 2 ATR = 2% of capital. A trade of +3 R made three times what it risked at the start.
- **Max drawdown:** the largest fall from a previous high, in % of starting capital.
- **Pyramiding:** adding to a winning position as it moves further in your favour.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
