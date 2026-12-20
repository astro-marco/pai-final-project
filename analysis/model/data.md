# The data

Weather, months, cleaning rules and public transport strikes. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Months

Decided by the student on 2026-12-09: all months of the year. Mild days also
happen in winter, and the model can only learn how temperature and the other
weather variables work if it sees their whole range. Restrictions only happen
in the cold season, so *b* is learned from those months; the summer days help
with the station baselines and the weather weights.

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
    "traffic ban" term is 0 (see ["Where only some bans apply"](restrictions-and-area.md));
- ~~whether Open-Meteo provides the past boundary layer height~~: yes, except
  from January to June 2024 (found on 2026-12-10, after the student asked).
  Those months come from the same ERA5 data at Copernicus, downloaded by the
  student. In November and December 2023, where we have both sources, all
  131,760 hourly values agree within the 5 m to which Open-Meteo rounds;
- ~~whether air pressure is the sea-level or the surface value~~: sea-level
  everywhere (set on 2026-12-10);
- ~~which time zone each source uses for its hours~~: checked on
  2026-12-11, see "What 'a day' is" in "Data cleaning rules";
- ~~whether the verified EEA data (E1a) for Italy up to mid-2025 is already
  published~~: it is, downloaded on 2026-12-10;
- ~~how often Emilia-Romagna's bulletins came out, and how much manual work it
  is to turn them, province by province, into a day-by-day record~~: done by
  `read_bulletins.py`;
- ~~the licenses still marked "To check" in `SOURCES.md`~~: none is left; where a
  site gives no license, `SOURCES.md` says so;
- ~~that every municipality has a climate zone, including towns created by
  mergers after 1993 (municipalities are taken from ISTAT's list at one
  fixed date)~~: all 90 stations have one (checked again on 2026-12-20).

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
- **The locked test year** (read on 2026-12-20, no pollution value read): 72
  strikes of 2025-26 concern our two regions; with the same rules 29 were left
  out and 43 are in `data/test-2025-26/strike-days.csv`.
- **Idea for later:** a small separate question, "how much does NO₂ rise in
  Milan on strike days?"
