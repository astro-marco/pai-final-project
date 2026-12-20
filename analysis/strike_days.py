"""Turn the list of strikes into hours of strike per day and province.

Reads data/strike-list.csv (written by strikes.py) and the page of each strike
(downloaded by download.py, "strike_details"). Run it like this:

    .venv/bin/python -I analysis/strike_days.py

Writes data/strike-days.csv: date, province and three values, each one the
hours of strike that day divided by 24:
  local    buses, trams and metro
  trains   passenger trains
  general  general strikes that do not leave public transport out
If several strikes of one kind fall on the same day, the longest one counts.
With the word "test" at the end it does the same for 2025-26, inside
data/test-2025-26/.
The model uses the largest of the three values: the student chose to count
all three kinds, because train commuters also have to travel another way.
"""

import csv
import html
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PAGES = PROJECT / "data" / "raw" / "strikes" / "details"
LIST, DAYS = PROJECT / "data" / "strike-list.csv", PROJECT / "data" / "strike-days.csv"
if sys.argv[1:2] == ["test"]:  # the locked test year, in its own folder (download.py)
    PAGES = PROJECT / "data" / "test-2025-26" / "strikes" / "details"
    LIST, DAYS = (PROJECT / "data" / "test-2025-26" / name for name in ("strike-list.csv", "strike-days.csv"))
EMILIA = {"PC", "PR", "RE", "MO", "BO", "FE", "RA", "FC", "RN"}

# The lists below come from reading the 395 pages one by one on 2026-12-11.

# "Local transport" strikes of people who do not drive: technicians of Turin's
# metro, cleaners, offices in Cuneo; and one that concerns Lombardy only.
NOT_LOCAL = {290955, 330546, 319150, 321348, 300084, 335102, 321330}
# Revoked by an order of the ministry (16 to 20 May 2024).
REVOKED = {359502, 359494, 352944}
# Listed under local transport too, but by railway companies.
TRAINS_TOO = {362820, 363060, 367535, 367551}
# Railway strikes that stop passenger trains. The others are freight trains,
# track maintenance, ticket offices, cleaning, car parks or security.
TRAINS = {
    286282, 291857, 292237, 294677, 294599, 296435, 303670, 303646, 303684,
    305102, 305106, 309308, 309284, 307132, 307138, 310824, 310852, 314326,
    314668, 314678, 318720, 321636, 322942, 322946, 322702, 331626, 332054,
    335044, 339062, 344190, 344130, 359450, 350349, 349109, 359478, 351176,
    359488, 352936, 355205, 359507, 357051, 356644, 357562, 359374, 359093,
    360358, 360372, 360909, 360887, 360906, 360123, 360759, 362505, 362494,
    362498, 362487, 362736, 362688, 363098, 363157, 364588, 364786, 365558,
    366431, 365562, 367547,
    # strikes of several sectors, railways included
    349035, 351127, 352173, 354925, 358402,
}
# Strikes that do not stop transport were left out of this list, and so were
# the ones lasting more than 24 hours (2 to 15 days: buses and trains hardly
# stopped for so long).
GENERAL = {
    287776, 287896, 289899, 294067, 297997, 297893, 294133, 297761, 297437,
    297419, 297803, 298375, 298565, 301384, 301794, 299902, 336560, 313736,
    315804, 315816, 320302, 317522, 322852, 322508, 322952, 331360, 336054,
    340396, 350464, 350363, 352331, 353537, 353664, 353534, 353583, 353427,
    358808, 360416, 360446, 360757, 360832, 360149, 362582, 360196, 363486,
    363882, 365807, 366098, 368388,
}
# Strikes of several sectors that name local transport.
LOCAL_TOO = {291885, 303522}

# Hours corrected by hand: the strike was shortened by an order of the
# ministry, or the page gives different hours for buses and trams.
HOURS = {343788: 4, 360757: 4, 360832: 4, 360149: 4, 353583: 4, 291885: 4,
         331626: 12, 332054: 12,
         # all day except the guaranteed hours, like the others of this company
         291963: 24, 297819: 24}
# Places where a strike did not take place.
NOT_THERE = {
    324672: {"TO"}, 356974: {"TO"}, 359466: {"TO"},
    356221: {"TO", "RA", "FC", "RN"}, 358364: EMILIA, 304974: {"RA"},
    322952: EMILIA, 340396: {"TO", "BO", "FE"},
    356936: {"TO", "RA", "FC", "RN"}, 332472: {"TO"},
    353433: {"NO"}, 353721: {"NO"}, 353836: {"NO"},
}
# Strikes of local railways: in our regions only Turin's company took part.
ONLY_THERE = {359486: {"TO"}, 359521: {"TO"}, 359466: set()}


# The 72 strikes of 2025-26, read one by one on 2026-12-20 with the same rules (no pollution read).
# Left out, as in training: RFI's maintenance, freight companies, Italo alone, a workshop, ticket
# offices, and the general strikes that leave all transport out (such as 9 March and 1 May 2026).
TRAINS_TOO |= {368903, 369700, 370663, 374452, 377657}
TRAINS |= {369508, 369520, 369991, 373651, 374443, 374458, 375558, 375581, 377716, 378599}
GENERAL |= {370942, 370978, 371455, 371788, 371862, 371864, 371866, 371869, 371908, 372487, 372568,
            372617, 372784, 372802, 372817, 372846, 376970, 377739}
HOURS |= {369508: 21, 369991: 21}  # from 21:00 to 18:00 of the day after


def page_text(number):
    text = (PAGES / f"{number}.html").read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))


def length(number, text):
    """Return how many hours the strike lasts."""
    if number in HOURS:
        return HOURS[number]
    official = re.search(r"Ore sciopero (\d+\.\d\d)", text)
    if official:
        return min(float(official[1]), 24)
    how = re.search(r"Modalità (.*?) Ore sciopero", text)[1].lower()
    words = re.search(r"(\d+) ore\b", how)
    clock = re.search(r"dalle (?:ore )?(\d+)[.:,](\d\d) alle (?:ore )?(\d+)[.:,](\d\d)", how)
    if words and "dalle" not in how:
        return int(words[1])
    if clock and "intera giornata" not in how and "00.01" not in how:
        a, b, c, d = map(int, clock.groups())
        hours = c + d / 60 - a - b / 60
        # 9.01 to 16.59 is called eight hours everywhere else on the calendar.
        return float(round(hours)) if hours > 0 else 24
    return 24


def split(first, last, hours, text):
    """Return {day: hours}. A strike across midnight belongs to two days."""
    if first == last:
        return {first: hours}
    how = re.search(r"Modalità (.*?) Ore sciopero", text)[1].lower()
    start = re.search(r"dalle (?:ore )?(\d+)[.:,](\d\d)", how)
    # Two pages say only "whole day"; the same strikes' other pages say from 21:00.
    hour, minute = (int(start[1]), int(start[2])) if start else (21, 0)
    before_midnight = 24 - hour - minute / 60
    on_first = min(hours, before_midnight)
    return {first: on_first, last: hours - on_first}


def main():
    days = defaultdict(lambda: {"local": 0, "trains": 0, "general": 0})
    counts = defaultdict(int)
    with open(LIST, newline="") as file:
        for row in csv.DictReader(file):
            number = int(row["number"])
            kinds = set()
            if row["sector"].find("pubblico locale") >= 0 and number not in NOT_LOCAL | REVOKED | TRAINS_TOO:
                kinds.add("local")
            if number in LOCAL_TOO:
                kinds.add("local")
            if number in TRAINS | TRAINS_TOO:
                kinds.add("trains")
            if number in GENERAL:
                kinds.add("general")
            text = page_text(number)
            first, last = (date.fromisoformat(row[name]) for name in ("from", "to"))
            places = set(row["provinces"].split()) - NOT_THERE.get(number, set())
            places &= ONLY_THERE.get(number, places)
            if not kinds or not places:
                counts["left out"] += 1
                continue
            if (last - first).days > 1:
                raise SystemExit(f"strike {number} lasts too long: check it")
            for kind in kinds:
                counts[kind] += 1
                for day, hours in split(first, last, length(number, text), text).items():
                    for place in places:
                        value = min(hours, 24) / 24
                        days[day, place][kind] = max(days[day, place][kind], value)

    with open(DAYS, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["date", "province", "local", "trains", "general"])
        for (day, place), value in sorted(days.items()):
            if max(value.values()) > 0:
                writer.writerow([day, place] + [round(value[k], 4) for k in ("local", "trains", "general")])
    print(dict(counts))


if __name__ == "__main__":
    main()
