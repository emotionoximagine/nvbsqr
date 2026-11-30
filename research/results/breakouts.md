# Do 20-day breakouts win more often than a random entry?

**Design period 2010-2017 only.** Validation (2018-2021) and holdout (2022-2026) are not shown. Labels from `research/src/01_count_breakouts.py`, page from `research/src/report_breakouts.py`.

## Answer

Not on average. Breakout days win **47.1%**, every day wins **45.8%**: an edge of **+1.3 points**, smaller than the **±1.5** that luck alone produces. Breakouts beat every day in 9 of 18 tickers.

| universe | breakouts | breakout win % | every day win % | edge | ± noise |
|---|---:|---:|---:|---:|---:|
| all 18 tickers | 1513 | 47.1 | 45.8 | +1.3 | 1.5 |

Coin flip (no drift): **42.9%**. The gap between coin flip and every day is the markets' upward drift, not the breakout rule.

## By asset class

| asset_class | breakouts | breakout win % | every day win % | edge | ± noise |
|---|---:|---:|---:|---:|---:|
| stocks + real estate | 441 | 53.3 | 48.0 | +5.3 | 2.8 |
| commodities | 441 | 42.0 | 41.3 | +0.6 | 2.7 |
| bonds | 386 | 50.8 | 51.5 | -0.7 | 3.0 |
| currencies | 245 | 39.6 | 44.0 | -4.4 | 3.6 |

## By ticker

With ~80 breakouts per ticker the noise is about ±6 points, so single rows say little.

| ticker | breakouts | breakout win % | every day win % | edge | ± noise |
|---|---:|---:|---:|---:|---:|
| HYG | 95 | 60.0 | 51.8 | +8.2 | 6.0 |
| SPY | 96 | 58.3 | 50.2 | +8.1 | 5.9 |
| IYR | 88 | 56.8 | 50.9 | +5.9 | 6.2 |
| EEM | 83 | 47.0 | 41.4 | +5.5 | 6.3 |
| GLD | 84 | 50.0 | 46.0 | +4.0 | 6.3 |
| IWM | 86 | 52.3 | 48.8 | +3.6 | 6.3 |
| SLV | 83 | 44.6 | 42.6 | +2.0 | 6.3 |
| DBB | 79 | 43.0 | 41.3 | +1.8 | 6.3 |
| EFA | 88 | 51.1 | 49.4 | +1.7 | 6.2 |
| FXE | 75 | 42.7 | 43.2 | -0.5 | 6.5 |
| DBA | 70 | 35.7 | 37.3 | -1.6 | 6.5 |
| USO | 65 | 38.5 | 40.7 | -2.2 | 6.8 |
| IEF | 97 | 48.5 | 51.2 | -2.7 | 6.0 |
| UNG | 60 | 36.7 | 39.8 | -3.1 | 7.0 |
| LQD | 101 | 49.5 | 53.6 | -4.1 | 6.0 |
| TLT | 93 | 45.2 | 49.6 | -4.5 | 6.0 |
| UUP | 90 | 40.0 | 44.7 | -4.7 | 6.0 |
| FXY | 80 | 36.2 | 44.0 | -7.7 | 6.2 |

## By year

| year | breakouts | breakout win % | every day win % | edge | ± noise |
|---:|---:|---:|---:|---:|---:|
| 2010 | 228 | 50.4 | 49.5 | +1.0 | 3.9 |
| 2011 | 191 | 44.5 | 45.3 | -0.8 | 4.1 |
| 2012 | 181 | 54.1 | 46.0 | +8.2 | 4.3 |
| 2013 | 170 | 44.7 | 41.9 | +2.8 | 4.3 |
| 2014 | 201 | 46.8 | 45.8 | +1.0 | 4.1 |
| 2015 | 134 | 37.3 | 39.5 | -2.2 | 4.7 |
| 2016 | 201 | 47.3 | 48.8 | -1.5 | 4.1 |
| 2017 | 207 | 48.3 | 50.0 | -1.7 | 4.1 |

<br>

<p align="center"><img src="figures/breakouts_by_year.png" width="820" alt="Win rate per year: breakouts vs every day"></p>

<br>

## How to read this

- **Win** = the high reaches entry + 2 ATR before the low touches entry - 1.5 ATR, within 60 trading days. Both on the same day, or neither in time = loss.
- **Entry** = the next day's open after the signal. Prices adjusted for splits and dividends.
- **Breakout** = close >= highest close of the 20 days before. Long side only.
- **One trade at a time** per ticker: signals that fire while a trade is open are skipped.
- **Every day** = the same rules with an entry allowed on any day: the control group.
- **Edge** = breakout win % minus every day win %. **± noise** = one standard error of that difference; an edge inside ± noise is indistinguishable from luck.
- **Universe:** 18 ETFs chosen by fixed rules, see `research/docs/UNIVERSE.md`.

## Note on the holdout

On 2026-09-22, before any modelling, one pooled 2010-2026 number was seen once (breakouts 47.0% vs every day 46.4%). Nothing per period or per year from 2018 onwards has been looked at.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
