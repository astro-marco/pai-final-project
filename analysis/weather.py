"""Make data/weather.parquet: one row per station and hour, in Greenwich time.

Run from the project folder, after "download.py weather":

    .venv/bin/python -I analysis/weather.py

Open-Meteo has no boundary layer height from January to June 2024. We fill it
with the same ERA5 data taken from Copernicus, after checking that the two
sources agree in November and December 2023, where we have both.

With the word "test" at the end it does the same for 2025-26, inside
data/test-2025-26/, where nothing has to be filled.
"""

import json
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"
TEST = sys.argv[1:2] == ["test"]  # the locked test year, in its own folder (download.py)
WEATHER = PROJECT / "data" / "test-2025-26" / "weather" if TEST else RAW / "weather"
OUT = PROJECT / "data" / "test-2025-26" if TEST else PROJECT / "data"

NAMES = {
    "temperature_2m": "temperature",  # degrees Celsius
    "relative_humidity_2m": "humidity",  # %
    "precipitation": "rain",  # mm
    "pressure_msl": "pressure",  # hPa, at sea level
    "boundary_layer_height": "boundary_layer",  # m
    "wind_speed_10m": "wind",  # km/h
    "wind_direction_10m": "direction",  # degrees the wind comes from
}


def copernicus():
    """Boundary layer height from Copernicus: time x latitude x longitude."""
    parts = []
    for path in sorted((RAW / "copernicus").glob("boundary-layer-*.nc")):
        with h5py.File(path) as file:
            times = pd.to_datetime(file["valid_time"][:], unit="s")
            parts.append(pd.Series(list(file["blh"][:]), index=times))
            latitudes, longitudes = file["latitude"][:], file["longitude"][:]
    heights = pd.concat(parts).sort_index()
    return heights.index, np.stack(heights.to_numpy()), latitudes, longitudes


times, heights, latitudes, longitudes = copernicus()
tables = []
for path in sorted(WEATHER.glob("*.json")):
    content = json.loads(path.read_text())
    table = pd.DataFrame(content["hourly"]).rename(columns=NAMES)
    table["time"] = pd.to_datetime(table["time"])

    # The Copernicus values of this station's grid cell, rounded to 5 m as
    # Open-Meteo does.
    row = np.flatnonzero(np.isclose(latitudes, content["latitude"], atol=0.01)).item()
    column = np.flatnonzero(np.isclose(longitudes, content["longitude"], atol=0.01)).item()
    ours = pd.Series(np.round(heights[:, row, column] / 5) * 5, index=times)
    ours = table["time"].map(ours)
    assert TEST or (ours - table["boundary_layer"]).abs().max() <= 5, path.stem
    table["boundary_layer"] = table["boundary_layer"].fillna(ours)

    # Wind as two numbers: how much blows from the east, how much from the north.
    angle = np.radians(table.pop("direction"))
    table["wind_from_east"] = table["wind"] * np.sin(angle)
    table["wind_from_north"] = table["wind"] * np.cos(angle)

    table.insert(0, "station", path.stem)
    tables.append(table)

weather = pd.concat(tables, ignore_index=True)
assert weather.notna().all().all()
weather.to_parquet(OUT / "weather.parquet", index=False)
print(weather.station.nunique(), "stations,", len(weather), "hours, no gaps")
