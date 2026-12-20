"""The final test of MODEL.md ("The final test"): the main model on the locked test year, opened once.

    .venv/bin/python -I analysis/final_test.py simulate   # tries everything on SIMULATED pollution
    .venv/bin/python -I analysis/final_test.py run        # OPENS THE TEST: once, when the student says so
    .venv/bin/python -I analysis/final_test.py show       # prints the saved test

The parameters come from the training years only (2021-07-01 to 2025-06-30). On each row of
2025-26 the model gives an expected value and a sigma, and from these a chance of going over
each daily threshold. The test does not check b.
"""

import hashlib
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import CONTEST_DAY, LOCK, PASTS, PROJECT, design, load, score, solve, sums  # noqa: E402
from results import RESULTS, data_used, new_run, save, saved_runs  # noqa: E402

LOCK_FILE = PROJECT / "analysis" / "locked-test-set.json"

THRESHOLDS = {"PM10": (50, 45), "PM2.5": (25, 15), "NO2": (50, 25)}  # µg/m³, MODEL.md
# PM10 and PM2.5 are published as whole numbers, so "over 50" means 50.5 or more before rounding.
# The chance is computed from there (the student's choice, 2026-12-20, before opening the test).
ROUNDING = {"PM10": 0.5, "PM2.5": 0.5, "NO2": 0}
SMALLEST_GROUP = 100  # rows
HALVES = {"all the year": (0, 1), "October to March": (1,), "April to September": (0,)}


# ------------------------------------------------------- the two models

def reference_columns(past, pollutant):
    """The student's simpler model: P, temperature, rain and the past days, besides the baselines."""
    names = PASTS[past]
    if pollutant != "PM10":
        names = names + ["pm10_" + name for name in names]
    return ["P", "temperature", "rain", *names]


def predict(train, test, combination, reference=False):
    """Expected value and sigma of every row (training first), with the parameters found on `train` only.

    The columns of the two tables are built together only to have the same columns in the same
    order; the parameters are found on the training rows, and the pollution of `test` is not used.
    """
    rows = pd.concat([train, test], ignore_index=True, join="inner")
    frame = design(rows, *combination, winter=not reference)
    if reference:
        keep = reference_columns(combination[1], rows["pollutant"].iloc[0])
        frame = frame[[c for c in frame if c in keep or c.startswith("baseline_")]]
    x, cold, n = frame.to_numpy(), rows["cold_half"].to_numpy(), len(train)
    weights, sigma = solve(sums(x[:n], train["y"].to_numpy(), cold[:n]))
    return x @ weights, sigma[cold]


# --------------------------------------------------------- calibration

def chance_over(threshold, expected, sigma):
    """The model's chance that the day's mean is over the threshold."""
    z = (np.log10(threshold) - expected) / sigma
    return np.array([0.5 * math.erfc(value / math.sqrt(2)) for value in z])


def calibration(chance, over):
    """The groups of predicted chance and the average gap (MODEL.md).

    A group with fewer than 100 rows joins its neighbour: the one with fewer rows, if it has two
    (technical default of the AI, before opening the test).
    """
    place = np.minimum((chance * 10).astype(int), 9)
    groups = [[g, g, place == g] for g in range(10) if (place == g).any()]
    while len(groups) > 1 and min(g[2].sum() for g in groups) < SMALLEST_GROUP:
        i = next(k for k, g in enumerate(groups) if g[2].sum() < SMALLEST_GROUP)
        near = [k for k in (i - 1, i + 1) if 0 <= k < len(groups)]
        j = min(near, key=lambda k: groups[k][2].sum())
        a, b = sorted((i, j))
        groups[a:b + 1] = [[groups[a][0], groups[b][1], groups[a][2] | groups[b][2]]]
    table = [{"from_percent": 10 * a, "to_percent": 10 * b + 10, "rows": int(rows.sum()),
              "mean_chance": round(float(chance[rows].mean()), 4),
              "share_over": round(float(over[rows].mean()), 4)} for a, b, rows in groups]
    gaps = [abs(g["mean_chance"] - g["share_over"]) for g in table]
    return {"average_gap": round(float(np.mean(gaps)), 4), "groups": table}


# ------------------------------------------------------------ the test

def evaluate(train, test, combination):
    """Everything the final test computes for one pollutant."""
    name, n = train["pollutant"].iloc[0], len(train)
    y, cold = np.r_[train["y"], test["y"]], test["cold_half"].to_numpy()
    result = {"rows_training": n, "rows_test": len(test), "stations_test": int(test["station"].nunique())}
    for label, reference in (("main_model", False), ("reference_model", True)):
        expected, sigma = predict(train, test, combination, reference)
        each = score(y - expected, sigma)
        result[label] = {"score_training": round(float(each[:n].mean()), 5),
                         "score_test": round(float(each[n:].mean()), 5),
                         # How far the typical prediction is, and whether it leans to one side.
                         "mean_error_test": round(float((y - expected)[n:].mean()), 5),
                         "spread_of_errors_test": round(float((y - expected)[n:].std()), 5),
                         "sigma_warm_cold": [round(float(sigma[np.r_[train["cold_half"], cold] == h][0]), 5)
                                             for h in (0, 1)]}
        if not reference:
            ahead, sigma_ahead = expected[n:], sigma[n:]
    result["calibration"] = {}
    for threshold in THRESHOLDS[name]:
        line = threshold + ROUNDING[name]
        chance = chance_over(line, ahead, sigma_ahead)
        over = test["y"].to_numpy() > np.log10(line)
        result["calibration"][str(threshold)] = {
            "days_over_percent": round(100 * float(over.mean()), 2),
            **{label: calibration(chance[np.isin(cold, half)], over[np.isin(cold, half)])
               for label, half in HALVES.items()}}
    return result


def check_training(trains, winners):
    """The model tested must be the one of the first run: the same training rows and the same sigmas.

    It reads the training years only, so it runs before the test is opened (audit of 2026-12-20).
    """
    first = min((json.loads(file.read_text()) for file in RESULTS.glob("fit-*.json")), key=lambda r: r["made"])
    for name, train in trains.items():
        main = first["pollutants"][name]["result"]
        x = design(train, *winners[name], winter=True).to_numpy()
        _, sigma = solve(sums(x, train["y"].to_numpy(), train["cold_half"].to_numpy()))
        if len(train) != main["rows"] or not np.allclose(sigma, [main["sigma_warm"], main["sigma_cold"]], atol=6e-5):
            sys.exit(f"{name}: the model is not the one of the first run. The test was not opened.")


def run():
    """Open the locked test year, once. The opening is written down before the year is read."""
    commit, changed, reason = new_run("final-test", "final_test.py run")
    if changed:
        sys.exit("The code has changes not yet committed: commit it first. The test was not opened.")
    if LOCK["opened"] and not reason:
        sys.exit(f"The test was already opened on {LOCK['opened']}, and stopped before saving a result. Opening it"
                 ' again needs the reason: final_test.py run "what went wrong". Nothing was read.')
    from final_table import TEST_FOLDER, make  # only here: nothing else reads the test year
    made = datetime.now()
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    trains = load()
    check_training(trains, winners)
    LOCK_FILE.write_text(LOCK_FILE.read_text().replace('"opened": false', f'"opened": "{made:%Y-%m-%d %H:%M}"'))
    tests = make(LOCK["locked_test"], TEST_FOLDER, TEST_FOLDER)
    file = TEST_FOLDER / "table.parquet"
    pd.concat(tests.values(), ignore_index=True).to_parquet(file, index=False)
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "reason_for_a_new_run": reason, "made_with": data_used(),
             "test_table_sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
             "test": LOCK["locked_test"], "pollutants": {}}
    for name, train in trains.items():
        saved["pollutants"][name] = evaluate(train, tests[name], winners[name])
    file = save("final-test", saved, made, commit, changed)
    print(f"The test was opened. Saved in {file}. To see it: final_test.py show")


def show():
    file, saved = saved_runs("final-test")
    if file is None:
        sys.exit("The test has not been opened yet.")
    describe(saved["pollutants"])


def describe(parts):
    for name, part in parts.items():
        main, reference = part["main_model"], part["reference_model"]
        print(f"\n{name}: {part['rows_test']} rows of {part['stations_test']} stations; higher scores are better")
        print(f"  main model: {main['score_test']:.4f} on the test year, {main['score_training']:.4f} on training")
        print(f"  reference model: {reference['score_test']:.4f} on the test year, {reference['score_training']:.4f}"
              f" on training")
        print(f"  errors of the main model on the test year: mean {main['mean_error_test']:+.3f}, spread"
              f" {main['spread_of_errors_test']:.3f} (sigma {main['sigma_warm_cold'][1]:.3f} in the cold half,"
              f" {main['sigma_warm_cold'][0]:.3f} in the warm one)")
        for threshold, found in part["calibration"].items():
            gaps = ", ".join(f"{label} {found[label]['average_gap']:.3f}" for label in HALVES)
            print(f"  over {threshold} µg/m³ ({found['days_over_percent']:.1f}% of the rows), average gap: {gaps}")


# ------------------------------------------------- the trial on made-up data

def simulate():
    """Try everything on SIMULATED pollution, with 2024-25 in the place of the test year.

    The real columns (weather, calendar, past days, restrictions) are kept and the pollution of
    each day is made up from the model itself, with b = -5%. The real pollution of the day is
    used only to find weights of a realistic size, never printed.

    Rules, fixed before the first run (2026-12-20), for each pollutant:
      (1) a year like the model says: the score on new data is within 0.005 of the score of the
          true model, and every average gap over the whole year is below 0.04;
      (2) a year with noise 1.5 times as large: the score is lower and every average gap larger;
      (3) the main model has a higher score than the reference model;
      (4) nothing is learned from the test year: with other pollution in it, and with half of
          its rows, the predictions for the remaining rows do not change.
    """
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    failed = 0
    for number, (name, rows) in enumerate(load().items()):
        random = np.random.default_rng([2026, 12, 20, number])
        before = rows["day"] < CONTEST_DAY
        known = rows["baseline"].isin(rows.loc[before, "baseline"])
        rows, before = rows[known].reset_index(drop=True), before[known].to_numpy()
        frame, cold = design(rows, *winners[name], winter=True), rows["cold_half"].to_numpy()
        x = frame.to_numpy()
        weights, sigma = solve(sums(x[before], rows["y"].to_numpy()[before], cold[before]))
        weights[0] = np.log10(0.95)
        expected = x @ weights
        noise = random.normal(0, sigma[cold])
        found = {}
        for label, size in (("a year like the model says", 1.0), ("a noisier year", 1.5)):
            y = expected + noise * np.where(before, 1.0, size)
            made_up = rows.assign(y=y)
            train, test = made_up[before].reset_index(drop=True), made_up[~before].reset_index(drop=True)
            found[label] = evaluate(train, test, winners[name])
            if size == 1.0:
                truth = score((y - expected)[~before], sigma[cold[~before]]).mean()
                full, _ = predict(train, test, winners[name])
                half = test.iloc[::2].assign(y=random.normal(0, 9, len(test.iloc[::2])))
                other, _ = predict(train, half.reset_index(drop=True), winners[name])
                moved = np.abs(full[len(train):][::2] - other[len(train):]).max()
        print("\nSIMULATED pollution:", end="")
        describe({name: found["a year like the model says"]})
        good, noisy = found.values()
        gaps = [[part["calibration"][t]["all the year"]["average_gap"] for t in part["calibration"]] for part in (good, noisy)]
        print(f"  a noisier year: score {noisy['main_model']['score_test']:.4f}, average gaps {gaps[1]}")
        rules = {f"score {good['main_model']['score_test']:.4f}, the true model {truth:.4f}":
                 abs(good["main_model"]["score_test"] - truth) < 0.005,
                 f"average gaps {gaps[0]} below 0.04": max(gaps[0]) < 0.04,
                 "a noisier year has a lower score and larger gaps":
                 noisy["main_model"]["score_test"] < good["main_model"]["score_test"]
                 and all(b > a for a, b in zip(*gaps)),
                 "the main model beats the reference":
                 good["main_model"]["score_test"] > good["reference_model"]["score_test"],
                 f"nothing learned from the test year (predictions move by {moved:.1e})": moved < 1e-6}
        for text, ok in rules.items():
            print(("  passed: " if ok else "  FAILED: ") + text)
            failed += not ok
    print("\nAll passed." if not failed else f"\n{failed} FAILED.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    {"simulate": simulate, "run": run, "show": show}[sys.argv[1]]()
