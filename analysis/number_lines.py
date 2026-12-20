"""A copy of the PDF with a number beside each line, to point at what to correct. From the project folder:

    .venv/bin/python -I analysis/number_lines.py    # writes writeup/writeup-lines.pdf (not in git)

The pages of writeup.pdf are copied as they are and the numbers are printed over them, in the
margins, so the width and the line breaks are the real ones. Beside a figure or the table of the
scores there are two columns: the left one has its numbers in the left margin, the right one in the right margin.
Needs pdftotext and pdfinfo (poppler).
"""

import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
WRITEUP = PROJECT / "writeup"
LEFT, RIGHT = 47, 548  # where the numbers go, in points: the text is between 51 and 544
# Where the page has two columns: the first two words of the left one (for a figure, of its caption),
# its width in cm (writeup.tex) and the figure above the caption.
COLUMNS = {("Mean", "score"): (7.9, None), ("Figure", "1:"): (7.5, "figure-calibration.pdf"),
           ("Figure", "2:"): (8.6, "figure-effect.pdf")}


def run(*words):
    return subprocess.run(words, capture_output=True, text=True, check=True).stdout


def lines_of(words):
    """Words grouped in lines from top to bottom; returns the middle height of each line."""
    lines = []
    for word in sorted(words, key=lambda w: w["middle"]):
        if lines and word["middle"] - lines[-1][0]["middle"] < 6:  # a line is 12.75 points high
            lines[-1].append(word)
        else:
            lines.append([word])
    return [max(line, key=lambda w: w["bottom"] - w["top"])["middle"] for line in lines]


def places(words):
    """Where each number goes on a page, in reading order: (side, height)."""
    found, rest = [], words
    for start, after in zip(words, words[1:]):
        width, figure = COLUMNS.get((start["text"], after["text"]), (None, None))
        if width is None or start["left"] > 60:
            continue
        top = start["top"] - 8
        if figure:
            size = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", run("pdfinfo", str(WRITEUP / figure)))
            top -= float(size[2])
        gap = 51 + width * 72 / 2.54 + 4  # between the two columns
        tall = 1.08 * (start["bottom"] - start["top"])  # only a section's title is taller than the text
        below = [w for w in rest if w["top"] > start["top"]
                 and (w["left"] < gap < w["right"] or w["bottom"] - w["top"] > tall)]
        end = min([w["top"] for w in below], default=10_000) - 3
        inside = [w for w in rest if top < w["middle"] < end]
        left = [w for w in inside if w["left"] < gap and w["bottom"] > start["top"]]  # not the figure's own text
        right = [w for w in inside if w["left"] > gap]
        found += [("l", [w for w in rest if w["middle"] <= top]), ("l", left), ("r", right)]
        rest = [w for w in rest if w["middle"] >= end]
    return [(side, height) for side, some in (*found, ("l", rest)) for height in lines_of(some)]


def main():
    space = "{http://www.w3.org/1999/xhtml}"
    pages = ET.fromstring(run("pdftotext", "-bbox", str(WRITEUP / "writeup.pdf"), "-")).iter(space + "page")
    body, count = [], 0
    for number, page in enumerate(pages, 1):
        height = float(page.get("height"))
        words = [{"text": w.text, "left": float(w.get("xMin")), "right": float(w.get("xMax")),
                  "top": float(w.get("yMin")), "bottom": float(w.get("yMax")),
                  "middle": (float(w.get("yMin")) + float(w.get("yMax"))) / 2} for w in page.iter(space + "word")]
        body.append(f"\\begin{{picture}}(0,0)\\put(0,{-height}){{\\includegraphics[page={number}]{{writeup.pdf}}}}")
        for side, middle in places(words):
            count += 1
            x, anchor = (LEFT, "r") if side == "l" else (RIGHT, "l")
            body.append(f"\\put({x},{-middle:.2f}){{\\makebox(0,0)[{anchor}]{{{count}}}}}")
        body.append("\\end{picture}\\newpage")
    source = WRITEUP / "writeup-lines.tex"
    source.write_text("\\documentclass{article}\\usepackage[a4paper,margin=0pt,noheadfoot]{geometry}\n"
                      "\\usepackage{graphicx,xcolor}\\pagestyle{empty}\\parindent=0pt\\topskip=0pt\\unitlength=1bp\n"
                      "\\begin{document}\\sffamily\\fontsize{8}{8}\\selectfont\\color[HTML]{C0392B}\n"
                      + "\n".join(body) + "\n\\end{document}\n")
    subprocess.run([PROJECT / ".venv" / "bin" / "tectonic", source], check=True, capture_output=True,
                   env={**os.environ, "TECTONIC_CACHE_DIR": str(PROJECT / ".venv" / "tectonic-cache")})
    source.unlink()
    print(count, "lines numbered")


if __name__ == "__main__":
    main()
