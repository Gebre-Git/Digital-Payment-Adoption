"""Additional validation figures, separate from the original six panels."""

import matplotlib as mpl
import numpy as np
import pandas as pd

from . import plots, validation

MODELS = {**plots.MODELS, "linear": ("Linear", plots.PURPLE)}
SUBTITLE = "Telebirr  ·  69.93 million ceiling for diffusion models  ·  Linear extrapolation has no ceiling"


def comparison(metrics):
    fig = plots.page("Forecast errors across validation designs", SUBTITLE)
    table = metrics.pivot(index="model", columns="protocol", values="test_mae")
    labels, colors = zip(*MODELS.values())
    panels = [("holdout", "Frozen 2025", "2 targets"),
              ("expanding", "Expanding window", "5 targets"),
              ("expanding_reported", "Reported totals only", "4 of 5 targets")]
    for i, (key, title, count) in enumerate(panels):
        ax = fig.add_axes([.165 + .28*i, .235, .235, .44])
        bars = ax.barh(range(4), table.loc[list(MODELS), key], height=.53, color=colors)
        ax.invert_yaxis()
        ax.set_yticks(range(4), labels if i == 0 else [""]*4)
        ax.set_xlim(0, table.max().max()*1.43)
        ax.bar_label(bars, fmt="%.4f", padding=4, fontsize=10)
        ax.set_title(f"{title}\n{count}", size=11, weight="bold", pad=10)
        ax.grid(axis="x")
    fig.text(.56, .132, "Mean absolute error (millions of registrations)", ha="center")
    fig.text(.055, .046, "The last panel omits the December 2024 lower bound from scoring only.",
             size=10.5, color=plots.MUTED)
    return fig


def by_date(predictions):
    fig = plots.page("Six-month forecast errors by date", SUBTITLE)
    ax = fig.add_axes([.115, .2, .84, .5])
    rolling = predictions.loc[predictions.protocol == "expanding"].copy()
    rolling["error"] = rolling.predicted - rolling.actual
    errors = rolling.pivot(index="period", columns="model", values="error")
    x = np.arange(len(errors))
    for i, (key, (label, color)) in enumerate(MODELS.items()):
        ax.bar(x + (i-1.5)*.19, errors[key], .17, color=color, label=label)
    ax.axhline(0, lw=1, color=plots.NAVY)
    ax.grid(axis="y")
    lower = set(rolling.loc[rolling.qualifier == "gt", "period"])
    ax.set_xticks(x, [pd.Timestamp(d).strftime("%b %Y") + ("*" if d in lower else "")
                      for d in errors.index])
    ax.set(ylabel="Forecast minus proxy (millions)", xlabel="Target reporting period")
    plots.legend(fig, ax, 4)
    fig.text(.055, .04, "* December 2024 is a lower bound. Positive bars indicate forecasts above the published value.",
             color=plots.MUTED, size=10)
    return fig


def generate(directory=plots.OUT / "figures"):
    metrics = validation.central(pd.read_csv(plots.OUT / "validation_metrics.csv"))
    predictions = validation.central(pd.read_csv(plots.OUT / "validation_predictions.csv"))
    with mpl.rc_context(plots.STYLE):
        plots.save(comparison(metrics), directory, "07_validation_comparison")
        plots.save(by_date(predictions), directory, "08_expanding_errors")


if __name__ == "__main__":
    generate()
