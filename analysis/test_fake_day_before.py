"""Test with FAKE restrictions for the warning check: is the 95% range of the day before as wide as it should be?

    .venv/bin/python -I analysis/test_fake_day_before.py        # 150 fake calendars per pollutant
    .venv/bin/python -I analysis/test_fake_day_before.py try    # 2 fake calendars of PM10, to check it runs
    .venv/bin/python -I analysis/test_fake_day_before.py try 8 4   # 8 fake calendars of PM10 on 4 processes

Decided by the student on 2026-12-17, before any fit (MODEL.md, "Warning check").
The same moved calendars as test_fake_restrictions.py. A fake day before is a
day when the moved calendar has no restriction and has one the next day, at a
station that had neither a real restriction nor a real day before on that day.
It goes into the model of the warning check (the main model with the real
"eve") as one more yes/no. Its true effect is zero, so we count how often its
95% range, with the window used for b, contains zero. The weights of the real P
and of the real day before are computed inside the fit but never printed or
saved. The counts go to analysis/fake-day-before.json.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_fake_restrictions as first  # noqa: E402  (also sets one thread per process)
from main_model import POLLUTANTS, PROJECT, percent  # noqa: E402
from results import code_version, estimate  # noqa: E402
from uncertainty import REPEATS, SEED  # noqa: E402

OUT = PROJECT / "analysis" / "fake-day-before.json"
WINDOWS = {}


def start():
    """Run once in each process: the tables, the contest's winners and the windows used for b."""
    first.start()
    fake = json.loads((PROJECT / "analysis" / "fake-restrictions.json").read_text())
    WINDOWS.update({name: None if part["decision"]["window_to_use"] == "rule"
                    else int(part["decision"]["window_to_use"]) for name, part in fake["pollutants"].items()})


def with_fake_day_before(rows, move):
    """The rows with one more column, 'fake': the days before a restriction of the moved calendar."""
    cold = rows[rows["cold_half"] == 1]
    real = cold.pivot_table(index="day", columns="station", values="P", aggfunc="max").fillna(0)
    moved = np.roll(real.to_numpy(), move, axis=0)
    tomorrow = np.vstack([moved[1:], np.zeros((1, moved.shape[1]))])
    # The next row is the next day only inside a cold half-year (31 March is followed by 1 October).
    next_day = np.append(np.diff(real.index.to_numpy()).astype("timedelta64[D]").astype(int) == 1, False)
    day_before = ((moved == 0) & (tomorrow == 1) & next_day[:, None]).astype(float)
    fake = (pd.DataFrame(day_before, index=real.index, columns=real.columns)
            .rename_axis(index="day", columns="station").stack().rename("fake").reset_index())
    rows = rows.merge(fake, on=["day", "station"], how="left", validate="m:1")
    rows["fake"] = rows["fake"].fillna(0.0)  # the warm half-year has no restrictions, real or fake
    rows.loc[(rows["P"] == 1) | (rows["eve"] == 1), "fake"] = 0.0  # only where nothing real happened
    return rows


def one_fake(job):
    """The fake effect and whether its 95% range contains zero. Nothing about the real P or eve."""
    name, number, move = job
    known = first.TABLES[name]
    known = known[known["eve"].notna()].reset_index(drop=True)  # the rows of the warning check
    rows = with_fake_day_before(known, int(move))
    result = estimate(rows, *first.WINNERS[name], extra=("fake", "eve"), window=WINDOWS[name],
                      seed=SEED + 1 + first.FAKES + number)
    low, high = np.percentile(result["values"][result["length"]], [2.5, 97.5])
    return name, number, {"move_days": int(move), "fake_days": int(rows["fake"].sum()),
                          "real_days_before": int(rows["eve"].sum()),
                          "fake_effect_percent": round(float(percent(result["weight"])), 3),
                          "window_days": int(result["length"]),
                          # "used": the window used for b, so that results.widening reads it as it is.
                          "ranges": {"used": {"low_percent": round(float(percent(low)), 3),
                                              "high_percent": round(float(percent(high)), 3),
                                              "contains_zero": bool(low <= 0 <= high)}}}


def decide(fakes):
    """The rule of MODEL.md for one pollutant: the window stays; if too narrow, its own widening."""
    covers = sum(f["ranges"]["used"]["contains_zero"] for f in fakes)
    return {"fakes": len(fakes), "contains_zero": covers, "pass_from": first.PASS,
            "windows_seen": sorted({f["window_days"] for f in fakes}), "window_to_use": "used",
            "still_too_narrow": covers < first.PASS,
            "mean_fake_effect_percent": round(float(np.mean([f["fake_effect_percent"] for f in fakes])), 3),
            "mean_fake_days": round(float(np.mean([f["fake_days"] for f in fakes])), 1)}


def main():
    trying = sys.argv[1:2] == ["try"]
    names = ("PM10",) if trying else POLLUTANTS
    count = int(sys.argv[2]) if trying and len(sys.argv) > 2 else 2 if trying else first.FAKES
    processes = int(sys.argv[3]) if trying and len(sys.argv) > 3 else first.PROCESSES
    start()
    jobs = [(name, number, move) for name in names
            for number, move in enumerate(first.moves(first.TABLES[name], count, SEED))]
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
              f" (windows {d['windows_seen']} days); too narrow: {'yes' if d['still_too_narrow'] else 'no'};"
              f" mean fake effect {d['mean_fake_effect_percent']:+.2f}%; {d['mean_fake_days']:.0f} fake days"
              f" (real days before: {fakes[0]['real_days_before']})")
    if trying:
        print("Try only: nothing saved.")
    else:
        OUT.write_text(json.dumps(saved, indent=1) + "\n")
        print(f"Saved in {OUT}")


if __name__ == "__main__":
    main()
