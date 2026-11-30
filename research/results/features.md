# Features

Each breakout is described by fifteen features computed from data up to and including the signal day's close, never later. This page shows, one feature at a time, which relate to whether a breakout followed through.

**Design period only (2010-2017, 1,513 signals).** Source: `research/src/02_features.py`.

## The fifteen features

| Group | Feature | Definition |
|---|---|---|
| Trend | `above_ma200` | Close above its 200-day average (yes/no) |
| | `dist_ma200` | % distance from the 200-day average |
| | `dist_ma50` | % distance from the 50-day average |
| | `ma_slope_50` | % change of the 50-day average over 20 days |
| | `ret_63` | 3-month return, % |
| | `ret_252` | 12-month return, % |
| | `efficiency_60` | Net 60-day move ÷ total distance travelled (1 = straight line) |
| Volatility | `atr_pct` | 20-day average true range, % of price |
| | `channel_width` | Range of the 20 closes before the signal, % of price |
| | `rvol_20_60` | Volatility of the last 20 days ÷ last 60 (above 1 = rising) |
| Volume | `vol_ratio` | Signal-day volume ÷ average of the 20 days before |
| Market | `mkt_above_ma200` | SPY above its 200-day average (yes/no) |
| | `mkt_vol_ratio` | SPY's 20-day volatility ÷ its 1-year median (above 1 = nervous) |
| | `rel_strength` | 3-month return minus SPY's |
| | `asset_class` | Stocks and real estate, bonds, currencies, commodities |

Price features use dividend-adjusted prices and are expressed as percentages or ratios, so they mean the same thing on a $15 fund and a $700 fund.

## What stood out

<br>

<p align="center"><img src="figures/features_panels.png" width="860" alt="Win rate by feature bucket for four features"></p>

<br>

Each numeric feature is split into five equal groups of about 300 signals. A feature carries information when the win rate moves steadily across the groups by more than the whiskers.

- **Market nervousness** is the one clean staircase, 39.9% to 52.5%, and nearly unrelated to every other feature (largest correlation 0.35). Breakouts work poorly in very calm markets. Caution: all tickers share the same market value on a given day, so its real noise is larger than drawn.
- **Overextension.** Breakouts after the steepest, straightest runs fail more often: the top group of `ret_63` wins 38.6%, of `ma_slope_50` 37.6%, of `efficiency_60` 40.9%, against 47.1% overall. A new 20-day high at the end of a hard run tends to be late.
- **Asset class** gives the widest spread, but mostly reflects which markets rose in 2010-2017. Against the every-day control the breakout edge by class is +5.3 (stocks), −0.7 (bonds), +0.6 (commodities), −4.4 (currencies); see [breakouts vs every day](breakouts.md).

## Every feature

| Feature | Lowest | 2 | 3 | 4 | Highest | Reading |
|---|---:|---:|---:|---:|---:|---|
| `mkt_vol_ratio` | 39.9 | 44.7 | 47.2 | 51.3 | 52.5 | Steady rise |
| `ret_63` | 41.9 | 51.7 | 52.1 | 51.3 | 38.6 | Upside-down U |
| `ma_slope_50` | 46.5 | 49.0 | 52.1 | 50.3 | 37.6 | Weak top group |
| `efficiency_60` | 52.1 | 47.4 | 48.5 | 46.7 | 40.9 | Straight trends worse |
| `dist_ma200` | 48.5 | 43.0 | 49.5 | 54.0 | 40.6 | Overextension, uneven |
| `rel_strength` | 41.9 | 46.7 | 51.5 | 50.3 | 45.2 | Weak upside-down U |
| `ret_252` | 42.9 | 47.4 | 46.5 | 50.3 | 48.5 | Slight momentum |
| `dist_ma50` | 42.9 | 55.6 | 45.5 | 48.3 | 43.2 | No clear shape |
| `atr_pct` | 48.8 | 46.0 | 44.6 | 52.0 | 44.2 | None |
| `channel_width` | 45.2 | 47.4 | 49.2 | 46.4 | 47.5 | None |
| `rvol_20_60` | 42.6 | 47.4 | 51.2 | 44.7 | 49.8 | None |
| `vol_ratio` | 48.5 | 47.0 | 48.5 | 45.7 | 45.9 | None |

| Yes/no feature | No | Yes | Reading |
|---|---:|---:|---|
| `above_ma200` | 46.4 (343) | 47.4 (1,170) | No difference |
| `mkt_above_ma200` | 53.0 (185) | 46.3 (1,328) | Better below SPY's average; overlaps with nervous markets |

<sub>Win rate %, about ±2.9 per group. Coin flip for this label: 42.9%.</sub>

Three popular ideas did not show up: heavy volume confirming a breakout, breakouts out of a tight range, and the 200-day trend filter.

## Overlap between features

<br>

<p align="center"><img src="figures/feature_correlations.png" width="860" alt="Correlation table of the numeric features"></p>

<br>

Only 15 of the 66 feature pairs are correlated at 0.5 or more. Ten of them fall inside one block of short- and medium-term trend features: `ret_63`, `ma_slope_50`, `rel_strength`, `dist_ma50` and `dist_ma200` (0.56-0.92). The overextension pattern is therefore one finding seen through several windows, not five confirmations. Outside that block, two pairs are strong: `dist_ma200` and `ret_252` (0.77, both long-term trend) and `atr_pct` and `channel_width` (0.81, two volatility measures that showed no pattern anyway). `ma_slope_50` and `ret_63` (0.92) are near-copies: logistic regression uses only `ret_63`, while tree models may use both. This was decided on 2026-09-23, before any model ran.

## Caveats

- **Many comparisons.** Twelve numeric features in five groups give 60 win rates; a few will look extreme by luck alone.
- **Hypotheses, not conclusions.** Whether any of these patterns holds after 2017 is tested by the models ([models](models.md)).
