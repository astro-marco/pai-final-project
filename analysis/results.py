"""The results: b, every check, and the contests. Run from the project folder, after table.py:

    .venv/bin/python -I analysis/results.py contest   # prints scores only, never b
    .venv/bin/python -I analysis/results.py weather   # A, B or C; prints scores only, never b
    .venv/bin/python -I analysis/results.py fit       # computes b and saves it, without printing it
    .venv/bin/python -I analysis/results.py fit "the error found"   # a new run, only for an error
    .venv/bin/python -I analysis/results.py show      # lists the runs, prints the one that counts (shows b)
    .venv/bin/python -I analysis/results.py show NAME # prints that file (shows b)

The main model is in main_model.py, how sure we are of b in uncertainty.py.
"""

import hashlib
import json
import platform
import subprocess
import sys
from importlib.metadata import version
from datetime import datetime
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import (FIRST, PROJECT, WEATHERS, contest, design, load, percent,  # noqa: E402
                        solve, sums, within_day)
from uncertainty import DELTA, REPEATS, SEED, bootstrap, compare, daily_sums, window_length  # noqa: E402

GUESSES = {"PM10": (-15, 15, 75), "PM2.5": (-15, 5, 80), "NO2": (-20, 0, 65)}  # from, to, how sure


def estimate(rows, calendar, past, extra=(), lengths=(), repeats=REPEATS, weather="C", way="B", seed=SEED,
             window=None, squares=False):
    """Fit the model; return b, its bootstrap values, and what is needed to describe them.

    `way` is A, B or C, as at the top of main_model.py. `squares` lets the weather bend (MODEL.md,
    "Check with the squares of the weather"). `window` replaces the window length
    found by the rule, when the test with fake restrictions says so (MODEL.md).
    """
    frame = design(rows, calendar, past, extra, weather, winter=way in "BC", squares=squares)
    x, y = frame.to_numpy(), rows["y"].to_numpy()
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - FIRST).dt.days.to_numpy()
    if way == "C":
        x, y = within_day(x, y, day)
    weights, sigma = solve(sums(x, y, cold))
    rule_length, by_station, together = window_length(rows, y - x @ weights, shared=way != "C")
    length = window or rule_length
    daily = daily_sums(x, y, cold, day)
    column = list(frame.columns).index(extra[0]) if extra else 0
    values = {n: bootstrap(daily, n, column, repeats, seed) for n in dict.fromkeys([length, *lengths])}
    return {"weight": weights[column], "sigma": sigma, "length": length, "rule_length": rule_length,
            "N": (by_station, together),
            "values": values, "rows": len(rows), "weights": pd.Series(weights, index=frame.columns)}


def summary(result, length=None):
    """b in %, its 95% range and what they come from, ready to be saved."""
    length = length or result["length"]
    values = percent(result["values"][length])
    low, high = np.percentile(values, [2.5, 97.5])
    return {"effect_percent": round(float(percent(result["weight"])), 3),
            "low_percent": round(float(low), 3), "high_percent": round(float(high), 3),
            "rows": int(result["rows"]), "window_days": int(length)}


def widening(part):
    """How much wider the range should be, from a test with fake restrictions (MODEL.md).

    1.96 times the spread (standard deviation) of the 150 fake effects, divided by the mean
    half width of their 95% ranges with the window used, both in log10 units. Never below 1:
    a range is never made narrower.
    """
    window = part["decision"]["window_to_use"]
    if window == "rule":  # the rule found the same window for all the fakes
        (window,) = part["decision"]["rule_windows_seen"]
    window = str(window)
    log = lambda value: np.log10(1 + np.asarray(value) / 100)
    effects = log([f["fake_effect_percent"] for f in part["each_fake"]])
    halves = (log([f["ranges"][window]["high_percent"] for f in part["each_fake"]])
              - log([f["ranges"][window]["low_percent"] for f in part["each_fake"]])) / 2
    return max(1.0, float(1.96 * effects.std(ddof=1) / halves.mean()))


def widened(result, factor):
    """The 95% range widened around the weight by `factor`, in log10 units (MODEL.md)."""
    weight = result["weight"]
    low, high = np.percentile(result["values"][result["length"]], [2.5, 97.5])
    return {"factor": round(factor, 3),
            "low_percent": round(float(percent(weight - factor * (weight - low))), 3),
            "high_percent": round(float(percent(weight + factor * (high - weight))), 3)}


def judge(wide, low, high):
    """Where the writeup's range lies compared with the student's guess (MODEL.md)."""
    if low <= wide["low_percent"] and wide["high_percent"] <= high:
        return "all inside"
    if wide["high_percent"] < low or wide["low_percent"] > high:
        return "all outside"
    return "partly inside"


def run_contest():
    winners = {}
    for name, rows in load().items():
        scores, count = contest(rows)
        print(f"{name}: mean score per row on 2024-25 ({count} rows), higher is better")
        for (calendar, past), value in sorted(scores.items(), key=lambda item: -item[1]):
            print(f"  {value:.5f}  calendar {calendar}, {past}")
        winners[name] = max(scores, key=scores.get)
    (PROJECT / "analysis" / "contest.json").write_text(json.dumps(winners, indent=2) + "\n")


def run_weather():
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    for name, rows in load().items():
        scores, count = contest(rows, [(*winners[name], version) for version in WEATHERS])
        print(f"{name}: mean score per row on 2024-25 ({count} rows), higher is better")
        for entrant, value in sorted(scores.items(), key=lambda item: -item[1]):
            print(f"  {value:.5f}  weather {entrant[2]}")


RESULTS = PROJECT / "analysis" / "results"
DATA_FILES = ("table.parquet", "table-floor-0.37.parquet", "measured-weather.parquet")


def code_version():
    """The commit the code comes from, and whether it had changes not yet committed.

    The saved results are not counted as changes (audit of 2026-12-16): without this, every
    run after the first one would be named "-changed".
    """
    def git(*words):
        return subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, text=True).stdout.strip()
    return (git("rev-parse", "--short", "HEAD"),
            bool(git("status", "--porcelain", "--", "analysis", ":(exclude)analysis/results")))


def data_used():
    """What a run was made with (audit of 2026-12-16): data/ is not in git, so each data file
    gets a fingerprint (sha256), and the versions of Python and of the packages are kept."""
    return {"data_sha256": {name: hashlib.sha256((PROJECT / "data" / name).read_bytes()).hexdigest()
                            for name in DATA_FILES},
            "python": platform.python_version(),
            **{package: version(package) for package in ("numpy", "pandas", "pyarrow")}}


def new_run(kind, command):
    """Before a run: the version of the code, and the reason for it if a run was already saved.

    The rule of MODEL.md ("Saving the result"): the first run made with committed code counts;
    a new one is made only for an error in the program, and the reason is saved with it.
    """
    commit, changed = code_version()
    earlier = sorted(RESULTS.glob(f"{kind}-*.json"))
    reason = " ".join(sys.argv[2:]).strip() or None
    if earlier and not reason:
        sys.exit(f"A run is already saved ({len(earlier)} file(s), for example {earlier[0].name}). A new one is"
                 f' made only for an error in the program: {command} "the error found". Nothing was computed.')
    return commit, changed, reason


def save(kind, saved, made, commit, changed):
    """Write a run in a new file; a file that exists is never overwritten."""
    text = json.dumps(saved, indent=2) + "\n"  # first, so that a failure leaves no empty file behind
    RESULTS.mkdir(exist_ok=True)
    stem = f"{kind}-{made:%Y-%m-%d-%H%M}-{commit}{'-changed' if changed else ''}"
    for count in range(1, 1000):
        file = RESULTS / f"{stem}{f'-{count}' if count > 1 else ''}.json"
        try:
            with open(file, "x") as out:
                out.write(text)
            return file
        except FileExistsError:
            pass
    sys.exit(f"Could not find a free name for {stem}")


def saved_runs(kind):
    """List every saved run, oldest first, and mark the one the rule names; return its file and content.

    Without a name after `show`, the one that counts is printed: the first made with committed
    code. If there is none, the newest, with a warning that it does not count.
    """
    found = []
    for file in RESULTS.glob(f"{kind}-*.json"):
        saved = json.loads(file.read_text())
        found.append((saved["made"], file.stat().st_mtime, file, saved))
    if not found:
        return None, None
    found.sort(key=lambda run: run[:2])
    counts = next((run for run in found if not run[3]["code_changed_since_commit"]), None)
    print("Saved runs, oldest first:")
    for run in found:
        print(f"  {run[2].name}: " + ("the first with committed code, the one that counts (MODEL.md)" if run is counts else
                                     "code with changes not committed: does not count"
                                     if run[3]["code_changed_since_commit"] else
                                     "a new run for an error: the PDF gives it too, with the reason"))
        if run[3].get("reason_for_a_new_run"):
            print(f"    reason: {run[3]['reason_for_a_new_run']}")
    if len(sys.argv) > 2:
        file = RESULTS / sys.argv[2]
        return file, json.loads(file.read_text())
    if counts is None:
        print("  None was made with committed code, so none counts: the newest is printed.")
    run = counts or found[-1]
    return run[2], run[3]


def run_fit():
    """Compute b and every check, and save them in a new file; nothing about b is printed."""
    commit, changed, reason = new_run("fit", "results.py fit")
    made = datetime.now()
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    # The window for each pollutant, from the test with fake restrictions (MODEL.md).
    fake = json.loads((PROJECT / "analysis" / "fake-restrictions.json").read_text())
    windows = {name: part["decision"]["window_to_use"] for name, part in fake["pollutants"].items()}
    # The same test for the warning check (MODEL.md, "Is the range of the day before as wide as it should be?").
    days_before = json.loads((PROJECT / "analysis" / "fake-day-before.json").read_text())
    tables, low_floor = load(), load("table-floor-0.37.parquet")
    for name, rows in tables.items():  # the same rows in the same order, so the floor can be counted
        assert low_floor[name][["station", "day"]].equals(rows[["station", "day"]])
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "reason_for_a_new_run": reason, "made_with": data_used(),
             "repeats": REPEATS, "seed": SEED, "margin_points": DELTA,
             "way": "B, winter baseline (MODEL.md)", "fake_restrictions_commit": fake["code_commit"],
             "fake_days_before_commit": days_before["code_commit"],
             "pollutants": {}}
    for name, rows in tables.items():
        combination = winners[name]
        window = None if windows[name] == "rule" else int(windows[name])
        print(f"{name}: calendar {combination[0]}, {combination[1]} ...", flush=True)

        fit = partial(estimate, window=window)  # every fit of this pollutant: the same window
        result = fit(rows, *combination, lengths=(7, 14, 28))
        main = summary(result)
        main["N_days_by_station"] = int(result["N"][0])
        main["N_days_all_stations_together"] = int(result["N"][1])
        # If N is over 56, the writeup says that the model leaves a slow pattern unexplained (MODEL.md).
        main["N_over_56"] = bool(max(result["N"]) > 56)
        # How many rows the floor of 1 µg/m³ touched (MODEL.md, "Data cleaning rules"). The two tables
        # also differ in the past days of the rows after them, which are not counted here.
        main["rows_raised_to_1"] = int((rows["y"] != low_floor[name]["y"]).sum())
        main["window_from_the_rule_days"] = int(result["rule_length"])
        main["window_from_fake_restrictions"] = windows[name]
        main["sigma_cold"], main["sigma_warm"] = (round(float(v), 4) for v in result["sigma"][::-1])
        # The range of the writeup, for all three pollutants, whether or not the range passed the
        # test (decided by the student on 2026-12-19). The one before widening stays in the file.
        main["widened_by_fake_restrictions"] = widened(result, widening(fake["pollutants"][name]))
        low, high, sure = GUESSES[name]
        main["guess"] = {"from_percent": low, "to_percent": high, "how_sure_percent": sure,
                         "the_range_is": judge(main["widened_by_fake_restrictions"], low, high)}
        checks = {f"windows of {n} days": summary(result, n) for n in (7, 14, 28)}
        checks["same day: one parameter for each day"] = summary(fit(rows, *combination, way="C"))
        # The same rows, windows and seed, so the two b are compared copy by copy (MODEL.md).
        bent = fit(rows, *combination, squares=True, window=result["length"])
        checks["with the squares of the weather"] = {
            **summary(bent), **compare(result["weight"], result["values"][result["length"]],
                                       bent["weight"], bent["values"][result["length"]])}
        checks["only reconstructed weather"] = summary(fit(rows, *combination, weather="A"))
        checks["only days with all the measured weather"] = summary(
            fit(rows[rows["complete"]].reset_index(drop=True), *combination))
        checks["floor of 0.37"] = summary(fit(low_floor[name], *combination))
        if rows["new_instrument"].any():
            checks["without the new instruments"] = summary(
                fit(rows[rows["new_instrument"] == 0].reset_index(drop=True), *combination))
        known = rows[rows["eve"].notna()].reset_index(drop=True)
        day_before = fit(known, *combination, extra=("eve",))
        warning = summary(day_before)
        # If the test with fake days before found this range too narrow, the alarm is decided only
        # by the range widened by that test's own factor (decided by the student on 2026-12-17).
        too_narrow = days_before["pollutants"][name]["decision"]["still_too_narrow"]
        if too_narrow:
            day_before_factor = widening(days_before["pollutants"][name])
            warning["widened_by_fake_days_before"] = widened(day_before, day_before_factor)
        used = warning.get("widened_by_fake_days_before", warning)
        # The rule of MODEL.md, "Warning check": only a whole range on one side counts.
        warning["alarm"] = ("above zero" if used["low_percent"] > 0 else
                            "below zero" if used["high_percent"] < 0 else "none")
        warning["alarm_decided_by"] = "the widened range" if too_narrow else "the 95% range"
        # The windows the test with fake days before measured; show warns if this one is not among them.
        warning["windows_tested_by_fake_days_before"] = days_before["pollutants"][name]["decision"]["windows_seen"]
        checks["warning check, the day before a restriction starts"] = warning
        saved["pollutants"][name] = {"calendar": combination[0], "past_days": combination[1],
                                     "result": main, "checks": checks}
    file = save("fit", saved, made, commit, changed)
    print(f"Saved in {file}, not opened. To see it: results.py show")


def days(n):
    """N as the writeup gives it: window_length in uncertainty.py stops looking at 120 days."""
    return "120 or more" if n >= 120 else str(n)


def run_show():
    """List the saved runs and print one: the file named after `show`, or the one that counts."""
    file, saved = saved_runs("fit")
    if file is None:
        sys.exit("No saved result yet: run results.py fit first.")
    print(f"\n{file.name}: made {saved['made']}, code {saved['code_commit']}"
          f"{' with changes not committed' if saved['code_changed_since_commit'] else ''}")

    def line(label, r):
        print(f"  {label}: {r['effect_percent']:+.1f}%, 95% range {r['low_percent']:+.1f}% to "
              f"{r['high_percent']:+.1f}% ({r['rows']} rows, windows of {r['window_days']} days)")

    for name, part in saved["pollutants"].items():
        r = part["result"]
        print(f"\n{name}: calendar {part['calendar']}, {part['past_days']}; {saved['way']}")
        w = r["widened_by_fake_restrictions"]
        line("days with restrictions against what the model expected", {**r, "low_percent": w["low_percent"], "high_percent": w["high_percent"]})
        print(f"    the range of the writeup: widened {w['factor']:.3f} times, as the fake restrictions spread"
              f" (before widening, for GitHub: {r['low_percent']:+.1f}% to {r['high_percent']:+.1f}%)")
        g = r["guess"]
        print(f"  the student was {g['how_sure_percent']}% sure of {g['from_percent']}% to {g['to_percent']}%:"
              f" the range of the writeup is {g['the_range_is']}")
        print(f"  N: {days(r['N_days_by_station'])} days by station, {days(r['N_days_all_stations_together'])} from all"
              f" stations together" + ("; over 56: the writeup says the model leaves a slow pattern unexplained"
                                       if r["N_over_56"] else ""))
        print(f"  sigma {r['sigma_cold']:.3f} in the cold half, {r['sigma_warm']:.3f} in the warm one;"
              f" rows raised to 1 µg/m³: {r['rows_raised_to_1']}")
        print(f"  windows: {r['window_days']} days (the rule found {r['window_from_the_rule_days']};"
              f" the test with fake restrictions says: {r['window_from_fake_restrictions']})")
        print("  the checks below: their ranges are not widened, so compare them with the one before widening")
        for label, check in part["checks"].items():
            line("check, " + label, check)
            if "verdict" in check:
                print(f"    against the main model: {check['verdict']} (difference {check['difference_points']:+.2f} points,"
                      f" window {check['difference_low_points']:+.2f} to {check['difference_high_points']:+.2f},"
                      f" p {check['equality_p_value']:.3f}; the margin is {saved['margin_points']:g} point,"
                      f" close from {check['smallest_delta_for_close']:.2f})")
            if "widened_by_fake_days_before" in check:
                w = check["widened_by_fake_days_before"]
                print(f"    range widened {w['factor']:.2f} times, as the fake days before spread:"
                      f" {w['low_percent']:+.1f}% to {w['high_percent']:+.1f}%")
            if "alarm" in check:
                print(f"    alarm (rule of MODEL.md, decided by {check['alarm_decided_by']}): {check['alarm']}")
                tested = check["windows_tested_by_fake_days_before"]
                if check["window_days"] not in tested:
                    print(f"    WARNING: windows of {check['window_days']} days, but the test with fake days before"
                          f" measured {tested}: the writeup must say so (MODEL.md)")


if __name__ == "__main__":
    {"contest": run_contest, "weather": run_weather, "fit": run_fit, "show": run_show}[sys.argv[1]]()
