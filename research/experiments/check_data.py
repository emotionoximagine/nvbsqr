# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORY = REPO_ROOT / "research" / "data" / "history"

# Research universe - rules and reasons in research/docs/UNIVERSE.md
UNIVERSE = ["SPY", "IWM", "EFA", "EEM", "IYR",      # stocks + real estate
            "TLT", "IEF", "LQD", "HYG",             # bonds
            "UUP", "FXE", "FXY",                    # currencies
            "GLD", "SLV", "USO", "UNG", "DBA", "DBB"]  # commodities

for ticker in UNIVERSE:
    df = pd.read_csv(HISTORY / f"{ticker}.csv")
    df["date"] = pd.to_datetime(df["date"])
    df = df[['date', 'open', 'high', 'low', 'close', 'adj_close']]
    df = df.sort_values("date").reset_index(drop=True)

    df["close_change_pct"] = df["close"].pct_change() * 100
    max_close_change = df["close_change_pct"].abs().max()
    first_date_ratio = df.iloc[0]["adj_close"] / df.iloc[0]["close"] * 100
    last_date_ratio = df.iloc[-1]["adj_close"] / df.iloc[-1]["close"] * 100
    
    max_date = df.loc[df["close_change_pct"].abs().idxmax(), "date"].date()

    print(f"Ticker: {ticker}  |  Max close change: {max_close_change:.2f}%  |  Date: {max_date}")   
    print(f"First date ratio: {first_date_ratio:.2f}%  |  Last date ratio: {last_date_ratio:.2f}%")