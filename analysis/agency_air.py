"""Pollution from the two regional agencies, for the days that the EEA's files of the test year miss.

    .venv/bin/python -I analysis/agency_air.py     # writes analysis/agency-sensors.csv

From January 2026 the EEA has only provisional data, with holes. The agencies that send it those
data, Arpa Piemonte and Arpae Emilia-Romagna, publish them too (the student's idea, 2026-12-20).
A value is used only if it comes from an instrument used in training, because the model has one
baseline for each instrument. So this script finds, for each instrument, the agency's sensor with
the same values: on at least 95% of the days, and of 10 days or more, the two are within 1 µg/m³.
It looks at training days and at July and November 2026, never at the test year.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table  # noqa: E402

PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"
SENSORS = PROJECT / "analysis" / "agency-sensors.csv"
HOURS = 18  # hours needed for the mean of a day of NO2, as in table.py
# Same name, another instrument: Arpa Piemonte ended Baceno's PM10_B on 10 July 2024 and registers
# a new one from 4 July 2025, after training. The dates of all its sensors were checked on
# 2026-12-20: no other sensor used in the test year starts after training.
STARTED_AFTER = [("PM10", "IT1961A", "PM10_B")]


def daily(rows):
    """Daily means: the rows of PM10 and PM2.5 are already one a day, those of NO2 are hours."""
    keys = ["pollutant", "place", "sensor", "day"]
    found = rows.groupby(keys)["value"].agg(["mean", "size"]).reset_index()
    # One sensor of particles (Vercelli CONI, PM10_N) is hour by hour: no instrument of ours, left out.
    by_hour = (found["pollutant"] != "NO2") & (found.groupby(keys[:3])["size"].transform("max") > 1)
    enough = (found["pollutant"] != "NO2") | (found["size"] >= HOURS)
    return found[enough & ~by_hour].rename(columns={"mean": "value"})


def piedmont(folder):
    """Valid daily values of every sensor of Arpa Piemonte; `place` is the European code of the station."""
    parts = []
    for path in sorted(folder.glob("*.json")):
        rows = pd.DataFrame(json.loads(path.read_text()), columns=["pollutant", "sensor", "day", "hour", "value"])
        parts.append(rows.assign(place=path.stem))
    rows = pd.concat(parts, ignore_index=True)
    rows["day"] = pd.to_datetime(rows["day"], dayfirst=True)
    return daily(rows[rows["value"] >= 0])


def emilia(file):
    """Daily values of Arpae's archive; `sensor` is Arpae's number of the station."""
    rows = pd.DataFrame(json.loads(file.read_text()), columns=["sensor", "pollutant", "time", "value"])
    rows["day"] = pd.to_datetime(rows["time"].str[:10])
    particles = rows["pollutant"] != "NO2"
    # The archive writes the day of the particles at its end, and the EEA has them as whole numbers.
    rows.loc[particles, "day"] -= pd.Timedelta(days=1)
    rows.loc[particles, "value"] = np.floor(rows.loc[particles, "value"] + 0.5)
    return daily(rows[rows["value"] >= 0].assign(place=""))


def values(name, raw):
    """The agencies' daily means of one pollutant, in the shape of table.valid_values."""
    sensors = pd.read_csv(SENSORS, dtype=str)
    sensors["place"] = sensors["station"].where(sensors["agency"] == "Arpa Piemonte", "")
    rows = pd.concat([piedmont(raw / "piedmont-air" / "test"), emilia(raw / "arpae" / "archive-2026.json")])
    rows = rows.merge(sensors, on=["pollutant", "place", "sensor"])
    # An instrument can have two sensors (the agency renamed some): the one closest to the EEA counts.
    rows = rows[rows["pollutant"] == name].sort_values(["share_near", "days"], key=lambda c: c.astype(float))
    rows = rows.drop_duplicates(["sampling_point", "day"], keep="last")
    return rows.rename(columns={"sampling_point": "Samplingpoint"})[["station", "Samplingpoint", "day", "value"]]


def recognise():
    """One row for each sensor with the same values as an instrument used in training."""
    instruments = pd.read_csv(PROJECT / "analysis" / "instruments.csv")
    regions = pd.read_csv(PROJECT / "data" / "stations.csv").set_index("station")["region"]
    numbers = {str(s["station_id"]): s["eu_code"] for s in
               json.loads((RAW / "after-test" / "arpae-stations.json").read_text()) if s.get("eu_code")}
    agency = {"training": piedmont(RAW / "piedmont-air" / "training"),
              "July and November 2026": pd.concat([piedmont(RAW / "piedmont-air" / "after"),
                                                   emilia(RAW / "after-test" / "arpae-archive.json")])}
    found = []
    for label, sensors in agency.items():
        if label != "training":
            table.RAW, table.FIRST, table.LAST = RAW / "after-test", sensors["day"].min(), sensors["day"].max()
            # In summer time the hours of the EEA's provisional files are one hour late, so a day of NO2 is
            # cut one hour too early there (audit of 2026-12-20): only November is compared.
            sensors = sensors[(sensors["pollutant"] != "NO2") | (sensors["day"].dt.month == 11)].copy()
        sensors["station"] = sensors["place"].where(sensors["place"] != "", sensors["sensor"].map(numbers))
        for name in ("PM10", "PM2.5", "NO2"):
            mine = instruments[instruments["pollutant"] == name]
            both = table.valid_values(name, set(mine["station"])).merge(
                sensors[sensors["pollutant"] == name], on=["station", "day"], suffixes=("", "_agency"))
            both = both[both["Samplingpoint"].isin(mine["sampling_point"])]
            both["near"] = (both["value"] - both["value_agency"]).abs() <= 1
            counts = both.groupby(["station", "Samplingpoint", "sensor"])["near"].agg(["size", "mean"]).reset_index()
            found.append(counts.assign(pollutant=name, checked_on=label))
    found = pd.concat(found).rename(columns={"Samplingpoint": "sampling_point", "size": "days", "mean": "share_near"})
    found = found[found["days"] >= 10]
    compared = found[found["share_near"] < 0.95]
    print("compared, and not the same instrument:", compared.round(3).to_string(index=False), sep="\n")
    found = found[found["share_near"] >= 0.95]
    found = found[[key not in STARTED_AFTER for key in zip(found["pollutant"], found["station"], found["sensor"])]]
    # Arpae's PM2.5, Parco Bertozzi and Corte Brugnatella cannot be checked like this: the EEA does not have
    # them in those months. Arpae has one instrument for each station, so the number of the station is enough.
    others = instruments[instruments["station"].map(regions) == "Emilia-Romagna"].sort_values("new")
    others = others.drop_duplicates(["pollutant", "station"], keep="last")
    others = others[~others["sampling_point"].isin(pd.concat([found, compared])["sampling_point"])]
    others["sensor"] = others["station"].map({code: number for number, code in numbers.items()})
    found = pd.concat([found, others.dropna(subset=["sensor"])[["pollutant", "station", "sampling_point", "sensor"]]
                       .assign(checked_on="the station's number")])
    found["agency"] = np.where(found["station"].map(regions) == "Piedmont", "Arpa Piemonte", "Arpae")
    found = found.sort_values(["share_near", "days"]).drop_duplicates(["sampling_point", "sensor"], keep="last")
    found["share_near"] = found["share_near"].round(3)
    found["days"] = found["days"].astype("Int64")
    columns = ["pollutant", "station", "sampling_point", "agency", "sensor", "checked_on", "days", "share_near"]
    found.sort_values(["pollutant", "station", "sampling_point"])[columns].to_csv(SENSORS, index=False)
    print(found.groupby(["agency", "pollutant", "checked_on"]).size().to_string())
    missing = instruments[~instruments["sampling_point"].isin(found["sampling_point"])]
    print("without a sensor:", missing[["pollutant", "sampling_point", "last"]].to_string(), sep="\n")


if __name__ == "__main__":
    recognise()
