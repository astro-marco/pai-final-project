"""Make data/measured-weather.parquet: how the weather measured near each station
differs from the reconstructed one.

Run from the project folder, after table.py, "download.py measured_emilia" and
"download.py measured_piedmont":

    .venv/bin/python -I analysis/measured_weather.py

Our air stations almost never measure the weather, so each one gets, separately
for temperature, humidity, rain and wind, the nearest weather station of its
region's network that has a value on that day: at most 20 km away (30 km for
wind, because up to there a measured wind beats the reconstructed one), at most
200 m higher or lower, and with a value on at least half of the days.

The number in the table is: measured - reconstructed, minus the usual difference
between the two for that pair of stations. It is 0 where nothing is measured, so
the model falls back on the reconstructed weather. The pairs and their usual
differences are written to analysis/weather-pairs.csv, for the locked test.

A day runs from 00:00 to 24:00 in UTC+1 in Emilia-Romagna, as in table.py;
Piedmont publishes values already by day.
"""

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parent.parent
MEASURED = PROJECT / "data" / "raw" / "measured"
LOCK = json.loads((PROJECT / "analysis" / "locked-test-set.json").read_text())
FIRST, LAST = pd.Timestamp(LOCK["train"]["from"]), pd.Timestamp(LOCK["train"]["to"])
DAYS = pd.date_range(FIRST, LAST)

VARIABLES = ["temperature", "humidity", "rain", "wind"]
MOST_KM = {"temperature": 20, "humidity": 20, "rain": 20, "wind": 30}
MOST_METERS, LEAST_DAYS = 200, 0.5
# Values outside these limits cannot be real: they are left out.
LIMITS = {"temperature": (-35, 45), "humidity": (1, 105), "rain": (0, 400), "wind": (0, 120)}

# Arpae's codes: variable -> (our name, height above ground in mm, time spans).
# [254, 0, 0] is the value at that moment, [0, 0, 3600] the mean and
# [1, 0, 3600] the total of the hour before. The first one present is used.
CODES = {
    "B12101": ("temperature", 2000, ([0, 0, 3600], [254, 0, 0])),
    "B13003": ("humidity", 2000, ([0, 0, 3600], [254, 0, 0])),
    "B11002": ("wind", 10000, ([0, 0, 3600], [254, 0, 0])),
    "B13011": ("rain", None, ([1, 0, 3600],)),
}


def hourly(record):
    """The values of one record of Arpae: name -> value."""
    found = {}
    for part in record["data"][1:]:
        for code, content in part["vars"].items():
            if code not in CODES or content.get("v") is None:
                continue
            name, height, spans = CODES[code]
            if part["timerange"] not in spans or part["level"][:2] != (
                    [1, None] if height is None else [103, height]):
                continue
            rank = spans.index(part["timerange"])
            if name not in found or rank < found[name][0]:
                found[name] = (rank, content["v"])
    return {name: value for name, (_, value) in found.items()}


def emilia():
    """Daily values: place, day, variable, value; and where the places are."""
    tables, places = [], {}
    for path in sorted((MEASURED / "emilia").glob("*.json.gz")):
        rows = []
        with gzip.open(path, "rt") as file:
            for line in file:
                if ':00:00Z"' not in line[:140]:  # only full hours
                    continue
                record = json.loads(line)
                values = hourly(record)
                if not values:
                    continue
                key = f"{record['network']}/{record['lon']}/{record['lat']}"
                about = record["data"][0]["vars"]
                altitude = about.get("B07030", {}).get("v")
                places[key] = (about.get("B01019", {}).get("v"), record["lat"] / 1e5,
                               record["lon"] / 1e5, altitude)
                rows += [(key, record["date"], n, v) for n, v in values.items()]
        table = pd.DataFrame(rows, columns=["place", "time", "variable", "value"])
        time = pd.to_datetime(table.pop("time"), utc=True).dt.tz_localize(None)
        # Rain is the total of the hour before its label, so its labels match
        # a day in UTC+1. The other values get one hour more.
        later = np.where(table["variable"] == "rain", 0, 1)
        table["hour"] = time + pd.to_timedelta(later, unit="h")
        tables.append(table.drop_duplicates(["place", "hour", "variable"]))
        print(path.name, len(table), flush=True)
    table = pd.concat(tables, ignore_index=True)
    table.loc[table["variable"] == "temperature", "value"] -= 273.15  # kelvin
    table.loc[table["variable"] == "wind", "value"] *= 3.6  # m/s to km/h
    table = keep_possible(table)
    table["day"] = table.pop("hour").dt.normalize()
    groups = table.groupby(["place", "day", "variable"])["value"].agg(["mean", "sum", "size"])
    # A day needs at least 18 hours, or 22 for rain, because a missing hour of
    # rain would count as dry.
    groups = groups.reset_index()
    rain = groups["variable"] == "rain"
    groups["value"] = groups["sum"].where(rain, groups["mean"])
    groups = groups[groups["size"] >= np.where(rain, 22, 18)]
    return groups[["place", "day", "variable", "value"]], places


def piedmont():
    names = {"tmedia": "temperature", "umedia": "humidity", "ptot": "rain", "vmedia": "wind"}
    tables, places = [], {}
    stations = json.loads((MEASURED / "piedmont-stations.json").read_bytes())["results"]
    for path in sorted((MEASURED / "piedmont").glob("*.json")):
        days = pd.DataFrame(json.loads(path.read_bytes()))
        days["vmedia"] = days["vmedia"].astype(float) * 3.6  # m/s to km/h
        days = days.rename(columns=names).assign(place=path.stem, day=pd.to_datetime(days["data"]))
        tables.append(days.melt(["place", "day"], list(names.values()), "variable", "value"))
        here = [s for s in stations if s["fk_id_punto_misura_meteo"].split("/")[-2] == path.stem]
        last = max(here, key=lambda s: s["data_inizio"])
        places[path.stem] = (last["denominazione"], last["latitudine_n_wgs84_d"],
                             last["longitudine_e_wgs84_d"], last["quota_stazione"])
    table = pd.concat(tables, ignore_index=True)
    table["value"] = table["value"].astype(float)
    return keep_possible(table.dropna()), places


def keep_possible(table):
    low = table["variable"].map({k: v[0] for k, v in LIMITS.items()})
    high = table["variable"].map({k: v[1] for k, v in LIMITS.items()})
    good = table["value"].between(low, high)
    print("impossible values left out:", (~good).groupby(table["variable"]).sum().to_dict())
    table = table[good].copy()
    # In fog some sensors read 101-105%: that is air full of water, not an error.
    humid = table["variable"] == "humidity"
    table.loc[humid, "value"] = table.loc[humid, "value"].clip(upper=100)
    return table


def pair(stations, daily, places):
    """The usable weather stations of each air station, by variable, nearest first."""
    where = pd.DataFrame.from_dict(
        places, orient="index", columns=["weather_station", "lat", "lon", "altitude"])
    where["altitude"] = where["altitude"].astype(float)
    enough = daily.groupby(["variable", "place"]).size() >= LEAST_DAYS * len(DAYS)
    pairs = []
    for station in stations.itertuples():
        east = np.cos(np.radians(station.latitude)) * (where["lon"] - station.longitude)
        km = 111.2 * np.hypot(where["lat"] - station.latitude, east)
        gap = (where["altitude"] - station.altitude).abs()
        for variable in VARIABLES:
            good = [p for p in km.sort_values().index if enough.get((variable, p), False)
                    and km[p] <= MOST_KM[variable] and gap[p] <= MOST_METERS]
            for rank, place in enumerate(good):
                pairs.append((station.station, variable, rank, place,
                              where.at[place, "weather_station"], round(km[place], 1)))
    return pd.DataFrame(pairs, columns=["station", "variable", "rank", "place",
                                        "weather_station", "km"])


def main():
    stations = pd.read_csv(PROJECT / "data" / "stations.csv")
    daily, pairs = [], []
    for region, read in (("Emilia-Romagna", emilia), ("Piedmont", piedmont)):
        table, places = read()
        table = table[table["day"].between(FIRST, LAST)]
        daily.append(table)
        pairs.append(pair(stations[stations["region"] == region], table, places))
    daily, pairs = pd.concat(daily), pd.concat(pairs, ignore_index=True)

    # For each station, day and variable, the nearest weather station with a value.
    best = pairs.merge(daily, on=["place", "variable"]).sort_values("rank")
    best = best.drop_duplicates(["station", "day", "variable"])
    ours = pd.read_parquet(PROJECT / "data" / "table.parquet",
                           columns=["station", "day", *VARIABLES])
    ours = ours.drop_duplicates(["station", "day"])
    best = best.merge(ours.melt(["station", "day"], VARIABLES, "variable", "reconstructed"),
                      on=["station", "day", "variable"])
    best["difference"] = best["value"] - best["reconstructed"]
    usual = best.groupby(["station", "variable", "place"])["difference"].agg(["mean", "size"])
    usual = usual.rename(columns={"mean": "usual_difference", "size": "days_used"}).reset_index()
    best = best.merge(usual, on=["station", "variable", "place"])
    best["local"] = best["difference"] - best["usual_difference"]

    pairs = pairs.merge(usual, on=["station", "variable", "place"])
    pairs.round(4).to_csv(PROJECT / "analysis" / "weather-pairs.csv", index=False)
    wide = best.pivot(index=["station", "day"], columns="variable", values="local")
    wide = wide[VARIABLES].add_prefix("local_").reset_index()
    wide = ours[["station", "day"]].merge(wide, on=["station", "day"], how="left")
    # "complete" says whether all four were measured, for a check.
    wide["complete"] = wide.notna().all(axis=1)
    print("share of station-days with a measure:", wide.notna().mean().round(3).to_dict())
    wide.fillna(0.0).to_parquet(PROJECT / "data" / "measured-weather.parquet", index=False)


if __name__ == "__main__":
    main()
