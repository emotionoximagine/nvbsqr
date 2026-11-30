# Data Checks

Daily bars from Yahoo Finance, 2005 (or each fund's first listing) to 2026, for an 18-ETF universe chosen by fixed rules. This page explains the universe and why every price is dividend-adjusted.

## The research universe

Chosen by rules committed before any result and never by performance (full rules in [`UNIVERSE.md`](../docs/UNIVERSE.md)):

1. US-listed, unleveraged, not inverse; no single stocks.
2. One fund per market.
3. Traded through all of 2008, so it exists before the design period.
4. Among a market's candidates, the highest dollar volume in 2008 wins.

| Stocks and real estate | Bonds | Currencies | Commodities |
|---|---|---|---|
| SPY, IWM, EFA, EEM, IYR | TLT, IEF, LQD, HYG | UUP, FXE, FXY | GLD, SLV, USO, UNG, DBA, DBB |

**Limitations.** All 18 funds still trade today, so funds that closed earlier could not be candidates (survivorship). The markets are correlated, so 18 tickers are not 18 independent bets. DBB traded only about $2m a day in 2008; it was kept because removing it would have been a rule change made after seeing the list.

## Dividends

<br>

<p align="center"><img src="figures/dividends_hyg.png" width="860" alt="HYG: raw price vs dividend-adjusted value since 2007"></p>

<br>

For HYG, reinvested payouts turned 100 into 252 while the price alone fell to 75: payouts added roughly 6.5% a year. Every ex-dividend day the raw price drops by the payout, which looks like a loss but is not one.

That matters for the labels. HYG drops about 0.45% on each monthly ex-dividend day, while a 1.5 × ATR stop on a calm bond fund can sit only about 0.75% away, so a payout alone covers more than half the distance. Raw prices would create fake stop-losses and fake breakdowns.

| Group | `adj_close / close` on the first day | Payouts |
|---|---:|---|
| Bonds: HYG, LQD, TLT, IEF | 0.30 – 0.56 | Monthly interest |
| Stocks and REIT: IYR, EFA, EEM, SPY, IWM | 0.46 – 0.75 | Quarterly dividends |
| UUP, FXE, DBA, DBB | 0.77 – 0.86 | Occasional distributions from T-bill interest |
| GLD, SLV, USO, UNG, FXY | 1.00 | None |

**Decision.** All research prices are adjusted: `factor = adj_close / close`, and open, high and low are multiplied by the same factor so each day's candle keeps its shape. Volume is not adjusted. After adjustment, low ≤ open, close ≤ high holds on every day of all 18 tickers.

## Splits

USO had a 1-for-8 reverse split in 2020 and UNG a 1-for-4 in 2018; unadjusted, they would show one-day jumps of +700% and +300%. Instead, each ticker's largest one-day move is a real event:

| Ticker | Largest one-day move | Date | Event |
|---|---:|---|---|
| SLV | −28.5% | 2026-01-30 | Silver crash |
| USO | −25.3% | 2020-03-09 | Oil price war and COVID |
| UNG | −24.9% | 2026-02-02 | Natural gas collapse |
| EEM | +22.8% | 2008-10-13 | Financial-crisis rebound |
| IYR | −20.6% | 2008-12-01 | Real estate crash |
| EFA | +15.9% | 2008-10-13 | Financial-crisis rebound |
| SPY | +14.5% | 2008-10-13 | Financial-crisis rebound |
| IWM | −13.3% | 2020-03-16 | COVID crash |
| HYG | +12.3% | 2008-10-13 | Financial-crisis rebound |
| GLD | +11.3% | 2008-09-17 | Financial crisis |
| LQD | +9.8% | 2008-09-30 | Financial crisis |
| DBA | −8.6% | 2008-10-06 | Financial crisis |
| DBB | +8.5% | 2009-03-04 | Crisis rebound |
| TLT | +7.5% | 2020-03-20 | COVID bond volatility |
| UUP | −6.0% | 2023-12-18 | Not a market move: the annual distribution |
| FXY | −4.4% | 2008-10-28 | Sharp yen reversal after its crisis surge |
| FXE | +3.7% | 2009-03-18 | Fed quantitative easing announcement |
| IEF | +3.4% | 2009-03-18 | Fed quantitative easing announcement |

Yahoo's prices are already split-adjusted. UUP's row is the dividend effect again: its raw close fell 6.02% that day, its adjusted close 0.01%.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
