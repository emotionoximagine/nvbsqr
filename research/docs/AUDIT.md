# Backtest Audit

Can the Turtle backtest be trusted? Each finding says what was wrong, whether it made results
look better than reality, and what was done about it.

## Summary

| # | Finding | Makes results look better? | Status |
|---|---|---|---|
| 1 | "20-day" entry channel was really 19 days | No | Fixed |
| 2 | ATR described as Wilder's, is a simple average | No | Docs fixed |
| 3 | "10-day" exit channel was really 9 days | No | Fixed |
| 4 | Trades fill at the signal day's close | Yes on the live tickers, no on the research universe | Measured, not fixed |
| 5 | Live tickers were chosen by backtest profit | Yes | Research uses a new universe |
| 6 | Close prices ignore dividends | Can fake losses on dividend payers | Research uses adjusted prices |
| 7 | Stop and target hit on the same day | Could, if the good one is assumed | Research counts it as a loss |

**Later, only if we evaluate the live system:** position sizing · costs · optimization window ·
reproducibility · number of configurations tried · scaling and stop on the same day (engine).

---

## 1. The "20-day" entry channel was really 19 days

- **Problem:** the engine compared today's close with 19 previous closes, not 20.
- **Effect:** up to 1 in 10 entries landed on a different day. No sign it made results better.
- **Status:** fixed in `trading.py`. Past optimizer runs and the live record used 19 days.
- **Proof:** `research/experiments/channel_length.py`

## 2. ATR is a simple average, not Wilder's

- **Problem:** the code comment said "Wilder's smoothed ATR", but the code takes a plain
  20-day average of the true range.
- **Effect:** none on results. The description was wrong, not the numbers.
- **Status:** comment fixed in `utils/atr_calc.py`.

## 3. The "10-day" exit channel was really 9 days

- **Problem:** today's close was included in the 10 closes it was compared against, so the exit
  was really a 9-day low.
- **Effect:** trades exited about a day too early on average. Results changed both ways
  (183 test runs better, 209 worse), so it didn't flatter them.
- **Status:** fixed in `trading.py`. Subscribers are still shown the level for tomorrow's check.
- **Proof:** `research/experiments/exit_channel.py`

## 4. Trades fill at the signal day's close

- **Problem:** the signal uses today's close, and the backtest buys at that same close. But the
  signal goes out after the market closes, so the earliest real price is **tomorrow's open**.
  (The stop exit has a similar issue: triggered by the day's low, booked at the close.)
- **Effect:** measured as the extra overnight gap after a signal, compared with a normal day.
  Positive = the backtest looks better than reality.

  | Universe | Longs | Shorts |
  |---|---|---|
  | Live bot (9 tickers) | +0.12% per trade, 9 of 9 tickers | +0.14% per trade, 8 of 9 |
  | Research (18 ETFs) | -0.02%, 8 of 18 | -0.02%, 6 of 18 |

  On the live tickers (GBTC, silver, oil) the close fill flatters every trade. On the research
  universe it doesn't matter.
- **Status:** not fixed. For the research, fill at the next day's open anyway to be safe.
  The stop-exit part is not measured yet.
- **Proof:** `research/experiments/overnight_gap.py` → `research/results/overnight_gap.md`
  (research universe; the live row was measured once on 2026-09-22).

## 5. The live tickers were chosen by backtest profit

- **Problem:** the screener ranked tickers by how much the backtest made on them, using the same
  data. The candidate list was also picked by hand in 2026 and includes names famous for big runs
  (MSTR, SMCI, NVDA, GBTC). Choosing by past profit and then showing that profit is circular.
- **Effect:** live and backtest results on these tickers can't prove the strategy works.
- **Status:** the research uses a new universe chosen by fixed rules, not results:
  18 ETFs, see `research/docs/UNIVERSE.md`. The live universe will be revisited after the research.

## 6. Close prices ignore dividends

- **Problem:** Yahoo's `close` is adjusted for splits but not for dividends. On every ex-dividend
  day the price drops by the dividend, which looks like a loss but isn't. Only `adj_close`
  includes dividends.
- **Effect:** biggest on bond funds. HYG drops about 0.45% every month, more than half of a
  1.5 x ATR stop. That can create fake stop-losses and fake breakdown signals.
  Commodity funds (GLD, SLV, USO, UNG, FXY) pay nothing and are unaffected.

  | Group | `adj_close / close` on the first day |
  |---|---|
  | Bonds (HYG, LQD, TLT, IEF) | 0.30 - 0.56 |
  | Stocks and REIT (IYR, EFA, EEM, SPY, IWM) | 0.46 - 0.75 |
  | UUP, FXE, DBA, DBB | 0.77 - 0.86 |
  | GLD, SLV, USO, UNG, FXY | 1.00 |

  Splits are fine: the largest one-day moves are real market days (2008, March 2020),
  not split jumps. USO's 1-for-8 reverse split in 2020 doesn't show up.
- **Status:** the research uses adjusted open, high, low and close:
  `factor = adj_close / close`, then multiply open, high and low by it.
- **Proof:** `research/experiments/check_data.py`

## 7. Stop and target hit on the same day

- **Problem:** with daily bars you can't tell whether the stop or the target was hit first
  when both are inside the same day's range. Assuming the good one inflates results.
- **Status:** for the research, the SPEC rule counts it as a **loss** (y = 0). The live engine has
  no profit target; its version of this (scaling and the stop on the same day) is on the
  "later" list.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
