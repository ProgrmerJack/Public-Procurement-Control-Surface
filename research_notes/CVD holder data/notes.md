# CVD holder-sector vehicle data: scouting notes

Retrieval date: 2026-12-05. Scouting only: no estimation, no effect claims.
Raw downloads: `/home/user/zdata/cvd_holder/<country>/<source>/` (list with URLs and licence notes in `/home/user/zdata/cvd_holder/SOURCES.md`).
All numbers below were computed from the downloaded files with short `python3 -I` scripts (run 2026-12-05). "Seen in file" = I opened the file/table. "Described on web page" = only read on a web page or in a search snippet, not opened.

## 0. Bottom line

No open official source found that gives **new registrations (or stock) by public-sector holder x fuel type for cars or vans in any of the 17 countries.** What exists:

| Country | Best source | Public category isolated? | Fuel split? | Public x fuel? |
|---|---|---|---|---|
| FR | SDES/RSVERO "type d'utilisateurs" sheet | Yes: "Collectivité" and "Etat" (2022-2025) | Only a BEV+hydrogen count per user type, no PHEV | Yes, BEV+H2 only, 2022-2025, VP/VUL/PL (TCP table not read) |
| FR | SDES "verdissement des VL professionnels 2024" | Yes: Etat / Collectivités locales / Autres acheteurs publics | BEV, PHEV <50 g | 2024 only, entities under the greening obligation |
| DE | KBA FZ 24 (new Pkw, 2009-2021) and FZ 23 (stock, 2017-2026) | Yes: WZ section O "Öffentliche Verwaltung, Verteidigung; Sozialversicherung" | No (FZ 24 has engine-size classes only; FZ 23 none) | No |
| DE | KBA FZ 28.3/28.4, FZ 14.4 (new Pkw by fuel) | No: only private vs "gewerbliche" (+ Kfz-Handel, Herstellung, Vermietung) | Yes (BEV, PHEV, ...) | No |
| SE | Trafa "Fordon" PB8 (passenger-car stock by owner SNI, 2025 only in file) and API t10010 (lätt/tung lastbil by owner SNI, 2023-2024) | Yes, but SNI "Offentlig förvaltning och försvar" only (municipal care/education/utilities fall in other SNI) | Only by Fysisk/Juridisk person, not by SNI | No |
| NO | SSB KOSTRA 13227/14725 | Municipal organisation only | Zero-emission vs all cars+vans owned by the municipality | Municipal-only, no private comparison |
| SE | Kolada U00502/U00505/U00506 | Municipal organisation only | "Fossiloberoende" share only | Municipal-only (job B) |
| DK, NL, UK, AT, FI, ES, CH, others | see section 2 | No | Mostly yes | No |

The comparison group "private" is only available as natural persons (DK households, NL natuurlijke personen, SE Fysisk person, UK Private, DE private Halter, FR PP) or "all companies" (UK Company, DE gewerblich, FR PM/Secteur privé, NL rechtspersonen, DK Industries). France is the only country where central state and local authorities are separated from the private sector for new registrations with an energy split.

## 1. Job A, per country

### 1.1 Germany (KBA)

**Archive status.** KBA moved its annual tables to "Fahrzeuge - Archiv" (page seen 2026-12-05). The new "Statistikportal" is an ArcGIS hub (das-kba-statistikportal.hub.arcgis.com). Its open search API lists 23 items (seen): model-series, EV by region/municipality grid, Fahrzeugdichte, HSN/TSN lists, goods transport. None is by holder.

**FZ 24 - Neuzulassungen von Kfz und Kfz-Anhängern nach Haltern, Wirtschaftszweigen (annual PDF)**
- URL pattern: `https://www.kba.de/SharedDocs/Downloads/DE/Statistik/Fahrzeuge/FZ24/fz24_<YYYY>_pdf.pdf?__blob=publicationFile&v=2`. Files for 2009-2021 downloaded (`de_kba/fz24_neuzulassungen_halter_wirtschaftszweige/`). No FZ 24 for 2022-2025 found in the archive listing (2022-2023 listing shows FZ 5 only) or by URL guesses (404).
- Unit: new registrations (Neuzulassungen). Classes: Kfz total, Pkw, Krafträder, Kraftomnibusse, Lkw, Zugmaschinen, Sonstige, Anhänger.
- Public sector: row "Öffentliche Verwaltung, Verteidigung; Sozialversicherung" (WZ 2008 section O) among Haltergruppen. Comparison rows seen: "Arbeitnehmer und Nichterwerbspersonen" (= private persons), "Verarbeitendes Gewerbe/Herstellung von Waren", "Erbringung von sonstigen wirtschaftlichen Dienstleistungen" (incl. "dar. Vermietung von Kraftfahrzeugen"), etc.
- Fuel: **not present**. Seen in file (2021 PDF, table 4): Pkw by Haltergruppe x Hubraum classes (bis 999 ... 4000 und mehr, "unbekannt" which includes rotary and electric motor). No Kraftstoffart column.
- Frequency annual; Pkw time series 2009-2021 in table 2 (2001-2021 per table of contents).
- Computed (Pkw new registrations, from `fz24_2021_pdf.pdf`, table 2):
  - WZ O public: 2009 31,038; 2010 30,019; 2011 27,918; 2016 28,643; 2017 29,583; 2018 26,182; 2019 27,016; 2020 26,661; 2021 20,748.
  - Private (Arbeitnehmer und Nichterwerbspersonen): 2009 2,386,265; 2010 1,243,759; 2011 1,274,066; 2019 1,244,002; 2020 1,082,899; 2021 906,588.
  - BEV/PHEV for either group: **not available** in this source.

**FZ 23 - Bestand ... nach Haltergruppen und Wirtschaftszweigen (1 January stock)**
- URL `https://www.kba.de/SharedDocs/Downloads/DE/Statistik/Fahrzeuge/FZ23/fz23_<YYYY>.xlsx?__blob=publicationFile&v=2`; only 2023-2026 files exist at this URL pattern (2008-2022 returned 404); downloaded to `de_kba/fz23_bestand_haltergruppen_wirtschaftszweige/`. Sheet FZ 23.3 of the 2026 file carries Pkw stock 1 Jan 2017-2026 by Haltergruppe.
- Unit stock; classes Krafträder, Pkw, Kraftomnibusse, Lkw, Zugmaschinen, Sonstige, Anhänger. Public category: same WZ O label. Private: "Nichtselbstständige Halterinnen und Halter". Fuel: none (only engine size, owner age, Länder, Nutzlast).
- Computed Pkw stock 1 Jan: WZ O 2017 136,734; 2018 138,341; 2019 138,911; 2024 135,185; 2025 134,608; 2026 135,492. Private: 2017 40,979,834; 2018 41,506,617; 2019 42,014,205; 2024 43,338,892; 2025 43,581,952; 2026 43,714,947.

**FZ 28 - Neuzulassungen mit alternativem Antrieb (monthly xlsx), FZ 14 - Neuzulassungen nach Umwelt-Merkmalen (annual)**
- FZ 28 monthly files 2021-01 to 2026-10 downloaded (`de_kba/fz28_monthly/`, 70 files). Holder table: "FZ 28.3" (2024-2026) / "FZ 28.4" (2021-2023) "Neuzulassungen von Personenkraftwagen im <Monat> nach ausgewählten Haltergruppen sowie nach ausgewählten Kraftstoffarten". FZ 14.4 (annual, 2022-2025 xlsx downloaded) is the same cross-tab.
- Holder categories seen: "Private Halterinnen und Halter", "Gewerbliche Halterinnen und Halter" with "darunter Kfz-Handel / Kfz-Herstellung / Kfz-Vermietung, Carsharing", "Unbekannt" (FZ 14.4 adds Erbringung sonstiger Dienstleistungen, sonstige gewerbliche). **No public-administration row.** Fuel columns: Elektro (BEV), Brennstoffzelle, Plug-in-Hybrid, Hybrid (Benzin/Diesel, Voll-Hybrid), Gas, Wasserstoff.
- Computed Pkw new registrations January-December (private; gewerblich): 2021 BEV 177,388; 178,373, PHEV 107,180; 218,014. 2022 BEV 237,274; 232,979, PHEV 117,280; 244,460. 2023 BEV 223,019; 300,764, PHEV 36,248; 139,107. 2024 BEV 136,570; 243,557, PHEV 33,942; 157,617. 2025 BEV 195,304; 347,976, PHEV 63,831; 246,438. 2026 Jan-Oct BEV 343,221; 354,502, PHEV 65,595; 210,206. (Totals per year agree with sheet totals, e.g. 2021 BEV 355,961.) Earlier than 2021: FZ 14 PDFs for 2016-2020 exist on the archive pages (links seen) but were not downloaded.
- FZ 5, FZ 7 (by Zulassungsbezirk/class) listed on the archive Halter page; not holder-relevant for fuel.

### 1.2 France (SDES / RSVERO)

**Source A: "Données sur les immatriculations 2025 - France entière (neufs et occasions)"**, file `statistiques_sdes_immatriculations_2025_france_entiere_donnees_v4.xlsx`, https://www.statistiques.developpement-durable.gouv.fr/media/7226/download?inline (page: /donnees-2025-sur-les-immatriculations-des-vehicules). Downloaded `fr_sdes/immat_2025_france_entiere/media7226.xlsx`. Notice: /media/8981/download?inline (downloaded). Source RSVERO.
- Sheet "type d'utilisateurs" (seen in file): new and used registrations by acquirer type for VP (voitures particulières), VUL, PL, CATL; columns PP (personnes physiques), PM (personnes morales), "Secteur privé", "Collectivité", "Etat". 2010-2021 rows have only PP and PM; Secteur privé/Collectivité/Etat start in **2022**. Notice (seen): location is that of the "utilisateur" = holder of the certificate or lessee.
- Fuel: separate small tables "Nombre de VP/VUL/PL/CATL électriques ou hydrogène par types d'acquéreur" for 2022-2025 (BEV+H2 only; **no PHEV, no hybrids**). Other fuels only at national level in sheets VP_energie, VUL_energie, PL_energie, TCP_energie (sheet TCP is buses/coaches: not split by user type in what I read).
- Computed, new VP (all fuels), 2022 / 2023 / 2024 / 2025: Collectivité 11,151 / 12,850 / 10,481 / 10,819; Etat 4,165 / 4,087 / 4,544 / 6,644; Secteur privé 827,775 / 937,208 / 908,608 / 864,880; PP 733,859 / 863,201 / 831,534 / 782,331.
- Computed, new VP electric or hydrogen: Collectivité 2,466 / 4,274 / 2,622 / 2,966; Etat 937 / 1,277 / 1,206 / 1,409; Secteur privé 69,671 / 106,456 / 107,167 / 164,150; PP 134,290 / 191,888 / 184,589 / 162,675 (PM 73,074 / 112,007 / 110,995 / 168,525).
- Computed, new VUL (all fuels): Collectivité 8,217 / 9,840 / 10,402 / 9,505; Etat 1,402 / 1,680 / 2,142 / 2,386; Secteur privé 316,284 / 344,998 / 344,462 / 324,327. Electric or hydrogen: Collectivité 1,448 / 2,162 / 2,709 / 2,334; Etat 142 / 97 / 269 / 271; Secteur privé 14,803 / 27,575 / 24,071 / 31,879.
- PL electric/H2 (2022-2025): Collectivité 4 / 28 / 23 / 67; Etat 0 / 0 / 0 / 7.
- First three / last three years for the public category: only 2022-2025 exist; 2010-2021 has no public split in this file. Earlier SDES editions with the Collectivité/Etat split for pre-2022 years were not found (older edition URLs resolve to the same current page).

**Source B: "Le verdissement des véhicules légers professionnels en 2024"** (SDES Datalab Essentiel, 2025-10-01), https://www.statistiques.developpement-durable.gouv.fr/le-verdissement-des-vehicules-legers-professionnels-en-2024-0 ; data /media/8762/download?inline (xlsx) and publication /media/8761/download?inline (pdf; the PDF downloaded as a 0-page-reported file, content not read). Downloaded `fr_sdes/verdissement_vl_pro_2024/`.
- Seen in file, Figure 1, 2024, entities covered by the French greening obligation: État 313 entities, 3,203 VL registered, 1,023 VFE (low-emission), of which 920 electric and 103 PHEV <50 g; Collectivités locales 2,389 entities, 20,519 VL, 5,565 VFE (5,316 electric, 249 PHEV); Autres acheteurs publics 518 entities, 37,020 VL, 10,462 VFE (8,615 electric, 1,847 PHEV); Secteur concurrentiel 3,548 entities, 872,777 VL, 164,096 VFE (93,310 electric, 70,786 PHEV). One year, only entities above the fleet-size threshold, not a full holder census.

**Source C: Théma "Les flottes de véhicules des personnes morales"** (ecologie.gouv.fr), downloaded to `fr_sdes/thema_flottes_personnes_morales/`. Text (seen via pdftotext) states "il n'existe pas de données statistiques sur le secteur public" and gives public sector = 25% of legal-person VP; descriptive, not a time series.

### 1.3 Sweden (Trafikanalys / Trafa; Transportstyrelsen)

- **Trafa API** https://api.trafa.se/api/structure and /api/data (query syntax `t10010|ar:2023,2024|fslag:23|bransch:17,t1|nyregunder|itrfslut`). Product t10010 "Fordon på väg" has dimensions: År, Fordonsslag (Personbil, Lastbil, Buss, Lätt lastbil, Tung lastbil...), Drivmedel (Bensin, Diesel, El, Elhybrid, Laddhybrid, Etanol, Gas...), Ägarkategori (Fysisk person / Juridisk person), Bolagsform, **Ägarens näringsgrenstillhörighet** (SNI sections incl. "Offentlig förvaltning och försvar; obligatorisk socialförsäkring"), Leasing; measures Antal i trafik (itrfslut), Antal nyregistreringar (nyregunder). Downloaded `se_trafa/api_t10010_fordon_pa_vag/` (raw JSON of the queries).
  - Seen in API output: bransch x drivmedel returns **only the total** (bransch rows exist only with drivm = Totalt); for Personbil (fslag 01) bransch returns only "Totalt". bransch with rows for Lätt lastbil (23) and Tung lastbil (24) only, and data only for 2023 and 2024 although År lists 2016-2025.
  - Computed (API): light lorries, owner SNI "Offentlig förvaltning...": new 2023 193, 2024 186; in traffic 2,509 / 2,612 (all owners: new 45,861 / 40,587; stock 614,916 / 618,274). Heavy lorries SNI public: new 56 / 85; stock 1,410 / 1,430.
  - Computed (API) personbil by Fysisk/Juridisk person x drivmedel, 2023 / 2024: El new 33,343 / 28,385 (fysisk) vs 79,432 / 66,454 (juridisk); Laddhybrid new 12,913 / 14,344 vs 48,322 / 48,930; stock El 138,953 / 169,244 vs 152,725 / 189,016.
- **Trafa "Fordon 2025" xlsx** (https://www.trafa.se/globalassets/statistik/vagtrafik/fordon/2026/fordon-2025.xlsx; downloaded). Table PB8 "Personbilar efter ägarens näringsgrenstillhörighet och status vid slutet av år 2025" (seen): "Offentlig förvaltning och försvar; obligatorisk socialförsäkring" 10,944 cars in traffic, of which 1,148 new registrations; Utbildning 24,019 (2,065); Vård och omsorg 54,922 (6,133); juridiska personer 1,034,947 (149,718); fysiska personer 4,004,484 (106,309). No fuel in PB8. LB11 lorries in traffic by owner SNI, end 2025: public 2,737 (up to 3,500 kg), 1,444 (above 3,500 kg), 4,181 total, against 627,910 / 86,125 / 714,035 for all owners; no fuel. Other years' PB8: earlier "Fordon 20xx" xlsx exist on the Trafa page (2023, 2024 links seen), not downloaded.
  - Why it is not a public-sector census: municipal vehicles sit in the SNI of the activity (care, education, water, etc.), as the PB8 rows show; SNI O is only administration and defence.
- **Transportstyrelsen, uppföljning av myndigheters bilar (SFS 2020:486)**, report for reporting year 2024 (downloaded `se_trafa/transportstyrelsen_uppfoljning_myndigheters_bilar/`). Newly acquired cars by state agencies (seen in report table 1): 2020 total 298, miljöbilar 121 (41%); 2021 512, 198 (39%); 2022 562, 289 (51%); 2023 915, 506 (55%); 2024 629, 399 (63%) (PB 541 -> 371 = 69%; LLB 88 -> 28 = 32%). Public-only, no private comparison, "miljöbil" definition changed during 2024. Transportstyrelsen page (seen) says this follow-up ended from 2025 and was replaced by CVD reporting.
- Trafa t10030 "Nyregistreringar" and t10020 "Fordon i län och kommuner" (dimension lists seen): Ägarkategori only Fysisk/Juridisk (t10030 adds "Bildetaljhandeln"); t10020 has kommun x drivmedel x ägarkategori but not public.

### 1.4 Sweden municipal fleets (Job B, Kolada v3)

API: `https://api.kolada.se/v3/` (v2 returns 410 "deprecated"). Whole KPI catalogue downloaded (5,915 KPIs, `se_kolada/catalogue/kpi_page1.json`, `kpi_page2.json`) and searched for miljöbil, elbil, laddbar, fossiloberoende, lätta lastbilar, kommunorganisation, kommunkoncern, fordon, personbil, HVO, ladd*. **No KPI containing "miljöbil", "elbil" or "laddbar" for the municipal organisation exists; the only municipal-organisation vehicle KPIs are the three "fossiloberoende" ones.** Data downloaded per KPI per year (`se_kolada/data/<KPI>/<KPI>_<year>.json`, years 2008-2026 tried; empty files = no data). Convenience long file `se_kolada/kolada_all_kpis_long.csv` (derived, all downloaded KPIs, all Kolada units incl. regions and "G"-groups).

Municipal organisation (kommunorganisation) KPIs (type K, auspice E = own operation; source Miljöfordon Sverige; description seen):
| ID | Exact title | Definition (seen) | Years | Municipalities with data |
|---|---|---|---|---|
| U00502 | Fossiloberoende fordon i kommunorganisationen, andel (%) | personbilar + lätta lastbilar in the municipal organisation that are fossil-independent (gas incl. biogas, el, E85, laddhybrid if chargeable, vätgas, or manufacturer-approved for HVO100) / all such vehicles | 2020-2025 | 290 of 290 each year |
| U00505 | Fossiloberoende personbilar i kommunorganisationen, andel (%) | same, passenger cars only | 2020-2025 | 290 each year |
| U00506 | Fossiloberoende lätta lastbilar i kommunorganisationen, andel (%) | same, light trucks only | 2020-2025 | 290 each year |

Computed (all 290 municipalities, mean / median, Riket "0000" value): U00502 2020 38.3 / 34.8 (Riket 51.3); 2021 44.1 / 41.5 (56.5); 2022 48.8 / 47.1 (60.8); 2023 54.3 / 54.2 (65.5); 2024 58.4 / 59.0 (69.1); 2025 60.0 / 62.0 (70.7). U00505 2020 35.6 / 29.8 ... 2025 55.0 / 56.8 (67.8). U00506 2020 42.5 / 40.9 ... 2025 67.4 / 68.6 (75.0). Anomaly: U00506 2024 max value 173.2 (>100%). Kolada returns no numerator/denominator, only the share (the `count` field in the JSON is the number of underlying units, not vehicles; not interpreted).

Whole geographic area KPIs (type A, all vehicles registered in the municipality; source SCB/Trafikanalys or Miljöfordon Sverige), 290 municipalities each year: U00501 "Fossiloberoende personbilar, andel av totalt antal bilar i det geografiska området (%)" 2020-2025 (Riket 12.2% 2020 to 26.0% 2025); U00503 / U00504 "Dieselbilar godkända för HVO100, andel (%) / antal/1000 inv" 2020-2025; N07935-N07949 "Bilar / Bensinbilar / Dieselbilar / Elbilar / Elhybridbilar / Laddhybridbilar / Etanolbilar / Gasbilar, antal/1000 inv and andel (%)" 2013-2025 (N07942/N07949 gas: 286-288 municipalities with data in 2023-2025). Riket elbilar andel 1.1% (2020) to 8.6% (2025); laddhybrid andel 2.5% to 7.4%. Not holder-specific (all vehicles in the area).

KPIs listed in the catalogue but not downloaded as irrelevant to vehicles: N45908 (renewable fuel end-use), N85xxx (transport emissions), N07713 (public charge points) etc.; U07488 (renewable fuel for waste collection) and U00502 are already on disk in `/home/user/zdata/kolada/`.

Catalogue metadata oddity: `publication_date` fields show 2027 dates; not used.

**Miljöfordon Sverige / Miljöfordonsdiagnos** (https://www.miljofordonsverige.se/tjanster/miljofordonsdiagnos-bas/ and /tjanster/miljofordonsdiagnosarkiv/; no login used): public xlsx "Bästa kommun/region, hela listan" for 2023-2026 (data 31 Dec of the prior year) and annual report PDFs 2021-2026. Seen in `best_kommun_2026_mfd.xlsx`: columns Typ, Län, Kommun, Total-poäng only (a ranking score, no vehicle counts or shares). Reports (PDF) contain top-20 tables; not parsed. Page text (seen): data come from Transportstyrelsen's vehicle register via Dun & Bradstreet and are the source of Kolada's U00502 family. Full per-municipality data are in the paid/login web tool (not accessed).

### 1.5 Norway (SSB)

- Car-level tables (metadata seen, saved in `no/ssb_metadata_only/`): 14020/Bilreg03 "Førstegangsregistrerte kjøretøy, etter type registrering og drivstofftype" and 12906/Bilreg01 (by region, Euro class, fuel). Dimensions: new vs imported used; fuel (El., hybrid ladbar/ikke ladbar ...); **no owner/sector dimension.** SSB table search for "eier" returns only the KOSTRA tables below.
- **Municipal fleet (job B analogue)**: SSB 13227 "Offentlige ladepunkt og kommunale nullutslippskjøretøy, 2020-kommunestruktur" (2015-2023) and 14725 "...(K)" (2024-2025), KOSTRA. Variables: "Person- og varebiler kommunen selv eier (antall)", "Nullutslippsperson- og varebiler kommunen selv eier (antall)" (13227) / "Nullutslippskjøretøy kommunen selv eier (antall)" (14725), "Andel nullutslippskjøretøy ... (prosent)", plus public charge points and electric cars per municipality. Downloaded CSV + metadata `no/ssb_13227_.../`, `no/ssb_14725_.../` (latin-1 encoded).
- Computed (municipal rows with 4-digit codes; municipalities reporting a value for owned cars/vans; sum of cars; sum of zero-emission; share): 13227: 2015 330 municipalities, 6,991 cars, 374 ZE (5.3%); 2016 333, 7,491, 351 (4.7%); 2017 341, 8,394, 467 (5.6%); 2021 350, 11,491, 2,028 (17.6%); 2022 356, 12,099, 2,623 (21.7%); **2023 identical to 2022 in every one of 472 rows (looks carried forward)**. 14725 (new municipal structure): 2024 357 municipalities, 15,107 cars, 4,755 ZE (31.5%); 2025 357, 15,729, 5,403 (34.4%). The break 2022/2023 to 2024 involves a different municipal structure and probably different method; do not splice without checking.
- Not covered: vehicles owned by county municipalities or municipal companies (unknown).

### 1.6 Denmark (Statistikbanken)

- API https://api.statbank.dk/v1 ; tables downloaded (`dk/`): BIL51 "New registrations of passenger cars by ownership, propellant and time" (monthly 2011M01-2026M10); BIL53 "New registration of motor vehicles by region, type of vehicle, terms of use, propellant" (monthly 2018M01-2026M10; downloaded All Denmark); BIL710 "Stock of passenger cars as per 1 January by region, ownership, propellant" (2018-2026; All Denmark). Also seen in listing: BIL52 (stock, monthly), BIL16/BIL17 (vans by ownership).
- Ownership categories (seen in metadata and file): Total, **Households**, **Industries** (BIL16/17: plus "Ownership not stated"); BIL53 "terms of use": Total, In households, In industries. **No public-sector category.** Fuel: Petrol, Diesel, LPG, N-gas, Electricity, Hybrid/petrol, Hybrid/diesel, Hydrogen, Ethanol (BIL51); BIL53 adds "Pluginhybrid", "Other propellant".
- Computed, new passenger cars, Industries vs Households, BEV ("Electricity"): 2011 450 vs 15; 2012 417 vs 113; 2013 395 vs 138; 2024 45,787 vs 43,250; 2025 66,435 vs 59,975; 2026 (Jan-Oct) 60,456 vs 80,200. Totals Industries vs Households: 2011 86,448 vs 83,252; 2024 111,161 vs 62,276; 2025 116,102 vs 69,293. BIL53 passenger cars (Industries vs Households) PHEV: 2018 981 vs 2,145; 2024 3,670 vs 3,397; 2025 1,965 vs 2,861; BEV 2018 728 vs 816; 2024 22,511 vs 66,526; 2025 29,786 vs 96,624. Note that BIL51 and BIL53 BEV counts for the same year differ (BIL51 2024 Industries BEV 45,787 vs BIL53 22,511); definitions not reconciled (to check).
- Vans (BIL53, Industries): BEV 2018 189; 2024 4,251; 2025 7,775; 2026 Jan-Oct 8,934.

### 1.7 Netherlands (CBS StatLine, OData)

- 86407NED "Verkeersprestaties personenauto's; kilometers, brandstof, type eigenaar" (2018-2025, annual; table dated 2026-11-05, preliminary): owner dimension "In bezit rechtspersonen" (companies; vehicles in dealer stock added to legal persons) vs "In bezit natuurlijke personen"; fuel incl. "volledig elektrisch (FEV)" and PHEV by second fuel. Measure used: "Nederlandse personenauto's in gebruik" (vehicles in use during the year, not new registrations). **No public sector.** Downloaded `nl/cbs_86407NED_personenauto_eigenaar_brandstof/`.
- Computed (cars in use) rechtspersonen vs natuurlijke personen, BEV / PHEV: 2018 37,319 / 81,614 vs 8,397 / 19,128; 2019 89,673 / 72,354 vs 17,781 / 31,011; 2020 141,404 / 62,852 vs 35,943 / 50,439; 2023 300,797 / 103,888 vs 162,554 / 172,911; 2024 370,422 / 135,329 vs 232,559 / 255,900; 2025 438,335 / 175,458 vs 307,636 / 373,967.
- 85622NED "Vrachtauto's en trekkers; bedrijfstak, kenmerken voertuigen" (2018-2024): SBI 2008 incl. "O Openbaar bestuur en overheidsdiensten" but only trucks/tractors, characteristics Euro class/weight/age/width/age, **no fuel**. Computed O: 1,630 (2018), 1,717 (2019), 1,833 (2020), 1,791 (2022), 1,957 (2023), 2,171 (2024) for Voertuigsoort code A018938 (label not read). Downloaded `nl/cbs_85622NED_vrachtauto_bedrijfstak/` (filtered subset only: the full table request returned HTTP 500).
- Other CBS tables checked by title only: 85239NED (Bedrijfsvoertuigen actief by region), 86361NED (vehicles active by fuel and age, no owner dimension seen), 85898NED (sold vehicles new/used by fuel).

### 1.8 United Kingdom (DfT)

- VEH1153 "Vehicles registered for the first time by body type, keepership and fuel type" (ODS; page https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-tables ; file https://assets.publishing.service.gov.uk/media/6aad561f3f8e4e96a6a66a38/veh1153.ods). Downloaded `uk/dft_veh1153_first_reg_bodytype_fuel_keepership/`. Keepership values seen: Private, Company, Disposal, Total ("Disposal" = not defined further in file); note in file: "registered keeper ... might not be the owner". Public sector not isolated. Fuel columns: Petrol, Diesel, Hybrid Electric (petrol/diesel), Plug-in Hybrid (petrol/diesel), Battery Electric, Range Extended Electric, Fuel Cell, Gas, Others. Annual from 2001 (GB), UK from July 2014; units thousands.
- Computed, Cars, United Kingdom, annual (thousands), Private vs Company, BEV / PHEV (petrol+diesel): 2016 5.544 / 3.720 vs 4.885 / 22.885; 2017 8.381 / 5.520 vs 5.532 / 27.200; 2018 7.908 / 6.808 vs 7.848 / 35.383; 2023 59.492 / 31.490 vs 254.730 / 109.547; 2024 67.188 / 38.633 vs 314.681 / 129.568; 2025 103.658 / 61.195 vs 369.567 / 165.410.
- Other VEH tables (VEH0105 stock by keepership and local authority, VEH1102, VEH0132/0142) also use private/company keepership (titles seen in page). Not downloaded.

### 1.9 Austria (Statistik Austria)

- Press release "Kfz-Neuzulassungen 2025" (20260114KfzNeuzulassungen2025.pdf) Tabelle 3 (seen): Pkw new registrations by "Fahrzeughalter:in": column "Juristische Personen, Firmen, Gebietskörperschaften" vs "Private Fahrzeughalter:innen", rows Benzin, Diesel, Elektro, Benzin/Elektro (hybrid), Diesel/Elektro (hybrid). 2025: legal persons etc. total 180,638, Elektro 42,696, Benzin/Elektro 56,435 (HEV and PHEV not separated); private total 104,340, Elektro 17,955, Benzin/Elektro 40,708. **Public bodies are bundled with firms.** Only 2025 downloaded; other months/years' press releases exist (links seen).
- OGD CSV OGD_fkfzul0759_OD_PkwNZL_1: Pkw-Neuzulassungen by make, monthly (metadata seen: attributes make, month, vehicle, count; CC BY 4.0); not downloaded. STATcube (statcube.at) interactive database not used (JS application). STATkompakt "Fahrzeugbestand 2025" PDF downloaded: mentions table "T63 - Kraftfahrzeuge und Anhänger nach Fahrzeughalter:in" (line seen); content not examined.

### 1.10 Spain (DGT)

- MATRABA microdata, monthly fixed-width files: https://www.dgt.es/microdatos/salida/<YYYY>/<M>/vehiculos/matriculaciones/export_mensual_mat_<YYYYMM>.zip (list on https://www.dgt.es/menusecundario/dgt-en-cifras/matraba-listados/matriculaciones-automoviles-mensual.html: December 2014 to October 2026). Record design PDF downloaded (`es/dgt_matraba_matriculaciones_design/`). One month downloaded and parsed to check the fields: June 2023 (`es/dgt_microdatos_matriculaciones_mensual_202306/export_mensual_mat_202306.zip`; 162,333 records, 147,934 new "N").
- Fields seen in the design PDF and confirmed by parsing the file: `PERSONA_FISICA_JURIDICA` (D = physical, X = legal), `SERVICIO` (3-char service code), `COD_PROPULSION_ITV` (0 gasolina, 1 diesel, 2 eléctrico, ... ), `RENTING` (S/N), `COD_TIPO` (vehicle type), municipality/province of the vehicle domicile, CO2, power; a column with BEV/PHEV/HEV/REEV category exists in the design (not parsed). **No field for owner sector (administración, ayuntamiento, Estado).** Since 1 Feb 2025 the VIN is truncated (page text, not verified).
- `SERVICIO` includes use-codes with a public flavour: A13 Policía, A14 Bomberos, A15 Protección civil y salvamento, A16 Defensa, A07 Ambulancia, A11 Basurero (and A01-A05, A12, A18, A20 as for-hire/commercial "Público"), and B00 Particular. These identify the use, not the holder. Counts for June 2023, new vehicles with service A13-A16 (all by legal persons, X): COD_TIPO 40: 23 with COD_PROPULSION 0 and 3 with 2 (electric); COD_TIPO 20: 21 with 1 (diesel), 2 with 2 (electric); COD_TIPO 25: 3 diesel. So municipal/state fleets for ordinary administrative use are not distinguishable from private companies.
- No other months downloaded. AEAT publishes registrations by legal vs natural person (from search result only; not opened).

### 1.11 Switzerland (ASTRA / BFS)

- ASTRA overview PDF "Übersicht Informationsprodukte Fahrzeugdaten" (2026-07-01) downloaded (`ch/astra_informationsprodukte_fahrzeugdaten/`). Open data (https://opendata.astra.admin.ch/ivzod/): NEUZU (new registrations, two-weekly), BEST (stock, monthly), E-Fahrzeugbestand and others, free. The datasets with holder fields (NEUZU_R, BEST_R, STAT_NEUZU, STAT_BEST) are fee-based under a framework contract (test files only; STAT_* only for statistical offices) (seen in PDF). I did not open the open NEUZU file, so I cannot confirm its fields beyond the PDF statement that the _R versions add location (PLZ), holder data and use. BFS PX API: the vehicle tables were not found in the PX list (px-x-1103... returned 400); not pursued.
- Blocked: holder-level data are paid/restricted; no request was made.

### 1.12 Finland (Traficom)

- PxWeb https://trafi2.stat.fi/PXWeb/api/v1/en/TraFi/ ; metadata of three tables saved in `fi/traficom_pxweb_metadata_only/`. Dimensions seen: Region, Make, Driving power (incl. plug-in hybrid), Year, Month (010_ensirek_tau_101 first registrations of passenger cars); Region, Vehicle class, Driving power, Year (030_ensirek_tau_103); Region, Make, Driving power, Year (030_kanta_tau_103 stock). **No holder/sector dimension.**

### 1.13 Not found / not reachable

- **Italy**: web search only. ACI "open data" (series by category, fuel, region, from PRA) and MIT "parco circolante" with residence municipality of the holder and fuel; ACI states holder identity data only on request (search snippets, not opened). No evidence of a holder-sector split; nothing downloaded.
- **Poland**: `https://api.cepik.gov.pl/pojazdy` request failed through the proxy (connection error, no HTTP status); dane.gov.pl CEPiK data not opened. Nothing downloaded; unverified whether the CEPiK public API has an owner field.
- **Belgium**: Statbel/FPS Mobility open data on registrations (search snippets only). The Flemish page https://www.vlaanderen.be/milieuvriendelijke-voertuigen/cijfers-en-statistieken has a heading "Inschrijvingen van nieuwe wagens in Vlaanderen per brandstof en per eigenaar" and text totals for BEV/PHEV 2016-2023; the owner categories are in a chart I could not see in the text. Unverified.
- **Ireland**: CSO tables TEA28, TEM28 (new private cars by make/model and fuel) and CEPHA30 opened (metadata): no owner dimension. Other CSO tables not opened.
- **Portugal**: search only (ACAP/IMT, dados.gov.pt: new vehicles by fuel and type); no owner split found. **Czechia**: search only (Ministry of Transport RSV statistics by make, type, fuel, district; owner data restricted); unverified.

## 2. Job C: CVD first-period compliance (2 Aug 2021 - 31 Dec 2025)

- **Commission/EU level**: the Commission page https://transport.ec.europa.eu/transport-themes/clean-transport/clean-and-energy-efficient-vehicles/clean-vehicles-directive_en (saved to `eu_commission_cvd_page/`) links only the 2013 report on the old Directive 2009/33/EC; it describes monitoring through TED. No Commission compilation of the first-period reports found as of 2026-12-05. Commission Implementing Regulation (EU) 2025/2606 (template for Article 10(2) reports, adopted December 2025) appeared in a search result (not opened); it says the Commission extracts contract-notice data from TED for Member States.
- **Germany**: national report submitted 17 April 2026 to the Commission (Bundestag Drucksache 21/6828, answer of the Federal Government, saved `de_cvd_reports/BT_Drs_21_6828.pdf`). Federal administration (incl. federal holdings) "erfüllt in ihrer Gesamtheit" the quotas; no breakdown by drive type is collected. The same answer gives 35,673 vehicles bought/leased/rented nationwide in the period, and 1,113 TED notices extracted. Drs. 21/6455 (a parliamentary question; the Green group per a search snippet; saved) not read in detail.
  - NOW GmbH "Elektromobilitätsmonitor" dashboard (Datenstand 08/2026): https://elektromobilitaetsmonitor.de/datastory/monitoring-saubere-fahrzeuge-beschaffungs-gesetz/ ; embedded Plotly HTML files saved (`de_cvd_reports/elektromobilitaetsmonitor_dashboards/`). Values seen in the HTML: since 2 Aug 2021 nationwide: Pkw and leichte Nfz (M1, M2, N1) "neu beschaffte" 9,268,952 of which clean 3,758,631 (40.6%) [target 38.5%]; schwere Nfz (N2, N3) 2,212,775, clean 565,460 (25.6%) [target 10%]; Busse (M3) 12,784, clean 5,199 (40.7%) of which emission-free 4,320 (33.8%) and other clean 879 (6.9%) [targets 45% / 22.5%]. Bar chart by period index 2-5 (labelled "Jahr"; calendar mapping not stated): light 23.8, 33.8, 39.0, 40.6%; heavy 31.2, 20.4, 28.2, 25.6%; buses emission-free 30.5, 43.6, 38.7, 33.8%. Data sources named on the page: TED, Datenservice Öffentlicher Einkauf (DÖE, from 25.10.2023), Länder data (LD). **The 9.27 million vehicle count is about 260 times the 35,673 in the Bundestag answer, consistent with unreliable eForms vehicle-count fields; treat the dashboard shares as unreliable until reconciled.**
  - Land level: Regierungspräsidium Karlsruhe, Baden-Württemberg (https://rp.baden-wuerttemberg.de/ ... Quoten_BW_1._Referenzzeitraum_SaubFahrzeugBeschG.pdf, saved): light 42.8% clean vs 38.5% required; heavy 28.6% vs 10%; buses 44.7% clean vs 45% (emission-free 35.8% vs 22.5%); data from the federal TED extraction up to 31 Dec 2023, own data from 2024. Schleswig-Holstein page (snippet only): its contracting authorities met the targets.
- **Sweden**: Transportstyrelsen runs the CVD reporting (e-service for reporting registration numbers per contract; page seen). Search summary (not verified on the page): reporting window 3 Nov 2025 - 1 Feb 2026 and a compilation to the Government due 15 March 2026; no result found. Separate state-agency series under SFS 2020:486 (see 1.3). Upphandlingsmyndigheten: no CVD results found.
- **Netherlands (RVO), Denmark (Miljøstyrelsen), France**: nothing published found. Denmark: Miljøstyrelsen user guide for Bekendtgørelse 1726/2021 describes per-contract reporting (title seen in search, not opened). France: SDES greening publication (1.2) is the nearest monitoring but covers the national LOM/ordonnance greening obligation by entity type, not the CVD report.

## 3. Uncertain / to check

1. DK BIL51 vs BIL53 BEV counts disagree for the same owner group and year; reconcile definitions before use.
2. SSB 13227: 2023 column identical to 2022; municipal structure break at 2024.
3. Germany FZ 24 stops at 2021 in what I could find; KBA's new Statistikportal could carry later holder tables behind interactive apps I could not query.
4. FR "Collectivité"/"Etat" categories in the SDES sheet are not defined in the notice I read (2 pages); whether "Collectivité" includes établissements publics and hospitals is unknown.
5. Sweden Trafa API holds 2023-2024 only for the owner-SNI tables; earlier years only in the annual xlsx (2016-2025 in "Fordon 2025" for PB1-PB9 tables; PB8 is a single 2025 cross-section).
6. Kolada: older KPI ids for municipal "miljöbilar" (before 2020) were not found in the catalogue; the Miljöfordonsdiagnos has run since 2010 per its text, so a pre-2020 series may exist elsewhere.
7. Licences: not checked per file, see SOURCES.md.
