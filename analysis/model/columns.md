# The columns of the main model

The choices behind the baselines, the calendar, the past days and the school closures, and the contest that made them. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Winter baseline and same-day comparison

**The main model has a winter baseline** (decided by the student on
2026-12-13, before seeing *b*). This came out of a test with **fake
restrictions**: the real pattern of restrictions moved to other days of the
cold seasons, on days without a real one, 150 times (scores and fake effects
only). A good method should find about 0% there. With one baseline for the
whole year it found +2.4% for PM10, +1.9% for PM2.5 and +0.2% for NO₂: the
stations with restrictions have dirtier winters than one baseline expects,
so a real fall would look about 2 points smaller than it is.

Three models were compared (names chosen with the student, used from now on):

| Name | What it has | Fake effect PM10 / PM2.5 / NO₂ | Predicts new days? |
| --- | --- | --- | --- |
| **One baseline** | one baseline for each instrument, the same all year (the model of the first contest) | +2.4% / +1.9% / +0.2% | yes |
| **Winter baseline** | a second baseline for each instrument, for October to March | +0.2% / +0.2% / +0.1% | yes |
| **Same day** | the winter baseline, plus one parameter for each day shared by all stations | +0.0% / −0.1% / −0.1% (narrowest range) | **no** |

On SIMULATED pollution with a true *b* of −5% and dirtier winters where
restrictions are more frequent, they found −2.7%, −4.9% and −5.1% (mean of
20 data sets); the same-day model's 95% range contained the true *b* 93
times out of 100 (`test_main_model.py same-day`).

**The winter baseline is the main model: it gives *b* and it is the one
tested on the locked test set.** On 2026-12-12 the student had first chosen
the same-day model for *b*. The AI had not said that it cannot predict new
days: each day's parameter is learned from all stations' pollution that day,
so for a day not yet seen it would need the answer. The student noticed,
and chose on 2026-12-13 one model for everything, so that the model that
passes the test is the one that gives the answer.

**The same-day model is a check in the writeup.** On each day it compares
stations with a restriction and stations without one (a **control group**,
as in the studies on similar policies), so everything that is the same for
the whole plain that day cancels out: weather the model does not see, dust
from the Sahara, the season. If its *b* is close to the main one (less than 1
percentage point away, see ["When a check is close"](writeup.md)), these did
not move the answer. **The forecasts do not cancel out** (corrected on
2026-12-19, point A1 of the review; before, the AI had written that they
did): see ["When *b* is an effect"](meaning-of-b.md). How it is computed: from every column
and from *y* we take away that day's mean over all stations, which gives
exactly the same *b* as one column for each of the 1,461 days (checked on
simulated data); columns that are the same for all stations on a day drop
out. Its *N* comes only from the errors at each station.

The contest was run again with the winter baseline (2026-12-13, scores
only): the winner is the same for all three pollutants, calendar D with seven
days and the week before. Run again on 2026-12-18 with the school closures
and 1 January (scores only): the same winner for all three, and weather C
still beats weather A (see "School closures and New Year's Day").

## Calendar and past days: chosen by one contest

Decided by the student on 2026-12-09. Pollution also depends on the calendar
(heating, traffic, sunlight, farming). Four candidate models add different
calendar parameters to the story in [MODEL.md](../MODEL.md); all four include a yes/no for
"Sunday or public holiday" (the student's idea: less heavy traffic) and a
separate yes/no for Saturday, unless that Saturday is a public holiday
(decided by the student on 2026-12-11, instead of one yes/no for the whole
weekend: Saturday's traffic may be in between).

| Candidate | Calendar parameters | How many |
| --- | --- | --- |
| A | months + Sunday/holiday + Saturday | 11 + 1 + 1 |
| B | months + heating season + Sunday/holiday + Saturday | 11 + 1 + 1 + 1 |
| C | weeks of the year + Sunday/holiday + Saturday | 51 + 1 + 1 |
| D | seasons + heating season + Sunday/holiday + Saturday | 3 + 1 + 1 + 1 |

- **Heating season** (by climate zone, decided by the student on
  2026-12-09): yes during the legal heating period of the climate zone of
  the station's municipality (DPR 74/2013, article 4), no otherwise. Zone E,
  most of the Po Valley, is usually 15 October to 15 April; zone D is
  shorter; in 2022-23 the energy-crisis decree (DM 383/2022) shortened the
  periods. The exact dates of each zone and year are checked on the official
  texts before use. Zone F (mountains) has no legal period: there the yes/no
  is always yes, so it adds nothing and temperature does the work. It splits
  October and April at the right day. **Checked on 2026-12-11:** zone D 1
  November to 15 April, zone E 15 October to 15 April, zone F no limit (DPR
  74/2013, article 4, on Normattiva); in 2022-23 zone E 22 October to 7 April
  and zone D from 8 November (DM 383/2022, read in articles about it, not in
  the decree; the zone D end date, 7 April, is not confirmed and concerns
  Forlì only). Of the 73 municipalities with a station, 65 are in zone E,
  Forlì is in D, and Ceresole Reale, Oulx, Susa, Cuneo, Villa Minozzo,
  Trivero (now Valdilana) and Baceno are in F. The list is in
  `analysis/towns.csv`; all 73 zones match the table of the law, in force on
  2026-12-11 (DPR 412/1993, annex A, on Normattiva).
- **Mayors' ordinances** that extend or bring forward heating (DPR 74/2013,
  article 5) are not in the model. A search on 2026-12-09 found no central
  record: each municipality publishes its own, often only for a few weeks.
  The law gives no temperature threshold for them, so their days cannot be
  worked out from the weather either. This is an approximation, stated in
  the writeup. It touches only a few mild days at the edges of the season,
  and the daily temperature in the model already captures the extra
  heating on cold days.
- **Holidays** (decided by the student on 2026-12-09): the national public
  holidays, plus the patron saint's day of every municipality that has at
  least one station, counted only for the stations in that municipality. So
  the "Sunday or holiday" yes/no can differ between stations on the same
  day, while its weight *g* is shared. There is no single official list, so
  each date is taken from the municipality's official website, or else from
  its Italian Wikipedia page, and the file of dates records the source of
  each one. Dates that move every year (for example Asti, first Tuesday of
  May) are worked out year by year.
- **One month, week or season is the reference** and has no weight of its
  own (found in the audit of 2026-12-09): every station already has its own
  baseline *a(s)*, so a weight for all twelve months would say the same thing
  twice. The other weights say how much higher or lower each month is than
  the reference one.
- **Weeks of the year**: week 1 is 1 to 7 January, week 2 is 8 to 14
  January, and so on; the last one or two days of the year join week 52.
- **Seasons**: meteorological seasons (winter = December to February, spring
  = March to May, summer = June to August, autumn = September to November).

**The contest.** Calendar and past days overlap (yesterday's pollution
already says "it is winter"), so the best calendar may depend on which
past-days version is in the model. Decided by the student on 2026-12-09: no
order between the two; every calendar candidate is tried with every
past-days version (below), which makes **8 combinations** (4 × 2). Each is
fitted on the seasons 2021-22 to 2023-24 and scored on the 2024-25 season,
which none of them has seen, all on exactly the same rows. The combination
with the highest score wins and is fitted again on all four training seasons.
The locked test set (2025-26) is not used for this. **One winner for each
pollutant** (decided by the student on 2026-12-11): the three models may end
up with different calendars and past days. The contest shows only the scores,
never *b*. We keep the contest to
these eight, because with many candidates one can win by luck.

## Past days: the two versions in the contest

Decided by the student on 2026-12-09. Smog carries over from one day to the
next, and restrictions switch on when PM10 is *forecast* over the limit for
three days, a forecast that in Emilia-Romagna also uses the pollution measured
in the 14 days before (see ["When *b* is an effect"](meaning-of-b.md)). So the model sees more
than yesterday. (Corrected on 2026-12-19: this said that restrictions switch
on "after several polluted days".) Two versions take part in the contest
above, each paired with all four calendar candidates:

| Version | Past pollution in the model | How many weights |
| --- | --- | --- |
| Four days | each of the last 4 days, one by one | 4 |
| Seven days + week before (the student's idea) | each of the last 7 days, one by one, plus the mean of the 7 days before those | 8 |

Rule, the same for all 8 combinations, so that their scores are compared on
exactly the same rows: a row is used only if its station has all of the last
7 days, and at least 4 of the 7 days before those. In the PM2.5 and NO₂
models the same rule holds for past PM10 (technical default set by the AI on
2026-12-11).

## School closures and New Year's Day

Decided by the student on 2026-12-18, before any fit, after point C1 of the
review of that day (`analysis/REVIEW-2026-12-18.md`). Four yes/no, each with
its own weight *g*, are in all 8 combinations of the contest, next to the
holidays (`OTHERS` in `analysis/main_model.py`, built in `analysis/table.py`):

| Yes/no | "Yes" on | Why |
| --- | --- | --- |
| Christmas break | every day of the school Christmas break of the station's region (Sundays and holidays too: there the "Sunday or holiday" weight adds on top) | Schools closed, many offices and factories too; restrictions are twice as frequent in those weeks |
| Summer break | every day outside the lessons of a school year | In early September schools are still closed and restrictions cannot start, but the calendar puts those days in autumn with October and November |
| Other school closures | the bridges, Carnival, the Easter break and 2 November of the station's region | Restrictions almost never fall on them |
| 1 January | every 1 January | The fireworks of the night before; restrictions were in force on 1 January in 2023, 2024 and 2025 |

The dates come from the official school calendars, from 2021-22 to 2025-26
(so the locked test set gets the same columns), in
`analysis/school-holidays.csv` with the source of each row: for Piedmont the
yearly resolutions of the regional government; for Emilia-Romagna its
permanent calendar (resolution 353/2012, read in its official text) and the
Region's yearly news; and the ministry's summaries. The options were (e)
these four; (f) three, with the summer break among the other closures; (d)
only the Christmas break and the other closures. Before that: (a) only the
Christmas break, (b) fixed dates 24 December to 6 January, (c) one yes/no for
all closures, which would give the Christmas weeks and a bridge the same
effect. The student also chose to leave the extraordinary closures among the
limits (below).

**Why, in numbers.** Counted on the training dates only, reading no
pollution value, at the stations that had restrictions. *delta* is how much
a yes/no lines up with *P* once calendar D and the baselines are taken out
(the weight of *P* when the yes/no is predicted from *P* and the calendar).
Leaving a yes/no out would move *b* by about its true effect times *delta*:

| Yes/no | *delta* (the three pollutants) | Left out, *b* would move by about |
| --- | --- | --- |
| Christmas break | +0.033 to +0.035 | −0.35 points for each 10% that it lowers pollution |
| Summer break | −0.011 to −0.013, almost all from its September days | +0.12 points for each 10% |
| Other school closures | −0.015 to −0.016 | +0.15 points for each 10% |
| 1 January | +0.0014 to +0.0023 | +0.07 to +0.12 points if the fireworks raise pollution by 50% |

**Overlap with the rest of the calendar.** How much of each yes/no the other
columns already say (R², where 1 would be the same thing): with calendar C
(weeks) the Christmas and summer breaks are almost the same as some weeks
(0.92 and 0.95), so their weights are learned from few days; with calendar D
0.22 and 0.81. No column is the same as the others. Restrictions fall only
from October to March, so the summer break touches *b* only through
September.

**Scores** (2026-12-18, scores only, never *b*). The contests were run again
with the four yes/no: the same winners (calendar D with seven days and the
week before, weather C) for all three pollutants. The winner's mean score
per row on 2024-25, against the same model without the four:

| | All four | Only the Christmas break | Only the summer break | Only the other closures | Only 1 January |
| --- | --- | --- | --- | --- | --- |
| PM10 | −0.00234 | −0.00233 | +0.00006 | −0.00016 | −0.00020 |
| PM2.5 | −0.00170 | −0.00159 | −0.00010 | −0.00001 | −0.00024 |
| NO₂ | +0.00002 | −0.00013 | +0.00016 | −0.00000 | −0.00003 |

So the four yes/no do not predict 2024-25 better: for the dusts the score
is lower, almost all because of the Christmas break, whose weight is learned
from only three Christmases (2021-22 to 2023-24). They were chosen to keep
*b* from taking the credit or the blame of those days, not to predict better,
and a score cannot tell whether *b* took it. Told this, the student chose on
2026-12-18 to keep the Christmas break in all three models (not chosen:
dropping it from the PM10 and PM2.5 models only; letting the score decide
each yes/no).

**Not in the model** (limits, in the writeup):

- **Each school may adapt its own calendar**, for example closing on a
  bridge, and in Piedmont also starting lessons a few days earlier, not
  before 2 September (Emilia-Romagna, resolution 353/2012, point 5;
  Piedmont, the yearly resolutions, read in those of 2021 and 2025): those
  days are not known school by school.
- **Extraordinary closures** for bad weather or disasters: there is no
  central record (each mayor orders them), and no archive of Piedmont's
  alerts was found. Their rain is in the model, and restrictions were never
  in force on the rainiest 1% of winter rows (0 of 468), on 3.8% of the next
  9% and on 16.5% of the others, and on no row of the one red alert found
  (Emilia-Romagna, 14-15 March 2025). What the model misses is the extra
  change in traffic on those few days.
- **The fireworks peak** also enters the past days of the following days,
  and the model treats it like any other polluted day.
- **The Christmas break** takes everything that is different in those
  weeks, not only the schools: holidays from work, shopping, travel, heating
  at home.
