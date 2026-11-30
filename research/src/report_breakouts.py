"""
Results page for the breakout labels: research/results/breakouts.md + breakouts_by_year.png.

Presentation only - reads what 01_count_breakouts.py saved, computes nothing new about the
signals. Design period only.

Run from the repo root, after 01_count_breakouts.py:
    python3 research/src/report_breakouts.py
"""

from pathlib import Path
import pandas as pd
import plot_style as ps

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "research" / "data"
RESULTS = REPO_ROOT / "research" / "results"

# Label settings, for the text only - must match 01_count_breakouts.py
CHANNEL, TARGET_ATR, STOP_ATR, MAX_DAYS = 20, 2.0, 1.5, 60
CHANCE = STOP_ATR / (STOP_ATR + TARGET_ATR) * 100

ASSET_CLASS = {t: "stocks + real estate" for t in ["SPY", "IWM", "EFA", "EEM", "IYR"]}
ASSET_CLASS.update({t: "bonds" for t in ["TLT", "IEF", "LQD", "HYG"]})
ASSET_CLASS.update({t: "currencies" for t in ["UUP", "FXE", "FXY"]})
ASSET_CLASS.update({t: "commodities" for t in ["GLD", "SLV", "USO", "UNG", "DBA", "DBB"]})


def compare_by(signals, baseline, key):
    """Breakout vs every-day win rate for each group of `key` (e.g. "year", "ticker")."""
    s = signals.groupby(key)["outcome"]
    b = baseline.groupby(key)["outcome"]
    p1, n1 = s.mean(), s.count()
    p2, n2 = b.mean(), b.count()

    table = pd.DataFrame({
        "breakouts": n1,
        "breakout win %": p1 * 100,
        "every day win %": p2 * 100,
    })
    table["edge"] = table["breakout win %"] - table["every day win %"]
    # Typical wobble of that edge from luck alone (standard error of a difference of two
    # win rates). An edge smaller than this is indistinguishable from chance.
    table["± noise"] = ((p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2) ** 0.5) * 100
    return table


def md_table(table):
    """A DataFrame as a Markdown table (pandas' .to_markdown() needs an extra package)."""
    t = table.reset_index()
    lines = ["| " + " | ".join(t.columns) + " |",
             "|" + "|".join("---:" if pd.api.types.is_numeric_dtype(t[c]) else "---" for c in t.columns) + "|"]
    for row in t.itertuples(index=False):
        cells = []
        for col, v in zip(t.columns, row):
            if col == "edge":
                cells.append(f"{v:+.1f}")
            elif isinstance(v, float):
                cells.append(f"{v:.1f}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def plot_by_year(by_year, path):
    """Win rate per year: breakout days vs every day, with the coin-flip level."""
    fig, ax = ps.figure(10, 4.8)
    years = by_year.index
    ax.fill_between(years, by_year["breakout win %"], by_year["every day win %"],
                    where=by_year["breakout win %"] >= by_year["every day win %"],
                    color=ps.GREEN, alpha=0.12, interpolate=True, linewidth=0)
    ax.fill_between(years, by_year["breakout win %"], by_year["every day win %"],
                    where=by_year["breakout win %"] < by_year["every day win %"],
                    color=ps.ACCENT, alpha=0.12, interpolate=True, linewidth=0)
    ax.plot(years, by_year["breakout win %"], marker="o", color=ps.NAVY, lw=2, label="breakout days")
    ax.plot(years, by_year["every day win %"], marker="o", color=ps.REF, lw=1.6, label="every day (control)")
    ax.axhline(CHANCE, color=ps.REF, lw=1, ls=":", label=f"coin flip ({CHANCE:.1f}%)")
    ax.set_ylabel("win rate %")
    ax.set_xticks(years)
    ax.legend(loc="lower left", ncols=3)
    ps.finish(fig, "Breakouts barely beat a random entry, year after year",
              "Win rate per year, 18-ETF research universe, design period. Green: breakouts ahead; red: behind",
              "Same label and one-trade-at-a-time rule for both groups. Each year: about 200 breakouts, noise about ±4 points.",
              path)


# ---- Load the design period, add grouping columns ----
def load_design(name):
    df = pd.read_csv(DATA / f"{name}.csv", parse_dates=["date"])
    df = df[df["period"] == "design"]
    return df.assign(year=df["date"].dt.year,
                     asset_class=df["ticker"].map(ASSET_CLASS),
                     universe="all 18 tickers")


signals = load_design("signals")
baseline = load_design("baseline")

overall = compare_by(signals, baseline, "universe")
by_class = compare_by(signals, baseline, "asset_class").sort_values("edge", ascending=False)
by_ticker = compare_by(signals, baseline, "ticker").sort_values("edge", ascending=False)
by_year = compare_by(signals, baseline, "year")
beats = (by_ticker["edge"] > 0).sum()

# ---- Write the page ----
RESULTS.mkdir(parents=True, exist_ok=True)
plot_by_year(by_year, ps.FIGURES / "breakouts_by_year.png")
(RESULTS / "breakouts.md").write_text(f"""# Do 20-day breakouts win more often than a random entry?

**Design period 2010-2017 only.** Validation (2018-2021) and holdout (2022-2026) are not shown. Labels from `research/src/01_count_breakouts.py`, page from `research/src/report_breakouts.py`.

## Answer

Not on average. Breakout days win **{overall['breakout win %'].iloc[0]:.1f}%**, every day wins **{overall['every day win %'].iloc[0]:.1f}%**: an edge of **{overall['edge'].iloc[0]:+.1f} points**, smaller than the **±{overall['± noise'].iloc[0]:.1f}** that luck alone produces. Breakouts beat every day in {beats} of 18 tickers.

{md_table(overall)}

Coin flip (no drift): **{CHANCE:.1f}%**. The gap between coin flip and every day is the markets' upward drift, not the breakout rule.

## By asset class

{md_table(by_class)}

## By ticker

With ~80 breakouts per ticker the noise is about ±6 points, so single rows say little.

{md_table(by_ticker)}

## By year

{md_table(by_year)}

<br>

<p align="center"><img src="figures/breakouts_by_year.png" width="820" alt="Win rate per year: breakouts vs every day"></p>

<br>

## How to read this

- **Win** = the high reaches entry + {TARGET_ATR:g} ATR before the low touches entry - {STOP_ATR:g} ATR, within {MAX_DAYS} trading days. Both on the same day, or neither in time = loss.
- **Entry** = the next day's open after the signal. Prices adjusted for splits and dividends.
- **Breakout** = close >= highest close of the {CHANNEL} days before. Long side only.
- **One trade at a time** per ticker: signals that fire while a trade is open are skipped.
- **Every day** = the same rules with an entry allowed on any day: the control group.
- **Edge** = breakout win % minus every day win %. **± noise** = one standard error of that difference; an edge inside ± noise is indistinguishable from luck.
- **Universe:** 18 ETFs chosen by fixed rules, see `research/docs/UNIVERSE.md`.

## Note on the holdout

On 2026-09-22, before any modelling, one pooled 2010-2026 number was seen once (breakouts 47.0% vs every day 46.4%). Nothing per period or per year from 2018 onwards has been looked at.
""")
print(f"Wrote {RESULTS / 'breakouts.md'} and breakouts_by_year.png")
