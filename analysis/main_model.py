"""The main model of MODEL.md: the one that answers the question.

log10 pollution = baselines + weights x (weather, calendar, past days) + b x P,
with one sigma for the warm and one for the cold half of the year. This file
has the columns, the formula that finds the parameters, the score and the
contest. The commands that run it are in results.py; how sure we are of b is
in uncertainty.py.

Three ways (MODEL.md, "Winter baseline and same-day comparison"):
  A  "one baseline": one baseline for each instrument, the same all year;
  B  "winter baseline": as A, with a second baseline for October to March.
     The main model: it gives b, and it is the one tested on the locked test
     set (the student's choice, 2026-12-13);
  C  "same day": as B, with one parameter for each day, so that on each day
     stations with a restriction are compared with stations without one.
     It cannot predict new days; it is a check on b.

The test with made-up data, where the true b is known, is in test_main_model.py.
"""

import json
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
# The columns whose squares enter the check "the weather can bend" (MODEL.md, "Check with the
# squares of the weather"): a square next to its column turns a straight line into a curve.
SQUARED = [name for name in WEATHERS["C"]
           if name not in ("wind_from_east", "wind_from_north", "altitude_x_boundary_layer")]
# The school closures and 1 January (fireworks) were added by the student's choice of
# 2026-12-18, before any fit (MODEL.md, "School closures and New Year's Day").
OTHERS = ["holiday", "saturday", "strike", "years", "extraordinary",
          "christmas_break", "summer_break", "other_closures", "new_year"]
CALENDARS = {"A": ["month"], "B": ["month", "heating"], "C": ["week"], "D": ["season", "heating"]}
PASTS = {
    "four days": [f"past_{k}" for k in range(1, 5)],
    "seven days and the week before": [f"past_{k}" for k in range(1, 8)] + ["past_week"],
}


def design(rows, calendar, past, extra=(), weather="C", winter=False, squares=False):
    """The columns of the model, one for each parameter except the two sigmas.

    `squares` adds the squares of the SQUARED columns, in standard units (weather C only).
    """
    past = PASTS[past]
    if rows["pollutant"].iloc[0] != "PM10":
        past = past + ["pm10_" + name for name in past]
    names = ["P", *extra, *WEATHERS[weather], *OTHERS, *past]
    numbers = rows[names].astype(float)
    # Taking the mean away changes only the baselines, and helps the computer's precision.
    keep = ["P", *extra]
    numbers = numbers.sub(numbers.mean().where(~numbers.columns.isin(keep), 0.0))
    parts = [numbers]
    if squares:
        parts.append(((numbers[SQUARED] / numbers[SQUARED].std()) ** 2).add_prefix("square_"))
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


# ----------------------------------------------------------------- the data

def percent(weight):
    return 100 * (10**weight - 1)


def load(file="table.parquet"):
    table = pd.read_parquet(DATA / file)
    measured = pd.read_parquet(DATA / "measured-weather.parquet")
    table = table.merge(measured, on=["station", "day"], how="left", validate="m:1")
    assert table["day"].between(FIRST, LAST).all() and table["complete"].notna().all()
    return {name: table[table["pollutant"] == name].reset_index(drop=True) for name in POLLUTANTS}
