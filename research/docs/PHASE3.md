# Phase 3: The Full Turtle System, Unfiltered

**Fixed 2026-09-23, before any Phase 3 code exists.** Any later change must be recorded at the bottom
of this file with its date and reason.

## Question

What did the complete Turtle System 1, with pyramiding, stops, channel exits and realistic fills,
earn on the research universe in 2022 to mid-2026, the years no model or setting was chosen on?

The machine-learning filter did not pass its holdout test (AUC 0.515 against 0.54), so the system is
run **without a filter**. This is a description of fixed rules, not a test that selects anything:
no setting below is tuned, and none will be.

## Rules

Textbook Turtle System 1 settings, not the live bot's optimized ones.

| Rule | Setting |
|---|---|
| Universe | The 18 research ETFs (`research/docs/UNIVERSE.md`), each traded independently |
| Prices | Daily bars adjusted for splits and dividends, as in the study |
| ATR | 20-day simple average of the true range, known at the signal close (same as the study) |
| Long entry | Close ≥ highest close of the 20 days before → buy at the **next day's open** |
| Short entry | Close ≤ lowest close of the 20 days before → sell short at the next day's open |
| Direction | One position per ticker at a time; new signals are ignored while a position is open |
| Pyramiding | Add one unit each time price moves +0.5 ATR beyond the last unit's fill (−0.5 ATR for shorts), with a stop order: fill at the trigger, or at the open if it gaps past it. ATR fixed at the value on the entry signal day. At most 4 units per ticker |
| Stop | 2 ATR from the most recent unit's fill; every unit shares that stop. Triggered when the day's low (high for shorts) reaches it; fill at the stop, or at the open if it gaps past it |
| Exit | Close below the lowest close of the 10 days before (above the highest, for shorts) → exit all units at the next day's open |
| Same-day conflict | If the stop and a pyramid trigger are both touched on one day, the stop is assumed to come first and no unit is added |
| Unit size | Each unit is sized so a 1 ATR move equals 1% of starting capital: shares = 1% × capital ÷ ATR. No compounding, fractional shares allowed |
| Portfolio limits | 4 units per ticker; no other limits (a simplification; the original Turtles also capped correlated markets) |
| Costs | 0, 5, 10 and 20 basis points of traded value per fill, all reported. **10 bps is the headline case** |

**Daily order of events:** at the open, fill yesterday's pending entries and exits; during the day,
check the stop, then pyramid triggers; at the close, mark positions to market, then check the exit
channel (for open positions) or the entry signal (for flat tickers) and queue orders for the next open.

## Periods

| Run | Dates | Role |
|---|---|---|
| **Main result** | 2022-01-03 to 2026-06-30 | Start flat. Positions still open on 2026-06-30 are closed at that day's close |
| Context | 2010-01-04 to 2021-12-31 | Same rules, started flat, reported for comparison only |

Price history before each start date is used only to compute channels and ATR.

## What is reported

For each run and cost level, from the daily profit and loss of all 18 tickers combined:

| Measure | Definition |
|---|---|
| Annual return | Mean daily P&L ÷ starting capital × 252 |
| Volatility | Standard deviation of daily P&L ÷ starting capital × √252 |
| Sharpe ratio | Annual return ÷ volatility (no risk-free rate subtracted) |
| 95% interval for the Sharpe | Block bootstrap: 20-day blocks, 10,000 resamples, fixed seed (SPEC 0.4) |
| Max drawdown | Largest fall of the equity curve from a previous high, % of starting capital |
| Trades | Completed round trips, all units of one position counted as one trade |
| Hit rate | Share of trades with a profit after costs |
| Average win / average loss | In R, where 1 R = the first unit's initial risk (2 ATR × its shares) |
| Time in market | Share of days with at least one open position |

**Control group:** equal-weight buy-and-hold of the same 18 ETFs (rebalanced daily), and SPY alone,
over the same dates. The system is read against these, never on its own.

## How the result will be read

Decided now, so the reading cannot follow the numbers:

- **The main question** is whether the system's Sharpe ratio after 10 bps costs is above zero, judged
  by its 95% interval: an interval entirely above zero means a positive return beyond luck; one that
  includes zero means no demonstrated edge.
- **The comparison** with buy-and-hold is descriptive. A lower Sharpe than simply holding the 18 ETFs
  means the system's rules did not add value in this period, whatever its absolute return.
- **Cost sensitivity** shows where, if anywhere, the Sharpe crosses zero.

## Not part of this phase

- No filter, no model, no use of `holdout_predictions.csv`.
- No parameter search. Settings above are final for this phase.
- The live bot's optimized settings and universe are not evaluated here (AUDIT finding 5).

## Changes

- **2026-09-23, clarification before any pyramiding code ran.** Two details the rules above did not
  settle: (1) several units can be added on one day when its range covers more than one trigger;
  (2) a stop raised by a unit added today is first checked the next day, since daily bars do not show
  whether the low came before or after the high.
