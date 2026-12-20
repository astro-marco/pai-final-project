# The restrictions and the area

What *P* = 1 means, and which regions, towns and stations are in. Part of the plan: the index is in [MODEL.md](../MODEL.md).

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
  2026-12-16**, see ["Extras not done"](writeup.md).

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
- **This extra was dropped by the student on 2026-12-16**, see ["Extras not
  done"](writeup.md).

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
and distort *b*. The term altitude × boundary layer height (see ["Weather
variables"](data.md)) is there to prevent this.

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
  2026-12-16**, see ["Extras not done"](writeup.md)). Lombardy publishes its rules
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
