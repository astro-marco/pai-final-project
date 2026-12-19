"""Check with the forecasts of Copernicus (MODEL.md, "Check with the forecasts of Copernicus").

    .venv/bin/python -I analysis/check_forecasts.py files   # what the downloaded files cover; no pollution, no b
    .venv/bin/python -I analysis/check_forecasts.py fit     # the check; saved without printing it
    .venv/bin/python -I analysis/check_forecasts.py fit "the error found"   # a new run, only for an error
    .venv/bin/python -I analysis/check_forecasts.py show    # prints the saved check (shows b)

If our model also sees a forecast that contains emissions and chemistry, does b change?
The files are the zips downloaded by the student, in data/raw/copernicus/forecasts/.
The test with SIMULATED pollution and forecasts is in test_forecasts.py.
"""

import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import CONTEST_DAY, DATA, FIRST, LAST, PROJECT, design, load, percent, score, solve, sums  # noqa: E402
from results import RESULTS, data_used, new_run, save, saved_runs  # noqa: E402
from uncertainty import DELTA, REPEATS, SEED, bootstrap, compare, daily_sums  # noqa: E402

FOLDER = DATA / "raw" / "copernicus" / "forecasts"
LEADS = np.arange(24, 48, 3)  # hours after the forecast was made: 00:00 to 21:00 GMT of the day after
NAMES = {"pm10": "PM10", "pm2p5": "PM2.5", "no2": "NO2"}  # Copernicus's names and ours
# The days the system was changed. The forecast we use is made at 00:00, before the change of that
# day, so the new version starts with the forecast made on the day after.
CHANGES = pd.to_datetime(["2021-10-12", "2023-06-27", "2024-11-12"])


# ------------------------------------------------------------- the forecasts

def read_files():
    """For each pollutant, log10 of the forecast mean of each day (rows) at each station (columns)."""
    stations = pd.read_csv(DATA / "stations.csv")
    parts = {name: [] for name in NAMES.values()}
    for path in sorted(FOLDER.glob("*.zip")):
        with zipfile.ZipFile(path) as archive:
            for member in archive.namelist():
                with h5py.File(io.BytesIO(archive.read(member))) as file:
                    made = pd.to_datetime(file["forecast_reference_time"][:], unit="s")
                    day = made + pd.Timedelta(days=1)
                    if day.max() > LAST:
                        sys.exit(f"{path.name} has forecasts for days of the locked test set: not read.")
                    assert (made.hour == 0).all() and np.array_equal(file["forecast_period"][:], LEADS), path
                    latitudes, longitudes = file["latitude"][:], file["longitude"][:]
                    # The nearest cell of the grid, which is regular in degrees.
                    row = np.abs(latitudes[:, None] - stations["latitude"].to_numpy()).argmin(axis=0)
                    column = np.abs(longitudes[:, None] - stations["longitude"].to_numpy()).argmin(axis=0)
                    for variable in NAMES.keys() & file.keys():
                        values = file[variable][:]
                        if values.ndim == 5:  # NO2 also has the height: only the level near the ground
                            assert np.array_equal(file["model_level"][:], [137]), path
                            values = values[:, :, 0]
                        assert values.shape == (len(LEADS), len(day), len(latitudes), len(longitudes)), path
                        mean = values[:, :, row, column].astype(float).mean(axis=0)
                        parts[NAMES[variable]].append(
                            pd.DataFrame(np.log10(mean), index=day, columns=stations["station"]))
    tables = {name: pd.concat(some).sort_index() for name, some in parts.items() if some}
    for name, table in tables.items():
        assert table.index.is_unique, f"{name}: the same day is in two files"
        assert np.isfinite(table.to_numpy()).all(), f"{name}: values missing"
    return tables


def version(day):
    """The version of the system (0, 1, 2, 3) that made the forecast for each day."""
    made = pd.DatetimeIndex(day) - pd.Timedelta(days=1)
    return np.searchsorted(CHANGES, made, side="left")


def columns_for(pollutant):
    """Its own forecast, and for PM2.5 and NO2 also that of PM10 (the student's choice)."""
    return [f"forecast_{name}" for name in dict.fromkeys([pollutant, "PM10"])]


def add(rows, tables):
    """The rows of one pollutant with its forecasts and the version of the system."""
    rows = rows.copy()
    for column in columns_for(rows["pollutant"].iloc[0]):
        table = tables[column.removeprefix("forecast_")]
        rows[column] = table.stack().reindex(pd.MultiIndex.from_frame(rows[["day", "station"]])).to_numpy()
        assert rows[column].notna().all(), f"{column}: some days have no forecast"
    return rows.assign(version=version(rows["day"]))


def without_levels(rows, combination, column):
    """The forecast without the level of each version of the system, with mean zero.

    The forecast is predicted from the weather, the calendar, the baselines and one yes/no for
    each version, and the weights of these last ones are taken away. The restrictions (P) and
    the past days, which are measured pollution, are left out.
    """
    frame = design(rows, *combination, winter=True)
    frame = frame[[c for c in frame if c != "P" and not c.startswith(("past_", "pm10_past_"))]]
    versions = pd.get_dummies(rows["version"], prefix="version", drop_first=True, dtype=float)
    x = np.hstack([versions.to_numpy(), frame.to_numpy()])
    weights, _ = solve(sums(x, rows[column].to_numpy(), rows["cold_half"].to_numpy()))
    levels = versions.to_numpy() @ weights[:versions.shape[1]]
    return rows[column] - levels - (rows[column] - levels).mean()


# ----------------------------------------------------------------- the check

def weight_of_p(rows, combination, window, extra=(), target="y"):
    """The weight of P when `target` is predicted with the main model's columns, and its bootstrap values."""
    x, y = design(rows, *combination, extra=extra, winter=True).to_numpy(), rows[target].to_numpy()
    cold, day = rows["cold_half"].to_numpy(), (rows["day"] - FIRST).dt.days.to_numpy()
    weight = solve(sums(x, y, cold))[0][0]
    return weight, bootstrap(daily_sums(x, y, cold, day), window, 0, REPEATS, SEED)


def score_2024_25(rows, combination, extra=()):
    """The mean score per row on 2024-25 when fitted on the three seasons before (as main_model.contest)."""
    before = rows["day"] < CONTEST_DAY
    known = rows["baseline"].isin(rows.loc[before, "baseline"])
    rows, before = rows[known], before[known].to_numpy()
    x, y = design(rows, *combination, extra=extra, winter=True).to_numpy(), rows["y"].to_numpy()
    cold = rows["cold_half"].to_numpy()
    weights, sigma = solve(sums(x[before], y[before], cold[before]))
    return float(score(y[~before] - x[~before] @ weights, sigma[cold[~before]]).mean())


def described(weight, values):
    low, high = np.percentile(percent(values), [2.5, 97.5])
    return {"effect_percent": round(float(percent(weight)), 3),
            "low_percent": round(float(low), 3), "high_percent": round(float(high), 3)}


def check(rows, combination, window):
    """The two questions and the check for one pollutant; `rows` come from add()."""
    extra = columns_for(rows["pollutant"].iloc[0])
    rows = rows.assign(**{column: without_levels(rows, combination, column) for column in extra})
    scores = [score_2024_25(rows, combination), score_2024_25(rows, combination, extra)]
    # Question 2: how much higher (in %) each forecast is on days with a restriction than the
    # main model's other columns would say.
    higher = {column: described(*weight_of_p(rows, combination, window, target=column)) for column in extra}
    main = weight_of_p(rows, combination, window)
    seen = weight_of_p(rows, combination, window, extra)
    return {"question_1_score_without_and_with": [round(value, 5) for value in scores],
            "question_1_yes": scores[1] > scores[0],
            "question_2_forecast_higher_on_days_with_P": higher,
            "question_2_yes": any(part["low_percent"] > 0 for part in higher.values()),
            "main_model": described(*main), "with_the_forecasts": described(*seen),
            "main_against_with_the_forecasts": compare(*main, *seen),
            "rows": len(rows), "window_days": window}


# -------------------------------------------------------------- the commands

def run_files():
    everyday = pd.date_range(FIRST, LAST)
    tables = read_files()
    for name in NAMES.values():
        days = tables[name].index if name in tables else pd.DatetimeIndex([])
        missing = everyday.difference(days)
        print(f"{name}: forecasts for {len(days)} of the {len(everyday)} days of training"
              + (f"; missing {len(missing)}, from {missing[0]:%Y-%m-%d} to {missing[-1]:%Y-%m-%d}"
                 if len(missing) else "; none missing"))


def run_fit():
    commit, changed, reason = new_run("forecasts", "check_forecasts.py fit")
    made = datetime.now()
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    first = min((json.loads(file.read_text()) for file in RESULTS.glob("fit-*.json")), key=lambda run: run["made"])
    tables = read_files()
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "reason_for_a_new_run": reason, "made_with": data_used(),
             "forecast_files_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                       for path in sorted(FOLDER.glob("*.zip"))},
             "repeats": REPEATS, "seed": SEED, "margin_points": DELTA, "pollutants": {}}
    for name, rows in load().items():
        print(f"{name} ...", flush=True)
        main = first["pollutants"][name]["result"]
        part = check(add(rows, tables), winners[name], main["window_days"])
        # The main model must be the one of the first run: same b, same range, same rows.
        assert all(part["main_model"][key] == main[key] for key in part["main_model"]), "not the main model"
        assert part["rows"] == main["rows"]
        saved["pollutants"][name] = part
    file = save("forecasts", saved, made, commit, changed)
    print(f"Saved in {file}, not opened. To see it: check_forecasts.py show")


def run_show():
    file, saved = saved_runs("forecasts")
    if file is None:
        sys.exit("No saved check yet: run check_forecasts.py fit first.")
    print(f"\n{file.name}: made {saved['made']}, code {saved['code_commit']}")
    line = lambda part: f"{part['effect_percent']:+.1f}%, 95% range {part['low_percent']:+.1f}% to {part['high_percent']:+.1f}%"
    for name, part in saved["pollutants"].items():
        without, with_ = part["question_1_score_without_and_with"]
        found = part["main_against_with_the_forecasts"]
        print(f"\n{name} ({part['rows']} rows, windows of {part['window_days']} days; ranges not widened)")
        print(f"  1. do the forecasts help to predict 2024-25? {'yes' if part['question_1_yes'] else 'no'}"
              f" (score {without:.5f} without, {with_:.5f} with)")
        print(f"  2. are they higher on days with restrictions? {'yes' if part['question_2_yes'] else 'no'}")
        for column, higher in part["question_2_forecast_higher_on_days_with_P"].items():
            print(f"       {column}: {line(higher)}")
        print(f"  main model: {line(part['main_model'])}")
        print(f"  with the forecasts: {line(part['with_the_forecasts'])}")
        print(f"  verdict: {found['verdict']} (difference {found['difference_points']:+.2f} points, window"
              f" {found['difference_low_points']:+.2f} to {found['difference_high_points']:+.2f}; the margin is"
              f" {saved['margin_points']:g} point, close from {found['smallest_delta_for_close']:.2f})")


if __name__ == "__main__":
    {"files": run_files, "fit": run_fit, "show": run_show}[sys.argv[1]]()
