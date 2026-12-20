# Check: a small neural network (not used)

Tried on SIMULATED pollution and replaced by the squares of the weather. Kept as a record. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Check with a small neural network (tried, not used)

**Replaced on 2026-12-19, before any fit, by the squares of the weather** (see
["Check with the squares of the weather"](check-squares.md)). It was never run on the real pollution and is not part of
the results. The rules and the tests below stay as they were written, as a
record of what was tried; the tests were made before the four columns for
school closures and 1 January were added, and were not run again after.

Decided by the student on 2026-12-11, before any fit (option 2 of 3). The main
model uses straight lines only. On days *without* restrictions (fitted on
2021-22 and 2022-23, looked at on 2023-24) it predicts a little too little
PM10 and PM2.5 when the boundary layer is at its lowest (about 2% and 4%), and
restrictions fall on such days. So each model is fitted a second time, with a
small neural network that can learn curves:

*y* = baseline + neural network(weather, calendar, past days) + *b*·*P*

*P* stays outside the network, so *b* is still one number. If the two *b* are
close, the straight lines are good enough; if not, the writeup says so. Both
are reported, whatever they are. The size of the network is fixed before it is
trained.

**How, decided by the student on 2026-12-13, before any fit**, after reading
what researchers do (Chernozhukov et al. 2018, "Double/debiased machine
learning"; Farrell, Liang and Misra 2021, Econometrica):

- **Method A, "two predictions".** Fitting the network and *b* together (the
  formula above) is the "naive" way those papers warn against: the network is
  held back so that it does not learn noise, and what it fails to learn about
  the weather ends up in *b*. Instead, one network predicts the pollution and
  another predicts *P* from the same inputs (weather, calendar, past days),
  each for a season it was not trained on (one season at a time). *b* is then
  the straight-line slope between the two "surprises": pollution minus its
  prediction, and *P* minus its prediction. The last step is a straight line,
  so *b* gets a 95% range from the same bootstrap as the main answer.
- **Three sizes, fixed now and all reported:** one hidden layer with 2, 8 and
  32 neurons (2 and 8 are the sizes used by Chernozhukov et al.; Farrell et
  al. show eight networks and say most gave similar results). No size is
  chosen, so nothing can be tuned to the result. With three pollutants, that
  is nine *b*. (Corrected on 2026-12-14 after reading Farrell et al.'s text:
  before, this said they report every size they tried, but they write that
  they tried "a variety" and present eight examples.)
- **When a *b* of the network counts as "close" to the main one: a margin Δ,
  a fixed number of percentage points chosen before the fit from the
  question** (decided by the student on 2026-12-14, option 1 of 3; not
  chosen: half of |*b*|, or no margin and a judgement after seeing *b*). How
  it is applied (a technical default of the AI, following Jaeger 2026): on
  each copy of the bootstrap, with the same windows, both *b* are computed as
  percentages and their distance taken; they are "close" if 95% of these
  distances are below Δ. The equality test uses the same copies, and is
  Jaeger's (see below). Four
  verdicts: close; close but detectably different (a real but small
  difference); cannot tell; different. The writeup also gives, always, the
  smallest Δ that would have given "close".
  - *Checked against Jaeger's text on 2026-12-17* (finding 9 of the audit,
    at the student's request). The rule for "close" is his: the "minimum
    equivalence bound" is the 95th percentile of the bootstrap ranges (for
    two estimates, the range is their distance), and the estimates are
    called equivalent if it is within the tolerance (Section III.A and the
    table in III.C). He says it "adapts the logic" of the two one-sided
    tests of Schuirmann 1987; for two estimates near each other it is
    stricter than those tests (about 1.96 standard errors instead of 1.645),
    which is the audit's point. The equality test was not quite his: the
    code asked whether the 95% range of the differences contains zero, while
    he moves every copy so that it is centred on the estimate and counts how
    often its distance is at least as large as the one found (a p-value,
    "different" if 0.05 or less). The two give the same verdict when the
    copies form a symmetric bell, and can differ when it is lopsided.
  - *Equality test: Jaeger's, decided by the student on 2026-12-17, before
    any run on the real data* (options: his test, or keeping the range and
    writing that it differs from his). With *d* the main *b* minus the
    network's *b*, in points, found on the data, and *d*\* the same on each
    copy: p = (1 + the number of copies with |*d*\* − *d*| ≥ |*d*|) / (1,000
    + 1), and "detectably different" if p ≤ 0.05. The writeup gives the same
    test as a window: centred on *d*, the same width on both sides (the
    951st of the 1,000 distances |*d*\* − *d*|), which leaves zero out
    exactly when p ≤ 0.05. `compare`, now in `uncertainty.py`; its test checks
    the four verdicts, a lopsided bell where the old way and his disagree,
    and p counted by hand on four copies.
- **Δ = 1 percentage point, the same for the three pollutants** (decided by
  the student on 2026-12-14, before any fit; the other options were 2
  points, or a number of the student's own). Why: with one baseline for the
  whole year, the test with fake restrictions gave a fake effect of about 2
  points (+2.4% PM10, +1.9% PM2.5), which the student judged a problem and
  changed the model for, while about 0.2 points was accepted as zero. 1
  point is half of that problem. With 1 point, "cannot tell" is possible if
  the difference between the two *b* is uncertain; the writeup then gives
  the smallest Δ that would have worked.
- **Nine pairs: the main model with each size, for each pollutant**
  (decided by the student on 2026-12-14, before any fit). This is the
  question asked: do the straight lines give the same *b* as each network?
  For each pollutant, the writeup says that the straight lines are good
  enough only if all three pairs are "close"; otherwise it names each pair's
  verdict. Not chosen: three groups (the main model and the three sizes
  together, which also asks the networks to agree with each other, and is
  always at least as strict), and pairs with the group's spread shown
  without a verdict.
- **How long the networks train: early stopping** (decided by the student on
  2026-12-15, before any training; not chosen: the weight penalty of
  Chernozhukov et al., or a fixed number of passes). Part of the seasons the
  network learns from is kept aside as a practice test, a block of time and
  not random days (Roberts et al. 2017: days close in time are alike, so
  random days would make the error look smaller). After each pass over the
  data the prediction error on the practice test is computed (never *b*);
  when it has stopped improving for a while, training stops and the network
  of the best pass is kept (Prechelt 1998, "Early stopping – but when?").
  Which block is the practice test, the largest number of passes, how long
  to wait and whether to train again on all the seasons are technical
  details of the AI, fixed and written here before the first training.
- **How the baselines enter: as in the main model** (decided by the student
  on 2026-12-15, before any training; not chosen: taking away each
  instrument's mean first, or giving the network each station's means). Each
  instrument keeps its pair of baselines (all year, and the extra for
  October to March): 182 parameters for PM10 (91 instruments), 112 for PM2.5
  (56), 176 for NO₂ (88). They are added to the network's output, not fed
  into it: the network only sees weather, calendar and past days, as the
  main model's weights do. The baselines and the network's weights are
  learned together, in the same training, for both networks (the one for
  pollution and the one for *P*). So the only difference from the main model
  is that the weather, calendar and past days can act along curves. With
  about 1,461 days per station, estimating one baseline per instrument
  causes almost no bias (Nickell 1981: it shrinks like 1 divided by the
  number of days). Clarke and Polselli 2024 (Econometrics Journal) recommend
  first differences instead, but for panels without past outcomes among the
  inputs; ours has them.
- **Rows of an instrument the network has not seen: left out of both *b*
  of the pair** (decided by the student on 2026-12-15, before any training;
  not chosen: leaving them out of the network's *b* only, or giving them a
  level taken from another instrument or from the mean of all). 11
  instruments appear in one season only (6 for PM10, 5 for PM2.5, under 1%
  of the rows; 10 are new instruments that started in 2024-25, with 100 to
  170 days each, and one PM2.5 instrument has only 2021-22), so they have no
  baseline when their season is the one predicted. Their rows are left out
  of the network's *b*, and for the comparison the main *b* is computed
  again on the same rows (Jaeger 2026: estimates from the same data); the
  main answer keeps all rows. The contest did the same. Semenova et al. 2023
  (Quantitative Economics) split panels like ours by time only, so that
  each unit's own effect is estimated in every part, which these
  instruments are not.
- **Five networks for each case, with their predictions averaged** (decided
  by the student on 2026-12-15, before any training; not chosen: one
  training with a fixed seed, or one *b* per training and their median).
  Each network (for pollution and for *P*, each size, each season predicted,
  each pollutant) is trained 5 times; the 5 differ only in their random
  starting weights and the order of the data, and their predictions are
  averaged (Lakshminarayanan et al. 2017, "deep ensembles", who recommend
  5). So there is still one *b* and the same bootstrap; the seeds are fixed
  in the code. It takes about 5 times longer.
- **A gap of 56 days on each side of the season being predicted, for all
  three pollutants** (decided by the student on 2026-12-15, before any
  training; not chosen: no gap, or a gap as long as each pollutant's
  bootstrap window, 56 days for PM10 and 7 for PM2.5 and NO₂). Days close in
  time are alike, so a network that learned 30 June would have partly seen
  1 July. Semenova et al. 2023 (Quantitative Economics) leave out the
  neighbouring blocks of time when they fit the networks, and recommend at
  least 10 blocks; with our four seasons that would leave too little, so
  only a gap is left out. The 56 days before and after the season being
  predicted are not used to train the networks for that season (they still
  count in *b*). They fall between May and August, when there is never a
  restriction, and are 5% to 10% of the training rows. The same paper splits
  panels like ours by time only, so that each unit's own effect is
  estimated in every part.
- With this, the rules of the network check are complete.
- **Technical details of the AI** (fixed on 2026-12-15, before any training
  on the real pollution; tried only on SIMULATED pollution, see below). In
  `analysis/check_network.py`:
  - *Practice test:* the cold half (October to March) of the latest season
    that trains: 2024-25, or 2023-24 when 2024-25 is the season predicted. It
    is a whole winter because restrictions happen only in winter, so the
    network for *P* can only be judged there; the latest, because a practice
    test at the end of the data is the usual choice for data ordered in time.
    No gap around it: it only chooses the pass at which to stop.
  - *What the practice test measures:* the score (log₁₀ likelihood). For
    pollution, a Normal with the two *σ* of the main model, measured again
    after each pass. For *P*, which is a yes/no, a Bernoulli: the network
    gives the chance of a restriction as σ(baselines + network), like a
    logistic regression with one hidden layer; the chances of the 5 networks
    are averaged.
  - *Neurons:* tanh, which is the σ of logistic regression stretched to go
    from −1 to 1 (tanh(*z*) = 2σ(2*z*) − 1): the networks it can make are the
    same, and it learns faster (LeCun et al. 1998, "Efficient BackProp"; from
    memory). Each input column is put in standard units on the rows that
    train.
  - *Starting point:* random weights into the neurons, zero weights out of
    them, and each instrument's baselines at its mean: each network starts
    from the baselines alone.
  - *Optimizer:* Adam (Kingma and Ba 2015, "Adam: a method for stochastic
    optimization"), with the numbers they suggest (step 0.001, 0.9 and
    0.999), on groups of 256 rows in random order.
  - *How long:* at most **200 passes**; training stops after **20 passes**
    without a better practice score, and the best pass is noted. In a trial
    with PM2.5's real inputs and record of restrictions and SIMULATED
    pollution (2021-22 predicted), the networks for pollution reached their
    best between pass 7 and 60 and those for *P* between pass 1 and 27, so
    both numbers leave room. The networks for *P* stop early: restrictions
    come in few waves, which a network soon learns by heart.
  - *Training again on all the seasons that train* (this changes "the
    network of the best pass is kept" above): each network is then trained
    again from the same starting weights on all its seasons, the practice
    winter included, for its own best number of passes, and that network is
    the one kept. Without this, the networks would learn from two winters
    only (of four, one is predicted and one would be the practice test). This
    is one of the ways described by Goodfellow, Bengio and Courville 2016
    ("Deep learning", section 7.8; from memory: the book could not be opened
    on 2026-12-14).
  - *The last step:* *b* is the slope of the straight line through zero
    between the two surprises (no constant, as in Chernozhukov et al. 2018),
    with the two *σ*, found by the same formula as the main model. Its 95%
    range comes from the same bootstrap copies as the main *b* on the same
    rows (the same windows: 56 days for PM10, the rule's window for PM2.5
    and NO₂).
  - *Rows the networks have not seen:* a row is left out when its instrument
    has no row in the same half of the year (October to March, or April to
    September) among the rows that train its season's networks, because one
    of its two baselines is then not learned. On the real tables this gives
    exactly the 11 instruments above: 765 rows of PM10, 530 of PM2.5, none of
    NO₂ (counted from the instruments and days only).
  - *Seeds:* fixed in the code, one for each network, made from the seed of
    the bootstrap (2026), the pollutant, the size, the season predicted,
    which of the two networks, which of the 5 and which version; then one
    part for the starting weights and one for the order of the data.
    (Corrected on 2026-12-16, finding 8 of the audit: before, the starting
    weights of each network "network + straight lines" had the same seed as
    the order of the data of its plain twin. The test below was run again.)
  - *What the networks cannot learn* (limits for the writeup): when 2021-22
    is predicted, the extraordinary period (COVID-19, until 31 March 2022) is
    never "yes" in the seasons that train, so its networks cannot know it;
    and when 2021-22 or 2024-25 is predicted, the trend over the years goes a
    little beyond the years seen. The main model, fitted on all four
    seasons, does not have this problem.
  - *Saving:* `check_network.py run` computes everything and saves it in
    `analysis/results/network-….json` without printing any *b*, as in
    ["Saving the result"](code-and-results.md); `check_network.py show` prints it.
- **Test on SIMULATED pollution: the first version does not pass** (2026-12-15,
  `analysis/test_check_network.py`; PM2.5's real inputs and record of
  restrictions, made-up pollution with a true *b* of −5%, 4 data sets of
  each kind; the rules for passing were written in the test before its first
  run). The gradients, the four verdicts, the gap of 56 days and the
  practice test are right. But the networks' *b* is not close enough to the
  *b* of the right straight-line model (the one that made the data; with the
  curve, the main model plus the curve as one more column):

  | Made-up pollution | Right model | Main model | 2 neurons | 8 neurons | 32 neurons |
  | --- | --- | --- | --- | --- | --- |
  | straight lines | −5.83% | −5.83% | −5.04% (+0.79) | −4.43% (+1.40) | −4.70% (+1.13) |
  | curve in the boundary layer, 0.02·*z*² | −5.04% | −2.90% | −3.19% (+1.85) | −3.39% (+1.66) | −3.66% (+1.38) |

  (Means of 4 data sets; in brackets, points from the right model. The rule
  was: within 1 point for each size and each kind; 5 of the 6 fail.)
  - *What it means.* When the straight lines are right, the networks' *b* is
    about 1 point closer to zero than it should be; when they are wrong by
    about 2 points, the networks are wrong by almost as much, in the same
    direction. So the check cannot tell these two cases apart. 23 of the 24
    verdicts were "cannot tell" and one "different": the distances
    between the two *b* spread more than 1 point ("close" would have needed a
    margin of 1.7 to 3.9 points, 2.3 to 3.1 on average for each size and
    kind). Run twice, the test gave exactly the same numbers.
  - *Why* (the AI's reading, from extra runs on the same kind of made-up
    data). It is not a mistake in the program: the gradients agree with
    small numerical steps to 1e-9, and the program gives the same numbers
    when run again. Each network learns from three seasons and predicts the
    fourth, and what it does not learn well (an effect of the past days
    learned a little too weak, for example) stays in both surprises and
    moves *b*. The networks for *P* are also a little overconfident in the
    seasons they have not seen (for example, rows given a chance of 10-20%
    had a restriction 8% of the time), which alone moves *b* about 5% of its
    size towards zero. What method A promises holds when there are many
    rows that do not depend on each other; here restrictions come in 24
    waves, so the networks for *P* have little to learn from.
  - *Tried* (SIMULATED pollution only, 8 neurons): each network with a
    straight-line part as well (direct connections from the inputs to the
    output, so that the neurons only have to learn the curves). The distance
    from the right model fell to +0.82 points with straight lines and +1.24
    with the curve; the verdicts stayed "cannot tell".
- **"Best", decided by the student on 2026-12-16**, after the test above and
  before any training on the real pollution (not chosen: keeping the first
  version with the test's warning, or always adding the straight-line part).
  As in the column "Best" of Chernozhukov et al. 2018 (Section 6), each
  network comes in two versions: the one above, and one with a straight-line
  part (one weight from each input straight to the output, starting at zero,
  so that the neurons only add curves to straight lines). For each
  pollutant, size and prediction (pollution or *P*), the program keeps the
  version with the higher score on the seasons it was not trained on: the
  four seasons, each predicted by networks that did not see it, on the rows
  that enter *b* (for pollution a Normal with the two *σ* that fit those
  errors best, for *P* a Bernoulli). Pollution and *P* may end up with
  different versions. The choice uses the scores only, never *b*; the scores
  of both versions are saved and reported, as Bach et al. 2024 (CLeaR)
  advise. The training takes twice as long.
  - *Why* (the AI's reading of the sources, 2026-12-16): researchers put
    straight-line methods among the candidates (Chernozhukov et al. report a
    lasso with squares and interactions next to the networks; Ahrens,
    Hansen, Schaffer and Wiemann 2024 combine linear and flexible methods
    and note that the best may be a simple one), and choose by how well each
    predicts data it has not seen, never by the estimate. A network with a
    straight-line part contains the main model, so the check asks whether
    curves add something to the straight lines. Bach et al. 2024 find that
    better predictions go with a smaller bias, but that this measure is
    noisy with little data.
  - *Caution:* Advani, Kitagawa and Słoczyński 2019 (Journal of Applied
    Econometrics) find that simulations built on the real data are often
    worse than chance at choosing the estimator with the smallest bias, and
    advise using several estimators and comparing them. So the test below is
    a check of the program, not a proof that "Best" has the smallest bias.
- **Test on SIMULATED pollution with "Best"** (2026-12-16, the same test,
  data sets and rules as above), **run again after the correction of the
  seeds** (finding 8 of the audit of 2026-12-16): 3 of the 6 cases pass, 3
  do not.

  | Made-up pollution | Right model | Main model | 2 neurons | 8 neurons | 32 neurons |
  | --- | --- | --- | --- | --- | --- |
  | straight lines | −5.83% | −5.83% | −5.27% (+0.56) | −5.32% (+0.51) | −5.05% (+0.78) |
  | curve in the boundary layer, 0.02·*z*² | −5.04% | −2.90% | −3.57% (+1.48) | −3.71% (+1.33) | −3.81% (+1.23) |

  (Means of 4 data sets; in brackets, points from the right model; within
  1 point passes.) "Best" chose the version with the straight-line part
  every time, for pollution and for *P*. Compared with the first version,
  the networks' *b* is closer to the right one in all six cases, and with
  the curve it is between the main model's and the right one (the main
  model is 2.14 points off). All 24 verdicts are "cannot tell" (also after
  the change to Jaeger's equality test: rerun on 2026-12-17, the same *b*
  to the hundredth, the same 24 verdicts); "close"
  would have needed a margin of 1.8 to 3.3 points (2.2 to 2.6 on average).
  So, with four winters, the check can say how far the networks' *b* is
  from the main one, but not "close" with a margin of 1 point.
  - *Before the correction of the seeds* the same test gave, with the curve,
    +1.49, +1.29 and +0.92 points (so 4 of 6 passed), and 23 verdicts
    "cannot tell" and 1 "different". Only the random starting weights and
    the order of the data changed, and the 32-neuron case moved by 0.3
    points: so the random part of training alone moves these numbers by a
    few tenths of a point, and one case passing or failing near the line
    of 1 point says little. The result that stays is the same: the networks
    get closer to the right *b* than the main model with the curve, but not
    within 1 point.
- **The check was never run on the real data** (until 2026-12-19 it waited
  for the student's word; then it was replaced).
  Sources read on 2026-12-14 for the choices above: Jaeger 2026 (IZA DP
  18851, a working paper, not yet peer-reviewed) proposes, for estimates
  made on the same data, a bootstrap that computes all of them on each
  resample, a tolerance fixed in advance "grounded in theory, policy, or the
  previous literature", and four verdicts; it builds on the two one-sided
  tests of bioequivalence (Schuirmann 1987) and on Hausman-type tests (Lu
  and White 2014). Chernozhukov et al. compute the range of *b* with the
  networks' predictions held fixed (their Theorem 3.2), so the network is
  not trained again inside the bootstrap.
- **Not the answer:** the main model stays the only one that gives the answer
  and the only one tested on the locked test set.
