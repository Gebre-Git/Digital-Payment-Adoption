import numpy as np
import pytest
from scipy.integrate import solve_ivp

from src.models import (
    adoption_rate, bass, external_only, logistic, peak_adopters, peak_rate,
    peak_time, time_to_fraction,
)

N, A0 = 100_000, 100
RATES = [(0.01, 0.09), (0.02, 0.09), (0.01, 0.18), (0.01, 0), (0, 0.09)]


@pytest.mark.parametrize("p,q", RATES)
def test_growth_and_targets(p, q):
    args = N, A0, p, q
    a = bass(np.linspace(0, 500, 1001), *args)
    assert a[0] == A0
    assert np.all((A0 <= a) & (a <= N))
    assert np.all(np.diff(a) >= 0)
    assert a[-1] == pytest.approx(N, rel=0.007)
    assert bass(1e308, *args) == N
    f = np.array([0.1, 0.5, 0.9, 0.999])
    np.testing.assert_allclose(bass(time_to_fraction(f, *args), *args), N * f)
    assert time_to_fraction(0, *args) == 0
    assert np.isinf(time_to_fraction(1, *args))


def test_reduced_models():
    t = np.arange(101)
    np.testing.assert_allclose(logistic(t, N, A0, 0.09),
                               N / (1 + (N / A0 - 1) * np.exp(-0.09 * t)))
    np.testing.assert_allclose(external_only(t, N, A0, 0.01),
                               N - (N - A0) * np.exp(-0.01 * t))
    assert bass(1, N, 0, 0.01, 0.09) > 0
    assert external_only(1e-20, N, 0, 1) == pytest.approx(1e-15, abs=1e-28)


@pytest.mark.parametrize("a,p,q", [(0, 0, 1), (N, 1, 1), (A0, 0, 0)])
def test_constant(a, p, q):
    args = N, a, p, q
    np.testing.assert_array_equal(bass([0, 1, 100], *args), [a] * 3)
    assert peak_time(*args) == peak_rate(*args) == 0
    assert peak_adopters(*args) == a
    assert time_to_fraction(1, *args) == (0 if a == N else np.inf)


@pytest.mark.parametrize("a,p,q", [(A0, 1, 0), (0, 1, 1), (80000, 0, 1)])
def test_initial_maximum(a, p, q):
    args = N, a, p, q
    assert peak_time(*args) == 0
    assert peak_adopters(*args) == a
    assert peak_rate(*args) == adoption_rate(a, N, p, q)


@pytest.mark.parametrize("p,q", [(0, 0.09), (0.01, 0.09)])
def test_interior_peak(p, q):
    args = N, A0, p, q
    t = np.log(q * (1 - A0 / N) / (p + q * A0 / N)) / (p + q)
    assert peak_time(*args) == pytest.approx(t)
    assert peak_adopters(*args) == pytest.approx(bass(t, *args))
    assert peak_rate(*args) == pytest.approx(N * (p + q)**2 / (4 * q))
    assert np.all(adoption_rate(bass([t - 1, t + 1], *args), N, p, q) < peak_rate(*args))


def test_boundaries():
    assert time_to_fraction(0.1, 10, 1, 0, 0) == 0
    np.testing.assert_array_equal(time_to_fraction([0, 0.5, 0.6, 1], 2, 1, 0, 0),
                                  [0, 0, np.inf, np.inf])
    with np.errstate(all="raise"):
        assert bass(1e308, N, 0, 1e308, 1e308) == N
        assert logistic(1e6, N, 1e-300, 1) == N


@pytest.mark.parametrize("args", [(-1, N, A0, 1, 1), (0, 0, 0, 0, 0),
                                  (0, N, N+1, 0, 0), (0, N, -1, 1, 1),
                                  (0, N, A0, -1, 1), (0, N, A0, 1, -1),
                                  (np.inf, N, A0, 0, 1), (0, N, np.nan, 0, 0)])
def test_invalid(args):
    with pytest.raises(ValueError):
        bass(*args)


def test_invalid_state_and_fraction():
    with pytest.raises(ValueError):
        adoption_rate([1, N + 1], N, 1, 1)
    with pytest.raises(ValueError):
        time_to_fraction(1.01, N, A0, 1, 1)


@pytest.mark.parametrize("p,q", RATES)
def test_numerical_agreement(p, q):
    t = np.linspace(0, 150, 301)
    sol = solve_ivp(lambda _, a: (p + q * a / N) * (N - a), (0, 150), [A0],
                    t_eval=t, method="DOP853", rtol=1e-12, atol=1e-12)
    assert sol.success
    args = N, A0, p, q
    error = np.max(np.abs(sol.y[0] - bass(t, *args)))
    assert error < 1e-6

    t = t[1:]
    rate = adoption_rate(bass(t, *args), N, p, q)
    errors = []
    for h in (0.1, 0.05, 0.025, 0.0125):
        derivative = (bass(t + h, *args) - bass(t - h, *args)) / (2 * h)
        errors.append(float(np.max(np.abs(derivative - rate))))
    print(f"{p=} {q=} max_ivp={error:.5g} max_derivative={errors}")
    np.testing.assert_allclose(np.array(errors[:-1]) / errors[1:], 4, rtol=0.01)
