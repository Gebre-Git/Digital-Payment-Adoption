"""Reproduce the research figures with python -m src.plots."""

from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.image import imsave
from matplotlib.patches import Rectangle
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


MODELS = {"bass": ("Bass", BLUE), "logistic": ("Logistic", TEAL),
          "external_only": ("External only", ORANGE)}
CENTRAL = 69.93
SUBTITLE = f"Telebirr  ·  {CENTRAL:.2f} million ceiling  ·  Published thresholds as proxies"


def central(frame):
    return frame.loc[(frame.N == CENTRAL) & (frame.treatment == "proxy")]


def model_fit(curves, observations):
    fig = page("Telebirr registrations and fitted trajectories", SUBTITLE)
    ax = fig.add_axes([.115, .155, .84, .565])
    obs = observations[observations.split.isin(["train", "test"])]
    cutoff = obs.loc[obs.split == "train", "months"].max()
    end = obs.months.max()
    ax.axvspan(cutoff, end + 1, color="#EDF3FA", zorder=-2)
    ax.axvline(cutoff, color=MUTED, lw=1.1, ls="--")
    ax.text(cutoff + 1, 5, "Forecast", color=MUTED, size=10)
    for (key, (label, color)), ls in zip(MODELS.items(), ["-", "--", "-."]):
        line = curves[curves.model == key].sort_values("months")
        ax.plot(line.months, line.predicted, label=label, color=color, lw=2.5, ls=ls)
    for split, qualifier, marker, label in [
        ("train", "reported", "o", "Training"),
        ("train", "gt", "^", "Lower bound"),
        ("test", "reported", "D", "Test"),
    ]:
        points = obs[(obs.split == split) & (obs.qualifier == qualifier)]
        ax.scatter(points.months, points.millions, marker=marker, s=75, label=label,
                   facecolor="white" if split == "test" else NAVY,
                   edgecolor=NAVY if split == "test" else "white", lw=1.5, zorder=5)
    ax.set_xticks(obs.months, pd.to_datetime(obs.period).dt.strftime("%b\n%Y"))
    ax.set(xlim=(-1, end + 1), ylim=(0, 70), ylabel="Registrations (millions)",
           xlabel="Reporting period end")
    ax.grid(axis="y")
    legend(fig, ax, 6)
    return fig


def validation(predictions):
    fig = page("Reported and forecast registrations", SUBTITLE)
    ax = fig.add_axes([.11, .14, .85, .575])
    values = predictions.pivot(index="period", columns="model", values="predicted")
    values["reported"] = predictions.groupby("period").actual.first()
    x = np.arange(len(values))
    for i, (key, (label, color)) in enumerate({"reported": ("Reported", NAVY), **MODELS}.items()):
        bars = ax.bar(x + (i - 1.5) * .19, values[key], .17, color=color, label=label)
        ax.bar_label(bars, fmt="%.2f", padding=5, size=11)
    ax.set_xticks(x, pd.to_datetime(values.index).strftime("%B %Y"))
    ax.set(ylabel="Registrations (millions)", ylim=(0, values.max().max() * 1.14))
    ax.grid(axis="y")
    legend(fig, ax, 4)
    return fig


def errors(comparison):
    fig = page("Forecast errors by model", SUBTITLE)
    data = comparison.sort_values("test_mae")
    labels, colors = zip(*(MODELS[m] for m in data.model))
    for i, (metric, title, fmt) in enumerate([
        ("test_mae", "Mean absolute error (millions)", "%.3f"),
        ("test_mape", "Mean absolute percentage error (%)", "%.2f%%"),
    ]):
        ax = fig.add_axes([.18 + .42*i, .20, .36, .51])
        bars = ax.barh(range(len(data)), data[metric], color=colors, height=.49)
        ax.set_yticks(range(len(data)), labels if i == 0 else [""] * len(data))
        ax.invert_yaxis()
        ax.set_xlim(0, data[metric].max() * 1.32)
        ax.bar_label(bars, fmt=fmt, padding=6)
        ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=14)
        ax.grid(axis="x")
    fig.text(.055, .055, "Two held-out observations, June and December 2025. Lower values indicate smaller errors.",
             color=MUTED, size=10.5)
    return fig


def sensitivity(comparison):
    fig = page("Forecast sensitivity to the market ceiling",
               "Telebirr  ·  Test MAE in millions  ·  Outlines mark the lowest error in each row")
    table = comparison.pivot(index=["N", "treatment"], columns="model", values="test_mae")
    order = pd.MultiIndex.from_product([sorted(comparison.N.unique()), ["proxy", "lower_bound"]])
    values = table.loc[order, list(MODELS)].to_numpy()
    ax = fig.add_axes([.32, .15, .62, .585])
    blues = mpl.colors.LinearSegmentedColormap.from_list("mae", [
        (0, "#F2F8FF"), (.41, "#91B9DA"), (.52, "#356C99"), (1, "#102F53")
    ])
    mesh = ax.pcolormesh(values, cmap=blues, vmin=0, edgecolors="white", linewidth=2)
    ax.invert_yaxis()
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(3) + .5, [label for label, _ in MODELS.values()], weight="bold")
    ax.set_yticks(np.arange(6) + .5, [
        f"{n:.2f} M   /   {'Proxy' if t == 'proxy' else 'Lower bound'}" for n, t in order])
    ax.spines[:].set_visible(False)
    for (i, j), value in np.ndenumerate(values):
        best = value == values[i].min()
        if best:
            ax.add_patch(Rectangle((j+.025, i+.06), .95, .88, fill=False, ec=TEAL, lw=2))
        ax.text(j+.5, i+.5, f"{value:.3f}", ha="center", va="center", size=13,
                color="white" if mesh.norm(value) > .45 else NAVY,
                weight="bold" if best else "normal")
    fig.text(.055, .055, "Rows pair the ceiling (millions) with the threshold treatment. Lower MAE is better.",
             color=MUTED, size=10.5)
    return fig


def figures():
    table = pd.read_csv(OUT / "theoretical_results.csv", index_col="scenario")
    comparison = pd.read_csv(OUT / "model_comparison.csv")
    observations = pd.read_csv(ROOT / "data/raw/telebirr.csv")
    curves = central(pd.read_csv(OUT / "fitted_curves.csv"))
    predictions = central(pd.read_csv(OUT / "test_predictions.csv"))
    yield "01_adoption_curves", theoretical(table)
    yield "02_adoption_rates", theoretical(table, rates=True)
    yield "03_telebirr_model_fit", model_fit(curves, observations)
    yield "04_forecast_validation", validation(predictions)
    yield "05_prediction_errors", errors(central(comparison))
    yield "06_sensitivity_analysis", sensitivity(comparison)


def generate(directory=OUT / "figures"):
    with mpl.rc_context(STYLE):
        tiles = []
        for name, fig in figures():
            save(fig, directory, name)
            fig.set_dpi(150)
            canvas = FigureCanvasAgg(fig)
            canvas.draw()
            tiles.append(np.asarray(canvas.buffer_rgba()).copy())
        rows = [np.hstack(tiles[i:i+2]) for i in range(0, 6, 2)]
        imsave(directory / "overview.png", np.vstack(rows), dpi=300)


if __name__ == "__main__":
    generate()
