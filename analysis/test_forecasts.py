"""Test of the check with the forecasts, with SIMULATED pollution and SIMULATED forecasts.

    .venv/bin/python -I analysis/test_forecasts.py      # 10 made-up data sets of each kind, for each pollutant
    .venv/bin/python -I analysis/test_forecasts.py 1    # 1 of each, only to see that it runs

Weather, calendar, past days and restrictions are the real ones. The pollution
of each day and the forecasts are made up by the computer, with a true b of
-5%. The real pollution of the day (y) is thrown away at once and no Copernicus
file is read: this test says nothing about the real answer.

A forecast is made of weather, its own mistakes, a level that changes with each
version of the system, and "what our model does not see" (like emissions and
chemistry): a number that changes every day and is a little higher on the days
with restrictions, because they are switched on when smog is expected.

Two kinds of made-up data:
  nothing hidden: what our model does not see is zero, in pollution and in the
    forecasts, so the main model is right;
  something hidden: it is there in both, so the main model finds a wrong b.

"The right model" is the main model with what is hidden as one more column.

Rules, fixed before the first full run (2026-12-19). For each pollutant:
  (1) nothing hidden: at least 9 verdicts out of 10 are one of the two "close";
  (2) something hidden: the main model's b is on average more than 1 point from
      the right model's b, and b with the forecasts is on average within 1 point
      of it. (A first try with one data set compared them with -5% itself: wrong,
      because in one data set chance alone moves b by a few points.)
  (3) something hidden: at least 9 verdicts out of 10 are "different", and at
      least 9 times out of 10 the answer to both questions is yes.
"""

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one thread per process: the processes run side by side

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main_model  # noqa: E402
from check_forecasts import check, columns_for, version  # noqa: E402
from test_squares import PROCESSES, WINDOWS, made_up_weights, noise  # noqa: E402
from uncertainty import DELTA, REPEATS, SEED  # noqa: E402

KINDS = ("nothing hidden", "something hidden")
LEVELS = np.array([0.0, 0.10, -0.08, 0.05])  # log10: each version reads a little higher or lower


def fading(random, size):
    """A number for each day that fades over the days, the same at all stations."""
    values = np.zeros(main_model.DAYS)
    for d in range(1, main_model.DAYS):
        values[d] = 0.5 * values[d - 1] + random.normal(0, size * np.sqrt(1 - 0.5**2))
    return values


def one_case(case):
    """One pollutant and one kind of made-up data: what the check finds in each data set."""
    name, kind, sets = case
    os.nice(15)
    started = time.time()
    combination = json.loads((main_model.PROJECT / "analysis" / "contest.json").read_text())[name]
    rows = main_model.load()[name].drop(columns="y")  # the real pollution is thrown away here
    random = np.random.default_rng([SEED, 7, main_model.POLLUTANTS.index(name), KINDS.index(kind)])
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    rows["version"] = version(rows["day"])
    frame = main_model.design(rows, *combination, winter=True)
    weights = made_up_weights(frame, random)
    x = frame.to_numpy()
    weather = frame[main_model.WEATHERS["C"]]
    weather = (weather / weather.std()).to_numpy()
    results = []
    for _ in range(sets):
        hidden = np.zeros(len(rows))
        if kind == "something hidden":
            hidden = (fading(random, 0.08)[day] + random.normal(0, 0.05, len(rows))
                      + 0.03 * rows["P"].to_numpy())
        rows["y"] = x @ weights + hidden + noise(cold, day, random)
        for column in columns_for(name):
            rows[column] = (-8 + weather @ random.normal(0, 0.05, weather.shape[1]) + hidden
                            + fading(random, 0.02)[day] + random.normal(0, 0.02, len(rows))
                            + LEVELS[rows["version"]])
        result = check(rows, combination, WINDOWS[name])
        right = x if kind == "nothing hidden" else np.hstack([x, (hidden - hidden.mean())[:, None]])
        weight = main_model.solve(main_model.sums(right, rows["y"].to_numpy(), cold))[0][0]
        results.append({**result, "right_model": {"effect_percent": float(main_model.percent(weight))}})
    return name, kind, results, time.time() - started


def main():
    sets = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    enough = int(np.ceil(0.9 * sets))
    failed = 0
    cases = [(name, kind, sets) for name in main_model.POLLUTANTS for kind in KINDS]
    print(f"SIMULATED pollution and forecasts, true b -5.00%, {sets} data sets of each kind,"
          f" {REPEATS} bootstrap copies", flush=True)
    with ProcessPoolExecutor(PROCESSES) as pool:
        for name, kind, results, seconds in pool.map(one_case, cases):
            mean = lambda key: float(np.mean([r[key]["effect_percent"] for r in results]))
            verdicts = [r["main_against_with_the_forecasts"]["verdict"] for r in results]
            questions = [r["question_1_yes"] and r["question_2_yes"] for r in results]
            right_b, main_b, seen_b = mean("right_model"), mean("main_model"), mean("with_the_forecasts")
            print(f"{name}, {kind}: right model {right_b:+.2f}%, main {main_b:+.2f}%, with the forecasts {seen_b:+.2f}%; verdicts"
                  f" { {v: verdicts.count(v) for v in sorted(set(verdicts))} }; both questions yes"
                  f" {sum(questions)} times of {sets} [{seconds:.0f} s]")
            if kind == "nothing hidden":
                close = sum(v.startswith("close") for v in verdicts)
                rules = {f"one of the two \"close\" {close} times of {sets}": close >= enough}
            else:
                different = verdicts.count("different")
                rules = {f"main model {main_b - right_b:+.2f} points from the right model": abs(main_b - right_b) > DELTA,
                         f"with the forecasts {seen_b - right_b:+.2f} points from the right model":
                         abs(seen_b - right_b) < DELTA,
                         f"\"different\" {different} times of {sets}": different >= enough,
                         f"both questions yes {sum(questions)} times of {sets}": sum(questions) >= enough}
            for text, ok in rules.items():
                print(("  passed: " if ok else "  FAILED: ") + text, flush=True)
                failed += not ok
    print("\nAll passed." if not failed else f"\n{failed} FAILED.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
