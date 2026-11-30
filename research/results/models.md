# Models

Five models were trained on the design years and compared on the validation years, under rules committed before they ran. **None met the pre-registered bar.** The SVM showed a weak but consistent signal and was taken to the holdout test.

Source: `research/src/03_model.py`. The holdout is not used on this page.

## Setup

| | |
|---|---|
| Training | 1,462 signals, 2010-01 to 2017-09 (47.4% wins) |
| Purge | 51 signals from late 2017 dropped, because their trades reach into 2018 |
| Validation | 805 signals, 2018-2021 (48.7% wins) |
| Target | 1 if the breakout reached +2 ATR before −1.5 ATR within 60 days |
| Score | AUC: the chance the model ranks a random winner above a random loser (0.50 = coin flip) |

AUC suits a filter, which ranks signals and keeps the best-ranked. Accuracy misleads here: predicting "loss" for every signal is already right 51.3% of the time. With 392 winners and 413 losers, a model with no skill lands around 0.50 ± 0.02.

## Rules, committed before the course models ran

- Five models in total, settings fixed in advance, no tuning on validation.
- **Useful** means validation AUC ≥ 0.55 (about 2.5 noise-widths above a coin flip, allowing for five tries) **and** above 0.50 in at least three of the four clean walk-forward years.
- Splits follow time and are never shuffled; ordinary cross-validation would train on the future.

Logistic regression and boosting were scored before these rules were written (commit `c51c464`); KNN, the SVM and the neural net ran after.

## Validation

<br>

<p align="center"><img src="figures/model_overfitting.png" width="860" alt="Training vs validation AUC for five models"></p>

<br>

| Model | Train AUC | Validation AUC | Validation accuracy |
|---|---:|---:|---:|
| Always "loss" (baseline) | 0.500 | 0.500 | 51.3% |
| Logistic regression | 0.631 | 0.492 | 50.4% |
| Gradient boosting, 200 trees of depth 3 | 0.822 | 0.520 | 50.8% |
| KNN, 50 neighbours | 0.631 | 0.530 | 51.7% |
| **SVM, RBF kernel** | 0.736 | **0.545** | 55.0% |
| Neural net, 16 neurons | 0.739 | 0.542 | 52.5% |

- **Overfitting throughout.** Every model scores well on the years it learned from and close to a coin flip on new ones; boosting falls furthest, from 0.822 to 0.520.
- **Non-linear models do slightly better** (0.53-0.545 against 0.49), consistent with the upside-down-U patterns in [features](features.md) that one straight line cannot capture.
- **Logistic regression fits noise in correlated features.** Related pairs received large weights of opposite sign (`atr_pct` −0.37 against `channel_width` +0.34; `dist_ma200` −0.57 against `ret_252` +0.35), while `mkt_vol_ratio`, the cleanest pattern, received almost none (+0.04).

## Walk-forward

Each year from 2014 to 2021 is predicted by a model trained only on the years before it, with a 90-day purge. The first four test years were seen during feature design, so their scores lean optimistic.

<br>

<p align="center"><img src="figures/walk_forward_heatmap.png" width="860" alt="Walk-forward AUC by model and year"></p>

<br>

- **The SVM is the only model above 0.50 in every year**; its weakest is 0.510. Every other model has at least one clearly poor year, such as logistic regression at 0.416 in 2020.
- **Regime matters more than the model.** 2019 was good for almost all of them, 2020 poor for most.
- **How strong is four of four?** For a model with no skill each clean year is a coin flip, so four of four happens about 1 time in 16; across five models, one doing so by luck is roughly a 1-in-3 event. Suggestive, not conclusive.

## Conclusion before the holdout

No model met the bar. The SVM came closest, at 0.545 against 0.55, and was the most consistent across years: a weak signal, too small to confirm with these data alone. By a rule stated in advance (the highest validation AUC), it goes to the holdout: retrained on 2010-2021, scored once on 2022-2026, passing at AUC ≥ 0.54. The plan was committed in `0e5d21e` before any model saw the holdout.

**Holdout result:** AUC 0.515, not passed. See [Holdout test](holdout.md).

## Notes

- Boosting uses a fixed 200 trees; scikit-learn's early stopping picks its check rows at random, mixing years, and stopping on validation would tune on the test data.
- The neural net stopped at its pre-set 500 iterations before fully converging; the limit was not raised afterwards.
- `SVC(probability=True)` is deprecated in scikit-learn 1.9 and was kept as pre-registered.
- All models use `random_state=0`, so reruns give identical scores.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
