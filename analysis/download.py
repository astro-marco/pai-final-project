"""Download the raw data into data/raw/, one folder per source.

Run from the project folder, with the name of one source:

    .venv/bin/python -I analysis/download.py piedmont
    .venv/bin/python -I analysis/download.py emilia
    .venv/bin/python -I analysis/download.py istat
    .venv/bin/python -I analysis/download.py eea
    .venv/bin/python -I analysis/download.py stations
    .venv/bin/python -I analysis/download.py weather    (after analysis/stations.py)
    .venv/bin/python -I analysis/download.py strikes
    .venv/bin/python -I analysis/download.py measured_emilia    (after stations.py)
    .venv/bin/python -I analysis/download.py measured_piedmont  (after stations.py)

Pollution is asked for only up to the end of the training period.

The locked test year (2025-26) is downloaded with the word "test" after the
source, into data/test-2025-26/, a folder that no other script reads until the
final test (the student's OK, 2026-12-20). Nothing here prints a value:

    .venv/bin/python -I analysis/download.py eea test
    .venv/bin/python -I analysis/download.py arpae_air test
    .venv/bin/python -I analysis/download.py piedmont_air test

To recognise the agencies' instruments (analysis/agency_air.py), outside the test year:

    .venv/bin/python -I analysis/download.py piedmont_air
    .venv/bin/python -I analysis/download.py after_test
"""

import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"
LOCK = json.loads((PROJECT / "analysis" / "locked-test-set.json").read_text())
PERIOD = LOCK["train"]
TEST = sys.argv[2:3] == ["test"]

ARPAE = (
    "https://www.arpae.it/it/temi-ambientali/aria/liberiamo-laria/"
    "bollettino-misure-emergenziali/archivio-bollettini-emergenziali/"
)
# Season -> folder name on Arpae's site.
ARPAE_SEASONS = {
    "2021-22": "stagione-2021-2022",
    "2022-23": "stagione-2022-2023-1",
    "2023-24": "stagione-2023-2024",
    "2024-25": "stagione-2024-2025",
}
if TEST:
    RAW = PROJECT / "data" / "test-2025-26"
    PERIOD = LOCK["locked_test"]
    ARPAE_SEASONS = {"2025-26": "stagione-2025-2026"}
ARPAE_DATA = "https://dati.arpae.it/api/explore/v2.1/catalog/datasets/"
WEATHER = "https://archive-api.open-meteo.com/v1/archive"
WEATHER_VARIABLES = (
    "temperature_2m,relative_humidity_2m,precipitation,pressure_msl,"
    "boundary_layer_height,wind_speed_10m,wind_direction_10m"
)
STRIKES = "https://cgsse.it/calendario-scioperi"
EEA = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/ParquetFile"


def read_url(url, body=None, timeout=120):
    """Return the bytes at a web address (a POST request if body is given).

    We use curl, because this Python has no list of trusted certificates
    and curl uses the one that comes with the computer.
    """
    command = ["curl", "--silent", "--show-error", "--fail", "--location"]
    command += ["--globoff", "--max-time", str(timeout)]
    if body is not None:
        command += ["--header", "Content-Type: application/json"]
        command += ["--data", json.dumps(body)]
    for attempt in range(4):  # a connection can break halfway
        done = subprocess.run(command + ["--", url], stdout=subprocess.PIPE)
        if done.returncode == 0:
            return done.stdout
        time.sleep(5)
    sys.exit(f"The download failed four times (curl's error {done.returncode}): {url}")


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    print(f"{path.relative_to(PROJECT)}  {len(content) / 1e6:.2f} MB", flush=True)


def piedmont():
    url = "https://www.arpa.piemonte.it/rischi_naturali/semaforo.storico.json"
    save(RAW / "piedmont" / "semaforo.storico.json", read_url(url, timeout=600))


def istat():
    base = "https://www.istat.it/storage/"
    save(
        RAW / "istat" / "Elenco-comuni-italiani.csv",
        read_url(base + "codici-unita-amministrative/Elenco-comuni-italiani.csv"),
    )
    save(
        RAW / "istat" / "Limiti01012025_g.zip",
        read_url(
            base + "cartografia/confini_amministrativi/generalizzati/2025/"
            "Limiti01012025_g.zip",
            timeout=600,
        ),
    )


def emilia():
    for season, folder in ARPAE_SEASONS.items():
        links = set()
        for start in range(0, 300, 30):
            page = read_url(f"{ARPAE}{folder}?b_start:int={start}").decode("utf-8")
            pattern = re.escape(ARPAE + folder) + r"/[^\"/]+?(?=/view\")"
            found = set(re.findall(r'href="(' + pattern + r")", page))
            if not found - links:
                break
            links |= found
            time.sleep(0.5)
        print(season, len(links), "bulletins listed", flush=True)
        for link in sorted(links):
            name = link.rsplit("/", 1)[1]
            if not name.endswith(".pdf"):
                name += ".pdf"
            path = RAW / "emilia" / season / name
            if path.exists():
                continue
            content = read_url(link + "/@@download/file")
            if not content.startswith(b"%PDF"):
                print("NOT A PDF, skipped:", link, flush=True)
                continue
            save(path, content)
            time.sleep(0.4)


def eea_period(pollutant, begin, end):
    """Download one pollutant from begin to end (midnight).

    The EEA keeps a value only if its interval ends by the time we ask for, so
    we ask up to midnight: ending one second earlier loses the last day.

    The EEA refuses large requests, so a refused period is cut in half.
    """
    path = RAW / "eea" / pollutant / f"{begin:%Y-%m-%d}_{end:%Y-%m-%d}.zip"
    if path.exists():
        return
    body = {
        "countries": ["IT"],
        "cities": [],
        "pollutants": [pollutant],
        # 2 is verified data, 1 is not verified yet: on 2026-12-20 the EEA had no verified
        # data for 2026 (MODEL.md, "Data cleaning rules").
        "dataset": 1 if TEST and begin.year == 2026 else 2,
        "source": "API",
        "dateTimeStart": f"{begin:%Y-%m-%dT00:00:00Z}",
        "dateTimeEnd": f"{end:%Y-%m-%dT00:00:00Z}",
    }
    for attempt in range(3):
        try:
            content = read_url(EEA, body, timeout=600)
            break
        except subprocess.CalledProcessError:
            if (end - begin).days > 2 and attempt == 1:
                middle = begin + timedelta(days=(end - begin).days // 2)
                eea_period(pollutant, begin, middle)
                eea_period(pollutant, middle, end)
                return
            time.sleep(5)
    else:
        raise RuntimeError(f"could not download {pollutant} from {begin}")
    if not content.startswith(b"PK"):
        raise RuntimeError(f"not a zip: {pollutant} {begin} {content[:200]}")
    save(path, content)


def eea():
    start = datetime.fromisoformat(PERIOD["from"]) - timedelta(days=15)
    last = datetime.fromisoformat(PERIOD["to"]) + timedelta(days=1)
    edges = [start]
    while edges[-1] < last:
        year, month = edges[-1].year, edges[-1].month
        edges.append(min(last, datetime(year + month // 12, month % 12 + 1, 1)))
    for pollutant in ("PM10", "PM2.5", "NO2"):
        for begin, end in zip(edges, edges[1:]):
            eea_period(pollutant, begin, end)


def stations():
    """Download where the stations are, and Emilia-Romagna's zones (plain, mountains)."""
    lists = {
        "emilia-stations.json": ARPAE_DATA
        + "aria-stazioni-di-rilevamento-qualita-dell-aria-nella-regione-emilia-romagna/exports/json",
        "emilia-zones.json": ARPAE_DATA + "aria-zonizzazione-regionale/exports/json",
        "piedmont-stations.json": "https://aria.ambiente.piemonte.it/ariaweb/awws/airdbService/stations",
    }
    for name, url in lists.items():
        save(RAW / "stations" / name, read_url(url))


def weather():
    """Download hourly ERA5 weather at each station, in Greenwich time (GMT)."""
    first = datetime.fromisoformat(PERIOD["from"]) - timedelta(days=1)
    last = datetime.fromisoformat(PERIOD["to"])
    with open(PROJECT / "data" / "stations.csv") as file:
        places = list(csv.DictReader(file))
    for place in places:
        path = RAW / "weather" / f"{place['station']}.json"
        if path.exists():
            continue
        url = (
            f"{WEATHER}?latitude={place['latitude']}&longitude={place['longitude']}"
            f"&start_date={first:%Y-%m-%d}&end_date={last:%Y-%m-%d}"
            f"&hourly={WEATHER_VARIABLES}&models=era5&timezone=GMT"
        )
        content = read_url(url, timeout=300)
        hours = len(json.loads(content)["hourly"]["time"])
        assert hours == ((last - first).days + 1) * 24, (place["station"], hours)
        save(path, content)
        # One request of four years counts as about 105, and 5,000 an hour are free.
        time.sleep(80 * hours / (1462 * 24))


# The calendar's own codes for the sectors that can stop buses and trains.
STRIKE_SECTORS = {
    "local": [112],
    "other": [110, 382, 384, 386, 388, 390, 374, 376, 378, 380, 25538],
}


def strike_pages(name, sectors, start, end):
    """Download the strikes that start and end between two days."""
    # The "active" box leaves out the strikes that were revoked.
    query = f"?data_inizio={start:%Y-%m-%d}&data_fine={end:%Y-%m-%d}&attivo=1"
    query += "".join(f"&settore%5B%5D={sector}" for sector in sectors)
    # The site changes the order of the strikes of the same day at every
    # request, so a strike can slip between two pages. Read all the pages again
    # until the strikes found are as many as the pages say.
    seen = set()
    for attempt in range(12):
        number, last = 0, 0
        while number <= last:
            path = RAW / "strikes" / "transport" / f"{name}-{attempt:02}-{number:02}.html"
            if path.exists():
                content = path.read_bytes()
            else:
                content = read_url(f"{STRIKES}{query}&page={number}")
                time.sleep(1.5)
                save(path, content)
            found = set(re.findall(rb"dettaglio-sciopero/(\d+)", content))
            seen |= found
            pages = re.findall(rb"[?&;]page=(\d+)", content)
            last = max([last] + [int(page) for page in pages])
            number += 1
        expected = 15 * last + len(found)
        if len(seen) == expected:
            return
    print(f"WARNING: {name} has {len(seen)} strikes out of {expected}")


def strikes():
    """Download the strikes in transport that were not called off."""
    start = datetime.fromisoformat(PERIOD["from"])
    last = datetime.fromisoformat(PERIOD["to"])
    while start < last:
        next_month = (start + timedelta(days=32)).replace(day=1)
        for group, sectors in STRIKE_SECTORS.items():
            name = f"{start:%Y-%m}-{group}"
            strike_pages(name, sectors, start, next_month - timedelta(days=1))
            # The calendar leaves out a strike that goes on into the next
            # month, so ask again for the days around the end of the month.
            if next_month < last:
                around = timedelta(days=5)
                strike_pages(f"{name}-end", sectors, next_month - around, next_month + around)
        start = next_month


def strike_details():
    """Download the page of each strike listed by strikes.py."""
    with open(RAW / "strike-list.csv" if TEST else PROJECT / "data" / "strike-list.csv", newline="") as file:
        numbers = [row["number"] for row in csv.DictReader(file)]
    for number in numbers:
        path = RAW / "strikes" / "details" / f"{number}.html"
        if not path.exists():
            save(path, read_url(f"{STRIKES}/dettaglio-sciopero/{number}"))
            time.sleep(1.5)


# Weather measured by the two regions' own networks, for versions B and C.
ARPAE_WEATHER = "https://dati-simc.arpae.it/opendata/osservati/meteo/storico/"
ARPA_WEATHER = "https://utility.arpa.piemonte.it/meteoidro/"
# Piedmont's names for the instruments: temperature, rain, humidity, wind speed.
ARPA_SENSORS = ["TERMA", "PLUV", "IGRO", "VELS"]


def measured_emilia():
    """Download the measured weather of Emilia-Romagna, one file for each month."""
    for month in months():
        path = RAW / "measured" / "emilia" / f"{month}.json.gz"
        if not path.exists():
            save(path, read_url(f"{ARPAE_WEATHER}{month}.json.gz", timeout=900))
            time.sleep(2)


def months():
    """The months of the training period, such as 2021-07."""
    start = datetime.fromisoformat(PERIOD["from"])
    last = datetime.fromisoformat(PERIOD["to"])
    while start < last:
        yield f"{start:%Y-%m}"
        start = (start + timedelta(days=32)).replace(day=1)


def measured_piedmont():
    """Download daily measured weather near our Piedmont stations."""
    if TEST:  # the same weather stations as in training, so the pairs stay the same
        return piedmont_days(path.stem for path in (PROJECT / "data/raw/measured/piedmont").glob("*.json"))
    path = RAW / "measured" / "piedmont-stations.json"
    if not path.exists():
        save(path, read_url(ARPA_WEATHER + "stazione_meteorologica/"))
    weather_stations = json.loads(path.read_bytes())["results"]
    with open(PROJECT / "data" / "stations.csv") as file:
        places = [row for row in csv.DictReader(file) if row["region"] == "Piedmont"]
    points = set()
    for place in places:
        for sensor in ARPA_SENSORS:
            near = []
            for station in weather_stations:
                dates = [x for x in station["sensori_meteo"] if x["id_parametro"] == sensor]
                starts = [x["data_inizio"] for x in dates]
                ends = [x["data_fine"] or "9999" for x in dates]
                if not dates or min(starts) > PERIOD["from"]:
                    continue
                if max(ends) < PERIOD["to"]:
                    continue
                south = station["latitudine_n_wgs84_d"] - float(place["latitude"])
                east = station["longitudine_e_wgs84_d"] - float(place["longitude"])
                # 1 degree is 111 km, but only 0.7 times as much from west to east.
                near.append((111 * (south**2 + (0.7 * east) ** 2) ** 0.5, station))
            near.sort(key=lambda pair: pair[0])
            # The second nearest is there in case the first has long gaps.
            points |= {x["fk_id_punto_misura_meteo"].split("/")[-2] for _, x in near[:2]}
    piedmont_days(points)


def piedmont_days(points):
    """Download the daily weather of these stations, one file for each."""
    points = sorted(points)
    print(len(points), "weather stations")
    for point in points:
        path = RAW / "measured" / "piedmont" / f"{point}.json"
        if path.exists():
            continue
        days, url = [], (
            f"{ARPA_WEATHER}dati_giornalieri_meteo/?fk_id_punto_misura_meteo={point}"
            f"&data_min={PERIOD['from']}&data_max={PERIOD['to']}"
        )
        while url:
            page = json.loads(read_url(url))
            days += page["results"]
            url = page["next"]
            time.sleep(1)
        assert all(PERIOD["from"] <= x["data"] <= PERIOD["to"] for x in days)
        save(path, json.dumps(days).encode())


# The agencies' own pollution data, to fill what the EEA's files of the test year do not have yet
# (the student's idea, 2026-12-20). `agency_air.py` uses them.
ARPAE_ARCHIVE = "https://apps.arpae.it/REST/qa_archivio_dati_public"
PIEDMONT_AIR = "https://aria.ambiente.piemonte.it/ariaweb/"
# The test year, and the two periods used only to recognise the instruments: one inside the
# training years, one after the test year (the EEA's files of 2026 are needed there).
AIR_PERIODS = {"test": [(LOCK["locked_test"]["from"], LOCK["locked_test"]["to"])],
               "training": [("2024-01-01", "2024-04-30"), ("2024-09-01", "2024-12-31"), ("2025-03-01", "2025-06-30")],
               "after": [("2026-07-01", "2026-07-31"), ("2026-11-01", "2026-11-30")]}


def arpae_rows(name, begin, end):
    """Rows of Arpae's public archive: station, pollutant, time, value."""
    period = {"$gte": begin + "T00:00:00+01:00", "$lt": end + "T00:00:00+01:00"}
    where = quote(json.dumps({"parameter_name": name, "reftime": period}))
    rows = json.loads(read_url(f"{ARPAE_ARCHIVE}?where={where}&max_results=5000", timeout=300))["_items"]
    assert len(rows) < 5000
    return [[row["station_id"], name, row["reftime"], row["value"]] for row in rows]


def arpae_hours(begin, end):
    """The hours of NO2 of all the stations, `end` excluded, three days at a time (5,000 rows at most)."""
    day, last, found = datetime.fromisoformat(begin), datetime.fromisoformat(end), []
    while day < last:
        after = min(day + timedelta(days=3), last)
        found += arpae_rows("NO2", f"{day:%Y-%m-%d}", f"{after:%Y-%m-%d}")
        day = after
    return found


def arpae_air():
    """Arpae's public archive, January to June 2026: PM10, PM2.5 and NO2 of all the stations."""
    assert TEST, "only for the test year"
    found = []
    for month in range(1, 7):
        # The archive writes the day of PM10 and PM2.5 at its end: the mean of 1 January has the date of 2 January.
        for name in ("PM10", "PM2.5"):
            found += arpae_rows(name, f"2026-{month:02d}-02", f"2026-{month + 1:02d}-02")
        found += arpae_hours(f"2026-{month:02d}-01", f"2026-{month + 1:02d}-01")
    save(RAW / "arpae" / "archive-2026.json", json.dumps(found).encode())


def piedmont_air():
    """Arpa Piemonte's daily PM10 and PM2.5 and hourly NO2: every sensor of our stations."""
    with (PROJECT / "data" / "stations.csv").open() as file:
        ours = {row["station"] for row in csv.DictReader(file) if row["region"] == "Piedmont"}
    service = PIEDMONT_AIR + "awws/airdbService/"
    places = {record["codice_eoi"]: f"{place['codice_istat_comune']}.{place['progr_punto_com']}"
              for place in json.loads(read_url(service + "stations")) for record in place["records"]
              if record["codice_eoi"] in ours and record["data_fine"] is None}
    assert set(places) == ours
    milliseconds = lambda day: int(datetime.fromisoformat(day).timestamp() * 1000)
    for label in (["test"] if TEST else ["training", "after"]):
        for station, place in sorted(places.items()):
            path = RAW / "piedmont-air" / label / f"{station}.json"
            if path.exists():
                continue
            found = []
            for begin, end in AIR_PERIODS[label]:
                when = f"?beginDate={milliseconds(begin)}&endDate={milliseconds(end)}&publicView=true"
                sensors = [("NO2", "04")]
                for kind in json.loads(read_url(f"{service}sensorcategories/{place}.13/sensortypenames{when}")):
                    if kind["name"] in ("PM10", "PM2.5"):
                        names = json.loads(read_url(f"{service}sensortypes/{kind['key']}/sensornames{when}"))
                        # "H": the same instrument hour by hour; the daily means are enough.
                        sensors += [(kind["name"], n["key"].split(".", 2)[2]) for n in names if n["key"][-1] != "H"]
                for name, sensor in sensors:
                    body = {"periodo_da": f"{datetime.fromisoformat(begin):%d%m%Y}",
                            "periodo_a": f"{datetime.fromisoformat(end):%d%m%Y}", "flag_validato": False,
                            "formato": "json", "stazioni": [{"id_stazione": place, "parametri": [sensor]}]}
                    url = PIEDMONT_AIR + "ariaws/rest/getRilevamenti?offset=0&limit=20000"
                    answer = json.loads(read_url(url, body, timeout=300))
                    assert answer["resultTotalCount"] == len(answer["risultati"])
                    # State V: validated by the agency. The others are missing, not valid or not yet checked.
                    found += [[name, sensor, r["data"], r["ora"], r["valore"]]
                              for r in answer["risultati"] if r["stato"] == "V"]
            save(path, json.dumps(found).encode())


def after_test():
    """July and November 2026, after the test year, used only to recognise the instruments: EEA and Arpae."""
    folder = RAW / "after-test"
    months = (("2026-07-01", "2026-08-01"), ("2026-11-01", "2026-12-01"))
    for pollutant in ("PM10", "PM2.5", "NO2"):
        for begin, end in months:
            body = {"countries": ["IT"], "cities": [], "pollutants": [pollutant], "dataset": 1, "source": "API",
                    "dateTimeStart": begin + "T00:00:00Z", "dateTimeEnd": end + "T00:00:00Z"}
            path = folder / "eea" / pollutant / f"{begin}_{end}.zip"
            if not path.exists():
                save(path, read_url(EEA, body, timeout=600))
    found = []
    for begin, end in months:
        for name in ("PM10", "PM2.5"):
            found += arpae_rows(name, begin[:-1] + "2", end[:-1] + "2")
        found += arpae_hours(begin, begin[:-2] + "16")
    save(folder / "arpae-archive.json", json.dumps(found).encode())
    names = "aria-stazioni-di-rilevamento-qualita-dell-aria-nella-regione-emilia-romagna/exports/json"
    save(folder / "arpae-stations.json", read_url(ARPAE_DATA + names))


if __name__ == "__main__":
    sources = [piedmont, istat, emilia, eea, after_test, arpae_air, piedmont_air, stations, weather, strikes, strike_details,
               measured_emilia, measured_piedmont]
    {source.__name__: source for source in sources}[sys.argv[1]]()
