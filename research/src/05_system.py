# free signals: https://194-242-56-10.sslip.io/m/gh
from pathlib import Path
import pandas as pd
from stats import sharpe, block_bootstrap_sharpe_ci     # SPEC 0.4: 20-day blocks, 10,000 resamples, seed 0

REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORY = REPO_ROOT / "research" / "data" / "history"
DATA = REPO_ROOT / "research" / "data"

# Research universe - rules and reasons in research/docs/UNIVERSE.md
UNIVERSE = ["SPY", "IWM", "EFA", "EEM", "IYR",         # stocks + real estate
            "TLT", "IEF", "LQD", "HYG",                # bonds
            "UUP", "FXE", "FXY",                       # currencies
            "GLD", "SLV", "USO", "UNG", "DBA", "DBB"]  # commodities

ATR_PERIOD = 20

CAPITAL = 1_000_000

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


# Periods from research/docs/PHASE3.md: start flat, close anything still open at the end
START = pd.Timestamp("2022-01-03")
END = pd.Timestamp("2026-06-30")


def run_ticker(df, ticker, start=START, end=END, cost_bps=0):
    """One ticker, long and short: 20-day breakout in, 10-day channel out, 2 ATR stop, pyramiding up to 4 units."""
    df = df[df["date"] <= end].reset_index(drop=True)            # nothing after the period
    df["high20"] = df["close"].rolling(20).max().shift(1)        # the 20 closes before today
    df["low10"] = df["close"].rolling(10).min().shift(1)         # the 10 closes before today
    df["low20"] = df["close"].rolling(20).min().shift(1)         # the 20 closes before today
    df["high10"] = df["close"].rolling(10).max().shift(1)        # the 10 closes before today
    prev_close = df["close"].shift(1)
    tr = [df["high"] - df["low"], (df["high"] - prev_close).abs(), (prev_close - df["low"]).abs()]
    df["tr"] = pd.concat(tr, axis=1).max(axis=1)
    df["atr"] = df["tr"].rolling(ATR_PERIOD).mean()

    def close_trade(exit_date, exit_price, reason):
        """Record the whole position, all units sold at exit_price. R = P&L per share of each unit / 2 ATR."""
        trades.append({"ticker": ticker, "entry_date": entry_date, "entry": fills[0],
                       "units": len(fills), "exit_date": exit_date, "exit": exit_price,
                       "exit_reason": reason,
                       "R": sum(exit_price - f for f in fills) / (2 * atr) * side,
                       "side": "long" if side == 1 else "short",
                       "pnl": cash - cash_at_entry})

    def stop_hit(i):
        """Stop fill price if today touched the stop, else None."""
        if side == 1 and df.loc[i, "low"] <= stop:
            return min(df.loc[i, "open"], stop)
        if side == -1 and df.loc[i, "high"] >= stop:
            return max(df.loc[i, "open"], stop)
        return None

    def add_fill(i, trigger):
        """Fill price if today touched the add trigger, else None."""
        if side == 1 and df.loc[i, "high"] >= trigger:
            return max(df.loc[i, "open"], trigger)
        if side == -1 and df.loc[i, "low"] <= trigger:
            return min(df.loc[i, "open"], trigger)
        return None

    def fill_order(qty, price):
        """Buy (qty > 0) or sell (qty < 0) at price, paying cost_bps on the traded value."""
        nonlocal cash, position
        cash -= qty * price                                  # buying costs cash, selling brings it in
        cash -= abs(qty) * price * cost_bps / 10_000         # costs are paid on both sides
        position += qty

    # The open position (set when an entry fills)
    entry_date = None
    fills = []              # fill price of each unit, first one = entry
    atr = None              # fixed at the entry signal day
    stop = None             # 2 ATR from the last fill (below for long, above for short), shared by all units

    trades = []
    pending = None          # "long", "short", "exit" or None: an order waiting for the next open
    in_trade = False
    side = None             # +1 = long, -1 = short

    position = 0.0
    cash = 0.0
    shares = None
    equity = []

    for i in range(len(df)):
        # 1. At the open: fill yesterday's order
        if pending in ("long", "short"):
            side = 1 if pending == "long" else -1
            entry_date, fills = df.loc[i, "date"], [df.loc[i, "open"]]
            atr = df.loc[i - 1, "atr"]
            shares = 0.01 * CAPITAL / atr
            cash_at_entry = cash
            fill_order(side * shares, df.loc[i, "open"])
            stop = fills[-1] - atr * 2 * side
            in_trade = True
        elif pending == "exit":
            fill_order(-position, df.loc[i, "open"])
            close_trade(df.loc[i, "date"], df.loc[i, "open"], "10-day channel")
            in_trade = False
        pending = None

        # 2a. During the day: the stop
        exit_price = stop_hit(i) if in_trade else None
        if exit_price is not None:
            fill_order(-position, exit_price)
            close_trade(df.loc[i, "date"], exit_price, "stop")
            in_trade = False

        # 2b. During the day: add units to the trade
        while in_trade and len(fills) < 4:
            trigger = fills[-1] + 0.5 * atr * side
            fill = add_fill(i, trigger)
            if fill is None:
                break
            fill_order(side * shares, fill)
            fills.append(fill)
            stop = fill - atr * 2 * side

        # 3. At the close: decide tomorrow's order
        if in_trade:
            if (side == 1 and df.loc[i, "close"] < df.loc[i, "low10"]) or (side == -1 and df.loc[i, "close"] > df.loc[i, "high10"]):
                pending = "exit"
        elif df.loc[i, "date"] >= start:
            if df.loc[i, "close"] >= df.loc[i, "high20"]: pending = "long"
            elif df.loc[i, "close"] <= df.loc[i, "low20"]: pending = "short"

        # Still in a trade on the last day: close it at that day's close (PHASE3.md)
        if i == len(df) - 1 and in_trade:
            fill_order(-position, df.loc[i, "close"])
            close_trade(df.loc[i, "date"], df.loc[i, "close"], "end of period")

        # Update equity
        if df.loc[i, "date"] >= start:
            equity.append({"date": df.loc[i, "date"], "equity": cash + position * df.loc[i, "close"], 
                           "gross": abs(position) * df.loc[i, "close"]})

    return pd.DataFrame(trades), pd.DataFrame(equity)


# ---------------------------------------------------------------------------
# Step 5: all 18 ETFs together
# ---------------------------------------------------------------------------

def run_portfolio(cost_bps, start=START, end=END):
    """Every ticker in the universe, each traded independently. Returns all trades and each ticker's equity by date."""
    all_trades, all_equity = [], []
    for ticker in UNIVERSE:
        trades, equity = run_ticker(load_adjusted_data(ticker), ticker, start=start, end=end, cost_bps=cost_bps)
        equity["ticker"] = ticker
        all_trades.append(trades)
        all_equity.append(equity)
    trades = pd.concat(all_trades, ignore_index=True)
    days = pd.concat(all_equity)
    equity = days.pivot(index="date", columns="ticker", values="equity").ffill().fillna(0)
    gross = days.pivot(index="date", columns="ticker", values="gross").ffill().fillna(0)
    return trades, equity, gross


# ---------------------------------------------------------------------------
# Step 6: the measures in PHASE3.md, the control group and the cost levels
# ---------------------------------------------------------------------------

R_DOLLARS = 0.02 * CAPITAL                  # 1 R = 2 ATR x (1% of capital / ATR) = 2% of capital
COSTS_BPS = [0, 5, 10, 20]                  # per fill; 10 is the headline case


def metrics(daily_pnl, trades=None, gross=None):
    """Every measure in PHASE3.md, from a daily P&L series in dollars (no compounding)."""
    ret = daily_pnl / CAPITAL                                   # each day's P&L as a share of starting capital
    lo, hi, _ = block_bootstrap_sharpe_ci(ret.values)
    curve = daily_pnl.cumsum()                                  # total P&L so far
    peak = curve.cummax().clip(lower=0)                         # starting capital (P&L 0) counts as a peak
    row = {"annual return %": ret.mean() * 252 * 100,
           "volatility %": ret.std() * 252 ** 0.5 * 100,
           "Sharpe": sharpe(ret.values),
           "95% low": lo,
           "95% high": hi,
           "max drawdown %": (curve - peak).min() / CAPITAL * 100}
    if trades is not None:
        R = trades["pnl"] / R_DOLLARS                           # after costs
        row.update({"trades": len(trades),
                    "hit rate %": (trades["pnl"] > 0).mean() * 100,
                    "avg win R": R[R > 0].mean(),
                    "avg loss R": R[R <= 0].mean(),
                    "time in market %": (gross.sum(axis=1) > 0).mean() * 100,
                    "peak exposure x": gross.sum(axis=1).max() / CAPITAL})     # extra: the leverage limitation
    return row


def daily(equity):
    """Portfolio P&L per day, from each ticker's equity (which starts at 0)."""
    total = equity.sum(axis=1)
    return total.diff().fillna(total.iloc[0])


def buy_and_hold(start, end):
    """Control group: equal-weight buy-and-hold of the 18 ETFs (rebalanced daily), and SPY alone."""
    closes = pd.DataFrame({t: load_adjusted_data(t).set_index("date")["close"] for t in UNIVERSE})
    rets = closes.pct_change().loc[start:end]
    return rets.mean(axis=1) * CAPITAL, rets["SPY"] * CAPITAL


def run_period(start, end):
    """The full comparison table for one period. Returns the table and the daily P&L of every row."""
    rows, pnl = {}, {}
    for bps in COSTS_BPS:
        trades, equity, gross = run_portfolio(bps, start, end)
        if bps == 0:        # check: at 0 bps each ticker's P&L must equal its R x $20,000
            gap = (equity.iloc[-1] - trades.groupby("ticker")["R"].sum().reindex(equity.columns, fill_value=0) * R_DOLLARS).abs().max()
            assert gap < 0.01, f"equity and R disagree by ${gap:,.2f}"
        name = f"system, {bps} bps"
        pnl[name] = daily(equity)
        rows[name] = metrics(pnl[name], trades, gross)
    bh, spy = buy_and_hold(start, end)
    for name, series in [("buy & hold, 18 ETFs", bh), ("buy & hold, SPY", spy)]:
        pnl[name] = series.reindex(pnl["system, 0 bps"].index).fillna(0)
        rows[name] = metrics(pnl[name])
    return pd.DataFrame(rows).T, pd.DataFrame(pnl)


def show(table, title):
    fmt = {"annual return %": "{:+.1f}", "volatility %": "{:.1f}", "Sharpe": "{:+.2f}", "max drawdown %": "{:+.0f}",
           "trades": "{:.0f}", "hit rate %": "{:.0f}", "avg win R": "{:+.2f}", "avg loss R": "{:+.2f}",
           "time in market %": "{:.0f}", "peak exposure x": "{:.1f}"}
    out = table.copy()
    out["95% interval"] = [f"[{lo:+.2f}, {hi:+.2f}]" for lo, hi in zip(table["95% low"], table["95% high"])]
    for col, f in fmt.items():
        out[col] = out[col].map(lambda v, f=f: "" if pd.isna(v) else f.format(v))
    print(f"\n=== {title} ===")
    print(out[["annual return %", "volatility %", "Sharpe", "95% interval", "max drawdown %"]].to_string())
    print()
    print(out.loc[out.index.str.startswith("system"),
                  ["trades", "hit rate %", "avg win R", "avg loss R", "time in market %", "peak exposure x"]].to_string())


CONTEXT_START, CONTEXT_END = pd.Timestamp("2010-01-04"), pd.Timestamp("2021-12-31")

print("Turtle System 1, 18 ETFs, long and short. Capital $1,000,000, no compounding.")
print("Costs are per fill, as a share of the traded value. 1 R = 2% of capital. Sharpe without a risk-free rate.")

main, main_pnl = run_period(START, END)
show(main, f"MAIN RESULT: {START.date()} to {END.date()}")

context, context_pnl = run_period(CONTEXT_START, CONTEXT_END)
show(context, f"Context only: {CONTEXT_START.date()} to {CONTEXT_END.date()}")

# Saved for the figure and the results page (research/data/ is not committed)
main.to_csv(DATA / "system_metrics.csv")
context.to_csv(DATA / "system_metrics_context.csv")
main_pnl.to_csv(DATA / "system_daily.csv")
context_pnl.to_csv(DATA / "system_daily_context.csv")
