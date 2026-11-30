# Audit and Engine Fixes

Before building research on the Turtle backtest, it was audited for anything that makes results look better than reality. This page covers what was found, what changed in the live engine, and how each change was verified. The running log is in [`AUDIT.md`](../docs/AUDIT.md).

## Summary

| # | Finding | Flatters results? | Outcome |
|---|---|---|---|
| 1 | "20-day" entry channel was really 19 days | No | Fixed in the engine |
| 2 | "10-day" exit channel was really 9 days | No | Fixed in the engine |
| 3 | Trades filled at the signal day's close | Yes, on the live tickers | Measured; research enters at the next open |
| 4 | Live tickers chosen by backtest profit on the same data | Yes | Research uses a rule-based universe |
| 5 | Close prices ignore dividends | Fake losses on dividend payers | Research uses adjusted prices |
| 6 | Stop and target touched on the same day | Could | Research counts it as a loss |

## Filling at the close

The signal fires at the close and the alert goes out afterwards, so the earliest real fill is the next day's open. The cost is the overnight gap after a signal minus a normal day's gap.

<br>

<p align="center"><img src="figures/overnight_gap.png" width="860" alt="Extra overnight cost per long trade: live tickers vs research universe"></p>

<br>

On the nine live tickers the close fill flatters every trade, by 0.12% at the median and 0.78% on GBTC, whose underlying asset trades while the US market is closed. On the rule-based research universe the effect disappears. Short signals show the same split: +0.14% on the live tickers, −0.02% on the research universe. Full table: [overnight gap](overnight_gap.md).

## The channels: counted one day short

**Entry.** The engine received a 20-bar window that included today, correctly excluded today, and was left with 19 bars. A synthetic series whose highest close is always the oldest bar used proves it: bar 5 before the fix (19 days), bar 4 after (20 days).

| Run, default parameters | Trades before → after | Entries unchanged / moved |
|---|---:|---:|
| SPY 20-day | 90 → 89 | 83 / 6 |
| QQQ 20-day | 88 → 85 | 76 / 10 |
| NVDA 20-day | 93 → 90 | 82 / 9 |
| GLD 20-day | 84 → 82 | 75 / 8 |
| TSLA 20-day | 75 → 72 | 66 / 7 |

**Exit.** Today's close was part of the ten closes it was compared against, so the rule fired exactly when the close was at or below the previous **nine**.

| Across 498 backtests | 20-day system | 55-day system |
|---|---:|---:|
| Trades | 17,806 → 17,223 | 9,732 → 9,649 |
| Exits on the channel | 6,407 → 5,482 | 1,452 → 1,361 |
| Average holding period | 15.8 → 16.9 days | 22.0 → 22.4 days |
| Win rate | 23.8% → 23.6% | 22.6% → 22.6% |

Profit rose in 183 runs and fell in 209, median change zero. Both fixes make the rules match their description; neither made the results better or worse on balance.

## Verifying the refactor

To make lookbacks easy to count, every engine function now receives the full history up to today and takes its own slice (the 20 days before today are `history[-21:-1]`). The change had to alter nothing:

| Check | Scope | Result |
|---|---|---|
| Backtests | 498 runs, 27,538 trades | Every trade and equity point identical |
| Live per-bar function | 54,835 days replayed, messaging and database stubbed out | Every result identical |
| Sensitivity | The 19-day bug re-inserted | 20 of 20 runs differ, so the test detects changes |

## How the live universe was chosen

A candidate list assembled in 2026, including names known for large runs (MSTR, SMCI, NVDA, GBTC), was ranked by a screener on backtest profit (60%), consistency (30%) and drawdown (10%), using the optimizer's best settings on the same data. Selecting by past profit and then presenting that profit is circular. The research therefore uses a universe chosen by fixed rules; see [data checks](data_checks.md).

## Deferred

- **Next-open fills in the live engine**: to be changed together with a new universe and a fresh optimization after the research, rather than changing the live bot twice.
- **The moving-average bot** (`dev/ATSB/`) was outside this audit.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
