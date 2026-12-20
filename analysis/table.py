"""Make the final table: one row per pollutant, station and day.

Run from the project folder, after all the other scripts:

    .venv/bin/python -I analysis/table.py

It writes data/table.parquet (values below 1 µg/m³ set to 1) and
data/table-floor-0.37.parquet (the same, with 0.37 instead of 1: the check
described in MODEL.md).

Nothing here compares pollution with restrictions: the script only puts them
side by side. Days of the locked test set are never loaded.
"""

import io
import json
import zipfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data"
RAW = DATA / "raw"
TRAIN = json.loads((PROJECT / "analysis" / "locked-test-set.json").read_text())["train"]
FIRST, LAST = pd.Timestamp(TRAIN["from"]), pd.Timestamp(TRAIN["to"])
DAYS = pd.date_range(FIRST, LAST)
PAST = 14  # days before FIRST that are loaded only as past days

POLLUTANTS = ("PM10", "PM2.5", "NO2")
PROVINCES = {
    "Bologna": "BO", "Ferrara": "FE", "Forlì-Cesena": "FC", "Modena": "MO", "Parma": "PR",
    "Piacenza": "PC", "Ravenna": "RA", "Reggio Emilia": "RE", "Rimini": "RN",
}


# ---------------------------------------------------------------- pollution

def valid_values(pollutant, stations):
    """The valid daily means of every instrument of one pollutant: station, Samplingpoint, day, value."""
    parts = []
    columns = ["Samplingpoint", "Start", "Value", "AggType", "Validity"]
    for path in sorted((RAW / "eea" / pollutant).glob("*.zip")):
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                part = pq.read_table(io.BytesIO(archive.read(name)), columns=columns).to_pandas()
                part["station"] = part["Samplingpoint"].str.extract(r"(IT\d{4}[A-Z])", expand=False)
                parts.append(part[part["station"].isin(stations)])
    rows = pd.concat(parts, ignore_index=True)
    rows["Start"] = pd.to_datetime(rows["Start"])
    rows["day"] = rows["Start"].dt.normalize()
    rows = rows[rows["day"].between(FIRST - timedelta(days=PAST), LAST)]
    rows = rows.drop_duplicates(["Samplingpoint", "AggType", "Start"])
    rows["Value"] = rows["Value"].astype(float)
    # Validity 1, 2 and 3 are valid (2 and 3: below what the instrument can see).
    rows = rows[(rows["Validity"] > 0) & (rows["Value"] >= 0)]

    keys = ["station", "Samplingpoint", "day"]
    daily = rows[rows["AggType"] == "day"].set_index(keys)["Value"]
    hours = rows[rows["AggType"] == "hour"].groupby(keys)["Value"].agg(["mean", "size"])
    hourly = hours.loc[hours["size"] >= 18, "mean"]
    # The daily value is used when there is one; otherwise the mean of the hours.
    return daily.combine_first(hourly).rename("value").reset_index()


def daily_values(pollutant, stations):
    """Daily means of one pollutant, and the instrument each one comes from.

    Both are tables with one row per day and one column per station. The third
    result lists the instruments used.
    """
    values = valid_values(pollutant, stations)

    # If a station has several instruments (sampling points), the main one is the
    # one with the most valid days. Another one is kept only if it measured
    # entirely before or entirely after the main one, so never together with it.
    inside = values[values["day"] >= FIRST]
    points = inside.groupby(["station", "Samplingpoint"])["day"].agg(["size", "min", "max"]).reset_index()
    points = points.sort_values("size", ascending=False)
    kept, dropped = [], 0
    for station, group in points.groupby("station"):
        main, *others = group.itertuples()
        kept.append((pollutant, station, main.Samplingpoint, station, main.min, main.max))
        for other in others:
            if other.min > main.max or other.max < main.min:
                kept.append((pollutant, station, other.Samplingpoint, station + "-b", other.min, other.max))
            else:
                dropped += other.size
    instruments = pd.DataFrame(
        kept, columns=["pollutant", "station", "sampling_point", "baseline", "first", "last"])
    assert instruments.groupby("station").size().max() <= 2
    start = instruments.groupby("station")["first"].transform("min")
    instruments["new"] = (instruments["first"] > start).astype(int)  # it replaced another one
    two = instruments["station"].duplicated().sum()
    print(f"{pollutant}: {instruments['station'].nunique()} stations; {two} changed instrument; "
          f"{dropped} station-days of a second instrument measuring together left out")

    values = values.merge(instruments[["sampling_point", "baseline"]],
                          left_on="Samplingpoint", right_on="sampling_point")
    everyday = pd.date_range(FIRST - timedelta(days=PAST), LAST)
    tables = [values.pivot(index="day", columns="station", values=column).reindex(everyday)
              for column in ("value", "baseline")]
    return *tables, instruments

def past_days(logs):
    """The past days of each station: yesterday, ..., 7 days ago, and the week before."""
    past = {f"past_{k}": logs.shift(k) for k in range(1, 8)}
    week = [logs.shift(k) for k in range(8, 15)]
    known = sum(day.notna().astype(int) for day in week)
    total = sum(day.fillna(0) for day in week)
    past["past_week"] = (total / known.where(known > 0)).where(known >= 4)
    return past


def nearest_pm10(stations, with_pm10):
    """The station whose past PM10 is used: itself, or the nearest one in its province."""
    chosen = {}
    places = stations.set_index("station")
    for name, place in places.iterrows():
        if name in with_pm10:
            chosen[name] = name
            continue
        near = places.loc[[s for s in with_pm10 if places.loc[s, "province"] == place["province"]]]
        north = (near["latitude"] - place["latitude"]) * 111
        east = (near["longitude"] - place["longitude"]) * 111 * np.cos(np.radians(place["latitude"]))
        chosen[name] = np.hypot(north, east).idxmin()
    return chosen


# ------------------------------------------------------------- restrictions

def restrictions(stations):
    """P for each station and day: 1, 0, or missing if there is no record."""
    table = pd.DataFrame(0.0, index=DAYS, columns=stations["station"])

    record = json.loads((RAW / "piedmont" / "semaforo.storico.json").read_text())["data"]
    record = pd.DataFrame(
        [(row[0], row[5], int(row[6] != "0")) for row in record if TRAIN["from"] <= row[5] <= TRAIN["to"]],
        columns=["town", "day", "active"],
    )
    record["day"] = pd.to_datetime(record["day"])
    piedmont = record.pivot(index="day", columns="town", values="active")

    record = pd.read_csv(DATA / "bulletins.csv", parse_dates=["date"])
    record = record[record["date"].between(FIRST, LAST)]
    record["province"] = record["province"].map(PROVINCES)
    assert record["province"].notna().all()
    assert (record.groupby(["province", "date"])["red"].nunique() == 1).all()
    emilia = record.groupby(["date", "province"])["red"].max().unstack()

    for region, known in (("Piedmont", piedmont), ("Emilia-Romagna", emilia)):
        season = pd.Series([in_season(day, region) for day in DAYS], index=DAYS)
        for row in stations[(stations["region"] == region) & (stations["zone"] != "not covered")].itertuples():
            place = row.municipality_code if region == "Piedmont" else row.province
            table.loc[season, row.station] = known[place].reindex(DAYS)[season]
        missing = [day for day in DAYS[season] if day not in known.index]
        print(region, "days in season without a record:", ", ".join(f"{day:%Y-%m-%d}" for day in missing))
    return table


def in_season(day, region):
    """Can the measures be switched on? (see MODEL.md)"""
    year = day.year if day.month >= 7 else day.year - 1  # the year the season started
    if region == "Piedmont":
        # In 2024 the record starts on 16 September.
        start = pd.Timestamp(year, 9, 16 if year == 2024 else 15)
        return start <= day <= pd.Timestamp(year + 1, 4, 15)
    end = pd.Timestamp(year + 1, 4, 30) if year <= 2022 else pd.Timestamp(year + 1, 3, 31)
    return pd.Timestamp(year, 10, 1) <= day <= end


# ------------------------------------------------------------------ calendar

def easter(year):
    """The date of Easter (the method of Meeus, Jones and Butcher)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e, f = b // 4, b % 4, (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return date(year, month, day + 1)


def weekday_of(year, month, weekday, number):
    """For example the second Monday of a month (Monday = 0). number -1 is the last one."""
    days = [d for d in pd.date_range(date(year, month, 1), periods=31) if d.month == month]
    return [d.date() for d in days if d.weekday() == weekday][number if number < 0 else number - 1]


# Patron saint's days that move every year, as written in towns.csv.
MOVING = {
    "last Sunday of September": lambda y: weekday_of(y, 9, 6, -1),
    "second Monday of September": lambda y: weekday_of(y, 9, 0, 2),
    "first Monday of October": lambda y: weekday_of(y, 10, 0, 1),
    "Monday after the first Sunday of September": lambda y: weekday_of(y, 9, 6, 1) + timedelta(days=1),
    "second Sunday of September": lambda y: weekday_of(y, 9, 6, 2),
    "first Sunday of September": lambda y: weekday_of(y, 9, 6, 1),
    "first Tuesday of May": lambda y: weekday_of(y, 5, 1, 1),
    "Saturday before the second Sunday of May": lambda y: weekday_of(y, 5, 6, 2) - timedelta(days=1),
    "last Sunday of August": lambda y: weekday_of(y, 8, 6, -1),
}
NATIONAL = [(1, 1), (1, 6), (4, 25), (5, 1), (6, 2), (8, 15), (11, 1), (12, 8), (12, 25), (12, 26)]


def holidays(patron):
    days = set()
    for year in range(FIRST.year, LAST.year + 1):
        days |= {date(year, month, day) for month, day in NATIONAL}
        days.add(easter(year) + timedelta(days=1))
        if patron in MOVING:
            days.add(MOVING[patron](year))
        else:
            days.add(date(year, *map(int, patron.split("-"))))
    return days


def heating(day, zone):
    """Is the day inside the legal heating period of the climate zone? (see MODEL.md)"""
    if zone == "F":
        return True
    year = day.year if day.month >= 7 else day.year - 1
    start, end = {
        ("E", False): ((10, 15), (4, 15)),
        ("D", False): ((11, 1), (4, 15)),
        ("E", True): ((10, 22), (4, 7)),
        ("D", True): ((11, 8), (4, 7)),
    }[zone, year == 2022]
    return pd.Timestamp(year, *start) <= day <= pd.Timestamp(year + 1, *end)


def school(region):
    """The days of the three kinds of school closure in a region (MODEL.md, "School closures").

    From the official school calendars in analysis/school-holidays.csv. The summer
    break is every day outside the lessons of a school year.
    """
    rows = pd.read_csv(PROJECT / "analysis" / "school-holidays.csv", parse_dates=["first_day", "last_day"])
    rows = rows[rows["region"] == region]
    lesson_rows = rows["what"].str.startswith("first and last day of lessons")
    years = {f"{y}-{(y + 1) % 100:02d}" for y in range(FIRST.year, LAST.year)}
    assert years <= set(rows.loc[lesson_rows, "school_year"]), f"school calendar missing for {region}"

    def days(selected):
        return {d for r in selected.itertuples() for d in pd.date_range(r.first_day, r.last_day)}

    christmas, lessons = days(rows[rows["what"] == "Christmas"]), days(rows[lesson_rows])
    other = days(rows[~lesson_rows & (rows["what"] != "Christmas")])
    assert christmas <= lessons and other <= lessons
    return christmas, lessons, other


def calendar(stations):
    towns = pd.read_csv(PROJECT / "analysis" / "towns.csv", dtype=str).set_index("municipality_code")
    closures = {region: school(region) for region in stations["region"].unique()}
    strikes = pd.read_csv(DATA / "strike-days.csv")
    strikes = strikes.set_index(["date", "province"])[["local", "trains", "general"]].max(axis=1).to_dict()
    tables = []
    for row in stations.itertuples():
        town = towns.loc[row.municipality_code]
        festive = holidays(town["patron_day"])
        table = pd.DataFrame({"day": DAYS})
        table.insert(0, "station", row.station)
        table["holiday"] = [int(d.weekday() == 6 or d.date() in festive) for d in DAYS]
        table["saturday"] = [int(d.weekday() == 5 and d.date() not in festive) for d in DAYS]
        table["heating"] = [int(heating(d, town["climate_zone"])) for d in DAYS]
        table["strike"] = [strikes.get((f"{d:%Y-%m-%d}", row.province), 0.0) for d in DAYS]
        christmas, lessons, other = closures[row.region]
        table["christmas_break"] = [int(d in christmas) for d in DAYS]
        table["summer_break"] = [int(d not in lessons) for d in DAYS]
        table["other_closures"] = [int(d in other) for d in DAYS]
        tables.append(table)
    table = pd.concat(tables, ignore_index=True)
    table["month"] = table["day"].dt.month
    table["week"] = ((table["day"].dt.dayofyear - 1) // 7 + 1).clip(upper=52)
    table["season"] = (table["month"] % 12) // 3  # 0 winter, 1 spring, 2 summer, 3 autumn
    table["years"] = (table["day"] - FIRST).dt.days / 365.25
    table["extraordinary"] = (table["day"] <= "2022-03-31").astype(int)
    table["new_year"] = ((table["month"] == 1) & (table["day"].dt.day == 1)).astype(int)  # fireworks
    table["cold_half"] = table["month"].isin([10, 11, 12, 1, 2, 3]).astype(int)
    return table


# ------------------------------------------------------------------- weather

def weather(stations):
    hours = pd.read_parquet(DATA / "weather.parquet")
    # A day runs from 00:00 to 24:00 in UTC+1. Rain is the total of the hour
    # before its label, so its labels already match.
    local = hours["time"] + pd.Timedelta(hours=1)
    mean = hours.drop(columns=["time", "rain"]).assign(day=local.dt.normalize())
    mean = mean.groupby(["station", "day"]).agg(["mean", "size"])
    sizes = mean.xs("size", axis=1, level=1).iloc[:, 0]
    mean = mean.xs("mean", axis=1, level=1)[sizes == 24]
    rain = hours.assign(day=hours["time"].dt.normalize()).groupby(["station", "day"])["rain"].sum()
    table = mean.join(rain).loc[(slice(None), slice(FIRST, LAST)), :].reset_index()
    table["log_boundary_layer"] = np.log10(table.pop("boundary_layer"))
    altitude = table["station"].map(stations.set_index("station")["altitude"]) / 1000  # km
    table["altitude_x_boundary_layer"] = altitude * table["log_boundary_layer"]
    return table


# ----------------------------------------------------------------- the table

def long(wide, name):
    """Turn a table of days x stations into rows."""
    wide = wide.rename_axis(index="day", columns="station")
    return wide.stack().rename(name).reset_index()


def main():
    stations = pd.read_csv(DATA / "stations.csv", dtype={"municipality_code": str})
    stations["municipality_code"] = stations["municipality_code"].str.zfill(6)
    pollution, baselines, instruments = {}, {}, []
    for name in POLLUTANTS:
        pollution[name], baselines[name], list_ = daily_values(name, set(stations["station"]))
        instruments.append(list_)
    instruments = pd.concat(instruments, ignore_index=True)
    # Kept for the locked test set, which must use these same instruments.
    instruments.to_csv(PROJECT / "analysis" / "instruments.csv", index=False)
    pm10_from = nearest_pm10(stations, set(pollution["PM10"].columns))

    p = restrictions(stations)
    tomorrow = p.shift(-1)
    eve = ((p == 0) & (tomorrow == 1)).astype(float).where(p.notna() & tomorrow.notna())
    eve.iloc[-1] = 0.0  # 1 July 2025 is in the locked test set, but it is summer: no measures
    common = calendar(stations).merge(weather(stations), on=["station", "day"], validate="1:1")
    common = common.merge(stations[["station", "region", "province"]], on="station")
    common = common.merge(long(p, "P"), on=["station", "day"], how="left")
    common = common.merge(long(eve, "eve"), on=["station", "day"], how="left")
    assert len(common) == len(stations) * len(DAYS)

    for floor, file in ((1, "table.parquet"), (0.37, "table-floor-0.37.parquet")):
        parts = []
        print(f"\nFloor {floor}")
        for name in POLLUTANTS:
            logs = np.log10(pollution[name].clip(lower=floor))
            rows = long(logs, "y").merge(common, on=["station", "day"], how="inner")
            rows = rows.merge(long(baselines[name], "baseline"), on=["station", "day"], validate="1:1")
            new = instruments[(instruments["pollutant"] == name) & (instruments["new"] == 1)]
            rows["new_instrument"] = rows["baseline"].isin(new["baseline"]).astype(int)
            count = [len(rows)]
            rows = rows[rows["P"].notna()]
            count.append(len(rows))
            needed = []
            for column, wide in past_days(logs).items():
                rows = rows.merge(long(wide, column), on=["station", "day"], how="left")
                needed.append(column)
            rows = rows.dropna(subset=needed)
            count.append(len(rows))
            if name != "PM10":
                pm10 = np.log10(pollution["PM10"].clip(lower=floor))
                pm10 = pd.DataFrame({s: pm10[pm10_from[s]] for s in logs.columns})
                needed = []
                for column, wide in past_days(pm10).items():
                    rows = rows.merge(long(wide, "pm10_" + column), on=["station", "day"], how="left")
                    needed.append("pm10_" + column)
                rows = rows.dropna(subset=needed)
            count.append(len(rows))
            inside = pollution[name].loc[FIRST:]
            print(f"{name}: {count[0]} valid station-days; {count[1]} with a known P; "
                  f"{count[2]} with the past days; {count[3]} with past PM10 too; "
                  f"{int((inside < floor).sum().sum())} raised to the floor")
            rows.insert(0, "pollutant", name)
            parts.append(rows)
        table = pd.concat(parts, ignore_index=True)
        table["P"] = table["P"].astype(int)
        assert not table.duplicated(["pollutant", "station", "day"]).any()
        assert table["day"].between(FIRST, LAST).all()
        filled = [c for c in table.columns if not c.startswith("pm10_") and c != "eve"]
        assert table[filled].notna().all().all()
        assert np.isfinite(table.select_dtypes("number").drop(columns="eve").fillna(0)).all().all()
        table.to_parquet(DATA / file, index=False)


if __name__ == "__main__":
    main()
