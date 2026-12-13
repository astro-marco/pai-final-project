"""How sure we are of b: the block bootstrap of MODEL.md, "How sure we are of b".

The bootstrap does not train a new model. It builds many made-up data sets
from whole windows of consecutive days of the real one, picked at random with
repeats allowed (Kuensch 1989), and finds the parameters again on each, with
the same formula as the main model. The spread of those values is the 95%
range. The window length comes from the data (window_length).
"""

import numpy as np
import pandas as pd

from main_model import DAYS, FIRST, LAST, solve

REPEATS = 1000
SEED = 2026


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


def bootstrap(daily, length, column=0, repeats=REPEATS, seed=SEED):
    """`repeats` values of one parameter (column 0 is b), one for each new data set."""
    xx, xy, yy, count, half = daily
    size = xy.shape[1]
    random = np.random.default_rng(seed)
    windows = round(DAYS / length)
    values = []
    for _ in range(repeats):
        starts = random.integers(0, DAYS - length + 1, windows)
        times = np.bincount((starts[:, None] + np.arange(length)).ravel(), minlength=DAYS).astype(float)
        halves = []
        for h in (0, 1):
            t = times * (half == h)
            halves.append(((t @ xx).reshape(size, size), t @ xy, t @ yy, t @ count))
        values.append(solve(halves)[0][column])
    return np.array(values)
