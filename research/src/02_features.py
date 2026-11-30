# free signals: https://194-242-56-10.sslip.io/m/gh
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORY = REPO_ROOT / "research" / "data" / "history"
DATA = REPO_ROOT / "research" / "data"

# Research universe - rules and reasons in research/docs/UNIVERSE.md
UNIVERSE = ["SPY", "IWM", "EFA", "EEM", "IYR",         # stocks + real estate
            "TLT", "IEF", "LQD", "HYG",                # bonds
            "UUP", "FXE", "FXY",                       # currencies
            "GLD", "SLV", "USO", "UNG", "DBA", "DBB"]  # commodities


# Asset class for each ticker
ASSET_CLASS = {t: "stocks + real estate" for t in ["SPY", "IWM", "EFA", "EEM", "IYR"]}
ASSET_CLASS.update({t: "bonds" for t in ["TLT", "IEF", "LQD", "HYG"]})
ASSET_CLASS.update({t: "currencies" for t in ["UUP", "FXE", "FXY"]})
ASSET_CLASS.update({t: "commodities" for t in ["GLD", "SLV", "USO", "UNG", "DBA", "DBB"]})


# Decided 2026-09-23, before any modelling (design-period correlations):
#   ma_slope_50 ~ ret_63 (corr 0.92) -> logistic regression uses ret_63 only;
#   tree models may use both. Kept in dataset.csv either way.

# Features to compute
TICKER_FEATURES = ["above_ma200", "dist_ma200", "dist_ma50", "ma_slope_50", "ret_63", "ret_252", "efficiency_60", "atr_pct", "channel_width", "rvol_20_60", "vol_ratio"]
MARKET_FEATURES = ["mkt_above_ma200", "mkt_vol_ratio", "rel_strength"]
FEATURES = TICKER_FEATURES + MARKET_FEATURES + ["asset_class"]

def load_adjusted_data(ticker):
    """Daily bars with open/high/low/close all adjusted for splits and dividends."""
    df = pd.read_csv(HISTORY / f"{ticker}.csv")
    df["date"] = pd.to_datetime(df["date"])
    df = df[['date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']]
    df = df.sort_values("date").reset_index(drop=True)
    df["factor"] = df["adj_close"] / df["close"]     # compute BEFORE overwriting close
    df["close"] = df["adj_close"]
    df["open"] = df["open"] * df["factor"]
    df["high"] = df["high"] * df["factor"]
    df["low"] = df["low"] * df["factor"]
    df = df.drop(columns=["adj_close", "factor"])
    return df


def ticker_features(ticker):
    df = load_adjusted_data(ticker)

    # Trend features
    # MA200
    df["ma200"] = df["close"].rolling(200).mean()
    df["above_ma200"] = df["close"] > df["ma200"]
    df["dist_ma200"] = (df["close"] - df["ma200"]) / df["ma200"] * 100
    # MA50
    df["ma50"] = df["close"].rolling(50).mean()
    df["dist_ma50"] = (df["close"] - df["ma50"]) / df["ma50"] * 100
    # MA slope
    df["ma_slope_50"] = (df["ma50"] - df["ma50"].shift(20)) / df["ma50"].shift(20) * 100
    # 63-day and 252-day returns
    df["ret_63"] = df["close"].pct_change(63) * 100
    df["ret_252"] = df["close"].pct_change(252) * 100
    # Efficiency (60-day)
    net = (df["close"] - df["close"].shift(60)).abs()
    path = df["close"].diff().abs().rolling(60).sum()
    df["efficiency_60"] = net / path

    # Volatility features
    # ATR 
    prev_close = df["close"].shift(1)
    tr = [df["high"] - df["low"], (df["high"] - prev_close).abs(), (prev_close - df["low"]).abs()]
    df["atr"] = pd.concat(tr, axis=1).max(axis=1).rolling(20).mean()
    df["atr_pct"] = df["atr"] / df["close"] * 100
    # Channel width
    high20 = df["close"].rolling(20).max().shift(1)
    low20 = df["close"].rolling(20).min().shift(1)
    df["channel_width"] = (high20 - low20) / df["close"] * 100
    # RVol ratio (standard deviation of daily returns)
    daily_ret = df["close"].pct_change()
    df["rvol_20_60"] = daily_ret.rolling(20).std() / daily_ret.rolling(60).std()

    # Volume features
    avg_volume_20 = df["volume"].rolling(20).mean().shift(1)
    df["vol_ratio"] = df["volume"] / avg_volume_20 

    df["ticker"] = ticker
    return df[["date", "ticker"] + TICKER_FEATURES]


def market_features():
    spy = load_adjusted_data("SPY")
    spy_ret = spy["close"].pct_change()
    # Market above MA200
    spy["mkt_above_ma200"] = spy["close"] > spy["close"].rolling(200).mean()
    # Market volatility ratio (SPY daily returns, last 20 days vs its 1-year median)
    spy_vol_20 = spy_ret.rolling(20).std()
    spy["mkt_vol_ratio"] = spy_vol_20 / spy_vol_20.rolling(252).median()
    # Relative strength
    spy["spy_ret_63"] = spy["close"].pct_change(63) * 100

    return spy[["date", "mkt_above_ma200", "mkt_vol_ratio", "spy_ret_63"]]


def feature_table(design, column, buckets = 5):
    values = design[column]
    if pd.api.types.is_numeric_dtype(values) and values.dtype != bool:
        groups = pd.qcut(values, buckets, precision=1) 
    else:
        groups = values
    table = design.groupby(groups)["outcome"].agg(["count", "mean"])
    table["± noise"] = (table["mean"] * (1 - table["mean"]) / table["count"]) ** 0.5 * 100   
    table["mean"] = table["mean"] * 100
    table = table.rename(columns={"count": "trades", "mean": "win rate %"})
    return table


#Read signals
signals = pd.read_csv(DATA / "signals.csv", parse_dates=["date"])

#Compute ticker features
features = pd.concat([ticker_features(t) for t in UNIVERSE], ignore_index=True)
#Compute market features
market = market_features()

# Merge, then check it didn't add or lose rows and every signal got its features
n_before = len(signals)
signals = signals.merge(features, on=["ticker", "date"], how="left")
assert len(signals) == n_before, "merge changed the number of rows"
assert signals["above_ma200"].notna().all(), "some signals got no feature value"

# Merge market features
signals = signals.merge(market, on="date", how="left")
assert len(signals) == n_before, "market merge changed the number of rows"
assert signals["mkt_above_ma200"].notna().all(), "some signals got no market value"

# Add asset class
signals["asset_class"] = signals["ticker"].map(ASSET_CLASS)

# Needs both: the ticker's 3-month return and SPY's
signals["rel_strength"] = signals["ret_63"] - signals["spy_ret_63"]

design = signals[signals["period"] == "design"].copy()

for feature in FEATURES:
    print(f"\n=== {feature} (design period) ===")
    print(feature_table(design, feature).round(1))


# Correlation analysis
numeric = [f for f in FEATURES if pd.api.types.is_numeric_dtype(design[f]) and design[f].dtype != bool]
corr = design[numeric].corr()          # a table: every feature against every other

print("\n=== Feature pairs with |correlation| > 0.9 (design period) ===")
for i, a in enumerate(numeric):
    for b in numeric[i + 1:]:          # each pair once (a-b, not also b-a)
        if abs(corr.loc[a, b]) > 0.9:
            print(f"{a:15} {b:15} {corr.loc[a, b]:+.2f}")


# Save features. The holdout goes to its own file, so training and validation scripts
# (which only load dataset.csv) can't touch it by accident. Only the final evaluation reads it.
KEEP = ["date", "ticker", "period", "outcome"] + FEATURES
is_holdout = signals["period"] == "holdout"
signals.loc[~is_holdout, KEEP].to_csv(DATA / "dataset.csv", index=False)
signals.loc[is_holdout, KEEP].to_csv(DATA / "holdout.csv", index=False)
print(f"\nSaved {(~is_holdout).sum():,} rows (design + validation) to research/data/dataset.csv")
print(f"Saved {is_holdout.sum():,} holdout rows to research/data/holdout.csv - do not open until the final test")