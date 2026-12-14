"""Where is the slow part of the error that the bootstrap misses (MODEL.md)?

After the test with fake restrictions, this compares the mean error of each
winter (cold half only) in two parts:
  - common to all stations: the mean over all stations, the same for everyone;
  - each station's own: what is left for one station.
Each is compared with what pieces of 56 days, put back together as the
bootstrap does, would show. A real number much larger than the pieces' means
the bootstrap misses that part. It also says in how many tries the pieces
gave a number at least as large as the real one: with only four winters, a
real number a little larger than the pieces' typical one can happen by
chance.

It uses the real data. b is inside the fit, but it is never printed or saved.
Run: python analysis/check_slow_error.py
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import PROJECT, design, load, percent, solve, sums  # noqa: E402

LENGTH, TRIES, SEED = 56, 300, 7


def spread(errors, winter):
    """The typical size (root mean square) of the winter means: common, and each station's own."""
    common_day = np.nanmean(errors, axis=0)
    own = errors - common_day
    common, station = [], []
    with warnings.catch_warnings():  # a station with no day in a winter gives no mean
        warnings.simplefilter("ignore", RuntimeWarning)
        for w in np.unique(winter):
            days = winter == w
            common.append(np.nanmean(common_day[days]))
            station.extend(np.nanmean(own[:, days], axis=1))
    size = lambda values: float(np.sqrt(np.nanmean(np.square(values))))
    return size(common), size(station)


def main():
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    rng = np.random.default_rng(SEED)
    for name, rows in load().items():
        calendar, past = winners[name][:2]
        x = design(rows, calendar, past, winter=True).to_numpy()
        y, cold = rows["y"].to_numpy(), rows["cold_half"].to_numpy()
        weights, _ = solve(sums(x, y, cold))
        error = y - x @ weights
        del weights  # b is not looked at
        part = rows.loc[cold == 1, ["station", "day"]].assign(error=error[cold == 1])
        table = part.pivot_table(index="station", columns="day", values="error")
        days = table.columns
        winter = np.where(days.month >= 7, days.year, days.year - 1)
        errors = table.to_numpy()
        real = spread(errors, winter)
        pieces = []
        for _ in range(TRIES):
            starts = rng.integers(0, errors.shape[1] - LENGTH + 1, size=errors.shape[1] // LENGTH + 1)
            order = np.concatenate([np.arange(s, s + LENGTH) for s in starts])[: errors.shape[1]]
            pieces.append(spread(errors[:, order], winter))
        pieces = np.array(pieces)
        typical, as_large = pieces.mean(axis=0), (pieces >= real).mean(axis=0)
        print(f"{name}: typical winter mean of the error (real / what pieces of {LENGTH} days show;"
              f" tries of {TRIES} with pieces at least as large as the real one)")
        print(f"  common to all stations: {percent(real[0]):.1f}% / {percent(typical[0]):.1f}%;"
              f" {as_large[0]:.0%}")
        print(f"  each station's own:     {percent(real[1]):.1f}% / {percent(typical[1]):.1f}%;"
              f" {as_large[1]:.0%}")


if __name__ == "__main__":
    main()
