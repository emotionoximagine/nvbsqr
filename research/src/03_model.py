# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.base import clone
from sklearn.exceptions import ConvergenceWarning
import warnings

# Two known warnings, printed once as notes at the end instead of once per fit:
#  - SVC(probability=True) is deprecated in scikit-learn 1.9 (still works; kept as pre-registered)
#  - the MLP stops at its pre-set 500 iterations before fully converging (not raised afterwards)
warnings.filterwarnings("ignore", category=FutureWarning, module="sklearn")
warnings.filterwarnings("ignore", category=ConvergenceWarning)

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "research" / "data"

# ---------------------------------------------------------------------------
# RULES - fixed 2026-09-23, after seeing logistic regression (val AUC 0.492) and
# boosting (0.520), BEFORE running any of the models below. Do not change after seeing results.
#
# Models (settings fixed, no tuning on validation):
#   baseline, logistic regression, gradient boosting (as above), plus from the ML course:
#   KNN   - KNeighborsClassifier(n_neighbors=50)
#   SVM   - SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, random_state=0)
#   MLP   - MLPClassifier(hidden_layer_sizes=(16,), max_iter=500, random_state=0)
#   KNN, SVM and MLP use the scaled logistic regression features (X_train_s / X_val_s).
#   That is 5 models tried in total. No more are added.
#
# Evaluation:
#   1. Main test: train on design (purged), score on validation 2018-2021.
#   2. Stability: walk-forward by year - train on all years before, test on the next year,
#      2014 ... 2021, 90-day purge before each test year. Report the AUC per year.
#      Test years 2014-2017 were seen during feature design -> read them as optimistic;
#      2018-2021 are the clean years.
#
# Bar: a model counts as useful only if validation AUC >= 0.55 (about 2.5 noise-widths
# above a coin flip, allowing for 5 models tried) AND it beats 0.50 in at least 3 of the
# 4 clean walk-forward years (2018-2021). Otherwise the conclusion is: no model predicts
# breakout follow-through out of sample with these features.
#
# Outcome (2026-09-23): no model met the bar. SVM came closest - validation AUC 0.545 (bar 0.55)
# and the only model above 0.50 in all 8 walk-forward years (clean 2018-2021: 4 of 4).
#
# HOLDOUT PLAN - fixed 2026-09-23, before holdout.csv is used by any model:
#   Model: the SVM (highest validation AUC - the rule stated when the holdout was discussed),
#          same settings, retrained on ALL of 2010-2021 with a 90-day purge before 2022.
#   Test:  score it ONCE on holdout.csv (2022 - 2026-06, 882 signals).
#   Bar:   holdout AUC >= 0.54 (about 2 noise-widths above 0.50 for 882 signals; one
#          pre-chosen model, so no multiple-testing correction).
#   Report the result whatever it is. No other model, setting or feature set gets a holdout run.
#   Note: the holdout's summary statistics (incl. its win rate) were printed once during
#   development, before any model existed; no model or setting was chosen using them.
# ---------------------------------------------------------------------------

# A trade can take up to 60 trading days (~90 calendar days) to resolve. Training signals
# from the last 90 days of 2017 would have outcomes that depend on 2018 (validation) prices,
# so they are dropped ("purged").

DESIGN_END = pd.Timestamp("2017-12-31")
PURGE_FROM = DESIGN_END - pd.Timedelta(days=90)

LR_FEATURES = ["above_ma200", "dist_ma200", "dist_ma50", "ret_63", "ret_252", "efficiency_60",
               "atr_pct", "channel_width", "rvol_20_60", "vol_ratio",
               "mkt_above_ma200", "mkt_vol_ratio", "rel_strength"]      # no ma_slope_50 (see 02)

TREE_FEATURES = LR_FEATURES + ["ma_slope_50"]                            # trees may use both

TEST_YEARS = range(2014, 2022)     

# ---------------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------------

def make_X(data, features):
    """Features as plain numbers: True/False -> 1/0, log of vol_ratio, asset class one-hot."""
    X = data[features].astype(float)
    X["vol_ratio"] = np.log(X["vol_ratio"])                   # tame the 27x outlier
    classes = pd.get_dummies(data["asset_class"], prefix="is", dtype=float)
    return pd.concat([X, classes], axis=1)


def evaluate(name, model, X_tr, X_v):
    """Train on design, score on validation, add one row to the scores table."""
    model.fit(X_tr, train["outcome"])
    val_probs = model.predict_proba(X_v)[:, 1]
    train_auc = roc_auc_score(train["outcome"], model.predict_proba(X_tr)[:, 1])
    val_acc = (val["outcome"] == (val_probs >= 0.5)).mean() * 100
    val_auc = roc_auc_score(val["outcome"], val_probs)
    scores.append({"model": name, "train AUC": train_auc, "val AUC": val_auc, "val accuracy %": val_acc})
    return model


def walk_forward(model, features, scale):
    """Train on all years before, test on the next year, 2014 ... 2021, 90-day purge before each test year."""
    aucs = {}
    for year in TEST_YEARS:
        test_start = pd.Timestamp(f"{year}-01-01")
        tr = dataset[dataset["date"] <= test_start - pd.Timedelta(days=90)]
        te = dataset[dataset["date"].dt.year == year]

        X_tr = make_X(tr, features)
        X_te = make_X(te, features).reindex(columns=X_tr.columns, fill_value=0)

        if scale:
            scaler = StandardScaler().fit(X_tr)
            X_tr = scaler.transform(X_tr)
            X_te = scaler.transform(X_te)
        
        m = clone(model)
        m.fit(X_tr, tr["outcome"])
        te_probs = m.predict_proba(X_te)[:, 1]
        aucs[year] = roc_auc_score(te["outcome"], te_probs)
    return aucs

# ---------------------------------------------------------------------------
# Data: train = design period (purged), val = validation period
# ---------------------------------------------------------------------------

dataset = pd.read_csv(DATA / "dataset.csv", parse_dates=["date"])

train = dataset[dataset["period"] == "design"]
n_design = len(train)
train = train[train["date"] <= PURGE_FROM]
val = dataset[dataset["period"] == "validation"]

print("=== Data ===")
for name, data in [("train", train), ("validation", val)]:
    print(f"{name:11} {len(data):5,} signals   {data['date'].min().date()} -> {data['date'].max().date()}   "
          f"win rate {data['outcome'].mean() * 100:.1f}%")
print(f"Purged {n_design - len(train)} training signals after {PURGE_FROM.date()} (their trades reach into 2018)")

# Scaled features for logistic regression, KNN, SVM and MLP. The scaler learns the average and
# spread from TRAINING only, then applies the same numbers to validation.
X_train = make_X(train, LR_FEATURES)
X_val = make_X(val, LR_FEATURES).reindex(columns=X_train.columns, fill_value=0)   # same columns, same order
scaler = StandardScaler().fit(X_train)
X_train_s = scaler.transform(X_train)
X_val_s = scaler.transform(X_val)

# Unscaled features for the trees: they only ask "above or below X?", so size doesn't matter
X_train_t = make_X(train, TREE_FEATURES)
X_val_t = make_X(val, TREE_FEATURES).reindex(columns=X_train_t.columns, fill_value=0)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

# Baseline: the lazy model - predict the most common training outcome for every trade
majority = int(train["outcome"].mean() >= 0.5)                     # 1 = win, 0 = loss
baseline_acc = (val["outcome"] == majority).mean() * 100            # how often that guess is right
baseline_auc = roc_auc_score(val["outcome"], [0.5] * len(val))     # same score for all -> can't rank
scores = [{"model": f"baseline (always {'win' if majority else 'loss'})",
           "train AUC": 0.5, "val AUC": baseline_auc, "val accuracy %": baseline_acc}]

logreg = evaluate("logistic regression", LogisticRegression(max_iter=1000), X_train_s, X_val_s)

# Boosting: 200 small trees, each correcting the previous ones' errors. Settings decided
# 2026-09-23 before seeing any boosting result. Fixed 200 trees instead of early stopping:
# sklearn's early stopping picks its check rows at random (mixing years), and stopping on
# validation would tune the model on the data used to judge it.
evaluate("gradient boosting",
         HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                        min_samples_leaf=50, early_stopping=False, random_state=0),
         X_train_t, X_val_t)

# From the ML course - settings as fixed in the RULES above
evaluate("KNN (50 neighbours)", KNeighborsClassifier(n_neighbors=50), X_train_s, X_val_s)
evaluate("SVM (RBF kernel)", SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, random_state=0),
         X_train_s, X_val_s)
evaluate("neural net (16 neurons)", MLPClassifier(hidden_layer_sizes=(16,), max_iter=500, random_state=0),
         X_train_s, X_val_s)


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------

table = pd.DataFrame(scores).set_index("model")
table["gap"] = table["train AUC"] - table["val AUC"]        # big gap = learned things that didn't carry over
table["passes bar?"] = np.where(table["val AUC"] >= 0.55, "yes", "no")

print("\n=== Scores (AUC 0.50 = coin flip, bar = 0.55) ===")
print(table.round({"train AUC": 3, "val AUC": 3, "val accuracy %": 1, "gap": 3}).to_string())

# Standardized features -> weights are comparable: + raises the win chance, - lowers it
weights = pd.Series(logreg.coef_[0], index=X_train.columns).sort_values()
#print("\n=== Logistic regression weights (learned on 2010-2017) ===")
#print(weights.round(2).to_string())


# ---------------------------------------------------------------------------
# Walk-forward: train on the past, test on the next year (2014 ... 2021)
# ---------------------------------------------------------------------------

WF_MODELS = [
    # (name, model, features, scale?) - same settings as in the Models section
    ("logistic regression", LogisticRegression(max_iter=1000), LR_FEATURES, True),
    ("gradient boosting", HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                           min_samples_leaf=50, early_stopping=False, random_state=0), TREE_FEATURES, False),
    ("KNN (50 neighbours)", KNeighborsClassifier(n_neighbors=50), LR_FEATURES, True),
    ("SVM (RBF kernel)", SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, random_state=0), LR_FEATURES, True),
    ("neural net (16 neurons)", MLPClassifier(hidden_layer_sizes=(16,), max_iter=500, random_state=0), LR_FEATURES, True),
]

wf_rows = {}
print("\nWalk-forward: 5 models x 8 test years ...")
for name, model, features, scale in WF_MODELS:
    wf_rows[name] = walk_forward(model, features, scale)

CLEAN_YEARS = [2018, 2019, 2020, 2021]      # never looked at during feature design

wf = pd.DataFrame(wf_rows).T                # rows = models, columns = test years
wf.columns = [str(y) for y in wf.columns]
clean = [str(y) for y in CLEAN_YEARS]
wf["mean"] = wf[[str(y) for y in TEST_YEARS]].mean(axis=1)
wf["clean > 0.50"] = (wf[clean] > 0.50).sum(axis=1).astype(str) + " of 4"

# The pre-registered bar: validation AUC >= 0.55 AND above 0.50 in at least 3 of the 4 clean years
val_auc = pd.DataFrame(scores).set_index("model")["val AUC"]
wf["passes bar?"] = np.where((val_auc.reindex(wf.index) >= 0.55) & ((wf[clean] > 0.50).sum(axis=1) >= 3),
                             "yes", "no")

print("\n=== Walk-forward AUC per test year (0.50 = coin flip, one year = about +-0.04 noise) ===")
print("    2014-2017 were seen during feature design (optimistic); 2018-2021 are clean")
print(wf.round(3).to_string())

print("\nNotes:")
print("  - SVC(probability=True) is deprecated in scikit-learn 1.9; kept as pre-registered.")
print("  - The neural net did not fully converge within its pre-set 500 iterations; not raised afterwards.")

# Save the results for the figures (research/src/report_figures.py). research/data/ is gitignored.
table.to_csv(DATA / "model_scores.csv")
wf.to_csv(DATA / "walk_forward.csv")
