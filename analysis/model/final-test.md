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

   The course files and book do not define the average gap. If the lectures
   define it differently, we use the lectures' definition.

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
  download, see ["Data cleaning rules"](data.md)). In those files the EEA has no
  PM2.5 for Emilia-Romagna's 24 stations, and no PM10 for one of them.
- **Those stations come from Arpae itself** (the student's idea, 2026-12-20,
  before opening the test; the AI had advised leaving them out). Arpae's open data
  have all 24, on 97% of the days. It is the same measure: on PM10 in July and
  November 2026, outside training and test, 2,353 station-days out of 2,353 are
  equal to the EEA's. It is used only for the instruments without a single value in
  the EEA's files of 2026.
- **Days under what the instrument can see** (3 µg/m³): Arpae gives no number,
  the EEA gives 0, 1 or 2. On those days of Arpae's the value is 1.31 µg/m³ for
  PM2.5 and 1.25 for PM10, the typical value of such days in training (technical
  default of the AI). Leaving them out would take the cleanest days away.
- **Some stations still miss months in the EEA's files**, and stay out there.
  In Piedmont, PM10: Casale (from January 2026), Torino Lingotto (January to
  April), Asti Baussano and Vinchio (March to May), Baceno (from October 2025);
  PM2.5: Casale (from January), Lingotto (January to May); NO₂: Revello (from
  April). In Emilia-Romagna, Corte Brugnatella (PM10 and NO₂, from December 2025)
  and Parco Bertozzi (NO₂, from January).
  Arpa Piemonte's own service has most of the PM10 (checked on 2026-12-20 by
  counting days, no value read). They are left out (default of the AI, told to the
  student): at Casale those months come from another instrument, which has no
  baseline from training; at Lingotto the PM2.5 sensor could not be matched with
  certainty; the PM10 of the other four is about 2% of the test rows.
