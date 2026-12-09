# AI notes

AI tool: Claude Code (Claude Opus 5.5).

## 2026-12-08
- AI: read the project instructions (AGENTS.md, AI-POLICY.md, README.md) and the example app. Changed no code.
- Student: chose three topics they care about: food waste in Italy/Europe, OpenStreetMap contributions in Italy, air pollution in the Po Valley. Asked the AI for one question idea per topic.
- AI: suggested one possible question for each topic, with a possible data source and model. The student will pick one.
- Student: asked for help understanding how to form a good question.
- AI: explained a recipe for a good question (repeated unit, measurable outcome, uncertainty) and how the type of outcome (yes/no, count, number) points to a course distribution, with examples from the three topics.
- Student: chose air pollution in the Po Valley and proposed their own question: what effect do anti-smog measures (traffic limits, bans on wood/pellet heating) have on pollution, after accounting for weather?
- AI: explained that measures switch on *because* pollution is already high, which can hide or flip their effect, and offered three ways to study it. Data on when measures were active is not yet verified.
- Student: pointed out that measures must be told apart by type and by place (region, provincial capitals, population density), and that slow changes such as more electric and plug-in hybrid cars matter across years. Asked why the model should predict only one pollutant.
- AI: searched the web for a structured list of measure days. Found Arpae Emilia-Romagna's archive of bulletins (PDF, one page per season) and Lombardy's InfoAria status page; no ready-made dataset yet. Explained the one-pollutant choice, what changes from year to year, and that Lombardy's level-1 measures switch on as one package (traffic + wood heating + manure spreading), so their effects can't be separated.
- Student: noted they never proposed using same-day NO2 as an input (correct: the AI's warning was pre-emptive). Found that the AI's word "misure" was ambiguous (restrictions vs. measurements). Asked for a project that is actually useful to someone, not only a starting exercise.
- AI: from now on says "provvedimenti" for restrictions and "misurazioni" for measurements. Suggested three framings of the question with a clear user for each.
- Student: decided to submit a PDF writeup, not a website. Chose framing 2 (do the anti-smog restrictions work, and by how much?), reasoning that it is the foundation for framing 1 (forecast-based activation only makes sense if restrictions work).
- AI: agreed with the reasoning, read the writeup template, and listed the next decisions (area, pollutant, guess, locked test set).

## 2026-12-09
- Student: wants to study the whole Po Valley basin.
- AI: searched for each region's history of restrictions. Piedmont: Arpa Piemonte publishes a history of traffic-light levels per municipality since 1 March 2021. Emilia-Romagna: archived PDF bulletins per season. Veneto: bulletin per municipality, no archive found yet; restrictions are decided by each municipality. Lombardy: no archive found. Pollutant data for all regions: EEA download service (license still to check). Suggested a pooled model (each station its own baseline, one shared weight for "restriction active") and three scope options.
- Student: likes option 1 (whole basin, provincial capitals, step by step) but asked why option 2 (all municipalities) is more than "just more rows".
- AI: explained that PM10 is measured at stations, not municipalities, so many municipalities would share one station's numbers (repeated rows make the model overconfident), and that nearby stations on the same day carry similar information. Admitted the earlier warning was overstated: using all stations (not all municipalities) is a reasonable middle option.
- Student: decided the scope: the whole Po Valley basin, using all monitoring stations in areas with restrictions (one row = one station on one day), added region by region starting from Piedmont.
- AI: listed the next decision (which pollutant) with three options.
- Student: chose both pollutants, as two separate models with the same recipe: PM10 is the main question, NO2 the comparison (traffic). Asked whether the locked test set should be a subset of stations.
- AI: explained three ways to lock a test set (some stations, the last season, a whole region) and why random days don't work (neighbouring days are too similar).
- Student: chose the last full season (2025-26) as the locked test set, for all stations.
- AI: wrote the rule in `analysis/locked-test-set.json` before downloading any data: train on 2021-07-01 to 2025-06-30 (four seasons), lock 2025-07-01 to 2026-06-30, leave out the incomplete seasons before and after.
- Student: wrote their guess before seeing any data (exact words): "Sono sicuro al 75% che la massima del PM10, nei giorni con provvedimenti, si discosti al massimo del 15% al netto del meteo. Sono sicuro al 65% che la media del NO2, nei giorni con provvedimenti, scenda al massimo del 20% al netto del meteo."
- AI: pointed out that PM10 is usually reported as one value per day (the daily mean), so "the maximum" may not exist in the data, and that "at most 15% / 20%" includes no change at all. Offered clearer wordings; the student will pick.
- Student: fixed their final guess (before seeing any data). PM10: 75% sure that the daily mean on days with restrictions is between −15% and +15% of what weather and previous days predict. NO2: 65% sure that the daily mean on days with restrictions goes down by 0% to 20% (no rise, and a fall of at most 20%).
- AI: offered three options for the model (its story and parameters); the student will pick.
- Student: said they are confident the project fits in 2 pages; thought weather data comes with the air-quality stations; asked why the AI suggested percentages instead of µg/m³.
- AI: explained the real reasons for the logarithm (restrictions and wind change pollution by a share, not a fixed amount; PM10 has a few very high days that a plain Normal fits badly; the student's guess is in %). Explained that the EEA pollutant data has no weather, and that only some stations measure weather, so weather needs a source of its own (to be chosen).
- Student: chose model option 1 (Normal on the log10 of the daily mean, with a "restriction active" term), convinced by the percentage argument.
- AI: wrote the model's story and parameters in `analysis/MODELLO.md` before any code, with the open choices listed. Offered three options for the weather data source.
- Student: asked to translate the model file into English (the writeup will be in English). Proposed that stations measuring weather on site should "count more".
- AI: translated `analysis/MODELLO.md` to `analysis/MODEL.md` (English) and removed the Italian copy. Explained the project is not a git repository and the instructions do not require one. Suggested using the stations with on-site weather as a check on the main weather source, rather than weighting them.
- Student: chose the weather source: ERA5 reanalysis as the main source, plus the stations with on-site weather as a check. Asked to start using git, to publish the project on GitHub later.
- AI: ran `git init` (local only, nothing published, no commit yet) and added Python folders to `.gitignore`. Recorded the weather choice in `analysis/MODEL.md`. Advised on what to publish on GitHub.
- Student: approved the first commit. Chose to use all months of the year (option 3), arguing that mild winter days look like days outside the heating season, and that more days may help the model learn patterns.
- AI: excluded the course's starter files from git in `.gitignore` (they stay in the folder), recorded the months choice in `analysis/MODEL.md`, and made the first commit. Raised the question of a "heating season" yes/no in the model.
- AI: suggested choosing between calendar options by comparing their score on a validation season (2024-25) inside the training data, without opening the locked test set.
- Student: proposed more calendar detail: one parameter per week (52); or months plus a yes/no for public holidays and one for Sundays (less heavy traffic); and asked about 3-hour periods within the day (noting the data is daily). Concerned that whole months are too coarse at the edges of seasons (October, April).
- AI: explained that many rows do not mean many independent weeks (all stations share the same weather in a given week); that 3-hour parameters don't fit daily data; and that the heating-season yes/no splits October and April exactly. Suggested putting a few candidate models into the validation-season comparison.
- Student: agreed to the contest and added a fourth candidate of their own: seasons + heating season + Sunday/holiday (no months or weeks, a third of the parameters of months).
- AI: wrote the four candidates (A–D) and the contest rule in `analysis/MODEL.md`. Chose meteorological seasons (December–February = winter, etc.) as the definition of seasons. Offered options for what counts as an "active restriction".
- Student: chose one weight for any active restriction level as the main answer, plus one weight per region as an extra if the data allows.
- AI: recorded this in `analysis/MODEL.md` and offered options for the weather variables.
- Student: chose six weather variables (temperature, wind, rain, boundary layer height, humidity, pressure). Proposed adding public transport strike days (about one a month in Milan) as a traffic factor.
- AI: recorded the weather variables in `analysis/MODEL.md`. Explained that strike days are unrelated to restriction days, so leaving them out does not bias *b*, and offered options for including them.
- Student: chose to add a strike yes/no if an orderly record exists (noting there are far fewer transport companies than municipalities), with leaving strikes out as the fallback. Liked the separate "NO2 in Milan on strike days" question as an idea for later.
- AI: recorded this in `analysis/MODEL.md`. The model plan is now complete.
