# Research Universe

**Fixed 2026-09-22, before any study results.** Do not change these rules after seeing results;
if they ever change, record the date and the reason here.

## Why a new universe

The live bot's tickers were chosen by backtest profit on the same data they are judged on
(AUDIT finding 5). A study on those tickers would be circular. This universe is chosen by rules
that no result could have influenced.

## Rules

1. US-listed ETF, **unleveraged, not inverse**. No single stocks (worst survivorship bias).
2. **One fund per market.** Overlapping markets are left out (QQQ sits inside SPY, Japan inside EFA).
3. The fund traded through **all of 2008**, so it exists before the design sample (2010-01-01)
   with a year of history for 200/252-day features.
4. Among a market's candidates, the one with the **highest average dollar volume in 2008** wins.
   Liquidity was known at the time and says nothing about later performance.

The only hand-made part is the list of markets and candidates, following the original Turtle
idea: a spread of stock indexes, bonds, currencies and commodities.

## The universe

`SPY, IWM, EFA, EEM, IYR, TLT, IEF, LQD, HYG, UUP, FXE, FXY, GLD, SLV, USO, UNG, DBA, DBB`

Scripts copy this list as a constant (`UNIVERSE = [...]`). How each ticker was chosen:

| Market | Ticker | 2008 $ volume / day | Rejected |
|---|---|---:|---|
| US large-cap stocks | SPY | $35,010m | IVV ($599m), DIA ($2,558m) |
| US small-cap stocks | IWM | $6,297m | IJR ($125m), VB ($17m) |
| Developed ex-US stocks | EFA | $1,106m | VEA ($29m) |
| Emerging-market stocks | EEM | $2,787m | VWO ($107m) |
| US real estate | IYR | $807m | VNQ ($108m), ICF ($115m) |
| US long Treasuries | TLT | $263m | EDV (listed 2008-01-29) |
| US 7-10y Treasuries | IEF | $39m | IEI ($13m) |
| US corporate bonds | LQD | $44m | |
| US high-yield bonds | HYG | $16m | JNK ($6m) |
| US dollar | UUP | $19m | |
| Euro | FXE | $109m | |
| Japanese yen | FXY | $33m | |
| Gold | GLD | $1,181m | IAU ($40m) |
| Silver | SLV | $136m | |
| Crude oil | USO | $908m | |
| Natural gas | UNG | $140m | |
| Agriculture | DBA | $74m | |
| Base metals | DBB | $2m | |

## Known limitations (state these in the README)

- **Survivorship:** every fund here still trades today. Funds that closed before 2026 could not
  be candidates, because free data doesn't keep them. Broad, liquid ETFs rarely close, so the
  effect should be small, but it is not zero.
- **Correlated markets:** 18 tickers are not 18 independent bets (e.g. SPY/IWM/EFA, TLT/IEF/LQD).
  Count effective independent trades accordingly.
- **Thin fund:** DBB traded about $2m a day in 2008. Kept, because dropping it now would be a
  rule change made after seeing the list.
- **Not the live universe:** results here say whether the *strategy* works on a neutral set of
  markets, not whether the deployed bot's picks do. The live 9 are reported separately.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
