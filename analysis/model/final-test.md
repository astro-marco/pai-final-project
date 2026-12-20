# The final test

What is computed on the locked test set, opened once. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## The final test (on the locked test set, opened once)

Piedmont's rule for switching the measures on changed on 2025-09-26 (see
["Weather variables"](data.md), checks), so in the test winter "measures on" means milder
smog than in training. The writeup says so next to the test's score.

**The test checks the predictions, not *b*** (decided by the student on
2026-12-19, before any fit; point B3 of the review). The writeup says it in
one sentence: "The test checks the predictions and the calibration, not the
effect of the restrictions." Only about 7% of the rows have a restriction, so
a *b* wrong by 3 points would change the mean score per row by only about
0.00015 (an approximation), and a model with a wrong *b* can pass the test.
Not chosen: also scoring the model with and without *b* on the locked test
set (one winter instead of four gives a range about twice as wide, the bias
from the forecasts stays, and Piedmont's rule changed that winter); nothing
more.

Decided by the student on 2026-12-09. For each of the three models:

1. **Score on new data.** The mean score per row on the locked test set
   (2025-26), next to the mean score per row on the training data. If they are
   close, the model works on a winter it has never seen.
2. **Comparison with a reference model** (the student's design): a simpler
   model with only the station baseline *a(s)*, the past days (the version
   that won the contest), daily temperature, daily rain (mm per day) and the
   restriction *P*. No calendar, no wind, no boundary layer, no humidity, no
   pressure. Both models are scored on the same test rows. The difference
   shows how much the less obvious weather variables and the calendar add.
   Rain may act two ways at once (it washes particles out, but more people
   drive when it rains); the model only sees the net effect.
3. **Calibration at the daily thresholds set by different bodies** (the
   student's "extended option 2"). For each threshold, the model gives each
   day a chance of going over it; days are grouped by that chance and
   compared with how often the threshold was really passed. The calibration
   number is the course's **average gap**. How it is computed (decided by
   the student on 2026-12-10):
   - the chance of going over a threshold *T* is 1 minus the Normal's chance
     of being below log₁₀ *T*, with the day's expected value and its *σ*;
   - all days of the test year are used, summer included, in 10 groups of
     predicted chance (0–10%, 10–20%, up to 90–100%);
   - in each group, the gap is the distance between the mean predicted
     chance and the share of days that really went over;
   - the average gap is the plain mean of the groups' gaps: every group
     counts the same, so the many days when the model is almost sure do not
     hide the others. A group with fewer than 100 rows joins its neighbour;
   - the writeup also gives, in one line, the same number for October to
     March and for April to September.

   The course's instructions for AI agents (`AGENTS.md`) name the average gap,
   but neither they nor the book define it. The student remembers the idea from
   the course under another name, the model's *confidence* in groups of 10
   percentage points (2026-12-20): the same groups as here. So we keep the
   definition above, and the PDF explains it in one line.

   **Whole numbers** (the student's choice, 2026-12-20, before opening the test):
   PM10 and PM2.5 are published rounded to whole numbers, so "over 15" means
   15.5 or more before rounding. The model's chance is computed from there: 0.5 is
   added to the four thresholds of PM10 and PM2.5, not to those of NO₂. On
   SIMULATED pollution from a perfect model the average gap goes from 0.024 and
   0.018 to 0.021 and 0.014 for PM10, from 0.020 and 0.025 to 0.015 and 0.011 for
   PM2.5 (mean of 6 trials). *b* does not change.

| Pollutant | Daily threshold | Set by |
| --- | --- | --- |
| PM10 | 50 µg/m³ | EU limit today (Directive 2008/50/EC, applied in Italy), also the level behind the regional traffic-light systems |
| PM10 | 45 µg/m³ | EU limit from 2030 (Directive 2024/2881) and WHO 2021 guideline |
| PM2.5 | 25 µg/m³ | EU limit from 2030 (no daily EU limit today) |
| PM2.5 | 15 µg/m³ | WHO 2021 guideline |
| NO₂ | 50 µg/m³ | EU limit from 2030 (no daily EU limit today) |
| NO₂ | 25 µg/m³ | WHO 2021 guideline |

Sources for the thresholds: EEA, "Benchmark analysis against the standards in
the revised directive (EU) 2024/2881",
https://www.eea.europa.eu/en/analysis/publications/air-quality-status-report-2025/benchmark-analysis-against-the-standards-in-the-revised-directive-eu-2024-2881
(checked on 2026-12-09).

### How the code does it (written on 2026-12-20, before opening the test)

`analysis/final_table.py` makes the table of 2025-26 and `analysis/final_test.py`
computes the scores and the calibration. The test is opened by `final_test.py
run`, once, when the student says so; the result is saved like the first run.

- **Nothing is learned from the test year.** The parameters, the instrument that
  counts for each station, the pairs of weather stations and their usual
  differences all come from the training years. An instrument that did not
  measure in training has no baseline, so it is left out.
- **Technical defaults of the AI:** a group of the calibration with fewer than
  100 rows joins the neighbour with fewer rows; the reference model has one
  baseline for each instrument, no winter baseline, two *σ*, and in the PM2.5 and
  NO₂ models also the past days of PM10; "over the threshold" means strictly over.
- **Checked without opening the test:** the same code rebuilt 2024-25, a training
  year, and gave exactly the rows and columns of the training table. On SIMULATED
  pollution (2024-25 in the place of the test year) all 15 rules passed: the score
  is that of the true model, the average gap is at most 0.02 when the year is as
  the model says and 0.05 to 0.06 when it is noisier, and other pollution in the
  test year does not move the predictions.
- **Pollution of January to June 2026 is not verified yet** (decided before any
  download, see ["Data cleaning rules"](data.md)), and those files of the EEA
  have holes: no PM2.5 for Emilia-Romagna's 24 stations, few days in many months
  for Piedmont's PM10.
- **The holes are filled from the two agencies** that send the EEA its data (the
  student's idea and choice, 2026-12-20, before opening the test; the AI had
  advised leaving them out). `analysis/agency_air.py` takes the values that Arpa
  Piemonte and Arpae publish, only on the days the EEA misses and only from
  instruments used in training, because the model has one baseline for each
  instrument. They add about 2,500 station-days of PM10, 5,100 of PM2.5 and
  1,000 of NO₂.
- **How an instrument is recognised:** its values and the EEA's are within
  1 µg/m³ on at least 95% of the days. Only training days and July and November
  2026, after the test year, were compared (`analysis/agency-sensors.csv`). For
  Arpae, 2,376 days of PM10 out of 2,376 and 92 of PM2.5 out of 92 are equal. The
  PM2.5 of its other stations cannot be compared, because the EEA does not have
  it: there the number of the station is the only link.
- **Two instruments of a station are never mixed inside a month:** the newer one
  counts (technical default of the AI; it changes nothing in 2024-25).
- **The audit of 2026-12-20 found a hole left open:** on ten days of 2026 (7 to 9
  and 24 February, 2 to 7 April) the EEA has no valid NO₂ for any station of
  Emilia-Romagna. They are now filled from Arpae too.
- **Hours moved by one** (found by the audit): in summer time the hours of the
  EEA's provisional files are one hour late, so from 29 March 2026 a day of NO₂
  is cut one hour too early. The effect on a daily mean is about 0.01 in log₁₀,
  against a *σ* of about 0.1, so nothing was changed; the instruments of NO₂ are
  compared on November only.
- **Baceno's PM10 is out from October 2025** (asked by the student, checked on
  2026-12-20): Arpa Piemonte ended that instrument on 10 July 2024 and registers
  another one, with the same name, from 4 July 2025. It started after training, so
  it has no baseline. This takes away 194 rows of PM10 and 202 of NO₂, none with a
  restriction. The dates of the other 69 sensors of particles used for Piedmont
  were checked too: no other one brings in an instrument that training did not see.
- **Instruments that started after training stay out** (the student's question,
  2026-12-20): they would add 295 station-days of PM10 to 28,529 (272 at Baceno),
  51 of PM2.5 to 17,249 and none of NO₂. Their baseline would have to be learned
  from the test year, or taken from another instrument of the station, and the
  two can differ by about 6% (["Data cleaning rules"](data.md)). *b* is not
  touched: in training every new instrument is already in the model (2,323 rows of
  PM10, 1,967 of PM2.5, none of NO₂), and one check leaves them out.
- **Still missing:** Corte Brugnatella from December 2025 (Arpae closed the
  station); NO₂ in July 2025 at Druento and Biella, and from July to early
  September at Settimo (no valid value at Arpa Piemonte either); single days. The
  stations of Emilia-Romagna have no row for 1 October 2025, because no bulletin
  covers it, as for the first days of other seasons in training.
- **How the test is opened** (changed after the audit): the program first checks,
  on the training years only, that the rows and the two *σ* are those of the first
  run; then it writes the date in `locked-test-set.json`; only then it reads the
  test year. If it breaks halfway, the opening has left a trace, and a second one
  needs a reason. Tried on copies with SIMULATED pollution.
- **How to read the average gap** (from the audit): the stations' errors go
  together on the same day, so also a perfect model can have a gap up to about
  0.04 for PM10, 0.03 for PM2.5 over 25 and NO₂ over 50, 0.02 for the other two.
- **The whole test was also run on the rows of 2025-26 with SIMULATED pollution**,
  each real value replaced as soon as it was read: nothing breaks, and the rows are
  24,652 for PM10, 13,591 for PM2.5 and 25,443 for NO₂.
