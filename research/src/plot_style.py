"""
One visual style for every research figure: colours, fonts, titles and the source note.

Used by report_figures.py and report_breakouts.py:
    import plot_style as ps
    fig, ax = ps.figure()
    ...
    ps.finish(fig, "Title", "Subtitle", "Source: ...", ps.FIGURES / "name.png")
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")            # draw to a file, no window
import matplotlib.pyplot as plt

FIGURES = Path(__file__).resolve().parents[2] / "research" / "results" / "figures"

# Palette: one main colour, one accent for "the thing to look at", greys for reference
NAVY = "#1F3A5F"       # main series
BLUE = "#4F7CAC"       # secondary series
ACCENT = "#C8553D"     # highlight (the chosen model, the bias, the key bucket)
GREEN = "#3A7D5C"      # positive / good
INK = "#222222"        # text
MUTED = "#6B6B6B"      # subtitles, notes, axis labels
GRID = "#E6E6E6"       # grid lines
REF = "#9A9A9A"        # reference lines (coin flip, bars, averages)

CLASS_COLOURS = {"stocks + real estate": NAVY, "bonds": BLUE,
                 "commodities": ACCENT, "currencies": "#D9A441"}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.edgecolor": "#BBBBBB",
    "axes.labelcolor": MUTED,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.frameon": False,
    "legend.fontsize": 9.5,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def figure(width=9.0, height=4.8, **kwargs):
    """A new figure with the house size."""
    return plt.subplots(figsize=(width, height), **kwargs)


def finish(fig, title, subtitle, source, path, top=None):
    """Title, subtitle and source note at fixed distances (in inches), so every figure looks the same."""
    h = fig.get_figheight()
    fig.text(0.012, 1 - 0.16 / h, title, fontsize=14, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.012, 1 - 0.48 / h, subtitle, fontsize=10.5, color=MUTED, ha="left", va="top")
    fig.text(0.012, 0.10 / h, source, fontsize=8, color=MUTED, ha="left", va="bottom")
    top = top if top is not None else 1 - 0.85 / h        # room for title and subtitle
    fig.tight_layout(rect=(0, 0.32 / h, 1, top))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"  wrote {path.relative_to(path.parents[2])}")


def noise(p, n):
    """Standard error of a win rate p (0-1) measured on n trades, in % points."""
    return (p * (1 - p) / n) ** 0.5 * 100
