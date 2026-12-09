# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

## Planned (checked, not downloaded yet)

| Data | Where it comes from | License |
| --- | --- | --- |
| Daily PM10, PM2.5 and NO₂ at each monitoring station, with station type and coordinates | European Environment Agency (EEA), Air Quality Download Service: https://eeadmz1-downloads-api-appservice.azurewebsites.net/swagger/index.html (verified "E1a" data up to 2025; unverified "E2a" data for 2026) | CC BY 4.0, credit the EEA: https://www.eea.europa.eu/en/legal-notice |
| Weather (ERA5 reanalysis, about 25 km grid, hourly) | Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api | CC BY 4.0, "Weather data by Open-Meteo.com": https://open-meteo.com/en/licence. The underlying ERA5 data also needs credit to the Copernicus Climate Change Service (C3S) |
| Anti-smog traffic-light levels per municipality and day, Piedmont (tab "Storico dei livelli": date range and CSV export; about 1.1 million rows) | Arpa Piemonte: https://www.arpa.piemonte.it/rischi_naturali/snippets_arpa/livelli_semaforo/ (found by the student) | Not stated on the page; to check in Arpa Piemonte's legal notes |
| Measured air quality (and possibly on-site weather) at Piedmont's stations, for the check | Regione Piemonte, "Accesso ai dati misurati": https://aria.ambiente.piemonte.it/qualita-aria/dati (at most 365 days per request) | To check (the older AriaWEB service was listed as CC BY 4.0 on dati.piemonte.it) |
| RespiriAmo emergency measures, 14 municipalities around Pordenone | Comune di Pordenone: https://www.comune.pordenone.it/it/argomenti/aria/respiriamo (the archive of activation and revocation notices exists under /respiriamo/avvisi/archivio/ but asked for a login on 2026-12-09) | To check |
| Restriction bulletins per province, Emilia-Romagna (one PDF per bulletin; seasons 2020-21 to now, checked on 2026-12-09; older seasons only as scattered copies on municipal sites) | Arpae Emilia-Romagna archive: https://www.arpae.it/it/temi-ambientali/aria/liberiamo-laria/bollettino-misure-emergenziali/archivio-bollettini-emergenziali | Not stated on the page; to check |
| PM10 alert levels per area, Veneto (bulletin Monday, Wednesday and Friday, 1 October to 30 April; a PDF maps each municipality to its area) | ARPAV: https://www.arpa.veneto.it/dati-ambientali/bollettini/aria/bollettino-livelli-di-allerta-pm10 (a "levels by area and date" section showed no data; no archive or download found on 2026-12-09) | Not stated on the page; to check |
| Lombardy's activations rebuilt from the rules, 2018-2024 (method only, no data published; for comparison) | Cittadini per l'aria, 13 Dec 2025: https://www.cittadiniperlaria.org/le-misure-temporanee-per-il-miglioramento-della-qualita-dellaria-in-lombardia-una-falsa-promessa-di-tutela/ | Not stated; cite only |
| Earlier study of temporary traffic bans in the Milan area (pollution did not change significantly during bans) | Panminerva Medica 2020;62(4):252-9: https://pmc.ncbi.nlm.nih.gov/articles/PMC7799104/ | Cite only |
| Rules of the temporary measures, Lombardy (per province, 1 October to 31 March) | Regione Lombardia: https://www.regione.lombardia.it/wps/portal/istituzionale/HP/aria/misure-temporanee (rules only; no archive of activations found on 2026-12-09; the Info Aria application not checked yet). The regional resolutions with the rules in force in each season are still to be found | To check |
| Municipal boundaries, to link each station to its municipality | ISTAT, "Confini delle unità amministrative a fini statistici" (exact link to confirm before downloading) | To check |
| Climate zone of each municipality and legal heating periods | DPR 412/1993 (zones) and DPR 74/2013 (periods), official texts on Normattiva (exact links to confirm) | Italian law, public |
| Official list of municipalities, to check the station data's municipality names | ISTAT, "Elenco dei comuni italiani" (exact link to confirm before downloading) | To check |
| Patron saints' days of municipalities with a station | Each municipality's official website, or else its Italian Wikipedia page (one link per date, kept with the list of dates) | Facts; Wikipedia text is CC BY-SA 4.0 |
| Daily limit values and guidelines (EU today, EU from 2030, WHO 2021) used as calibration thresholds | EEA, benchmark analysis of Directive (EU) 2024/2881: https://www.eea.europa.eu/en/analysis/publications/air-quality-status-report-2025/benchmark-analysis-against-the-standards-in-the-revised-directive-eu-2024-2881 | CC BY 4.0 (EEA) |
| Transport strikes in Italy (since December 2017) | Ministero delle Infrastrutture e dei Trasporti, open data: https://dati.mit.gov.it/catalog/dataset/scioperi-dei-trasporti | CC BY 4.0 |

## Used

| Data | Where it came from | License |
| --- | --- | --- |
| (none yet) | | |
