"""Test of check_network.py with SIMULATED pollution, where the true b is known.

    .venv/bin/python -I analysis/test_check_network.py         # everything (about an hour)
    .venv/bin/python -I analysis/test_check_network.py quick   # gradients, verdicts and seasons only (seconds)

As in test_main_model.py, weather, calendar, past days and restrictions are the
real ones of PM2.5 (the smallest table), but the pollution of each day is made
up by the computer from weights we choose, with a true b of -5%. The real
pollution of the day (y) is thrown away at once: this test says nothing about
the real answer. The networks that predict P learn the real record of
restrictions, which is an input of the model, not its answer.

Two kinds of made-up pollution:
  straight lines: what the main model assumes, so both should find b;
  curve: a curve in the boundary layer, 0.02 x z^2 (z: the boundary layer in
    standard units), that the straight lines cannot follow. Restrictions fall
    on days with a low boundary layer, so the main model's b is pushed about 2
    points up; the networks should find b anyway.
For each, the right straight-line model (the main model with the curve as one
more column) is fitted too: the networks should find the same b as it does.

The check uses "Best" (MODEL.md, decided by the student on 2026-12-16): each
prediction comes from the version of the network, with or without a
straight-line part, that predicts better the seasons it was not trained on;
each line says which ("chosen" pollution/P; "straight" is the one with the
straight-line part).

Rules, fixed before the first run (2026-12-15) and kept for "Best": the test passes if (1) the gradients agree
with small numerical steps, (2) the four verdicts come out right on made-up
distances, (3) no row that trains a season's networks is within 56 days of it,
and (4) for each size and each kind of pollution, the networks' b is on average
within 1 point (the margin of MODEL.md) of the right model's b.
"""

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_network as network  # noqa: E402
import main_model  # noqa: E402

TRUE_B = np.log10(0.95)  # a restriction lowers pollution by 5%
SETS = 4  # made-up data sets of each kind
CALENDAR, PAST = "D", "seven days and the week before"  # the contest's winner
FAILED = []


def verdict(ok, text):
    print(("  passed: " if ok else "  FAILED: ") + text, flush=True)
    if not ok:
        FAILED.append(text)


def test_gradients():
    """The gradients of the training against small numerical steps, for both networks."""
    random = np.random.default_rng(4)
    members, batch, inputs, size, instruments = 2, 7, 4, 3, 3
    weights = {"w1": random.normal(0, 1, (members, inputs, size)), "c1": random.normal(0, 1, (members, size)),
               "w2": random.normal(0, 1, (members, size)), "a": random.normal(0, 1, (members, instruments)),
               "a_winter": random.normal(0, 1, (members, instruments)), "v": random.normal(0, 1, (members, inputs))}
    x = random.normal(0, 1, (members, batch, inputs))
    instrument = random.integers(0, instruments, (members, batch))
    cold = random.integers(0, 2, (members, batch))
    row_weight = random.uniform(0.5, 2, (members, batch))
    full, plain = weights, {name: value for name, value in weights.items() if name != "v"}
    for kind, target, weights, version in (
            ("y", random.normal(0, 1, (members, batch)), weights, "with the straight-line part"),
            ("P", random.integers(0, 2, (members, batch)).astype(float), weights, "with the straight-line part"),
            ("y", random.normal(0, 1, (members, batch)), plain, "without it"),
            ("P", random.integers(0, 2, (members, batch)).astype(float), plain, "without it")):
        _, grads = network.gradients(weights, x, instrument, cold, target, kind, row_weight)
        worst = 0.0
        for name, value in weights.items():
            for index in np.ndindex(value.shape):
                old = value[index]
                value[index] = old + 1e-6
                up = network.gradients(weights, x, instrument, cold, target, kind, row_weight)[0].sum()
                value[index] = old - 1e-6
                down = network.gradients(weights, x, instrument, cold, target, kind, row_weight)[0].sum()
                value[index] = old
                worst = max(worst, abs((up - down) / 2e-6 - grads[name][index]))
        verdict(worst < 1e-7, f"gradients for {kind}, {version}: largest difference {worst:.1e}")
    # The one prediction of a row is the same through the batched and the plain way.
    rows = random.normal(0, 1, (5, inputs))
    one = network.output(full, rows, instrument[0, :5], cold[0, :5])[1]
    many = network.output(full, np.broadcast_to(rows, (members, 5, inputs)), instrument[:, :5] * 0 + instrument[0, :5],
                          np.broadcast_to(cold[0, :5], (members, 5)))[1]
    verdict(np.abs(one - many).max() < 1e-12, "the same prediction for one set of rows and for a batch")


def test_verdicts():
    """The four verdicts, on made-up bootstrap values with known differences (in points)."""
    random = np.random.default_rng(5)
    main = TRUE_B + random.normal(0, 0.01, 1000)

    def network_b(main_b, difference):  # the network's b that is `difference` points below the main one
        return np.log10(1 + (main_model.percent(main_b) - difference) / 100)

    for mean, spread, wanted in ((0, 0.2, "close"), (0.6, 0.1, "close but detectably different"),
                                 (0.3, 1.0, "cannot tell"), (3, 0.5, "different")):
        other = network_b(main, random.normal(mean, spread, 1000))
        found = network.compare(TRUE_B, main, network_b(TRUE_B, mean), other)
        verdict(found["verdict"] == wanted, f"difference {mean} ± {spread} points: {found['verdict']}"
                f" (close from a margin of {found['smallest_delta_for_close']:.2f}, p {found['equality_p_value']:.3f})")
    # A lopsided bell, as in the drawing shown to the student on 2026-12-17: the middle 95% of the
    # copies contains zero, Jaeger's window centred on the difference found does not.
    tail = random.gamma(4, 0.18, 1000)
    copies = 0.8 - (tail - tail.mean())
    found = network.compare(TRUE_B, main, network_b(TRUE_B, 0.8), network_b(main, copies))
    low, high = np.percentile(copies, [2.5, 97.5])
    verdict(low < 0 < high and found["verdict"] == "different" and found["difference_low_points"] > 0,
            f"lopsided copies: middle 95% {low:+.2f} to {high:+.2f}, window {found['difference_low_points']:+.2f}"
            f" to {found['difference_high_points']:+.2f}, p {found['equality_p_value']:.3f}: {found['verdict']}")
    # The p-value counted by hand on four copies: distances 0.1, 0.3, 0.5 and 0.9 from the difference 0.6.
    four = np.full(4, TRUE_B)
    found = network.compare(TRUE_B, four, network_b(TRUE_B, 0.6), network_b(four, np.array([0.5, 0.9, 1.1, 1.5])),
                            alpha=0.5)
    verdict(abs(found["equality_p_value"] - (1 + 1) / 5) < 1e-9, f"p counted on four copies: {found['equality_p_value']}")


def test_seasons(rows):
    """Each row is predicted once; no row that trains a season is within 56 days of it."""
    parts = network.folds(rows)
    day = rows["day"]
    verdict(sum(f["predict"].astype(int) for f in parts).tolist() == [1] * len(rows), "each row predicted once")
    closest = min(min((day[f["train"]] - day[f["predict"]].min()).abs().min(),
                      (day[f["train"]] - day[f["predict"]].max()).abs().min()).days for f in parts)
    verdict(closest > network.GAP, f"closest day that trains to a season predicted: {closest} days")
    ok = all((f["practice"] <= f["train"]).all() and (rows.loc[f["practice"], "cold_half"] == 1).all()
             and network.season_of(rows[f["practice"]]).tolist() == [max(set(range(4)) - {k})] * f["practice"].sum()
             for k, f in enumerate(parts))
    verdict(ok, "the practice test is the cold half of the latest season that trains")
    kept = network.kept_rows(rows)
    print(f"  rows left out (instruments not seen in that half): {(~kept).sum()} of {len(rows)},"
          f" instruments {sorted(set(rows.loc[~kept, 'baseline']))}")


def simulated(rows, x, weights, random, curve):
    """Made-up log pollution: weights x columns, a curve or not, and noise of two kinds."""
    cold = rows["cold_half"].to_numpy()
    day = (rows["day"] - main_model.FIRST).dt.days.to_numpy()
    local = random.normal(0, np.where(cold, 0.14, 0.11))  # different at each station
    together = np.zeros(main_model.DAYS)  # the same at all stations, fading over the days
    for d in range(1, main_model.DAYS):
        together[d] = 0.5 * together[d - 1] + random.normal(0, 0.06 * np.sqrt(1 - 0.5**2))
    return x @ weights + curve + local + together[day]


def test_known_b(rows):
    """The whole check on made-up pollution, with and without a curve."""
    random = np.random.default_rng(6)
    frame = main_model.design(rows, CALENDAR, PAST, winter=True)
    x = frame.to_numpy()
    spread = frame.std().to_numpy()
    weights = np.where(spread > 0, random.normal(0, 0.03, len(spread)) / np.maximum(spread, 1e-9), 0)
    weights[0] = TRUE_B
    for i, name in enumerate(frame.columns):
        if name.startswith("baseline_"):
            weights[i] = random.normal(1.2, 0.1)
        elif name.startswith("winter_"):
            weights[i] = random.normal(0.15, 0.05)
    layer = rows["log_boundary_layer"]
    z = ((layer - layer.mean()) / layer.std()).to_numpy()
    kept = network.kept_rows(rows)
    same = rows[kept].reset_index(drop=True)
    for kind, curve in (("straight lines", 0 * z), ("curve", 0.02 * z**2)):
        found = {"main": [], "right model": [], **{size: [] for size in network.SIZES}}
        inside = {size: 0 for size in network.SIZES}
        verdicts = {size: [] for size in network.SIZES}
        smallest = {size: [] for size in network.SIZES}
        chosen = {size: [] for size in network.SIZES}
        for test in range(SETS):
            started = time.time()
            rows["y"] = simulated(rows, x, weights, random, curve)
            result = network.check(rows, CALENDAR, PAST, progress=lambda *a, **k: None)
            same["y"], same["curve"] = rows.loc[kept, "y"].to_numpy(), curve[kept]
            right = main_model.design(same, CALENDAR, PAST, extra=("curve",) if kind == "curve" else (), winter=True)
            right_b = main_model.solve(main_model.sums(right.to_numpy(), same["y"].to_numpy(),
                                                       same["cold_half"].to_numpy()))[0][0]
            found["main"].append(result["main_on_the_same_rows"]["effect_percent"])
            found["right model"].append(main_model.percent(right_b))
            line = (f"  {kind} {test + 1}: right model {main_model.percent(right_b):+.2f}%,"
                    f" main {result['main_on_the_same_rows']['effect_percent']:+.2f}%")
            for size in network.SIZES:
                r = result["sizes"][str(size)]
                found[size].append(r["effect_percent"])
                inside[size] += r["low_percent"] <= -5 <= r["high_percent"]
                verdicts[size].append(r["verdict"])
                smallest[size].append(r["smallest_delta_for_close"])
                chosen[size].append(tuple("straight" if r["chosen"][k] == network.VERSIONS[1] else "plain"
                                          for k in ("y", "P")))
                line += (f"; {size} neurons {r['effect_percent']:+.2f}% ({r['verdict']},"
                         f" close from {r['smallest_delta_for_close']:.1f}; chosen {'/'.join(chosen[size][-1])})")
            print(line + f" [{time.time() - started:.0f} s]", flush=True)
        print(f"  {kind}, mean of {SETS} data sets (true b -5.00%): right model {np.mean(found['right model']):+.2f}%,"
              f" main {np.mean(found['main']):+.2f}%")
        for size in network.SIZES:
            gap = np.mean(np.array(found[size]) - np.array(found["right model"]))
            print(f"    {size:>2} neurons: {np.mean(found[size]):+.2f}%; range contains -5% {inside[size]} times"
                  f" of {SETS}; verdicts {dict(pd.Series(verdicts[size]).value_counts())};"
                  f" smallest margin for close {np.mean(smallest[size]):.2f} points on average;"
                  f" chosen (pollution/P) {dict(pd.Series(['/'.join(c) for c in chosen[size]]).value_counts())}")
            verdict(abs(gap) < network.DELTA,
                    f"{kind}, {size} neurons: on average {gap:+.2f} points from the right model")


def main():
    print("1. Gradients", flush=True)
    test_gradients()
    print("2. Verdicts", flush=True)
    test_verdicts()
    rows = main_model.load()["PM2.5"].drop(columns="y")  # the real pollution is thrown away here
    print("3. Seasons, gap and practice test", flush=True)
    test_seasons(rows)
    if sys.argv[1:] != ["quick"]:
        print("4. A known b on SIMULATED pollution", flush=True)
        test_known_b(rows)
    print("\nAll passed." if not FAILED else f"\n{len(FAILED)} FAILED.")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
