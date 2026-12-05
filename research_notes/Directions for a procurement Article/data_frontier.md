# Data frontier: unit-level sustainability outcomes for public buyers, facilities, contracts and suppliers (searched 2026-12-05)

Evidence labels used throughout: **[file]** = I downloaded the file and inspected its contents; **[page]** = I opened the dataset page or its API metadata but did not get the data file; **[search]** = known only from a search-result summary, page not opened (does not count as a verified dataset); **[blocked]** = the site refused the request from this environment. Sample files and a SOURCES.md are in `/home/user/zdata/direction_search/`.

## Key question 1 — Which open or attainable datasets give unit-level, repeated measurements of sustainability outcomes for public bodies or what they buy?

### Takeaway
Eight datasets were verified by download or page and are not in the "already in hand" list; the three that open genuinely new observation are a satellite-derived map of street-light switch-off for about 22,800 French communes, item-level electronic invoices for every Brazilian federal purchase (about 460,000 item lines a month with product code, quantity and unit price), and France's open register of 12,154 organisation-level greenhouse-gas reports that covers public bodies and their large suppliers under one identifier. Coverage is strong for Europe and the Americas, thin for Asia (two leads blocked or behind an API key) and absent for Africa and Oceania in verified form.

### Cited Findings

**Verified by file download**
- **[file] Ontario Broader Public Sector energy and emissions** — facility-level annual energy by fuel, floor area and emissions for municipalities, hospitals, colleges and universities, with files for every year 2011-2024 and "normalized 2011-2020" panels by sector; Open Government Licence – Ontario; reporting is mandatory under O. Reg. 25/23. — [Ontario Data Catalogue](https://data.ontario.ca/dataset/energy-use-and-greenhouse-gas-emissions-for-the-broader-public-sector)
- **[file]** The 2024 file holds 11,857 facility rows from 508 organisations in 58 columns (electricity, natural gas, six other fuels, district energy, site and weather-normalised intensity, emissions, water-plant flow); 10,966 rows are municipal (10,896 municipalities, 70 service boards), 542 post-secondary, 349 hospital; 5,916 rows carry a natural-gas value; no school-board rows appear in 2024. — [2024 file](https://data.ontario.ca/dataset/5e976319-9769-4f77-aab9-d170e0131efe/resource/b6b569cf-5d3a-4b96-9972-ea428c316278/download/2024_final_data_set.xlsx)
- **[file]** The school-board panel has one sheet per year 2011-2020 with about 4,900-5,100 named schools per year (address, emissions in kg, energy intensity per heating degree day). — [normalized school-board file](https://data.ontario.ca/dataset/5e976319-9769-4f77-aab9-d170e0131efe/resource/96e10d29-9c62-4ffe-801a-1b3a528b6c53/download/normalized_bps_data_2011-2020_school_board_english.xlsx)
- **[file] ADEME "Bilan GES"** — 12,154 published organisation-level greenhouse-gas reports (updated 2026-12-02; Licence Ouverte 2.0), each with SIREN identifier, structure type, "obliged" flag, reporting year, publication date, staff band, population (for local authorities), and emissions by 22 categories across scopes 1-3 for the reporting year and a reference year, plus targets. The obligation covers firms over 500 employees, public establishments over 250 staff, local authorities over 50,000 inhabitants and State services. — [ADEME dataset page](https://data.ademe.fr/datasets/bilan-ges); [API metadata](https://data.ademe.fr/data-fair/api/v1/datasets/bilan-ges)
- **[file]** By structure type: 8,575 firm reports, 2,022 public-establishment, 787 local-authority, 423 State, 347 association. By reporting year: 2023 has 2,195 reports, 2022 has 1,889, 2024 has 1,720, 2021 has 1,125; earlier years have between 12 and 960. — [values aggregation endpoint](https://data.ademe.fr/data-fair/api/v1/datasets/bilan-ges/values_agg?field=type_de_structure&agg_size=20)
- **[file]** In the first 10,000 rows (82% of the file), 451 of 934 public establishments, 160 of 397 local authorities, 88 of 229 State entities and 1,297 of 5,131 firms have reports for two or more years (lower bounds). — [lines endpoint](https://data.ademe.fr/data-fair/api/v1/datasets/bilan-ges/lines)
- **[file] Brazil federal electronic invoices (NF-e)** — monthly zip files of every electronic invoice issued to federal bodies, listed for 2022 through November 2026 (12 files per year) with a few earlier months; the June 2024 zip (45 MB) contains 141,296 invoices and 459,687 item lines. — [Portal da Transparência download page](https://portaldatransparencia.gov.br/download-de-dados/notas-fiscais)
- **[file]** Each item line carries supplier tax ID and name, supplier municipality, buyer body and buyer tax ID, product description, 8-digit NCM product code (leading zero dropped in the file), quantity, unit, unit price and total; June 2024 has 29,689 suppliers and 3,009 buyer tax IDs. Individual pump fills are visible (for example "OLEO DIESEL B S10, 41.46 L, R$6.28" from a named station to the Ministry of Health); the month has 3,234 diesel lines, 1,432 gasoline lines and 355 lines under the hydrous-ethanol code, and food lines in kilograms (pork, chicken, mutton) delivered to named army and navy units. — [June 2024 file](https://portaldatransparencia.gov.br/download-de-dados/notas-fiscais/202406)
- **[search]** A Transparência Brasil analysis reported that quantity was missing in the 2020-2021 invoice data; quantity is present in the 2024 file I inspected. — [Transparência Brasil](https://www.transparencia.org.br/downloads/publicacoes/anlisegfdadosgovernofederal.pdf)
- **[file] NHS England Secondary Care Medicines Data** — monthly quantity and indicative cost of every medicine issued in each hospital trust; finalised series lists 84 files and a provisional series runs to September 2026; Open Government Licence 3.0. The March 2026 file has 321,402 rows for 193 organisations; it contains 138 sevoflurane rows, 79 nitrous-oxide rows, 54 isoflurane rows and only 4 desflurane rows. — [NHSBSA open data](https://opendata.nhsbsa.net/dataset/finalised-secondary-care-medicines-data-scmd-with-indicative-price)
- **[file] ISPRA municipal waste register** — one CSV per year 2010-2024; the 2023 file has about 7,900 municipality rows with population, tonnes for 14 separately collected fractions, residual waste, total waste and separate-collection percentage; no licence stated on the page. — [ISPRA Catasto Rifiuti](https://www.catasto-rifiuti.isprambiente.it/index.php?pg=downloadComune)
- **[file] NYC agency food purchases** — item-by-item food purchases by eight city agencies, 54,340 lines for 2019-2025 (3,838 to 12,853 per year) with product name, vendor, weight in pounds, units and a WRI food category; schools account for 85-190 million pounds a year and Health + Hospitals 8-14 million. — [NYC Open Data](https://data.cityofnewyork.us/resource/usrf-za7k.json)
- **[file] EPA 2022 Clean School Bus prioritised-district list** — about 7,675 districts with flags for rural, high-need, Impact Aid and Bureau-funded priority. — [EPA file](https://www.epa.gov/system/files/documents/2022-05/2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx)

**Verified by page or metadata only**
- **[page; file blocked] Cerema "Cartographie nationale des pratiques d'éclairage nocturne"** — commune-level classes (probable total switch-off, probable partial switch-off or large-scale renovation, abandonment of switch-off, no change, possible network extension, not detectable), suspected change dates and a night-radiance curve, derived from VIIRS imagery 2014-2025; Licence Ouverte 2.0; one GeoPackage of 119 MB (dated 2026-06-15) plus a technical report; overseas departments added in 2026. — [data.gouv.fr](https://www.data.gouv.fr/datasets/683ef7d1be0f78757411a7fd)
- **[search]** Cerema's 2014-2024 edition analysed 19,262 communes and found 62% with total switch-off in the middle of the night; 30% of total switch-offs were introduced between September and December 2022. — [Banque des Territoires](https://www.banquedesterritoires.fr/eclairage-public-les-extinctions-nocturnes-ont-progresse-entre-2014-et-2024)
- **[search]** The July 2024-June 2025 update covers 22,773 communes, 73% with total or partial switch-off; the satellite cannot separate public from private lighting and many small communes are too dim to classify; Cerema notes these observations precede the energy shock that began in February 2026. — [Maire-info](https://maire-info.com/energie/extinction-de-leclairage-public-la-nuit-une-pratique-adoptee-par-73-des-communes-entre-2024-et-2025-art26-30907)
- **[page] German Marktstammdatenregister** — full register export published daily (file dated 2026-12-05 listed) under Datenlizenz Deutschland – Namensnennung 2.0. — [Bundesnetzagentur download page](https://www.marktstammdatenregister.de/MaStR/Datendownload)
- **[page] EPA Clean School Bus awards** — selectee data for the 2023 rebates and grants are in interactive tables; EPA states it is no longer pulling applicants from the 2022 and 2023 rebate waitlists; page updated 2026-07-01. — [EPA awards page](https://www.epa.gov/cleanschoolbus/clean-school-bus-program-awards)
- **[page] Korea green-product purchase records by public institution** — an open API published 2026-04-07 by the Korea Environmental Industry and Technology Institute, no usage restriction stated. — [data.go.kr 15158381](https://www.data.go.kr/data/15158381/openapi.do)
- **[page]** The Korean file I opened for emissions under the public-sector target scheme covers one institution only (Korea National Oil Corporation: year, baseline, emissions, reduction rate). — [data.go.kr 15128936](https://www.data.go.kr/data/15128936/fileData.do)
- **[page] NHS Estates Returns Information Collection 2024/25** — published 2025-10-16, covers all NHS trusts; the gov.uk page links to digital.nhs.uk for files. — [gov.uk](https://www.gov.uk/government/statistics/estates-returns-information-collection-summary-page-and-dataset-for-eric-202425)

**Leads seen only in search results (not verified, do not count)**
- **[search]** The recast Energy Efficiency Directive requires each member state to publish by 11 October 2025 an inventory of public-body buildings over 250 m²; Sweden's Boverket and Ireland's SEAI have mandates to publish one. — [Luxembourg circular](https://maint.gouvernement.lu/dam-assets/circulaires/2025/2025-035.pdf); [Boverket](https://www.boverket.se/sv/byggande/uppdrag/direktiv-for-byggnaders-energiprestanda/forteckning-over-offentliga-byggnader/)
- **[search]** WRI's electric school bus dataset tracks committed buses by district with funding source; 14,146 buses committed in 1,560 districts as of 30 June 2026. — [Electric School Bus Initiative](https://electricschoolbusinitiative.org/node/27); [WRI dataset page](https://datasets.wri.org/datasets/electric-school-bus-adoption)
- **[search]** South Africa's 2025 Green Drop report audited 848 municipal wastewater systems for 2023/24; the share rated critical rose from 39% to 47% since the 2022 report; reporting was halted between 2013 and 2022. — [Engineering News](https://www.engineeringnews.co.za/article/new-drop-reports-shows-deterioration-of-south-africas-wastewater-systems-2026-04-17); [Water SA](https://watersa.net/article/view/22061)
- **[search]** Scotland: over 180 public bodies report emissions annually since 2015-16; individual reports are on the Sustainable Scotland Network site; no consolidated file found. — [SSN analysis report 2024-25](https://sustainablescotlandnetwork.org/wp-content/uploads/2026/07/Analysis_Report_24-25.pdf)
- **[search]** Chile's Gestiona Energía monitors energy use in about 3,300 public buildings; no open building-level download found. — [Ministerio de Energía](https://energia.gob.cl/noticias/nacional/mas-de-1500-gestores-energeticos-del-sector-publico-se-capacitan)
- **[search]** Korea's public-sector target scheme covers about 785 institutions; press analyses use the national greenhouse-gas management system. — [Segye Ilbo](https://www.segye.com/newsView/20260302510238)
- **[search]** GODAD 1.0 geocodes World Bank projects 1973-2023 and Chinese official finance 2000-2021; the data page requires access. — [GODAD](https://godad.uni-goettingen.de/home/)
- **[search]** JRC's third Covenant of Mayors release (closing date September 2022) covers action plans and monitoring reports for 6,850 municipalities. — [JRC135408](https://publications.jrc.ec.europa.eu/repository/handle/JRC135408)
- **[search]** British Columbia publishes public-sector accountability reports and year-in-review summaries; two catalogue searches returned no organisation-level emissions dataset. — [BC government](https://www2.gov.bc.ca/gov/content/environment/climate-change/public-sector/cnar)

### Inferences
- What could not be observed five years ago: (a) street-light switch-off by commune from space (Cerema first published in 2025, updated 2026); (b) product-level quantities in every Brazilian federal purchase (monthly files are complete only from 2022); (c) scope 3 emissions of French public bodies and large firms in one open file (2022-2024 reporting years hold 5,804 of the 12,154 reports); (d) fuel-level energy for about 12,000 Ontario public facilities a year in a stable format (2021-2024 raw files).
- The Brazilian invoice file is the only verified source anywhere that shows what a government bought in physical units at transaction level, across all product classes, with the supplier identified.
- The ADEME register is the only verified source that puts public buyers and their large suppliers in one emissions file with a common legal identifier (SIREN), which is also the identifier in French contract-award data.
- The German register's value for this project would be splitting public from private owners of solar and storage assets. I did not open the 2026 export, so the presence of operator names for organisations is from prior knowledge, not from this session.

### Gaps
- Cerema's GeoPackage could not be downloaded here (connection reset on static.data.gouv.fr), so the commune count, the exact fields and the date precision are unverified in the file itself.
- Japan's Ministry of the Environment survey of local-government climate plans (possible municipality-level own-operations emissions, public-fleet and public-solar counts) returned HTTP 403; existence of a per-municipality file is unconfirmed.
- NHS estates data (site-level energy, water, waste for every hospital site): digital.nhs.uk returned HTTP 403; I did not use third-party mirrors.
- JRC Covenant of Mayors data: the catalogue rejected the request; whether inventories split out municipal buildings, public lighting and municipal fleet is unconfirmed.
- No verified unit-level outcome dataset for Africa, Oceania, South or Southeast Asia, defence, ICT, or development-bank projects. Environmental product declaration databases (EC3) were not opened.
- Update frequency was confirmed only for Ontario (annual), the NHS medicines data (monthly), Brazil invoices (monthly), ISPRA (annual) and the German register (daily).

## Key question 2 — For each promising dataset: name, URL, publisher, unit, size, years, variables, update, licence, and what the sample showed

### Takeaway
The specification sheet below is restricted to the eight datasets that anchor the ranked directions; six were inspected as files, two (Cerema, German register) only as pages.

### Cited Findings
- **Cerema night-lighting map** — publisher Cerema; unit: commune; about 22,773 communes classified in the latest edition **[search]**; years 2014-2025; variables: practice class, suspected change dates, radiance curve; updated 2026-08-12; Licence Ouverte 2.0; sample: **not obtained (file host blocked)**. — [data.gouv.fr](https://www.data.gouv.fr/datasets/683ef7d1be0f78757411a7fd)
- **Brazil NF-e invoices** — publisher Controladoria-Geral da União; unit: invoice item line; about 460,000 lines and 141,000 invoices per month in June 2024; monthly files 2022 to November 2026 plus scattered earlier months; variables as listed under question 1; updated monthly (zip dated 2026-11-29); licence not checked; sample: downloaded and parsed in full, first 300 lines kept. — [download page](https://portaldatransparencia.gov.br/download-de-dados/notas-fiscais)
- **EPA Clean School Bus** — publisher US EPA; unit: school district (applicant); 2022 round: nearly 400 districts received over $900 million for 2,441 buses **[search]**; variables in the file I opened: district ID, name, state, four priority flags; selectee tables are interactive, no applicant or waitlist file found on the pages I opened. — [program documents](https://www.epa.gov/cleanschoolbus/clean-school-bus-rebates-program-documents); [awards](https://www.epa.gov/cleanschoolbus/clean-school-bus-program-awards)
- **[search]** EPA wrote that "both the 2022 & 2023 CSB Rebate Programs have used a lottery system to produce eligible selectees." — [EPA feedback document, Feb 2024](https://www.epa.gov/system/files/documents/2024-02/fy23-csb-rebates-feedback-next-steps-2024-02-21.pdf)
- **ADEME Bilan GES** — unit: organisation-report; 12,154 rows; reporting years 2009-2026; about 110 fields; updated at least monthly (last 2026-12-02); Licence Ouverte 2.0; sample: 300 rows saved, full metadata and two aggregations read. — [ADEME](https://data.ademe.fr/datasets/bilan-ges)
- **ISPRA waste** — unit: municipality-year; about 7,900 municipalities in 2023; 2010-2024; annual; sample: 2023 file read, first 200 lines kept. — [ISPRA](https://www.catasto-rifiuti.isprambiente.it/index.php?pg=downloadComune)
- **NHS medicines data** — unit: trust-month-product; 193 organisations and 321,402 rows in March 2026; finalised files (84 listed) and provisional files to September 2026; variables: month, organisation code, product code and name, unit, quantity, indicative cost; sample: anaesthetic-gas rows saved. — [NHSBSA](https://opendata.nhsbsa.net/dataset/finalised-secondary-care-medicines-data-scmd-with-indicative-price)
- **Ontario BPS** — unit: facility-year; 11,857 facilities in 2024; 2011-2024; annual (catalogue modified 2026-10-07); sample: two full files saved. A list of non-reporters for 2013-2020 is also published. — [Ontario Data Catalogue](https://data.ontario.ca/dataset/energy-use-and-greenhouse-gas-emissions-for-the-broader-public-sector)
- **German Marktstammdatenregister** — unit: generation or storage unit with operator; daily full export; DL-DE-BY-2.0; sample: none taken. — [download page](https://www.marktstammdatenregister.de/MaStR/Datendownload)

### Inferences
- Brazil: at about 460,000 lines a month the 2022-2026 files should hold roughly 25-30 million item lines; the hydrous-ethanol product code also covers non-fuel alcohol, so fuel ethanol must be identified from the description and unit (litres), which will lower the 355-line monthly count.
- Ontario: school boards drop out of the 2024 raw file, so the school panel may end in 2020 or sit in a separate file I did not find; the municipal, hospital and post-secondary panels run to 2024.
- ADEME: because most entities report every three or four years, the usable repeat-measurement panel is on the order of 700 public entities and 1,300 or more firms, not 12,000.

### Gaps
- Number of units and exact variable names for Cerema and the German register are not confirmed from files.
- Licences for the Brazilian invoices, ISPRA and NYC food data are not stated where I looked.
- The EPA applicant-level file for the 2022 lottery (winners and losers) was not found on any page opened.

## Key question 3 — What variation in rules, thresholds, timing or exposure can be combined with each dataset, and what has been published?

### Takeaway
The cleanest sources of variation found are a randomised federal lottery (US school buses), eligibility thresholds for regulated electricity tariffs and price shields in France, a dated procurement-exclusion rule for firms that skip their emissions report (France, 25 October 2023), and scheduled contract expiries (Italian waste services). Searches found no published causal study on the French switch-off data, the 2022 bus lottery, the French exclusion rule, or fuel choice in Brazilian public fleets; the NYC food data and the NHS inhaler incentive already have published evaluations.

### Cited Findings

**Variation**
- France, electricity price exposure: small local authorities (fewer than 10 employees, under €2 million in receipts, supply point under 36 kVA) are eligible for regulated tariffs and were covered by the price shield in 2023 (rise capped at 15% from February and 10% in August); all other authorities fell under the "amortisseur", which paid the gap above €180/MWh on 50% of volume. — [Assemblée nationale written answer](https://www.assemblee-nationale.fr/dyn/16/questions/QANR5L16QE3919.pdf); [Ministère de l'Écologie](https://www.ecologie.gouv.fr/presse/aides-aux-entreprises-aux-collectivites-locales-faire-face-aux-prix-lelectricite-du-gaz) **[search]**
- France, disclosure as a condition of bidding: since 25 October 2023 (Law 2023-973), a buyer may exclude from a procurement procedure any firm subject to the emissions-report obligation that has not produced its report for the year before the notice; the same applies to concessions. — [Code de la commande publique, art. L2141-7-2](https://www.code-commande-publique.com/article-l2141-7-2/); [CMS commentary](https://cms.law/fr/fra/news-information/loi-industrie-verte-et-commande-publique-1-3-les-cas-d-exclusion-introduits-amenages-ou-a-venir) **[search]**
- France, reporting thresholds: 500 employees (firms), 250 staff (public establishments), 50,000 inhabitants (local authorities). — [ADEME dataset description](https://data.ademe.fr/datasets/bilan-ges)
- US school buses: 2022 and 2023 rebates were allocated by lottery; EPA has stopped drawing from the waitlists. — [EPA feedback document](https://www.epa.gov/system/files/documents/2024-02/fy23-csb-rebates-feedback-next-steps-2024-02-21.pdf) **[search]**; [EPA awards page](https://www.epa.gov/cleanschoolbus/clean-school-bus-program-awards)
- Brazil, fuel rules: Minas Gerais reports that 90% of fills of its flex-fuel state fleet used ethanol between June and October 2025 after a priority programme; Paraná's Decree 10.613/2025 tells official vehicles to prioritise ethanol; a 2025 federal measure gives preference to less-polluting vehicles and fuels in public purchases. — [Governo de Minas](https://www.mg.gov.br/planejamento/noticias/governo-de-minas-inicia-programa-que-da-prioridade-ao-etanol-para-abastecer-frota-estadual); [Governo do Paraná](https://www.parana.pr.gov.br/aen/Noticia/Frota-oficial-do-Estado-passara-ser-abastecida-de-forma-mais-sustentavel); [Rádio Senado](https://www12.senado.leg.br/radio/1/noticia/2025/07/16/compras-publicas-terao-preferencia-por-veiculos-e-combustiveis-menos-poluentes) **[search]**
- Brazil, price exposure: the regulator's rule of thumb is that ethanol is the cheaper fuel per kilometre below 70% of the gasoline price, and a monthly parity series is published for 2016-2026. — [Ministério da Agricultura parity series](https://www.gov.br/agricultura/pt-br/assuntos/sustentabilidade/agroenergia/arquivos-precos/013SRIEHISTRICADAPARIDADETCNICADOETANOLGASOLINANOBRASIL_20072026.pdf) **[search]**
- England, anaesthetic gases: NHS England announced on 10 January 2023 that desflurane would leave routine use by early 2024, the first medicine decommissioned on global-warming grounds; more than 40 trusts had already stopped by the announcement and almost 90 later. — [NHS England guidance](https://www.england.nhs.uk/long-read/guidance-desflurane-decommissioning-and-clinical-use/); [NHS England blog](https://www.england.nhs.uk/greenernhs/2023/01/putting-anaesthetic-emissions-to-bed/) **[search]**
- Ontario, funding shock: the $100 million Greenhouse Gas Reduction Fund for school retrofits ended on 3 July 2018 with cap-and-trade; boards could not sign new contracts after that date and only work already contracted was honoured. — [Ministry memo 2018:B12](https://efis.fma.csc.gov.on.ca/faab/Memos/B2018/B12_EN.PDF); [CBC](https://www.cbc.ca/lite/story/1.4741736) **[search]**
- Netherlands, randomised retrofit grants: in the 2023 round of the DUMAVA subsidy for public real estate, a lottery under notary supervision was held among first-day applicants; RVO records only measure type and subsidy amount per application. — [RVO application process](https://www.rvo.nl/subsidies-financiering/dumava/aanvraagproces); [RVO evaluation](https://rvo.nl/sites/default/files/2024-02/rvo-eindevaluatie-1e-tranche-dumava-subsidieregeling.pdf) **[search]**

**Already published**
- Earlier bus lottery (2012-2017): selected districts had 0.06 percentage points higher attendance, confidence interval including zero (Nature Sustainability 2023); no overall test-score effect among 1,941 applicant districts (JAMA Network Open 2024); data and code are public. No study of the 2022 lottery was found. — [Nature Sustainability](https://www.nature.com/articles/s41893-023-01088-7); [JAMA Network Open](https://jamanetwork.com/journals/jamanetworkopen/article-abstract/2816495); [Deep Blue Data](https://deepblue.lib.umich.edu/data/collections/ww72bc451?locale=en) **[search]**
- NYC food: a 2026 Health Affairs paper used data from four agencies serving 77% of city meals and estimated a fall of 0.64 kg CO2e per portion under revised food standards. — [Health Affairs](https://www.healthaffairs.org/doi/abs/10.1377/hlthaff.2025.01669) **[search]**
- NHS inhalers: across the 12 months after the 2022/23 primary-care incentive, total reliever-inhaler prescribing fell 0.16% while the lower-carbon brand rose 2%. — [University of Hull repository](https://hull-repository.worktribe.com/OutputFile/4702828) **[search]**
- NHS nitrous oxide: a 2025 letter analysed 2023/24 purchasing for 117 maternity trusts and found large variation suggesting wastage. — [Lancaster eprints](https://eprints.lancs.ac.uk/235389/1/ANAE.2025.01272_FINAL.pdf) **[search]**
- Buy Clean (US): the search returned only benchmarking studies (California's 2025 adjustment study used facility-specific declarations from 23 production facilities); no causal evaluation found. — [California DGS study](https://www.dgs.ca.gov/-/media/Divisions/PD/Engineering/EPP/Buy-Clean-California-Act/BCCA-GWP-adjustment-study-final.pdf) **[search]**
- French switch-off: the search for an econometric study linking switch-off to electricity prices, regulated tariffs or the price shield returned press coverage of Cerema's maps only. — [Connaissance des Énergies / AFP](https://www.connaissancedesenergies.org/afp/eclairage-public-combien-de-communes-eteignent-elles-la-lumiere-la-nuit-en-france-250730) **[search]**
- Ontario BPS: the search returned regulations and guidance only, no academic analysis. — [Ontario BPS guide](https://www.ontario.ca/document/guide-energy-reporting-broader-public-sector) **[search]**

### Inferences
- France has two usable exposure margins for street lighting: the tariff-eligibility thresholds (a fuzzy discontinuity at 10 employees and €2 million receipts) and the expiry date of each commune's or purchasing group's supply contract relative to the 2022 price spike. Contract awards for electricity supply are in the EU and French award data already in hand; purchasing-group membership lists would have to be collected.
- The energy shock that began in February 2026 gives an out-of-sample test: estimates from 2022 can be written down first and checked against 2026-2027 radiance.
- The French exclusion rule and the penalty increase came in the same law, so identification needs a comparison within obliged firms between those that sell to public buyers and those that do not.
- "No published study found" rests on one or two searches per topic and is not proof of absence; the 2022 bus lottery in particular is an obvious follow-up for the team that published the earlier lottery.

### Gaps
- I did not open the legal texts on Légifrance, the Nature Sustainability paper, or the Health Affairs paper; the statements above rely on search summaries of those pages.
- No source was found for the dates on which individual NHS trusts stopped desflurane; they would have to be inferred from the monthly purchase series.
- Board-level allocations of the Ontario school retrofit fund and hospital programme awards were not located.
- Whether Italian contract awards can be matched one-to-one to municipalities served (many are let by consortia) is untested.

## Key question 4 — The best directions: finding sentence, design, biggest risk, effort, access

### Takeaway
Eight directions are ranked below; the top two (French street-light switch-off under electricity-price exposure, and transaction-level fuel and food choices in Brazilian federal invoices) both test whether public buyers respond to prices, on outcomes measured independently of the buyer's own reporting, and could be one paper or two. Only the US bus lottery and the French lighting map need a person to act (a records request or a download from an unblocked network); everything else is open.

### Cited Findings
- Cerema's own reading is that 30% of total switch-offs were adopted in September-December 2022 and that a new rise in energy costs could push more communes to switch off. — [Banque des Territoires](https://www.banquedesterritoires.fr/eclairage-public-les-extinctions-nocturnes-ont-progresse-entre-2014-et-2024); [Maire-info](https://maire-info.com/energie/extinction-de-leclairage-public-la-nuit-une-pratique-adoptee-par-73-des-communes-entre-2024-et-2025-art26-30907) **[search]**
- A detected total switch-off does not guarantee that no lamps remain, especially after LED conversion, and public and private light cannot be separated. — [Maire-info](https://maire-info.com/energie/extinction-de-leclairage-public-la-nuit-une-pratique-adoptee-par-73-des-communes-entre-2024-et-2025-art26-30907) **[search]**
- Brazilian federal invoices show single pump fills with litres and price per litre, and food deliveries in kilograms to named military units. — [June 2024 file](https://portaldatransparencia.gov.br/download-de-dados/notas-fiscais/202406) **[file]**
- GAO reported that EPA does not systematically collect complete information on factors that delay deployment of new buses; EPA committed over $3 billion for buses in fiscal years 2022-2024. — [GAO-25-106887](https://www.gao.gov/products/gao-25-106887) **[search]**
- Desflurane appears in only 4 of 321,402 rows of the March 2026 hospital medicines file. — [NHSBSA file](https://opendata.nhsbsa.net/dataset/b63be82b-8764-484a-82a1-155b050586da/resource/2359dce2-6c9a-4a49-9760-6a14dc3048a5/download/scmd_final_202603.csv) **[file]**

### Inferences

Ranked by my judgement of the chance of an Article-grade result, weighing novelty, design strength, outcome quality and access. Effort is for a first decisive estimate, not a finished paper.

**1. Price exposure and dark nights (France).**
- Finding sentence: "Communes exposed to market electricity prices in the 2022 crisis were X points more likely to switch off street lighting at night than communes shielded by regulated tariffs, and Y% stayed dark after prices fell."
- Design: fuzzy discontinuity at the tariff-eligibility thresholds plus an event study on supply-contract expiry dates; outcome is Cerema's class and change date, validated on raw night radiance; pre-specified replication on the 2026 shock.
- Biggest risk: exposure is measured at the legal entity that pays the lighting bill, which is often an energy syndicate and not the commune; small communes near the threshold may be too dim to classify.
- Effort: 6-10 weeks. Access: the Cerema file is open-licence but its host was unreachable from here, so a person must download it or the host must be allowed; commune accounts and staff counts are needed for the thresholds (not checked).
- Closed-list check: not a green-criteria, mandate or building-energy design.

**2. Do public buyers respond to prices at the pump and in the kitchen? (Brazil).**
- Finding sentence: "Federal fleets bought gasoline in X% of fills made when ethanol was cheaper per kilometre; price-responsive fuelling would have cut fleet fuel emissions by Y% and cost by Z%." A parallel food result: the protein mix (kilograms of beef, pork, poultry, pulses) of federal kitchens by buyer and month and its response to relative prices.
- Design: transaction-level choice model against the local ethanol-gasoline price ratio, compared with published private-consumer responses; event study around the 2025 federal preference rule.
- Biggest risk: invoices addressed directly to federal bodies may be a selected subset of fuel purchases (fleet-card intermediaries invoice a service, not fuel), and the invoice does not say whether the vehicle is flex-fuel.
- Effort: 3-5 weeks for fuel; 4-6 more for food. Access: none needed; about 2-3 GB to download.
- Closed-list check: no overlap.

**3. What a randomly assigned federal bus rebate bought (US).**
- Finding sentence: "Each $1 million allocated by the 2022 lottery put N more electric school buses in service by 2026; X% of awarded buses were withdrawn or undelivered, and losing districts electrified at Y% of the winners' rate through other funds."
- Design: lottery winners versus losers within priority tier; outcomes from WRI's district-level adoption data and EPA delivery tables; attendance as a secondary outcome following the 2023 paper.
- Biggest risk: the applicant list including losers is not posted, and the team behind the earlier lottery papers may already be doing this.
- Effort: 4-6 weeks once the list is in hand. Access: a person must request the applicant and waitlist file from EPA (records request); WRI's download page could not be read here.
- Closed-list check: school buses under a grant lottery, not transit rules or federal fleet orders.

**4. Carbon disclosure as a condition of bidding (France).**
- Finding sentence: "After buyers were allowed to exclude non-reporting firms, large firms that sell to the public sector became X points more likely to publish an emissions report than equally large firms that do not."
- Design: difference-in-differences among firms over 500 employees, by public-contract dependence before and after 25 October 2023, using SIREN to link the ADEME register to French award data; secondary outcome is the change in reported emissions among repeat reporters.
- Biggest risk: the outcome is disclosure, not emissions; the exclusion is optional for buyers and the same law raised the fine, so the supplier contrast carries all the identification.
- Effort: 4-6 weeks. Access: none; the list of all obliged firms must be built from the national business register (not checked).
- Closed-list check: measures supplier behaviour, not rule coverage, bidder numbers or prices.

**5. Does re-tendering waste collection raise recycling? (Italy).**
- Finding sentence: "In the two years after a municipal waste-collection contract is re-awarded, separate collection rises by X points when the operator changes and not at all when the incumbent is retained."
- Design: staggered event study around award dates from the EU award data in hand, matched to about 7,900 municipalities for 2010-2024; expiry dates are set years in advance.
- Biggest risk: many services are let by consortia or run in-house, so the contract-to-municipality match may be poor; a large literature on pay-as-you-throw already exists.
- Effort: 4-6 weeks. Access: none.
- Closed-list check: uses contract events, not the Italian green-criteria mandate; the mandate itself must stay out of the design.

**6. Delisting a climate-damaging product from a national purchasing framework (England).**
- Finding sentence: "Removing desflurane from routine NHS purchasing cut volatile-anaesthetic emissions per trust by X% with no offsetting rise in other agents, and Y% of the fall came before the ban took effect."
- Design: trust-level event study on monthly purchases 2019-2026, with exit dates inferred from the series; substitution to sevoflurane, intravenous agents and nitrous oxide measured in the same file.
- Biggest risk: mostly a descriptive time series with no untreated group, and clinical journals may already hold much of it.
- Effort: 2-3 weeks. Access: none.

**7. Ontario public facilities under a carbon price that rose and then vanished.**
- Finding sentence: "Gas-heated public facilities in Ontario did not cut gas use relative to electrically heated ones as the carbon charge rose from zero to C$80 a tonne."
- Design: within-organisation contrast by heating-fuel share across about 12,000 facilities, 2011-2024, with the 2018 school retrofit cancellation as a second shock.
- Biggest risk: no untreated jurisdiction, pandemic years in the middle of the window, and close resemblance to the closed UK building-energy line.
- Effort: 3-4 weeks. Access: none. I did not verify the carbon-charge path in this session.

**8. Do public roofs lag private roofs? (Germany).**
- Finding sentence: "By 2026, X% of German municipal buildings carried solar against Y% of comparable private non-residential roofs, and the gap is widest where municipalities are under budget supervision."
- Design: classify operators in the national register as public or private and compare adoption timing.
- Biggest risk: descriptive unless a rule or budget shock is added; operator-name availability was not checked in the file.
- Effort: 4-6 weeks. Access: none; large download.

Other points:
- Directions 1 and 2 share one mechanism (whether public buyers face and respond to prices) and directions 4 and 6 share another (purchasing rules that act through disclosure or delisting rather than award criteria).
- The Dutch DUMAVA lottery is the only other randomised allocation found, but outcome data at building level were not located and the question shape is close to the closed UK building-energy line.
- NYC food purchasing should be treated as taken (Health Affairs 2026).

### Gaps
- None of the eight finding sentences has been estimated; no power calculation was done.
- For direction 1, whether supply-contract awards in the data in hand identify the communes served by purchasing groups is unknown.
- For direction 2, the share of federal fuel volume that appears as direct fuel invoices is unknown.
- For direction 3, I could not confirm the number of 2022 applicants or that EPA will release losers' identities.
- For direction 8 and the EU building inventories due from October 2025, no file was opened.
- Asia, Africa and Oceania have no verified candidate; the Korean purchase-record API (needs a service key, so registration by a person) and the Japanese municipal survey (blocked) are the nearest leads.
