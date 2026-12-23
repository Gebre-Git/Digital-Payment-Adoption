"""Compare frozen and expanding forecasts using published proxy counts."""

import numpy as np
import pandas as pd

from . import regression as reg
from .models import bass


def linear(history, month):
    """Continue the last observed monthly slope without a ceiling."""
    t0, t1 = history.months.iloc[-2:]
    y0, y1 = history.millions.iloc[-2:]
    if not t0 < t1 < month:
        raise ValueError("Expected two increasing months before the target")
    return y1 + (month - t1) * (y1 - y0) / (t1 - t0)


def forecasts(history, month):
    yield "linear", np.nan, linear(history, month)
    for ceiling in reg.CEILINGS:
        for model in reg.STARTS:
            fit = reg.fit_history(history, model, ceiling, "proxy")
            value = bass(month, ceiling, reg.A0, fit["p"], fit["q"])
            yield model, ceiling, float(value)


def evaluate(data):
    series = data.loc[data.split != "context"]
    expected = pd.date_range("2021-06-30", periods=10, freq="6ME")
    if (series.period.tolist() != expected.strftime("%Y-%m-%d").tolist()
            or series.months.tolist() != list(range(0, 60, 6))
            or series.split.tolist() != ["train"] * 8 + ["test"] * 2):
        raise ValueError("Expected the ten ordered half-year periods through 2025")

    records = []
    for protocol, start in [("holdout", 8), ("expanding", 5)]:
        for i in range(start, len(series)):
            history = series.iloc[:8 if protocol == "holdout" else i]
            target = series.iloc[i]
            for model, ceiling, prediction in forecasts(history, target.months):
                records.append(dict(protocol=protocol, model=model, N=ceiling,
                                    n_train=len(history), cutoff=history.period.iloc[-1],
                                    period=target.period, qualifier=target.qualifier,
                                    actual=target.millions, predicted=prediction))
    predictions = pd.DataFrame(records)
    summary = []
    for key, group in predictions.groupby(["protocol", "model", "N"], dropna=False):
        metrics, absolute, percentage = reg.score(group.actual, group.predicted)
        predictions.loc[group.index, "absolute_error"] = absolute
        predictions.loc[group.index, "percentage_error"] = percentage
        summary.append(dict(protocol=key[0], model=key[1], N=key[2], n=len(group), **metrics))
        if key[0] == "expanding":
            reported = group.loc[group.qualifier == "reported"]
            scores, _, _ = reg.score(reported.actual, reported.predicted)
            summary.append(dict(protocol="expanding_reported", model=key[1], N=key[2],
                                n=len(reported), **scores))
    return predictions, pd.DataFrame(summary)


def central(frame):
    return frame.loc[(frame.N == reg.CENTRAL) | (frame.model == "linear")]


def export(directory=reg.ROOT / "outputs"):
    directory.mkdir(exist_ok=True, parents=True)
    predictions, metrics = evaluate(pd.read_csv(reg.RAW))
    predictions.to_csv(directory / "validation_predictions.csv", index=False, float_format="%.12g")
    metrics.to_csv(directory / "validation_metrics.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    export()
