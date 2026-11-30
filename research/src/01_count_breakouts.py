# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORY = REPO_ROOT / "research" / "data" / "history"

# Research universe - rules and reasons in research/docs/UNIVERSE.md
UNIVERSE = ["SPY", "IWM", "EFA", "EEM", "IYR",         # stocks + real estate
            "TLT", "IEF", "LQD", "HYG",                # bonds
            "UUP", "FXE", "FXY",                       # currencies
            "GLD", "SLV", "USO", "UNG", "DBA", "DBB"]  # commodities

# Signal and label settings - fixed before looking at results, don't tune them
CHANNEL = 20         # breakout: close >= highest close of the 20 days before today
ATR_PERIOD = 20      # average true range over 20 days
TARGET_ATR = 2.0     # win:  entry + 2 ATR
STOP_ATR = 1.5       # loss: entry - 1.5 ATR
MAX_DAYS = 60        # give up after 60 trading days

# Time periods (SPEC 0.1) - fixed in advance
STUDY_START = "2010-01-01"      # signals are counted from here
DESIGN_END = "2017-12-31"       # design: explore and build everything
VALIDATION_END = "2021-12-31"   # validation: choose the model and threshold
HOLDOUT_END = "2026-06-30"      # holdout: look ONCE, at the very end

# Chance of hitting the target first if price moved like a coin flip (no drift)
CHANCE = STOP_ATR / (STOP_ATR + TARGET_ATR) * 100


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def load_adjusted_data(ticker):
    """Daily bars with open/high/low/close all adjusted for splits and dividends."""
    df = pd.read_csv(HISTORY / f"{ticker}.csv")
    df["date"] = pd.to_datetime(df["date"])
    df = df[['date', 'open', 'high', 'low', 'close', 'adj_close']]
    df = df.sort_values("date").reset_index(drop=True)
    df["factor"] = df["adj_close"] / df["close"]     # compute BEFORE overwriting close
    df["close"] = df["adj_close"]
    df["open"] = df["open"] * df["factor"]
    df["high"] = df["high"] * df["factor"]
    df["low"] = df["low"] * df["factor"]
    df = df.drop(columns=["adj_close", "factor"])
    return df


def add_signals(df):
    """ATR and the breakout / breakdown flags."""
    prev_close = df["close"].shift(1)
    tr = [df["high"] - df["low"], (df["high"] - prev_close).abs(), (prev_close - df["low"]).abs()]
    df["tr"] = pd.concat(tr, axis=1).max(axis=1)
    df["atr"] = df["tr"].rolling(ATR_PERIOD).mean()
    df["is_breakout"] = df["close"] >= df["close"].rolling(CHANNEL).max().shift(1)
    df["is_breakdown"] = df["close"] <= df["close"].rolling(CHANNEL).min().shift(1)
    return df


# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------

def label_signal(df, i):
    """Label the signal on row i: enter at the next open, walk forward up to MAX_DAYS."""
    entry = df.loc[i + 1, "open"]
    atr = df.loc[i, "atr"]
    target = entry + TARGET_ATR * atr
    stop = entry - STOP_ATR * atr
    last = min(i + MAX_DAYS, len(df) - 1)

    for j in range(i + 1, last + 1):
        # stop checked first -> a day that hits both counts as a loss
        if df.loc[j, "low"] <= stop:
            return {"entry": entry, "atr": atr, "target": target, "stop": stop, "outcome": 0, "exit_reason": "stop", "days": j - i}
        if df.loc[j, "high"] >= target:
            return {"entry": entry, "atr": atr, "target": target, "stop": stop, "outcome": 1, "exit_reason": "target", "days": j - i}
    return {"entry": entry, "atr": atr, "target": target, "stop": stop, "outcome": 0, "exit_reason": "timeout", "days": last - i}


def label_all(df, rows_to_try):
    """Label candidate rows one trade at a time (option C): skip rows while a trade is open."""
    rows = []
    free_from = 0

    for i in rows_to_try:
        if i < free_from:
            continue                          # previous trade still open
        if i + MAX_DAYS > len(df) - 1:
            continue                          # outcome not known yet (end of data)
        result = label_signal(df, i)
        result["date"] = df.loc[i, "date"]
        rows.append(result)
        free_from = i + result["days"] + 1    # free again the day after it resolved

    return pd.DataFrame(rows)


def period(date):
    """Which SPEC period a signal date belongs to."""
    if date <= pd.Timestamp(DESIGN_END):
        return "design"
    if date <= pd.Timestamp(VALIDATION_END):
        return "validation"
    if date <= pd.Timestamp(HOLDOUT_END):
        return "holdout"
    return "after"          # after the holdout end - not used in the study


def label_ticker(ticker):
    """All labelled trades for one ticker: breakout days and every day (baseline)."""
    df = add_signals(load_adjusted_data(ticker))
    study = df[df["date"] >= STUDY_START]
    breakouts = study[study["is_breakout"]]

    signals = label_all(df, breakouts.index)
    baseline = label_all(df, study.index)
    for table in (signals, baseline):
        table["ticker"] = ticker
        table["period"] = table["date"].apply(period)

    # identifying columns first, so the CSV is easy to read
    cols = ["date", "ticker", "period", "entry", "atr", "target", "stop", "outcome", "exit_reason", "days"]
    return signals[cols], baseline[cols]


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def summarize(labelled):
    """One comparison row for a set of labelled trades."""
    return {
        "trades": len(labelled),
        "win rate %": labelled["outcome"].mean() * 100,
        "avg days": labelled["days"].mean(),
        "stop %": (labelled["exit_reason"] == "stop").mean() * 100,
        "timeout %": (labelled["exit_reason"] == "timeout").mean() * 100,
    }


def print_comparison(signals, baseline, title):
    """Breakout days vs. every day, side by side."""
    comparison = pd.DataFrame({
        "breakout days": summarize(signals),
        "every day": summarize(baseline),
    }).T
    comparison["trades"] = comparison["trades"].astype(int)
    edge = (signals["outcome"].mean() - baseline["outcome"].mean()) * 100

    print(f"\n=== {title} ===")
    print(comparison.round(1).to_string())
    print(f"\nChance (coin-flip market, no drift): {CHANCE:.1f}%")
    print(f"Breakout edge over every day:        {edge:+.1f} points")


def show_label(df, i):
    """Print one labelled signal and the days it walked through, for checking by hand."""
    r = label_signal(df, i)
    signal_day = df.loc[i]
    result = {"target": "WIN", "stop": "LOSS", "timeout": "LOSS (timeout)"}[r["exit_reason"]]

    print(f"\n=== Signal on {signal_day['date'].date()} ===")
    print(f"Signal close:  {signal_day['close']:8.2f}   (broke the 20-day high)")
    print(f"ATR:           {r['atr']:8.2f}   ({r['atr'] / signal_day['close'] * 100:.2f}% of price)")
    print(f"Entry:         {r['entry']:8.2f}   (next day's open)")
    print(f"Target:        {r['target']:8.2f}   (entry + {TARGET_ATR} ATR)")
    print(f"Stop:          {r['stop']:8.2f}   (entry - {STOP_ATR} ATR)")
    print(f"Result:        {result} after {r['days']} days")

    # The days the label walked through, with the hit marked
    walk = df.loc[i + 1 : i + r["days"], ["date", "open", "high", "low", "close"]].copy()
    walk.insert(0, "day", range(1, len(walk) + 1))
    walk["date"] = walk["date"].dt.date
    walk["hit"] = ""
    walk.loc[walk["low"] <= r["stop"], "hit"] = "<- STOP"
    walk.loc[walk["high"] >= r["target"], "hit"] = "<- TARGET"
    print("\nDays in the trade:")
    print(walk.round(2).to_string(index=False))


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

all_signals = []
all_baseline = []

for ticker in UNIVERSE:
    s, b = label_ticker(ticker)
    all_signals.append(s)
    all_baseline.append(b)

# 18 separate tables (a Python list) -> one table each
signals = pd.concat(all_signals, ignore_index=True)
baseline = pd.concat(all_baseline, ignore_index=True)

# Save the full datasets (all years). research/data/ is gitignored.
signals.to_csv(REPO_ROOT / "research" / "data" / "signals.csv", index=False)     # for the ML part
baseline.to_csv(REPO_ROOT / "research" / "data" / "baseline.csv", index=False)   # control group

# How many signals fall in each period. Counting rows is fine - it doesn't look at outcomes.
print("=== Signals per period (counts only) ===")
print(signals["period"].value_counts().reindex(["design", "validation", "holdout", "after"], fill_value=0).to_string())

# Analyse the design period only - validation and holdout stay unseen (SPEC 0.1)
design_signals = signals[signals["period"] == "design"]
design_baseline = baseline[baseline["period"] == "design"]
print_comparison(design_signals, design_baseline, "All 18 tickers, 2010-2017")

print(f"\nSaved {len(signals):,} signals and {len(baseline):,} baseline trades (all years) to research/data/")
print("Results page: python3 research/src/report_breakouts.py\n")

# To inspect a single signal by hand:
# spy = add_signals(load_adjusted_data("SPY"))
# show_label(spy, spy[(spy["date"] >= STUDY_START) & spy["is_breakout"]].index[0])
