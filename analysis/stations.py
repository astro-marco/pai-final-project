"""Make data/stations.csv: one row per monitoring station we can use.

Run from the project folder, after "download.py stations" and "download.py eea":

    .venv/bin/python -I analysis/stations.py

A station is kept if it has pollution data in the training seasons. Stations
outside the zones that the anti-smog measures cover (mostly mountains) are
kept too, marked "not covered": there P is always 0. Pollution values are
never read here, only station codes.
"""

import csv
import io
import json
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"
LISTS = RAW / "stations"
TRAIN = json.loads((PROJECT / "analysis" / "locked-test-set.json").read_text())["train"]

# The region's list still uses the codes these towns had before their province
# changed (or, for Trivero, before it merged into Valdilana).
NEW_CODES = {
    "002012": "096004",  # Biella
    "002046": "096020",  # Cossato
    "002149": "096088",  # Trivero, now Valdilana
    "003010": "103006",  # Baceno
    "003061": "103028",  # Domodossola
    "003110": "103050",  # Omegna
    "003156": "103072",  # Verbania
}


def eea_codes():
    """The codes of all stations in the EEA files (codes only, no values)."""
    codes = set()
    for path in (RAW / "eea").glob("*/*.zip"):
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                content = io.BytesIO(archive.read(name))
                points = pq.read_table(content, columns=["Samplingpoint"])
                for point in points["Samplingpoint"].unique().to_pylist():
                    codes.add(re.search(r"IT\d{4}[A-Z]", point).group())
    return codes


def municipalities():
    """ISTAT's list: code -> (name, province)."""
    result = {}
    with open(RAW / "istat" / "Elenco-comuni-italiani.csv", encoding="latin-1") as file:
        for row in csv.reader(file, delimiter=";"):
            if len(row) > 14 and re.fullmatch(r"\d{6}", row[4]):
                result[row[4]] = (row[6], row[14])
    return result


def piedmont(codes, towns):
    record = json.loads((RAW / "piedmont" / "semaforo.storico.json").read_text())["data"]
    zones = {}
    for code, _, _, _, zone, day, _ in record:
        if TRAIN["from"] <= day <= TRAIN["to"]:
            zones.setdefault(code, set()).add(zone)

    rows = []
    for town in json.loads((LISTS / "piedmont-stations.json").read_text()):
        for station in town["records"]:
            code = (station["codice_eoi"] or "").strip()
            if code not in codes or station["data_fine"] is not None:
                continue
            istat = NEW_CODES.get(town["codice_istat_comune"], town["codice_istat_comune"])
            name, province = towns[istat]
            (zone,) = zones.get(istat, {"not covered"})
            rows.append(
                [code, station["denominazione"], "Piedmont", province, istat, name, zone,
                 station["latitudine"], station["longitudine"], station["quota_stazione"],
                 station["utm_x"], station["utm_y"]]
            )
    return rows


def emilia(codes, towns):
    by_name = {name: code for code, (name, _) in towns.items()}
    rows = []
    for station in json.loads((LISTS / "emilia-stations.json").read_text()):
        if station["eu_code"] not in codes:
            continue
        istat = by_name[station["comune"]]
        place = station["geo_point_3d"]
        zone = station["zona"].split()[0]
        # The measures cover the plain and Bologna, not the mountains (IT0891).
        rows.append(
            [station["eu_code"], station["station_name"], "Emilia-Romagna",
             towns[istat][1], istat, towns[istat][0],
             "not covered" if zone == "IT0891" else zone,
             place["lat"], place["lon"], station["altitudine"], None, None]
        )
    return rows


codes, towns = eea_codes(), municipalities()
table = pd.DataFrame(
    piedmont(codes, towns) + emilia(codes, towns),
    columns=["station", "name", "region", "province", "municipality_code",
             "municipality", "zone", "latitude", "longitude", "altitude", "x", "y"],
)
assert table.station.is_unique

# Cavallermaggiore has its position only in metres (x, y). We learn how metres
# turn into degrees from the other Piedmont stations; weather is on a 25 km
# grid, so this is far more precise than we need.
known = table[table.x.notna() & table.latitude.notna()]
missing = table.latitude.isna()


def terms(rows):
    x, y = (rows.x - 400_000) / 1e5, (rows.y - 5_000_000) / 1e5
    return np.column_stack([np.ones(len(rows)), x, y, x * x, x * y, y * y]).astype(float)


for column in ("latitude", "longitude"):
    weights = np.linalg.lstsq(terms(known), known[column].astype(float), rcond=None)[0]
    print(column, "largest error (degrees):",
          abs(terms(known) @ weights - known[column]).max().round(5))
    table.loc[missing, column] = terms(table[missing]) @ weights
print(table[missing][["name", "latitude", "longitude"]].to_string())

# The region's list has no altitude for Gherardi (Jolanda di Savoia, on the Po
# delta). This one is from Open-Meteo's elevation service.
table.loc[table.station == "IT1179A", "altitude"] = -3
assert table.altitude.notna().all()

print("not covered:", ", ".join(table[table.zone == "not covered"].name))
table = table.drop(columns=["x", "y"])
print(table.groupby("region").size().to_string())
table.round(5).to_csv(PROJECT / "data" / "stations.csv", index=False)
