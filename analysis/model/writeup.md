# The writeup

What goes in the two pages, the limits to state, and the extras not done. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## What is left to do

Written on 2026-12-20, before *b* and the test were opened. Everything must be
submitted that evening. Every choice needed before opening them is made.

1. **Open *b*: done** on 2026-12-20 at 14:27, with the check with the forecasts.
   See "The results".
2. **Final test: done**, once, on 2026-12-20 at 14:42. See "The final test" under
   "The results". From now on the model does not change because of what it showed.
3. **The two figures and the PDF:** first draft made on 2026-12-20, in
   `writeup/writeup.pdf` (two pages, 11 pt, the sections of the course's template);
   the student read it and asked for corrections, made on the same day. See "How the PDF is made".
4. **The rest of the submission** (`README.md`, "What you submit"): a thumbnail 16:9,
   at least 640 × 360; a video of 60 seconds at most (not for who is under 18); a
   short text on how AI was used, from `AI-NOTES.md`.
5. **GitHub:** the student pushed the commits up to the opening of *b* on
   2026-12-20; ask before pushing the later ones.

## The results

Opened on 2026-12-20 at 14:27, at the student's word. Before opening, checked that
nothing had to be computed again: the three data files have the same fingerprints as
in the saved run, and the code of the model had not changed (only a comment in
`results.py`). The numbers come from `fit-2026-12-19-1501-1c135bf.json` and
`forecasts-2026-12-20-1415-b4fdec0.json`.

| | PM10 | PM2.5 | NO₂ |
| --- | --- | --- | --- |
| ***b*, the answer** | **+1.4%** | **0.0%** | **−3.1%** |
| range of the writeup (widened) | −2.7% to +6.5% | −5.3% to +6.0% | −4.8% to −1.1% |
| which sentence | contains zero: cannot tell | contains zero: cannot tell | whole range below zero |
| falls made unlikely (same condition) | over 2.7% | over 5.3% | over 4.8% |
| the student's guess | all inside | partly inside | all inside |
| rows | 102,256 | 55,581 | 101,379 |

The checks (ranges not widened; "close" is less than 1 point from *b*):

| Check | PM10 | PM2.5 | NO₂ |
| --- | --- | --- | --- |
| same-day model | +2.6%, not close (1.2 points) | +0.6%, close | −1.8% (−3.3% to −0.4%), not close (1.2 points) |
| only reconstructed weather | +1.8%, close | +0.3%, close | −2.9%, close |
| only days with all the measured weather | +0.9%, close | +0.1%, close | −2.7%, close |
| floor of 0.37 | +1.7%, close | +0.2%, close | −3.2%, close |
| without the new instruments | +1.4%, close | +0.1%, close | no new instruments |
| windows of 7, 14, 28 days | same *b*, ranges almost the same | the same | the same |
| squares of the weather | +2.4%, cannot tell (close from 2.35 points) | +2.1%, **different** (2.1 points) | −1.8% (−3.6% to +0.2%), **different** (1.3 points) |
| Copernicus forecasts | +0.8%, cannot tell (close from 2.07 points) | −1.1%, cannot tell (close from 2.72 points) | −3.3%, close |
| do they help to predict / are they higher with *P*? | yes / no | yes / no | yes / no |
| warning check, the day before | +4.6% (−1.8% to +11.4%), no alarm | +1.2% (−5.8% to +8.9%), no alarm | −2.2% (−4.7% to +0.4%), no alarm |

What the rules written before say about them:

- **NO₂ is the only one with a fall, and it is not solid in every check.** If the
  weather can bend, *b* goes from −3.1% to −1.8% and its range reaches zero; the
  same-day model also gives −1.8%, with the range still below zero. The main model
  stays the answer, and the writeup gives both numbers next to it.
- **Copernicus:** one of the two questions is "no" for all three, so the writeup says
  that we could not show that these forecasts add something that moves *b*, and that
  the check says little about Arpa's forecasts, also for NO₂ where the verdict is
  "close".
- **Warning check:** no signal, but with ranges this wide a shift of *b* by a few
  points is still possible.

### The final test

Opened once, on 2026-12-20 at 14:42, with committed code (`6716c6d`); the numbers are
in `final-test-2026-12-20-1442-6716c6d.json`. It checks the predictions and the
calibration, not *b*. Scores are compared only within one pollutant.

| | PM10 | PM2.5 | NO₂ |
| --- | --- | --- | --- |
| rows, stations | 24,652, 83 | 13,591, 50 | 25,443, 88 |
| **score on the test year** | **0.204** | **0.147** | **0.399** |
| score on training | 0.200 | 0.152 | 0.388 |
| score of the simpler reference model on the test year | 0.160 | 0.098 | 0.328 |
| spread of the errors, log₁₀ (as a factor) | 0.155 (× or ÷ 1.43) | 0.174 (1.49) | 0.097 (1.25) |
| mean error, log₁₀ | +0.007 | +0.007 | −0.001 |

| Threshold (µg/m³) | Days over | Average gap | A perfect model stays under (95 times out of 100) | What the groups show |
| --- | --- | --- | --- | --- |
| PM10 over 50 (Figure 2) | 4.4% | **0.028** | 0.044 | calibrated, as far as this test can see |
| PM10 over 45 | 7.0% | 0.061 | 0.043 | underconfident: 55% predicted, 67% happened |
| PM2.5 over 25 | 15.4% | 0.083 | 0.029 | underconfident: 55% predicted, 71% happened |
| PM2.5 over 15 | 33.1% | 0.074 | 0.020 | underconfident: 55% predicted, 65% happened |
| NO₂ over 50 | 0.6% | 0.131 | 0.029 | overconfident: 14% predicted, 1% happened |
| NO₂ over 25 | 20.9% | 0.044 | 0.019 | underconfident: 85% predicted, 93% happened |

October to March gives almost the same gaps as the whole year (0.028, 0.061, 0.084,
0.071, 0.133, 0.045). April to September: 0.002, 0.004, 0.007, 0.099, 0.001, 0.057, but
all except the fourth and the last come from one group only, so they say little. The
limits of the perfect model are those of the audit of 2026-12-20, simulated on the rows
of 2024-25.

- **The predictions hold on a year never seen:** the scores are close to those of
  training, higher for PM10 and NO₂ and a little lower for PM2.5.
- **The calendar and the less obvious weather help:** on the test year the main model
  gives the real values a probability density about 11% (PM10), 12% (PM2.5) and 18%
  (NO₂) higher than the reference model, as a typical (geometric) mean over the rows.
- **The chances of going over a threshold are good only for PM10 over 50.** That
  threshold was chosen for Figure 2 on 2026-12-10, before any result, and it is also the
  one that came out best: the writeup must say so and give the other five next to it.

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
  - for each pollutant, the falls that the data make unlikely (until 2026-12-20
    "rule out", too strong for a 95% range; larger than the low
    end of the widened range), with the condition of ["When *b* is an effect"](meaning-of-b.md):
    if the forecast pushes *b* upwards, the real fall can be larger;
  - the falls that the data could see 8 times out of 10 (whole widened range
    below zero): at least about **7% for PM10, 8% for PM2.5 and 3% for NO₂**,
    worked out from the fake restrictions only, so approximate. A real fall of
    3% would be seen about 21%, 17% and 87% of the time.
- **What to write for each result** (decided by the student on 2026-12-20, before
  anyone had opened *b*; the same rule for the three pollutants):
  - *whole widened range below zero:* on days with restrictions pollution was X%
    lower; it is an effect of the restrictions only if the forecast that switched
    them on knew no more than our model;
  - *the range contains zero:* the data are not enough to tell; this does not mean
    that restrictions do nothing;
  - *whole widened range above zero:* on days with restrictions pollution was X%
    higher than the model expected. It does not mean that restrictions pollute:
    they start when smog is forecast. The model already takes weather, season and
    past days into account, so this number probably shows how much the forecast
    knew in addition; to separate the two, the regions' own forecasts are needed.
    (The first proposal, "this method cannot measure the effect", was too
    pessimistic for the student.)
- **6 January 2023 in Piedmont** (decided by the student on 2026-12-20): the table
  of the school closures does not have it inside the Christmas break, by mistake.
  It stays as it is, with one line here: the day is already counted as a holiday,
  had no restrictions, and moves *b* by about 0.01 points.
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

**Pieces the course's template asks for** (found by the audit of 2026-12-20; to
be added to the list above):

- the student's question first ("do they work, and by how much?"), then what *b*
  measures; and who would care about the answer;
- how many rows the test has, and the date it was opened;
- next to the test: the rule that Piedmont changed on 2025-09-26, the data of 2026
  that are not verified yet, the holes filled from the two regional agencies;
- "what would change your mind": for example, the archive of the forecasts of
  Arpae and Arpa Piemonte;
- the average gap explained in one line; the guess on PM2.5 in its final version;
- the credits asked for by the EEA, Arpa Piemonte, Arpae, Open-Meteo, Copernicus
  and ISTAT.

**If it does not fit in two pages**, the audit proposes to move to GitHub, in
this order (the student decides when the draft is there): the ranges with 7, 14
and 28 days; the 0.37 floor; the line on the neural networks; the two checks on
the measured weather; the calibration by half-year; the details of the extras not
done. And to put the checks in one small table instead of one line each.

## When a check is close

Decided by the student on 2026-12-20, before anyone had opened *b* (not chosen: 2
points; only the numbers). Five checks compute *b* again with one thing changed:
the same-day model, only the reconstructed weather, only the days with all the
measured weather, the floor of 0.37, without the new instruments. The writeup
calls such a *b* **close** to the main one only if the two are less than **1
percentage point** apart, the margin the student chose on 2026-12-14 for the other
comparisons. A check that is not close does not make the main *b* wrong: the
writeup gives the difference in points and does not say that nothing changes.
The squares of the weather and the Copernicus forecasts keep their own verdicts.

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
  condition (see ["When *b* is an effect"](meaning-of-b.md)).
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
  model (see ["School closures and New Year's Day"](columns.md)).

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

## How the PDF is made

Decided by the student on 2026-12-20: in LaTeX, in a chat of its own, with the
draft written last, after the results. A PDF inside the project opens in the
app's browser pane, next to the chat, where the student can read it and give
feedback.

**Tectonic** (the student's choice on 2026-12-20: inside the venv, not from
Homebrew): version 0.17.0 from its official GitHub page, fingerprint checked, in
`.venv/bin/tectonic`. It is not a Python package, so if the venv is made again it has
to be put back. Its LaTeX packages are in the venv too:

    TECTONIC_CACHE_DIR="$PWD/.venv/tectonic-cache" .venv/bin/tectonic writeup/NAME.tex

The figures and the numbers of the results come from the saved runs, with
`.venv/bin/python -I analysis/figures.py`; run it before Tectonic if it changes. In the
template "The test" comes before "Results", so in the PDF the calibration is Figure 1 and
*b* is Figure 2. Moved to GitHub only, because of the two pages: the calibration by
half-year, the ranges with 7, 14 and 28 days, the neural networks, the chances of seeing a
fall of 3%, and the smallest margins that would have given "close". After the student's
corrections of 2026-12-20, also: the average gap of each of the five other limits (the PDF
gives the lowest and the highest), the floor of 1 µg/m³ and its check (it is one of the
"smaller changes"), the ranges of the day before for PM2.5 and NO₂, the verdicts of the
Copernicus check.

For the corrections, `.venv/bin/python -I analysis/number_lines.py` makes
`writeup/writeup-lines.pdf` (not in git): the same pages, with a number beside each line
in the margins (the student's idea). Run it again after each build. The PDF to submit is
`writeup/writeup.pdf`.

Tried with a test page: the PDF opens in the app's browser pane, accents, µg/m³ and
tables are right. The pane does not update by itself: the PDF must be opened again after
each build. The character "₂" is missing from the font: write `$\mathrm{NO_2}$`.
