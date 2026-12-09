# The model

Chosen by the student on 2026-12-09 (option 1: a Normal on the logarithm,
with the restriction in the model). Written before any code and before
downloading any data.

## The question

On days with anti-smog restrictions, is the daily mean of PM10 and of NO₂
lower than the weather and the previous day's pollution predict? By how much,
as a percentage?

## The story

There are two separate models with the same story: one for PM10 and one for
NO₂. For each monitoring station *s* and each day *t*:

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

## Still to decide

- Which weather variables to use.
- Whether to add a yes/no for "heating season", because the same weather may
  act differently when heating is on.
- What counts as an "active restriction": for example, whether orange and red
  levels share one weight or get one each.
- To discuss when we read the results: because the model uses yesterday's
  pollution, *b* is the effect of a single day. If a restriction lasts several
  days, the effect builds up and ends up larger than *b*.
