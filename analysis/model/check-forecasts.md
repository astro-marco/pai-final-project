# Check: the forecasts of Copernicus

Does *b* change if the model also sees a forecast with emissions and chemistry? Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Check with the forecasts of Copernicus

Decided by the student on 2026-12-19. **When:** the first run on the real data
was already saved, but nobody had opened it, so this check was not chosen
because of its result. The rules below were written before downloading the
forecasts. The details are technical defaults of the AI, unless they say
otherwise.

**What it asks.** *b* is the effect of the restrictions only if the forecast
that switched them on knew no more than our model. We do not have Arpa's
forecasts. We can have another one, which contains what our model does not see:
the emissions and the chemistry of the air. If our model also sees that
forecast, does *b* change?

**The forecasts.** The global forecasts of Copernicus (CAMS) of PM10, PM2.5 and
NO₂ near the ground, on a grid of 0.4° (about 40 km):

- for each day, the forecast made **the day before** at 00:00 GMT, so it cannot
  know that day's pollution. It is as recent as the one that decided the
  restriction, or more;
- the mean of its 8 values from 00:00 to 21:00 GMT of that day (one every 3
  hours), in the cell of the grid nearest to the station, as a base-10
  logarithm;
- **each model gets the forecast of its own pollutant, and the PM2.5 and NO₂
  models also that of PM10**, because PM10 is what switches the restrictions on:
  the same plan as the past days (the student's choice, before downloading; the
  AI had proposed the forecast of PM10 only, in all three models);
- NO₂ is given as a share of the air and not in µg/m³. The difference between
  the two depends on temperature and pressure, which are already in the model;
- the system was changed on 2021-10-12, 2023-06-27 and 2024-11-12, and each
  version may read a little higher or lower. So each version's own level is
  taken away first: each forecast is predicted from the weather, the calendar,
  the baselines and one yes/no for each version, and the weights of these last
  ones are subtracted. This reads neither the day's pollution nor the
  restrictions.

Only the training days are downloaded: forecasts made from 2021-06-30 to
2025-06-29, for the days from 2021-07-01 to 2025-06-30. The final test does not
need them, because only the main model is tested there; the program refuses a
file with days of the locked test set.

**First, two questions that do not look at *b*.** The forecasts can move *b*
only if the answer to both is yes:

1. *Do they help to predict pollution?* Yes if the main model with its forecasts
   has a higher mean score per row on 2024-25 than without them (fitted on the
   three seasons before, as in the contest).
2. *Are they higher on days with restrictions than our model's other columns
   would say?* Yes if, when a forecast is predicted with the main model's
   columns, the weight of *P* is above zero with its whole 95% range (same
   bootstrap). With two forecasts, one is enough.

**Then the check.** The main model is fitted again with its forecasts as one or
two more columns: same rows, same copies of the bootstrap, same windows. The two *b* are
compared with the student's rules for the squares of the weather: a margin of 1
percentage point and the same four verdicts. The result goes in a file of its
own, not printed, like the first run.

**What the writeup says**, whatever comes out:

| The two questions | Verdict | What it says |
| --- | --- | --- |
| both yes | close (also if detectably different) | a forecast with emissions and chemistry moves *b* by less than 1 point: the condition is more credible, but not proven |
| both yes | different | the main model misses something that a forecast knows: *b* is given with and without it, and "effect" is used with more caution |
| both yes | cannot tell | the data cannot say, with the smallest margin that would have given "close" |
| at least one no | any | we could not show that these forecasts add something that moves *b*, so the check says little about Arpa's forecasts; the difference between the two *b* is given with its window |

With the verdict "different" the writeup adds that the second number is not a
corrected answer: the forecast can remove only part of the problem (audit of
2026-12-20, tried on SIMULATED pollution).

**Not the answer:** the main model stays the only one that gives the answer and
the only one tested on the locked test set, and the first run stays the one that
counts.

**What it cannot say.** These are not Arpa's forecasts: they have larger cells
(the 90 stations fall in 34 of them, up to 9 in one), no measurements from
ground stations and no expert's judgement. "Close" does not prove that Arpa's
forecasts knew nothing more. A forecast also makes mistakes, so it can take away
only a part of what our model does not see, never all of it.

(The last row was changed on 2026-12-20, after the test below and before any
real result: it said "these forecasts add nothing that could move *b*", which is
too strong, because in the test a "no" also came out with differences of 2 to 4
points.)

**Test on SIMULATED pollution and forecasts** (`analysis/test_forecasts.py`, run
on 2026-12-19 and 2026-12-20, true *b* −5%, 10 data sets of each kind for each
pollutant). Not all its rules passed:

- *Nothing hidden from our model:* "close" 30 times out of 30, as it should be.
- *Something hidden, that the forecasts see:* the main model's *b* is 6 to 7
  points off on average, and with the forecasts it is at most 0.5 points off. The
  verdict is "different", with yes to both questions, 10 times out of 10 for
  PM10, but 8 out of 10 for PM2.5 and for NO₂, where the rule asked for 9: failed.
- In those 4 data sets the difference was small by chance (2.2 to 3.6 points),
  and the answer was "cannot tell", never "close". So the program is right, but
  **the check can miss differences below about 4 points**, and "cannot tell" does
  not mean that nothing is hidden. The rules of the test were not changed to make
  it pass.
