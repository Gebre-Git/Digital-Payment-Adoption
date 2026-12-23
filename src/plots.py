"""Reproduce the research figures with python -m src.plots."""

from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

from .experiments import A0, N
from .models import adoption_rate, bass, peak_rate, peak_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
NAVY, MUTED, GRID = "#142D47", "#485F74", "#DCE5EC"
BLUE, TEAL, ORANGE, PURPLE, ROSE = "#1466B3", "#007E72", "#CC5900", "#8053AB", "#B43C67"
SCENARIOS = {
    "baseline": ("Baseline", BLUE, "-"),
    "increased_external": ("Higher external", PURPLE, "--"),
    "increased_social": ("Higher social", ROSE, "-."),
    "external_only": ("External only", ORANGE, (0, (5, 2, 1, 2, 1, 2))),
    "social_only": ("Social only", TEAL, ":"),
}
STYLE = {
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": NAVY,
    "axes.labelcolor": NAVY, "axes.edgecolor": GRID, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "axes.labelpad": 8,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.size": 0,
    "ytick.major.size": 0, "xtick.major.pad": 7, "ytick.major.pad": 7,
    "legend.frameon": False, "legend.fontsize": 10, "grid.color": GRID,
    "grid.linewidth": 0.7, "svg.fonttype": "none", "pdf.fonttype": 42,
    "svg.hashsalt": "telebirr", "figure.facecolor": "white",
}


def page(title, subtitle):
    fig = Figure(figsize=(10, 6))
    fig.text(.055, .913, title, size=20, weight="bold")
    fig.text(.055, .853, subtitle, size=11.5, color=MUTED)
    return fig


def legend(fig, ax, columns):
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center",
               bbox_to_anchor=(.52, .824), ncol=columns, columnspacing=1.45)


def save(fig, directory, name):
    directory.mkdir(parents=True, exist_ok=True)
    for ext, metadata in [("png", {}), ("svg", {"Date": None}), ("pdf", {"CreationDate": None})]:
        fig.savefig(directory / f"{name}.{ext}", dpi=300, metadata=metadata)


def theoretical(table, rates=False):
    title = "Instantaneous adoption rates" if rates else "Cumulative adoption over time"
    fig = page(title, f"Illustrative scenarios  ·  {N:,} potential adopters  ·  {A0} initial adopters")
    ax = fig.add_axes([.137, .19, .80, .535])
    t = np.linspace(0, 120, 1201)
    for name, (label, color, style) in SCENARIOS.items():
        row = table.loc[name]
        args = N, A0, row.p, row.q
        a = bass(t, *args)
        y = adoption_rate(a, N, row.p, row.q) if rates else a
        ax.plot(t, y, color=color, ls=style, lw=2.4, label=label)
        if rates:
            ax.scatter(peak_time(*args), peak_rate(*args), color=color, s=70,
                       edgecolor="white", lw=1.4, zorder=5, clip_on=False)
    ax.set(xlim=(0, 120), xticks=np.arange(0, 121, 12), xlabel="Elapsed time (months)")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    if rates:
        ax.set(ylabel="New adopters per month", ylim=(0, table.peak_rate.max() * 1.09))
        ax.grid(axis="y")
        note = "Dots mark analytical maxima. External-only adoption peaks at month 0."
    else:
        ax.set(ylabel="Cumulative adopters", ylim=(0, N * 1.055))
        for f in (.5, .9):
            ax.axhline(N*f, color="#95AABD", ls="--", lw=1, zorder=0)
            ax.text(1.01, N*f, f"{f:.0%}", transform=ax.get_yaxis_transform(),
                    va="center", color=MUTED, size=10)
        t90 = table.loc["external_only", "time_90_percent"]
        note = f"External-only adoption reaches 90% at month {t90:.1f}, beyond the displayed range."
    fig.text(.055, .035, note, color=MUTED, size=10)
    legend(fig, ax, 5)
    return fig


def generate(directory=OUT / "figures"):
    with mpl.rc_context(STYLE):
        table = pd.read_csv(OUT / "theoretical_results.csv", index_col="scenario")
        save(theoretical(table), directory, "01_adoption_curves")
        save(theoretical(table, rates=True), directory, "02_adoption_rates")


if __name__ == "__main__":
    generate()
