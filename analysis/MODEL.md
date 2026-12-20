# The model

Chosen by the student on 2026-12-09 (option 1: a Normal on the logarithm,
with the restriction in the model). The first version was written before any
code and before downloading any data; what was added later says when. Every
choice was made before looking at how pollution and restrictions are related.

## Where everything is

Split on 2026-12-20 at the student's request, one topic for each file, so that
one file is enough at a time (no decision changed, sections only moved). The
code and the notes cite a section as `MODEL.md, "its name"`: find the name here.

| File | What it answers | Sections |
| --- | --- | --- |
| [meaning-of-b.md](model/meaning-of-b.md) | When *b* can be called the effect of the restrictions, and how it is compared with the student's guesses. | When *b* is an effect; Comparison with the student's guess |
| [columns.md](model/columns.md) | The choices behind the baselines, the calendar, the past days and the school closures, and the contest that made them. | Winter baseline and same-day comparison; Calendar and past days: chosen by one contest; Past days: the two versions in the contest; School closures and New Year's Day |
| [data.md](model/data.md) | Weather, months, cleaning rules and public transport strikes. | Months; Data cleaning rules; Weather data; Weather variables; Public transport strikes |
| [restrictions-and-area.md](model/restrictions-and-area.md) | What *P* = 1 means, and which regions, towns and stations are in. | What counts as an active restriction; Area; Where only some bans apply; Which municipality each station is in; Is the restriction already in the pollution data?; Area used (decided by the student on 2026-12-09, after the search); Days with a restriction (counted on 2026-12-10) |
| [uncertainty.md](model/uncertainty.md) | The bootstrap, and the test with fake restrictions that widens its ranges. | How sure we are of *b*; Is the range as wide as it should be? Test with fake restrictions |
| [check-day-before.md](model/check-day-before.md) | The warning check and the test of its range. | Warning check: the day before a restriction; Is the range of the day before as wide as it should be? |
| [check-squares.md](model/check-squares.md) | Does *b* change if the weather can bend? | Check with the squares of the weather |
| [check-forecasts.md](model/check-forecasts.md) | Does *b* change if the model also sees a forecast with emissions and chemistry? | Check with the forecasts of Copernicus |
| [check-network.md](model/check-network.md) | Tried on SIMULATED pollution and replaced by the squares of the weather. Kept as a record. | Check with a small neural network (tried, not used) |
| [final-test.md](model/final-test.md) | What is computed on the locked test set, opened once. | The final test (on the locked test set, opened once); How the code does it |
| [writeup.md](model/writeup.md) | What is left to do, the results, what goes in the two pages, when a check is close, the limits to state, and the extras not done. | What is left to do; The results; What goes in the writeup (two pages); When a check is close; Limits to state in the writeup (found in the audit of 2026-12-09); Extras not done; How the PDF is made |
| [code-and-results.md](model/code-and-results.md) | Which file does what, and how each run is saved. | Where the code is; Saving the result |
| [closed-questions.md](model/closed-questions.md) | The points of the reviews and audits, with where each decision is written. | Questions from the review of 2026-12-09 (all decided); Questions from the audit of 2026-12-09 (all decided); Points from the independent review of 2026-12-18 |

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
about the coming pollution than our model does (see ["When *b* is an effect"](model/meaning-of-b.md)).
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
     ["Winter baseline and same-day comparison"](model/columns.md)). Strictly, both belong to the
     instrument: a station whose instrument was replaced has one pair for
     each;
   - the day's **weather**: each weather variable has its own weight *w*,
     plus one extra weight for *station altitude × boundary layer height*.
     Eight variables are reconstructed (ERA5). For four of them (temperature,
     wind, rain, humidity) a second variable says how different the weather
     measured near the station was from the reconstructed one
     (see ["Weather variables"](model/data.md));
   - the **calendar** (months, weeks or seasons, heating season, Sunday or
     public holiday, Saturday): each has its own weight *g*; which ones was decided by
     the contest, won by the four seasons with the heating season (see ["Calendar and past days"](model/columns.md));
   - the **school closures and New Year's Day**: four yes/no (the Christmas
     break, the summer break, the other school closures, 1 January), each
     with its own weight *g*, the same in every combination of the contest
     (decided by the student on 2026-12-18; see ["School closures and New
     Year's Day"](model/columns.md));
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
| *w*, one per weather variable (8 reconstructed, 4 measured near the station), plus one for altitude × boundary layer height | How much that variable raises or lowers pollution; the extra one says how that of the boundary layer changes with altitude |
| *g*, one per calendar term (6: three for the seasons, the heating season, Sunday or public holiday, Saturday) | How much that part of the calendar raises or lowers pollution |
| *g*, four more: Christmas break, summer break, other school closures, 1 January | How much pollution changes on those days, on top of the rest of the calendar |
| *c*, one for each of the past seven days and one for the week before (8; 16 in the PM2.5 and NO₂ models, which also see past PM10) | How much of the previous days' pollution carries over to today |
| *h* | How much a whole-day public transport strike changes pollution |
| *k* | The trend: how much pollution changes in one year |
| *e* | How different the extraordinary period (COVID-19 state of emergency) was |
| *b* | **The effect of the restriction**, on one condition: see ["When *b* is an effect"](model/meaning-of-b.md). As a percentage: (10^b − 1) × 100 |
| *σ* (2: October to March, April to September) | How much days vary even when everything else is the same |

In all: **219 parameters for PM10, 157 for PM2.5 and 221 for NO₂**, found on
102,256, 55,581 and 101,379 rows of 83, 50 and 88 stations (one row is one station
on one day). The table was brought up to date on 2026-12-20, after the audit: it
still had the choices open before the contest. The model did not change.

## How we find the parameters

We climb the score (log₁₀ likelihood) on the training days (2021-07-01 to
2025-06-30, see `locked-test-set.json`). For a Normal, the parameters that
raise the score the most are the same ones that make the squared errors
smallest, so they can also be found with a formula. Because there are two
values of *σ*, errors in the half-year with the larger *σ* count a little
less: we fit, measure the two *σ*, fit again with those, and repeat until
nothing changes. The contest and the reference model do the same.
