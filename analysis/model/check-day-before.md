# Check: the day before a restriction

The warning check and the test of its range. Part of the plan: the index is in [MODEL.md](../MODEL.md).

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
