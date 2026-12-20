# Check: the squares of the weather

Does *b* change if the weather can bend? Part of the plan: the index is in [MODEL.md](../MODEL.md).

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
chosen for the networks (see ["Check with a small neural network"](check-network.md)): the same bootstrap copies for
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
