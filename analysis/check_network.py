"""The check with a small neural network: MODEL.md, "Check with a small neural network".

    .venv/bin/python -I analysis/check_network.py run    # trains, computes the nine b and saves them, without printing them
    .venv/bin/python -I analysis/check_network.py show   # prints the last saved result (shows b)

Method A, "two predictions" (Chernozhukov et al. 2018). For each pollutant and
each size (one hidden layer of 2, 8 or 32 neurons), one network predicts the
pollution (log10) and another one predicts P, each for a season (1 July to 30
June) it was not trained on, one season at a time. b is the straight-line
slope between the two "surprises": pollution minus its prediction, and P minus
its prediction. Its 95% range comes from the same bootstrap copies as the main
model's b, and the two are compared with a margin of 1 percentage point
(Jaeger 2026). The main model stays the only one that answers the question.

Each network:
  - sees the same columns as the main model's weights (weather, calendar, past
    days, strike, years, extraordinary period, school closures, 1 January), never
    P and never the baselines;
  - adds to its output one pair of baselines for each instrument (all year,
    and the extra for October to March), learned together with its weights;
  - for pollution: Normal with two sigmas, as the main model; for P: Bernoulli,
    the chance of a restriction being sigma(baselines + network);
  - learns with Adam and stops early on a practice test, then learns again on
    all its seasons for the best number of passes (the details are in MODEL.md);
  - is trained 5 times, with fixed seeds, and the 5 predictions are averaged.

"Best", as in Chernozhukov et al. 2018 (decided by the student on 2026-12-16):
each network comes in two versions, as above and with a straight-line part
(direct connections from the inputs to the output, so that the neurons only add
curves to straight lines). For each pollutant, size and prediction (pollution
or P), the version with the higher score on the seasons it was not trained on
is kept. The choice uses the scores only, never b; the scores are saved.

The test with SIMULATED pollution, where the true b is known, is in
test_check_network.py. Nothing here prints b, except `show`.
"""

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one thread per process: the processes run side by side

import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from main_model import FIRST, LAST, PROJECT, design, load, percent, score, solve, sums  # noqa: E402
from results import data_used, estimate, new_run, save, saved_runs  # noqa: E402
from uncertainty import REPEATS, SEED, bootstrap, daily_sums  # noqa: E402

# ------------------------------------------------ the rules decided by the student (MODEL.md)
SIZES = (2, 8, 32)  # neurons in the one hidden layer
MEMBERS = 5  # networks for each case, their predictions averaged
GAP = 56  # days before and after the season predicted that are not used to train for it
DELTA = 1.0  # percentage points: "close" if 95% of the distances between the two b are below it
ALPHA = 0.05  # "detectably different" if the p-value of the equality test is this or less (Jaeger 2026)
VERSIONS = ("network", "network + straight lines")  # "Best" keeps the one that predicts better

# ------------------------------------------ technical details of the AI (MODEL.md, fixed before training)
MAX_PASSES = 200  # passes over the data, at most
PATIENCE = 20  # passes without a better practice score before the network stops
BATCH = 256  # rows in each step of Adam
LEARNING_RATE = 0.001  # Adam's step (Kingma and Ba 2015), with their other two numbers
BETAS = (0.9, 0.999)
PROCESSES = 4

SEASONS = [(pd.Timestamp(f"{year}-07-01"), pd.Timestamp(f"{year + 1}-06-30"))
           for year in range(FIRST.year, LAST.year)]


# ----------------------------------------------------------------------- the columns

def inputs(rows, calendar, past):
    """What the network sees: the main model's columns, without P and without the baselines."""
    frame = design(rows, calendar, past, winter=False)
    names = [c for c in frame.columns if c != "P" and not c.startswith("baseline_")]
    return frame[names].to_numpy(dtype=float), names


def season_of(rows):
    """0 for 2021-22, 1 for 2022-23, and so on (a season runs from 1 July to 30 June)."""
    season = np.full(len(rows), -1)
    for k, (start, end) in enumerate(SEASONS):
        season[rows["day"].between(start, end).to_numpy()] = k
    assert (season >= 0).all()
    return season


def folds(rows):
    """For each season predicted: the rows that train its networks, and the practice test among them.

    Training: the other seasons, without the 56 days before and after the season predicted.
    Practice test: the cold half (October to March) of the latest season that trains.
    """
    season = season_of(rows)
    day = rows["day"]
    cold = rows["cold_half"].to_numpy() == 1
    result = []
    for k, (start, end) in enumerate(SEASONS):
        near = day.between(start - pd.Timedelta(days=GAP), end + pd.Timedelta(days=GAP)).to_numpy()
        train = ~near
        practice_season = max(s for s in range(len(SEASONS)) if s != k)
        practice = train & (season == practice_season) & cold
        result.append({"predict": season == k, "train": train, "practice": practice})
    return result


def seen(instrument, cold, learned, wanted):
    """Rows of `wanted` whose instrument has a row in `learned` in the same half of the year.

    A row of an instrument the networks have not seen in that half has no baseline (MODEL.md:
    such rows are left out of both b of the pair).
    """
    known = set(zip(instrument[learned], cold[learned]))
    return wanted & np.fromiter((pair in known for pair in zip(instrument, cold)), bool, len(cold))


def kept_rows(rows, parts=None):
    """The rows that enter both b of each pair: those whose instrument the networks of their
    season have seen in the same half of the year."""
    instrument = pd.factorize(rows["baseline"])[0]
    cold = rows["cold_half"].to_numpy().astype(int)
    kept = np.zeros(len(rows), bool)
    for fold in parts or folds(rows):
        kept |= seen(instrument, cold, fold["train"], fold["predict"])
    return kept


# --------------------------------------------------------------------- the network

def start_weights(seed, inputs_count, size, instruments, straight=False):
    """Random starting weights of one network; the output weights start at zero, so the
    network starts from the baselines alone. `straight` adds the straight-line part, `v`:
    one weight from each input straight to the output, starting at zero."""
    random = np.random.default_rng(seed + [0])  # the starting weights; seed + [1] is the order of the data
    weights = {"w1": random.normal(0, 1 / np.sqrt(inputs_count), (inputs_count, size)),
               "c1": np.zeros(size), "w2": np.zeros(size),
               "a": np.zeros(instruments), "a_winter": np.zeros(instruments)}
    if straight:
        weights["v"] = np.zeros(inputs_count)
    return weights


def output(weights, x, instrument, cold):
    """baselines + network(x), for M networks at once: x is (M, rows, inputs) or (rows, inputs)."""
    hidden = np.tanh(x @ weights["w1"] + weights["c1"][:, None, :])
    picked = np.take_along_axis(weights["a"], instrument, 1) if instrument.ndim == 2 else weights["a"][:, instrument]
    winter = (np.take_along_axis(weights["a_winter"], instrument, 1) if instrument.ndim == 2
              else weights["a_winter"][:, instrument])
    out = np.einsum("mrh,mh->mr", hidden, weights["w2"]) + picked + winter * cold
    if "v" in weights:  # the straight-line part
        out = out + (weights["v"] @ x.T if x.ndim == 2 else np.einsum("mri,mi->mr", x, weights["v"]))
    return hidden, out


def gradients(weights, x, instrument, cold, target, kind, row_weight):
    """The loss of one step and its gradients, for M networks at once.

    x: (M, B, inputs); instrument, cold, target, row_weight: (M, B).
    Pollution ("y"): weighted mean of squared errors / 2, the weights being 1/sigma^2 of each
    row's half of the year: the Normal score with two sigmas, up to numbers that do not move.
    P ("P"): mean of minus the natural log of the Bernoulli chance of what happened.
    """
    members, batch = target.shape
    hidden, out = output(weights, x, instrument, cold)
    if kind == "y":
        error = target - out
        loss = 0.5 * (row_weight * error**2).mean(axis=1)
        d_out = -row_weight * error / batch
    else:
        chance = 1 / (1 + np.exp(-out))
        loss = (np.logaddexp(0, out) - target * out).mean(axis=1)
        d_out = (chance - target) / batch
    d_hidden = d_out[:, :, None] * weights["w2"][:, None, :] * (1 - hidden**2)
    instruments = weights["a"].shape[1]
    flat = (np.arange(members)[:, None] * instruments + instrument).ravel()
    grads = {"w1": np.einsum("mbi,mbh->mih", x, d_hidden), "c1": d_hidden.sum(axis=1),
             "w2": np.einsum("mbh,mb->mh", hidden, d_out),
             "a": np.bincount(flat, d_out.ravel(), members * instruments).reshape(members, instruments),
             "a_winter": np.bincount(flat, (d_out * cold).ravel(), members * instruments).reshape(members, instruments)}
    if "v" in weights:
        grads["v"] = np.einsum("mbi,mb->mi", x, d_out)
    return loss, grads


def row_scores(out, target, kind, sigma=None, cold=None):
    """Score (log10 likelihood) of each row: Normal with two sigmas for y, Bernoulli for P."""
    if kind == "y":
        s = sigma[:, cold] if sigma.ndim == 2 else sigma[cold]
        return -0.5 * np.log10(2 * np.pi * s**2) - ((target - out) / s) ** 2 / 2 * np.log10(np.e)
    return -(np.logaddexp(0, out) - target * out) * np.log10(np.e)


def two_sigmas(out, target, cold):
    """For each network, the sigma of the warm (0) and of the cold (1) half that raises the score most."""
    return np.stack([np.sqrt(((target[cold == h] - out[:, cold == h]) ** 2).mean(axis=1)) for h in (0, 1)], axis=1)


def learn(x, instrument, cold, target, kind, fit, size, seeds, practice=None, passes=None, straight=False):
    """Train MEMBERS networks side by side (they never mix: each has its own weights, data order
    and Adam steps), with early stopping on the rows `practice`, or for `passes[m]` passes each.

    Returns the weights of each network (at its best pass, or after its passes), the best pass
    of each and its practice score.
    """
    members = len(seeds)
    instruments = instrument.max() + 1
    starts = [start_weights(seed, x.shape[1], size, instruments, straight) for seed in seeds]
    weights = {name: np.stack([s[name] for s in starts]) for name in starts[0]}
    fx, fi, fc, ft = x[fit], instrument[fit], cold[fit], target[fit]
    # The baselines start at each instrument's mean (only to save passes: they are learned anyway).
    weights["a"][:], weights["a_winter"][:] = baseline_means(fi, fc, ft, kind, instruments)
    moments = {name: (np.zeros_like(value), np.zeros_like(value)) for name, value in weights.items()}
    randoms = [np.random.default_rng(seed + [1]) for seed in seeds]
    sigma = np.ones((members, 2))
    step = 0
    best = {name: value.copy() for name, value in weights.items()}
    best_pass, best_score = np.zeros(members, int), np.full(members, -np.inf)
    waited = np.zeros(members, int)
    total = MAX_PASSES if passes is None else int(max(passes))
    if practice is not None:
        px, pi, pc, pt = x[practice], instrument[practice], cold[practice], target[practice]
    for done_passes in range(1, total + 1):
        order = np.stack([r.permutation(len(ft)) for r in randoms])
        row_weight_all = 1 / sigma**2
        for first in range(0, len(ft), BATCH):
            rows = order[:, first:first + BATCH]
            c = fc[rows]
            row_weight = np.take_along_axis(row_weight_all, c, 1) if kind == "y" else None
            _, grads = gradients(weights, fx[rows], fi[rows], c, ft[rows], kind, row_weight)
            step += 1
            correction = LEARNING_RATE * np.sqrt(1 - BETAS[1] ** step) / (1 - BETAS[0] ** step)
            for name, g in grads.items():
                m, v = moments[name]
                m *= BETAS[0]
                m += (1 - BETAS[0]) * g
                v *= BETAS[1]
                v += (1 - BETAS[1]) * g * g
                weights[name] -= correction * m / (np.sqrt(v) + 1e-8 * np.sqrt(1 - BETAS[1] ** step))
        if kind == "y":  # the two sigmas, measured again on the rows that train
            sigma = two_sigmas(output(weights, fx, fi, fc)[1], ft, fc)
        if passes is not None:  # learning again: keep each network after its own number of passes
            for m in np.flatnonzero(np.asarray(passes) == done_passes):
                for name in weights:
                    best[name][m] = weights[name][m]
            continue
        out = output(weights, px, pi, pc)[1]
        now = row_scores(out, pt, kind, sigma, pc).mean(axis=1)
        better = (now > best_score) & (waited < PATIENCE)
        for m in np.flatnonzero(better):
            for name in weights:
                best[name][m] = weights[name][m]
            best_pass[m], best_score[m] = done_passes, now[m]
        waited = np.where(better, 0, waited + 1)
        if (waited >= PATIENCE).all():
            break
    return best, best_pass, best_score


def baseline_means(instrument, cold, target, kind, instruments):
    """Each instrument's mean (all year, and the extra for October to March), as starting values."""
    def mean(rows):
        total = np.bincount(instrument[rows], target[rows], instruments)
        count = np.bincount(instrument[rows], minlength=instruments)
        return np.where(count > 0, total / np.maximum(count, 1), np.nan)

    everything = np.ones(len(target), bool)
    overall = np.nan_to_num(mean(everything), nan=target.mean())
    warm = np.where(np.isnan(mean(cold == 0)), overall, mean(cold == 0))
    winter = np.where(np.isnan(mean(cold == 1)), warm, mean(cold == 1))
    if kind == "P":  # chances become log odds
        logit = lambda p: np.log(np.clip(p, 1e-3, 1 - 1e-3) / (1 - np.clip(p, 1e-3, 1 - 1e-3)))
        warm, winter = logit(warm), logit(winter)
    return warm, winter - warm


def predict(weights, x, instrument, cold, kind):
    """The mean prediction of the networks: of log10 pollution for y, of the chance for P."""
    out = output(weights, x, instrument, cold)[1]
    return out.mean(axis=0) if kind == "y" else (1 / (1 + np.exp(-out))).mean(axis=0)


# ------------------------------------------------------- one case: a size, a season, a target

DATA = {}


def share(arrays):
    """Run once in each process: the columns every case needs."""
    os.nice(15)  # low priority, so that the computer stays usable; the numbers do not change
    DATA.update(arrays)


def seeds_of(case):
    """The fixed seeds of the 5 networks of one case: (pollutant, size, season, target, version).

    One seed for each network; it gets [0] added for its starting weights and [1] for the
    order of the data, so no two random streams are the same (audit of 2026-12-16).
    """
    pollutant, size, season, kind, version = case
    base = [SEED, ["PM10", "PM2.5", "NO2", "simulated"].index(pollutant), size, season, ["y", "P"].index(kind)]
    return [base + [member, VERSIONS.index(version)] for member in range(MEMBERS)]


def one_case(case):
    """Train the networks of one case and predict the season they have not seen."""
    _, size, season, kind, version = case
    straight = version == VERSIONS[1]
    x, instrument, cold = DATA["x"], DATA["instrument"], DATA["cold"]
    target = DATA[kind]
    fold = DATA["folds"][season]
    train, practice = fold["train"], fold["practice"]
    # Standardise each column on the rows that train (a column that never changes there becomes 0).
    mean, spread = x[train].mean(axis=0), x[train].std(axis=0)
    x = (x - mean) / np.where(spread > 1e-12, spread, np.inf)
    seeds = seeds_of(case)
    early = seen(instrument, cold, train & ~practice, practice)  # practice rows with a baseline
    _, best_pass, best_score = learn(x, instrument, cold, target, kind, train & ~practice, size, seeds,
                                     practice=early, straight=straight)
    weights, *_ = learn(x, instrument, cold, target, kind, train, size, seeds, passes=np.maximum(best_pass, 1),
                        straight=straight)
    rows = np.flatnonzero(fold["predict"])
    return case, rows, predict(weights, x[rows], instrument[rows], cold[rows], kind), best_pass, best_score


# --------------------------------------------------------------------- the comparison

def compare(main_weight, main_values, network_weight, network_values, delta=DELTA, alpha=ALPHA):
    """The verdict on one pair, from the same bootstrap copies (MODEL.md, following Jaeger 2026).

    The difference is the main b minus the network's b, in percentage points, found on the data
    and on each copy. "Close" (Jaeger's minimum equivalence bound): 95% of the copies' distances
    from zero are below delta. "Detectably different" (Jaeger's range test of equality; for two
    estimates the range is their distance): the copies are moved so that they are centred on zero,
    and p = (1 + copies at least as far from the difference found as it is from zero) / (copies + 1)
    is alpha or less. The window is the same test drawn as a range: centred on the difference
    found, the same width on both sides, and it leaves zero out exactly when p is alpha or less.
    The smallest delta that would have given "close" is always given.
    """
    found = float(percent(main_weight) - percent(network_weight))
    difference = percent(np.asarray(main_values)) - percent(np.asarray(network_values))
    smallest = float(np.quantile(np.abs(difference), 0.95, method="inverted_cdf"))
    distance = np.sort(np.abs(difference - found))
    p_value = (1 + int(np.sum(distance >= abs(found)))) / (len(distance) + 1)
    allowed = int(np.floor(alpha * (len(distance) + 1) - 1))  # copies as far as that, at most, for p <= alpha
    width = float(distance[-allowed - 1]) if allowed >= 0 else np.inf
    close, different = smallest < delta, p_value <= alpha
    assert different == (abs(found) > width)
    verdict = {(True, False): "close", (True, True): "close but detectably different",
               (False, False): "cannot tell", (False, True): "different"}[(close, different)]
    return {"verdict": verdict, "smallest_delta_for_close": round(smallest, 3),
            "difference_points": round(found, 3), "equality_p_value": round(p_value, 4),
            "difference_low_points": round(found - width, 3), "difference_high_points": round(found + width, 3)}


def season_score(prediction, target, kind, cold):
    """Mean score (log10 likelihood) of predictions of seasons the networks have not seen.

    Pollution: Normal, with the two sigmas that raise the score most for these errors. P:
    Bernoulli, with the mean chance of the 5 networks. Higher is better.
    """
    if kind == "y":
        error = target - prediction
        sigma = np.array([np.sqrt(np.mean(error[cold == h] ** 2)) for h in (0, 1)])
        return float(score(error, sigma[cold]).mean())
    chance = np.clip(prediction, 1e-12, 1 - 1e-12)
    return float(np.mean(target * np.log10(chance) + (1 - target) * np.log10(1 - chance)))


def ranged(weight, values):
    low, high = np.percentile(percent(values), [2.5, 97.5])
    return {"effect_percent": round(float(percent(weight)), 3),
            "low_percent": round(float(low), 3), "high_percent": round(float(high), 3)}


def check(rows, calendar, past, window=None, name="simulated", processes=PROCESSES, repeats=REPEATS,
          seed=SEED, progress=print):
    """The whole check for one pollutant: the three sizes against the main model, on the same rows.

    `window` is the length of the bootstrap windows when the test with fake restrictions fixed it
    (MODEL.md); otherwise the rule's window, found by the main model on the same rows.
    """
    x, _ = inputs(rows, calendar, past)
    instrument = pd.factorize(rows["baseline"])[0]
    cold = rows["cold_half"].to_numpy().astype(int)
    y, p = rows["y"].to_numpy(float), rows["P"].to_numpy(float)
    parts = folds(rows)
    kept = kept_rows(rows, parts)
    arrays = {"x": x, "instrument": instrument, "cold": cold, "y": y, "P": p, "folds": parts}
    cases = [(name, size, season, kind, version) for size in SIZES[::-1] for season in range(len(SEASONS))
             for kind in ("y", "P") for version in VERSIONS]
    predictions = {(size, kind, version): np.full(len(rows), np.nan)
                   for size in SIZES for kind in ("y", "P") for version in VERSIONS}
    training = {}
    with ProcessPoolExecutor(processes, initializer=share, initargs=(arrays,)) as pool:
        for count, (case, where, values, best_pass, best_score) in enumerate(pool.map(one_case, cases), 1):
            _, size, season, kind, version = case
            predictions[size, kind, version][where] = values
            training[f"{size} neurons, {version}, season {season + 1}, {kind}"] = {
                "best_passes": best_pass.tolist(), "practice_scores": np.round(best_score, 5).tolist()}
            progress(f"  {name}: network {count} of {len(cases)} trained", flush=True)

    # The main model again on the same rows, and the same bootstrap copies for everything.
    same = rows[kept].reset_index(drop=True)
    main = estimate(same, calendar, past, repeats=repeats, seed=seed, window=window)
    length = main["length"]
    day = (same["day"] - FIRST).dt.days.to_numpy()
    cold_kept = cold[kept]
    result = {"rows": int(kept.sum()), "rows_left_out": int((~kept).sum()),
              "instruments_left_out": sorted(str(b) for b in set(rows.loc[~kept, "baseline"])),
              "window_days": int(length),
              "main_on_the_same_rows": ranged(main["weight"], main["values"][length]), "sizes": {}}
    for size in SIZES:
        # "Best": for each prediction, the version with the higher score on the seasons not seen.
        scores = {kind: {version: season_score(predictions[size, kind, version][kept], target[kept], kind, cold_kept)
                         for version in VERSIONS} for kind, target in (("y", y), ("P", p))}
        chosen = {kind: max(VERSIONS, key=lambda version: scores[kind][version]) for kind in scores}
        surprise_y = y[kept] - predictions[size, "y", chosen["y"]][kept]
        surprise_p = p[kept] - predictions[size, "P", chosen["P"]][kept]
        assert np.isfinite(surprise_y).all() and np.isfinite(surprise_p).all()
        slope = surprise_p[:, None]
        weight, sigma = solve(sums(slope, surprise_y, cold_kept))
        values = bootstrap(daily_sums(slope, surprise_y, cold_kept, day), length, 0, repeats, seed)
        result["sizes"][str(size)] = {**ranged(weight[0], values), **compare(main["weight"], main["values"][length], weight[0], values),
                                      "chosen": chosen,
                                      "scores_on_seasons_not_seen": {k: {v: round(x, 5) for v, x in d.items()}
                                                                     for k, d in scores.items()},
                                      "sigma_warm_cold": np.round(sigma, 4).tolist()}
    result["all_three_close"] = all(part["verdict"] == "close" for part in result["sizes"].values())
    result["training"] = training
    return result


# ------------------------------------------------------------------------ commands

def run():
    """The check on the real data: saved in a new file, nothing about b is printed."""
    commit, changed, reason = new_run("network", "check_network.py run")
    made = datetime.now()
    winners = json.loads((PROJECT / "analysis" / "contest.json").read_text())
    fake = json.loads((PROJECT / "analysis" / "fake-restrictions.json").read_text())
    windows = {name: part["decision"]["window_to_use"] for name, part in fake["pollutants"].items()}
    saved = {"made": made.isoformat(timespec="seconds"), "code_commit": commit,
             "code_changed_since_commit": changed, "reason_for_a_new_run": reason, "made_with": data_used(),
             "repeats": REPEATS, "seed": SEED,
             "settings": {"sizes": SIZES, "versions": VERSIONS, "members": MEMBERS, "gap_days": GAP,
                          "delta_points": DELTA,
                          "max_passes": MAX_PASSES, "patience": PATIENCE, "batch": BATCH,
                          "learning_rate": LEARNING_RATE},
             "pollutants": {}}
    for name, rows in load().items():
        calendar, past = winners[name]
        window = None if windows[name] == "rule" else int(windows[name])
        print(f"{name}: calendar {calendar}, {past} ...", flush=True)
        saved["pollutants"][name] = {"calendar": calendar, "past_days": past,
                                     **check(rows, calendar, past, window, name)}
    file = save("network", saved, made, commit, changed)
    print(f"Saved in {file}, not opened. To see it: check_network.py show")


def show(saved=None, title=""):
    """List the saved runs and print one: the file named after `show`, or the one that counts."""
    if saved is None:
        file, saved = saved_runs("network")
        if file is None:
            sys.exit("No saved result yet: run check_network.py run first.")
        title = (f"\n{file.name}: made {saved['made']}, code {saved['code_commit']}"
                 f"{' with changes not committed' if saved['code_changed_since_commit'] else ''}")
    print(title)
    for name, part in saved["pollutants"].items():
        print(f"\n{name}: {part['rows']} rows ({part['rows_left_out']} left out, instruments the networks"
              f" have not seen), windows of {part['window_days']} days")
        m = part["main_on_the_same_rows"]
        print(f"  main model on the same rows: {m['effect_percent']:+.2f}%,"
              f" 95% range {m['low_percent']:+.2f}% to {m['high_percent']:+.2f}%")
        for size, r in part["sizes"].items():
            print(f"  {size:>2} neurons: {r['effect_percent']:+.2f}%, 95% range {r['low_percent']:+.2f}% to"
                  f" {r['high_percent']:+.2f}%; difference {r['difference_points']:+.2f} points"
                  f" (window {r['difference_low_points']:+.2f} to {r['difference_high_points']:+.2f},"
                  f" p {r['equality_p_value']:.3f}); {r['verdict']}"
                  f" (close from a margin of {r['smallest_delta_for_close']:.2f} points)")
            for kind, label in (("y", "pollution"), ("P", "P")):
                got = r["scores_on_seasons_not_seen"][kind]
                print(f"      {label}: {r['chosen'][kind]} chosen; scores on the seasons not seen: "
                      + ", ".join(f"{version} {value:.5f}" for version, value in got.items()))
        print(f"  the straight lines are good enough (all three close): {'yes' if part['all_three_close'] else 'no'}")


if __name__ == "__main__":
    {"run": run, "show": show}[sys.argv[1]]()
