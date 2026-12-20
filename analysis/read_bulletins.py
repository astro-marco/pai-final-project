"""Read Emilia-Romagna's bulletins: which province had emergency measures on which day.

Every bulletin has a table with one row per province, one column per day,
and a green circle (no emergency measures) or a red one (emergency measures).
The dates are drawings, not text, so macOS Vision reads them (ocr.swift) and
we read the colors of the circles. Anything unexpected is reported, not guessed.

Run from the project folder (OCR is the compiled ocr.swift):

    swiftc -O analysis/ocr.swift -o data/ocr
    .venv/bin/python -I analysis/read_bulletins.py

Writes data/bulletins.csv: season, file, province, date, red (1 or 0). With the word
"test" at the end it does the same for 2025-26, inside data/test-2025-26/.
"""

import difflib
import re
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

PROJECT = Path(__file__).resolve().parent.parent
PDFS = PROJECT / "data" / "raw" / "emilia"
TABLE = PROJECT / "data" / "bulletins.csv"
if sys.argv[1:2] == ["test"]:  # the locked test year, in its own folder (download.py)
    PDFS = PROJECT / "data" / "test-2025-26" / "emilia"
    TABLE = PROJECT / "data" / "test-2025-26" / "bulletins.csv"
OCR = PROJECT / "data" / "ocr"
PROVINCES = [
    "Piacenza", "Parma", "Reggio Emilia", "Modena", "Ferrara",
    "Bologna", "Forlì-Cesena", "Ravenna", "Rimini",
]


def bands(filled, smallest):
    """Start and end of every run of True at least `smallest` long."""
    edges = np.flatnonzero(np.diff(np.r_[0, filled.astype(int), 0]))
    return [(a, b) for a, b in edges.reshape(-1, 2) if b - a >= smallest]


def read_page(picture, text):
    """Return a list of (province, date, red); raise ValueError if unsure."""
    pixels = np.asarray(Image.open(picture).convert("RGB")).astype(int)
    height, width = pixels.shape[:2]

    dates = []
    for x, y, words in text:
        for found in re.finditer(r"(\d{2})/(\d{2})/(20\d{2})", words):
            day, month, year = map(int, found.groups())
            dates.append((x, y, date(year, month, day)))
    if not dates:
        raise ValueError("no dates found")
    dates.sort()

    top = int(max(y for _, y, _ in dates) * height) + 5
    legend = [y for _, y, w in text if "controllo del bollettino" in w and y * height > top]
    if not legend:  # the next line of the legend is 0.04 of a page lower
        legend = [y - 0.04 for _, y, w in text if "Nessuna misura" in w and y * height > top]
    if not legend:
        raise ValueError("legend not found")
    bottom = int((min(legend) - 0.012) * height)

    table = pixels[top:bottom]
    r, g, b = table[..., 0], table[..., 1], table[..., 2]
    green = (g > r + 50) & (g > b + 50)
    red = (r > g + 80) & (r > b + 80)
    colored = green | red
    yellow_or_orange = (r > 170) & (g > 100) & (b < 90)
    if yellow_or_orange.sum() > 400:  # a whole circle is about 1000 pixels
        raise ValueError("a color that is neither green nor red")

    rows = bands(colored.sum(axis=1) > 2, 8)
    columns = bands(colored.sum(axis=0) > 2, 8)
    if len(rows) != len(PROVINCES) or not columns:
        raise ValueError(f"{len(rows)} rows, {len(columns)} columns")

    # Give each date to its column. The columns are days in a row, so one date
    # is enough to know them all. The dates that we can read must agree; one
    # misread date is accepted if at least three others agree.
    firsts = Counter()
    for x, _, d in dates:
        distance = [abs((a + b_) / 2 - x * width) for a, b_ in columns]
        if min(distance) > 0.06 * width:
            raise ValueError(f"date {d} is not above a column")
        firsts[d - timedelta(days=int(np.argmin(distance)))] += 1
    agree = firsts.most_common()[0][1]
    if agree < len(dates) and (agree < 3 or agree < len(dates) - 1):
        raise ValueError(f"dates do not agree: {[str(d) for _, _, d in dates]}")
    first = firsts.most_common()[0][0]
    days = [first + timedelta(days=k) for k in range(len(columns))]

    names = [
        w for x, y, w in sorted(text, key=lambda t: t[1])
        if top < y * height < bottom and x < 0.25 and len(w) > 3
    ]
    similar = [difflib.SequenceMatcher(None, a.lower(), b_.lower()).ratio() for a, b_ in zip(PROVINCES, names)]
    if len(names) != len(PROVINCES) or min(similar) < 0.7:
        raise ValueError(f"provinces read as {names}")

    result = []
    for province, (y0, y1) in zip(PROVINCES, rows):
        for day, (x0, x1) in zip(days, columns):
            reds = red[y0:y1, x0:x1].sum()
            greens = green[y0:y1, x0:x1].sum()
            if max(reds, greens) < 30 or min(reds, greens) > 0.05 * max(reds, greens):
                raise ValueError(f"unclear color for {province} on {day}")
            result.append((province, day, int(reds > greens)))
    return result


def main():
    rows, problems = [], []
    files = sorted(PDFS.glob("*/*.pdf"))
    with tempfile.TemporaryDirectory() as folder:
        pictures = {}
        for number, pdf in enumerate(files):
            picture = Path(folder) / f"{number}.png"
            subprocess.run(
                ["pdftoppm", "-f", "1", "-l", "1", "-r", "150", "-png",
                 "-singlefile", str(pdf), str(picture.with_suffix(""))],
                check=True, stderr=subprocess.DEVNULL,
            )
            pictures[str(picture)] = pdf
        out = subprocess.run([str(OCR), *pictures], check=True, stdout=subprocess.PIPE)
        text = {name: [] for name in pictures}
        for line in out.stdout.decode().splitlines():
            name, x, y, words = line.split("\t", 3)
            text[name].append((float(x), float(y), words))
        for name, pdf in pictures.items():
            try:
                page = read_page(name, text[name])
                for province, day, is_red in page:
                    rows.append((pdf.parent.name, pdf.name, province, day, is_red))
            except ValueError as problem:
                problems.append(f"{pdf.parent.name}/{pdf.name}: {problem}")

    table = pd.DataFrame(rows, columns=["season", "file", "province", "date", "red"])
    table.to_csv(TABLE, index=False)
    print(f"{len(files)} bulletins, {table.file.nunique()} read, {len(problems)} problems")
    print("\n".join(problems))
    clash = table.groupby(["province", "date"]).red.nunique()
    print(f"{(clash > 1).sum()} province-days on which two bulletins disagree")


if __name__ == "__main__":
    sys.exit(main())
