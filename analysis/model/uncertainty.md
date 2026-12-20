# How sure we are of *b*

The bootstrap, and the test with fake restrictions that widens its ranges. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## How sure we are of *b*

Decided by the student on 2026-12-09. Stations on the same day share the same
air, and neighbouring days are alike, so a formula that treats every row as
independent would make us overconfident. Instead we use a simulation: the
bootstrap (course book, chapter 4.5), resampling whole blocks of days instead
of single rows:

1. Cut the training period (2021-07-01 to 2025-06-30) into **windows of
   consecutive days that can start on any day** (the student's idea): for
   7-day windows, Monday 1 to Sunday 7, Tuesday 2 to Monday 8, and so on.
   Each window keeps all stations and all its days together.
   **Window length** (decided by the student on 2026-12-09, after the
   audit): smog episodes last up to about 20 days, so the length comes from
   the data. After the final fit on the training data, we find *N*, the
   number of days after which the model's errors at a station stop being
   related to each other: the first lag at which their correlation,
   averaged over stations, falls below 0.1 (the search stops at 120 days,
   so an *N* of 120 means 120 or more: `show` and the writeup say so). *N*
   is found in two ways and the
   longer one is used (decided by the student on 2026-12-11, after the second
   audit): as just said, and from the errors averaged over all stations day
   by day. The second way can see an error shared by the whole plain, which
   the local noise of each station may hide. The window length is *N*
   rounded up to a whole number of weeks (so each window has the same mix
   of weekdays), and at most 56 days, because with longer windows each
   resampled data set would hold too few windows. If *N* is over 56, the
   writeup says that the model leaves some slow pattern unexplained. This
   uses only training data and does not look at *b*. The writeup also
   gives, in one line, the ranges with 7-, 14- and 28-day windows, to show
   how much the length matters.
2. Build a new data set of about the same length by picking windows at
   random, with repeats allowed, and fit the model again to get a new *b*.
   Each row keeps its real past days, worked out before the windows are
   cut, so a window never takes its past days from an unrelated one.
3. Repeat this 1,000 times. The spread of the *b* values tells us how sure we
   are. **The range we report is the middle 95%** of them, from the 2.5th to
   the 97.5th percentile (decided by the student on 2026-12-11, before any
   fit; this said "without the 25 lowest and the 25 highest" until
   2026-12-17, when the audit found that each end falls between the 25th and
   the 26th value from its side, 97.5% of the way to the 26th, so the range
   is a hair wider than those words say: on a simulated bell as wide as
   PM10's, about 0.001 percentage points, a difference that does not show
   with one decimal. The student kept the code, which is also how the test
   with fake restrictions was run, and the words were corrected; a first
   correction said "a hair inside", which was the AI's error, fixed the same
   day): it is a confidence interval, made by a method that should miss the
   true effect about once in 20 times.

These ranges are what the student's guesses are compared with. Days at the
very start and end of the period fall into fewer windows, so they are picked
a little less often; with four years of data this matters very little.

### Is the range as wide as it should be? Test with fake restrictions

**Why.** On SIMULATED pollution (`test_main_model.py`, 2026-12-13) the 95%
range contained the true *b* 95, 91 and 88 times out of 100 when the noise
shared by the whole plain has a memory of 0, 0.5 and 0.8 (windows of 7, 7
and 14 days). 91 could be chance (it happens 6% of the time with a range
that is really 95%); 88 is not (0.4%). So with long-lasting smog episodes
the range can be too narrow, and we do not know how long-lasting the real
ones are. Run again on 2026-12-18 with the school closures and 1 January
(the other random weights change with the number of columns): 97, 90 and 87
times out of 100 (windows of 7, 7 and 14 days), the same picture.

**How** (decided by the student on 2026-12-14, before any fit; the "placebo
laws" of Bertrand, Duflo and Mullainathan 2004, Quarterly Journal of
Economics), in `test_fake_restrictions.py`:

1. The cold half-years (October to March) of the training period are put in
   one row, in order. 150 times, the real calendar of restrictions (all
   stations together, so episodes and regions keep their real shape) is moved
   along that row by a random number of days, at least 30 away from the real
   one. A fake restriction is a day where the moved calendar has one and the
   station had no real one.
2. The main model is fitted with the real *P* and the fake one side by side.
   The fake days had no restriction, so the true effect of the fake one is
   **zero**. The weight of the real *P* is computed but never printed or
   saved.
3. For each of the 150, the 95% range of the fake effect is made exactly as
   for *b* (same bootstrap, a different random seed each time), with the
   window from the rule above and with 14, 28 and 56 days.

**Rule**, for each pollutant on its own (a technical default set by the AI):

- If the range from the rule's window contains zero **at least 136 times out
  of 150**, the rule stays. Below 136 would happen less than once in 100 by
  chance if the range were really 95% and the 150 tries were separate. They
  are not: it is about 2 in 100 (review of 2026-12-18, point B2; see "The
  150 tries are not separate" below).
- If not, *b* and every check that uses the rule's window take the first of
  14, 28 and 56 days that is longer than the rule's window and passes. If
  none passes, 56 days, and the writeup says the range is still too narrow.
- The writeup gives the counts in one line, whatever they are.

**What it cannot tell.** The fake restrictions fall on ordinary winter days,
not on days picked by a forecast. So this test measures how *wide* the range
should be, not whether *b* is pushed up by the forecasts: that is the job of
the warning check. The 150 moved calendars all come from the same real one,
so the count is a little less precise than 150 separate tries.

**Result** (run of 2026-12-14 with committed code 20ee050, 1,000 repeats;
all numbers in `analysis/fake-restrictions.json`; no real *b* was computed
for this test's output or seen). Times out of 150 that the 95% range
contained zero:

| Pollutant | Rule's window (7 days) | 14 days | 28 days | 56 days | Mean fake effect | Decision by the rule |
| --- | --- | --- | --- | --- | --- | --- |
| PM10 | 135 | 134 | 134 | 135 | +0.18% | **56 days**, and the writeup says the range is still too narrow (about 90% instead of 95%) |
| PM2.5 | 138 | 139 | 136 | 136 | +0.39% | the rule's window stays |
| NO₂ | 140 | 145 | 143 | 143 | −0.02% | the rule's window stays |

(With the school closures added on 2026-12-18 the decision for PM10 became 14 days:
see "Run again on 2026-12-18" below. The 56 days here are no longer used.)

`results.py fit` now takes the window from this file: 56 days for every PM10
fit that uses the rule's window, the rule's window for PM2.5 and NO₂. The
lines with 7, 14 and 28 days stay as they are.

**Run again on 2026-12-18** with the school closures and 1 January
(committed code 8dab23d, 1,000 repeats, the same 150 moved calendars; it
replaced the file; no real *b* was computed for its output or seen):

| Pollutant | Rule's window (7 days) | 14 days | 28 days | 56 days | Mean fake effect | Decision by the rule |
| --- | --- | --- | --- | --- | --- | --- |
| PM10 | 135 | **136** | 134 | 133 | +0.18% | **14 days** (it passes, by one) |
| PM2.5 | 138 | 139 | 138 | 137 | +0.40% | the rule's window stays |
| NO₂ | 140 | 145 | 142 | 142 | −0.02% | the rule's window stays |

By the rule, PM10 now uses 14-day windows, and since it passes, `results.py
fit` would have given it no widened range. But the count moved by one try
only: PM10's range still contains zero 133 to 136 times out of 150 (89% to
91%) whatever the window, as on 2026-12-14.

**Decided by the student on 2026-12-19, before any fit: a widened range for
all three pollutants**, next to the main one and never in its place, whether
or not the range passed (not chosen: only for PM10, as on 2026-12-14; for
none, as the rule says). The reason: how much wider the range should be did
not change when PM10 passed, and PM2.5, which always passed, needs as much.
The factor is the one of 2026-12-14 (1.96 times the spread of the 150 fake
effects, divided by the mean half width of their ranges), with the window
now in use, and never below 1 (`widening` in `results.py`):

| Pollutant | Window | Contains zero | Widened |
| --- | --- | --- | --- |
| PM10 | 14 days | 136 of 150 (91%) | **1.075** times |
| PM2.5 | 7 days | 138 of 150 (92%) | **1.081** times |
| NO₂ | 7 days | 140 of 150 (93%) | **1.006** times |

**Changed by the student later on 2026-12-19, before any fit: one range only.**
The student asked whether two ranges side by side are good practice; the AI,
which had advised them, agreed that they are not: the reader does not know
which one to believe. The writeup gives **only the widened range**, in the
figure and in the text, with one line that says why (not chosen: only the
range before widening, with a line among the limits; both). It is meant to
be a 95% range, like the one before widening, which behaves more like 90% for
PM10. On the 150 fake calendars the widened range contains zero 139 times
for PM10 (93%; 136 before), 139 for PM2.5 (138 before) and 140 for NO₂ (the
same): closer to 95%, and a range that is really 95% gives numbers like
these by chance, but it is not proven to be 95%. The range before widening
stays in the result file and on GitHub. The ranges of the checks are not
widened, so they are compared with the main one before widening.

The rule still chooses the window. The warning check keeps its own rule of
2026-12-17: its alarm uses a widened range only if the test with fake days
before finds the 95% range too narrow, and now it does not. Tried `fit` and
`show` on SIMULATED pollution, saved outside the project.

**The 150 tries are not separate** (point B2 of the review; worked out again
on 2026-12-19 from the fake effects and the record of restrictions, without
reading pollution). Two calendars moved by almost the same number of days
have almost the same fake days, so their effects are alike (correlation
about 0.8 one day apart, 0.3 at 4 to 7 days, about 0 beyond 8). The copies do
not push the count or the factor in one direction, they make them less
precise: taking only tries at least 8 days apart leaves about 51, with 90%,
92% and 93% of ranges that contain zero and factors of 1.11, 1.11 and 1.03.
The 150 are worth about 50 to 80 separate tries (the review: 65 to 110), so the typical
error of a factor is about 0.09. In the writeup: "PM10's range contained zero 136
times out of 150: probably a little narrow, about 90%, but the true share can
be between about 83% and 97%".

What could be done, in separate tries (each line is a range because it
depends on how long smog is assumed to last):

| Fake calendars | Worth about |
| --- | --- |
| 150 moved at random (now) | 50 to 80 |
| 150 moved by evenly spaced numbers of days | 55 to 110 |
| 300 evenly spaced | 60 to 135 |
| all the 670 possible moves | 60 to 137 |
| all of them, plus all of them mirrored in time | no more than without the mirror |

The ceiling comes from the data: four winters hold only so many separate
stretches of weather and smog. 300 evenly spaced moves would bring the typical
error of a factor from about 0.09 to about 0.07. The AI advised against it, and
the moves stay as they are unless the student asks for it.

**How to read it** (the AI's reading, 2026-12-14): the mean fake effects are
close to zero, so the winter baseline is not biased. For PM10, the ranges
are a little too narrow whatever the window: their half width is 4.75% to
4.86%, while the 150 fake effects spread as much as a half width of 5.21%
(1.96 times their standard deviation). For PM2.5 the same numbers are 5.51%
to 5.64% against 5.92% (it passes, just); for NO₂, 1.98% to 2.03% against
2.01%. Longer windows did not help, so what the bootstrap misses is not a
smog episode of up to 56 days but something slower.

**Where the slow part is: the data cannot tell** (`analysis/check_slow_error.py`,
2026-12-14; real data, *b* not looked at). Typical mean error of a winter,
real against what pieces of 56 days put back together show, and in how many
of 300 tries the pieces gave a number at least as large as the real one:

| Pollutant | Common to all stations | Each station's own |
| --- | --- | --- |
| PM10 | 2.3% against 1.9%; 25% of tries | 2.8% against 3.3%; 90% |
| PM2.5 | 2.7% against 2.3%; 30% | 3.4% against 3.7%; 72% |
| NO₂ | 1.1% against 0.8%; 17% | 2.5% against 2.5%; 42% |

The AI first guessed each station's own winter, then read the first two
columns as "common to the whole Po Valley". The student pointed out that
there are only four winters; the count of tries confirms it: a real number
like these happens by chance in 17% to 30% of tries, so neither reading is
supported. With four winters, these data cannot say what the slow part is.
The student's ideas for its cause (2026-12-14), to name in the limits:
fuel and heating prices, the renewal of cars and boilers, Saharan dust.
Already in the model: the straight-line trend over the years (`years`) and
the shorter legal heating period of winter 2022-23, the gas-saving decree
(`heating` in `table.py`). What the test with fake restrictions measured
(about 90% instead of 95% for PM10) does not depend on knowing the cause.
**Decided by the student on 2026-12-14** (options: state it only; add a
range widened by the test; one level per winter as a further check and a
second test; price columns): PM10 uses 56-day windows (the rule; 14 days since
2026-12-18), and next
to its main range the writeup gives one wider range, never in its place.
The range is widened around *b*, in log₁₀ units, by 1.96 times the spread
(standard deviation) of the 150 fake effects divided by the mean half width
of their ranges with 56-day windows: 1.077 for PM10 (`widening` in
`results.py`). It is only for PM10, the one pollutant that failed the test
(changed on 2026-12-19: for all three, and in place of the main range, see
above).
The factor is itself an estimate, from 150 fakes that are not independent.
No check with one level per winter and no price columns: with four winters
they could not tell the cause apart.
