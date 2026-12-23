from struct import unpack
from xml.etree import ElementTree

import numpy as np
import pandas as pd
import pytest

from src import plots


@pytest.fixture(scope="module")
def panels():
    return [fig.axes for _, fig in plots.figures()]


def test_theoretical_paths_and_peaks(panels):
    table = pd.read_csv(plots.OUT / "theoretical_results.csv")
    curves, rates = panels[0][0], panels[1][0]
    assert len(rates.collections) == len(rates.lines) == 5
    for i, row in enumerate(table.itertuples()):
        line = curves.lines[i]
        assert line.get_color() == rates.lines[i].get_color()
        assert line.get_xdata()[[0, -1]].tolist() == [0, 120]
        a = line.get_ydata()
        assert a[0] == 100
        np.testing.assert_allclose(rates.lines[i].get_ydata(),
                                   (row.p + row.q*a/100000) * (100000-a))
        np.testing.assert_allclose(rates.collections[i].get_offsets()[0],
                                   [row.peak_time, row.peak_rate], atol=1e-6)


def test_holdouts_and_trajectories(panels):
    fit, bars = panels[2][0], panels[3][0]
    saved = pd.read_csv(plots.OUT / "fitted_curves.csv")
    expected = saved.query("N == 69.93 and treatment == 'proxy'")
    assert fit.lines[0].get_xdata()[0] == 42
    assert [len(c.get_offsets()) for c in fit.collections] == [3, 5, 2]
    np.testing.assert_allclose(fit.collections[-1].get_offsets(), [[48, 54.84], [54, 58.61]])
    assert bars.get_ylim()[0] == 0
    np.testing.assert_allclose(bars.containers[0].datavalues, [54.84, 58.61])
    for i, model in enumerate(["bass", "logistic", "external_only"], 1):
        y = expected[expected.model == model].sort_values("months").predicted.to_numpy()
        assert len(y) == 55
        np.testing.assert_allclose(fit.lines[i].get_ydata(), y)
        np.testing.assert_allclose(bars.containers[i].datavalues, y[[48, 54]])


def test_errors_and_row_minima(panels):
    table = pd.read_csv(plots.OUT / "model_comparison.csv")
    central = table.query("N == 69.93 and treatment == 'proxy'").sort_values("test_mae")
    for ax, metric in zip(panels[4], ["test_mae", "test_mape"]):
        np.testing.assert_allclose(ax.containers[0].datavalues, central[metric])
    heat = panels[5][0]
    values = table.test_mae.to_numpy().reshape(3, 6).T
    np.testing.assert_allclose(heat.collections[0].get_array(), values)
    assert [int(p.get_x()) for p in heat.patches] == values.argmin(axis=1).tolist()


def test_exports(tmp_path):
    plots.generate(tmp_path)
    assert len(list(tmp_path.iterdir())) == 19
    for png in tmp_path.glob("*.png"):
        data = png.read_bytes()
        overview = png.name == "overview.png"
        assert unpack(">II", data[16:24]) == (3000, 2700 if overview else 1800)
        start = data.index(b"pHYs") + 4
        assert unpack(">IIB", data[start:start+9]) == (11811, 11811, 1)
        if not overview:
            svg = ElementTree.parse(png.with_suffix(".svg"))
            assert svg.findall(".//{*}text") and not svg.findall(".//{*}image")
            pdf = png.with_suffix(".pdf").read_bytes()
            assert pdf.startswith(b"%PDF") and b"/Subtype /Image" not in pdf
