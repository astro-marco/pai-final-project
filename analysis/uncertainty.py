"""How sure we are of b: the block bootstrap of MODEL.md, "How sure we are of b".

The bootstrap does not train a new model. It builds many made-up data sets
from whole windows of consecutive days of the real one, picked at random with
repeats allowed (Kuensch 1989), and finds the parameters again on each, with
the same formula as the main model. The spread of those values is the 95%
range. The window length comes from the data (window_length).
"""

import numpy as np
import pandas as pd

from main_model import DAYS, FIRST, LAST, percent

REPEATS = 1000
SEED = 2026
DELTA = 1.0  # percentage points: "close" if 95% of the distances between two b are below it
ALPHA = 0.05  # "detectably different" if the p-value of the equality test is this or less (Jaeger 2026)


def one_lag(series, lag):
    """Correlation between the errors of a day and those of `lag` days later."""
    a, b = series.iloc[:-lag].to_numpy(), series.iloc[lag:].to_numpy()
    both = ~np.isnan(a) & ~np.isnan(b)
    if both.sum() < 30:
        return np.nan
    return np.corrcoef(a[both], b[both])[0, 1]


def window_length(rows, errors, shared=True):
    """The length of the windows in days, and N found in the two ways of MODEL.md.

    With one parameter for each day (C) the mean of all stations is taken away,
    so only the first way is left (`shared=False`).
    """
    table = pd.Series(errors, index=[rows["day"], rows["station"]]).unstack()
    table = table.reindex(pd.date_range(FIRST, LAST))
    mean = table.mean(axis=1)

    def first_below(correlation):
        for lag in range(1, 120):
            if correlation(lag) < 0.1:
                return lag
        return 120

    by_station = first_below(lambda lag: np.nanmean([one_lag(table[s], lag) for s in table]))
    together = first_below(lambda lag: one_lag(mean, lag)) if shared else None
    length = int(min(56, 7 * np.ceil(max(by_station, together or 0) / 7)))
    return length, by_station, together


def daily_sums(x, y, cold, day):
    """The three sums for each day, so that a new data set is only a sum of days."""
    size = x.shape[1]
    xx, xy = np.zeros((DAYS, size * size)), np.zeros((DAYS, size))
    yy, count, half = np.zeros(DAYS), np.zeros(DAYS), np.zeros(DAYS, dtype=int)
    order = np.argsort(day, kind="stable")
    x, y, cold, day = x[order], y[order], cold[order], day[order]
    edges = np.searchsorted(day, np.arange(DAYS + 1))
    for d in range(DAYS):
        a, b = edges[d], edges[d + 1]
        if a == b:
            continue
        xx[d] = (x[a:b].T @ x[a:b]).ravel()
        xy[d], yy[d] = x[a:b].T @ y[a:b], y[a:b] @ y[a:b]
        count[d], half[d] = b - a, cold[a]
    return xx, xy, yy, count, half


def windows_times(length, repeats, seed):
    """How many times each day is picked in each new data set: `repeats` rows of DAYS numbers."""
    random = np.random.default_rng(seed)
    windows = round(DAYS / length)
    times = np.zeros((repeats, DAYS))
    for r in range(repeats):
        starts = random.integers(0, DAYS - length + 1, windows)
        times[r] = np.bincount((starts[:, None] + np.arange(length)).ravel(), minlength=DAYS)
    return times


def solve_many(xx, xy, yy, n):
    """main_model.solve for many data sets at once: the same formula and the same stopping rule.

    xx: (R, 2, k, k), xy: (R, 2, k), yy and n: (R, 2), for the warm (0) and the cold (1) half.
    """
    repeats, _, k, _ = xx.shape
    sigma = np.ones((repeats, 2))
    used = (xx[:, 0].diagonal(axis1=1, axis2=2) + xx[:, 1].diagonal(axis1=1, axis2=2)) > 0
    # Two identical columns (in a data set where an instrument has only winter days, its two
    # baselines are equal): the second is left out. main_model.solve, with lstsq, would split
    # the weight between the two; the predictions, the sigmas and every other weight (b among
    # them) are the same either way.
    total = xx[:, 0] + xx[:, 1]
    d = np.sqrt(np.maximum(total.diagonal(axis1=1, axis2=2), 1e-300))
    alike = np.triu(np.abs(total / (d[:, :, None] * d[:, None, :])), 1)
    used &= ~((alike > 1 - 1e-12) & used[:, :, None] & used[:, None, :]).any(axis=1)
    weights_out, sigma_out = np.zeros((repeats, k)), np.zeros((repeats, 2))
    active = np.arange(repeats)
    eye = np.eye(k)
    for _ in range(100):
        s2 = sigma[active] ** 2
        left = xx[active, 0] / s2[:, 0, None, None] + xx[active, 1] / s2[:, 1, None, None]
        right = xy[active, 0] / s2[:, 0, None] + xy[active, 1] / s2[:, 1, None]
        u = used[active]
        some = np.flatnonzero(~u.all(axis=1))  # data sets with a column left out: usually few
        if some.size:
            left[some] = np.where(u[some, :, None] & u[some, None, :], left[some], eye)
            right[some] = np.where(u[some], right[some], 0.0)
        # Bring all columns to the same size, for the computer's precision, as in main_model.solve.
        scale = np.sqrt(left.diagonal(axis1=1, axis2=2))
        a, b = left / (scale[:, :, None] * scale[:, None, :]), right / scale
        try:
            w = np.linalg.solve(a, b[..., None])[..., 0]
            bad = ~np.isfinite(w).all(axis=1) | (np.abs(w).max(axis=1) > 1e8)
        except np.linalg.LinAlgError:
            w, bad = np.zeros_like(b), np.ones(len(b), dtype=bool)
        for i in np.flatnonzero(bad):  # what solve cannot do well: lstsq, as main_model.solve
            w[i] = np.linalg.lstsq(a[i], b[i], rcond=1e-10)[0]
        w = np.where(u, w / scale, 0.0)
        squares = (yy[active] - 2 * np.einsum("rk,rhk->rh", w, xy[active])
                   + np.einsum("rk,rhkl,rl->rh", w, xx[active], w))
        new = np.sqrt(squares / n[active])
        done = np.abs(new / sigma[active] - 1).max(axis=1) < 1e-9
        sigma[active] = new
        weights_out[active[done]], sigma_out[active[done]] = w[done], new[done]
        active = active[~done]
        if active.size == 0:
            return weights_out, sigma_out
    raise RuntimeError("the two sigmas do not settle")


def bootstrap(daily, length, column=0, repeats=REPEATS, seed=SEED, chunk=100):
    """`repeats` values of one parameter (column 0 is b), one for each new data set.

    The new data sets are summed `chunk` at a time, so that the big table of daily sums
    is read once for many of them (much faster; the values are the same as summing one
    data set at a time, checked in test_main_model.py). X'X is symmetric, so only its
    upper half is summed, and each half of the year only over its own days.
    """
    xx, xy, yy, count, half = daily
    k = xy.shape[1]
    upper, lower = np.triu_indices(k), np.tril_indices(k, -1)
    days = [np.flatnonzero(half == h) for h in (0, 1)]
    parts = [(xx[d][:, upper[0] * k + upper[1]], xy[d], yy[d], count[d]) for d in days]
    times = windows_times(length, repeats, seed)
    values = []
    for first in range(0, repeats, chunk):
        t = times[first:first + chunk]
        XX = np.zeros((len(t), 2, k, k))
        XY, YY, N = np.zeros((len(t), 2, k)), np.zeros((len(t), 2)), np.zeros((len(t), 2))
        for h, (pxx, pxy, pyy, pn) in enumerate(parts):
            th = t[:, days[h]]
            XX[:, h][:, upper[0], upper[1]] = th @ pxx
            XY[:, h], YY[:, h], N[:, h] = th @ pxy, th @ pyy, th @ pn
        XX[:, :, lower[0], lower[1]] = XX[:, :, lower[1], lower[0]]
        values.append(solve_many(XX, XY, YY, N)[0][:, column])
    return np.concatenate(values)


# ------------------------------------------------- comparing two b (MODEL.md, after Jaeger 2026)

def compare(main_weight, main_values, other_weight, other_values, delta=DELTA, alpha=ALPHA):
    """The verdict on one pair, from the same bootstrap copies (MODEL.md, following Jaeger 2026).

    The difference is the main b minus the other model's b, in percentage points, found on the data
    and on each copy. "Close" (Jaeger's minimum equivalence bound): 95% of the copies' distances
    from zero are below delta. "Detectably different" (Jaeger's range test of equality; for two
    estimates the range is their distance): the copies are moved so that they are centred on zero,
    and p = (1 + copies at least as far from the difference found as it is from zero) / (copies + 1)
    is alpha or less. The window is the same test drawn as a range: centred on the difference
    found, the same width on both sides, and it leaves zero out exactly when p is alpha or less.
    The smallest delta that would have given "close" is always given.
    """
    found = float(percent(main_weight) - percent(other_weight))
    difference = percent(np.asarray(main_values)) - percent(np.asarray(other_values))
    smallest = float(np.quantile(np.abs(difference), 0.95, method="inverted_cdf"))
    distance = np.sort(np.abs(difference - found))
    p_value = (1 + int(np.sum(distance >= abs(found)))) / (len(distance) + 1)
    allowed = int(np.floor(alpha * (len(distance) + 1) - 1))  # copies as far as that, at most, for p <= alpha
    width = float(distance[-allowed - 1]) if allowed >= 0 else np.inf
    close, different = smallest < delta, p_value <= alpha
    assert different == (abs(found) > width)
    verdict = {(True, False): "close", (True, True): "close but detectably different",
               (False, False): "cannot tell", (False, True): "different"}[(close, different)]
    return {"verdict": verdict, "smallest_delta_for_close": round(smallest, 3),
            "difference_points": round(found, 3), "equality_p_value": round(p_value, 4),
            "difference_low_points": round(found - width, 3), "difference_high_points": round(found + width, 3)}
