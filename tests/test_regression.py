from itertools import product

import numpy as np
import pandas as pd
import pytest

from src import regression as reg
from src.models import bass


@pytest.fixture
def data():
    return pd.read_csv(reg.RAW)


def test_frozen_fits(data):
    comparison, predictions, curves = reg.evaluate(data)
    data.loc[data.split == "context", "millions"] = -1000
    for original, changed in zip((comparison, predictions, curves), reg.evaluate(data)):
        pd.testing.assert_frame_equal(original, changed, check_exact=True)

    data.loc[data.split == "test", "millions"] = [10, 20]
    changed, new_predictions, new_curves = reg.evaluate(data)
    columns = [c for c in comparison if not c.startswith("test_")]
    pd.testing.assert_frame_equal(comparison[columns], changed[columns], check_exact=True)
    pd.testing.assert_frame_equal(curves, new_curves, check_exact=True)
    np.testing.assert_array_equal(predictions.predicted, new_predictions.predicted)
    assert (comparison.test_mae != changed.test_mae).all()
    with pytest.raises(ValueError):
        reg.fit(data, "bass", reg.CENTRAL, "proxy")


@pytest.mark.parametrize("model,p,q", [
    ("bass", 0.012, 0.043), ("logistic", 0, 0.08), ("external_only", 0.025, 0)
])
def test_recovery(data, model, p, q):
    train = data[data.split == "train"].copy()
    train["millions"] = bass(train.months.to_numpy(), 70, reg.A0, p, q).astype(float)
    fit = reg.fit(train, model, 70, "proxy")
    np.testing.assert_allclose([fit["p"], fit["q"]], [p, q], atol=1e-9)


def test_one_sided_errors():
    args = [12, 8, 12, 8], [10]*4, [True, True, False, False]
    np.testing.assert_array_equal(reg.residuals(*args, "proxy"), [2, -2, 2, -2])
    np.testing.assert_array_equal(reg.residuals(*args, "lower_bound"), [0, -2, 2, -2])


def test_test_metrics():
    metrics, absolute, percentage = reg.score([10, 20], [7, 24])
    np.testing.assert_array_equal(absolute, [3, 4])
    np.testing.assert_array_equal(percentage, [30, 20])
    assert metrics == pytest.approx(dict(test_mae=3.5, test_rmse=np.sqrt(12.5), test_mape=25))


def test_exports_and_objectives(tmp_path, data):
    before = reg.RAW.read_bytes()
    reg.export(tmp_path)
    assert reg.RAW.read_bytes() == before
    fits = pd.read_csv(tmp_path / "model_comparison.csv")
    predictions = pd.read_csv(tmp_path / "test_predictions.csv")
    curves = pd.read_csv(tmp_path / "fitted_curves.csv")
    keys = ["model", "N", "treatment"]
    expected = set(product(["bass", "logistic", "external_only"], [62.16, 69.93, 77.7],
                           ["proxy", "lower_bound"]))
    assert len(fits) == 18 and set(map(tuple, fits[keys].values)) == expected
    assert fits.converged.all() and (fits.converged_starts == fits.starts).all()
    assert predictions.period.tolist() == ["2025-06-30", "2025-12-31"] * 18
    assert curves.months.tolist() == list(range(55)) * 18
    train = data.iloc[1:8]
    y = train.millions.to_numpy()
    for key, group in curves.groupby(keys):
        row = fits.set_index(keys).loc[key]
        assert group.predicted.iloc[0] == 6.58
        error = group.predicted.to_numpy()[train.months] - y
        assert row.train_mae == pytest.approx(np.abs(error).mean())
        assert row.train_rmse == pytest.approx(np.sqrt(np.mean(error**2)))
        assert row.train_r2 == pytest.approx(1 - (error @ error) / np.sum((y - y.mean())**2))
        if key[2] == "lower_bound":
            error[(train.qualifier == "gt") & (error > 0)] = 0
        assert row.objective_sse == pytest.approx(error @ error)
