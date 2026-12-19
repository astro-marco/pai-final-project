"""Test of the check with the squares of the weather, with SIMULATED pollution, where the true b is known.

    .venv/bin/python -I analysis/test_squares.py      # 20 made-up data sets of each kind, for each pollutant
    .venv/bin/python -I analysis/test_squares.py 2    # 2 of each, only to see that it runs
    .venv/bin/python -I analysis/test_squares.py 20 "other weather"   # one kind only

Weather, calendar, past days and restrictions are the real ones, but the
pollution of each day is made up by the computer from weights we choose, with a
true b of -5%. The real pollution of the day (y) is thrown away at once: this
test says nothing about the real answer.

Four kinds of made-up pollution:
  straight lines: what the main model assumes;
  curve: 0.02 x z^2 in the boundary layer (z: in standard units);
  bend: a curve that is not a square, flat down to z = -0.5 and then a slope of
    0.12 for each unit below it;
  other weather (added on 2026-12-19, after the student asked about curves in the
    other columns): the boundary layer is straight, and the other five bend, with a
    slope of 0.06 beyond half a unit: more pollution when it is cold, with little
    wind, humid and with high pressure, less when it rains a lot.
For each, "the right model" is the main model with the true curve as one more
column.

Rules, fixed before the first run on the three pollutants (2026-12-19; PM2.5 had
been tried before, with a script not in the project). For each pollutant:
  (1) with each kind, b with the squares is on average within 1 point (the
      margin of MODEL.md) of the right model's b;
  (2) with straight lines, at least 18 verdicts out of 20 are one of the two "close";
  (3) with each curve that moves the main model's b by more than 1 point on
      average, at least 18 verdicts out of 20 are "different".
"""

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one thread per process: the processes run side by side

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main_model  # noqa: E402
from uncertainty import DELTA, REPEATS, SEED, bootstrap, compare, daily_sums  # noqa: E402

TRUE_B = np.log10(0.95)  # a restriction lowers pollution by 5%
KINDS = ("straight lines", "curve", "bend", "other weather")
BENDS = {"temperature": (-1, 1), "wind": (-1, 1), "humidity": (1, 1), "pressure": (1, 1),
         "rain": (1, -1)}  # "other weather": the side that bends, and whether pollution rises (1) or falls (-1)
WINDOWS = {"PM10": 14, "PM2.5": 7, "NO2": 7}  # days, as in the fit (MODEL.md)
PROCESSES = 3  # each needs a few GB of memory


def made_up_weights(frame, random):
    """Weights of a reasonable size for every column, b first."""
    spread = frame.std().to_numpy()
    weights = np.where(spread > 0, random.normal(0, 0.03, len(spread)) / np.maximum(spread, 1e-9), 0)
    weights[0] = TRUE_B
    for i, name in enumerate(frame.columns):
        if name.startswith("baseline_"):
            weights[i] = random.normal(1.2, 0.1)
        elif name.startswith("winter_"):
            weights[i] = random.normal(0.15, 0.05)
    return weights


def noise(cold, day, random):
    """Noise of two kinds: different at each station, and the same at all of them, fading over the days."""
    together = np.zeros(main_model.DAYS)
    for d in range(1, main_model.DAYS):
        together[d] = 0.5 * together[d - 1] + random.normal(0, 0.06 * np.sqrt(1 - 0.5**2))
    return random.normal(0, np.where(cold, 0.14, 0.11)) + together[day]


def one_case(case):
    """One pollutant and one kind of made-up pollution: the b of the three models and the verdicts."""
    name, kind, sets = case
    os.nice(15)
    started = time.time()
    calendar, past = json.loads((main_model.PROJECT / "analysis" / "contest.json").read_text())[name]
    rows = main_model.load()[name].drop(columns="y")  # the real pollution is thrown away here
    random = np.random.default_rng([SEED, main_model.POLLUTANTS.index(name), KINDS.index(kind)])
    units = lambda column: ((rows[column] - rows[column].mean()) / rows[column].std()).to_numpy()
    z = units("log_boundary_layer")
    curve = {"straight lines": 0 * z, "curve": 0.02 * z**2, "bend": 0.12 * np.maximum(0, -0.5 - z),
             "other weather": sum(sign * 0.06 * np.maximum(0, side * units(column) - 0.5)
                                  for column, (side, sign) in BENDS.items())}[kind]
    rows["curve"] = curve
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    main = main_model.design(rows, calendar, past, winter=True)
    bent = main_model.design(rows, calendar, past, winter=True, squares=True).to_numpy()
    right = main_model.design(rows, calendar, past, winter=True,
                              extra=() if kind == "straight lines" else ("curve",)).to_numpy()
    weights = made_up_weights(main, random)
    main = main.to_numpy()
    found, verdicts, margins = {"main": [], "squares": [], "right": []}, Counter(), []
    for _ in range(sets):
        y = main @ weights + curve + noise(cold, day, random)
        pair = []
        for label, x in (("main", main), ("squares", bent)):
            weight = main_model.solve(main_model.sums(x, y, cold))[0][0]
            found[label].append(main_model.percent(weight))
            pair += [weight, bootstrap(daily_sums(x, y, cold, day), WINDOWS[name], 0, REPEATS, SEED)]
        found["right"].append(main_model.percent(main_model.solve(main_model.sums(right, y, cold))[0][0]))
        result = compare(*pair)
        verdicts[result["verdict"]] += 1
        margins.append(result["smallest_delta_for_close"])
    return name, kind, {k: float(np.mean(v)) for k, v in found.items()}, verdicts, float(np.mean(margins)), time.time() - started


def main():
    sets = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    enough = int(np.ceil(0.9 * sets))
    failed = 0
    kinds = sys.argv[2:] or KINDS
    cases = [(name, kind, sets) for name in main_model.POLLUTANTS for kind in kinds]
    print(f"SIMULATED pollution, true b -5.00%, {sets} data sets of each kind, {REPEATS} bootstrap copies", flush=True)
    with ProcessPoolExecutor(PROCESSES) as pool:
        for name, kind, b, verdicts, margin, seconds in pool.map(one_case, cases):
            print(f"{name}, {kind}: right model {b['right']:+.2f}%, main {b['main']:+.2f}%, squares {b['squares']:+.2f}%;"
                  f" verdicts {dict(verdicts)}; close from a margin of {margin:.2f} on average [{seconds:.0f} s]")
            rules = {f"squares {b['squares'] - b['right']:+.2f} points from the right model":
                     abs(b["squares"] - b["right"]) < DELTA}
            if kind == "straight lines":
                count = verdicts["close"] + verdicts["close but detectably different"]
                rules[f"one of the two \"close\" {count} times of {sets}"] = count >= enough
            elif abs(b["main"] - b["right"]) > DELTA:
                rules[f"\"different\" {verdicts['different']} times of {sets}"] = verdicts["different"] >= enough
            for text, ok in rules.items():
                print(("  passed: " if ok else "  FAILED: ") + text, flush=True)
                failed += not ok
    print("\nAll passed." if not failed else f"\n{failed} FAILED.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
