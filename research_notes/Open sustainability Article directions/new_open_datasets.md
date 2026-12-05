# New open sustainability datasets (2023-2026) and the unasked global questions they could answer

Research date: 2026-12-05. Labels: **OPENED** = I loaded the page, file or API response myself in this session; **SEARCH** = search-engine summary only, not verified. "Not read" means I did not see that property and do not state it. Novelty checks were shallow (one or two web searches plus one OpenAlex query per topic), so every "no prior work found" below is provisional.

Access notes that apply throughout: `methanedata.unep.org` (UNEP IMEO Eye on Methane / MARS) returned a 403 bot-check page and `globalrenewableswatch.org` returned a 403 firewall page, so neither counts as opened. GitHub pages and the GitHub API are not reachable from this session for repositories that are not attached (a session restriction, not a block by the site), so GitHub-hosted files were not opened.

## 1. What are the major open datasets of 2023-2026?

### Takeaway
At least fifteen large datasets released or greatly expanded in 2023-2026 opened here with a working file or API and no login; the newest and least-used are the FTW global field-boundary map (April-May 2026), OGIM v3.1 (24 Nov 2026), Climate TRACE ownership data (described April 2026), the WorldPop gridding of Google's Open Buildings 2.5D Temporal (Nov 2025) and the EBA Pillar 3 data hub (Jan 2026). Several regimes named in the brief are not open data today: the EU Methane Transparency Database is not live, no public EUDR due-diligence or CBAM declarant data were found, no public California SB 253 database was found, and no open machine-readable CSRD/ESRS corpus was found.

### Cited Findings

**A. Asset-level emissions, methane and flaring**

- **Climate TRACE** (Climate TRACE coalition). OPENED page and API. Release 5.13.0 dated 24 Nov 2026 with monthly emissions through September 2026; page states "2,765,771 emissions sources" from "901,019,777 assets"; downloads by country and sector, a BigQuery copy (needs a Google Cloud account) and a public beta API; high-resolution geospatial files only on request; licence wording on the page is "Creative Commons 4.0". Size of downloads not read. — [Climate TRACE data page](https://climatetrace.org/data)
- Climate TRACE API returned asset records without a key: a coal plant (Vindhyachal, India) with activity in MWh, capacity, emission factor and owner "NTPC Ltd"; a steel plant (POSCO Gwangyang) with emission factor exactly 1.9 t CO2e per t steel; oil-and-gas field assets whose activity and emission-factor fields read "license restricted". OPENED. — [Climate TRACE API](https://api.climatetrace.org/v6/assets?limit=1)
- Climate TRACE ownership data: 18 emissions-intensive subsectors; full ownership trees (immediate, intermediate, ultimate owner with percentage stakes above 5%) cover assets responsible for 32% of global emissions, immediate owner only for another 14%; about 26,000 assets per tier; about 14,000 unique ultimate owners; built on Global Energy Monitor's Global Energy Ownership Tracker; sector CSVs on the downloads page; no state-ownership flag mentioned; the article gives no emissions-by-owner statistics. OPENED. — [Climate TRACE ownership article, 20 Apr 2026](https://climatetrace.org/news/understanding-and-using-climate-trace-ownership-data-for-emitting-assets)
- **Carbon Mapper plume catalogue** (Carbon Mapper; Tanager-1, EMIT, airborne). OPENED page and API. The public API answered without credentials: 47,445 plumes in total on 2026-12-05 (39,008 CH4 and 8,438 CO2 in follow-up calls a few minutes later; the one-plume difference is consistent with a new plume published in between), each with coordinates, sector code, instrument, timestamp and an emission rate; newest record observed 2026-11-05 by Tanager-1. The data page says API access requires registering through the portal, that use is for non-commercial public-good purposes, and that commercial use or redistribution needs review of the Terms of Use. Bulk size not read. — [Carbon Mapper data page](https://carbonmapper.org/data); [API response](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?limit=1)
- **SRON TROPOMI weekly methane plumes** (SRON). OPENED page and a CSV. Weekly CSV per week from week 1 of 2025 to week 48 of 2026; columns date, time, lat, lon, source rate (t/h) and uncertainty; only the clearest plumes, "initial verification" only; CC BY 4.0; method paper Schuit et al. 2023. Total plume count not read. — [SRON methane plume maps](https://www.sron.nl/methane-emissions/); [week 48 CSV](https://www.sron.nl/wp-content/uploads/sron_weekly_methane_plumes_2026_wk48_v20261130-1.csv)
- **NASA EMIT methane plume complexes** (NASA LP DAAC). OPENED metadata only. "EMIT L2B Estimated Methane Plume Complexes 60 m V002", start 2022-08-09, latitude band 54°S-54°N, 3,631 granules. File download not attempted. — [NASA CMR collection record](https://cmr.earthdata.nasa.gov/search/collections.json?short_name=EMITL2BCH4PLM)
- **UNEP IMEO Eye on Methane / MARS**. NOT OPENED (403 bot check). SEARCH: more than 5,000 alerts across 33 countries; about 13% of alerts receive a response (June 2026); only 10 countries at an 80% response rate; coal and waste alerts added in 2026; OGMP 2.0 members receive direct notifications. Whether plume records can be downloaded was not established. — [UNEP press release](https://www.unep.org/news-and-stories/press-release/unep-partners-ramp-efforts-address-major-methane-leaks-un-chief); [Eye on Methane](https://methanedata.unep.org/)
- **OGIM v3.1, Oil and Gas Infrastructure Mapping database** (Environmental Defense Fund / MethaneSAT). OPENED Zenodo record and API. Published 24 Nov 2026; about 7.6 million records (wells, offshore platforms, compressor stations, processing plants, LNG, refineries, pipelines); coverage widened from 150 to 190 countries; one GeoPackage of 3.79 GB; CC BY 4.0; new data-quality scores; companion paper "in review". Whether operator names are included was not stated on the page. — [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991)
- **World Bank Global Gas Flaring data** (World Bank GFMR, NOAA, Colorado School of Mines). OPENED page and file. Flare volumes for every individual flare location, 2012-2025, one XLSX of 47.1 MB (downloaded header returned HTTP 200), plus country-level volumes and intensity; 167 bcm flared in 2025 per the June 2026 tracker; no licence stated on the page. — [Global Gas Flaring Data](https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data)
- **Global Energy Monitor trackers**. OPENED page only. The Global Coal Plant Tracker's latest release is July 2026, updated twice a year; the fetched page showed no licence and a footer "All Rights Reserved"; the download mechanism (form or direct file) did not render, so I cannot confirm it is open without a request form. — [GEM coal plant tracker download page](https://globalenergymonitor.org/projects/global-coal-plant-tracker/download-data/)
- **ICMM Global Mining Dataset v2** (International Council on Mining and Metals). OPENED page. November 2026; 11,672 facilities in 151 countries and 48 commodities, of which 7,270 are in the public release (the rest withheld under S&P licensing); coordinates, commodity, asset type, confidence rating; no production or capacity; CC BY 4.0; Excel file. File not downloaded. — [ICMM Global Mining Dataset](https://www.icmm.com/en-gb/research/data/2025/global-mining-dataset)

**B. Energy and trade**

- **Ember China solar exports** (Ember, from customs records). OPENED page and CSV. Monthly exports by destination country from January 2017; columns for items, kg, USD, price and "Capacity (MW)"; 3.5 MB CSV; last update 20 Nov 2026; CC-BY-4.0. — [Ember China solar PV exports](https://ember-energy.org/data/china-solar-exports-data/); [CSV](https://files.ember-energy.org/public-downloads/customs/outputs/mart_solar_exports_full_release_monthly.csv)
- **Global Renewables Watch** (Microsoft, Planet, The Nature Conservancy). Site NOT OPENED (403). OPENED preprint: 375,197 wind turbines and 86,410 solar PV installations detected quarterly from 2017 Q4 to 2024 Q2, each with construction quarter and prior land cover from the 300 m ESA CCI map of 2018. Data URL and data licence not read. — [Global Renewables Watch preprint](https://arxiv.org/html/2503.14860v1)
- **IMF PortWatch**. OPENED landing page only; my guessed API endpoint failed, so no file or API response opened and no properties read. — [PortWatch](https://portwatch.imf.org/)
- **Open customs microdata**. SEARCH: no open government transaction-level release was confirmed for Chile, Colombia or Peru; the bill-of-lading sources found were commercial. — [S&P PIERS listing](https://www.marketplace.spglobal.com/en/datasets/bill-of-lading-piers-(277))

**C. Land, buildings, agriculture, forests**

- **FTW Global Map: first global field-boundary map at 10 m** (Microsoft AI for Good, Taylor Geospatial, Washington University, NASA Harvest and others). OPENED preprint and catalogue file. 3.17 billion polygons (1.62 billion for 2024, 1.55 billion for 2025) in 241 countries and territories; after the default confidence filter 864 million (2024) and 844 million (2025); GeoParquet, PMTiles and Zarr; a 500 m confidence layer; CC BY; a 2nd edition already supersedes the 1st and counts must not be summed across editions. Total size not stated. Validation: mean pixel recall 0.85 across 24 countries; training data are 17 European countries out of 24; in Zambia the map gave a median field of 0.07 ha against 0.31 ha in an independent dataset (over-fragmentation). — [FTW global map preprint, 11 May 2026](https://arxiv.org/abs/2605.11055); [FTW catalogue](https://data.source.coop/ftw/global-data/llms.txt)
- **Google Open Buildings 2.5D Temporal** (Google Research). OPENED page and bucket listing. Annual building presence, height and fractional counts for 2016-2023 at about 4 m effective resolution over about 58 million km² of Africa, South and South-East Asia, Latin America and the Caribbean; CC BY 4.0 or ODbL; public cloud bucket of GeoTIFF tiles and an Earth Engine collection; height error of 1.5 m was evaluated only in North America, Europe and Japan; no release after 2023. Total size not stated. — [Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/); [bucket listing](https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o?maxResults=3&prefix=v1/)
- **WorldPop gridded building stock from Open Buildings 2.5D Temporal** (WorldPop, University of Southampton). OPENED directory. Per-country folders under three confidence thresholds (0.3, 0.4, 0.5), release statement dated 11 Nov 2025. Resolution, variables, file sizes and licence not read. A companion paper is indexed as "A temporally harmonised gridded building-stock dataset for the Global South, 2016-2023" (Gates Open Research, 2026). — [WorldPop directory](https://data.worldpop.org/repo/prj/Google_OBT_v2_5/v1/); [companion paper DOI](https://doi.org/10.12688/gatesopenres.16394.1)
- **JRC/Copernicus global river flood hazard maps v2.1.2**. OPENED README. Flood water depth at 3 arc-seconds (about 90 m), global land, river floods only, seven return periods; README updated 12 Jan 2026. Licence not read. — [JRC flood hazard README](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/README.txt)
- **GlobalBuildingAtlas** (TU Munich). SEARCH-level for the main product (data paper in Earth System Science Data, 2025, 161 citations in OpenAlex). OPENED one derived Zenodo record: "GlobalBuildingAtlas tiles Europe", 46 files, 16.5 GB, CC BY-NC 4.0. — [GBA tiles Europe](https://zenodo.org/records/18361667)
- **Overture Maps**. OPENED bucket listing only: releases 2026-10-21.0 and 2026-11-18.0 present. No other property read. — [Overture release listing](https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/)
- **Meta/WRI canopy height**. OPENED bucket listing only (folder `forests/v1/`). No other property read. — [Meta forests bucket listing](https://dataforgood-fb-data.s3.amazonaws.com/?list-type=2&prefix=forests/v1/&delimiter=/)
- **DIST-ALERT global vegetation disturbance alerts** (University of Maryland GLAD, NASA OPERA). OPENED landing page (title only). SEARCH: 30 m alerts for all vegetation, not only forest; a WRI classification layer found that in 2023 cropland dynamics made up one third of classified disturbances and 4% were linked to potential land conversion, with validation outside forests "forthcoming". — [GLAD DIST-ALERT](https://glad.umd.edu/dataset/DIST-ALERT); [WRI Land Disturbance Alert Classification System](https://www.wri.org/research/land-disturbance-alert-classification-system)

**D. Oceans**

- **Global Fishing Watch**. OPENED data-availability page. Download portal holds AIS fishing effort, Sentinel-1 SAR vessel detections (updated daily), SAR fixed infrastructure (monthly), Sentinel-2 detections, voyages, anchorages; licence and whether an account is needed were not stated on the page I read. SEARCH: SAR vessel detections downloadable since 31 May 2024; version 5 pipelines launched in 2026. — [GFW data availability](https://globalfishingwatch.org/global-fishing-watch-data-availability/)

**E. Emissions inventories, corporate and financial disclosure, regulation**

- **PRIMAP-hist v2.7** (PIK). OPENED Zenodo API. National emissions 1750-2024, published 15 Sep 2025, 19 files, 1.11 GB, CC BY-NC-SA 4.0. SEARCH: for developing countries its preferred source is the Common Reporting Tables submitted with Biennial Transparency Reports. — [PRIMAP-hist v2.7](https://zenodo.org/records/17090760)
- **Tidy GHG Inventories v1.3**. OPENED. National inventories from UNFCCC Common Reporting Tables for 86 countries, 41 leaf sectors, CO2, CH4, N2O and F-gases, 19 MB of XLSX, CC BY 4.0; not complete enough for global totals; no activity data. — [Tidy GHG Inventories](https://zenodo.org/records/17192657)
- UNFCCC first Biennial Transparency Reports page did not load (212-byte response). SEARCH: 110 reports submitted as at 30 Sep 2025; a second round is under way. — [UNFCCC BTR synthesis](https://www.unfccc.int/node/650536/)
- **GLEIF LEI records**. OPENED API: 3,518,488 legal-entity records, golden copy dated 2026-12-05. Licence not read. — [GLEIF API](https://api.gleif.org/api/v1/lei-records?page%5Bsize%5D=1)
- **EBA Pillar 3 data hub**. OPENED page. Public since January 2026; prudential disclosures of EEA institutions, reference dates from June 2025; free; data extracted from XBRL-CSV submissions; the page does not say whether ESG templates (financed emissions, green asset ratio) are included. The portal itself did not load for me (redirect loop). — [EBA Pillar 3 data hub](https://www.eba.europa.eu/risk-and-data-analysis/pillar-3-data-hub)
- **CSRD/ESRS statements**. SEARCH: no open machine-readable corpus of 2025-2026 statements found; the LMU "Sustainability Reporting Navigator" dataset covers 2014-2023 reports of the 600 largest listed European companies. OPENED: filings.xbrl.org API serves ESEF filings; I did not verify any ESRS-tagged sustainability data there. — [LMU news on the dataset](https://www.lmu.de/en/newsroom/news-overview/news/sustainability-reports-what-ten-years-of-corporate-data-reveal-and-conceal-6efc8362.html); [filings.xbrl.org API](https://filings.xbrl.org/api/filings?page%5Bsize%5D=1)
- **EU Methane Regulation transparency database**: not live. OPENED: the Commission "is preparing" it; on 19 Nov 2026 the co-legislators provisionally agreed to postpone certain importer requirements by two years. — [European Commission methane page](https://energy.ec.europa.eu/topics/carbon-management-and-fossil-fuels/methane-emissions_en)
- **EUDR**: application date 30 Dec 2026 for large and medium firms; nothing found on public access to due-diligence statements. SEARCH. — [Commission notice on EUDR delay](https://trade.ec.europa.eu/access-to-markets/en/news/delay-until-december-2026-and-other-developments-implementation-eudr-regulation)
- **EU CBAM**: OPENED the definitive-regime page and the default-values Excel (642 kB, "DVs as adopted_v20260204.xlsx"). SEARCH: no public declarant-level data; more than 4,100 authorised declarants in January 2026; Q1 2026 certificate price €75.36/t. — [CBAM definitive regime](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/cbam-definitive-regime_en)
- **EU State aid Transparency Award Module**. OPENED public search page (title only); export not tested. — [State Aid Transparency Public Search](https://webgate.ec.europa.eu/competition/transparency/public?lang=en)
- **EU ETS**: EUETS.INFO served only a script shell to my client, so no property read; the Commission's Union Registry page opened (title only). — [Union Registry](https://climate.ec.europa.eu/eu-action/eu-emissions-trading-system-eu-ets/union-registry_en)
- **California SB 253**: SEARCH: first Scope 1 and 2 reports were due 10 Nov 2026; no public database of filings found. — [CARB corporate climate disclosure page](https://ww2.arb.ca.gov/our-work/programs/corporate-ghg-reporting/corporate-disclosure-climate-data)
- **EPREL (EU energy-label product registry)**. OPENED public site (title only). SEARCH: about 1.3 million models registered by 2022. — [EPREL](https://eprel.ec.europa.eu/screen/home)
- **ADEME energy performance certificates (France)**. OPENED API: 16,140,637 certificate records for existing dwellings. France only. — [ADEME DPE API](https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines?size=1)

**F. Surveys and text corpora**

- **Lloyd's Register Foundation World Risk Poll**. OPENED data page. 140 countries, over 143,000 people in the latest poll, 570,475 interviews across four rounds, "freely available to download and use (with attribution)", full dataset on GitHub releases (not opened from this session), file corrected 2 Sep 2026. SEARCH: the 2024 waste module found 41% of households dispose of waste in an uncontrolled way and 14% burn it openly (37% in low-income countries). — [World Risk Poll data](https://www.lrfoundation.org.uk/world-risk-poll-data); [Gallup summary](https://news.gallup.com/poll/649931/adults-worldwide-live-households-burn-waste.aspx)
- **Climate Policy Radar full-text corpus** (laws, policies, UNFCCC submissions). OPENED Hugging Face API: CC-BY-4.0, 10-100 million rows, Parquet files of about 100 MB each, last modified 29 Oct 2025, flagged "gated: auto" (access needs a Hugging Face account to accept terms, so not open under the brief's rule). — [Climate Policy Radar dataset](https://huggingface.co/datasets/ClimatePolicyRadar/all-document-text-data)

### Inferences
- The datasets that are both very new and verifiably open without an account are concentrated in remote sensing and asset registries (FTW fields, OGIM v3.1, Open Buildings temporal, Carbon Mapper, SRON, flaring sites, Climate TRACE). The mandatory-disclosure regimes named in the brief have mostly not produced open microdata yet.
- Climate TRACE asset emission factors for steel look like technology-route defaults (1.9 t/t for a blast-furnace plant), so its asset series probably measure activity change better than intensity change. This limits any "independent verification of company claims" design.
- Carbon Mapper's terms (non-commercial, redistribution restricted) and Climate TRACE's partly restricted fields should be read in full before a replication package is planned.

### Gaps
- Not checked at all in this session: groundwater and reservoir products (SWOT, Global Dam Watch beyond its title page), air-pollution reanalyses, national beneficial-ownership and land registries, open tender and concession registries, environmental enforcement databases, EU ETS registry content, THETIS-MRV ship data content, subsidy databases other than the State aid module.
- Sizes are unknown for FTW, Open Buildings temporal, the WorldPop grids, the JRC flood maps and Climate TRACE downloads.
- The Global Energy Monitor download route, Global Fishing Watch account requirement, and whether the IMEO portal offers downloads were not established.
- Whether OGIM v3.1 carries operator names was not stated on its record page.

## 2. For each dataset: what has been published with it, and what obvious global question has not been asked?

### Takeaway
The heavily mined datasets (methane plume detectors, the plastic-pollution inventory, Global Fishing Watch) already have Nature and Science papers; the least-used are the ones released in the last 12-18 months, where the data papers explicitly list the obvious analyses as future work (field-size distributions and change for FTW; siting analysis for Global Renewables Watch) or where only single-city studies exist (Open Buildings temporal).

### Cited Findings
- **Methane plumes**: Schuit et al. 2023 (TROPOMI detection) has 213 citing works; among them "Global satellite survey reveals uncertainty in landfill methane emissions" (Nature, 2025) and "The Carbon Mapper emissions monitoring system" (Atmospheric Measurement Techniques, 2025). OPENED (OpenAlex). So a global landfill survey is done. — [OpenAlex cited-by list](https://api.openalex.org/works?filter=cites:W4386861335&sort=cited_by_count:desc)
- Operator attribution of plumes has been done only by NGOs and only for US basins (one Tanager-1 report named an operator for about a third of 1,097 plumes; another linked 59% of 96 plumes); no global comparison of OGMP 2.0 members with non-members was found; the only item on MARS outcomes in OpenAlex is a 2026 conference abstract. SEARCH and OPENED (OpenAlex). — [Carbon Mapper persistent super-emitters article](https://carbonmapper.org/articles/persistent-methane-super-emitters); [EGU 2026 abstract](https://doi.org/10.5194/egusphere-egu26-19379)
- **Flaring pledges**: a working paper by S. Chang (blog dated 18 Nov 2025) pairs block-level data for North and West Africa with VIIRS flares and Sentinel-5P methane and reports that "Zero Routine Flaring" signatories cut flaring about 37% within three years, with blocks divested to uncommitted operators flaring 153% more; a second 2026 working paper is titled "Passing the Torch: Climate Activism, Asset Sales, and Natural Gas Flaring". OPENED (blog) and OPENED (OpenAlex title). This question is largely taken. — [ECGI blog](https://www.ecgi.global/publications/blog/do-corporate-climate-pledges-actually-clean-up-oil-operations-in-africa-yes); [SSRN DOI](https://doi.org/10.2139/ssrn.7448958)
- **FTW global fields**: the preprint reports validation only. It does not report field-size distributions by country, shares of fields below 1 or 2 ha, a comparison with the crowdsourced field-size map of Lesiv et al., or any 2024-2025 change; temporal change and crop-type integration are listed as future work. OPENED. The older global baseline is Lesiv et al. (crowdsourced, 2018). SEARCH. — [FTW preprint](https://arxiv.org/html/2605.11055); [Lesiv et al. data](https://zenodo.org/record/6651481)
- **Open Buildings 2.5D Temporal**: published uses found are a Nairobi informal-settlement study (ISPRS Archives 2025), a Panama sprawl conference paper, a Kerala working paper and the WorldPop gridding; no flood-exposure analysis found in two searches and one OpenAlex query. OPENED (OpenAlex) and SEARCH. — [Nairobi study](https://doi.org/10.5194/isprs-archives-xlviii-m-7-2025-245-2025)
- The benchmark for flood exposure growth is Rentschler et al. (Nature, 2023): settlements grew 85% to 1.28 million km² over 1985-2015 and the area in the highest flood-hazard class grew 122%; 36,500 km² was built in the highest-risk zones, 82% of it in low- and middle-income countries. It ends in 2015 and measures area, not height or volume. SEARCH. — [Rentschler et al. 2023](https://www.nature.com/articles/s41586-023-06468-9)
- **Global Renewables Watch**: 21 citing works in OpenAlex; the land-related ones are regional (photovoltaics in Central Asia, Earth's Future 2026) or national. The preprint lists siting against conservation assets as an intended use, not a result. OPENED. — [GRW preprint](https://arxiv.org/html/2503.14860v1)
- **Chinese solar exports**: Ember's own analysis (26 Aug 2026) estimates 23 GW exported to Africa in the 12 months to June 2026 and assumes 73% of exports are installed, calibrated on the EU and five other countries; it does not compare with official African statistics or IRENA. OPENED. No journal article on the export-versus-statistics gap was found in OpenAlex. — [Ember African solar analysis](https://ember-energy.org/latest-insights/the-take-off-in-african-solar-that-official-statistics-cant-yet-see/chapter-1-africas-solar-boom-accelerates-into-2026)
- **National inventories**: Banja et al. (Earth System Science Data, Nov 2025) compare EDGAR with UNFCCC inventories for G20 and Annex I countries: CO2 agrees, CH4 and N2O diverge. Related: an inventories-versus-inversions methane assessment (Communications Earth & Environment, 2024) and a LULUCF Data Hub (ESSD Discussions, 2026). SEARCH and OPENED (OpenAlex). — [Banja et al. 2025](https://essd.copernicus.org/articles/17/6461/2025/)
- **State aid and the EU ETS**: a National Bank of Belgium working paper (No. 461) builds a dataset of support to energy-intensive industries from State aid transparency data and studies ETS installations after the carbon-price rise (high-exposed installations cut emissions almost 25% relative to low-exposed over 2017-2023). SEARCH. — [NBB Working Paper 461](https://nbb.be/doc/ts/publications/wp/wp461en.pdf)
- **Corporate targets**: studies of SBTi firms rely on self-reported emissions (102 companies, Nature Communications 2023; 146 companies, 2025). SEARCH. No study using asset-level independent estimates was found. — [Nature Communications 2023](https://www.nature.com/articles/s41467-023-38989-2)
- **State ownership of emissions**: the closest work is Columbia CGEP's "preliminary inventory" of state-owned-enterprise emissions (2022). SEARCH. No analysis using Climate TRACE ownership data was found. — [CGEP preliminary inventory](https://www.energypolicy.columbia.edu/publications/greenhouse-gas-emissions-state-owned-enterprises-preliminary-inventory)
- **CBAM default values**: recent working papers are single-country (Malaysia) or product-level incidence models; no comparison of defaults with plant-level intensities was found. OPENED (OpenAlex titles). — [SSRN DOI](https://doi.org/10.2139/ssrn.7605818)
- **World Risk Poll waste module**: only the foundation's own report "A World of Waste" (2024) was found; no peer-reviewed microdata analysis. SEARCH. — [LRF report](https://www.lrfoundation.org.uk/publications/a-world-of-waste-risks-and-opportunities-in-household-waste-management)
- **Plastic pollution inventory** (Cottom et al., Nature 2024): 432 citing works, including Science 2024 on mismanagement pathways. OPENED (OpenAlex). Well used. — [OpenAlex cited-by list](https://api.openalex.org/works?filter=cites:W4402220812&sort=cited_by_count:desc)
- **Global Fishing Watch SAR mapping** (Paolo et al., Nature 2024): 360 citing works, including Science papers on whale-ship collision risk and cumulative ocean impacts. OPENED (OpenAlex). Well used. — [OpenAlex cited-by list](https://api.openalex.org/works?filter=cites:W4390535614&sort=cited_by_count:desc)
- **DIST-ALERT**: method paper "Rapid monitoring of global land change" (Nature Communications, 2025); no validated global estimate of non-forest ecosystem conversion was found. OPENED (OpenAlex) and SEARCH. — [Nature Communications 2025](https://doi.org/10.1038/s41467-025-64014-9)
- **Energy-label registry**: one bunching study on washing machines (Kesselring) was found; whether it uses EPREL was not established. SEARCH. — [Kesselring paper](https://ec.europa.eu/economy_finance/arc2023/documents/papers/Kesselring%20%20A.%20-%20Energy%20Labels%20in%20the%20European%20Union%20Consumer%20Inattention%20and%20Producer%20Responses.pdf)

### Inferences
- Unasked questions by dataset: FTW (how large are the world's fields, and where are they consolidating?); Open Buildings temporal (is the Global South building up or out, and where relative to hazard?); OGIM v3.1 and plume catalogues (which kinds of site and which jurisdictions produce repeat super-emitters, and do alerts change anything?); Climate TRACE ownership (who ultimately owns the world's emitting assets, governments or private capital?); Ember exports (how much solar exists that statistics do not record?); flare-site file (largely answered for pledges); World Risk Poll (how much waste burning do inventories miss?).
- Landfill methane, MPA fishing compliance, plastic leakage and flaring pledges should be treated as taken.

### Gaps
- OpenAlex could not find the OGIM data paper by title, so its citing works were not listed.
- I did not check who has used the World Bank flare-site file beyond the two pledge papers, nor the EBA hub, GLEIF or ICMM datasets.
- Datasets listed in section 1 with "title only" were not checked for prior use.

## 3. Which pairs of datasets, never joined before, would answer a consequential question?

### Takeaway
Seven joins look both feasible and unpublished on the evidence gathered; the two with the cleanest keys are building growth × flood hazard (both gridded) and asset emissions × ownership trees (already keyed by Climate TRACE asset and company identifiers).

### Cited Findings
- Buildings over time × flood hazard: annual building presence and height for 2016-2023 exist per country in gridded form, and a 90 m global river-flood depth map for seven return periods is on an open server. OPENED both. No joint analysis found. — [WorldPop directory](https://data.worldpop.org/repo/prj/Google_OBT_v2_5/v1/); [JRC flood README](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/README.txt)
- Asset emissions × ownership trees: Climate TRACE links about 26,000 assets (32% of global emissions) to ultimate owners with percentage stakes, and its API returns owner identifiers per asset. OPENED. — [Climate TRACE ownership article](https://climatetrace.org/news/understanding-and-using-climate-trace-ownership-data-for-emitting-assets)
- Satellite plumes × infrastructure registry: 39,008 methane plumes with coordinates and rates (Carbon Mapper), weekly TROPOMI plumes (SRON) and 7.6 million infrastructure records in 190 countries (OGIM v3.1). OPENED all three. Global site-type and repeat-emitter attribution not found. — [OGIM v3.1](https://zenodo.org/records/24505991)
- Customs-derived solar shipments × official capacity statistics × satellite-detected utility-scale plants: monthly MW by destination since 2017 (Ember) and dated plant polygons to mid-2024 (Global Renewables Watch). OPENED Ember CSV and GRW preprint. — [Ember CSV](https://files.ember-energy.org/public-downloads/customs/outputs/mart_solar_exports_full_release_monthly.csv)
- Field polygons × anything field-scaled (crop type, pesticide load, tree cover, farm-size census): 864 million filtered polygons for 2024. OPENED. No downstream join published. — [FTW preprint](https://arxiv.org/abs/2605.11055)
- Dated solar and wind sites × natural-land or biodiversity layers: prior land cover was assigned from a 300 m map only. OPENED. — [GRW preprint](https://arxiv.org/html/2503.14860v1)
- State aid awards × EU ETS operators: partly joined at country-industry level in the NBB paper; a firm-level match was not confirmed. SEARCH. — [NBB Working Paper 461](https://nbb.be/doc/ts/publications/wp/wp461en.pdf)
- Survey-reported waste burning × modelled burning inventory: first globally comparable survey measure of household waste practices (World Risk Poll 2024). SEARCH. — [LRF report](https://www.lrfoundation.org.uk/publications/a-world-of-waste-risks-and-opportunities-in-household-waste-management)

### Inferences
- "Disclosures × independent measurement" is not yet feasible at scale from open data: the disclosure side (CSRD, SB 253, CBAM declarations, methane importer reports) is not open, and the independent side (Climate TRACE) uses default factors in some sectors.
- "Trade microdata × deforestation" and "concessions × alerts" could not be assessed: no open customs microdata was confirmed and concession registries were not checked.
- GLEIF parent links (3.5 million entities) are a possible bridge between ETS account holders, State aid beneficiaries and Climate TRACE owners, but I did not verify shared identifiers.

### Gaps
- For none of the seven pairs did I download both sides and test the join.
- Whether Climate TRACE ownership CSVs let one identify government ultimate owners without manual work is unknown (no state flag mentioned).

## 4. Candidate directions, ranked

### Takeaway
Ten candidates follow in rank order. I would do number 1 first (new construction in flood zones across the Global South, 2016-2023): both inputs opened without an account, no prior join was found, the estimand is one number with a clear benchmark (a 2023 Nature paper that stops in 2015 and has no height data), and its main risks can be tested in a short gate. Candidate 4 (unrecorded solar) is the cheapest to gate (a 3.5 MB file) but has the weakest novelty because Ember has published the African case.

### Cited Findings

**1. Building up in harm's way.** Claim: "Of the building volume added across the Global South between 2016 and 2023, __% lies inside the 1-in-100-year river floodplain, against __% of the 2016 stock."
- Data: WorldPop per-country grids of Google Open Buildings 2.5D Temporal (direct HTTP folders); JRC river flood depth maps (open FTP/HTTP tiles). OPENED both. — [WorldPop directory](https://data.worldpop.org/repo/prj/Google_OBT_v2_5/v1/); [JRC README](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/README.txt)
- Size: not read; process one country at a time and discard, which should fit 15 GB; no GPU. The raw 50 cm rasters are not needed.
- Prior work: Rentschler et al. 2023 (to 2015, area only). SEARCH. New here: 2016-2023, height and volume, building counts. — [Rentschler et al. 2023](https://www.nature.com/articles/s41586-023-06468-9)
- Main risk: year-to-year noise in the Sentinel-2-derived layers, and height accuracy never evaluated in the Global South. OPENED. The open flood map covers river floods only. — [Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/)
- Consequence: the dataset covers about 58 million km²; low- and middle-income countries hold 89% of flood-exposed people. OPENED / SEARCH. — [Rentschler et al. 2022](https://www.nature.com/articles/s41467-022-30725-6)

**2. Who owns the world's emissions.** Claim: "Governments are the ultimate owners of assets producing __% of the emissions that can be traced to an owner, and state-owned assets' emissions changed by __% over 2021-2026 against __% for privately owned assets."
- Data: Climate TRACE sector downloads with ownership CSVs, or the API. OPENED API. — [Climate TRACE data](https://climatetrace.org/data)
- Size: not read; about 26,000 owned assets, so small.
- Prior work: CGEP 2022 preliminary inventory of state-owned enterprises. SEARCH. New here: asset-level, stake-weighted, multi-sector, with trends. — [CGEP inventory](https://www.energypolicy.columbia.edu/publications/greenhouse-gas-emissions-state-owned-enterprises-preliminary-inventory)
- Main risk: no state-ownership flag, so about 14,000 ultimate owners need automated classification; asset trends may reflect modelled activity with fixed factors. OPENED. — [Climate TRACE ownership article](https://climatetrace.org/news/understanding-and-using-climate-trace-ownership-data-for-emitting-assets)
- Consequence: ownership trees cover 32% of global emissions, with another 14% at immediate-owner level. OPENED (same source).

**3. Where super-emitters recur.** Claim: "__% of satellite-detected oil and gas methane emission comes from sites seen emitting more than once, and __% of it lies in jurisdictions with no alert response."
- Data: Carbon Mapper API (39,008 CH4 plumes), SRON weekly CSVs, OGIM v3.1 (3.79 GB). OPENED all. — [Carbon Mapper API](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?limit=1); [OGIM v3.1](https://zenodo.org/records/24505991)
- Size: under 6 GB in total; fits.
- Prior work: US-only NGO operator attributions; landfill sector done in Nature 2025. SEARCH / OPENED. — [OpenAlex cited-by list](https://api.openalex.org/works?filter=cites:W4386861335&sort=cited_by_count:desc)
- Main risk: uneven satellite revisit makes recurrence and country comparisons a function of where the instruments looked; Carbon Mapper terms restrict redistribution; the MARS response data could not be opened. OPENED. — [Carbon Mapper data page](https://carbonmapper.org/data)
- Consequence: more than 5,000 MARS alerts in 33 countries with about 13% answered. SEARCH. — [UNEP press release](https://www.unep.org/news-and-stories/press-release/unep-partners-ramp-efforts-address-major-methane-leaks-un-chief)

**4. The solar that statistics cannot see.** Claim: "Chinese customs records imply __ GW of solar shipped to __ countries since 2017 that does not appear in official capacity statistics."
- Data: Ember export CSV (3.5 MB, CC-BY-4.0). OPENED. Official capacity series (IRENA statistics page loaded, content not read). — [Ember CSV](https://files.ember-energy.org/public-downloads/customs/outputs/mart_solar_exports_full_release_monthly.csv)
- Size: megabytes.
- Prior work: Ember's African analysis, grey literature. OPENED. New here: all countries, an explicit comparison with official statistics, and a check against satellite-detected plants. — [Ember African solar analysis](https://ember-energy.org/latest-insights/the-take-off-in-african-solar-that-official-statistics-cant-yet-see/chapter-1-africas-solar-boom-accelerates-into-2026)
- Main risk: exports are not installations (Ember's ratio is 73%, range about 60-90%), value-to-MW conversion, stockpiling and re-exports; Ember could publish the global version itself. OPENED (same source).
- Consequence: 23 GW shipped to Africa alone in 12 months, up 53%. OPENED (same source).

**5. The size of the world's fields.** Claim: "__% of the world's annual cropland is in fields smaller than 1 ha, and median field size ranges from __ ha to __ ha across countries."
- Data: FTW global GeoParquet on Source Cooperative (CC BY). OPENED catalogue. — [FTW catalogue](https://data.source.coop/ftw/global-data/llms.txt)
- Size: not stated; 864 million polygons after filtering will exceed 15 GB, so read area columns remotely by partition or sample.
- Prior work: Lesiv et al. 2018 (crowdsourced). SEARCH. The FTW preprint reports no size distribution. OPENED. — [FTW preprint](https://arxiv.org/html/2605.11055)
- Main risk: the map over-fragments smallholder fields (Zambia median 0.07 ha against 0.31 ha) and was trained mostly on Europe, so the result is least reliable where it matters most; the authors list this analysis as their own future work. OPENED (same source).
- Consequence: 241 countries and territories covered. OPENED (same source).

**6. The carbon price net of state aid.** Claim: "For each euro of carbon cost borne by EU ETS industrial installations in 2021-2025, their owners received €__ in notified State aid."
- Data: State Aid Transparency search (page opened; export untested); EU ETS registry (not read). — [State Aid Transparency Public Search](https://webgate.ec.europa.eu/competition/transparency/public?lang=en)
- Size: not read; likely small tables.
- Prior work: NBB Working Paper 461 uses the same transparency data at country-industry level. SEARCH. — [NBB Working Paper 461](https://nbb.be/doc/ts/publications/wp/wp461en.pdf)
- Main risk: firm matching without shared identifiers; EU only; partly anticipated by the NBB paper.
- Consequence: no sourced figure obtained in this session.

**7. Where the solar and wind boom landed.** Claim: "__% of the solar area and __% of wind turbines built between 2018 and mid-2024 replaced natural land."
- Data: Global Renewables Watch (site blocked for me; repository not opened). Preprint OPENED. — [GRW preprint](https://arxiv.org/html/2503.14860v1)
- Size: not read.
- Prior work: regional studies only among 21 citing works; the authors assigned prior land cover at 300 m but report no shares in the version read. OPENED.
- Main risk: data access not verified; the dataset's own authors include a conservation organisation and name this use.
- Consequence: 86,410 solar installations and 375,197 turbines. OPENED (same source).

**8. What countries report against what is observed.** Claim: "Across the __ developing countries that filed a first transparency report, reported methane is __% below independent estimates."
- Data: Tidy GHG Inventories (19 MB, CC BY 4.0), PRIMAP-hist (1.1 GB, CC BY-NC-SA). OPENED. — [Tidy GHG Inventories](https://zenodo.org/records/17192657)
- Prior work: Banja et al. 2025 already did G20 and Annex I. SEARCH. — [Banja et al. 2025](https://essd.copernicus.org/articles/17/6461/2025/)
- Main risk: crowded field; incomplete country coverage (86 countries).
- Consequence: global emissions were 53.2 Gt CO2e in 2024. SEARCH. — [EDGAR 2025 report](https://edgar.jrc.ec.europa.eu/report_2025)

**9. Waste burning that inventories miss.** Claim: "Survey responses imply __ billion people live in households that burn waste, __ times the number assumed in emission inventories."
- Data: World Risk Poll microdata (GitHub; not opened here). Page OPENED. — [World Risk Poll data](https://www.lrfoundation.org.uk/world-risk-poll-data)
- Prior work: the foundation's report gives the headline 14%. SEARCH. — [Gallup summary](https://news.gallup.com/poll/649931/adults-worldwide-live-households-burn-waste.aspx)
- Main risk: the survey measures practice, not mass; the headline is already public.
- Consequence: 41% of households dispose of waste in an uncontrolled way. SEARCH (same source).

**10. Are CBAM defaults punitive, and for whom.** Claim: "CBAM default values exceed production-route-based intensities for __% of covered import value."
- Data: Commission default-values Excel (642 kB). OPENED. Climate TRACE plant data via API. OPENED. — [CBAM definitive regime](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/cbam-definitive-regime_en)
- Prior work: single-country working papers. OPENED (OpenAlex). — [SSRN DOI](https://doi.org/10.2139/ssrn.7605818)
- Main risk: the plant intensities are themselves defaults, so the comparison may only recover the Commission's mark-up.
- Consequence: Q1 2026 certificate price €75.36/t. SEARCH. — [CMS note](https://cms.law/en/chl/legal-updates/eu-cbam-first-price-announcement-and-cbam-planning-strategies)

### Inferences
- Ranking logic: candidates 1 and 2 combine verified open access, a clean join and no prior paper found; 3 is consequential but its sampling bias may be fatal; 4 is the cheapest test; 5 is the newest dataset but the weakest measurement; 6-10 are partly anticipated, regional, or rest on weak measurement.
- Do first: candidate 1. A gate should check (a) that net building change in the grids is stable enough year to year, (b) that the flood-zone share is not sensitive to the confidence threshold folders (0.3, 0.4, 0.5), and (c) that results hold on a second hazard layer.
- Candidate 4 could be gated in parallel at almost no cost.

### Gaps
- No candidate was tested on data; every blank is unfilled and every feasibility statement about size rests on unread file sizes except where a size is given.
- Consequence figures are missing for candidate 6 and are search-level for several others.
- I recall, but did not verify here, that a 2021 Nature paper mapped global solar facilities and their prior land cover and that a 2020 study examined renewables inside protected areas; both bear on candidate 7's novelty and should be checked.
- Novelty of candidates 1, 2 and 4 needs a proper literature check (Scopus or Google Scholar, plus World Bank and Climate TRACE working papers) before any work starts.
