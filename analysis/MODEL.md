# The model

Chosen by the student on 2026-12-09 (option 1: a Normal on the logarithm,
with the restriction in the model). Written before any code and before
downloading any data.

## The question

On days with anti-smog restrictions, is the daily mean of PM10 and of NO₂
lower than the weather and the previous day's pollution predict? By how much,
as a percentage?

## The story

There are three separate models with the same story: one for PM10, one for
PM2.5 (added by the student on 2026-12-09: the finest particles, the most
harmful to health and the main product of burning wood) and one for NO₂. For each monitoring station *s* and each day *t*:

1. Take the pollutant's daily mean and its base-10 logarithm: *y(s, t)*. This
   turns every effect into a percentage.
2. The expected value of *y(s, t)* is the sum of four parts:
   - the station's **baseline**, *a(s)*: how polluted it usually is;
   - the day's **weather**: each weather variable has its own weight *w*;
   - **yesterday's pollution**, *y(s, t−1)*, with weight *c*;
   - the **restriction**: *P(s, t)* is 1 if a restriction is active that day
     in the station's municipality, and 0 otherwise. Its weight is *b*.
3. The actual value is the expected value plus random noise that follows a
   Normal with mean 0 and standard deviation *σ*.

In one line:

y(s, t) ~ Normal( a(s) + Σ w·weather(s, t) + c·y(s, t−1) + b·P(s, t) ,  σ )

## The parameters, in words

| Parameter | What it means |
| --- | --- |
| *a(s)*, one per station | The station's baseline |
| *w*, one per weather variable | How much that variable raises or lowers pollution |
| *c* | How much of yesterday's pollution carries over to today |
| *b* | **The effect of the restriction.** As a percentage: (10^b − 1) × 100 |
| *σ* | How much days vary even when everything else is the same |

## How we find the parameters

We climb the score (log₁₀ likelihood) on the training days (2021-07-01 to
2025-06-30, see `locked-test-set.json`). For a Normal, the parameters that
raise the score the most are the same ones that make the squared errors
smallest, so they can also be found with a formula.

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

## Weather data

Decided by the student on 2026-12-09: the main source is a weather
reanalysis (ERA5 from Copernicus, a reconstruction of past weather on a grid
of about 10–25 km), taken at each station's location. As a check, for the
stations that also measure weather on site, we estimate *b* again with the
on-site weather. If the two estimates are close, the reanalysis is good
enough.

## Months

Decided by the student on 2026-12-09: all months of the year. Mild days also
happen in winter, and the model can only learn how temperature and the other
weather variables work if it sees their whole range. Restrictions only happen
in the cold season, so *b* is learned from those months; the summer days help
with the station baselines and the weather weights.

## Calendar parameters: chosen by a contest

Decided by the student on 2026-12-09. Pollution also depends on the calendar
(heating, traffic, sunlight, farming). Four candidate models add different
calendar parameters to the story above; all four include a yes/no for
"Sunday or public holiday" (the student's idea: less heavy traffic).

| Candidate | Calendar parameters | How many |
| --- | --- | --- |
| A | months + Sunday/holiday | 12 + 1 |
| B | months + heating season + Sunday/holiday | 12 + 1 + 1 |
| C | weeks of the year + Sunday/holiday | 52 + 1 |
| D | seasons + heating season + Sunday/holiday | 4 + 1 + 1 |

- **Heating season**: yes from 15 October to 15 April (the legal heating
  period for most of the Po Valley), no otherwise. It splits October and April
  at the right day.
- **Seasons**: meteorological seasons (winter = December to February, spring
  = March to May, summer = June to August, autumn = September to November).

**The contest.** Each candidate is fitted on the seasons 2021-22 to 2023-24,
and scored on the 2024-25 season, which none of them has seen. The candidate
with the highest score wins and is fitted again on all four training seasons.
The locked test set (2025-26) is not used for this. We keep the contest to
these four, because with many candidates one can win by luck.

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
work (the average of 350° and 10° is not 180°).

Some of these move together (high pressure often comes with a low boundary
layer), so the model can't cleanly split the credit between them. This does
not spoil *b*, but the writeup should not read meaning into each weather
weight on its own.

Still to check when downloading: whether Open-Meteo provides the past
boundary layer height; if not, it comes straight from Copernicus (free
account, to be created by the student).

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

## Data cleaning rules

Decided by the student on 2026-12-09, before downloading any data. The same
rules apply to training data and to the locked test set.

- One row is one station on one day. A row is "missing" when that station has
  no valid daily value that day; other stations are not affected.
- Values flagged as not valid by the EEA are dropped.
- Negative values are dropped.
- A daily mean made from hourly values (as for NO₂) counts only if at least
  18 of the 24 hours are present (the European 75% rule).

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

## Past days: a second round of the contest

Decided by the student on 2026-12-09. Restrictions switch on after several
polluted days, so the model sees more than yesterday. Two versions compete,
each using the calendar candidate that won the first round:

| Version | Past pollution in the model | How many weights |
| --- | --- | --- |
| Four days | each of the last 4 days, one by one | 4 |
| Seven days + week before (the student's idea) | each of the last 7 days, one by one, plus the mean of the 7 days before those | 8 |

Rules, the same for both, so that the two scores are compared on exactly the
same rows:

- a row is used only if its station has all of the last 7 days, and at least
  4 of the 7 days before those;
- both versions are fitted on the seasons 2021-22 to 2023-24 and scored on
  2024-25; the higher score wins, and the winner is fitted again on all four
  training seasons.

## Still to decide

- Possible extra: whether the effect of a restriction changes with how many
  days it has been active (for example one weight for its first days and one
  for later days).
- To discuss when we read the results: because the model uses past days'
  pollution, *b* is the effect on a single day. If a restriction lasts several
  days, the effect builds up and ends up larger than *b*.
