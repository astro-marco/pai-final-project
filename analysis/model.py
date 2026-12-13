"""The model of MODEL.md: the contest of 8 combinations, and the effect b.

Run from the project folder, after table.py:

    .venv/bin/python -I analysis/model.py contest   # prints scores only, never b
    .venv/bin/python -I analysis/model.py weather   # A, B or C; prints scores only, never b
    .venv/bin/python -I analysis/model.py fit       # computes b and saves it, without printing it
    .venv/bin/python -I analysis/model.py show      # prints the last saved result (shows b)

Three ways (MODEL.md, "Winter baseline and same-day comparison"):
  A  "one baseline": one baseline for each instrument, the same all year;
  B  "winter baseline": as A, with a second baseline for October to March.
     The main model: it gives b, and it is the one tested on the locked test
     set (the student's choice, 2026-12-13);
  C  "same day": as B, with one parameter for each day, so that on each day
     stations with a restriction are compared with stations without one.
     It cannot predict new days; it is a check on b.

The test with made-up data, where the true b is known, is in test_model.py.
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data"
LOCK = json.loads((PROJECT / "analysis" / "locked-test-set.json").read_text())
FIRST, LAST = pd.Timestamp(LOCK["train"]["from"]), pd.Timestamp(LOCK["train"]["to"])
CONTEST_DAY = pd.Timestamp(LOCK["validation"]["from"])  # fitted before, scored from here on
DAYS = (LAST - FIRST).days + 1

POLLUTANTS = ("PM10", "PM2.5", "NO2")
WEATHER = ["temperature", "wind", "rain", "log_boundary_layer", "humidity", "pressure",
           "wind_from_east", "wind_from_north", "altitude_x_boundary_layer"]
# The versions of the weather: A is the reconstructed one (ERA5); C, the student's
# idea and the winner, adds what the stations nearby measured (measured_weather.py).
WEATHERS = {
    "A": WEATHER,
    "C": WEATHER + [f"local_{name}" for name in ("temperature", "wind", "rain", "humidity")],
}
OTHERS = ["holiday", "saturday", "strike", "years", "extraordinary"]
CALENDARS = {"A": ["month"], "B": ["month", "heating"], "C": ["week"], "D": ["season", "heating"]}
PASTS = {
    "four days": [f"past_{k}" for k in range(1, 5)],
    "seven days and the week before": [f"past_{k}" for k in range(1, 8)] + ["past_week"],
}
GUESSES = {"PM10": (-15, 15, 75), "PM2.5": (-15, 5, 80), "NO2": (-20, 0, 65)}  # from, to, how sure
REPEATS = 1000
SEED = 2026


def design(rows, calendar, past, extra=(), weather="C", winter=False):
    """The columns of the model, one for each parameter except the two sigmas."""
    past = PASTS[past]
    if rows["pollutant"].iloc[0] != "PM10":
        past = past + ["pm10_" + name for name in past]
    names = ["P", *extra, *WEATHERS[weather], *OTHERS, *past]
    numbers = rows[names].astype(float)
    # Taking the mean away changes only the baselines, and helps the computer's precision.
    keep = ["P", *extra]
    numbers = numbers.sub(numbers.mean().where(~numbers.columns.isin(keep), 0.0))
    parts = [numbers]
    for name in CALENDARS[calendar]:
        if name == "heating":
            parts.append(rows[["heating"]].astype(float))
        else:  # one column for each month, week or season, except the first (the reference)
            parts.append(pd.get_dummies(rows[name], prefix=name, drop_first=True, dtype=float))
    parts.append(pd.get_dummies(rows["baseline"], prefix="baseline", dtype=float))
    if winter:  # a second baseline for each instrument, for the cold half of the year
        parts.append(pd.get_dummies(rows["baseline"].where(rows["cold_half"] == 1),
                                    prefix="winter", dtype=float))
    return pd.concat(parts, axis=1)


def within_day(x, y, day):
    """One parameter for each day, found without writing 1,461 columns.

    Taking away each day's mean from every column and from y gives exactly the
    same other parameters as one column for each day would (the two sigmas are
    the same for all rows of a day, because the cold half is the same for all
    stations). Columns that are the same for all stations on each day, like the
    season or the trend over the years, become all zero and are dropped.
    """
    counts = np.bincount(day, minlength=DAYS).astype(float)
    counts[counts == 0] = 1

    def minus_day_mean(values):
        means = np.zeros((DAYS,) + values.shape[1:])
        np.add.at(means, day, values)
        return values - (means / counts.reshape((-1,) + (1,) * (values.ndim - 1)))[day]

    return minus_day_mean(x), minus_day_mean(y)


# ---------------------------------------------------- finding the parameters
#
# For given sigmas, the parameters with the highest score come from a formula
# that needs only three sums over the rows: X'X, X'y and y'y. We keep them
# apart for the warm (0) and the cold (1) half of the year.

def sums(x, y, cold):
    result = []
    for half in (0, 1):
        a, b = x[cold == half], y[cold == half]
        result.append((a.T @ a, a.T @ b, b @ b, len(b)))
    return result


def solve(halves):
    """The parameters and the two sigmas (warm, cold) with the highest score."""
    sigma = np.array([1.0, 1.0])
    used = (halves[0][0].diagonal() + halves[1][0].diagonal()) > 0  # columns that are not all zero
    size = len(used)
    for _ in range(100):
        left = sum(h[0] / s**2 for h, s in zip(halves, sigma))[np.ix_(used, used)]
        right = sum(h[1] / s**2 for h, s in zip(halves, sigma))[used]
        # Bring all columns to the same size, for the computer's precision.
        scale = np.sqrt(left.diagonal())
        weights = np.zeros(size)
        weights[used] = np.linalg.lstsq(
            left / np.outer(scale, scale), right / scale, rcond=1e-10)[0] / scale
        squares = [h[2] - 2 * weights @ h[1] + weights @ h[0] @ weights for h in halves]
        new = np.sqrt([s / h[3] for s, h in zip(squares, halves)])
        done = np.abs(new / sigma - 1).max() < 1e-9
        sigma = new
        if done:
            return weights, sigma
    raise RuntimeError("the two sigmas do not settle")


def score(errors, sigmas):
    """log10 likelihood of each row."""
    return -0.5 * np.log10(2 * np.pi * sigmas**2) - (errors / sigmas) ** 2 / 2 * np.log10(np.e)


# --------------------------------------------------------------- the contest

def contest(rows, entrants=None, winter=True):
    """The mean score per row of each entrant on the 2024-25 season.

    An entrant is a calendar and past days, or those and a version of the weather.
    """
    entrants = entrants or [(calendar, past) for calendar in CALENDARS for past in PASTS]
    before = rows["day"] < CONTEST_DAY
    # An instrument that starts in 2025 has no baseline yet: its rows are left out.
    known = rows["baseline"].isin(rows.loc[before, "baseline"])
    rows, before = rows[known], before[known].to_numpy()
    y, cold = rows["y"].to_numpy(), rows["cold_half"].to_numpy()
    scores = {}
    for entrant in entrants:
        x = design(rows, *entrant[:2], weather=(*entrant, "C")[2], winter=winter).to_numpy()
        weights, sigma = solve(sums(x[before], y[before], cold[before]))
        errors = y[~before] - x[~before] @ weights
        scores[entrant] = score(errors, sigma[cold[~before]]).mean()
    return scores, int((~before).sum())


# -------------------------------------------------------------- the bootstrap

def one_lag(series, lag):
    """Correlation between the errors of a day and those of `lag` days later."""
    a, b = series.iloc[:-lag].to_numpy(), series.iloc[lag:].to_numpy()
    both = ~np.isnan(a) & ~np.isnan(b)
    if both.sum() < 30:
        return np.nan
    return np.corrcoef(a[both], b[both])[0, 1]


def window_length(rows, errors, shared=True):
    """The length of the windows in days, and N found in the two ways of MODEL.md.

    With one parameter for each day (C) the mean of all stations is taken away,
    so only the first way is left (`shared=False`).
    """
    table = pd.Series(errors, index=[rows["day"], rows["station"]]).unstack()
    table = table.reindex(pd.date_range(FIRST, LAST))
    mean = table.mean(axis=1)

    def first_below(correlation):
        for lag in range(1, 120):
            if correlation(lag) < 0.1:
                return lag
        return 120

    by_station = first_below(lambda lag: np.nanmean([one_lag(table[s], lag) for s in table]))
    together = first_below(lambda lag: one_lag(mean, lag)) if shared else None
    length = int(min(56, 7 * np.ceil(max(by_station, together or 0) / 7)))
    return length, by_station, together


def daily_sums(x, y, cold, day):
    """The three sums for each day, so that a new data set is only a sum of days."""
    size = x.shape[1]
    xx, xy = np.zeros((DAYS, size * size)), np.zeros((DAYS, size))
    yy, count, half = np.zeros(DAYS), np.zeros(DAYS), np.zeros(DAYS, dtype=int)
    order = np.argsort(day, kind="stable")
    x, y, cold, day = x[order], y[order], cold[order], day[order]
    edges = np.searchsorted(day, np.arange(DAYS + 1))
    for d in range(DAYS):
        a, b = edges[d], edges[d + 1]
        if a == b:
            continue
        xx[d] = (x[a:b].T @ x[a:b]).ravel()
        xy[d], yy[d] = x[a:b].T @ y[a:b], y[a:b] @ y[a:b]
        count[d], half[d] = b - a, cold[a]
    return xx, xy, yy, count, half


def bootstrap(daily, length, column=0, repeats=REPEATS, seed=SEED):
    """`repeats` values of one parameter (column 0 is b), one for each new data set."""
    xx, xy, yy, count, half = daily
    size = xy.shape[1]
    random = np.random.default_rng(seed)
    windows = round(DAYS / length)
    values = []
    for _ in range(repeats):
        starts = random.integers(0, DAYS - length + 1, windows)
        times = np.bincount((starts[:, None] + np.arange(length)).ravel(), minlength=DAYS).astype(float)
        halves = []
        for h in (0, 1):
            t = times * (half == h)
            halves.append(((t @ xx).reshape(size, size), t @ xy, t @ yy, t @ count))
        values.append(solve(halves)[0][column])
    return np.array(values)


# ----------------------------------------------------------------- the result

def percent(weight):
    return 100 * (10**weight - 1)


def estimate(rows, calendar, past, extra=(), lengths=(), repeats=REPEATS, weather="C", way="B"):
    """Fit the model; return b, its bootstrap values, and what is needed to describe them.

    `way` is A, B or C, as at the top of this file.
    """
    frame = design(rows, calendar, past, extra, weather, winter=way in "BC")
    x, y = frame.to_numpy(), rows["y"].to_numpy()
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - FIRST).dt.days.to_numpy()
    if way == "C":
        x, y = within_day(x, y, day)
    weights, sigma = solve(sums(x, y, cold))
    length, by_station, together = window_length(rows, y - x @ weights, shared=way != "C")
    daily = daily_sums(x, y, cold, day)
    column = list(frame.columns).index(extra[0]) if extra else 0
    values = {n: bootstrap(daily, n, column, repeats) for n in dict.fromkeys([length, *lengths])}
    return {"weight": weights[column], "sigma": sigma, "length": length, "N": (by_station, together),
            "values": values, "rows": len(rows), "weights": pd.Series(weights, index=frame.columns)}


def summary(result, length=None):
    """b in %, its 95% range and what they come from, ready to be saved."""
    length = length or result["length"]
    values = percent(result["values"][length])
    low, high = np.percentile(values, [2.5, 97.5])
    return {"effect_percent": round(float(percent(result["weight"])), 3),
            "low_percent": round(float(low), 3), "high_percent": round(float(high), 3),
            "rows": int(result["rows"]), "window_days": int(length)}


def load(file="table.parquet"):
    table = pd.read_parquet(DATA / file)
    measured = pd.read_parquet(DATA / "measured-weather.parquet")
    table = table.merge(measured, on=["station", "day"], how="left", validate="m:1")
    assert table["day"].between(FIRST, LAST).all() and table["complete"].notna().all()
    return {name: table[table["pollutant"] == name].reset_index(drop=True) for name in POLLUTANTS}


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
    tables, low_floor = load(), load("table-floor-0.37.parquet")
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "repeats": REPEATS, "seed": SEED,
             "way": "B, winter baseline (MODEL.md)", "pollutants": {}}
    for name, rows in tables.items():
        combination = winners[name]
        print(f"{name}: calendar {combination[0]}, {combination[1]} ...", flush=True)
        result = estimate(rows, *combination, lengths=(7, 14, 28))
        main = summary(result)
        low, high, sure = GUESSES[name]
        values = percent(result["values"][result["length"]])
        main["guess"] = {"from_percent": low, "to_percent": high, "how_sure_percent": sure,
                         "share_of_values_inside_percent": round(100 * float(np.mean((values >= low) & (values <= high))), 1)}
        main["N_days_by_station"] = int(result["N"][0])
        main["sigma_cold"], main["sigma_warm"] = (round(float(v), 4) for v in result["sigma"][::-1])
        checks = {f"windows of {n} days": summary(result, n) for n in (7, 14, 28)}
        checks["same day: one parameter for each day"] = summary(estimate(rows, *combination, way="C"))
        checks["only reconstructed weather"] = summary(estimate(rows, *combination, weather="A"))
        checks["only days with all the measured weather"] = summary(
            estimate(rows[rows["complete"]].reset_index(drop=True), *combination))
        checks["floor of 0.37"] = summary(estimate(low_floor[name], *combination))
        if rows["new_instrument"].any():
            checks["without the new instruments"] = summary(
                estimate(rows[rows["new_instrument"] == 0].reset_index(drop=True), *combination))
        known = rows[rows["eve"].notna()].reset_index(drop=True)
        warning = summary(estimate(known, *combination, extra=("eve",)))
        # The rule of MODEL.md, "Warning check": only a whole 95% range on one side counts.
        warning["alarm"] = ("above zero" if warning["low_percent"] > 0 else
                            "below zero" if warning["high_percent"] < 0 else "none")
        checks["warning check, the day before a restriction starts"] = warning
        saved["pollutants"][name] = {"calendar": combination[0], "past_days": combination[1],
                                     "result": main, "checks": checks}
    RESULTS.mkdir(exist_ok=True)
    file = RESULTS / f"fit-{made:%Y-%m-%d-%H%M}-{commit}{'-changed' if changed else ''}.json"
    file.write_text(json.dumps(saved, indent=2) + "\n")
    print(f"Saved in {file}, not opened. To see it: model.py show")


def run_show():
    """Print a saved result: the file named after `show`, or the newest one."""
    files = [RESULTS / sys.argv[2]] if len(sys.argv) > 2 else sorted(RESULTS.glob("fit-*.json"))
    if not files:
        sys.exit("No saved result yet: run model.py fit first.")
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
        for label, check in part["checks"].items():
            line("check, " + label, check)
            if "alarm" in check:
                print(f"    alarm (rule of MODEL.md): {check['alarm']}")


if __name__ == "__main__":
    {"contest": run_contest, "weather": run_weather, "fit": run_fit, "show": run_show}[sys.argv[1]]()
