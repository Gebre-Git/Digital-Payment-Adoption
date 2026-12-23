"""Fixed-ceiling Telebirr regressions. Counts in millions, time in months."""

from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from .models import bass, peak_rate, peak_time, time_to_fraction

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/telebirr.csv"
A0 = 6.58
CENTRAL = 69.93
CEILINGS = (62.16, CENTRAL, 77.70)
TREATMENTS = ("proxy", "lower_bound")
STARTS = {
    "bass": [(0.001, 0.1), (0.01, 0.05), (0.05, 0.001), (0.03, 0.15)],
    "logistic": [(0.005,), (0.05,), (0.15,)],
    "external_only": [(0.001,), (0.02,), (0.1,)],
}


def coefficients(model, x):
    if model == "logistic":
        return 0.0, x[0]
    if model == "external_only":
        return x[0], 0.0
    return tuple(x)


def residuals(predicted, observed, lower, treatment):
    error = np.subtract(predicted, observed)
    if treatment == "lower_bound":
        return np.where(lower, np.minimum(error, 0), error)
    if treatment != "proxy":
        raise ValueError("Unknown treatment")
    return error


def fit(train, model, N, treatment):
    """Fit seven post-initial observations. The initial threshold is fixed."""
    if not train.split.eq("train").all() or train.months.tolist() != list(range(0, 43, 6)):
        raise ValueError("Expected only the eight training periods")
    return fit_history(train, model, N, treatment)


def fit_history(train, model, N, treatment):
    """Fit a supplied chronological prefix, excluding the fixed initial state."""
    t = train.months.to_numpy()[1:]
    y = train.millions.to_numpy()[1:]
    lower = train.qualifier.eq("gt").to_numpy()[1:]

    def predict(x):
        return np.asarray(bass(t, N, A0, *coefficients(model, x)), dtype=float)

    def objective(x):
        return residuals(predict(x), y, lower, treatment)

    runs = [least_squares(objective, start, bounds=(0, np.inf), jac="3-point",
                          ftol=1e-12, xtol=1e-12, gtol=1e-12)
            for start in STARTS[model]]
    valid = [r for r in runs if r.success and np.isfinite(r.cost) and np.isfinite(r.x).all()]
    if not valid:
        raise RuntimeError(f"No converged fit for {model}, {N}, {treatment}")
    best = min(valid, key=lambda r: r.cost)
    p, q = coefficients(model, best.x)
    args = N, A0, p, q
    errors = predict(best.x) - y
    t50, t90 = time_to_fraction([0.5, 0.9], *args)
    return dict(model=model, N=N, treatment=treatment, p=p, q=q,
                train_mae=np.abs(errors).mean(), train_rmse=np.sqrt(np.mean(errors**2)),
                train_r2=1 - errors @ errors / np.sum((y - y.mean())**2),
                objective_sse=2 * best.cost, peak_time=float(peak_time(*args)),
                peak_rate=float(peak_rate(*args)), time_50_percent=float(t50),
                time_90_percent=float(t90), converged=best.success, status=best.status,
                converged_starts=len(valid), starts=len(runs),
                p_boundary=model != "logistic" and p <= 1e-8,
                q_boundary=model != "external_only" and q <= 1e-8)


def fit_grid(data):
    train = data.loc[data.split == "train"]
    return [fit(train, *case) for case in product(STARTS, CEILINGS, TREATMENTS)]


def score(actual, predicted):
    absolute = np.abs(np.subtract(predicted, actual))
    percentage = 100 * absolute / actual
    metrics = dict(test_mae=absolute.mean(), test_rmse=np.sqrt(np.mean(absolute**2)),
                   test_mape=percentage.mean())
    return metrics, absolute, percentage


def evaluate(data):
    fits = fit_grid(data)
    test = data.loc[data.split == "test"]
    if test.period.tolist() != ["2025-06-30", "2025-12-31"] or test.months.tolist() != [48, 54]:
        raise ValueError("Expected the two 2025 holdouts")
    actual = test.millions.to_numpy()
    months = np.arange(55)
    predictions, curves = [], []
    for row in fits:
        key = {k: row[k] for k in ("model", "N", "treatment")}
        values = np.asarray(bass(months, row["N"], A0, row["p"], row["q"]), dtype=float)
        predicted = values[test.months.to_numpy()]
        metrics, absolute, percentage = score(actual, predicted)
        row.update(metrics)
        predictions.append(pd.DataFrame(dict(**key, period=test.period, months=test.months,
                                             actual=actual, predicted=predicted,
                                             absolute_error=absolute, percentage_error=percentage)))
        curves.append(pd.DataFrame(dict(**key, months=months, predicted=values)))
    return pd.DataFrame(fits), pd.concat(predictions, ignore_index=True), pd.concat(curves, ignore_index=True)


def export(directory):
    tables = evaluate(pd.read_csv(RAW))
    directory.mkdir(parents=True, exist_ok=True)
    for name, table in zip(("model_comparison", "test_predictions", "fitted_curves"), tables):
        table.to_csv(directory / f"{name}.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    export(ROOT / "outputs")
