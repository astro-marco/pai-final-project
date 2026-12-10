# The model

Chosen by the student on 2026-12-09 (option 1: a Normal on the logarithm,
with the restriction in the model). Written before any code and before
downloading any data.

## The question

On days with anti-smog restrictions, is the daily mean of PM10, PM2.5 and NO₂
lower than the weather, the calendar and the previous days' pollution
predict? By how much, as a percentage?

## The story

There are three separate models with the same story: one for PM10, one for
PM2.5 (added by the student on 2026-12-09: the finest particles, the most
harmful to health and the main product of burning wood) and one for NO₂. For
each monitoring station *s* and each day *t*:

1. Take the pollutant's daily mean and its base-10 logarithm: *y(s, t)*. This
   turns every effect into a percentage.
2. The expected value of *y(s, t)* is the sum of these parts:
   - the station's **baseline**, *a(s)*: how polluted it usually is;
   - the day's **weather**: each weather variable has its own weight *w*;
   - the **calendar** (months, weeks or seasons, heating season, Sunday or
     public holiday): each has its own weight *g*; which ones is decided by
     the contest below;
   - the **previous days' pollution** at the same station: each past day (or
     the mean of a past week) has its own weight *c*; how many is decided by
     the same contest. The PM2.5 and NO₂ models also get the previous days'
     **PM10** at the same station, in the same version, because PM10 is what
     switches restrictions on (decided by the student on 2026-12-09);
   - a **public transport strike** that day, with weight *h*, if a record of
     strikes exists;
   - a **trend across the years**: one weight for how much pollution changes
     in one year, in %, everything else equal (newer cars, boilers and
     industry; it cannot tell these causes apart). Decided by the student on
     2026-12-09;
   - an **extraordinary period**: a yes/no that is "yes" on days when
     national extraordinary measures changed how people move and work. In
     our data this is the COVID-19 state of emergency, which ended on
     31 March 2022. The student defined it as "extraordinary measures", not
     only COVID. It is an approximation: habits such as working from home
     faded out slowly after that date;
   - the **restriction**: *P(s, t)* is 1 if a restriction is active that day
     for the station's municipality, and 0 otherwise. Its weight is *b*.
3. The actual value is the expected value plus random noise that follows a
   Normal with mean 0 and standard deviation *σ*. There are two values of
   *σ*, one for October to March and one for April to September, because
   winter days may be harder to predict than summer days (decided by the
   student on 2026-12-10).

In one line:

y(s, t) ~ Normal( a(s) + Σ w·weather + Σ g·calendar + Σ c·past days + h·strike + k·years + e·extraordinary + b·P(s, t) ,  σ(half-year) )

## The parameters, in words

| Parameter | What it means |
| --- | --- |
| *a(s)*, one per station | The station's baseline |
| *w*, one per weather variable (8) | How much that variable raises or lowers pollution |
| *g*, one per calendar term (5 to 52, by contest) | How much that part of the calendar raises or lowers pollution |
| *c*, one per past day or past week (4 or 8, by contest; twice as many in the PM2.5 and NO₂ models, which also see past PM10) | How much of the previous days' pollution carries over to today |
| *h* (if strike data exists) | How much a public transport strike changes pollution |
| *k* | The trend: how much pollution changes in one year |
| *e* | How different the extraordinary period (COVID-19 state of emergency) was |
| *b* | **The effect of the restriction.** As a percentage: (10^b − 1) × 100 |
| *σ* (2: October to March, April to September) | How much days vary even when everything else is the same |

## How we find the parameters

We climb the score (log₁₀ likelihood) on the training days (2021-07-01 to
2025-06-30, see `locked-test-set.json`). For a Normal, the parameters that
raise the score the most are the same ones that make the squared errors
smallest, so they can also be found with a formula. Because there are two
values of *σ*, errors in the half-year with the larger *σ* count a little
less: we fit, measure the two *σ*, fit again with those, and repeat until
nothing changes. The contest and the reference model do the same.

## Comparison with the student's guess

- PM10: the student is 75% sure that the effect is between −15% and +15%.
- NO₂: the student is 65% sure that the effect is between 0% and −20%.
- PM2.5 (guess made on 2026-12-09, before seeing any data): the student is
  80% sure that the effect is between +5% and −15%.

Decided by the student on 2026-12-09, before seeing any data: all three
guesses refer to the **one-day effect**, (10^b − 1) × 100, that is, how much
lower pollution is on a single day with a restriction, everything else being
equal. The effect after many days in a row (smog episodes can last about
twenty days) may be shown in the writeup as an illustration, but it is not
what the guesses are checked against.

**How the guesses are judged** (decided by the student on 2026-12-10): for
each pollutant, the share of the bootstrap's *b* values that fall inside the
student's range, next to how sure the student was. Three guesses are too few
to say whether the student is calibrated in general.

## Weather data

Decided by the student on 2026-12-09: the main source is a weather
reanalysis (ERA5 from Copernicus, a reconstruction of past weather on a grid
of about 25 km, through Open-Meteo), taken at each station's location.
Open-Meteo's default mixes several weather models, so we ask for ERA5 alone
(found in the audit of 2026-12-09). As a check, for the
stations that also measure weather on site, we estimate *b* again with the
on-site weather. If the two estimates are close, the reanalysis is good
enough.

## Months

Decided by the student on 2026-12-09: all months of the year. Mild days also
happen in winter, and the model can only learn how temperature and the other
weather variables work if it sees their whole range. Restrictions only happen
in the cold season, so *b* is learned from those months; the summer days help
with the station baselines and the weather weights.

## Calendar and past days: chosen by one contest

Decided by the student on 2026-12-09. Pollution also depends on the calendar
(heating, traffic, sunlight, farming). Four candidate models add different
calendar parameters to the story above; all four include a yes/no for
"Sunday or public holiday" (the student's idea: less heavy traffic).

| Candidate | Calendar parameters | How many |
| --- | --- | --- |
| A | months + Sunday/holiday | 11 + 1 |
| B | months + heating season + Sunday/holiday | 11 + 1 + 1 |
| C | weeks of the year + Sunday/holiday | 51 + 1 |
| D | seasons + heating season + Sunday/holiday | 3 + 1 + 1 |

- **Heating season** (by climate zone, decided by the student on
  2026-12-09): yes during the legal heating period of the climate zone of
  the station's municipality (DPR 74/2013, article 4), no otherwise. Zone E,
  most of the Po Valley, is usually 15 October to 15 April; zone D is
  shorter; in 2022-23 the energy-crisis decree (DM 383/2022) shortened the
  periods. The exact dates of each zone and year are checked on the official
  texts before use. Zone F (mountains) has no legal period: there the yes/no
  is always yes, so it adds nothing and temperature does the work. It splits
  October and April at the right day.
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
The locked test set (2025-26) is not used for this. We keep the contest to
these eight, because with many candidates one can win by luck.

## What counts as an active restriction

Decided by the student on 2026-12-09.

- *P(s, t)* is 1 when the regional environment agency (ARPA) has declared any
  restriction level (first or second level, for example orange or red) for
  the station's municipality on that day, and 0 otherwise. In Veneto the
  actual bans are chosen by each municipality, so an active level does not
  always mean the same ban everywhere; the writeup will say so.
- **Main answer:** one weight *b* for all regions and all levels.
- **Extra, if the data allows:** the same model with one weight per region
  (*b* for Piedmont, *b* for Emilia-Romagna, and so on), to see whether some
  regions' rules work better than others.

### Where only some bans apply

Decided by the student on 2026-12-09. When a restriction level is active,
some bans cover a whole province or zone (heating, wood stoves, manure) while
traffic bans cover only some municipalities (for example over 30,000 people
in Lombardy; Piedmont's record has a "traffic limits" column per
municipality).

- **Main answer:** one *P*, equal to 1 when *at least one* ban is active in
  the station's municipality. *b* is then the average effect of whatever
  switches on there. The student's guesses refer to this *b*.
- **Extra:** two separate yes/no terms, one for "heating, wood and manure
  bans" and one for "traffic ban", each with its own weight. In towns with
  both, the total effect is the sum of the two. The "traffic ban" term is 1
  only on days when the region's rules really stop some vehicles in that
  town, for at least part of the day; if a level is active but vehicles may
  circulate that day (for example on a Sunday, if the rules say so), it is 0
  (decided by the student on 2026-12-10).
- **Rule, fixed before looking at any pollution value:** the extra is done
  only if the "heating bans without traffic ban" case is common enough: at
  least 10 different stations and at least 10% of the station-days with an
  active level, counted on the training seasons only. This is counted from the record of restrictions and the
  stations' locations only. If the rule is not met, the extra is skipped and
  the writeup says why.

### Which municipality each station is in

Decided by the student on 2026-12-09, simplest way first:

1. Use the municipality name already written in the station data (EEA or
   regional agency), if it is there.
2. Check each name against the official ISTAT list of municipalities, and
   check a sample of stations by their coordinates against the ISTAT
   municipal boundaries.
3. Only if names are missing or the checks find mistakes, link every
   station by its coordinates and the boundaries.

### Is the restriction already in the pollution data?

The student asked on 2026-12-09 to check, for Pordenone and for every other
data source, whether the rows of pollution data already say if a restriction
was active that day. This is checked from the column names and the
documentation only, before any pollution value is looked at. If a source has
such a column, it may replace or confirm the separate record of
restrictions.

## Weather variables

Decided by the student on 2026-12-09 (option 2), one daily value each, from
ERA5 at each station's location:

| Variable | Daily value | Why it matters |
| --- | --- | --- |
| Temperature | mean | Cold means more heating and stiller air |
| Wind speed | mean | Wind spreads pollution out |
| Rain | total | Rain washes particles out of the air |
| Boundary layer height | mean | How much room the air has to dilute pollution |
| Relative humidity | mean | Helps form "secondary" particles and fog |
| Air pressure | mean | High pressure means a still, stagnant air mass |
| Wind from the east (east–west part of the wind) | mean | Cold air and winds from the east often clean the plain (the student's idea) |
| Wind from the north (north–south part of the wind) | mean | Same idea, for winds from the north and the Alps |

Wind direction is added as two numbers, "how much wind blows from the east"
and "how much from the north", because an average of compass angles does not
work (the average of 350° and 10° is not 180°). Open-Meteo gives hourly wind
speed and direction, so we compute the two parts for each hour and then take
the daily mean.

Some of these move together (high pressure often comes with a low boundary
layer), so the model can't cleanly split the credit between them. This does
not spoil *b*, but the writeup should not read meaning into each weather
weight on its own.

Still to check when downloading (several found in the audit of
2026-12-09):

- **first of all, how many days with a restriction there are**, per region
  and season, and in how many separate episodes, from the restriction
  records alone (training seasons only, no pollution values). If they are
  few, the range for *b* will be wide, and "the data cannot tell" is a
  possible answer;
- whether a region changed its activation rules during the period;
- whether Open-Meteo provides the past boundary layer height; if not, it
  comes straight from Copernicus (free account, to be created by the
  student);
- whether air pressure is the sea-level or the surface value (the same one
  is used everywhere);
- which time zone each source uses for its hours (the EEA, Open-Meteo,
  the regional records), so that "a day" means the same in all of them;
- whether the verified EEA data (E1a) for Italy up to mid-2025 is already
  published;
- how often Emilia-Romagna's bulletins came out, and how much manual work it
  is to turn them, province by province, into a day-by-day record;
- the licenses still marked "To check" in `SOURCES.md`;
- that every municipality has a climate zone, including towns created by
  mergers after 1993 (municipalities are taken from ISTAT's list at one
  fixed date).

## Area

Decided by the student on 2026-12-09: the four regions of the 2017 Po Valley
agreement (Piedmont, Lombardy, Veneto, Emilia-Romagna), plus the province of
Pordenone in Friuli Venezia Giulia, where 14 municipalities share the
"RespiriAmo" emergency measures (heating limits, wood-stove and open-fire
bans) that switch on when Arpa FVG forecasts several days over the limit.
Pordenone is included only if we can get a day-by-day record of when those
measures were active. The town had a public archive of activation and
revocation notices, but on 2026-12-09 its pages asked for a login. Pordenone's
seasonal traffic limits run on fixed dates every year, so they are not part
of *P*: the calendar parameters and the station baseline absorb them. The Adige
valley is left out: it is not part of the Po basin and has no regional
traffic-light system.

The four regions are the goal. A region (or province) enters the analysis
only if we find a day-by-day record of its restrictions; any area left out is
named in the writeup, with the reason. So far (search of 2026-12-09):
Piedmont has a full record per municipality from 1 March 2021 (Arpa Piemonte
CSV; the earlier semaforo had different rules and no record was found);
Emilia-Romagna has an official archive of PDF bulletins per province from
the 2020-21 season; Veneto shows alert levels per area only for the current
season; Lombardy publishes its rules but no record of activations. No
pollution dataset was found that marks restriction days. Monitoring stations in
zones that the restriction system does not cover (for example mountain zones
in Piedmont) are left out, as decided.

### Area used (decided by the student on 2026-12-09, after the search)

- **Main answer: Piedmont and Emilia-Romagna**, the two regions with an
  official day-by-day record. Lombardy, Veneto and Pordenone are named in the
  writeup as left out, with the reason. Data start on 1 July 2021 (the
  student's "earlier start" option was dropped: no earlier record follows the
  current rules, and 2020-21 is a COVID winter).
- **Extra: Lombardy with a rebuilt record.** Lombardy publishes its rules
  (checks on Monday and Thursday, level 1 and level 2 after a number of
  days over 50 µg/m³ of PM10, per province), so its levels can be rebuilt
  by applying those rules to the measured PM10, with the version of the
  rules in force in each season (sources disagree between 4/10 and 2/7 days,
  so the official resolutions must be found first). The association
  Cittadini per l'aria did something similar for 2018-2024, without
  publishing data. The rebuilt record is a fixed rule applied to the data,
  not a probability model, and it does not predict the future: it repeats
  a past decision. Test (decided by the student on 2026-12-09): the same
  method is applied to Piedmont and to Emilia-Romagna, where the true record
  is known, and the writeup reports, next to the Lombardy *b*, how many true
  restriction days it finds, how many it adds that were not there (false
  positives) and how many it misses (false negatives). Accuracy alone is not
  used, because most days have no restriction. There is no pass mark: the
  extra is always run and the reader judges. Caveats:
  since 2021 Piedmont decides on forecasts, so the test is harder there than
  in Lombardy; and a rebuilt *P* is only an estimate of the true one, so
  this *b* is reported apart from the main answer.

## Data cleaning rules

Decided by the student on 2026-12-09, before downloading any data. The same
rules apply to training data and to the locked test set.

- One row is one station on one day. A row is "missing" when that station has
  no valid daily value that day; other stations are not affected.
- **What "a day" is:** the same day the EEA uses for its daily values,
  because those values cannot be cut again. Hourly data (NO₂, weather) are
  cut to match. The time zone is read from the EEA's documentation when
  downloading. (Technical default set by the AI on 2026-12-10.)
- Values flagged as not valid by the EEA are dropped.
- Negative values are dropped.
- Values below 1 µg/m³, including 0, are set to 1 µg/m³, because the
  logarithm of 0 does not exist and instruments cannot measure well below
  about 1–2 µg/m³ (decided by the student on 2026-12-09). **Check, fixed
  now:** the final model is fitted a second time with 0.37 µg/m³ instead.
  That is *L*/e for a detection limit *L* = 1: if the true value is equally
  likely anywhere between 0 and *L*, the mean of its logarithm is log₁₀(*L*/e).
  Both values of *b* are reported, whatever they are; the main answer uses 1.
  We also report how many rows the floor touched.
- A daily mean made from hourly values (as for NO₂) counts only if at least
  18 of the 24 hours are present (the European 75% rule).
- If a station has several sampling points for the same pollutant, we keep
  the one with the most valid days in the training seasons, so that one row
  is still one station on one day (added after the audit of 2026-12-09).
- A station with no valid days in the training seasons has no baseline
  *a(s)*, so it is left out of the test too.
- **Mobile stations are kept** (decided by the student on 2026-12-10).
  Regional agencies move some laboratories around, usually for 8 weeks a
  year in one place. Each position counts as a separate station with its own
  baseline *a(s)*, checked from the coordinates, even if the station code
  stays the same. They are a small share of the rows, and a poorly known
  baseline mostly cancels out of *b*, which compares days with and without
  a restriction at the same station.
- A season runs from 1 July to 30 June. The first rows of the period use
  the 14 days before its start only as past days (the student asked on
  2026-12-09 to keep the first two weeks of July 2021); those earlier days
  are never rows themselves. In the same way, test rows in July 2025 use June
  2025 values as past days: that is fine, because they are known inputs, not
  the values being predicted.

The 2026 part of the locked test set is unverified data, so it may still hold
a few wrong values. If the model does well on it, its real performance is
probably a little better than the test shows.

## Public transport strikes

Decided by the student on 2026-12-09 (the student's idea). On strike days more
people drive, so traffic and NO₂ may go up.

- **Plan:** a yes/no "public transport strike in the station's municipality",
  if we find an orderly record of strikes. Strikes are called per transport
  company (or nationally), and there are far fewer companies than
  municipalities, so the record should be manageable.
- **Fallback:** if no such record exists, strikes stay out of the model. This
  does not bias *b*, because strike days are not linked to restriction days.
- **Idea for later:** a small separate question, "how much does NO₂ rise in
  Milan on strike days?"

## Past days: the two versions in the contest

Decided by the student on 2026-12-09. Restrictions switch on after several
polluted days, so the model sees more than yesterday. Two versions take part
in the contest above, each paired with all four calendar candidates:

| Version | Past pollution in the model | How many weights |
| --- | --- | --- |
| Four days | each of the last 4 days, one by one | 4 |
| Seven days + week before (the student's idea) | each of the last 7 days, one by one, plus the mean of the 7 days before those | 8 |

Rule, the same for all 8 combinations, so that their scores are compared on
exactly the same rows: a row is used only if its station has all of the last
7 days, and at least 4 of the 7 days before those.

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
   averaged over stations, falls below 0.1. The window length is *N*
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
3. Repeat this many times (about 1,000). The spread of the *b* values tells
   us how sure we are. For example, the middle 80% of them gives a range that
   we are about 80% sure contains the true effect.

These ranges are what the student's guesses are compared with. Days at the
very start and end of the period fall into fewer windows, so they are picked
a little less often; with four years of data this matters very little.

## The final test (on the locked test set, opened once)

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

## Questions from the review of 2026-12-09 (all decided)

1. ~~How sure we are of *b*~~: decided, see above.
2. ~~What we compute on the locked test set~~: decided, see above.
3. ~~What *P* means in small towns~~: decided, see "Where only some bans
   apply" above.
4. ~~Which past-days version the first round uses~~: decided, the two
   rounds became one contest of 8 combinations (see above).
5. ~~Which holidays count~~: decided, see "Holidays" above.
6. ~~Linking stations to municipalities~~: decided, see "Which
   municipality each station is in" above.
7. ~~Heating season by climate zone~~: decided, see "Heating season" above.

## What goes in the writeup (two pages)

Decided by the student on 2026-12-10. The main answer is computed first; any
extra that is not done in time is named as not done.

- **Text:** the question and the guesses, the data, the model, the final
  test, the limits, the sources.
- **Figure 1:** the effect of restrictions on the three pollutants, with
  the ranges.
- **Figure 2:** calibration for PM10 above 50 µg/m³.
- **One line each:** calibration at the other five thresholds; Lombardy
  with a rebuilt record; the two separate terms (heating bans, traffic
  ban); one *b* per region; the check with on-site weather; the check with
  the 0.37 µg/m³ floor; the ranges with 7-, 14- and 28-day windows.
- **On GitHub, linked from the PDF:** all the details and full numbers.

## Limits to state in the writeup (found in the audit of 2026-12-09)

- **Restrictions follow forecasts.** Restrictions switch on when pollution is
  *expected* to stay high, using forecasts and the zone's reference
  stations, not only this station's past days. The model cannot see that
  expectation, so *b* may come out closer to zero than the true effect.
- **Neighbours.** A town without restrictions may breathe cleaner air thanks
  to its neighbours' restrictions, which also pushes *b* towards zero.
- **The contest is not repeated inside the bootstrap**, so the ranges for
  *b* are slightly too narrow.
- **Scores** are compared only within one pollutant and on the same rows.

## Questions from the audit of 2026-12-09 (all decided)

1. ~~Past PM10 in the PM2.5 and NO₂ models~~: decided, yes (see the
   story).
2. ~~Values of zero or below the detection limit~~: decided, see "Data
   cleaning rules".
3. ~~A trend across the years~~: decided, see the story.
4. ~~Length of the bootstrap windows~~: decided, see "How sure we are of
   *b*".
5. ~~One σ for all months, or one per season~~: decided, two (see the
   story).
6. ~~Calibration~~: decided, see "The final test".
7. ~~How the guesses are judged~~: decided, see "Comparison with the
   student's guess".
8. ~~Days when only part of a ban applies~~: decided, see "Where only some
   bans apply".
9. ~~Which time zone defines "a day"~~: set, see "Data cleaning rules".
10. ~~What fits in two pages~~: decided, see "What goes in the writeup".
11. ~~Meteorological seasons~~: confirmed by the student on 2026-12-10.

Ideas for later, not decided:

- Whether the effect of a restriction changes with how many days it has been
  active (for example one weight for its first days and one for later days).
- Comparing traffic, background and industrial stations (the EEA labels each
  station's type): a traffic ban should show more at traffic stations.
