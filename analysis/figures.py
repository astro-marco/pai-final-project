"""The two figures of the writeup, and the numbers of its results. Run from the project folder:

    .venv/bin/python -I analysis/figures.py
    TECTONIC_CACHE_DIR="$PWD/.venv/tectonic-cache" .venv/bin/tectonic writeup/writeup.tex

Reads only the saved runs in analysis/results/ (no data, no new fit) and writes, in writeup/,
figure-effect.pdf, figure-calibration.pdf and numbers.tex. In writeup.tex a number is written
\\val{its name}, so that no result is typed by hand. Typed by hand: the counts of the data and
the parameters (analysis/model/), and the gaps of a perfect model (AUDIT-2026-12-20-anno-di-test.md, B3).
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parent.parent
RESULTS, OUT = PROJECT / "analysis" / "results", PROJECT / "writeup"
FIT = json.loads((RESULTS / "fit-2026-12-19-1501-1c135bf.json").read_text())["pollutants"]
FORECASTS = json.loads((RESULTS / "forecasts-2026-12-20-1415-b4fdec0.json").read_text())["pollutants"]
TEST = json.loads((RESULTS / "final-test-2026-12-20-1442-6716c6d.json").read_text())["pollutants"]
FAKE = json.loads((PROJECT / "analysis" / "fake-restrictions.json").read_text())["pollutants"]

NAMES = {"PM10": "PM10", "PM2.5": "PM2.5", "NO2": "NO$_2$"}
BLUE, INK, GRAY, LINE, BAND = "#257de0", "#191919", "#666666", "#d9d9d9", "#e8e8e8"
CM = 1 / 2.54
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 11, "pdf.fonttype": 42,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.edgecolor": LINE, "axes.linewidth": 0.6, "xtick.major.size": 0, "ytick.major.size": 0})


def percent(value, digits=1):
    """+1.4%, −3.1%, 0.0%: with the true minus sign, and no sign on a zero."""
    text = f"{value:+.{digits}f}"
    return ("0." + "0" * digits if float(text) == 0 else text.replace("-", "−")) + "%"


def effect():
    """Figure 2: b with the range of the writeup (the widened one), over the student's guess."""
    figure, axes = plt.subplots(figsize=(8.5 * CM, 4.1 * CM))
    for row, (name, label) in enumerate(NAMES.items()):
        main = FIT[name]["result"]
        wide, guess = main["widened_by_fake_restrictions"], main["guess"]
        axes.barh(row, guess["to_percent"] - guess["from_percent"], left=guess["from_percent"], height=0.5, color=BAND)
        axes.plot([wide["low_percent"], wide["high_percent"]], [row, row], color=BLUE, lw=2, solid_capstyle="round")
        axes.plot(main["effect_percent"], row, "o", color=BLUE, ms=7, mec="white", mew=1)
        axes.text(24, row, percent(main["effect_percent"]), ha="right", va="center")
    axes.legend([plt.Rectangle((0, 0), 1, 1, color=BAND), plt.Line2D([], [], color=BLUE, lw=2, marker="o", ms=7, mec="white")],
                ["my guess", "$b$ and its 95% range"], loc="lower center", bbox_to_anchor=(0.45, 0.98), ncols=2,
                frameon=False, borderpad=0, handlelength=1.6, handletextpad=0.5, columnspacing=1.5)
    axes.axvline(0, color=GRAY, lw=1, dashes=(5, 3), zorder=1.5)
    axes.set(xlim=(-21, 24), ylim=(2.5, -0.5), yticks=range(3), yticklabels=NAMES.values(),
             xticks=(-20, -10, 0, 10), xticklabels=("−20%", "−10%", "0%", "+10%"))
    axes.tick_params(axis="y", labelcolor=INK)
    axes.spines[["left", "right", "top"]].set_visible(False)
    figure.tight_layout(pad=0.2)
    figure.savefig(OUT / "figure-effect.pdf", metadata={"CreationDate": None})


def calibration():
    """Figure 1: for PM10 over 50 µg/m³, the chance given by the model and how often it happened."""
    groups = TEST["PM10"]["calibration"]["50"]["all the year"]["groups"]
    figure, axes = plt.subplots(figsize=(7.4 * CM, 4.4 * CM))
    axes.plot([0, 100], [0, 100], color=GRAY, lw=1, dashes=(5, 3))
    axes.plot([100 * g["mean_chance"] for g in groups], [100 * g["share_over"] for g in groups], "o", color=BLUE,
              ms=7, mec="white", mew=1, clip_on=False, zorder=3)
    ticks = range(0, 101, 25)
    axes.set(xlim=(-4, 100), ylim=(-4, 100), xticks=ticks, yticks=ticks, xticklabels=[f"{t}%" for t in ticks],
             yticklabels=[f"{t}%" for t in ticks], xlabel="chance given by the model", ylabel="how often it happened")
    axes.grid(color=LINE, lw=0.5)
    axes.set_axisbelow(True)
    axes.spines[["right", "top"]].set_visible(False)
    figure.tight_layout(pad=0.2)
    figure.savefig(OUT / "figure-calibration.pdf", metadata={"CreationDate": None})


def numbers():
    """Every number of the text, by name."""
    found = {}
    for name in NAMES:
        key, part, test = name.lower(), FIT[name], TEST[name]
        main, checks = part["result"], part["checks"]
        wide = main["widened_by_fake_restrictions"]
        found |= {f"{key} b": percent(main["effect_percent"]), f"{key} low": percent(wide["low_percent"]),
                  f"{key} high": percent(wide["high_percent"]),
                  f"{key} fall": f"{-wide['low_percent']:.1f}%",  # larger falls are unlikely
                  f"{key} abs": f"{abs(main['effect_percent']):.1f}%",
                  f"{key} rows": f"{main['rows']:,}", f"{key} window": str(main["window_days"]),
                  f"{key} fake zero": str(FAKE[name]["decision"]["contains_zero"][
                      {"rule": "rule"}.get(FAKE[name]["decision"]["window_to_use"], str(main["window_days"]))])}
        short = {"same": "same day: one parameter for each day", "bend": "with the squares of the weather",
                 "eve": "warning check, the day before a restriction starts"}
        for word, label in short.items():
            check = checks[label]
            found |= {f"{key} {word}": percent(check["effect_percent"]),
                      f"{key} {word} low": percent(check["low_percent"]),
                      f"{key} {word} high": percent(check["high_percent"])}
        seen = FORECASTS[name]["with_the_forecasts"]
        moved = FORECASTS[name]["main_against_with_the_forecasts"]
        found |= {f"{key} forecasts": percent(seen["effect_percent"]),
                  f"{key} moved": f"{abs(moved['difference_points']):.1f}",
                  f"{key} moved low": percent(moved["difference_low_points"]).rstrip("%"),
                  f"{key} moved high": percent(moved["difference_high_points"]).rstrip("%")}
        small = ("only reconstructed weather", "only days with all the measured weather", "floor of 0.37",
                 "without the new instruments")
        found[f"{key} small"] = f"{max(abs(checks[c]['effect_percent'] - main['effect_percent']) for c in small if c in checks):.1f}"
        found |= {f"{key} test rows": f"{test['rows_test']:,}",
                  f"{key} score train": f"{test['main_model']['score_training']:.3f}",
                  f"{key} score test": f"{test['main_model']['score_test']:.3f}",
                  f"{key} score simple": f"{test['reference_model']['score_test']:.3f}"}
        for threshold, part in test["calibration"].items():
            found[f"{key} gap {threshold}"] = f"{part['all the year']['average_gap']:.3f}"
    others = [float(value) for name, value in found.items() if " gap " in name and name != "pm10 gap 50"]
    found |= {"other gaps low": f"{min(others):.3f}", "other gaps high": f"{max(others):.3f}"}
    found["wider"] = f"{100 * (max(part['result']['widened_by_fake_restrictions']['factor'] for part in FIT.values()) - 1):.0f}%"
    near = min(TEST["PM10"]["calibration"]["50"]["all the year"]["groups"], key=lambda g: abs(g["mean_chance"] - 0.45))
    found |= {"group chance": f"{100 * near['mean_chance']:.0f}%", "group share": f"{100 * near['share_over']:.0f}%"}
    lines = [f"\\expandafter\\def\\csname val@{name}\\endcsname{{{value}}}".replace("%", "\\%")
             for name, value in found.items()]
    (OUT / "numbers.tex").write_text("% Made by analysis/figures.py: do not edit.\n" + "\n".join(lines) + "\n")
    print(len(found), "numbers")


if __name__ == "__main__":
    effect()
    calibration()
    numbers()
