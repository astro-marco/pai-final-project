"""The table of the locked test year (2025-26), made with the same rules as the training one.

    .venv/bin/python -I analysis/final_table.py rehearse

Nothing is learned from the test year. What the training period decided is read from files:
which instrument counts for each station and its baseline (instruments.csv), which weather
stations are paired with it and their usual differences (weather-pairs.csv).

`rehearse` makes the table of 2024-25, a training year, with this same code, and compares it
with the rows of data/table.parquet: they must be the same. So the code is checked without
opening the test. The real table is made only by final_test.py, when the test is opened.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main_model  # noqa: E402
import measured_weather  # noqa: E402
import table  # noqa: E402

PROJECT = main_model.PROJECT
DATA = PROJECT / "data"
TEST_FOLDER = DATA / "test-2025-26"
ARPAE = Path("arpae") / "particles-2026.json"  # inside TEST_FOLDER (download.py)
# Below 3 µg/m³, what the instrument can see, Arpae gives no number, and the EEA gives 0, 1 or 2.
# On those days we use the typical value of such days in training, in Emilia-Romagna: the mean of
# their logarithms, with 0 raised to 1 as everywhere (903 days of PM10 and 1,543 of PM2.5).
UNDER_THE_LIMIT = {"PM10": 1.25, "PM2.5": 1.31}


def arpae_values(name, instruments, file):
    """Arpae's daily means of one pollutant, in the shape of table.valid_values.

    Arpae names the stations, so they are matched by name and province. Its numbers are those of
    the EEA (checked on PM10 in July and November 2026, outside training and test).
    """
    stations = pd.read_csv(DATA / "stations.csv").set_index("station")
    stations = stations[stations["region"] == "Emilia-Romagna"]
    short = lambda text: re.sub(r"[^a-z]", "", re.sub(r"\b(san|s\.) ", "s", text.lower()))
    mine = instruments[(instruments["pollutant"] == name) & instruments["station"].isin(stations.index)]
    mine = mine.sort_values("new").drop_duplicates("station", keep="last").set_index("station")["sampling_point"]
    known = {(short(stations.at[s, "name"]), stations.at[s, "province"]): s for s in mine.index}
    assert len(known) == len(mine)
    rows = pd.DataFrame(json.loads(file.read_text()))
    rows = rows[rows["inquinante"] == {"PM10": "pm10", "PM2.5": "pm25"}[name]]
    rows["station"] = [known.get((short(n), p)) for n, p in zip(rows["nome_stazione"], rows["sigla_provincia"])]
    under = rows["dato_sotto_soglia_rilevamento"].astype(str) == "True"
    rows["value"] = rows["valore"].astype(float).where(~under, UNDER_THE_LIMIT[name])
    rows = rows.dropna(subset=["station", "value"])
    rows["day"] = pd.to_datetime(rows["data"])
    rows["Samplingpoint"] = rows["station"].map(mine)
    assert not rows.duplicated(["station", "day"]).any() and (rows["value"] >= 0).all()
    return rows[["station", "Samplingpoint", "day", "value"]]


def pollution_of(name, instruments, days, raw):
    """Daily means (days x stations) of the instruments used in training, and their baselines."""
    mine = instruments[instruments["pollutant"] == name]
    values = table.valid_values(name, set(mine["station"]))
    if (raw / ARPAE).exists() and name in UNDER_THE_LIMIT:
        # Arpae's values, only for the instruments without a single one in the EEA's files of 2026.
        arpae = arpae_values(name, instruments, raw / ARPAE)
        there = set(values.loc[values["day"] >= arpae["day"].min(), "Samplingpoint"])
        arpae = arpae[~arpae["Samplingpoint"].isin(there)]
        print(f"{name}: {arpae['station'].nunique()} stations from Arpae in 2026")
        values = pd.concat([values, arpae], ignore_index=True)
    # An instrument that did not measure in training has no baseline, so it is left out.
    values = values.merge(mine[["sampling_point", "baseline", "new"]],
                          left_on="Samplingpoint", right_on="sampling_point")
    # If an old and a new instrument of a station measured on the same day, the new one counts.
    values = values.sort_values("new").drop_duplicates(["station", "day"], keep="last")
    return [values.pivot(index="day", columns="station", values=column).reindex(days)
            for column in ("value", "baseline")]


def local_weather(raw, reconstructed):
    """What the paired weather stations measured, as measured_weather.py does, with the training pairs."""
    measured_weather.MEASURED = raw / "measured"
    daily = pd.concat([measured_weather.emilia()[0], measured_weather.piedmont()[0]])
    names = measured_weather.VARIABLES
    pairs = pd.read_csv(PROJECT / "analysis" / "weather-pairs.csv")
    best = pairs.merge(daily, on=["place", "variable"])
    best = best.merge(reconstructed.melt(["station", "day"], names, "variable", "reconstructed"),
                      on=["station", "day", "variable"])
    best = best.sort_values("rank").drop_duplicates(["station", "day", "variable"])
    best["local"] = best["value"] - best["reconstructed"] - best["usual_difference"]
    wide = best.pivot(index=["station", "day"], columns="variable", values="local").reindex(columns=names)
    wide = reconstructed[["station", "day"]].merge(
        wide.add_prefix("local_").reset_index(), on=["station", "day"], how="left")
    print("share of station-days with a measure:", wide.drop(columns=["station", "day"]).notna().mean().round(3).to_dict())
    return wide.fillna(0.0)


def make(period, folder, raw):
    """The rows of one year for each pollutant, as main_model.load gives those of training.

    `folder` has weather.parquet, bulletins.csv and strike-days.csv; `raw` has eea/ and measured/.
    """
    first, last = pd.Timestamp(period["from"]), pd.Timestamp(period["to"])
    table.FIRST, table.LAST, table.DAYS = first, last, pd.date_range(first, last)
    table.TRAIN, table.DATA, table.RAW = period, folder, raw
    stations = pd.read_csv(DATA / "stations.csv", dtype={"municipality_code": str})
    stations["municipality_code"] = stations["municipality_code"].str.zfill(6)
    instruments = pd.read_csv(PROJECT / "analysis" / "instruments.csv")
    everyday = pd.date_range(first - pd.Timedelta(days=table.PAST), last)
    pollution = {name: pollution_of(name, instruments, everyday, raw) for name in main_model.POLLUTANTS}
    pm10_from = table.nearest_pm10(stations, set(instruments.loc[instruments["pollutant"] == "PM10", "station"]))

    table.RAW = DATA / "raw"  # Piedmont's record of restrictions is one file for all the years
    common = table.calendar(stations).merge(table.weather(stations), on=["station", "day"], validate="1:1")
    common["years"] = (common["day"] - main_model.FIRST).dt.days / 365.25  # the trend goes on from training
    common = common.merge(local_weather(raw, common), on=["station", "day"], validate="1:1")
    common = common.merge(stations[["station", "region", "province"]], on="station")
    common = common.merge(table.long(table.restrictions(stations), "P"), on=["station", "day"], how="left")
    assert len(common) == len(stations) * len(table.DAYS)

    logs = {name: np.log10(values.clip(lower=1)) for name, (values, _) in pollution.items()}
    tables = {}
    for name in main_model.POLLUTANTS:
        rows = table.long(logs[name], "y").merge(common, on=["station", "day"])
        rows = rows.merge(table.long(pollution[name][1], "baseline"), on=["station", "day"], validate="1:1")
        past = {column: wide for column, wide in table.past_days(logs[name]).items()}
        if name != "PM10":
            near = pd.DataFrame({s: logs["PM10"].get(pm10_from[s], pd.Series(np.nan, everyday)) for s in logs[name]})
            past |= {"pm10_" + column: wide for column, wide in table.past_days(near).items()}
        for column, wide in past.items():
            rows = rows.merge(table.long(wide, column), on=["station", "day"], how="left")
        rows = rows.dropna(subset=["P", *past])
        rows.insert(0, "pollutant", name)
        rows["P"] = rows["P"].astype(int)
        tables[name] = rows.reset_index(drop=True)
        assert rows["day"].between(first, last).all() and not rows.duplicated(["station", "day"]).any()
        assert rows.notna().all().all()
    return tables


def rehearse():
    """2024-25 made with this code against the same rows of the training table."""
    period = {key: main_model.LOCK["validation"][key] for key in ("from", "to")}
    raw = DATA / "raw"
    with tempfile.TemporaryDirectory() as folder:  # only the 13 months needed of Emilia-Romagna's weather
        small = Path(folder)
        (small / "eea").symlink_to(raw / "eea")
        (small / "measured" / "emilia").mkdir(parents=True)
        for name in ("piedmont", "piedmont-stations.json"):
            (small / "measured" / name).symlink_to(raw / "measured" / name)
        for path in (raw / "measured" / "emilia").glob("*.json.gz"):
            if "2024-06" <= path.name[:7] <= "2025-06":
                (small / "measured" / "emilia" / path.name).symlink_to(path)
        made = make(period, DATA, small)
    failed = 0
    for name, real in main_model.load().items():
        real = real[real["day"] >= period["from"]].sort_values(["station", "day"]).reset_index(drop=True)
        ours = made[name].sort_values(["station", "day"]).reset_index(drop=True)
        same_rows = real[["station", "day"]].equals(ours[["station", "day"]])
        print(f"{name}: {len(real)} rows in the training table, {len(ours)} made here; the same rows: {same_rows}")
        failed += not same_rows
        columns = [c for c in ours if c in real and c not in ("station", "day")]
        for column in columns if same_rows else []:
            if pd.api.types.is_numeric_dtype(real[column]):
                # The usual differences of the weather pairs are saved with 4 decimals.
                far = (real[column].astype(float) - ours[column].astype(float)).abs().max()
                ok = far <= (1e-4 if column.startswith("local_") else 1e-9)
            else:
                ok, far = (real[column] == ours[column]).all(), "text"
            if not ok:
                print(f"  DIFFERENT: {column}, up to {far}")
                failed += 1
        if same_rows:
            print(f"  compared {len(columns)} columns")
    print("\nThe same table." if not failed else f"\n{failed} DIFFERENCES.")
    return failed


if __name__ == "__main__":
    if sys.argv[1:] != ["rehearse"]:
        sys.exit("Only `rehearse` runs from here: the real table is made by final_test.py.")
    sys.exit(1 if rehearse() else 0)
