"""
Figures for the results pages (research/results/figures/). Presentation only.

Reads what the other scripts saved - dataset.csv (design + validation), signals.csv (period counts
only), the price history, 03_model.py's model_scores.csv / walk_forward.csv and 05_system.py's
system_metrics.csv / system_daily.csv. Never reads holdout.csv. Design-period figures use design rows only.

Run from the repo root, after 01, 02, 03 and 05:
    python3 research/src/report_figures.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.colors as mcolors
import matplotlib.dates as mdates
import plot_style as ps

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "research" / "data"
HISTORY = DATA / "history"

CHANCE = 1.5 / (1.5 + 2.0) * 100        # coin-flip win rate for the +2 / -1.5 ATR label


# ---------------------------------------------------------------------------
# README: the time split
# ---------------------------------------------------------------------------

def split_timeline():
    counts = pd.read_csv(DATA / "signals.csv", usecols=["period"])["period"].value_counts()
    fig, ax = ps.figure(10, 2.9)
    spans = [  # start, end, label, colour, text colour
        (2005.0, 2010.0, "History only\n(feature warm-up)", "#DADADA", ps.MUTED),
        (2010.0, 2017.75, f"Design\n{counts['design']:,} signals", ps.NAVY, "white"),
        (2018.0, 2021.75, f"Validation\n{counts['validation']:,} signals", ps.BLUE, "white"),
        (2022.0, 2026.5, f"Holdout\n{counts['holdout']:,} signals", ps.ACCENT, "white"),
    ]
    for start, end, label, colour, text in spans:
        ax.barh(0, end - start, left=start, height=0.55, color=colour)
        ax.text((start + end) / 2, 0, label, ha="center", va="center", color=text, fontsize=10,
                fontweight="bold" if text == "white" else "normal")
    for start in (2017.75, 2021.75):          # the 90-day purges
        ax.barh(0, 0.25, left=start, height=0.55, color="white", hatch="////", edgecolor=ps.REF, linewidth=0)
    ax.annotate("90-day purge", xy=(2017.87, 0.3), xytext=(2016.2, 0.62), fontsize=9, color=ps.MUTED,
                arrowprops=dict(arrowstyle="-", color=ps.REF, lw=0.8))
    ax.set_xlim(2005, 2026.7)
    ax.set_ylim(-0.5, 0.8)
    ax.set_yticks([])
    ax.set_xticks(range(2005, 2027, 3))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ps.finish(fig, "Three periods, fixed before any result",
              "Build and train on design, choose on validation, test once on the holdout",
              "Signals: 20-day breakouts on 18 ETFs, one trade at a time per ticker.",
              ps.FIGURES / "split_timeline.png")


# ---------------------------------------------------------------------------
# Audit: the overnight gap, live tickers vs research universe
# ---------------------------------------------------------------------------

# Long-side extra cost per trade in % (gap after a breakout minus a normal day's gap).
# Live tickers: measured once on 2026-09-22 (research/docs/AUDIT.md, finding 4).
# Research universe: research/results/overnight_gap.md.
LIVE_GAP = {"GBTC": 0.78, "REMX": 0.15, "LABU": 0.13, "USO": 0.13, "SLV": 0.12,
            "SIVR": 0.12, "SGOL": 0.03, "IAU": 0.02, "GLD": 0.01}
RESEARCH_GAP = {"SPY": -0.04, "IWM": -0.03, "EFA": -0.09, "EEM": -0.04, "IYR": -0.04, "TLT": 0.00,
                "IEF": -0.01, "LQD": -0.05, "HYG": -0.03, "UUP": 0.02, "FXE": 0.01, "FXY": 0.06,
                "GLD": 0.01, "SLV": 0.12, "USO": 0.13, "UNG": -0.02, "DBA": 0.02, "DBB": -0.04}
# Medians from the unrounded measurements (the per-ticker values above are rounded to 0.01)
LIVE_MEDIAN, RESEARCH_MEDIAN = 0.124, -0.015


def overnight_gap():
    fig, axes = ps.figure(10, 5.6, ncols=2, sharex=True, gridspec_kw={"width_ratios": [1, 1]})
    for ax, (name, values, median) in zip(axes, [("Live bot, 9 tickers", LIVE_GAP, LIVE_MEDIAN),
                                                 ("Research universe, 18 ETFs", RESEARCH_GAP, RESEARCH_MEDIAN)]):
        s = pd.Series(values).sort_values()
        colours = [ps.ACCENT if v > 0 else ps.BLUE for v in s]
        ax.barh(s.index, s.values, color=colours, height=0.65)
        ax.axvline(0, color=ps.INK, lw=0.8)
        ax.set_title(f"{name}\nmedian {median:+.3f}% per trade", loc="left", fontsize=10.5)
        ax.set_xlim(-0.14, 0.84)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0", "0.2", "0.4", "0.6", "0.8"])
        ax.set_xlabel("extra cost per long trade, %")
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
    ps.finish(fig, "Filling at the close flatters the live tickers, not the research universe",
              "Orange = the real next-day open is worse than the backtest assumes",
              "Extra cost = overnight gap after a breakout minus a normal day's gap. Positive = backtest too optimistic.",
              ps.FIGURES / "overnight_gap.png")


# ---------------------------------------------------------------------------
# Data checks: what dividends do to a price series
# ---------------------------------------------------------------------------

def dividends_hyg():
    h = pd.read_csv(HISTORY / "HYG.csv", parse_dates=["date"]).sort_values("date")
    price = h["close"] / h["close"].iloc[0] * 100
    total = h["adj_close"] / h["adj_close"].iloc[0] * 100
    fig, ax = ps.figure(10, 4.8)
    ax.fill_between(h["date"], price, total, color=ps.BLUE, alpha=0.12, linewidth=0)
    ax.plot(h["date"], total, color=ps.NAVY, lw=1.8, label="adjusted close: price + reinvested payouts")
    ax.plot(h["date"], price, color=ps.ACCENT, lw=1.4, label="raw close: price only")
    ax.text(h["date"].iloc[-1], total.iloc[-1], f"  {total.iloc[-1]:.0f}", va="center", color=ps.NAVY, fontweight="bold")
    ax.text(h["date"].iloc[-1], price.iloc[-1], f"  {price.iloc[-1]:.0f}", va="center", color=ps.ACCENT, fontweight="bold")
    ax.set_ylabel("value of 100 invested in 2007")
    ax.legend(loc="upper left")
    ax.margins(x=0.02)
    ps.finish(fig, "Why the research uses adjusted prices",
              "HYG, a high-yield bond fund: the raw price ignores the monthly payouts that make up most of its return",
              "Each ex-dividend day the raw price drops by the payout, which looks like a loss. Source: Yahoo Finance.",
              ps.FIGURES / "dividends_hyg.png")


# ---------------------------------------------------------------------------
# Features: win rate by bucket, with noise (design period)
# ---------------------------------------------------------------------------

def bucket_stats(design, column, labels):
    """Win rate and noise per bucket; `labels` names the 5 quintiles (or None for categories)."""
    groups = pd.qcut(design[column], 5, labels=labels) if labels else design[column]
    g = design.groupby(groups, observed=True)["outcome"]
    p, n = g.mean(), g.count()
    return pd.DataFrame({"win": p * 100, "noise": ps.noise(p, n), "n": n})


def features_panels():
    d = pd.read_csv(DATA / "dataset.csv", parse_dates=["date"])
    design = d[d["period"] == "design"]
    overall = design["outcome"].mean() * 100
    q = ["lowest", "2", "3", "4", "highest"]
    panels = [
        ("Market nervousness (SPY volatility vs normal)", bucket_stats(design, "mkt_vol_ratio", q), "steady rise"),
        ("3-month return before the signal", bucket_stats(design, "ret_63", q), "upside-down U"),
        ("Straightness of the prior trend", bucket_stats(design, "efficiency_60", q), "straight trends worse"),
        ("Asset class", bucket_stats(design, "asset_class", None)
             .sort_values("win", ascending=False), "mostly market drift"),
    ]
    fig, axes = ps.figure(10, 7.2, nrows=2, ncols=2, sharey=True)
    for ax, (title, t, verdict) in zip(axes.flat, panels):
        x = np.arange(len(t))
        ax.axhline(overall, color=ps.REF, lw=1, ls="--", label=f"all breakouts ({overall:.1f}%)")
        ax.axhline(CHANCE, color=ps.REF, lw=1, ls=":", label=f"coin flip ({CHANCE:.1f}%)")
        ax.errorbar(x, t["win"], yerr=t["noise"], fmt="o", color=ps.NAVY, ecolor=ps.BLUE,
                    elinewidth=1.4, capsize=4, markersize=7, zorder=3)
        ax.plot(x, t["win"], color=ps.NAVY, lw=0.8, alpha=0.4, zorder=2)
        labels = [str(i).replace("stocks + real estate", "stocks +\nreal estate") for i in t.index]
        ax.set_xticks(x, labels)
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.text(0.99, 0.04, verdict, transform=ax.transAxes, ha="right", fontsize=9, color=ps.ACCENT, style="italic")
        ax.set_ylim(33, 60)
        ax.grid(axis="x", visible=False)
    axes[0, 0].set_ylabel("win rate %")
    axes[1, 0].set_ylabel("win rate %")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", bbox_to_anchor=(0.985, 0.935), ncols=2, fontsize=9)
    ps.finish(fig, "Which breakouts followed through? Design period, 2010-2017",
              "Win rate per fifth of each feature (about 300 signals each); whiskers = ± noise",
              "Numeric features split into five equal-sized buckets, lowest to highest. 1,513 signals.",
              ps.FIGURES / "features_panels.png")


def feature_correlations():
    """Correlation table of the numeric features, as squares, names along the top."""
    from matplotlib.patches import Rectangle
    d = pd.read_csv(DATA / "dataset.csv")
    design = d[d["period"] == "design"]
    cols = ["ret_63", "ma_slope_50", "rel_strength", "dist_ma50", "dist_ma200", "ret_252",
            "efficiency_60", "atr_pct", "channel_width", "rvol_20_60", "vol_ratio", "mkt_vol_ratio"]
    c = design[cols].corr()
    n = len(cols)

    fig, ax = ps.figure(9.6, 8.6)
    lower = c.where(np.tril(np.ones((n, n), dtype=bool), k=-1))      # each pair once, below the diagonal
    im = ax.imshow(lower, cmap="RdBu_r", vmin=-1, vmax=1)
    for i in range(n):
        for j in range(n):
            if i > j:                                                # a pair: its correlation
                v = c.iloc[i, j]
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8.5,
                        color="white" if abs(v) > 0.6 else ps.INK, fontweight="bold" if abs(v) >= 0.9 else "normal")
            elif i == j:                                             # a feature with itself
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="#D9D9D9", edgecolor="white", lw=1.5))
                ax.text(j, i, "1", ha="center", va="center", fontsize=8.5, color=ps.MUTED)
            else:                                                    # the mirror half: same numbers
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="#F4F4F4", edgecolor="white", lw=1.5))
                ax.text(j, i, "·", ha="center", va="center", fontsize=10, color="#BBBBBB")
    for k in range(n + 1):                                           # white lines between the squares
        ax.axhline(k - 0.5, color="white", lw=1.5)
        ax.axvline(k - 0.5, color="white", lw=1.5)

    ax.xaxis.tick_top()
    ax.set_xticks(range(n), cols, rotation=45, ha="left", rotation_mode="anchor")
    ax.set_yticks(range(n), cols)
    ax.grid(False)
    ax.tick_params(length=0)
    for side in ("left", "bottom", "top", "right"):
        ax.spines[side].set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.6, pad=0.02)
    cb.outline.set_visible(False)
    cb.set_label("correlation", color=ps.MUTED)
    ps.finish(fig, "The trend features largely measure the same thing",
              "Correlation between numeric features, design period. Each pair appears once, below the diagonal",
              "Grey diagonal: a feature with itself (always 1). Dotted squares: the mirror half, same numbers as below. "
              "Bold: near-copies (0.9 or more).",
              ps.FIGURES / "feature_correlations.png")


# ---------------------------------------------------------------------------
# Models: overfitting, and the walk-forward by year
# ---------------------------------------------------------------------------

def model_overfitting():
    s = pd.read_csv(DATA / "model_scores.csv", index_col=0).drop(index="baseline (always loss)")
    s = s.sort_values("val AUC")
    fig, ax = ps.figure(10, 4.6)
    y = np.arange(len(s))
    ax.axvspan(0.45, 0.55, color="#F3F3F3", zorder=0)
    ax.axvline(0.50, color=ps.REF, lw=1, ls=":")
    ax.axvline(0.55, color=ps.ACCENT, lw=1, ls="--")
    ax.hlines(y, s["val AUC"], s["train AUC"], color=ps.REF, lw=2, zorder=1)
    ax.scatter(s["train AUC"], y, s=70, color="white", edgecolor=ps.NAVY, linewidth=1.8, zorder=3, label="training data")
    colours = [ps.ACCENT if m.startswith("SVM") else ps.NAVY for m in s.index]
    ax.scatter(s["val AUC"], y, s=80, color=colours, zorder=3, label="validation 2018-2021")
    for yi, (m, row) in zip(y, s.iterrows()):
        ax.text(row["val AUC"] - 0.006, yi, f"{row['val AUC']:.3f}", ha="right", va="center", fontsize=9, color=ps.INK)
        ax.text(row["train AUC"] + 0.006, yi, f"{row['train AUC']:.3f}", ha="left", va="center", fontsize=9, color=ps.MUTED)
    ax.set_yticks(y, s.index)
    ax.set_xlim(0.45, 0.86)
    ax.set_xlabel("AUC (0.50 = coin flip)")
    ax.text(0.551, len(s) - 0.45, "bar 0.55", color=ps.ACCENT, fontsize=9)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right")
    ps.finish(fig, "Every model learned patterns that did not carry over",
              "AUC on the data each model trained on vs on unseen validation years",
              "Five models, settings fixed in advance. Shaded band: within 0.05 of a coin flip.",
              ps.FIGURES / "model_overfitting.png")


def walk_forward_heatmap():
    wf = pd.read_csv(DATA / "walk_forward.csv", index_col=0)
    years = [c for c in wf.columns if c.isdigit()]
    m = wf[years].astype(float)
    m = m.loc[wf["mean"].astype(float).sort_values(ascending=False).index]
    fig, ax = ps.figure(10, 4.2)
    norm = mcolors.TwoSlopeNorm(vmin=0.40, vcenter=0.50, vmax=0.66)
    im = ax.imshow(m.values, cmap="RdBu", norm=norm, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.iloc[i, j]
            ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=9,
                    color="white" if abs(v - 0.5) > 0.08 else ps.INK)
        ax.text(m.shape[1] - 0.35, i, f"mean {wf.loc[m.index[i], 'mean']:.3f}", va="center", fontsize=9,
                color=ps.ACCENT if m.index[i].startswith("SVM") else ps.MUTED,
                fontweight="bold" if m.index[i].startswith("SVM") else "normal")
    ax.axvline(3.5, color="white", lw=4)
    ax.text(1.5, -0.75, "seen during feature design", ha="center", fontsize=9, color=ps.MUTED)
    ax.text(5.5, -0.75, "clean years", ha="center", fontsize=9, color=ps.INK, fontweight="bold")
    ax.set_xticks(range(len(years)), years)
    ax.set_yticks(range(len(m)), m.index)
    ax.set_xlim(-0.5, m.shape[1] + 1.2)
    ax.grid(False)
    ax.tick_params(length=0)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ps.finish(fig, "Year by year, only the SVM stayed above a coin flip",
              "Walk-forward AUC: trained on all earlier years, tested on the next. Blue above 0.50, red below",
              "90-day purge before each test year. One year of ~200 signals carries about ±0.04 of noise.",
              ps.FIGURES / "walk_forward_heatmap.png")


# ---------------------------------------------------------------------------
# README section 7 and system.md: the full Turtle system
# ---------------------------------------------------------------------------

def system_result():
    m = pd.read_csv(DATA / "system_metrics.csv", index_col=0)
    daily = pd.read_csv(DATA / "system_daily.csv", index_col=0, parse_dates=True)
    fig, (ax1, ax2) = ps.figure(12, 4.9, ncols=2, gridspec_kw={"width_ratios": [1, 1.25]})

    # Left: Sharpe and its 95% interval, per cost level and for buy-and-hold
    m = m.iloc[::-1]
    y = np.arange(len(m))
    colours = [ps.ACCENT if name == "system, 10 bps" else ps.NAVY if name.startswith("system") else ps.GREEN
               for name in m.index]
    ax1.axvline(0, color=ps.REF, lw=1, ls=":")
    ax1.hlines(y, m["95% low"], m["95% high"], color=colours, lw=2.2, alpha=0.45)
    ax1.scatter(m["Sharpe"], y, s=70, color=colours, zorder=3)
    for yi, (name, row) in zip(y, m.iterrows()):
        ax1.text(row["95% high"] + 0.06, yi, f"{row['Sharpe']:+.2f}", va="center", fontsize=9, color=ps.INK)
    labels = [n.replace("system, ", "system, costs ").replace("buy & hold, ", "buy & hold ") for n in m.index]
    ax1.set_yticks(y, labels)
    ax1.set_xlim(-1.9, 2.1)
    ax1.set_xlabel("Sharpe ratio, dot = measured, bar = 95% interval")
    ax1.grid(axis="y", visible=False)
    ax1.tick_params(axis="y", length=0)
    ax1.set_title("Risk-adjusted return, 2022 to mid-2026", loc="left")

    # Right: the paths, with the system scaled to buy-and-hold's volatility so the curves are comparable
    bh = daily["buy & hold, 18 ETFs"]
    for name, colour, lw in [("buy & hold, SPY", ps.GREEN, 1.3), ("buy & hold, 18 ETFs", ps.GREEN, 2.0),
                             ("system, 0 bps", ps.NAVY, 1.5), ("system, 10 bps", ps.ACCENT, 2.0)]:
        series = daily[name]
        scale = bh.std() / series.std() if name.startswith("system") else 1
        label = f"{name} (size ÷ {1 / scale:.0f})" if name.startswith("system") else name
        ls = "--" if name == "buy & hold, SPY" else "-"
        ax2.plot(series.cumsum() * scale / 1e6 * 100, color=colour, lw=lw, ls=ls, label=label)
    ax2.axhline(0, color=ps.REF, lw=1, ls=":")
    ax2.set_ylabel("cumulative P&L, % of capital")
    ax2.legend(loc="upper left")
    ax2.set_title("Cumulative P&L at equal risk", loc="left")
    ax2.xaxis.set_major_locator(mdates.YearLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    ps.finish(fig, "The full Turtle system did not beat simply holding the same 18 ETFs",
              "Textbook System 1, long and short, rules fixed before the run. No compounding.",
              "Costs per fill as a share of traded value; 10 bps is the pre-registered headline. "
              "Interval: block bootstrap, 20-day blocks, 10,000 resamples.\n"
              "Right: the system's size divided so its volatility matches buy & hold of the 18 ETFs; scaling does not change a Sharpe ratio.",
              ps.FIGURES / "system.png")


if __name__ == "__main__":
    print("Writing figures:")
    split_timeline()
    overnight_gap()
    dividends_hyg()
    features_panels()
    feature_correlations()
    model_overfitting()
    walk_forward_heatmap()
    system_result()
