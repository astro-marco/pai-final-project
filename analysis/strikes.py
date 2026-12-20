"""Find the transport and general strikes in Piedmont and Emilia-Romagna.

Reads the calendar of the Commissione di garanzia sciopero, downloaded by
download.py ("strikes"), and writes data/strike-list.csv, one row per strike.
download.py ("strike_details") then downloads the page of each one, which says
how many hours it lasts.
"""

import csv
import html
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PAGES = PROJECT / "data" / "raw" / "strikes" / "transport"
LIST = PROJECT / "data" / "strike-list.csv"
if sys.argv[1:2] == ["test"]:  # the locked test year, in its own folder (download.py)
    PAGES = PROJECT / "data" / "test-2025-26" / "strikes" / "transport"
    LIST = PROJECT / "data" / "test-2025-26" / "strike-list.csv"
PIEDMONT = ["TO", "VC", "NO", "CN", "AT", "AL", "BI", "VB"]
EMILIA = ["PC", "PR", "RE", "MO", "BO", "FE", "RA", "FC", "RN"]
PLACES = {
    "sciopero nazionale": PIEDMONT + EMILIA,
    "PIEMONTE": PIEDMONT, "EMILIA ROMAGNA": EMILIA,
    "TORINO": ["TO"], "VERCELLI": ["VC"], "NOVARA": ["NO"], "CUNEO": ["CN"],
    "ASTI": ["AT"], "ALESSANDRIA": ["AL"], "BIELLA": ["BI"],
    "VERBANO-CUSIO-OSSOLA": ["VB"], "OVADA": ["AL"],
    "PIACENZA": ["PC"], "PARMA": ["PR"], "REGGIO NELL'EMILIA": ["RE"],
    "MODENA": ["MO"], "BOLOGNA": ["BO"], "FERRARA": ["FE"], "RAVENNA": ["RA"],
    "FORLI'-CESENA": ["FC"], "FORLI'": ["FC"], "CESENA": ["FC"], "RIMINI": ["RN"],
}


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def read_list():
    """Return every strike of the calendar's pages, by its number."""
    strikes = {}
    for path in sorted(PAGES.glob("*.html")):
        page = path.read_text(encoding="utf-8")
        for block in page.split('class="a-row-settore"')[1:]:
            number = re.search(r"dettaglio-sciopero/(\d+)", block)
            if number is None:  # the row with the column titles
                continue
            fields = {}
            pattern = r'label-sciopero">\s*([^<]*?)\s*</div>(.*?)(?=<div class="[^"]*label-sciopero|$)'
            for label, value in re.findall(pattern, block, re.S):
                # A national strike is shown as a picture, with this text.
                pictures = re.findall(r'alt="([^"]*)"', value) if "Ambito" in label else []
                fields[label] = clean(value + " " + " ".join(pictures))
            strikes[number[1]] = fields
    return strikes


def main():
    rows = []
    for number, fields in sorted(read_list().items()):
        places = [place.strip() for place in fields["Ambito geografico"].split(",")]
        provinces = sorted({code for place in places for code in PLACES.get(place, [])})
        if not provinces:
            continue
        days = [f"{d[6:]}-{d[3:5]}-{d[:2]}" for d in re.findall(r"\d\d-\d\d-\d{4}", fields["Data"])]
        rows.append([number, days[0], days[-1], fields["Settore"], fields["Azienda"],
                     fields["Sindacato"], "national" if "sciopero nazionale" in places else "local",
                     " ".join(provinces), fields["Modalità"]])
    with open(LIST, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow("number,from,to,sector,company,union,scope,provinces,how".split(","))
        writer.writerows(rows)
    print(len(rows), "strikes touch the two regions")


if __name__ == "__main__":
    main()
