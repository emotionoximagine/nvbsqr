# Holdout test: can a model predict which breakouts follow through?

| | |
|---|---|
| **Verdict** | **FAIL** |
| **Holdout AUC** | **0.515** (coin flip 0.50) |
| **Pre-registered bar** | 0.54 |
| **Noise (no-skill model)** | about ±0.020 |
| **Holdout signals** | 882 (2022-01 to 2026-06) |
| **Model** | SVM, RBF kernel, trained on 2,266 signals from 2010-2021 |

> Written by `research/src/04_holdout.py` in its single run on 2026-09-23 16:26. Not edited by hand. The reading of every possible outcome below was written before the run.

## Summary

The SVM **did not pass**. Its holdout AUC of 0.515 is within about one noise-width of a coin flip (0.50). The consistency it showed in the walk-forward test (2014-2021) did not carry over to 2022-2026. Conclusion: **breakout follow-through was not predictable** with these price and volume features, by any of the five models tried.

## The question

The Turtle bot enters on a 20-day breakout. On a neutral universe of 18 ETFs, breakouts win about as often as entering on a random day (see `breakouts.md`). The ML question is whether a model can tell the **good breakouts from the bad** using only information known at the signal close.

- **Signal:** close >= highest close of the 20 days before. Long side only.
- **Label (triple-barrier method):** win if the price reaches entry + 2 ATR before entry - 1.5 ATR, within 60 trading days. Entry at the next day's open. Same-day hits and timeouts count as losses.
- **Features:** 15 price, volume and market features known at the signal close (trend, overextension, volatility, volume, market regime, asset class). See `research/src/02_features.py`.
- **Universe:** 18 unleveraged ETFs chosen by fixed rules (`research/docs/UNIVERSE.md`).

## How the data was split

| period | years | used for |
|---|---|---|
| design | 2010-2017 | building features; training the candidate models (1,462 signals after the purge) |
| validation | 2018-2021 | choosing between models; then added to the training data for the final model |
| **holdout** | **2022-2026** | **this test, once** (final model trained on 2,266 signals, 2010-2021) |

A 90-day purge before each boundary drops training trades whose outcome depends on later prices. The holdout was kept in a separate file that no other script reads.

## How the model was chosen

Five models were scored on the validation period. The bar for "useful" was a validation AUC of 0.55, fixed before the course models (KNN, SVM, neural net) were run.

| model | train AUC | validation AUC | gap (overfitting) |
|---|---:|---:|---:|
| logistic regression | 0.631 | 0.492 | 0.139 |
| gradient boosting | 0.822 | 0.520 | 0.302 |
| KNN (50 neighbours) | 0.631 | 0.530 | 0.101 |
| SVM (RBF kernel) **(chosen)** | 0.736 | 0.545 | 0.191 |
| neural net (16 neurons) | 0.739 | 0.542 | 0.197 |

No model reached 0.55. The SVM came closest and was the only one above 0.50 in every year of a walk-forward test (train on all earlier years, test on the next):

| 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.591 | 0.510 | 0.654 | 0.514 | 0.545 | 0.607 | 0.520 | 0.521 |

Years 2014-2017 were seen during feature design and read as optimistic; 2018-2021 are clean. By a rule stated in advance (highest validation AUC), the SVM was taken to the holdout.

## The pre-registered plan (commit `0e5d21e`)

- **Model:** the SVM with unchanged settings, retrained on all signals 2010-2021 (90-day purge).
- **Test:** the holdout, scored once. No other model, setting or feature set gets a holdout run.
- **Bar:** holdout AUC >= 0.54, about two noise-widths above a coin flip. One pre-chosen model, so no correction for multiple tries is needed at this stage.

## Result

<br>

<p align="center"><img src="figures/holdout.png" width="860" alt="The SVM's AUC through every stage, and holdout AUC per year"></p>

<br>

### The SVM through every stage

| stage | AUC | note |
|---|---:|---|
| train (2010-2017) | 0.736 | graded on its own training data |
| validation (2018-2021) | 0.545 | main test, bar 0.55 - missed |
| walk-forward mean (2014-21) | 0.558 | above 0.50 in all 8 years |
| holdout (2022-2026) | 0.515 | bar 0.54 - FAIL |

Accuracy at a 0.5 threshold: 52.2% (always predicting "loss": 54.9%). Accuracy is shown for completeness; AUC is the measure that matters for a filter, because a filter ranks signals and takes the best-ranked ones.

### Holdout AUC per year (descriptive only)

One year of ~180 signals carries noise of about ±0.04, so single years say little. The verdict is the overall AUC above.

| year | signals | AUC |
|---:|---:|---:|
| 2022 | 152 | 0.546 |
| 2023 | 185 | 0.481 |
| 2024 | 209 | 0.476 |
| 2025 | 226 | 0.564 |
| 2026 | 110 | 0.465 |

## Limitations

- **Survivorship:** all 18 ETFs still trade today; funds that closed before 2026 could not be included.
- **Correlated markets:** 18 tickers are not 18 independent bets, so the real noise is larger than shown.
- **The label is a proxy:** it measures whether a breakout follows through, not the profit of a specific bot configuration. The full Turtle rules are evaluated separately.
- **Long side only.** Short signals (breakdowns) were not studied.
- **One peek:** the holdout's summary statistics (including its win rate) were printed once during development, before any model existed. No model or setting was chosen using them.
- **Model details:** the neural net stopped at its pre-set 500 iterations before fully converging; `SVC(probability=True)` is deprecated in scikit-learn 1.9 but was kept as pre-registered.

## Reproduce

```bash
python3 research/src/fetch_history.py SPY IWM EFA EEM IYR TLT IEF LQD HYG UUP FXE FXY GLD SLV USO UNG DBA DBB
python3 research/src/01_count_breakouts.py
python3 research/src/02_features.py
python3 research/src/03_model.py
python3 research/src/04_holdout.py
```

Price data comes from Yahoo Finance and can be revised over time, so a rerun may differ slightly.

## Glossary

- **AUC:** pick one winning and one losing breakout at random; AUC is how often the model scores the winner higher. 0.50 = coin flip, 1.00 = perfect. For market data, 0.55 is already a meaningful edge.
- **Noise:** how far a model with no skill at all could land from 0.50 by luck alone.
- **Pre-registered:** decided and committed before the result existed.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
