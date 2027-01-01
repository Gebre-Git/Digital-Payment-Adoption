import numpy as np
import pandas as pd
import pytest

from src import validation as val


@pytest.fixture(scope="module")
def data():
    return pd.read_csv(val.reg.RAW)


@pytest.fixture(scope="module")
def results(data):
    return val.evaluate(data)


def test_linear(data):
    history = data.iloc[:8]
    assert val.linear(history, 48) == 55.5
    assert val.linear(history, 54) == 59.5
    with pytest.raises(ValueError):
        val.linear(history, 42)


def test_windows(data, results):
    rows, _ = results
    expanding = rows.query("protocol == 'expanding'")
    assert expanding.groupby("n_train").size().to_dict() == dict.fromkeys(range(5, 10), 10)
    for i, group in expanding.groupby("n_train"):
        assert group.cutoff.eq(data.period.iloc[i-1]).all()
        assert group.period.eq(data.period.iloc[i]).all()
    assert rows.query("protocol == 'holdout'").cutoff.eq("2024-12-31").all()
    with pytest.raises(ValueError):
        val.evaluate(data.iloc[::-1])


def test_future_values_do_not_affect_predictions(data, results):
    original, _ = results
    for i in range(5, 11):
        changed = data.copy()
        changed.loc[i:, "millions"] += 1
        new, _ = val.evaluate(changed)
        frozen = original.n_train <= i
        np.testing.assert_array_equal(original.predicted[frozen], new.predicted[frozen])


def test_holdout_matches_original(results):
    rows, _ = results
    original = pd.read_csv(val.reg.ROOT / "outputs/test_predictions.csv")
    keys = ["model", "N", "period"]
    expected = original.query("treatment == 'proxy'").set_index(keys).sort_index()
    actual = rows.query("protocol == 'holdout' and model != 'linear'").set_index(keys).sort_index()
    pd.testing.assert_index_equal(actual.index, expected.index)
    # Allow platform-dependent optimizer rounding up to 0.1 registration (in millions).
    np.testing.assert_allclose(actual.predicted, expected.predicted, atol=1e-7, rtol=0)


def test_summary(results):
    rows, metrics = results
    assert len(rows) == 70 and len(metrics) == 30
    for row in metrics.itertuples():
        group = rows[(rows.model == row.model) & (rows.N.eq(row.N) | rows.N.isna()) &
                     (rows.protocol == row.protocol.split("_")[0])]
        if row.protocol == "expanding_reported":
            group = group[group.qualifier == "reported"]
        err = (group.predicted - group.actual).abs()
        assert len(group) == row.n
        np.testing.assert_allclose([row.test_mae, row.test_rmse, row.test_mape],
                                   [err.mean(), np.sqrt((err**2).mean()), (100*err/group.actual).mean()])
