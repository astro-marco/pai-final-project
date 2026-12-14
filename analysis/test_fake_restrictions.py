"""Test with FAKE restrictions on the real data: is the 95% range of b as wide as it should be?

    .venv/bin/python -I analysis/test_fake_restrictions.py        # 150 fake calendars per pollutant
    .venv/bin/python -I analysis/test_fake_restrictions.py try    # 2 fake calendars of PM10, to check it runs
    .venv/bin/python -I analysis/test_fake_restrictions.py try 8 4   # 8 fake calendars of PM10 on 4 processes

The "placebo laws" of Bertrand, Duflo and Mullainathan (2004), as in MODEL.md,
"Is the range as wide as it should be?". The real calendar of restrictions is
moved along the cold half-years by a random number of days and put in the main
model as one more yes/no, next to the real P. The fake days had no
restriction, so the true effect of the fake one is zero: we count how often
its 95% range contains zero. The weight of the real P is computed inside the
fit but never printed or saved. The counts go to analysis/fake-restrictions.json.
"""

import os

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"  # one thread per process: the processes run side by side

import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import POLLUTANTS, PROJECT, load, percent  # noqa: E402
from results import code_version, estimate  # noqa: E402
from uncertainty import REPEATS, SEED  # noqa: E402

FAKES = 150
LENGTHS = (14, 28, 56)  # tried after the rule's window, in this order
PASS = 136  # out of 150; below this, a range that is really 95% would be this rare less than once in 100
DISTANCE = 30  # the moved calendar is at least this many cold days away from the real one
OUT = PROJECT / "analysis" / "fake-restrictions.json"
PROCESSES = 4  # more do not help much: they share the same memory (8 were only 15% faster)

TABLES, WINNERS = {}, {}


def start():
    """Run once in each process: the tables and the contest's winners."""
    os.nice(15)  # low priority, so that the computer stays usable; the numbers do not change
    TABLES.update(load())
    WINNERS.update(json.loads((PROJECT / "analysis" / "contest.json").read_text()))


def moves(rows, count, seed):
    """`count` different numbers of cold days to move the calendar by."""
    cold_days = rows.loc[rows["cold_half"] == 1, "day"].nunique()
    random = np.random.default_rng(seed)
    return random.choice(np.arange(DISTANCE, cold_days - DISTANCE + 1), count, replace=False)


def with_fake(rows, move):
    """The rows with one more column, 'fake': the real calendar moved by `move` cold days."""
    cold = rows[rows["cold_half"] == 1]
    real = cold.pivot_table(index="day", columns="station", values="P", aggfunc="max").fillna(0)
    moved = pd.DataFrame(np.roll(real.to_numpy(), move, axis=0), index=real.index, columns=real.columns)
    fake = moved.rename_axis(index="day", columns="station").stack().rename("fake").reset_index()
    rows = rows.merge(fake, on=["day", "station"], how="left", validate="m:1")
    rows["fake"] = rows["fake"].fillna(0.0)  # the warm half-year has no restrictions, real or fake
    rows.loc[rows["P"] == 1, "fake"] = 0.0  # a fake restriction only where there was no real one
    return rows


def one_fake(job):
    """The fake effect and whether each window's 95% range contains zero. Nothing about the real P."""
    name, number, move = job
    rows = with_fake(TABLES[name], int(move))
    result = estimate(rows, *WINNERS[name], extra=("fake",), lengths=LENGTHS, seed=SEED + 1 + number)
    ranges = {}
    for length, values in result["values"].items():
        low, high = np.percentile(values, [2.5, 97.5])
        ranges[str(length)] = {"low_percent": round(float(percent(low)), 3),
                               "high_percent": round(float(percent(high)), 3),
                               "contains_zero": bool(low <= 0 <= high)}
    return name, number, {"move_days": int(move), "fake_days": int(rows["fake"].sum()),
                          "fake_effect_percent": round(float(percent(result["weight"])), 3),
                          "rule_window_days": int(result["length"]), "ranges": ranges}


def decide(fakes):
    """The rule of MODEL.md for one pollutant."""
    covers = {"rule": sum(f["ranges"][str(f["rule_window_days"])]["contains_zero"] for f in fakes)}
    for length in LENGTHS:
        covers[str(length)] = sum(f["ranges"][str(length)]["contains_zero"] for f in fakes)
    rule_windows = sorted({f["rule_window_days"] for f in fakes})
    if covers["rule"] >= PASS:
        choice = "rule"
    else:
        longer = [n for n in LENGTHS if n > max(rule_windows) and covers[str(n)] >= PASS]
        choice = longer[0] if longer else 56
    return {"fakes": len(fakes), "contains_zero": covers, "pass_from": PASS,
            "rule_windows_seen": rule_windows, "window_to_use": choice, "still_too_narrow":
            choice == 56 and covers["56"] < PASS,
            "mean_fake_effect_percent": round(float(np.mean([f["fake_effect_percent"] for f in fakes])), 3)}


def main():
    trying = sys.argv[1:2] == ["try"]
    names = ("PM10",) if trying else POLLUTANTS
    count = int(sys.argv[2]) if trying and len(sys.argv) > 2 else 2 if trying else FAKES
    processes = int(sys.argv[3]) if trying and len(sys.argv) > 3 else PROCESSES
    start()
    jobs = [(name, number, move) for name in names
            for number, move in enumerate(moves(TABLES[name], count, SEED))]
    commit, changed = code_version()
    made = datetime.now()
    done = {name: {} for name in names}
    with ProcessPoolExecutor(max_workers=min(processes, len(jobs)), initializer=start) as pool:
        for k, future in enumerate(as_completed([pool.submit(one_fake, job) for job in jobs]), 1):
            name, number, fake = future.result()
            done[name][number] = fake
            print(f"{datetime.now():%H:%M} {k} of {len(jobs)} done", flush=True)
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "repeats": REPEATS, "seed": SEED,
             "simulated": False, "pollutants": {}}
    for name in names:
        fakes = [done[name][n] for n in sorted(done[name])]
        saved["pollutants"][name] = {"decision": decide(fakes), "each_fake": fakes}
        d = saved["pollutants"][name]["decision"]
        print(f"{name}: range contains zero {d['contains_zero']} times out of {d['fakes']}"
              f" (rule's windows {d['rule_windows_seen']} days); window to use: {d['window_to_use']};"
              f" mean fake effect {d['mean_fake_effect_percent']:+.2f}%")
    if trying:
        print("Try only: nothing saved.")
    else:
        OUT.write_text(json.dumps(saved, indent=1) + "\n")
        print(f"Saved in {OUT}")


if __name__ == "__main__":
    main()
