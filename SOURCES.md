# Sources

List every dataset and outside source here: its name, where you got it (a
link), and its license. Your agent should add to this as you go.

## Planned or downloaded (the table "Used" below says what we have)

| Data | Where it comes from | License |
| --- | --- | --- |
| Daily PM10, PM2.5 and NO₂ at each monitoring station, with station type and coordinates | European Environment Agency (EEA), Air Quality Download Service: https://eeadmz1-downloads-api-appservice.azurewebsites.net/swagger/index.html (verified "E1a" data up to 2025; unverified "E2a" data for 2026) | CC BY 4.0, credit the EEA: https://www.eea.europa.eu/en/legal-notice |
| Weather (ERA5 reanalysis, about 25 km grid, hourly) | Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api | CC BY 4.0, "Weather data by Open-Meteo.com": https://open-meteo.com/en/licence. The underlying ERA5 data also needs credit to the Copernicus Climate Change Service (C3S) |
| Anti-smog traffic-light levels per municipality and day, Piedmont (tab "Storico dei livelli": date range and CSV export; about 1.1 million rows) | Arpa Piemonte: https://www.arpa.piemonte.it/rischi_naturali/snippets_arpa/livelli_semaforo/ (found by the student) | CC BY 4.0, credit "Fonte: Arpa Piemonte - www.arpa.piemonte.it": https://www.arpa.piemonte.it/note-legali (checked on 2026-12-10) |
| Measured air quality (and possibly on-site weather) at Piedmont's stations, for the check | Regione Piemonte, "Accesso ai dati misurati": https://aria.ambiente.piemonte.it/qualita-aria/dati (at most 365 days per request) | To check (the older AriaWEB service was listed as CC BY 4.0 on dati.piemonte.it) |
| RespiriAmo emergency measures, 14 municipalities around Pordenone | Comune di Pordenone: https://www.comune.pordenone.it/it/argomenti/aria/respiriamo (the archive of activation and revocation notices exists under /respiriamo/avvisi/archivio/ but asked for a login on 2026-12-09) | To check |
| Restriction bulletins per province, Emilia-Romagna (one PDF per bulletin; seasons 2020-21 to now, checked on 2026-12-09; older seasons only as scattered copies on municipal sites) | Arpae Emilia-Romagna archive: https://www.arpae.it/it/temi-ambientali/aria/liberiamo-laria/bollettino-misure-emergenziali/archivio-bollettini-emergenziali | CC BY 4.0: https://www.arpae.it/it/note-legali-e-copyright (checked on 2026-12-10) |
| PM10 alert levels per area, Veneto (bulletin Monday, Wednesday and Friday, 1 October to 30 April; a PDF maps each municipality to its area) | ARPAV: https://www.arpa.veneto.it/dati-ambientali/bollettini/aria/bollettino-livelli-di-allerta-pm10 (a "levels by area and date" section showed no data; no archive or download found on 2026-12-09) | Not stated on the page; to check |
| Lombardy's activations rebuilt from the rules, 2018-2024 (method only, no data published; for comparison) | Cittadini per l'aria, 13 Dec 2025: https://www.cittadiniperlaria.org/le-misure-temporanee-per-il-miglioramento-della-qualita-dellaria-in-lombardia-una-falsa-promessa-di-tutela/ | Not stated; cite only |
| Earlier study of temporary traffic bans in the Milan area (pollution did not change significantly during bans) | Panminerva Medica 2020;62(4):252-9: https://pmc.ncbi.nlm.nih.gov/articles/PMC7799104/ | Cite only |
| Rules of the temporary measures, Lombardy (per province, 1 October to 31 March) | Regione Lombardia: https://www.regione.lombardia.it/wps/portal/istituzionale/HP/aria/misure-temporanee (rules only; no archive of activations found on 2026-12-09; the Info Aria application not checked yet). The regional resolutions with the rules in force in each season are still to be found | To check |
| Municipal boundaries, to check which municipality each station is in | ISTAT, "Confini delle unità amministrative a fini statistici": https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/ | CC BY 4.0: https://www.istat.it/note-legali/ (checked on 2026-12-10) |
| Climate zone of each municipality and legal heating periods | DPR 412/1993 (zones) and DPR 74/2013 (periods), official texts on Normattiva (exact links to confirm) | Italian law, public |
| Official list of municipalities, to check the station data's municipality names | ISTAT, "Elenco dei comuni italiani": https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv | CC BY 4.0 (checked on 2026-12-10) |
| Patron saints' days of municipalities with a station | Each municipality's official website, or else its Italian Wikipedia page (one link per date, kept with the list of dates) | Facts; Wikipedia text is CC BY-SA 4.0 |
| Daily limit values and guidelines (EU today, EU from 2030, WHO 2021) used as calibration thresholds | EEA, benchmark analysis of Directive (EU) 2024/2881: https://www.eea.europa.eu/en/analysis/publications/air-quality-status-report-2025/benchmark-analysis-against-the-standards-in-the-revised-directive-eu-2024-2881 | CC BY 4.0 (EEA) |
| Transport strikes in Italy (since December 2017) | Ministero delle Infrastrutture e dei Trasporti, open data: https://dati.mit.gov.it/catalog/dataset/scioperi-dei-trasporti | CC BY 4.0 |

## Used

| Data | Where it came from | License |
| --- | --- | --- |
| Verified hourly and daily PM10, PM2.5 and NO₂, all Italy, 16 June 2021 to 30 June 2025 (507 MB, downloaded on 2026-12-10) | European Environment Agency (EEA), Air Quality Download Service: https://eeadmz1-downloads-api-appservice.azurewebsites.net/swagger/index.html | CC BY 4.0, credit the EEA |
| Anti-smog levels per municipality and day, Piedmont (81 MB) | Arpa Piemonte: https://www.arpa.piemonte.it/rischi_naturali/semaforo.storico.json | CC BY 4.0, credit "Fonte: Arpa Piemonte - www.arpa.piemonte.it" |
| 330 restriction bulletins (PDF), Emilia-Romagna, seasons 2021-22 to 2024-25 | Arpae Emilia-Romagna archive: https://www.arpae.it/it/temi-ambientali/aria/liberiamo-laria/bollettino-misure-emergenziali/archivio-bollettini-emergenziali | CC BY 4.0 |
| Positions of the monitoring stations, Emilia-Romagna | Arpae open data: https://dati.arpae.it/explore/dataset/aria-stazioni-di-rilevamento-qualita-dell-aria-nella-regione-emilia-romagna/ | CC BY 4.0 |
| Air-quality zone of each municipality, Emilia-Romagna | Arpae open data: https://dati.arpae.it/explore/dataset/aria-zonizzazione-regionale/ | CC BY 4.0 |
| Positions of the monitoring stations, Piedmont | Regione Piemonte, Aria: https://aria.ambiente.piemonte.it/ | Not stated on the site (the national catalogue of geodata lists the regional network as CC BY 4.0; to confirm) |
| List of municipalities and their boundaries (1 January 2025) | ISTAT: https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv and https://www.istat.it/storage/cartografia/confini_amministrativi/generalizzati/2025/Limiti01012025_g.zip | CC BY 4.0 |
| Hourly ERA5 weather at the 90 stations (download started on 2026-12-10) | Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api | CC BY 4.0, "Weather data by Open-Meteo.com"; ERA5 data from the Copernicus Climate Change Service (C3S) |
| Altitude of one station (Gherardi, Jolanda di Savoia) | Open-Meteo Elevation API: https://open-meteo.com/en/docs/elevation-api | CC BY 4.0; based on the Copernicus DEM |
| ERA5 boundary layer height, hourly, November 2023 to June 2024 (two files, downloaded by the student on 2026-12-11) | Copernicus Climate Data Store, "ERA5 hourly data on single levels": https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels | CC BY 4.0; credit the Copernicus Climate Change Service (C3S) |
| Weather measured by Emilia-Romagna's stations, hourly, July 2021 to June 2025 (48 files, downloaded on 2026-12-11) | Arpae Emilia-Romagna, "Meteo – dati osservati", historical files: https://dati-simc.arpae.it/opendata/osservati/meteo/storico/ | CC BY 4.0 |
| Weather measured by Piedmont's stations, daily, July 2021 to June 2025 (104 stations, downloaded on 2026-12-11) | Arpa Piemonte, Banca Dati Storica: https://utility.arpa.piemonte.it/docs/ | CC BY 4.0 (legal notes: https://www.arpa.piemonte.it/note-legali) |
| List of monitoring stations with position, type and time zone (copy of 12 November 2024, 27 MB) | EEA, https://discomap.eea.europa.eu/map/fme/metadata/PanEuropean_metadata.csv, from the Internet Archive because the EEA's site was down: https://web.archive.org/web/20241112023947/https://discomap.eea.europa.eu/map/fme/metadata/PanEuropean_metadata.csv | CC BY 4.0, credit the EEA |
| Public transport and general strikes, day by day, July 2021 to June 2025 (download started on 2026-12-11) | Commissione di garanzia dell'attuazione della legge sullo sciopero: https://cgsse.it/calendario-scioperi | Not stated on the site (no license or legal notes page found on 2026-12-11). Facts only |
| Patron saint's day and degree days (which give the climate zone) of the 73 municipalities with a station | Italian Wikipedia, one page per municipality: https://it.wikipedia.org (list in `analysis/towns.csv`) | Text CC BY-SA 4.0; only facts are used |
| Patron saint's day of the 24 municipalities where the first two sources left a doubt | The municipalities' own websites and Tuttitalia.it (result for each one in the `note` column of `analysis/towns.csv`) | Facts only |
| Patron days and degree days, as a second source, with the climate zone | Comuni-Italiani.it, pages by ISTAT code, for example http://www.comuni-italiani.it/001/272/clima.html | Not stated; only facts are used |
| Climate zone and degree days of each municipality | DPR 412/1993, annex A, text in force since 24 August 2016: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1993-08-26;412 | Italian law, public |
| Legal heating periods by climate zone | DPR 74/2013, article 4: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:2013-04-16;74~art4 | Italian law, public |
| Rule that switches the measures on in Piedmont, 2021 to 2025 and from 26 September 2025 | Regione Piemonte, D.D. 706/A1602C/2025 with Arpa Piemonte's report: https://trasparenza.regione.piemonte.it/media/28780/download ; protocol of 2021 (annex 1 of D.D. 96/2021): https://old-static.arpa.piemonte.it/approfondimenti/temi-ambientali/aria/aria/Allegato1_DescrizioneProtocolloOperativo2021_senzaElenco.pdf | Official acts; only facts are used |
| Traffic bans at each level, Piedmont | Regione Piemonte, "Migliorare la qualità dell'aria" (copies of 2023 to 2025 on the Internet Archive): https://www.regione.piemonte.it/web/temi/ambiente-territorio/ambiente/aria/migliorare-qualita-dellaria-misure-strutturali-temporanee-per-circolazione-dei-veicoli | Facts only |
| Whether the traffic bans stop on strike days | Piedmont: D.G.R. 26-3694 of 6 August 2021, https://www.regione.piemonte.it/governo/bollettino/abbonati/2021/32/attach/dgr_03694_1050_06082021.pdf ; Emilia-Romagna: Arpae's summary for 2025-26, https://aggiornati.arpae.it/it/temi-ambientali/aria/liberiamo-laria/infografica_liberiamo_l_aria_2025_2026_a3.pdf | Official acts; only facts are used |
| Towns of Emilia-Romagna with a traffic ban on alert days | Arpae, "Limitazioni comuni sopra i 30.000 abitanti" (2026-27): https://aggiornati.arpae.it/it/temi-ambientali/aria/liberiamo-laria/limitazioni-per-comune ; number of towns in the earlier plan: Regione Emilia-Romagna, Move-In report 2025, https://ambiente.regione.emilia-romagna.it/it/aria/servizi/move-in/atti-e-documenti/relazione-monitoraggio-2025-move-in.pdf/@@download/file | Facts only |
| School calendars of Piedmont, 2021-22 to 2023-24 and 2025-26 (breaks, bridges, first and last day of lessons; in the main model since 2026-12-18; 2025-26 is for the locked test set) | Regione Piemonte, D.G.R. 1-3343 of 7 June 2021: https://www.regione.piemonte.it/governo/bollettino/abbonati/2021/23/attach/dgr_03343_1050_07062021.pdf ; D.G.R. 19-5180 of 14 June 2022: https://www.regione.piemonte.it/governo/bollettino/abbonati/2022/24/attach/dgr_05180_1050_14062022.pdf ; D.G.R. 9-6866 of 15 May 2023: https://www.regione.piemonte.it/governo/bollettino/abbonati/2023/20/attach/dgr_06866_1050_15052023.pdf ; D.G.R. 5-1057 of 6 May 2025: https://www.regione.piemonte.it/governo/bollettino/abbonati/2025/19/attach/dgr_01057_1050_06052025.pdf (dates in `analysis/school-holidays.csv`) | Official acts; only facts are used |
| School calendars of all regions, 2023-24 and 2024-25 (Piedmont 2024-25, D.G.R. 4-8323 of 20 March 2024, and Emilia-Romagna) | Ministry of Education, summary 2023-24: https://www.mim.gov.it/documents/20182/0/Riepilogo+Calendari+scolastici+regionali+a.s.+2023_2024.pdf ; summary 2024-25, copy on Tecnica della Scuola: https://tecnicadellascuola.it/wp-content/uploads/2024/08/Riepilogo-Calendari-scolastici-regionali-a.s.-2024_2025.pdf ; Piedmont 2024-25 also in https://www.tecnicadellascuola.it/calendario-scolastico-2024-2025-ecco-le-regioni-che-hanno-deliberato-aggiornato-con-piemonte | Facts only |
| Emilia-Romagna's permanent school calendar, Giunta resolution 353 of 26 March 2012 (point 1(c): 2 November, 24 December to 5 January, the 3 days before Easter Sunday and the Tuesday after Easter Monday; point 5: each school may adapt its own calendar, except the first and last day and the national holidays), used for every school year | Official text, from the Region's database of resolutions: https://servizissiir.regione.emilia-romagna.it/deliberegiunta/servlet/AdapterHTTP?action_name=ACTIONRICERCADELIBERE&operation=downloadTesto&codProtocollo=GPG/2012/138&ENTE=1 ; D.G.R. 1051 of 5 July 2021 changed only the first and last day of lessons of 2021-22 and confirmed the rest: https://www.istruzioneer.gov.it/wp-content/uploads/2021/07/DGR-1051-2021.pdf ; first described in Tecnica della Scuola, 26 March 2012: https://www.tecnicadellascuola.it/in-emilia-romagna-calendario-perpetuo-per-le-scuole ; the last day of lessons of 2022-23 (7 June 2023) from Orizzonte Scuola: https://www.orizzontescuola.it/in-emilia-romagna-la-scuola-ricomincia-il-15-settembre/ ; 2025-26 (for the locked test set) from the Region's news of 6 May 2025: https://scuola.regione.emilia-romagna.it/novita/notizie/2025/calendario-scolastico-2025-2026-in-emilia-romagna-si-tornera-in-classe-il-15-settembre | Official acts; only facts are used |
## Methods: the articles behind the choices

Cited only, never copied (license: cite only). Each line says what was
read: the whole text, its own text in the parts used, only the abstract, or
only secondary sources. Added on 2026-12-18, after the independent review
(point C2); the DOIs and arXiv numbers were checked on Crossref and arXiv.

| Source | Link | What was read, and what for |
| --- | --- | --- |
| The course book of Probability for AI, chapter 4.5 | Shared by the student (kept outside the project) | The bootstrap, used for how sure we are of *b* |
| Künsch 1989, "The jackknife and the bootstrap for general stationary observations", Annals of Statistics 17(3): 1217-1241 | https://doi.org/10.1214/aos/1176347265 | Not read; named for the bootstrap with blocks of consecutive days |
| Bertrand, Duflo and Mullainathan 2004, "How much should we trust differences-in-differences estimates?", Quarterly Journal of Economics 119(1): 249-275 | https://doi.org/10.1162/003355304772839588 | Only its method and main finding (the full text could not be read); the test with fake restrictions ("placebo laws") |
| Chernozhukov et al. 2018, "Double/debiased machine learning for treatment and structural parameters", Econometrics Journal 21(1): C1-C68 | https://doi.org/10.1111/ectj.12097 | Its own text, in the parts used (Section 6 among them); the network check: two predictions, network sizes, "Best" |
| Farrell, Liang and Misra 2021, "Deep neural networks for estimation and inference", Econometrica 89(1): 181-213 | https://doi.org/10.3982/ECTA16901 | Its own text, in the parts used; the network check |
| Jaeger 2026, "Robustness? Range tests for equality and equivalence across specifications", IZA Discussion Paper 18851 (a working paper, not peer-reviewed) | https://www.iza.org/publications/dp/18851 | The whole text; the rule for "close" and the equality test, used for the check with the squares of the weather (and, before, for the network check) |
| Schuirmann 1987, "A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability", Journal of Pharmacokinetics and Biopharmaceutics 15(6): 657-680 | https://doi.org/10.1007/BF01068419 | Only secondary sources and Jaeger 2026; a margin fixed in advance before saying "close" |
| Lu and White 2014, "Robustness checks and robustness tests in applied economics", Journal of Econometrics 178: 194-206 | https://doi.org/10.1016/j.jeconom.2013.08.016 | Only the abstract; comparing two estimates made on the same data |
| Roberts et al. 2017, "Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure", Ecography 40(8): 913-929 | https://doi.org/10.1111/ecog.02881 | Only the abstract; the networks' practice test is a block of time, not random days |
| Prechelt 1998, "Early stopping – but when?", in Neural Networks: Tricks of the Trade, Lecture Notes in Computer Science 1524: 55-69 | https://doi.org/10.1007/3-540-49430-8_3 | Only the abstract; when the networks stop training |
| Nickell 1981, "Biases in dynamic models with fixed effects", Econometrica 49(6): 1417-1426 | https://doi.org/10.2307/1911408 | Only secondary sources; one baseline per instrument with past days among the inputs |
| Clarke and Polselli 2024, "Double machine learning for static panel models with fixed effects", Econometrics Journal | https://arxiv.org/abs/2312.08174 | Its own text; how the stations' baselines enter the networks |
| Semenova, Goldman, Chernozhukov and Taddy 2023, "Inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence", Quantitative Economics 14(2): 471-510 | https://doi.org/10.3982/QE1670 | Its own text; splitting the data by time, and the gap of days around the season predicted |
| Lakshminarayanan, Pritzel and Blundell 2017, "Simple and scalable predictive uncertainty estimation using deep ensembles", NeurIPS 2017 | https://arxiv.org/abs/1612.01474 | Its own text; five networks for each case, with their predictions averaged |
| LeCun, Bottou, Orr and Müller 1998, "Efficient BackProp", in Neural Networks: Tricks of the Trade, Lecture Notes in Computer Science 1524: 9-50 | https://doi.org/10.1007/3-540-49430-8_2 | Not read (cited from memory); tanh neurons and inputs in standard units |
| Kingma and Ba 2015, "Adam: a method for stochastic optimization", ICLR 2015 | https://arxiv.org/abs/1412.6980 | Not read; the networks' optimizer and its suggested numbers |
| Goodfellow, Bengio and Courville 2016, "Deep learning", MIT Press, section 7.8 | https://www.deeplearningbook.org | Could not be opened (cited from memory); training again on all the seasons after early stopping |
| Bach et al. 2024, "Hyperparameter tuning for causal inference with double machine learning: a simulation study", CLeaR 2024 | https://arxiv.org/abs/2402.04674 | Its own text; reporting the networks' prediction errors |
| Ahrens, Hansen, Schaffer and Wiemann 2024, "Model averaging and double machine learning" | https://arxiv.org/abs/2401.01645 | Its own text, up to Section 4.2; straight-line methods among the candidates |

## Read for the independent review of 2026-12-18

| Source | Link | What was read, and what for |
| --- | --- | --- |
| Arpae, legend of the restriction bulletins (the activation rule) | Local copies in `data/raw/emilia` of the bulletins listed above | The whole legend; restrictions start on a forecast for the control day and the two after, at any station of the province (CC BY 4.0) |
| Arpae, Ecoscienza 1/2014, article on the measures to reduce pollution | https://arpae.it/it/IMPORT_CMS3_15082020/arparivista-ecoscienza/ecoscienza-1-2014/quali-misure-per-ridurre-l2019inquinamento | The passage on the share of PM10 emitted directly (about 30%), read in the article's own text on 2026-12-19 (CC BY 4.0) |
| Arpae, Ecoscienza 3/2020, "Aria e lockdown, l'analisi nel bacino padano" | https://arpae.it/it/ecoscienza/numeri-ecoscienza/anno-2020/numero-3-2020/qualita-dellaria/aria-e-lockdown-lanalisi-nel-bacino-padano | The passages on how much emissions and concentrations fell during the 2020 lockdown, read in the article's own text on 2026-12-19 (CC BY 4.0) |
| Cutter and Neidell 2009, "Voluntary information programs and environmental regulation: evidence from 'Spare the Air'", Journal of Environmental Economics and Management 58(3): 253-265 | https://doi.org/10.1016/j.jeem.2009.03.003 | Only the abstract; comparing days just above and just below a threshold |

## How the restrictions switch on (checked on 2026-12-19)

| Source | Link | What was read, and what for |
| --- | --- | --- |
| Arpae, the 330 bulletins of 2021-22 to 2024-25 | Local copies in `data/raw/emilia` (archive listed above) | The sentence with the rule, searched by the computer in all 330: always the same (CC BY 4.0) |
| Arpae, "Procedura per l'emissione del bollettino delle misure emergenziali" (changed on 8 April 2024) | https://www.arpae.it/it/temi-ambientali/aria/liberiamo-laria/bollettino-misure-emergenziali/procedura-di-emissione-del-bollettino | The whole page: forecast, models, expert's judgement, caution (CC BY 4.0) |
| Arpae, "Verifica della catena modellistica di qualità dell'aria in Emilia-Romagna. Anno 2021. Seconda parte: previsioni", July 2022 | https://www.arpae.it/it/temi-ambientali/aria/report-aria/verifica-catena-modellistica/verifica_previsioni_ibis_emr3_2021.pdf | Sections 1 to 3, 6, 7.2 (Table 3) and 8: what the forecast uses, and its error against repeating the last value (CC BY 4.0) |
| Regione Piemonte, annex 1 of D.D. 96/2021, and D.D. 706/2025 with Arpa Piemonte's report | Links above ("Rule that switches the measures on in Piedmont") | Annex 1: the rule and the forecast system; the report: sections 1.1 to 1.3, without the table of section 1.3. Official acts; only facts are used |
| Emilia-Romagna, D.G.R. 33 of 13 January 2021 (the change to forecasts) | Summary: https://www.tuttoambiente.it/news/emilia-romagna-misure-straordinarie-qualita-dellaria/ | Only this summary: the text of the act was not found |

## Emissions and chemistry: could they go in the model? (checked on 2026-12-19)

Nothing here was downloaded as data or used in a calculation, except the CAMS
global forecasts, for one check only (`analysis/MODEL.md`, "Check with the
forecasts of Copernicus"). The student downloaded them in four files, the last
one on 2026-12-20: together they cover all the 1,461 days of training.

| Source | Link | What was read, and what for |
| --- | --- | --- |
| Arpae, INEMAR inventory of emissions 2023 (report of February 2026) | https://www.arpae.it/it/temi-ambientali/aria/inventari-emissioni/inventario-inemar/inemar_2023_febbraio_2026.pdf | The passages on the goal and the method: estimates for a whole year, by municipality (CC BY 4.0) |
| Arpae, report on the chemical species in PM2.5, 2025 | https://www.arpae.it/it/temi-ambientali/aria/report-aria/archivio-pdf-specie-chimiche-dal-2020/report_specie_chimiche_particolato_2025.pdf | The introduction and section 1.2: the four sites and how often each is analysed (CC BY 4.0) |
| Copernicus Atmosphere Monitoring Service (CAMS), global atmospheric composition forecasts | https://ads.atmosphere.copernicus.eu/datasets/cams-global-atmospheric-composition-forecasts | The catalogue entry and the list of dates and variables: kept from 2015-01-01 (CC BY 4.0). Documentation searched only for emissions and the observations it uses: https://confluence.ecmwf.int/spaces/CKB/pages/212454117/CAMS+Global+atmospheric+composition+forecast+data+documentation |
| CAMS, European air quality forecasts | https://ads.atmosphere.copernicus.eu/datasets/cams-europe-air-quality-forecasts | The catalogue entry: kept from 2023-12-14 on the day of the check (CC BY 4.0) |
| Barkjohn et al. 2021, correction of PurpleAir PM2.5 in the United States, Atmospheric Measurement Techniques | https://pmc.ncbi.nlm.nih.gov/articles/PMC8422884 | Only a search summary: raw values about 40% too high, worse in humid air |
| IQAir, where the data of the AirVisual platform come from | https://www.iqair.com/newsroom/how-iqair-ensures-data-quality-on-the-airvisual-platform | Only a search summary: about half from government stations, half from cheap sensors |

## The locked test year, 2025-26 (downloaded and opened on 2026-12-20)

In `data/test-2025-26/`, with `analysis/download.py ... test`. Same sources and
licenses as the training data, listed above:

| What | Source | Note |
| --- | --- | --- |
| PM10, PM2.5 and NO₂ | European Environment Agency, the same download service | July to December 2025 verified (E1a); January to June 2026 not verified yet (E2a), without PM2.5 for the 24 stations of Emilia-Romagna |
| PM10, PM2.5 and NO₂ on the days the EEA misses, Emilia-Romagna, January to June 2026 | Arpae Emilia-Romagna, public archive: https://apps.arpae.it/REST/qa_archivio_dati_public ; list of the stations: https://dati.arpae.it/explore/dataset/aria-stazioni-di-rilevamento-qualita-dell-aria-nella-regione-emilia-romagna/ | CC BY 4.0 for the list of the stations; the archive's page gives no license of its own. Also July and November 2026, only to recognise the instruments |
| PM10, PM2.5 and NO₂ on the days the EEA misses, Piedmont, July 2025 to June 2026 | Arpa Piemonte and Regione Piemonte, "Qualità dell'aria in Piemonte": https://aria.ambiente.piemonte.it/ | The page shows no license; Arpa Piemonte's data are CC BY 4.0 (legal notes: https://www.arpa.piemonte.it/note-legali). Also some months of 2024, 2025 and July and November 2026, only to recognise the instruments |
| Hourly ERA5 weather at the 90 stations | Open-Meteo Historical Weather API | No hour missing |
| Measured weather | Arpae Emilia-Romagna and Arpa Piemonte open data | The weather stations paired in training |
| Days with restrictions | Arpae's 77 bulletins of the season 2025-26; Piedmont's record was already downloaded | One bulletin has no dates and all its circles are green; the others cover its days |
| Public transport strikes | Commissione di garanzia sciopero | 72 strikes read one by one |

## For the video only (checked on 2026-12-20)

| Source | Link | What was read, and what for |
| --- | --- | --- |
| Stafoggia, De' Donato, Ancona, Ranzi and Michelozzi 2023, "Health impact of air pollution and air temperature in Italy: evidence for policy actions", Epidemiologia & Prevenzione 47(3 Suppl 1): 22-31 | https://doi.org/10.19191/EP23.3.S1.A619.040 | Only the abstract, on PubMed: each year in 2016-2019, 72,083 deaths in Italy were estimated to be attributable to PM2.5 above 5 µg/m³, 39,628 of them in the regions of the Po Valley. Cite only |
| EEA, Air quality status report 2026, PM10 | https://www.eea.europa.eu/en/analysis/publications/air-quality-status-report-2026/particulate-matter-pm10 | The passage that names the Po Valley, where weather and geography favour the accumulation of pollutants (CC BY 4.0) |
| EEA, Air pollution country fact sheets 2025, Italy | https://www.eea.europa.eu/en/topics/in-depth/air-pollution/air-pollution-country-fact-sheets-2025/quick-country-facts | The passage on Italy: 43,083 deaths in 2023 estimated to be attributable to PM2.5 above 5 µg/m³ (CC BY 4.0) |
