# What *b* means

When *b* can be called the effect of the restrictions, and how it is compared with the student's guesses. Part of the plan: the index is in [MODEL.md](../MODEL.md).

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
one more check, never in place of the main model (see ["Check with the forecasts
of Copernicus"](check-forecasts.md)).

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
