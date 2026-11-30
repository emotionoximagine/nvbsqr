"""
The final test (SPEC Phase 2, holdout). The ONLY script that reads holdout.csv.

Plan fixed 2026-09-23 in 03_model.py (commit 0e5d21e), before this script existed:
  model = SVM (highest validation AUC), same settings, retrained on 2010-2021
  test  = holdout.csv, scored ONCE
  bar   = holdout AUC >= 0.54
Run once. Report the result whatever it is.

Run from the repo root:
    python3 research/src/04_holdout.py
"""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import plot_style as ps

warnings.filterwarnings("ignore", category=FutureWarning, module="sklearn")   # SVC probability notice

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "research" / "data"
RESULTS = REPO_ROOT / "research" / "results"

BAR = 0.54
HOLDOUT_START = pd.Timestamp("2022-01-01")
PURGE_FROM = HOLDOUT_START - pd.Timedelta(days=90)     # training trades must not reach into 2022

# Must be EXACTLY the same as in 03_model.py
LR_FEATURES = ["above_ma200", "dist_ma200", "dist_ma50", "ret_63", "ret_252", "efficiency_60",
               "atr_pct", "channel_width", "rvol_20_60", "vol_ratio",
               "mkt_above_ma200", "mkt_vol_ratio", "rel_strength"]      # no ma_slope_50 (see 02)


def make_X(data, features):
    """Features as plain numbers: True/False -> 1/0, log of vol_ratio, asset class one-hot."""
    X = data[features].astype(float)
    X["vol_ratio"] = np.log(X["vol_ratio"])                   # tame the 27x outlier
    classes = pd.get_dummies(data["asset_class"], prefix="is", dtype=float)
    return pd.concat([X, classes], axis=1)


# ---------------------------------------------------------------------------
# Data: train = everything before the holdout (purged), test = the holdout
# ---------------------------------------------------------------------------

dataset = pd.read_csv(DATA / "dataset.csv", parse_dates=["date"])
holdout = pd.read_csv(DATA / "holdout.csv", parse_dates=["date"])

train = dataset[dataset["date"] <= PURGE_FROM]

# Safety checks - stop before anything is scored if the data isn't what we expect
assert (holdout["period"] == "holdout").all(), "holdout.csv contains non-holdout rows"
assert train["date"].max() <= PURGE_FROM, "training data reaches into the purge window"
assert holdout["date"].min() >= HOLDOUT_START, "holdout starts too early"

print("=== Data ===")
print(f"train    {len(train):5,} signals   {train['date'].min().date()} -> {train['date'].max().date()}")
print(f"holdout  {len(holdout):5,} signals   {holdout['date'].min().date()} -> {holdout['date'].max().date()}")


# ---------------------------------------------------------------------------
# The model: SVM, exactly as pre-registered
# ---------------------------------------------------------------------------

X_train = make_X(train, LR_FEATURES)
X_hold = make_X(holdout, LR_FEATURES).reindex(columns=X_train.columns, fill_value=0)

scaler = StandardScaler().fit(X_train)
X_train_s = scaler.transform(X_train)
X_hold_s = scaler.transform(X_hold)

svm = SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, random_state=0)
svm.fit(X_train_s, train["outcome"])

# ---------------------------------------------------------------------------
# Score once
# ---------------------------------------------------------------------------

hold_probs = svm.predict_proba(X_hold_s)[:, 1]
hold_auc = roc_auc_score(holdout["outcome"], hold_probs)

# Rough noise of an AUC with this many winners / losers, if the model had no skill
n1 = holdout["outcome"].sum()
n0 = len(holdout) - n1
noise = np.sqrt((n1 + n0 + 1) / (12 * n1 * n0))

print("\n=== Holdout result (scored once) ===")
print(f"AUC        {hold_auc:.3f}   (coin flip 0.50, noise about +-{noise:.3f})")
print(f"Bar        {BAR:.2f}")
print(f"Verdict    {'PASS' if hold_auc >= BAR else 'FAIL'}")

# Save the model's score for every holdout signal. Anything drawn or evaluated later (figures,
# the filtered-vs-unfiltered system test) reads this file instead of re-running the test.
holdout[["date", "ticker", "outcome"]].assign(svm_prob=hold_probs).to_csv(DATA / "holdout_predictions.csv", index=False)


# ---------------------------------------------------------------------------
# Descriptive context - decided before the first run. None of this changes the verdict above.
# ---------------------------------------------------------------------------

# Accuracy at the 0.5 threshold, next to the lazy "always loss" rule
hold_acc = ((hold_probs >= 0.5) == holdout["outcome"]).mean() * 100
lazy_acc = (holdout["outcome"] == 0).mean() * 100
print(f"\nAccuracy   {hold_acc:.1f}%   (always 'loss': {lazy_acc:.1f}%)")

# The SVM through every stage. Earlier numbers come from 03_model.py (commits 955c25e, 9c223cc).
stages = pd.DataFrame([
    {"stage": "train (2010-2017)",           "AUC": 0.736, "note": "graded on its own training data"},
    {"stage": "validation (2018-2021)",      "AUC": 0.545, "note": "main test, bar 0.55 - missed"},
    {"stage": "walk-forward mean (2014-21)", "AUC": 0.558, "note": "above 0.50 in all 8 years"},
    {"stage": "holdout (2022-2026)",         "AUC": round(hold_auc, 3), "note": f"bar {BAR} - {'PASS' if hold_auc >= BAR else 'FAIL'}"},
]).set_index("stage")
print("\n=== The SVM through every stage ===")
print(stages.to_string())

# Per year - descriptive only. One year of ~180 signals has noise of about +-0.04.
print("\n=== Holdout AUC per year (descriptive only; the verdict is the overall AUC) ===")
per_year = []          # (year, signals, AUC as text) for the page
per_year_num = []      # (year, AUC, noise) for the figure
for year, rows in holdout.assign(prob=hold_probs).groupby(holdout["date"].dt.year):
    if rows["outcome"].nunique() < 2:                 # AUC needs both wins and losses
        auc_text = "n/a (only one outcome)"
    else:
        year_auc = roc_auc_score(rows["outcome"], rows["prob"])
        w, l = rows["outcome"].sum(), len(rows) - rows["outcome"].sum()
        per_year_num.append((year, year_auc, np.sqrt((w + l + 1) / (12 * w * l))))
        auc_text = f"{year_auc:.3f}"
    per_year.append((year, len(rows), auc_text))
    print(f"{year}   {len(rows):4} signals   AUC {auc_text}")


# ---------------------------------------------------------------------------
# Results page for GitHub - written by this same single run, never edited by hand.
# The interpretation for every possible outcome is written here BEFORE the run.
# ---------------------------------------------------------------------------

# Earlier results, copied from 03_model.py output (commits 955c25e, 9c223cc)
VALIDATION = [  # model, train AUC, validation AUC
    ("logistic regression",     0.631, 0.492),
    ("gradient boosting",       0.822, 0.520),
    ("KNN (50 neighbours)",     0.631, 0.530),
    ("SVM (RBF kernel)",        0.736, 0.545),
    ("neural net (16 neurons)", 0.739, 0.542),
]
SVM_WALK_FORWARD = {2014: 0.591, 2015: 0.510, 2016: 0.654, 2017: 0.514,
                    2018: 0.545, 2019: 0.607, 2020: 0.520, 2021: 0.521}


def outcome_text(auc, bar, noise):
    """The reading of the result, fixed before the run for each possible outcome."""
    if auc >= bar:
        return (f"The SVM **passed**. On 2022-2026 data that played no part in building or choosing it, "
                f"it ranked winning breakouts above losing ones {auc:.1%} of the time, above the "
                f"pre-registered bar of {bar}. Together with its consistency in the walk-forward test "
                f"(above 0.50 in all 8 years), this is evidence of a **weak but real** signal: some "
                f"breakouts are more likely to follow through than others, and price/volume features "
                f"can partly tell them apart. An AUC in this range is modest; whether it is large enough "
                f"to improve a trading system after costs is a separate question (Phase 3).")
    if auc > 0.50 + noise:
        return (f"The SVM **did not pass**. Its holdout AUC of {auc:.3f} is above a coin flip by more "
                f"than one noise-width, but below the pre-registered bar of {bar}. The weak signal seen "
                f"in validation and walk-forward may be real, but these data cannot confirm it. The "
                f"conclusion stays: **no reliable predictability** was demonstrated.")
    return (f"The SVM **did not pass**. Its holdout AUC of {auc:.3f} is within about one noise-width of "
            f"a coin flip (0.50). The consistency it showed in the walk-forward test (2014-2021) did not "
            f"carry over to 2022-2026. Conclusion: **breakout follow-through was not predictable** with "
            f"these price and volume features, by any of the five models tried.")


verdict = "PASS" if hold_auc >= BAR else "FAIL"


def plot_holdout(stages, per_year_num, path):
    """Left: the SVM's AUC at every stage. Right: holdout AUC per year with its noise."""
    fig, (a1, a2) = ps.figure(10, 4.6, ncols=2, gridspec_kw={"width_ratios": [1.25, 1]})
    names = list(stages.index)
    y = np.arange(len(names))[::-1]                            # first stage at the top
    a1.axvspan(0.5 - 2 * noise, 0.5 + 2 * noise, color="#F1F1F1", zorder=0, label="no-skill range")
    a1.axvline(0.5, color=ps.REF, lw=1, ls=":")
    a1.axvline(BAR, color=ps.ACCENT, lw=1, ls="--")
    colours = [ps.ACCENT if n.startswith("holdout") else ps.NAVY for n in names]
    a1.scatter(stages["AUC"], y, s=110, color=colours, zorder=3)
    for yi, v in zip(y, stages["AUC"]):
        a1.text(v + 0.008, yi, f"{v:.3f}", va="center", fontsize=9.5, color=ps.INK)
    a1.set_yticks(y, names)
    a1.set_xlim(0.44, 0.80)
    a1.set_xlabel("AUC (0.50 = coin flip)")
    a1.set_title("The SVM through every stage", loc="left", fontsize=10.5)
    a1.set_ylim(-0.9, y.max() + 0.5)
    a1.text(BAR + 0.004, -0.72, f"bar {BAR}", color=ps.ACCENT, fontsize=9)
    a1.grid(axis="y", visible=False)
    a1.tick_params(axis="y", length=0)

    years = [str(r[0]) for r in per_year_num]
    a2.axhline(0.5, color=ps.REF, lw=1, ls=":")
    a2.errorbar(range(len(years)), [r[1] for r in per_year_num], yerr=[r[2] for r in per_year_num],
                fmt="o", color=ps.ACCENT, ecolor=ps.ACCENT, elinewidth=1.2, capsize=4, markersize=8)
    a2.set_xticks(range(len(years)), years)
    a2.set_ylim(0.35, 0.70)
    a2.set_ylabel("AUC")
    a2.set_title("Holdout AUC per year (descriptive)", loc="left", fontsize=10.5)
    a2.grid(axis="x", visible=False)

    ps.finish(fig, f"Holdout test: {'passed' if hold_auc >= BAR else 'not passed'} (AUC {hold_auc:.3f}, bar {BAR})",
              "Scored once on 2022-2026 signals that played no part in building or choosing the model",
              "Grey band: where a model with no skill lands 95% of the time. Whiskers: noise of each year's AUC.",
              path)


try:
    plot_holdout(stages, per_year_num, ps.FIGURES / "holdout.png")
except Exception as error:                                     # never let a drawing problem stop the page
    print(f"Figure failed ({error}); the page is still written. Redraw later from holdout_predictions.csv.")
lr_train_n = len(dataset[(dataset["period"] == "design") & (dataset["date"] <= pd.Timestamp("2017-10-02"))])

validation_rows = "\n".join(
    f"| {name}{' **(chosen)**' if name.startswith('SVM') else ''} | {tr:.3f} | {va:.3f} | {tr - va:.3f} |"
    for name, tr, va in VALIDATION)
wf_header = " | ".join(str(y) for y in SVM_WALK_FORWARD)
wf_values = " | ".join(f"{a:.3f}" for a in SVM_WALK_FORWARD.values())
stage_rows = "\n".join(f"| {stage} | {row['AUC']:.3f} | {row['note']} |" for stage, row in stages.iterrows())
year_rows = "\n".join(f"| {year} | {n} | {auc_text} |" for year, n, auc_text in per_year)

page = f"""# Holdout test: can a model predict which breakouts follow through?

| | |
|---|---|
| **Verdict** | **{verdict}** |
| **Holdout AUC** | **{hold_auc:.3f}** (coin flip 0.50) |
| **Pre-registered bar** | {BAR} |
| **Noise (no-skill model)** | about ±{noise:.3f} |
| **Holdout signals** | {len(holdout)} (2022-01 to 2026-06) |
| **Model** | SVM, RBF kernel, trained on {len(train):,} signals from 2010-2021 |

> Written by `research/src/04_holdout.py` in its single run on {pd.Timestamp.now():%Y-%m-%d %H:%M}. Not edited by hand. The reading of every possible outcome below was written before the run.

## Summary

{outcome_text(hold_auc, BAR, noise)}

## The question

The Turtle bot enters on a 20-day breakout. On a neutral universe of 18 ETFs, breakouts win about as often as entering on a random day (see `breakouts.md`). The ML question is whether a model can tell the **good breakouts from the bad** using only information known at the signal close.

- **Signal:** close >= highest close of the 20 days before. Long side only.
- **Label (triple-barrier method):** win if the price reaches entry + 2 ATR before entry - 1.5 ATR, within 60 trading days. Entry at the next day's open. Same-day hits and timeouts count as losses.
- **Features:** 15 price, volume and market features known at the signal close (trend, overextension, volatility, volume, market regime, asset class). See `research/src/02_features.py`.
- **Universe:** 18 unleveraged ETFs chosen by fixed rules (`research/docs/UNIVERSE.md`).

## How the data was split

| period | years | used for |
|---|---|---|
| design | 2010-2017 | building features; training the candidate models ({lr_train_n:,} signals after the purge) |
| validation | 2018-2021 | choosing between models; then added to the training data for the final model |
| **holdout** | **2022-2026** | **this test, once** (final model trained on {len(train):,} signals, 2010-2021) |

A 90-day purge before each boundary drops training trades whose outcome depends on later prices. The holdout was kept in a separate file that no other script reads.

## How the model was chosen

Five models were scored on the validation period. The bar for "useful" was a validation AUC of 0.55, fixed before the course models (KNN, SVM, neural net) were run.

| model | train AUC | validation AUC | gap (overfitting) |
|---|---:|---:|---:|
{validation_rows}

No model reached 0.55. The SVM came closest and was the only one above 0.50 in every year of a walk-forward test (train on all earlier years, test on the next):

| {wf_header} |
|{'---:|' * len(SVM_WALK_FORWARD)}
| {wf_values} |

Years 2014-2017 were seen during feature design and read as optimistic; 2018-2021 are clean. By a rule stated in advance (highest validation AUC), the SVM was taken to the holdout.

## The pre-registered plan (commit `0e5d21e`)

- **Model:** the SVM with unchanged settings, retrained on all signals 2010-2021 (90-day purge).
- **Test:** the holdout, scored once. No other model, setting or feature set gets a holdout run.
- **Bar:** holdout AUC >= {BAR}, about two noise-widths above a coin flip. One pre-chosen model, so no correction for multiple tries is needed at this stage.

## Result

<br>

<p align="center"><img src="figures/holdout.png" width="860" alt="The SVM's AUC through every stage, and holdout AUC per year"></p>

<br>

### The SVM through every stage

| stage | AUC | note |
|---|---:|---|
{stage_rows}

Accuracy at a 0.5 threshold: {hold_acc:.1f}% (always predicting "loss": {lazy_acc:.1f}%). Accuracy is shown for completeness; AUC is the measure that matters for a filter, because a filter ranks signals and takes the best-ranked ones.

### Holdout AUC per year (descriptive only)

One year of ~180 signals carries noise of about ±0.04, so single years say little. The verdict is the overall AUC above.

| year | signals | AUC |
|---:|---:|---:|
{year_rows}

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
"""

RESULTS.mkdir(parents=True, exist_ok=True)
(RESULTS / "holdout.md").write_text(page)
print(f"\nWrote {RESULTS / 'holdout.md'}")
