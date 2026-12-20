# Closed questions

The points of the reviews and audits, with where each decision is written. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Questions from the review of 2026-12-09 (all decided)

1. ~~How sure we are of *b*~~: decided, see ["How sure we are of *b*"](uncertainty.md).
2. ~~What we compute on the locked test set~~: decided, see ["The final test"](final-test.md).
3. ~~What *P* means in small towns~~: decided, see ["Where only some bans
   apply"](restrictions-and-area.md).
4. ~~Which past-days version the first round uses~~: decided, the two
   rounds became one contest of 8 combinations (see ["Calendar and past days"](columns.md)).
5. ~~Which holidays count~~: decided, see "Holidays" in [columns.md](columns.md).
6. ~~Linking stations to municipalities~~: decided, see ["Which
   municipality each station is in"](restrictions-and-area.md).
7. ~~Heating season by climate zone~~: decided, see "Heating season" in [columns.md](columns.md).

## Questions from the audit of 2026-12-09 (all decided)

1. ~~Past PM10 in the PM2.5 and NO₂ models~~: decided, yes (see the
   story in [MODEL.md](../MODEL.md)).
2. ~~Values of zero or below the detection limit~~: decided, see ["Data
   cleaning rules"](data.md).
3. ~~A trend across the years~~: decided, see the story in [MODEL.md](../MODEL.md).
4. ~~Length of the bootstrap windows~~: decided, see ["How sure we are of
   *b*"](uncertainty.md).
5. ~~One σ for all months, or one per season~~: decided, two (see the
   story in [MODEL.md](../MODEL.md)).
6. ~~Calibration~~: decided, see ["The final test"](final-test.md).
7. ~~How the guesses are judged~~: decided, see ["Comparison with the
   student's guess"](meaning-of-b.md).
8. ~~Days when only part of a ban applies~~: decided, see ["Where only some
   bans apply"](restrictions-and-area.md).
9. ~~Which time zone defines "a day"~~: set, see ["Data cleaning rules"](data.md).
10. ~~What fits in two pages~~: decided, see ["What goes in the writeup"](writeup.md).
11. ~~Meteorological seasons~~: confirmed by the student on 2026-12-10.

Ideas for later, not decided:

- Whether the effect of a restriction changes with how many days it has been
  active (for example one weight for its first days and one for later days).
- Comparing traffic, background and industrial stations (the EEA labels each
  station's type): a traffic ban should show more at traffic stations.

## Points from the independent review of 2026-12-18

The report is `analysis/REVIEW-2026-12-18.md` (in Italian).

- ~~C1, the Christmas holidays~~: decided on 2026-12-18, four yes/no in the
  main model (see ["School closures and New Year's Day"](columns.md)).
- ~~C2, the sources of the method~~: decided on 2026-12-18, added to
  `SOURCES.md` with what was read of each.
- B2, the 150 tries that are not separate: on 2026-12-19 the student chose
  the widened range for all three pollutants, as the only one in the
  writeup, and the more careful words. The 150 moves stay as they are unless
  the student asks for the longer test with evenly spaced ones (see ["Is the
  range as wide as it should be?"](uncertainty.md)).
- ~~A1, the same-day check and the forecasts~~: decided on 2026-12-19, the
  sentence is corrected and "effect" is used only with its condition (see
  ["When *b* is an effect"](meaning-of-b.md)).
- ~~A2, the warning check sees little~~: decided on 2026-12-19, more careful
  words for its verdicts and for the limit on the forecasts (see ["Warning
  check"](check-day-before.md)).
- ~~B1, a range that contains zero~~: decided on 2026-12-19, two lines in the
  writeup (see ["What goes in the writeup"](writeup.md)).
- ~~B3, the locked test set checks the predictions, not *b*~~: decided on
  2026-12-19, one sentence in the writeup (see ["The final test"](final-test.md)).
- ~~B4, how the guesses are judged~~: decided on 2026-12-19, with the range
  and no share (see ["Comparison with the student's guess"](meaning-of-b.md)).
- ~~What to simplify (the network check)~~: decided on 2026-12-19, replaced
  by the squares of the weather; the networks are named in the writeup only if
  there is space (see ["Check with the squares of the weather"](check-squares.md)). With this, all
  the points to decide before the first fit are decided.
- Three smaller suggestions of the review are about the writing, so they wait
  for the PDF: one small table for the checks instead of one line each; the
  ranges with 7-, 14- and 28-day windows only on GitHub; a short page on GitHub
  with the final model.
