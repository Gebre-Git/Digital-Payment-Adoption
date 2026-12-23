"""Bass adoption with scalar parameters and vectorized states, times and targets."""

import numpy as np


def _values(x, upper=np.inf):
    x = np.asarray(x, dtype=np.longdouble)
    if not np.all(np.isfinite(x) & (x >= 0) & (x <= upper)):
        raise ValueError(f"Expected finite values in [0, {upper}]")
    return x


def _parameters(N, A0, p, q):
    if any(np.ndim(x) for x in (N, A0, p, q)):
        raise ValueError("Model parameters must be scalars")
    N, A0, p, q = _values([N, A0, p, q])
    if N == 0 or A0 > N:
        raise ValueError("Require N > 0 and A0 <= N")
    return N, A0, p, q


def adoption_rate(A, N, p, q):
    """New adopters per time unit at state A."""
    N, _, p, q = _parameters(N, 0, p, q)
    A = _values(A, N)
    return (p + q * (A / N)) * (N - A)


def bass(t, N, A0, p, q):
    """Cumulative adopters at nonnegative elapsed times."""
    N, A0, p, q = _parameters(N, A0, p, q)
    t = _values(t)
    D = p + q * (A0 / N)
    if D == 0 or A0 == N:
        return np.full_like(t, A0)[()]
    # Express the exact solution as growth above A0 to avoid cancellation.
    with np.errstate(under="ignore", over="ignore"):
        x = -(p + q) * t
        growth = D * (-np.expm1(x)) / (D + q * ((N - A0) / N) * np.exp(x))
    return np.minimum(N, A0 + (N - A0) * growth)


def logistic(t, N, A0, q):
    """Peer influence alone."""
    return bass(t, N, A0, 0, q)


def external_only(t, N, A0, p):
    """Outside influence alone."""
    return bass(t, N, A0, p, 0)


def peak_adopters(N, A0, p, q):
    """State at the earliest maximum rate on t >= 0."""
    N, A0, p, q = _parameters(N, A0, p, q)
    if q <= p or (p == 0 and A0 == 0):
        return A0
    return max(A0, N * ((q - p) / (2 * q)))


def peak_time(N, A0, p, q):
    """Time of the earliest maximum, including an initial maximum."""
    N, A0, p, q = _parameters(N, A0, p, q)
    peak = peak_adopters(N, A0, p, q)
    if peak == A0:
        return 0.0
    return np.log1p(2 * q * ((peak - A0) / N) / (p + q * (A0 / N))) / (p + q)


def peak_rate(N, A0, p, q):
    """Maximum new adopters per time unit on t >= 0."""
    return adoption_rate(peak_adopters(N, A0, p, q), N, p, q)


def time_to_fraction(f, N, A0, p, q):
    """First time at or above f*N, or infinity if never reached."""
    N, A0, p, q = _parameters(N, A0, p, q)
    precision = np.result_type(np.asarray(f).dtype, np.float64)
    f = _values(f, 1)
    F0 = A0 / N
    D = p + q * F0
    # Compare at the target precision so a rounded A0/N counts as reached.
    reached = (f <= F0) | ((f == precision.type(F0)) & (f < 1))
    times = np.where(reached, np.longdouble(0), np.longdouble(np.inf))
    if D > 0:
        mask = ~reached & (f < 1)
        target = f[mask]
        ratio = (p + q) * (target - F0) / ((1 - target) * D)
        times[mask] = np.log1p(ratio) / (p + q)
    return times[()]
