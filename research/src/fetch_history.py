#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
fetch_history.py — pull long daily history for the research study.

Why: dev/AlphaTrading/Alpha_Trading/historyData/*.json starts around May 2020
(~1,590 bars). That is one regime cycle, and the 60-day labels thin it further.
This pulls the same tickers from 2005 (or each ticker's inception) so the
design / validation / holdout split in the spec is possible.

This writes to research/data/history/ and touches nothing the live bots read.

    pip install yfinance pandas pyarrow
    python3 research/src/fetch_history.py                  # all cached tickers
    python3 research/src/fetch_history.py SPY QQQ NVDA     # just these
    python3 research/src/fetch_history.py --start 2000-01-01

Output: one CSV per ticker — date, open, high, low, close, adj_close, volume —
plus coverage.csv listing each ticker's first and last bar, which you need when
choosing split dates (GBTC starts 2015, SOXL and TQQQ 2010, and so on).
"""

import argparse
import glob
import os
import sys
import time

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, "dev", "AlphaTrading", "Alpha_Trading", "historyData")
OUT = os.path.join(ROOT, "research", "data", "history")


def tickers_from_cache():
    return sorted(os.path.splitext(os.path.basename(p))[0]
                  for p in glob.glob(os.path.join(CACHE, "*.json")))


def fetch(ticker, start, end):
    import yfinance as yf
    df = yf.download(ticker, start=start, end=end, auto_adjust=False,
                     progress=False, threads=False)
    if df.empty:
        return None
    if isinstance(df.columns, pd.MultiIndex):        # yfinance >= 0.2.51
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns={
        "Open": "open", "High": "high", "Low": "low", "Close": "close",
        "Adj Close": "adj_close", "Volume": "volume",
    })
    df.index.name = "date"
    keep = ["open", "high", "low", "close", "adj_close", "volume"]
    return df[[c for c in keep if c in df.columns]].dropna(how="all")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tickers", nargs="*", help="default: every ticker in historyData/")
    ap.add_argument("--start", default="2005-01-01")
    ap.add_argument("--end", default=None, help="default: today")
    ap.add_argument("--sleep", type=float, default=0.5)
    args = ap.parse_args()

    names = args.tickers or tickers_from_cache()
    if not names:
        sys.exit(f"no tickers given and none found in {CACHE}")

    os.makedirs(OUT, exist_ok=True)
    end = args.end or pd.Timestamp.today().strftime("%Y-%m-%d")
    rows, failed = [], []

    print(f"{len(names)} tickers, {args.start} -> {end}, writing to {OUT}\n")
    for i, t in enumerate(names, 1):
        try:
            df = fetch(t, args.start, end)
        except Exception as exc:                      # noqa: BLE001
            print(f"  [{i:>3}/{len(names)}] {t:<8} FAILED  {exc}")
            failed.append(t)
            time.sleep(args.sleep)
            continue

        if df is None or df.empty:
            print(f"  [{i:>3}/{len(names)}] {t:<8} no data")
            failed.append(t)
        else:
            df.to_csv(os.path.join(OUT, f"{t}.csv"))
            first, last = df.index[0].date(), df.index[-1].date()
            years = (df.index[-1] - df.index[0]).days / 365.25
            rows.append({"ticker": t, "bars": len(df), "first": first,
                         "last": last, "years": round(years, 1)})
            print(f"  [{i:>3}/{len(names)}] {t:<8} {len(df):>5} bars  "
                  f"{first} -> {last}  ({years:.1f}y)")
        time.sleep(args.sleep)

    if rows:
        cov = pd.DataFrame(rows)
        # Merge with the existing coverage so fetching a few tickers doesn't drop the rest
        cov_path = os.path.join(OUT, "coverage.csv")
        if os.path.exists(cov_path):
            old = pd.read_csv(cov_path)
            old = old[~old["ticker"].isin(cov["ticker"])]
            cov = pd.concat([old, cov], ignore_index=True)
        # Old rows come back from CSV as text, new ones are date objects - make both text
        cov["first"] = cov["first"].astype(str)
        cov["last"] = cov["last"].astype(str)
        cov = cov.sort_values("first")
        cov.to_csv(cov_path, index=False)
        print(f"\ncoverage.csv written — {len(cov)} tickers")
        print(f"  earliest start : {cov['first'].min()}")
        print(f"  median start   : {pd.to_datetime(cov['first']).median().date()}")
        print(f"  with >=15y     : {(cov['years'] >= 15).sum()}")
        print(f"  with >=10y     : {(cov['years'] >= 10).sum()}")
        print("\nPick split dates from this. Tickers that start after your design"
              "\nwindow can only enter the study later — say so in the README.")
    if failed:
        print(f"\nfailed ({len(failed)}): {', '.join(failed)}")


if __name__ == "__main__":
    main()
