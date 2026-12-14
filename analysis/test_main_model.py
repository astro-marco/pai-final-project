"""Test of main_model.py with SIMULATED pollution, where the true b is known.

    .venv/bin/python -I analysis/test_main_model.py            # the model of the contest (A)
    .venv/bin/python -I analysis/test_main_model.py same-day   # the same-day comparison (C)
    .venv/bin/python -I analysis/test_main_model.py batched    # the fast bootstrap against a slow, plain one

Weather, calendar, past days and restrictions are the real ones, but the
pollution of each day is made up by the computer from weights we choose. So we
know the true b, and can check that main_model.py finds it and that its 95% range
contains it about 95 times out of 100. The real pollution of the day (y) is
thrown away at once: this test says nothing about the real answer.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main_model
import uncertainty  # noqa: E402

TRUE_B = np.log10(0.95)  # a restriction lowers pollution by 5%
TESTS, REPEATS = 100, 300


def simulated(rows, x, random, weights, shared, memory):
    """Made-up log pollution: weights x columns, plus noise of two kinds."""
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    local = random.normal(0, np.where(cold, 0.14, 0.11))  # different at each station
    together = np.zeros(main_model.DAYS)  # the same at all stations, fading over the days
    for d in range(1, main_model.DAYS):
        together[d] = memory * together[d - 1] + random.normal(0, shared * np.sqrt(1 - memory**2))
    return x @ weights + local + together[day]


def main():
    random = np.random.default_rng(1)
    rows = main_model.load()["PM2.5"].drop(columns="y")
    frame = main_model.design(rows, "A", "four days")
    x = frame.to_numpy()
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()

    # Weights of a reasonable size, b first.
    spread = frame.std().to_numpy()
    weights = np.where(spread > 0, random.normal(0, 0.03, len(spread)) / np.maximum(spread, 1e-9), 0)
    weights[0] = TRUE_B
    weights[-rows["baseline"].nunique():] = random.normal(1.2, 0.1, rows["baseline"].nunique())

    # 1. No noise shared between stations: the two sigmas and b must come out right.
    y = simulated(rows, x, random, weights, 0, 0)
    found, sigma = main_model.solve(main_model.sums(x, y, cold))
    print(f"true b -5.0%, found {main_model.percent(found[0]):+.2f}%; sigmas 0.110 and 0.140, found {sigma.round(3)}")
    # The same answer from a direct calculation, without the three sums.
    w = 1 / sigma[cold]
    direct = np.linalg.lstsq(x * w[:, None], y * w, rcond=None)[0]
    print("largest difference from a direct calculation:", np.abs(direct - found).max().round(9))
    # The score, against Python's own Normal distribution.
    from statistics import NormalDist
    e = (y - x @ found)[:5]
    own = [np.log10(NormalDist(0, s).pdf(v)) for v, s in zip(e, sigma[cold[:5]])]
    print("largest difference in the score:", np.abs(main_model.score(e, sigma[cold[:5]]) - own).max().round(12))

    # 2. Noise shared by all stations: how often does the 95% range contain the true b?
    for memory in (0.0, 0.5, 0.8):
        inside, centers, widths, lengths = 0, [], [], []
        for test in range(TESTS):
            y = simulated(rows, x, random, weights, 0.06, memory)
            found, _ = main_model.solve(main_model.sums(x, y, cold))
            length, *_ = uncertainty.window_length(rows, y - x @ found)
            values = uncertainty.bootstrap(uncertainty.daily_sums(x, y, cold, day), length, repeats=REPEATS, seed=test)
            low, high = np.percentile(values, [2.5, 97.5])
            inside += low <= TRUE_B <= high
            centers.append(found[0])
            widths.append(high - low)
            lengths.append(length)
        print(f"memory {memory}: range contains the true b {inside} times out of {TESTS}; "
              f"mean b found {main_model.percent(np.mean(centers)):+.2f}%; usual windows {int(np.median(lengths))} days; "
              f"half width {100 * (10 ** (np.mean(widths) / 2) - 1):.1f}%")


def same_day():
    """The same-day comparison (C), on made-up pollution with the problem the fake
    restrictions found: stations with restrictions have dirtier winters."""
    random = np.random.default_rng(2)
    rows = main_model.load()["PM2.5"].drop(columns="y")
    frame = main_model.design(rows, "A", "four days", winter=True)
    x = frame.to_numpy()
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    spread = frame.std().to_numpy()
    weights = np.where(spread > 0, random.normal(0, 0.03, len(spread)) / np.maximum(spread, 1e-9), 0)
    weights[0] = TRUE_B
    names = list(frame.columns)
    for i, name in enumerate(names):
        if name.startswith("baseline_"):
            weights[i] = random.normal(1.2, 0.1)
        elif name.startswith("winter_"):  # dirtier winters where restrictions are more frequent
            mine = (rows["baseline"] == name[len("winter_"):]) & (cold == 1)
            weights[i] = 0.3 * rows.loc[mine, "P"].mean()

    def fitted(y, way):
        columns = [n for n in names if way != "A" or not n.startswith("winter_")]
        a = frame[columns].to_numpy()
        b = y
        if way == "C":
            a, b = main_model.within_day(a, y, day)
        return main_model.solve(main_model.sums(a, b, cold))[0][0], a, b

    # 1. Taking away the day means gives the same b as one column for each day.
    first = day < 150
    y = simulated(rows, x, random, weights, 0.06, 0.5)
    a = np.hstack([x[first], (day[first, None] == np.arange(1, 150)).astype(float)])
    long_way = main_model.solve(main_model.sums(a, y[first], cold[first]))[0][0]
    short_way = main_model.solve(main_model.sums(*main_model.within_day(x[first], y[first], day[first]), cold[first]))[0][0]
    print(f"first 150 days, b with 149 day columns {main_model.percent(long_way):+.4f}%, "
          f"with day means taken away {main_model.percent(short_way):+.4f}%", flush=True)

    # 2. b found by A, B and C, true b -5.0%.
    found = {way: [] for way in "ABC"}
    for _ in range(20):
        y = simulated(rows, x, random, weights, 0.06, 0.5)
        for way in "ABC":
            found[way].append(fitted(y, way)[0])
    for way in "ABC":
        print(f"{way}: mean b found {main_model.percent(np.mean(found[way])):+.2f}% (20 made-up data sets)", flush=True)

    # 3. How often does C's 95% range contain the true b?
    for memory in (0.0, 0.8):
        inside, lengths, widths = 0, [], []
        for test in range(TESTS):
            y = simulated(rows, x, random, weights, 0.06, memory)
            b, a, z = fitted(y, "C")
            w = main_model.solve(main_model.sums(a, z, cold))[0]
            length, *_ = uncertainty.window_length(rows, z - a @ w, shared=False)
            values = uncertainty.bootstrap(uncertainty.daily_sums(a, z, cold, day), length, repeats=REPEATS, seed=test)
            low, high = np.percentile(values, [2.5, 97.5])
            inside += low <= TRUE_B <= high
            lengths.append(length)
            widths.append(high - low)
        print(f"C, memory {memory}: range contains the true b {inside} times out of {TESTS}; "
              f"usual windows {int(np.median(lengths))} days; "
              f"half width {100 * (10 ** (np.mean(widths) / 2) - 1):.1f}%", flush=True)


def batched():
    """uncertainty.bootstrap (many data sets at once) against the plain way, one data set at a
    time with main_model.solve, on the same windows: the values must agree."""
    rows = main_model.load()["PM2.5"].drop(columns="y")
    rows["y"] = np.random.default_rng(3).normal(1.2, 0.2, len(rows))  # SIMULATED pollution
    x = main_model.design(rows, "D", "seven days and the week before", winter=True).to_numpy()
    y, cold = rows["y"].to_numpy(), rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    xx, xy, yy, count, half = daily = uncertainty.daily_sums(x, y, cold, day)
    size = x.shape[1]
    for length in (7, 56):
        fast = uncertainty.bootstrap(daily, length, repeats=40, seed=5)
        plain = []
        for times in uncertainty.windows_times(length, 40, seed=5):
            halves = [((t @ xx).reshape(size, size), t @ xy, t @ yy, t @ count)
                      for t in (times * (half == 0), times * (half == 1))]
            plain.append(main_model.solve(halves)[0][0])
        print(f"windows of {length} days: largest difference {np.abs(fast - np.array(plain)).max():.1e}"
              f" (values about {np.abs(plain).mean():.1e})")


if __name__ == "__main__":
    {"same-day": same_day, "batched": batched}.get((sys.argv[1:] or [""])[0], main)()
