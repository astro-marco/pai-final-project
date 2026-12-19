# The model

Chosen by the student on 2026-12-09 (option 1: a Normal on the logarithm,
with the restriction in the model). The first version was written before any
code and before downloading any data; what was added later says when. Every
choice was made before looking at how pollution and restrictions are related.

## The question

**The student's question** (2026-12-08): do the anti-smog restrictions work,
and by how much do they lower pollution, once the weather is taken into
account?

**What the model measures.** On days with anti-smog restrictions, is the daily
mean of PM10, PM2.5 and NO₂ lower than the weather, the calendar and the
previous days' pollution predict? By how much, as a percentage? This
difference is *b*.

**How the two are linked.** *b* answers the student's question only on one
condition: that the forecast that switched the restrictions on knew no more
about the coming pollution than our model does (see "When *b* is an effect").
Without it, *b* is still a true description of those days, but not the effect
of the restrictions. The student's guesses are about *b*.

Corrected on 2026-12-19: the student noticed that this section gave only the
second question, as if it were theirs. The first run on the real data was
already saved, but nobody had opened it.

## The story

There are three separate models with the same story: one for PM10, one for
PM2.5 (added by the student on 2026-12-09: the finest particles, the most
harmful to health and the main product of burning wood) and one for NO₂. For
each monitoring station *s* and each day *t*:

1. Take the pollutant's daily mean and its base-10 logarithm: *y(s, t)*. This
   turns every effect into a percentage.
2. The expected value of *y(s, t)* is the sum of these parts:
   - the station's **baseline**, *a(s)*: how polluted it usually is (often
     called the *bias* of a model; here each station has its own, so there is
     no extra one for all), and its **winter baseline**: how much more
     polluted it usually is from October to March (added on 2026-12-13, see
     "Winter baseline and same-day comparison"). Strictly, both belong to the
     instrument: a station whose instrument was replaced has one pair for
     each;
   - the day's **weather**: each weather variable has its own weight *w*,
     plus one extra weight for *station altitude × boundary layer height*
     (see "Weather variables");
   - the **calendar** (months, weeks or seasons, heating season, Sunday or
     public holiday, Saturday): each has its own weight *g*; which ones is decided by
     the contest below;
   - the **school closures and New Year's Day**: four yes/no (the Christmas
     break, the summer break, the other school closures, 1 January), each
     with its own weight *g*, the same in every combination of the contest
     (decided by the student on 2026-12-18; see "School closures and New
     Year's Day");
   - the **previous days' pollution** at the same station: each past day (or
     the mean of a past week) has its own weight *c*; how many is decided by
     the same contest. Past pollution enters as a base-10 logarithm, like
     *y*; the "mean of a past week" is the mean of the days' logarithms
     (technical default set by the AI on 2026-12-11). The PM2.5 and NO₂ models also get the previous days'
     **PM10** at the same station, in the same version, because PM10 is what
     switches restrictions on (decided by the student on 2026-12-09). A
     station that does not measure PM10 uses the nearest station in the same
     province that does (decided by the student on 2026-12-10);
   - a **public transport strike** that day, as hours of strike divided by 24,
     with weight *h*;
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

y(s, t) ~ Normal( a(s) + a_winter(s)·cold half + Σ w·weather + Σ g·calendar + Σ c·past days + h·strike + k·years + e·extraordinary + b·P(s, t) ,  σ(half-year) )

## The parameters, in words

| Parameter | What it means |
| --- | --- |
| *a(s)*, one per instrument (91 for PM10, 56 for PM2.5, 88 for NO₂) | The station's baseline |
| *a_winter(s)*, one per instrument | How much more polluted the station usually is from October to March |
| *w*, one per weather variable (8), plus one for altitude × boundary layer height | How much that variable raises or lowers pollution; the extra one says how that of the boundary layer changes with altitude |
| *g*, one per calendar term (6 to 53, by contest) | How much that part of the calendar raises or lowers pollution |
| *g*, four more: Christmas break, summer break, other school closures, 1 January | How much pollution changes on those days, on top of the rest of the calendar |
| *c*, one per past day or past week (4 or 8, by contest; twice as many in the PM2.5 and NO₂ models, which also see past PM10) | How much of the previous days' pollution carries over to today |
| *h* | How much a whole-day public transport strike changes pollution |
| *k* | The trend: how much pollution changes in one year |
| *e* | How different the extraordinary period (COVID-19 state of emergency) was |
| *b* | **The effect of the restriction**, on one condition: see "When *b* is an effect". As a percentage: (10^b − 1) × 100 |
| *σ* (2: October to March, April to September) | How much days vary even when everything else is the same |

## How we find the parameters

We climb the score (log₁₀ likelihood) on the training days (2021-07-01 to
2025-06-30, see `locked-test-set.json`). For a Normal, the parameters that
raise the score the most are the same ones that make the squared errors
smallest, so they can also be found with a formula. Because there are two
values of *σ*, errors in the half-year with the larger *σ* count a little
less: we fit, measure the two *σ*, fit again with those, and repeat until
nothing changes. The contest and the reference model do the same.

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
from the Sahara, the season. If its *b* is close to the main one, these did
not move the answer. **The forecasts do not cancel out** (corrected on
2026-12-19, point A1 of the review; before, the AI had written that they
did): see "When *b* is an effect". How it is computed: from every column
and from *y* we take away that day's mean over all stations, which gives
exactly the same *b* as one column for each of the 1,461 days (checked on
simulated data); columns that are the same for all stations on a day drop
out. Its *N* comes only from the errors at each station.

The contest was run again with the winter baseline (2026-12-13, scores
only): the winner is the same for all three pollutants, calendar D with seven
days and the week before. Run again on 2026-12-18 with the school closures
and 1 January (scores only): the same winner for all three, and weather C
still beats weather A (see "School closures and New Year's Day").

## When *b* is an effect

Decided by the student on 2026-12-19, before any fit, from point A1 of the
review (not chosen: only correcting the sentence on the same-day check;
leaving that check out of the PDF).

Restrictions switch on when a forecast says that the air will be bad. If the
forecast knows something that our model does not, the days with restrictions
are more polluted than the model expects even before the restrictions act,
and *b* mixes the two things. So *b* always says **how different the days
with restrictions were from what the model expected**, and it is the
**effect** of restrictions only if the forecast knew no more than our model.
The writeup uses the word "effect" with this condition, for example: "On days
with restrictions, pollution was X% lower than the model expected. This is
the effect of the restrictions only if the forecast that switched them on
knew no more than our model."

The same-day check does not settle it. The forecast is made for each province
(Emilia-Romagna, at least one station over the limit) or zone (Piedmont), so
on the same day it differs between stations with and without a restriction,
and the difference stays in *b*. This happens often (record of restrictions
only, training dates, no pollution read): in Emilia-Romagna only some of the
provinces had a restriction on 106 of the 205 days with one somewhere, in
Piedmont on 125 of 140. On the review's SIMULATED data, with a true effect of
−3% and a forecast that knows a quarter of what the model does not see, the
main model found −0.9% and the same-day model −0.6%: close to each other, and
both wrong. It shows that this can happen, not how much it happens here.

**Do restrictions really start on a forecast? Yes, in both regions** (asked by
the student on 2026-12-19, before anyone had opened the first run; checked on
the official texts). Neither rule counts the days over the limit already
*measured*, as Piedmont's older rule did until February 2021.

| | Emilia-Romagna | Piedmont |
| --- | --- | --- |
| Source | the rule printed on all 330 bulletins of the four seasons, with the same words; Arpae's page on how the bulletin is made | annex 1 of D.D. 96/2021; Arpa Piemonte's report in D.D. 706/2025 |
| On when | PM10 is forecast over 50 µg/m³ on the control day and on the two after it, in at least one station of the province | the same three days are all forecast over 50 µg/m³ (orange) or 75 (red), for the zone's reference value: the 75th percentile of its municipalities |
| Off when | on a control day that condition no longer holds | at least two of the three days are forecast below 50 µg/m³ |
| Who decides | an expert of Arpae, helped by the models, with caution: on whenever three days over the limit cannot be ruled out | the rule, on forecasts checked by Arpa's experts |
| What the forecast uses | a chemical transport model (NINFA) with the weather forecast and the known emissions, then a statistical step (IBIS) with the pollution measured in the 14 days before | a chemical transport model; the act does not say whether measured pollution enters |

*What the forecast may know and our model does not:* the chemistry of the air,
the emissions, the smog that arrives from elsewhere, the expert's judgement.
*What both know, in Emilia-Romagna:* the pollution measured in the previous 14
days. The version of the past days that won the contest looks just as far back
(each of the last 7 days, and the mean of the 7 before).
*What our model knows and the forecast did not:* the weather as it really was
and the pollution measured up to the day before, while the forecast looks two
days ahead. So the condition is neither sure nor absurd, and these sources
cannot settle it (this comparison is the AI's reasoning, not in the sources).

*How good the forecasts are.* Arpae compares its error with that of simply
repeating the last value measured: 0 would be a perfect forecast, 1 one no
better than that. For PM10 in 2021, at background stations, it was 0.62 for
the same day, 0.65 for the next and 0.80 for the one after. In Piedmont, over
the winters 2021-22 to 2023-24, on days when at least three quarters of the
stations were over the limit the restrictions were on 43% of the time in Turin
and 23% in the plain. So many smoggy days had no restriction, and the forecast
was far from knowing everything; this does not prove that *b* is not pushed.

The forecasts that decided the restrictions cannot go in the model: the
bulletins hold only the colors, and no archive of Arpae's forecasts was found.

**Could emissions and chemistry go in the model?** (asked by the student on
2026-12-19, before anyone had opened the first run)

- *Emissions.* No record of what is really emitted each day was found. Arpae's
  inventory (INEMAR, the latest is for 2023) is an estimate of a whole year for
  each municipality. A number that stays the same all year adds almost nothing
  here: the baselines, the calendar and the trend already hold it (the AI's
  reasoning).
- *Chemistry, measured.* Arpae analyses what PM2.5 is made of at four sites
  only, every day in Bologna and every other day in Parma, Rimini and
  Molinella. Those substances are also part of the PM2.5 of that same day, so
  restrictions would lower them too, and putting them in the model would hide
  part of the effect (the AI's reasoning).
- *Both, inside another forecast.* Copernicus (CAMS) makes forecasts with a
  chemical model and an inventory of emissions. The European ones (about 10 km)
  are kept for three years only, now from 2023-12-14. **The global ones (about
  40 km) are kept from 2015**, with PM10, PM2.5 and NO₂ up to five days ahead,
  so they cover all the training seasons and the test one. (Corrected on
  2026-12-19: this section said that Copernicus keeps its forecasts for three
  years only, which is true of the European ones.) They are not the forecasts
  that decided the restrictions, one cell of their grid holds several stations,
  and the system changed during our years.

Decided by the student later on the same day: the global forecasts are used in
one more check, never in place of the main model (see "Check with the forecasts
of Copernicus").

## Where the code is

Split on 2026-12-13 at the student's request, so that each file does one
thing (moving the code changed no number: checked on the contest scores and
on SIMULATED pollution):

| File | What it holds |
|---|---|
| `analysis/main_model.py` | the main model, the one that answers the question: its columns, the formula for the parameters, the score, the contest |
| `analysis/uncertainty.py` | how sure we are of *b*: the block bootstrap, the window length, and the comparison of two *b* |
| `analysis/results.py` | the commands: `contest`, `weather`, `fit` (computes and saves *b* and every check) and `show` |
| `analysis/check_network.py` | the check with the small neural network: tried, replaced on 2026-12-19, not run on the real pollution |
| `analysis/check_forecasts.py` | the check with the forecasts of Copernicus: `files`, `fit` (saved without printing it) and `show` |
| `analysis/test_main_model.py` | the test of the main model on SIMULATED pollution |
| `analysis/test_forecasts.py` | the test of the check with the forecasts, on SIMULATED pollution and forecasts |
| `analysis/test_squares.py` | the test of the check with the squares of the weather, on SIMULATED pollution |
| `analysis/test_check_network.py` | the test of the network check on SIMULATED pollution |

## Saving the result

Decided by the student on 2026-12-12 (finding 5 of the audit of 2026-12-11).
`results.py fit` computes *b* and all the checks and **saves them without
printing them**, so the student chooses when to look (`results.py show`). Each
run gets its own file in `analysis/results/`, named by date and time and by
the commit of the code, for example `fit-2026-12-13-0930-abc1234.json`; the
name ends in `-changed` if the code had changes not yet committed. The file
also holds the number of repeats and the seed, so the run can be repeated
exactly. The PDF and its figure read the numbers from this file.

**Which run goes in the PDF** (decided by the student on 2026-12-12, before
any run): the first run made with committed code (a name without
`-changed`). The model is run again only if an error is found in the
program; then the PDF gives both runs and the reason. No run is deleted.

**Changed after the audit of 2026-12-16, before any run** (findings 1 to 5;
the same for `check_network.py run`):

- The saved results do not count as changes to the code, so a run after the
  first one is not named `-changed` only because the first file exists.
- Each file also holds what the run was made with: a fingerprint (sha256)
  of each data file (`data/` is not in git, so the commit alone does not say
  which table was used) and the versions of Python, numpy, pandas and
  pyarrow.
- A file is never overwritten; two runs in the same minute get `-2`, `-3`.
- If a run is already saved, a new one starts only with its reason, as in
  `results.py fit "the error found"`, and the reason is saved in the file.
  This holds even when the only earlier run was made with code not
  committed, which does not count: the first run with committed code then
  asks for a reason too, and the reason written is "the earlier run was made
  with code not committed" (kept stricter by the student on 2026-12-17,
  finding 2 of the review of the changes after the audit).
- `show` lists every run, oldest first, marks the one that counts and prints
  it; `show NAME` prints another one.
- The fit also saves *N* found the second way (all stations together),
  whether *N* is over 56, and how many rows the floor of 1 µg/m³ touched.
- Until a result file is committed, the app's view of the changes shows it
  as a new file, with *b* inside. So **each result file is committed right
  after its run, without opening it** (decided by the student on
  2026-12-17; not chosen: committing it after looking with `show`). `show`
  still prints it whenever the student chooses; the commit's own view of
  changes is not opened before that.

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

**Changed by the student on 2026-12-19, before any fit** (point B4 of the
review): no share. The writeup says whether the widened 95% range is **all
inside** the guess, **partly inside** or **all outside**; the program writes
it itself (`judge` in `results.py`). The sentence that three guesses are too
few stays. The reason: the share says how steady the calculation is, not how
probable it is that the real effect is there, so it cannot be compared with
how sure the student was; and for PM10 it would be 95 to 100% for any *b*
between −10% and +10%. Not chosen: keeping the share with a sentence that
explains it; leaving it as it was.

## Weather data

Decided by the student on 2026-12-09: the main source is a weather
reanalysis (ERA5 from Copernicus, a reconstruction of past weather on a grid
of about 25 km, through Open-Meteo), taken at each station's location.
Open-Meteo's default mixes several weather models, so we ask for ERA5 alone
(found in the audit of 2026-12-09).

**Changed by the student on 2026-12-11, before seeing *b*: version C.** The
air stations almost never measure the weather themselves, so the AI paired
each one with the nearest stations of the regional weather networks (Arpae
Emilia-Romagna, Arpa Piemonte). A contest on the 2024-25 season (scores only)
compared A, the reconstructed weather; B, the measured one; and C, both (the
student's idea). C won for all three pollutants. In its final form (chosen by
the student after a second comparison, scores only):

- the reconstructed weather stays, with all its variables;
- four more numbers, for temperature, humidity, rain and wind speed: what the
  nearest weather station *with a value that day* measured, minus the
  reconstructed value, minus the usual difference between the two for that
  pair of stations. They are 0 when nothing is measured, so on those days the
  model uses the reconstructed weather alone, and no row is lost;
- limits (set by the AI, then checked): at most 20 km away (30 km for wind,
  because up to there a measured wind predicts another station's wind better
  than the reconstructed one does), at most 200 m higher or lower, and a value
  on at least half of the days; humidity readings of 101-105% (saturated air)
  count as 100%, higher ones are dropped. `analysis/measured_weather.py`,
  pairs and usual differences in `analysis/weather-pairs.csv` (kept for the
  locked test).

Checks in the writeup: *b* with the reconstructed weather alone (version A),
and *b* on the days that have all four measured values.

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
  regions' rules work better than others. **Dropped by the student on
  2026-12-16**, see "Extras not done".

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
  (decided by the student on 2026-12-10). The same rule covers the days of
  a public transport strike on which a town suspends its traffic ban: the
  "traffic ban" term is 0 there and the "heating bans" term stays 1
  (reminded by the student on 2026-12-11). What the official acts say:
  - Piedmont's model ordinance for the towns (annex of D.G.R. 26-3694 of 6
    August 2021): with a public transport strike, the mayor *may* suspend
    the traffic bans. So each town decides. Turin does suspend them.
  - Emilia-Romagna's summary for 2025-26: the limits are suspended on the
    days of a public transport strike. The sentence is in the section on
    the season-long limits, so it may not cover the emergency ones, and it
    is one season later than our data.

  On uncertain days the term cannot be set with certainty. They are few: at
  most 5 of 140 dates with an active level in Piedmont and 14 of 205 in
  Emilia-Romagna, counting the strikes of buses, trams and metro and the
  general strikes that include them. The plan is to leave those rows out of
  the extra and keep them in the main answer (the AI's suggestion, accepted
  by the student on 2026-12-11). Checking every
  town's act was judged too expensive for so few days.
- **Rule, fixed before looking at any pollution value:** the extra is done
  only if the "heating bans without traffic ban" case is common enough: at
  least 10 different stations and at least 10% of the station-days with an
  active level, counted on the training seasons only. This is counted from the record of restrictions and the
  stations' locations only. If the rule is not met, the extra is skipped and
  the writeup says why.
- **Result of the rule** (checked on 2026-12-11, from the record of
  restrictions only): the extra can be done. "Heating bans without traffic
  ban" is the case at 23 stations (15 in Emilia-Romagna, 8 in Piedmont) and
  on 2,514 of 8,747 station-days with an active level, 29%. The share is 10%
  or more in every season.
  - In Emilia-Romagna the bulletins say that on alert days the extra traffic
    ban covers only some towns ("Comuni Pair", later the towns over 30,000
    people, Bologna's area and volunteers), while heating, wood and manure
    bans cover every town of the plain. In 2023-24 they also list the
    season-long traffic limits for every town of the plain; counting that
    whole season as "with traffic ban", the share is still 21%.
  - Which towns have the traffic ban comes from Arpae's list of 2026-27,
    which has 33 towns. The region's Move-In report of 2025 gives the same
    number, 33, for the plan in force in our first seasons (read in a web
    search, not in the report itself). So the list most likely did not
    change, but no list of names from our seasons was read.

- **The student confirmed the extra** on 2026-12-11, knowing that the rule is
  met.
- **How to read it** (from the audit of 2026-12-11): heating bans apply
  wherever any level is active, so the "heating bans" term is the same as *P*,
  and the "traffic ban" term compares towns that have one with towns that do
  not. Those towns are also smaller, so the difference may come from the size
  of the town and not only from the ban. The rule above counts cases; it does
  not make the towns comparable. The writeup calls it "the difference between
  towns with and without a traffic ban".
- **Still to check before the extra:** whether the rules stop vehicles on
  Sundays and holidays.
- **This extra was dropped by the student on 2026-12-16**, see "Extras not
  done".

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
| Boundary layer height | base-10 logarithm of the mean | How much room the air has to dilute pollution |
| Relative humidity | mean | Helps form "secondary" particles and fog |
| Air pressure | mean | High pressure means a still, stagnant air mass |
| Wind from the east (east–west part of the wind) | mean | Cold air and winds from the east often clean the plain (the student's idea) |
| Wind from the north (north–south part of the wind) | mean | Same idea, for winds from the north and the Alps |

Wind direction is added as two numbers, "how much wind blows from the east"
and "how much from the north", because an average of compass angles does not
work (the average of 350° and 10° is not 180°). Open-Meteo gives hourly wind
speed and direction, so we compute the two parts for each hour and then take
the daily mean.

**Altitude × boundary layer height** (the student's idea of using altitude,
decided on 2026-12-10). The boundary layer works like a lid: when it is low,
smog collects below it, in the plain, while a station high up may stay above
it. So the weight of the lid is allowed to change with the station's altitude
(one extra parameter). Altitude alone, like the climate zone, would add
nothing, because it never changes and the baseline *a(s)* already holds it.
The other weather weights are the same at every station.

**Why the logarithm of the boundary layer height** (found in the audit of
2026-12-11, decided by the student on the same day, before any fit): without
it, lowering the lid from 1,600 to 1,500 m would count as much as from 200 to
100 m, while the second one squeezes the smog much more. Restrictions fall on
days with a low lid, so this error could end up in *b*. The altitude term
uses the logarithm too.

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
  **Checked for Emilia-Romagna on 2026-12-10, from the bulletins:** the rule
  that switches the measures on is worded the same in all four seasons, but
  the measures themselves changed (for example, the diesel ban on alert days
  went from Euro 4 to Euro 5 on 2023-01-01, and the 19 °C limit became
  permanent by 2024-25). So *b* is an average over slightly different
  packages, and the writeup will say so. The measures cover plain
  municipalities only, so the region's mountain stations have *P* = 0 even
  when their province is red. **Checked for Piedmont on 2026-12-11:**
  - *When it switches on:* one rule for all four training seasons (act D.D.
    96/2021, in force from 2021-03-01): orange if the forecast is above 50
    µg/m³ of PM10 for three days in a row, red above 75, decided on Monday,
    Wednesday and Friday and valid from the next day. The record agrees: the
    level always changed the day after one of these, except once (Friday
    2024-02-16, reason unknown). **The rule changed on 2025-09-26** (D.D. 706/2025), inside the
    locked test set: two days out of three are now enough, and a forecast over
    50 µg/m³ for 10% of a zone's residents. Measures should switch on more
    often and with less smog than in the years the model learns from;
  - *What it bans:* the region's page on traffic is the same from September
    2023 to April 2025 (at orange, no diesel cars up to Euro 5; stricter at
    red). From 2025-01-01 Turin and its suburbs also stop Euro 5 diesel vans
    and trucks at orange (from a news site). Not read for the first two
    winters, except a news article of February 2023 with the same ban on cars;
    the heating measures were not compared;
  - *Strikes:* in Turin the traffic bans are suspended on days with a public
    transport strike (news of January 2020, February 2023 and February 2025).
    The record still says orange on those days, and the heating measures stay
    on, so *P* stays 1 in the main answer; in the extra with two terms, the
    "traffic ban" term is 0 (see "Where only some bans apply");
- ~~whether Open-Meteo provides the past boundary layer height~~: yes, except
  from January to June 2024 (found on 2026-12-10, after the student asked).
  Those months come from the same ERA5 data at Copernicus, downloaded by the
  student. In November and December 2023, where we have both sources, all
  131,760 hourly values agree within the 5 m to which Open-Meteo rounds;
- ~~whether air pressure is the sea-level or the surface value~~: sea-level
  everywhere (set on 2026-12-10);
- ~~which time zone each source uses for its hours~~: checked on
  2026-12-11, see "What 'a day' is" in "Data cleaning rules";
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
zones that the restriction system does not cover (mostly mountains) are
**included**, with *P* always 0 (decided by the student on 2026-12-10: they
can help the model learn how the air is layered. An earlier version of this
plan left them out; that limit had been added by the AI).

Stations used (checked on 2026-12-10): 43 in Piedmont and 47 in
Emilia-Romagna, 90 in all. Nine of them are in zones that are not covered:
Baceno, Ceresole Reale, Domodossola and Oulx in Piedmont;
Castelluccio, Corte Brugnatella, Febbio, San Leo and Savignano di Rigo in
Emilia-Romagna. Each station's municipality was checked by its coordinates
against the official boundaries (Emilia-Romagna's against the region's own
map of zones), with no mistakes.
Still air keeps smog down in the plain, while the mountains may stay above
it; the model could mistake that difference for an effect of the restrictions
and distort *b*. The term altitude × boundary layer height (see "Weather
variables") is there to prevent this.

**No mobile stations:** the EEA's list of stations (copy of November 2024)
has 95 in the two regions, and the 90 with data in the training seasons are
exactly these, so there are none to add.

### Area used (decided by the student on 2026-12-09, after the search)

- **Main answer: Piedmont and Emilia-Romagna**, the two regions with an
  official day-by-day record. Lombardy, Veneto and Pordenone are named in the
  writeup as left out, with the reason. Data start on 1 July 2021 (the
  student preferred an earlier start; the AI dropped it after the search found
  that no earlier record follows the current rules, and 2020-21 is a COVID
  winter).
- **Extra: Lombardy with a rebuilt record** (**dropped by the student on
  2026-12-16**, see "Extras not done"). Lombardy publishes its rules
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

### Days with a restriction (counted on 2026-12-10)

Training seasons only, from the restriction records, before looking at any
pollution value. A cell is the number of days with any level above zero.

| | 2021-22 | 2022-23 | 2023-24 | 2024-25 |
| --- | --- | --- | --- | --- |
| Piedmont, zone IT0118 (33 municipalities) | 38 | 40 | 33 | 29 |
| Piedmont, zone IT0119 (268 municipalities) | 16 | 9 | 4 | 10 |
| Piedmont, zone IT0120 (646 municipalities) | 10 | 0 | 0 | 5 |
| Emilia-Romagna, from the least to the most affected province | 24–48 | 21–55 | 34–54 | 20–46 |

Counting the two regions together, there are 234 days with a measure
somewhere, in 24 separate waves (more than 7 days apart). Many stations
share the same wave, so the 24 waves say more about how wide the range of
*b* will be than the number of rows does. Piedmont's record has no row for
11 days inside its seasons (2021-09-27, 2023-10-19 to 25, 2024-10-02,
2024-10-24 and 25). The first one was found in the audit of 2026-12-11.

**Days with no record are dropped** (decided by the student on 2026-12-10):
on those 11 days we do not know *P*, so Piedmont's stations have no row.
Their pollution still counts as "past days" for the days after. The same
rule is applied to the five days at the edge of a season that no bulletin of
Emilia-Romagna covers (2021-10-01, 2023-10-01 and 02, 2024-03-30 and 31;
technical default set by the AI). This is about gaps *inside* a season only.
**Outside the season, *P* is 0**: the measures cannot be switched on. Piedmont's
season runs from 15 September to 15 April; Emilia-Romagna's from 1 October to
30 April in 2021-22 and 2022-23, and to 31 March after that.

## Data cleaning rules

Decided by the student on 2026-12-09, before downloading any data. The same
rules apply to training data and to the locked test set.

- One row is one station on one day. A row is "missing" when that station has
  no valid daily value that day; other stations are not affected.
- **What "a day" is:** the same day the EEA uses for its daily values,
  because those values cannot be cut again. Hourly data (NO₂, weather) are
  cut to match. (Technical default set by the AI on 2026-12-10.) **A day runs
  from 00:00 to 24:00 in Italian winter time (UTC+1), all year.** The EEA's
  download page says that hourly data are in UTC+1 and that daily values keep
  the time zone each country reports; the files fit this (daily values start
  at 00:00, and no hour is missing when the clocks change; New Year's fireworks
  show up in the hour labelled 00:00). For the daily
  values, the EEA's list of stations gives UTC+1 for every Italian sampling
  point. Weather
  is in GMT, so a day's weather is the 24 hours from 23:00 GMT of the day
  before; Open-Meteo's rain is the total of the hour *before* its time label,
  so its labels go from 00:00 to 23:00 GMT (checked on 2026-12-11).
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
  This is about instruments that measure *at the same time*.
- **When a new instrument replaces the old one** (decided by the student on
  2026-12-11), both are kept, each with its own baseline *a*, because one may
  always read a little more than the other. The two never measure together at
  these stations, so they cannot be calibrated against each other, and at six
  other stations where two instruments ran together in 2021 the difference went
  from -6.5% to +5.5%: too different to be reused. The past days may come from
  the old instrument. An instrument that starts in 2025 has no baseline in the
  contest, so its rows are left out of the contest only. **Check:** *b* is
  computed again without the rows of the new instruments.
- A station with no valid days in the training seasons has no baseline
  *a(s)*, so it is left out of the test too.
- **Mobile stations are kept** (decided by the student on 2026-12-10).
  Regional agencies move some laboratories around, usually for 8 weeks a
  year in one place. Each position counts as a separate station with its own
  baseline *a(s)*, checked from the coordinates, even if the station code
  stays the same. They are a small share of the rows, and a poorly known
  baseline mostly cancels out of *b*, which compares days with and without
  a restriction at the same station.
- A season runs from 1 July to 30 June (written by the AI on 2026-12-09
  with the locked test set, when the student chose "the last full season";
  the reason, explained to the student on 2026-12-15: each season holds one
  whole winter, the months of smog and restrictions, from 15 September to
  15 April in Piedmont and from 1 October to 31 March or 30 April in
  Emilia-Romagna, and the cut falls in midsummer, when there are none, like
  a school year). The first rows of the period use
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

- **Plan:** a yes/no "public transport strike in the station's province"
  (the calendar gives provinces, not municipalities).
- **Hours, not yes/no** (decided by the student on 2026-12-11, before seeing
  any effect): the value is the hours of strike that day divided by 24, so a
  whole day counts 1, eight hours 0.33, four hours 0.17 and no strike 0.
  This assumes that the effect grows in proportion to the hours.
- **Record:** the calendar of the Commissione di garanzia sciopero, the
  official authority, which says how long each strike lasts and leaves out
  the ones that were called off. How many people really took part is not
  recorded anywhere as a complete list, so the writeup will say so.
- **What the record says** (2026-12-11, no pollution value read): of 1,248
  strikes in Italy from July 2021 to June 2025, 395 concern our two regions.
  Reading their pages one by one, 142 were left out because they hardly stop
  passenger transport (freight trains, track maintenance, offices, health or
  school workers, general strikes that exclude transport), were revoked, did
  not take place in our provinces, or were general strikes of more than 24
  hours (five, from 2 to 15 days, 33 days in all; decided by the student on
  2026-12-11: service was probably only reduced and nobody recorded by how
  much, so any number would be invented. Those days stay in the table). The
  other 253 are in `data/strike-days.csv`, in three groups: buses, trams and
  metro; trains; general. On a day with several strikes the longest counts,
  and a strike across midnight is split between the two days.
- **All three groups count** (decided by the student on 2026-12-11):
  commuters who go to the city by train have to get there another way when
  there are no trains. This gives 94 to 103 strike days per province in four
  years (buses, trams and metro only would give 31 to 44; with general
  strikes but no trains, 53 to 65).
- **Idea for later:** a small separate question, "how much does NO₂ rise in
  Milan on strike days?"

## Past days: the two versions in the contest

Decided by the student on 2026-12-09. Smog carries over from one day to the
next, and restrictions switch on when PM10 is *forecast* over the limit for
three days, a forecast that in Emilia-Romagna also uses the pollution measured
in the 14 days before (see "When *b* is an effect"). So the model sees more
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
second test; price columns): PM10 uses 56-day windows (the rule), and next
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

## Warning check: the day before a restriction

Decided by the student on 2026-12-11, before any fit, after the audit.
Restrictions start when smog is *forecast*, and the forecast knows things our
model does not see, so *b* may be pushed upwards. To look for signs of this,
each model is fitted a second time with one more yes/no: "a restriction starts
tomorrow" (*P* is 0 today and 1 tomorrow at that station). No restriction is
active on that day, so its weight cannot be an effect of one.

- If neither of the next two cases holds, there is no warning ("none"), and
  the writeup says that the check saw no signal, but that with a range from L
  to H it does not rule out a shift of *b* by a few points.
- If it is clearly above zero (its whole 95% range, from the same bootstrap,
  is above zero: decided by the student on 2026-12-11; for a pollutant whose
  range failed the test with fake days before, its widened range: see the
  next section), restrictions come on days already more polluted
  than the model expects, and the writeup says that *b* may be biased, more
  probably upwards (a fall would look smaller than it is).
- If it is clearly below zero (its whole 95% range is below zero: decided by
  the student on 2026-12-13, before any fit; for a pollutant whose range
  failed the test with fake days before, its widened range), restrictions come on days
  already cleaner than the model expects (for example, smog has just peaked),
  and the writeup says that *b* may be biased, more probably downwards (a fall
  would look bigger than it is).
- The weight is reported in the writeup as a check, but it is **not** used as
  the size of the bias, and *b* is not corrected with it (the student chose
  this option, A, over also reading the weight as the size, C): the day before
  is partly chosen *because* its smog is high, and the forecast's hidden
  knowledge may not be the same on the day before as on the days with
  restrictions.
- The program writes the verdict itself ("above zero", "below zero" or
  "none"), so the rule is not applied by eye.

It is a warning, not a proof: that day's smog also helped to shape the
forecast, so there can be false alarms. The main answer is never changed by it.

**The words above were changed by the student on 2026-12-19, before any fit**
(point A2 of the review; before, they said that *b* "is probably pushed
upwards" or "downwards", and nothing about "none"). Not chosen: changing only
these words and not the limit on the forecasts; leaving the check out of the
PDF. The reasons:

- **The check sees little.** On the fake days before, the half width of its
  range is about 8.1 points for PM10, 9.5 for PM2.5 and 3.2 for NO₂, against
  about 4.8, 5.5 and 1.9 for *b*. If *b* were pushed up by 3 points, the alarm
  would ring about 45 to 60% of the time for PM10, 35 to 45% for PM2.5 and
  almost always for NO₂ (an approximation: it takes from SIMULATED data that
  the day before moves 2.5 to 3 times as much as *b*).
- **The direction is not certain.** On SIMULATED data with a forecast that
  knows no more than the model, the alarm "above zero" rings in 12% of the
  data sets (2.5% expected by chance), while *b* is pushed a little
  **down** on average: −3.7% instead of −3.0%.

### Is the range of the day before as wide as it should be?

**Why.** The test with fake restrictions found the 95% range of *b* for PM10
a little too narrow (135 of 150, about 90% instead of 95%), so a false alarm
of this check may be more likely than 1 in 20. The factor 1.077 was measured
on *b*, not on this weight, which rests on far fewer days (only the day
before each wave), so it may be too narrow by a different amount, or not at
all, and for any of the three pollutants.

**Decided by the student on 2026-12-17, before any fit** (finding 6 of the
audit; options: (a) leave it and write it among the limits; (b) give the
verdict also with the range widened by 1.077, next to the other; (c) decide
it only with the range widened by 1.077; (d) measure it): measure it, and if
the range is too narrow, **decide the alarm only with the widened range**,
because a yes/no answer needs one rule, fixed now. In
`test_fake_day_before.py`:

1. The same 150 moved calendars as the test with fake restrictions. A fake
   day before is a day when the moved calendar has no restriction and has
   one the next day (inside a cold half-year), at a station that had neither
   a real restriction nor a real day before on that day.
2. It goes into the model of this check, next to the real day before, so its
   true effect is **zero**. The weights of the real *P* and of the real day
   before are computed but never printed or saved.
3. Its 95% range is made exactly as for this check: the same bootstrap and
   the same choice of window as for *b*: 56 days for PM10; for PM2.5 and NO₂
   the rule's window, found (as in the real check) on the model of this
   check, which gave 7 days for every fake. A different random seed for each
   fake. (Corrected on 2026-12-17 after the review of the changes: this said
   "the window used for *b*".) Because the real check finds its window in the
   same way, `results.py fit` saves the windows this test measured next to
   the one it used, and `show` warns if they differ; the writeup then says
   that the range of that check was not measured by this test (decided by
   the student on 2026-12-17, finding 3 of the review).

**Rule**, for each pollutant on its own (technical defaults of the AI, the
same as for *b*): if the range contains zero at least 136 times out of 150,
the check uses its 95% range. If not, the window stays, the range is widened
around the weight by this test's own factor (1.96 times the spread of the
150 fake effects divided by the mean half width of their ranges, in log₁₀
units, as for *b*), and the alarm is decided only by the widened range. The
writeup gives the counts in one line, whatever they are.

**Result** (run of 2026-12-17 with committed code 49acab2, 1,000 repeats;
all numbers in `analysis/fake-day-before.json`; the real day before and the
real *b* were neither printed nor saved). Times out of 150 that the 95% range
contained zero:

| Pollutant | Window | Contains zero | Mean fake effect | Fake days before (real ones) | Decision by the rule |
| --- | --- | --- | --- | --- | --- |
| PM10 | 56 days | **131** | −0.27% | 871 (1,222) | too narrow: the alarm is decided by the range widened **1.140** times |
| PM2.5 | 7 days | 139 | −0.10% | 477 (696) | the 95% range stays |
| NO₂ | 7 days | 143 | +0.07% | 883 (1,284) | the 95% range stays |

**How to read it** (the AI's reading, 2026-12-17): with a range that is
really 95%, 131 or fewer would happen about twice in 10,000 tries, so for
PM10 the range of the day before is too narrow, and more than that of *b*
(131 against 135): its own factor is 1.140, while the factor of *b* is
1.077, so borrowing that one would have left it too narrow. PM2.5 (139:
13% of honest ranges give that or fewer) and NO₂ (143) pass. The mean fake
effects are close to zero, so the model of this check is not biased on
ordinary winter days. As for *b*, the 150 moved calendars come from the same
real one, so the counts and the factor are a little less precise than 150
separate tries would give.

**Run again on 2026-12-18** with the school closures and 1 January
(committed code 0e5c6b5, 1,000 repeats, the same 150 moved calendars, after
the test with fake restrictions of that day; it replaced the file; the real
day before and the real *b* were neither printed nor saved):

| Pollutant | Window | Contains zero | Mean fake effect | Fake days before (real ones) | Decision by the rule |
| --- | --- | --- | --- | --- | --- |
| PM10 | 14 days | 137 | −0.28% | 871 (1,222) | the 95% range stays |
| PM2.5 | 7 days | 138 | −0.10% | 477 (696) | the 95% range stays |
| NO₂ | 7 days | 142 | +0.05% | 883 (1,284) | the 95% range stays |

All three pass, so by the rule the alarm is decided by the 95% range and no
range of the day before is widened. For PM10 two things changed at once
(the window, now 14 days instead of 56, and the four yes/no), so this test
cannot say which one moved the count from 131 to 137.

## Check with the squares of the weather

Decided by the student on 2026-12-19, before any fit (the last point of the
review; not chosen: taking the networks out and putting nothing in their
place; keeping the networks). It asks what the networks asked: the main model
uses straight lines only, so would *b* change if the weather could bend?

**How.** The main model is fitted a second time with ten more columns: the
squares of temperature, wind, rain, boundary layer (its logarithm), humidity
and pressure from ERA5, and of temperature, wind, rain and humidity measured
nearby, each in standard units. A column and its square together make a curve.
The two wind directions and altitude × boundary layer get no square.
Everything else is the same: rows, calendar, past days, winter baseline, *σ*,
windows of the bootstrap.

**How the two *b* are compared.** With the rules the student had already
chosen for the networks (see "Check with a small neural network"): the same bootstrap copies for
both, a margin of 1 percentage point, and four verdicts, after Jaeger 2026.
What the writeup says for each verdict (a technical default of the AI):

- *close*: the straight lines are good enough for *b*; letting the weather
  bend moves it by less than 1 point;
- *close but detectably different*: the same, and that the small difference is
  real;
- *cannot tell*: the data cannot say, with the smallest margin that would have
  given "close";
- *different*: *b* changes if the weather can bend, and by how much.

**Not the answer:** whatever the verdict, the main model stays the only one that
gives the answer and the only one tested on the locked test set. Confirmed by
the student on 2026-12-19, before any fit, after asking why the squares were
not in the main model (not chosen: putting them in the main model of all three
pollutants; a contest on the 2024-25 scores, pollutant by pollutant). The
reasons: squares of the inputs are not in the course book, the model stays
easier to explain in two pages, the tests already made stay valid, and the
writeup shows both *b* anyway.

**What it does not see:** curves in the past days or in the calendar, and two
inputs that act together (altitude × boundary layer is already in the main
model). The networks took those inputs too.

**Where:** in `results.py fit`, with the other checks; `compare` is in
`uncertainty.py`.

**Test on SIMULATED pollution** (2026-12-19, `analysis/test_squares.py`; the
real inputs and record of restrictions of each pollutant, a true *b* of −5%,
20 data sets of each kind; the rules for passing were written in the test
before its first run on the three pollutants, but PM2.5 had been tried before).
**All the rules pass**, for the three pollutants (means of 20 data sets; the
right model is the main model with the true curve as one more column):

| Pollutant | Made-up pollution | Right model | Main model | With the squares | Verdicts |
| --- | --- | --- | --- | --- | --- |
| PM10 | straight lines | −5.02% | −5.02% | −5.05% | close 20 of 20 |
| PM10 | curve in the boundary layer, 0.02·*z*² | −5.29% | −3.30% | −5.25% | different 20 of 20 |
| PM10 | bend in the boundary layer, below *z* = −0.5 | −4.99% | −2.19% | −4.58% | different 20 of 20 |
| PM2.5 | straight lines | −4.48% | −4.48% | −4.45% | close 20 of 20 |
| PM2.5 | curve | −5.10% | −2.90% | −5.05% | different 20 of 20 |
| PM2.5 | bend | −5.24% | −2.24% | −4.93% | different 20 of 20 |
| NO₂ | straight lines | −4.72% | −4.72% | −4.66% | close 20 of 20 |
| NO₂ | curve | −5.20% | −3.10% | −5.23% | different 20 of 20 |
| NO₂ | bend | −4.96% | −2.11% | −4.55% | different 20 of 20 |

With straight lines, "close" needed a margin of 0.5 to 0.7 points on average,
so 1 point leaves room. With the bend, which is not a square, the squares stay
0.3 to 0.4 points short of the right model: they follow it, but not exactly.

**One more kind, added on the same day** after the student asked about curves
in the other columns: the boundary layer is straight, and temperature, wind,
humidity, pressure and rain all bend (a slope of 0.06 beyond half a unit, on
one side each; fixed before its first run, with the same rules).

| Pollutant | Right model | Main model | With the squares | Verdicts |
| --- | --- | --- | --- | --- |
| PM10 | −5.86% | −6.06% | −6.30% | cannot tell 19, close 1 |
| PM2.5 | −5.48% | −5.76% | −5.88% | cannot tell 19, close 1 |
| NO₂ | −5.00% | −5.20% | −5.42% | cannot tell 20 |

The rules pass, but here the squares do not help: the main model is only 0.2 to
0.3 points off, and the squares 0.4. So the straight lines matter for *b*
mostly when the boundary layer bends, **"cannot tell" is not an alarm**, and the
squares are not always closer to the right *b*.
*What the test does not show:* each kind is one made-up world, with one shape
and one size of the curves; others could give other numbers.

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

## Check with a small neural network (tried, not used)

**Replaced on 2026-12-19, before any fit, by the squares of the weather** (see
"Check with the squares of the weather"). It was never run on the real pollution and is not part of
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
    "Saving the result"; `check_network.py show` prints it.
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

## The final test (on the locked test set, opened once)

Piedmont's rule for switching the measures on changed on 2025-09-26 (see
"Weather variables", checks), so in the test winter "measures on" means milder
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

## Points from the independent review of 2026-12-18

The report is `analysis/REVIEW-2026-12-18.md` (in Italian).

- ~~C1, the Christmas holidays~~: decided on 2026-12-18, four yes/no in the
  main model (see "School closures and New Year's Day").
- ~~C2, the sources of the method~~: decided on 2026-12-18, added to
  `SOURCES.md` with what was read of each.
- B2, the 150 tries that are not separate: on 2026-12-19 the student chose
  the widened range for all three pollutants, as the only one in the
  writeup, and the more careful words. The 150 moves stay as they are unless
  the student asks for the longer test with evenly spaced ones (see "Is the
  range as wide as it should be?").
- ~~A1, the same-day check and the forecasts~~: decided on 2026-12-19, the
  sentence is corrected and "effect" is used only with its condition (see
  "When *b* is an effect").
- ~~A2, the warning check sees little~~: decided on 2026-12-19, more careful
  words for its verdicts and for the limit on the forecasts (see "Warning
  check").
- ~~B1, a range that contains zero~~: decided on 2026-12-19, two lines in the
  writeup (see "What goes in the writeup").
- ~~B3, the locked test set checks the predictions, not *b*~~: decided on
  2026-12-19, one sentence in the writeup (see "The final test").
- ~~B4, how the guesses are judged~~: decided on 2026-12-19, with the range
  and no share (see "Comparison with the student's guess").
- ~~What to simplify (the network check)~~: decided on 2026-12-19, replaced
  by the squares of the weather; the networks are named in the writeup only if
  there is space (see "Check with the squares of the weather"). With this, all
  the points to decide before the first fit are decided.
- Three smaller suggestions of the review are about the writing, so they wait
  for the PDF: one small table for the checks instead of one line each; the
  ranges with 7-, 14- and 28-day windows only on GitHub; a short page on GitHub
  with the final model.

## Extras not done

Decided by the student on 2026-12-16, before any fit (options: dropping all
three; keeping only one *b* per region; keeping that and the two terms). The
writeup names them in one line among the limits, with the reason on GitHub.

- **One *b* per region.** It would say whether the effect differs between
  Piedmont and Emilia-Romagna, not why: the rules, the geography, the
  stations and how much the forecasts push *b* upwards all differ between
  them. And it could only see large differences: on SIMULATED pollution
  (real inputs and record of restrictions) the 95% range of the difference
  between the two regions was 1.1 to 1.4 times as wide as that of the single
  *b*; with the real widths from the test with fake restrictions, about ±5
  points for PM10, ±8 for PM2.5 and ±2.4 for NO₂ (an approximation). From the
  record alone, Piedmont has 17 waves of restrictions and Emilia-Romagna 25
  (more than 7 days apart).
- **Two terms, heating bans and traffic ban.** The "traffic ban" column was
  never built, the rule on Sundays and holidays was never checked, and the
  term would compare towns with and without a traffic ban, which also differ
  in size.
- **Lombardy with a rebuilt record.** Nothing of Lombardy was downloaded: it
  would mean building the data again for a third region (stations,
  municipalities, climate zones, patron saints, measured weather) and
  finding the official rules of each season, and the rebuilt *P* would only
  be an estimate of the true one.
- **Not added either** (the student's question, 2026-12-16): the stations of
  Lombardy and Veneto as more data. Their restriction days are unknown, so
  their rows cannot enter the model (counting them as days without
  restrictions would push *b* towards zero, all the more since the regions
  often act on the same days), and their pollution on the same day as an
  input would take away part of the effect. Their weather stations would be
  a correct input, but only for a few stations near the borders.

## What goes in the writeup (two pages)

Decided by the student on 2026-12-10. The main answer is computed first; any
extra that is not done in time is named as not done.

- **Text:** the question and the guesses, the data, the model, the final
  test, the limits, the sources; the test with fake restrictions and why it
  led to the winter baseline (added on 2026-12-12, changed on 2026-12-13).
- **Figure 1:** how different the days with restrictions were from what the
  model expected, for the three pollutants, with the ranges (the widened ones
  only, decided on 2026-12-19). The condition for calling it an effect is in
  the text next to it.
- **Two lines on what the ranges can say** (decided by the student on
  2026-12-19, before any fit; point B1 of the review; not chosen: only "the
  data cannot tell" when a range contains zero; nothing more). A range that
  contains zero does not mean "no effect", so the writeup gives:
  - for each pollutant, the falls that the data rule out (larger than the low
    end of the widened range), with the condition of "When *b* is an effect":
    if the forecast pushes *b* upwards, the real fall can be larger;
  - the falls that the data could see 8 times out of 10 (whole widened range
    below zero): at least about **7% for PM10, 8% for PM2.5 and 3% for NO₂**,
    worked out from the fake restrictions only, so approximate. A real fall of
    3% would be seen about 21%, 17% and 87% of the time.
- **Figure 2:** calibration for PM10 above 50 µg/m³.
- **One line each:** calibration at the other five thresholds; *b* from the
  same-day model; *b* with the reconstructed weather alone and on days with all
  the measured weather; the warning check (the day before a restriction);
  the check with the squares of the weather (its verdict for each pollutant);
  the check with the forecasts of Copernicus (its verdict, and the answers to
  its two questions);
  the check with
  the 0.37 µg/m³ floor; the ranges with 7-, 14- and 28-day windows; the
  test with fake restrictions (times out of 150 the range contained zero)
  and why the ranges are widened.
- **Only if there is space** (the student's choice, 2026-12-19): one line on
  the small neural networks, tried on SIMULATED pollution, where they could
  never decide, and so replaced by the squares.
- **On GitHub, linked from the PDF:** all the details and full numbers.

## Limits to state in the writeup (found in the audit of 2026-12-09)

- **Restrictions follow forecasts.** Restrictions switch on when pollution is
  *expected* to stay high, using forecasts and the zone's reference
  stations, not only this station's past days. The model cannot see that
  expectation, so *b* is probably pushed upwards: a real fall may look smaller
  than it is, or even like a rise. The opposite can also happen (changed on
  2026-12-19: before, "is pushed upwards", as if it were certain). The range
  from the bootstrap does not include this
  (corrected after the audit of 2026-12-11; before, it only said "closer to
  zero"). The same-day check does not remove it, because the forecasts differ
  between provinces and zones. So *b* is called an effect only with its
  condition (see "When *b* is an effect").
- **Bans that are always on** for the whole season are already in the calendar
  and the baselines, so *b* measures only the extra emergency measures.
- **One day.** The past days already hold part of the effect of a long episode,
  so *b* is the effect of one day of restriction.
- **Neighbours.** A town without restrictions may breathe cleaner air thanks
  to its neighbours' restrictions, which also pushes *b* towards zero. This
  matters more in the same-day check, whose control group is made of those
  towns.
- **Restrictions on paper.** *P* says a restriction was in force, not how
  many people followed it: *b* is the effect of declaring it.
- **The contest is not repeated inside the bootstrap**, so the ranges for
  *b* are slightly too narrow.
- **The ranges of the dusts are probably a little too narrow** (added on
  2026-12-14 for PM10, changed on 2026-12-19): in the test with fake
  restrictions PM10's contained zero 136 times out of 150 (about 90%, but
  between about 83% and 97%, because the tries are not separate), and the
  test asks for ranges about 8% wider for PM10 and PM2.5, so the writeup
  gives the widened range of each pollutant, which may still not be exactly
  95%. Longer windows do not
  help, so something slower than 56 days may be missing; with
  four winters the data cannot say what. The student's ideas: fuel and
  heating prices, the renewal of cars and boilers, Saharan dust.
- **Scores** are compared only within one pollutant and on the same rows.
- **Extras not done** (added on 2026-12-16): one *b* per region, the two
  terms for heating bans and traffic ban, Lombardy with a rebuilt record
  (see "Extras not done").
- **Curves outside the weather** (added on 2026-12-19): the check with the
  squares lets only the weather bend, so a curve in the past days or in the
  calendar would not be seen.
- **School calendars** (added on 2026-12-18): the closures decided by each
  school and the extraordinary closures for bad weather are not in the
  model (see "School closures and New Year's Day").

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
