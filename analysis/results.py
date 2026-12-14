"""The results: b, every check, and the contests. Run from the project folder, after table.py:

    .venv/bin/python -I analysis/results.py contest   # prints scores only, never b
    .venv/bin/python -I analysis/results.py weather   # A, B or C; prints scores only, never b
    .venv/bin/python -I analysis/results.py fit       # computes b and saves it, without printing it
    .venv/bin/python -I analysis/results.py show      # prints the last saved result (shows b)

The main model is in main_model.py, how sure we are of b in uncertainty.py.
"""

import json
import subprocess
import sys
from datetime import datetime
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import (FIRST, PROJECT, WEATHERS, contest, design, load, percent,  # noqa: E402
                        solve, sums, within_day)
from uncertainty import REPEATS, SEED, bootstrap, daily_sums, window_length  # noqa: E402

GUESSES = {"PM10": (-15, 15, 75), "PM2.5": (-15, 5, 80), "NO2": (-20, 0, 65)}  # from, to, how sure


def estimate(rows, calendar, past, extra=(), lengths=(), repeats=REPEATS, weather="C", way="B", seed=SEED,
             window=None):
    """Fit the model; return b, its bootstrap values, and what is needed to describe them.

    `way` is A, B or C, as at the top of main_model.py. `window` replaces the window length
    found by the rule, when the test with fake restrictions says so (MODEL.md).
    """
    frame = design(rows, calendar, past, extra, weather, winter=way in "BC")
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
    """How much wider the range should be, from the test with fake restrictions (MODEL.md).

    Only for a pollutant whose range stayed too narrow: 1.96 times the spread (standard
    deviation) of the 150 fake effects, divided by the mean half width of their 95% ranges
    with the window used, both in log10 units. None if the range passed the test.
    """
    decision = part["decision"]
    if not decision["still_too_narrow"]:
        return None
    window = str(decision["window_to_use"])
    log = lambda value: np.log10(1 + np.asarray(value) / 100)
    effects = log([f["fake_effect_percent"] for f in part["each_fake"]])
    halves = (log([f["ranges"][window]["high_percent"] for f in part["each_fake"]])
              - log([f["ranges"][window]["low_percent"] for f in part["each_fake"]])) / 2
    return float(1.96 * effects.std(ddof=1) / halves.mean())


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


def code_version():
    """The commit the code comes from, and whether it had changes not yet committed."""
    def git(*words):
        return subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, text=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD"), bool(git("status", "--porcelain", "analysis"))


def run_fit():
    """Compute b and every check, and save them in a new file; nothing about b is printed."""
    commit, changed = code_version()
    made = datetime.now()
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    # The window for each pollutant, from the test with fake restrictions (MODEL.md).
    fake = json.loads((PROJECT / "analysis" / "fake-restrictions.json").read_text())
    windows = {name: part["decision"]["window_to_use"] for name, part in fake["pollutants"].items()}
    tables, low_floor = load(), load("table-floor-0.37.parquet")
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "repeats": REPEATS, "seed": SEED,
             "way": "B, winter baseline (MODEL.md)", "fake_restrictions_commit": fake["code_commit"],
             "pollutants": {}}
    for name, rows in tables.items():
        combination = winners[name]
        window = None if windows[name] == "rule" else int(windows[name])
        print(f"{name}: calendar {combination[0]}, {combination[1]} ...", flush=True)

        fit = partial(estimate, window=window)  # every fit of this pollutant: the same window
        result = fit(rows, *combination, lengths=(7, 14, 28))
        main = summary(result)
        low, high, sure = GUESSES[name]
        values = percent(result["values"][result["length"]])
        main["guess"] = {"from_percent": low, "to_percent": high, "how_sure_percent": sure,
                         "share_of_values_inside_percent": round(100 * float(np.mean((values >= low) & (values <= high))), 1)}
        main["N_days_by_station"] = int(result["N"][0])
        main["window_from_the_rule_days"] = int(result["rule_length"])
        main["window_from_fake_restrictions"] = windows[name]
        main["sigma_cold"], main["sigma_warm"] = (round(float(v), 4) for v in result["sigma"][::-1])
        factor = widening(fake["pollutants"][name])
        if factor:  # a second, wider range next to the main one, never in its place
            weight, (low_w, high_w) = result["weight"], np.percentile(result["values"][result["length"]], [2.5, 97.5])
            main["widened_by_fake_restrictions"] = {
                "factor": round(factor, 3),
                "low_percent": round(float(percent(weight - factor * (weight - low_w))), 3),
                "high_percent": round(float(percent(weight + factor * (high_w - weight))), 3)}
        checks = {f"windows of {n} days": summary(result, n) for n in (7, 14, 28)}
        checks["same day: one parameter for each day"] = summary(fit(rows, *combination, way="C"))
        checks["only reconstructed weather"] = summary(fit(rows, *combination, weather="A"))
        checks["only days with all the measured weather"] = summary(
            fit(rows[rows["complete"]].reset_index(drop=True), *combination))
        checks["floor of 0.37"] = summary(fit(low_floor[name], *combination))
        if rows["new_instrument"].any():
            checks["without the new instruments"] = summary(
                fit(rows[rows["new_instrument"] == 0].reset_index(drop=True), *combination))
        known = rows[rows["eve"].notna()].reset_index(drop=True)
        warning = summary(fit(known, *combination, extra=("eve",)))
        # The rule of MODEL.md, "Warning check": only a whole 95% range on one side counts.
        warning["alarm"] = ("above zero" if warning["low_percent"] > 0 else
                            "below zero" if warning["high_percent"] < 0 else "none")
        checks["warning check, the day before a restriction starts"] = warning
        saved["pollutants"][name] = {"calendar": combination[0], "past_days": combination[1],
                                     "result": main, "checks": checks}
    RESULTS.mkdir(exist_ok=True)
    file = RESULTS / f"fit-{made:%Y-%m-%d-%H%M}-{commit}{'-changed' if changed else ''}.json"
    file.write_text(json.dumps(saved, indent=2) + "\n")
    print(f"Saved in {file}, not opened. To see it: results.py show")


def run_show():
    """Print a saved result: the file named after `show`, or the newest one."""
    files = [RESULTS / sys.argv[2]] if len(sys.argv) > 2 else sorted(RESULTS.glob("fit-*.json"))
    if not files:
        sys.exit("No saved result yet: run results.py fit first.")
    saved = json.loads(files[-1].read_text())
    print(f"{files[-1].name}: made {saved['made']}, code {saved['code_commit']}"
          f"{' with changes not committed' if saved['code_changed_since_commit'] else ''}")

    def line(label, r):
        print(f"  {label}: {r['effect_percent']:+.1f}%, 95% range {r['low_percent']:+.1f}% to "
              f"{r['high_percent']:+.1f}% ({r['rows']} rows, windows of {r['window_days']} days)")

    for name, part in saved["pollutants"].items():
        r = part["result"]
        print(f"\n{name}: calendar {part['calendar']}, {part['past_days']}; {saved['way']}")
        line("effect of one day of restriction", r)
        g = r["guess"]
        print(f"  the student was {g['how_sure_percent']}% sure of {g['from_percent']}% to {g['to_percent']}%:"
              f" {g['share_of_values_inside_percent']:.0f}% of the values are inside")
        print(f"  N: {r['N_days_by_station']} days by station;"
              f" sigma {r['sigma_cold']:.3f} in the cold half, {r['sigma_warm']:.3f} in the warm one")
        print(f"  windows: {r['window_days']} days (the rule found {r['window_from_the_rule_days']};"
              f" the test with fake restrictions says: {r['window_from_fake_restrictions']})")
        if "widened_by_fake_restrictions" in r:
            w = r["widened_by_fake_restrictions"]
            print(f"  range widened {w['factor']:.2f} times, as the fake restrictions spread:"
                  f" {w['low_percent']:+.1f}% to {w['high_percent']:+.1f}%")
        for label, check in part["checks"].items():
            line("check, " + label, check)
            if "alarm" in check:
                print(f"    alarm (rule of MODEL.md): {check['alarm']}")


if __name__ == "__main__":
    {"contest": run_contest, "weather": run_weather, "fit": run_fit, "show": run_show}[sys.argv[1]]()
