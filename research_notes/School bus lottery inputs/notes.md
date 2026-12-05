# School bus lottery (R64): independent counts, 2023 round availability, and published parameters

Done 2026-12-05 by the sourcing executor for steps 2 (data availability), 4 and 5 of `results/revival/R64_LOTTERY_PAPER_PLAN.md`. Sourcing and counts only. Nothing here compares lottery winners with non-winners on any outcome, and nothing computes emissions. All counts below are totals by state or source, not split by lottery status.

Labels: **FILE** = I saw rows or text in a downloaded file. **OPENED** = I read the document or page text. **SEARCH** = search-result summary only. **NOT VERIFIED** = not checked or not retrievable. Downloads sit under `/home/user/zdata/school_bus/<source>/` with a `SOURCES.md` in each folder (index appended to `/home/user/zdata/school_bus/SOURCES.md`); they were read with `python3 -I` or `pdftotext`, never executed. Plain GET requests only; no scraping of interactive tables, no accounts, no forms, no contact with anyone, no web-archive copies, no user-agent changes. Four sites answered with a block page or a network refusal and were not pursued (see "Blocked").

---

## Part A. Independent administrative counts of electric school buses (ESBs) by district (plan step 5)

### A.1 Sources reached (and not reached)

"Unit" is what a row is. "ID" says whether districts carry a federal (NCES LEAID) or state ID or only a name. "Coverage" says whether it counts all ESBs or only those a programme funded.

| # | Source (publisher, URL) | Date of data | Unit | ID | Coverage | What I got | Label |
|---|---|---|---|---|---|---|---|
| 1 | **NYSBIP School Bus Projects: Beginning 2023**, NYSERDA, data.ny.gov dataset 7nqt-yksu. CSV: https://data.ny.gov/api/views/7nqt-yksu/rows.csv?accessType=DOWNLOAD | Reporting period 11/30/2026 (rowsUpdatedAt 2026-12-01); approvals 2024-02-24 to 2026-11-10 | One row per new bus; district served, third-party operator named in 254 of 461 rows | District **name only** (plus city, zip, county, census tract) | **Only buses funded by the NY School Bus Incentive Program** (state voucher; Bond Act money) | CSV, 461 rows (456 battery electric, 5 hydrogen), 119 applications, 84 district names; fields: status (Approved/Closed), date approved, date closed, make, model, model year, weight class, fuel type, incentive | FILE |
| 2 | **NYTVIP projects**, NYSERDA, data.ny.gov iisb-7u6z. CSV: .../api/views/iisb-7u6z/rows.csv?accessType=DOWNLOAD | Reporting period 09/30/2026; approvals 2021-02-02 to 2024-04-04 for school buses | Application; customer name (district or private contractor) | Name only; county | **Programme-funded only** (VW and CMAQ money) | 120 rows, 27 are "Bus - School" (55 vehicles, 21 customers; 25 rows battery electric, 1 CNG, 1 propane) | FILE |
| 3 | **Dataset of U.S. School Bus Fleets v3 (May 2024)**, WRI (compiled from state agency records requested Mar-Nov 2022). https://datasets.wri.org/datasets/usa-school-bus-fleets ; CC BY 4.0 per WRI | Per state, 2019-2022 (technical note Table 1) | District (district summary sheet) and bus (full sheet, not extracted) | **NCES LEAID** for public districts | **Whole fleet, all fuels** (so counts all ESBs in the state's records at that date). 46 states + DC; none for CO, HI, LA, NH or territories | Zip 83.6 MB; extracted technical note, change log, state summary, district summary (12,472 rows). Fuel counts incl. Electric per district | FILE. Note: it is a WRI product, so independent in data origin (state agencies) but not in publisher |
| 4 | **Florida School District Transportation Profiles 2023-24** (Vol. 31, March 2025), Florida Dept of Education. https://cdn.fldoe.org/file/7585/SchDistTrans2324.pdf | "School Bus Inventory System Data, June 2024" | District (67) | State district number 1-67 and name; no NCES ID | **All school buses of each district, all fuels** | PDF 91 pp; parsed 67 district blocks: total buses and Electric count, route and activity miles | FILE |
| 5 | **Massachusetts Zero-Emission School Bus Transition Report**, MassDOT (final draft 2024-01-12). https://www.mass.gov/doc/zero-emission-school-bus-report/download | RMV registrations as of 2023-04-05, use type "school bus" | State only | none | All registered school buses | OPENED: "Out of the 9,446 school buses in the Commonwealth, at the time RMV data was extracted for this analysis, 18 were ZESBs." (PDF p.25) | FILE |
| 6 | **FY 2025-26 SB 1403 Report**, CARB (Appendix E, 2025 School Bus Inventory). https://ww2.arb.ca.gov/sites/default/files/2025-12/FY%202025-26%20SB%201403%20Report_0.pdf | 2024 CHP inspection data (primary source) | State only | none | ~22,300 public and private school buses, all fuels | OPENED: "hybrid and battery electric at about 7%" (hybrid and electric cannot be separated) | FILE |
| 7 | **HVIP voucher dataset**, CARB/CALSTART, californiahvip.org | Excel updated monthly, vouchers since 2010 | Voucher; columns include Voucher Category "PSB", Purchaser Entity, County, Zip, Redemption Status | name | Programme-funded only | **Legend OPENED, data file NOT retrieved**: no download link in the static HTML; `/impact` returned 404 to curl; WebFetch said the link is missing from the captured page | legend FILE; data NOT VERIFIED |
| 8 | **CEC Funded School Buses** dashboard (School Bus Replacement Program, SB 110), energy.ca.gov/node/2929 | "Data as of: March 31, 2025" | Recipient: status Projected/Delivered | name | Programme-funded only | Embedded Tableau view; interactive, not scripted. NOT retrieved | page OPENED |
| 9 | **EPA CSB selectee tables**, awsedap.epa.gov (Qlik) | current snapshot | district/project | NCES ID | Programme-funded only | Interactive, NOT retrieved (see Part B) | NOT VERIFIED |
| 10 | **DOE Alternative Fuels Data Center, Maps & Data > Vehicles** | -- | -- | -- | -- | Page lists 40 data items; none counts school buses (only "Transit Buses by Fuel Type" and light-duty registrations). https://afdc.energy.gov/data/categories/vehicles--2 | OPENED |
| 11 | **NY DMV Vehicle, Snowmobile, and Boat Registrations**, data.ny.gov w4pv-hbkt | rolling | Registration (VIN-level, city/zip/county; no owner name) | none | all registered vehicles | Data dictionary OPENED: registration class "SCL" = "school car"; no school-bus class; body type "BUS" includes transit. Two aggregate SoQL queries (not a download): fuel ELECTRIC and body BUS = 1,244 class PSD (political subdivision), 194 class OMR, 2 class SCL. No district link, so unusable | OPENED + API counts |
| 12 | **Maryland Energy Administration FY26 ESB award list**; **NC DEQ VW Phase 2 school bus awards (2022-10)** | FY26; Oct 2022 | Awardee | name | Programme-funded only | Small PDFs saved. MD: 4 awardees, 8 buses named (two awards charger-only). NC: 131 rows, regex count 36 Electric / 95 Diesel | FILE |
| 13 | **EPA reports to Congress** (4th, Jan 2025) | 30 Sep 2024 | aggregate | none | CSB-funded only | Aggregates only (see Part B) | OPENED |

Leads seen only in search summaries (not opened, not counted): Michigan MDE Clean Bus Energy Grant and EGLE releases (Oct 2025: 23 districts, 87 electric and 10 propane buses; Feb 2026: 27 districts); Illinois EPA Driving a Cleaner Illinois (46 buses July 2025; an advocacy group snapshot, ELPC Jan 2026, says 675 ESBs awarded to 83 districts); Colorado CDPHE grant (programme discontinued, Nov 2024); Washington Ecology report 25-02-012 (20 grant recipients, 39 buses); New Jersey DEP (about $15M, 44 buses, Nov 2026); Washington OSPI School Bus Information System (inventory workbook, name unknown); Michigan State Police inspection lists (no fuel field); Texas TCEQ project lists; Kentucky KDE "2024-2025 School Bus Inventory" spreadsheet. All SEARCH.

### A.2 Counts, state by state (totals only)

"Adoption v10" = WRI Electric School Bus Adoption Dataset v10 (released 2026-06, data through Dec 2025), `/home/user/zdata/school_bus/wri/raw_v10/x/`. To match dates I counted buses whose **in-service quarter** (earlier of "quarter delivered" and "quarter first operating") is on or before the cut-off quarter; buses with status Delivered/Operating but no usable quarter are listed separately. **Dataset flaw**: 150 bus rows in v10 carry a cached `#REF!` error in both quarter fields (a broken lookup formula); I treated those as missing. "Entities" are LEA IDs or names (the dataset mixes districts, charters and operators).

**A.2.1 New York: state programme list against adoption v10 (cut-off 31 Dec 2025)**

| Quantity | Independent source | Adoption v10 |
|---|---|---|
| Buses with approved NYSBIP voucher by 2025-12-31 | **409 buses, 67 district names** (all dates to 2026-11-30: 461 buses, 84 names) | -- |
| NYSBIP buses completed ("Closed") by 2025-12-31 | **45 buses, 18 districts** (all dates: 179 closed) | -- |
| NY buses in service by 2025Q4 | -- | **228 buses, 31 entities** (+1 bus status Delivered/Operating with no quarter) |
| NY buses committed (any stage) | -- | 1,054 buses, 79 entities |
| Funding label "NY School Bus Incentive Program" | -- | **absent** (NY labels in v10: CSB Round 3 356 buses, Round 2 280, CHDV grant 208, Round 1 131, NYTVIP 15, "Grant" 15, DERA 11, district budget 1; buses can carry up to four labels) |
| NYSBIP district names that also appear as an NY entity in v10 | 29 of 67 (lenient name matching: normalised names, one name contained in the other; approximate, no ID exists on the NYSBIP side) | -- |

Reading: the state's own voucher list carries district-level buses that the adoption dataset does not label as state-funded, and 38 of 67 NYSBIP district names have no name match in the adoption data for NY (matching is crude; treat as a bracket, not a rate). NYTVIP (school-bus rows, 2021-2024 approvals): 55 vehicles, 21 customers, of which several are private contractors.

**A.2.2 Florida (FLDOE, all school buses, June 2024) against adoption v10 (cut-off 2024Q2)**

| Quantity | FLDOE | Adoption v10 |
|---|---|---|
| Total school buses | 16,928 | -- |
| Electric buses | **80 in 5 districts**: Broward 48, Miami-Dade 20, Orange 6, Lafayette 3, Sarasota 3 | **182 buses in 10 entities** in service by 2024Q2 (Broward 60, Palm Beach 30, Dixie 23, Miami-Dade 20, Pinellas 20, Glades 13, Orange 6, Manatee 4, Sarasota 3, Lafayette 3); +17 buses (2 entities) status Delivered/Operating with no usable quarter |
| Adoption v10 committed, all stages | -- | 492 buses |

Reading: totals differ by a factor of about 2; the districts that appear in v10 but not in the state inventory (Palm Beach, Dixie, Pinellas, Glades, Manatee) cannot be explained from the documents; either the state inventory lags purchases or v10's estimated stage dates run ahead. NOT VERIFIED which is right.

**A.2.3 WRI fleets v3 (state agency records, 2019-2022) against adoption v10** (`validation_counts/fleets_v3_vs_adoption_v10.csv`)

Fleet totals count electric buses in the state record on the collection date. Two values for the fleets file because its state summary and district summary sheets disagree for some states (e.g. California 515 vs 484; Massachusetts 5 vs 3). Only states with a nonzero count on either side are shown. Fuel-field quality in the agency records is NOT VERIFIED (a state showing 0 electric may simply not code the fuel).

| State | Agency record, date | Fleet buses | Electric in record (state sheet / district sheet) | Districts with electric (district sheet) | Adoption v10 in service by cut-off: buses (entities) | Cut-off |
|---|---|---|---|---|---|---|
| California | CHP, Feb 2022 | 24,325 | 515 / 484 | 137 | 648 (159) | 2022Q1 |
| Maryland | MSDE/MVA, 21 Jan 2022 | 8,903 | 84 / 84 | 4 | 28 (3) | 2022Q1 |
| Washington | OSPI, 2022 | 10,762 | 33 / 33 | 22 | 40 (21) | 2022Q2 |
| New York | NYS DOT / NYC DOE, 2022-23 | 46,595 | 15 / 10 | 1 | 41 (9) | 2022Q4 |
| Massachusetts | MassDOT, May 2022 | 8,182 | 5 / 3 | 2 | 9 (6) | 2022Q2 |
| Utah | USBE, 2021 | 3,288 | 4 / 4 | 1 | 8 (1) | 2021Q4 |
| Vermont | VT DMV, 31 Dec 2021 | 1,770 | 2 / 1 | 1 | 6 (3) | 2021Q4 |
| Alabama | ALSDE, 18 Oct 2021 | 10,482 | 2 / 2 | 1 | 2 (1) | 2021Q4 |
| Alaska, Connecticut, Georgia, Maine, North Dakota | various | -- | 1 each | 1 each | 1, 2, 1, 1, 1 | 2021-22 |
| New Jersey | NJDEP, Dec 2021 | 17,866 | 3 / 0 | 0 | 5 (1) | 2021Q4 |
| Pennsylvania | PennDOT, Jun 2022 | 15,426 | 2 / 0 | 0 | 5 (1) | 2022Q2 |
| Virginia | VDOE, 2022 | 16,844 | 0 / 0 | 0 | **54 (17)** | 2022Q2 |
| Michigan | MSP, 31 Aug 2022 | 16,699 | 0 / 0 | 0 | 17 (7) | 2022Q3 |
| Illinois | IL Secretary of State, 2 Jun 2022 | 21,820 | 0 / 0 | 0 | 10 (6) | 2022Q2 |
| Indiana | IN State Police, Jul 2022 | 15,666 | 0 / 0 | 0 | 8 (6) | 2022Q3 |
| Oregon, Minnesota, Missouri, Texas, Oklahoma | various | -- | 0 / 0 | 0 | 4, 5, 2, 3, 1 | 2021-22 |
| Colorado | not in the fleets dataset | -- | -- | -- | 9 (9) | 2022Q2 |
| All 46 states + DC | -- | -- | **670** (state sheet; 15 states nonzero) / 626 (district sheet; 13 states, 174 districts) | 174 | **942 (283)** by 2022Q2; 764 (232) by 2021Q4, all states incl. CO, HI | -- |

Reading: the direction of the difference is not uniform. Maryland and, by a small margin, Washington show more electric buses in the agency record than in v10; California, Virginia, Michigan and Illinois show fewer. The Virginia gap (54 in v10, 0 in the record) is the Dominion Energy programme, whose buses may be owned by the utility and absent from district fleet lists (NOT VERIFIED). These records pre-date the 2022 lottery, so they test coverage of buses that already existed, not of the buses the lottery paid for.

**A.2.4 Massachusetts and California (state totals only)**

| State | Independent count | Adoption v10 |
|---|---|---|
| Massachusetts, RMV 2023-04-05 | 18 electric of 9,446 school buses | in service by 2023Q1: 55 buses, 12 entities (+20 buses, 1 entity, status Delivered/Operating with no quarter) |
| California, CHP 2024 inventory | about 22,300 buses, "hybrid and battery electric about 7%" (not separable) | in service by 2024Q4: 1,407 buses, 234 entities (+35 buses, 10 entities without a quarter) |

### A.3 What this means for the validation step, and what is missing

* Only **New York** offers a post-2022, district-level, state-run list (programme vouchers; names only, no ID; funds only NYSBIP buses). **Florida** offers an all-fleet district inventory at June 2024 (name and state district number). Both can be put side by side with v10 for those two states only.
* The WRI fleets file gives district-level counts with NCES IDs for 46 states and DC, but dated 2019-2022, before the 2022 lottery; it can check how well v10 knew about pre-existing ESBs, not the post-lottery deliveries.
* No state publishes a post-2022 all-fuel district inventory that I could reach in the time: the states WRI marks "downloaded published data" (FL, KY, MD, MI, MN, NC, TN, WA) are the likeliest to have newer files; KY and the newest FL edition are behind a block (below), WA is an interactive system.
* EPA's own close-out and delivery data are not public except as aggregates (Part B).
* Adoption v10 has a broken-formula problem (150 rows) and does not carry the 2023 rebate non-selectee flag (Part B ii), which matters for how far any "delivered" count can be trusted.

---

## Part B. 2023 rebate round: what is obtainable (plan step 2)

### B(i). Is the 2023 selectee list available as a file?

**No static file with district names, states, bus counts and fuel types was found.** What exists:

| Item | Status | Label |
|---|---|---|
| Selectee PDF/xlsx/csv on epa.gov | None. 2023 Q&A 6.13 (PDF p.66, posted 7/22/2024): "Will EPA provide the list of 2023 Rebates selectees in a PDF format? Answer: No. Given the dynamic nature of the program in that individual tentatively selected applicants and selectees will move through the different phases of the rebate program ... stakeholders are referred to the Clean School Bus Program Awards page ... You may download an Excel file with the selectee information using the download button in the top right corner of the data table." | OPENED (`epa/raw/fy23-csb-rebate-q-and-a-2024-12-30.pdf`) |
| The Excel download | Generated from the interactive Qlik table at https://awsedap.epa.gov/public/extensions/Clean_School_Bus_2023/Clean_School_Bus_2023_Rebates.html ; no stable file URL; not scripted by me, **not retrieved**. A person with a browser would have to click it, and date-stamp the file (it is a moving snapshot with a "Project Status" column) | NOT VERIFIED |
| Live awards page (fetched 2026-12-05, "Last updated on July 1, 2026") | Links only the two Qlik pages (rebates, grants); no file links; text: "EPA is no longer pulling applicants from the 2022 and 2023 CSB Rebates waitlists." Lists three rounds only | OPENED |
| Waitlist PDF (non-selected applicants) | Removed from epa.gov in fall 2024 (Q&A 6.14, posted 11/18/2024: "EPA removed the waitlist in Fall 2024 since we are no longer pulling applicants"); prior work recovered it from the Internet Archive (`epa/raw/2023-csb-rebates-waitlist-2024-05.pdf`). Not repeated here | per `epa/SOURCES.md` |
| Per-state EPA news releases of 28-29 May 2024 | Static HTML on epa.gov, one per state, naming each selected district with dollars and number of "clean school buses". Iowa (https://www.epa.gov/node/289897) downloaded and OPENED: 7 districts, e.g. "Albia Community School District has been selected to receive $620,000 in rebate funding to purchase three clean school buses." Wisconsin (https://www.epa.gov/node/289892) read through the fetch tool: 24 districts; "Mayville School District has been selected to receive $800,000 ... four clean school buses." **No fuel type, no NCES ID.** I did not harvest all states; EPA search results list at least Iowa, Wisconsin, New Hampshire, Vermont, Pennsylvania, Oregon, Maine, Arizona, North Carolina, Washington (SEARCH) | FILE (Iowa), OPENED (Wisconsin) |
| "Next steps for selectees" webinar deck, 2024-06-13 | https://epa.gov/system/files/documents/2024-06/optimized-2023-csb-rebate-selectees-next-steps-2024-06-13.pdf : not a list; carries dates (see B iii) | FILE |
| Aggregates | Fourth Report to Congress (Jan 2025), PDF p.20: "The EPA selected more than 550 school districts spanning nearly every state ... These rebates will help school districts purchase over 3,600 clean school buses." | OPENED |
| Source used by WRI | Table A1/bus-level sources cite "FOIA 3/14/2024" and the awards page (the 2023 round rows cite `.../clean-school-bus-program-awards`); WRI therefore holds award-level data from a FOIA response | FILE |

So for plan step 2 the selectee list cannot be obtained as a file by plain requests; the gate "if the selectee list cannot be obtained as a file, the step is not run" applies unless a person downloads the Qlik Excel (or WRI shares its FOIA file).

### B(ii). Funding-source codes in the adoption dataset's documentation (Table A1)

**Table A1 does not define the round codes.** I read the whole of `supplemental_table_A1_data_description_and_sources_v10.xlsx` (sheet "Table A1", 166 rows) and the v10 technical note and change log. For the bus-level funding field it says only:

* 3y "Multiple funding sources used?" - "Based on whether more than one funding source is listed in the ESB's row".
* 3z "Funding source" (Text; "Original WRI data collection", source "Various, see 'Source' columns"); 3aa "Agency administering funds"; 3ad "Charging funding source" - "A funding source is listed here if the funds were awarded specifically for the charging infrastructure".
* 5o "EPA 2022 Clean School Bus Rebate Program prioritized school district?" and 5p "EPA 2023 Clean School Bus Grant & Rebate Programs prioritized school district?" (5p's source link is the grants page; its note reads "These districts are prioritized for the 2023 Clean School Bus Grants Program under the Bipartisan Infrastructure Law").
* 6e "Applied for ESB funding but not awarded" - note: "This is not a comprehensive list. It is included for informational purposes but should not be used to analyze characteristics or trends of ESB funding applicants." Observed values: "2022 CSBP rebate" (1,372 district rows), "2023 CSBP grant" (160), both (121), plus Rural School Bus Pilot, VW, DERA; **there is no value for the 2023 rebate round**, so the dataset flags non-selected applicants for 2022 rebates and 2023 grants only.

The codes are free-text labels in the bus-level sheet, "3z Funding source 1-4". Observed in v10 (FILE; counts are buses carrying the label in slot 1):

| Label in v10 | Buses | Awarded-quarter years of those buses | Reading |
|---|---|---|---|
| "Clean School Bus Rebate Program Round 1" | 2,241 | 2022 (2,208), 2023 (33) | 2022 rebates (+ waitlist pulls) |
| "Clean School Bus Grant Program Round 2" | 2,981 | 2023 (2,931), 2021 (50, unexplained) | 2023 grants |
| **"Clean School Bus Rebate Program Round 3"** | **3,381** | **2024: Q2 3,348, Q3 27, Q4 5; one blank** | **2023 rebates**, selected May 2024 |

The mapping Round 1/2/3 = 2022 rebates / 2023 grants / 2023 rebates is **my inference**, supported by (a) EPA's awards page (OPENED, live 2026-12-05): "The 2022 CSB Rebates was the first round of funding from EPA Clean School Bus Program. The 2023 CSB Rebates was the third round ... The 2023 CSB Grants was the second round"; (b) 3,362 of the 3,381 Round 3 rows cite the EPA awards page as source and nearly all have an award quarter of 2024 Q2 (the May 2024 selection). WRI does not define "Round" in the documents on disk; a person would have to ask WRI. There is **no separate label for a 2024 grant round**: EPA's own Fourth Report lists the programmes as 2022 rebate, 2023 grant, 2023 rebate and 2024 rebate (no 2024 grant); v10 has no "Round 4" label, so buses from the 2024 rebate round (applications closed 9 Jan 2025) are either absent or carry another label. NOT VERIFIED.

### B(iii). How the 2023 lottery was drawn, and the dates (quotes)

All page numbers are PDF page numbers.

**Pools, priority, state rules.** 2023 Clean School Bus Rebates Program Guide (EPA-420-B-25-011, originally Sept 2023, updated May 2024 and April 2025; `epa/raw/fy23_program_guide_P101HJVJ.pdf`; https://nepis.epa.gov/Exe/ZyPDF.cgi?Dockey=P101HJVJ.pdf), Section 6, PDF pp.20-23:

> "All applications submitted to EPA by the deadline will undergo a threshold eligibility check prior to the lottery selection process. Applications that do not meet threshold criteria will be marked as ineligible and will not be placed into the lottery selection process." (p.20; the Guide's fuller wording: "All eligible applications will be placed in a single ordered list using a random number generator lottery process. EPA will select applicants for funding in the following order, working from the top (highest rank) to the bottom (lowest rank):")
> "1. Clean School Bus Funding Pool: The single highest ranked application in the lottery from each state and territory that submitted an application is selected regardless of vehicle type and prioritization. 2. Clean School Bus Funding Pool: Remaining applications requesting ZE, CNG, propane, or any combination thereof AND that meet one or more prioritization until funding pool is allocated. 3. Clean School Bus Funding Pool Remaining applications requesting ZE, CNG, propane, or any combination thereof AND do not meet one or more prioritization until funding pool is allocated. 4. Zero Emissions Funding Pool: Remaining applications exclusively requesting ZE buses AND that meet one or more prioritizations until funding pool is allocated. 5. Zero Emissions Funding Pool: Remaining applications exclusively requesting ZE buses AND do not meet one or more prioritization until funding pool is allocated."
> "Pursuant to the CSB statute, EPA will ensure that the total amount of funds awarded to entities in a state does not exceed 10 percent of the amount made available for the program during a fiscal year. Because of this, it is possible for an applicant to be skipped over in the selection process in favor of an applicant from a state that has yet to hit the 10% limit." (p.21)
> Footnotes: "for each fiscal year between 2022 and 2026, $500 million is available to fund ZE and clean school buses, and $500 million is available to fund only ZE school buses." (fn 28); "EPA currently expects to award approximately 60% of total funding for the 2023 Rebates Program to prioritized applicants." (fn 29)
> "Applications not selected by lottery will remain in random number order on a waitlist. If a selectee does not complete the remaining required steps early in the rebate process, drops out, or is otherwise deemed ineligible, that selectee will be removed from the program. Those funds may be offered to other 2023 applicants on the waitlist. EPA will follow the selection process above when reallocating these funds. Applicants may be pulled from the waitlist up to 90 days after the initial selection notification." (p.23)
> Multiple applications: "If multiple applications are submitted for the same school district, EPA will ask the school district contacts listed in the applications to choose one application prior to the lottery selection process." (p.20)

2023 Q&A (`epa/raw/fy23-csb-rebate-q-and-a-2024-12-30.pdf`), PDF pp.63-66: 6.1 "All eligible applications submitted by the deadline will be placed in a single ordered list using a random number generator lottery process. The statute outlines that the Federal assistance must be split in two equal funding pools, one for clean school buses and the other for ZE school buses." 6.5: "EPA will ensure that at least one application is selected for funding from each state or territory that submits an eligible application. Also, pursuant to the Clean School Bus statute, EPA will ensure that the amount of funds awarded to bus fleets in a state does not exceed 10 percent of the amount made available in a fiscal year. Note that the Clean School Bus Program provided Clean School Bus Grants during FY2023; thus, for example, if a state received 4% of FY2023 funds via Grants, that state would be eligible to receive 6% of available funding from the FY2023 Rebates." 6.6 (two prioritisation categories give no extra preference): "No." Fourth Report, PDF p.20: two states, New York and California, "reached that cap of receiving no more than $96.5 million in funding."

**Dates.**

| Event | Date and source |
|---|---|
| Round opened | September 28, 2023 (Guide Table 2, PDF p.6); the webinar deck says September 27, 2023 |
| Application deadline | **Conflict inside EPA documents**: January 31, 2024, 4 PM ET (Guide Table 2 and text, PDF pp.6 and 18, even in the April 2025 edition) versus **February 14, 2024, 4 PM Eastern** (Q&A 5.2 and 5.3, PDF p.46, each shown with "Date Posted: 9/28/2023"; also the 2024-06-13 webinar slide "Application Deadline February 14, 2024"). NOT VERIFIED which governed; I could not find an extension notice |
| Review and lottery | "February 2024 - EPA reviews applications and begins the selection process" (Guide Table 2). No lottery-draw date is stated |
| Selection notification | Guide Table 2: "April 2024"; Q&A 7.1 (PDF p.66): "May 2024"; webinar slide: "May 29, 2024"; EPA state releases dated May 28/29, 2024; Fourth Report p.20: "selections were announced in May 2024" |
| Waitlist pulls | Guide: up to 90 days after the initial selection notification; Q&A 7.2: those pulled "will be notified 30, 60, and 90 days after the initial selection notification". Fourth Report p.20: "The 2023 CSB Rebate Program waitlist pulls were finalized in mid-August 2024. A total of 61 school districts were selected from the waitlist to receive 284 buses"; p.21: "68 schools were tentatively selected from the waitlist and are currently undergoing eligibility checks" |
| Waitlist file | Posted May 2024 (file name `2023-csb-rebates-waitlist-2024-05.pdf`, 338 districts per earlier work); removed fall 2024 |
| Purchase-order (Payment Request Form) deadline | Guide: April-October 2024; webinar slide: November 29, 2024, 4:00 p.m. ET |
| Project period / close-out | Guide: April 2026; webinar slide and Q&A supplement: May 29, 2026 |

The waitlist is "in alphabetical order rather than by lottery selection order" (per earlier work on the PDF); no lottery number is published (2022 Q&A 6.11, per earlier work).

---

## Part C. Published parameters for the diesel and carbon calculation (plan step 4)

Nothing is computed. Source class: **P** = agency or national-laboratory document; **J** = peer-reviewed paper; **S** = secondary or NGO; **M** = model documentation. PDF page numbers unless noted; local copies in `/home/user/zdata/school_bus/params/raw/` (EPA CSB files in `epa/`).

### C.0 Compact table

| Parameter | Values and sources (class) | Disagreement |
|---|---|---|
| 1. Annual miles per school bus | **10,000** EPA CSB 4th Report (P; applicant-reported, about 7,000 buses). **14,000** WRI TCO note (S/P: says EPA DERA default; also 13,223 from NREL route lengths and school days). 14,084 AFDC/Argonne (P, derived). 190,134 miles over 13.5 y (= 14,084/y) Choma PNAS (J). **7,069** Massachusetts RMV odometer data, 8,007 buses (P, state). "over 12,000" School Bus Fleet via VEIC (S). FHWA VM-1 "buses" (all buses, not school-only): 19,300 (2022), 18,295 (2023), 16,494 (2024) (P). Florida state total 216,294,432 miles; 16,928 buses, 14,581 daily, 11,283 "buses in daily service on FEFP report" (P) | 7,069 to 14,084 for school-bus-specific sources (factor 2); FHWA all-bus figure is higher. By district type: Florida district miles and the Massachusetts distribution (Fig. 8) exist; no national table by locale found |
| 2. Diesel fuel economy (mpg) | WRI TCO note Table 9: **Type A 10.50, Type C 6.59, Type D 6.32** (S; city/highway 8.9/12.5, 5.5/8.0, 4.5/8.5). FHWA VM-1 buses 7.4 (2022, 2023), 7.5 (2024) (P, all buses). Choma **7.36** fleet average (J). AFDC widget 6.5712 (P, derived from WRI/SBF). CEC final reports: replaced diesel buses 5.0 and 6 (recipient-reported, P) | 6.3 to 7.5 for Type C/D and fleet averages; Type A far higher; EPA's CSB report gives none (MOVES) |
| 3. CO2 per gallon diesel | **10.21 kg** EPA GHG Emission Factors Hub 2025 (P). **10,180 g** EPA/DOT common factor, EPA GHG equivalencies page (P). **10.19 kg** (22.45 lb) EIA coefficient table (P) | 10.18-10.21 (0.3%) |
| 4. ESB energy use (kWh/mile) | VEIC/MA DOER 2018, 3 Lion buses: **1.3-1.4** on-board (state-of-charge method), **2.38** metered at charger, 1.47 with managed charging, **above 3** if plugged in over 10 h (P). MN PCA pilot 2024: **2.2** average (2.0 warm, 2.5 cold months) (P). Blue Bird/DOE dynamometer: 1.52-1.53 baseline prototype, 1.39 efficiency prototype, 1.26 final target (P; not in-service). Choma: **1.54** plus 4.8% grid loss plus 10% charging loss (J). WRI TCO Table 9: Type C electric 22.10 MPGe, A 39.46, D 25.32, at "40.3 kWh ... per gallon of diesel" (S). CEC final reports: 12-month miles and kWh for individual buses (P, tiny N) | 1.3 to 2.4+ depending on whether charger losses and idle plug-in load are counted; sources do not say what they include in most cases |
| 5. Grid emission factors | **eGRID2023** (data year 2023; released 2025-01-15, rev 1 2025-01-17, rev 2 2025-06-12) is the latest edition; EPA page (updated 2026-11-24): "No further information is available regarding EPA's publication of further eGRID iterations." U.S. total output CO2 **767.2 lb/MWh**; subregions 242.1 (NYUP) to 1,543.1 (PRMS); table in C.5. Grid gross loss 4.1-4.4% (P) | No 2024 or 2025 data-year edition exists; Hub 2025 quotes the January 2025 version (e.g. CAMX 436.7, ERCT 738.0), rev 2 gives CAMX 428.5, ERCT 733.9; Choma uses an EIA projection 492 lb/MWh for 2023-36 (J) |
| 6. Programme service life and scrappage | Buses must "serve the school district listed on the application for at least five years from the date of delivery" (2022 and 2023 guides). Scrap model year 2010 or older diesel buses (both rounds); substitution rules below. EPA's emission accounting assumes "a useful operating life of 15 years" (4th Report). WRI 14 years; Choma 13.5; Argonne 12 y / 350,000 miles | Required 5 years vs assumed 12-15 years |
| 7. NOx and PM2.5 by model year | **No EPA document I could open gives per-mile factors by model year for school buses.** EPA says they come from MOVES 4.0.1 (regulatory classes 41, 42, 46, 47); DEQ from MOVES3. Partial: MassDOT quotes MOVES3.1 Class 7 diesel NOx **0.0219 kg/mi (MY1993)** vs **0.00237 kg/mi (MY2023)**. Choma (secondary): MY2005 buses about 12 times the PM2.5 and 4 times the NOx per mile of MY2010 | Not obtainable without running MOVES (see blocked list) |
| 8. Lifecycle/upstream | Choma et al. PNAS 2024 (J): 181 t CO2e less per bus. Argonne ANL/ESIA-25/17 (P): vehicle-cycle inventory, no net result. West Virginia study (J, MDPI 2026): no GHG advantage in WV (SEARCH only). EPA's 4th Report states no upstream or battery term in the passages read. ESBI/AFLEET page (S): electric lower on every U.S. region | Result depends on grid; one study finds no advantage on a coal grid |

### C.1 Annual miles per school bus

1. **EPA Clean School Bus Program Fourth Report to Congress, Fiscal Year 2024** (EPA-420-R-25-004, Jan 2025), Appendix "Methodology", PDF p.43. https://www.epa.gov/system/files/documents/2026-04/420r25004.pdf . OPENED/FILE. "Based on user-reported data from nearly 7,000 school buses, it is assumed: School buses are driven an average of 10,000 miles per year. School buses idle for 163 hours per year." Footnote y: "CSB Program applicants and selectees provided the EPA with data on average annual idling hours and average miles driven for each bus to be replaced through the 2022 and 2023 CSB Rebate Programs. The values of 10,000 miles and 163 hours per year were selected as representative values at a national level based on this robust dataset." Equation 1 term (p.44): "VMT: ... is assumed to be 10,000 miles per year for each bus."
2. **WRI, Recommended Total Cost of Ownership Parameters for Electric School Buses: Summary of Methods and Data**, Technical Note v2, January 2025, Table 4, p.5 and text. https://files.wri.org/d8/s3fs-public/2025-01/recommended-total-cost-ownership-esb-summary-methods-data-v2.pdf . OPENED. "ANNUAL VEHICLE MILEAGE (MILES/YEAR) 14,000 ... Note: This value is recommended for all size and fuel types." "Where estimates for a specific community are not available, analysts should use 14,000 miles per year." "The primary source referenced for this value is the default values recommended by the US Environmental Protection Agency (EPA) for calculations of Diesel Emission Reduction Act emissions impacts (EPA 2017)." Cross-check: "The resulting estimate of annual vehicle miles traveled is 13,223-this is less than the value recommended by the EPA but does not account for nonroute mileage". (S: NGO document that cites an EPA 2017 default; the EPA 2017 document itself was not found.)
3. **FHWA, Highway Statistics, Table VM-1** (2023 edition updated March 2025; 2024 edition updated February 2026), https://www.fhwa.dot.gov/policyinformation/statistics/2024/pdf/vm1.pdf . FILE. Row "Average miles traveled per vehicle", column BUSES: 2024 16,494; 2023 18,295; 2022 19,300 (the column is all buses; school, transit and intercity are not separated here).
4. **Choma, Robinson, Nadeau, "Adopting electric school buses in the United States: Health and climate benefits," PNAS 121(22), e2320338121 (2024)**, PDF p.2: "we report per-vehicle results, which assume school buses are driven a total of 190,134 miles over the next 13.5 y". Open access. https://stnonline.com/wp-content/uploads/2024/06/choma-et-al-2024-adopting-electric-school-buses-in-the-united-states-health-and-climate-benefits.pdf (J).
5. **MassDOT, Massachusetts Zero-Emission School Bus Transition Report** (final draft 2024-01-12), PDF pp.34, 41: "The average annual vehicle miles travelled (VMT) for each regulatory class and age was estimated using the annual RMV mileage data from 2018-2022, available for only 8,007 school buses." "The annual average school bus mileage (7,069) from the RMV mileage data was utilized for these cost estimates." Also "the number of school bus operating days in Massachusetts was estimated to be 156". https://www.mass.gov/doc/zero-emission-school-bus-report/download (P).
6. **VEIC for MA DOER, Electric School Bus Pilot Project Evaluation** (April 2018), PDF p.29: the diesel school bus "nationally, which, according to the magazine School Bus Fleet, logs over 12,000 miles per year over the course of the 180 day school year" (S, trade-press figure; the three pilot buses drove 4,000-5,000 miles).
7. **Argonne, ANL/ESIA-25/17 Vehicle-Cycle Inventory for Type C School Buses and Intracity Transit Buses** (Oct 2025), PDF p.26: "Based on the annual mileage of 14,084 miles (Alternative Fuels Data Center, 2024)"; "The average vehicle lifetime of a school bus is usually 350,000 miles or 12 years (Kay et al., 2011)". https://www.osti.gov/servlets/purl/3012136 (P). The AFDC widget (https://afdc.energy.gov/data/widgets/10309, "School Bus 14084") cites FHWA VM-1 2024, WRI ESB Initiative TCO Table 1 and School Bus Fleet Fact Book 2024 (derived, P/S).
8. **Florida DOE, 2023-24 Transportation Profiles** (Vol. 31, March 2025), PDF p.4 State Totals: "Total Buses 16,928; Daily 14,581; ... Buses in Daily Service on FEFP Report 11,283; ... Route Miles 208,593,814; Field/Activity Trip Miles 7,700,618; Total Miles 216,294,432." District-level miles are in each district block (P). No per-bus figure is stated; not divided here.
9. Not obtained: NREL school bus drive-cycle study (Duran and Walkowicz 2013) and NREL Fleet DNA school bus report, both on www.nrel.gov (host not allowed in this session).

### C.2 Diesel school bus fuel economy

1. **WRI TCO note v2 (Jan 2025), Table 9, p.9** (S): "Overall fuel economy (MPGe) ... Type A electric 39.46, diesel 10.50; Type C electric 22.10, diesel 6.59; Type D electric 25.32, diesel 6.32"; city/highway diesel 8.90/12.50, 5.50/8.00, 4.50/8.50. The note states the values "were collected from 12 different sources", that "There is only one real-world study of the Type C values and no empirical data for the Type A values", and that "the recommended MPGe for electric Type D vehicles is higher than that for Type C vehicles. This is not what might be expected and is likely a function of poor data quality."
2. **FHWA Highway Statistics Table VM-1**: "Average miles traveled per gallon of fuel consumed", BUSES: 7.4 (2022), 7.4 (2023), 7.5 (2024). All buses (P).
3. **Choma et al. 2024**, PDF p.10: "For diesel buses, we assume a fleet-average fuel economy of 7.36 miles per gallon (SI Appendix, section 1.4), which yields 1,383 grams of CO2 per mile assuming 10,180 grams of CO2 per gallon of diesel" (J; SI not opened).
4. **DOE AFDC widget 10310** (Average Fuel Economy by Major Vehicle Category): School Bus 6.5712 mpg; sources FHWA VM-1 2024 and WRI TCO 2025 Table 1 (derived).
5. **CEC School Bus Replacement Program final project reports** (recipient-reported): Kern County Office of Education (CEC-600-2024-055) "The replaced diesel fuel bus had a miles-per-diesel-gallon average of 5.0"; Eureka City Schools (CEC-600-2024-061) "of 6"; Hanford JUHSD (CEC-600-2025-007) "of 6 miles per gallon". Caution: the Kern report states "12,212 miles ... total reduction of 61,060 gallons of diesel", which does not follow from 12,212 miles at 5.0 mpg, so its arithmetic should not be used.
6. EPA's CSB reports state no mpg; they use MOVES running rates. NREL Fleet DNA not obtainable (host blocked).

### C.3 CO2 per gallon of diesel

1. **EPA, Emission Factors for Greenhouse Gas Inventories, 2025 Hub** (last modified January 15, 2025), Table 1 (p.1): "Distillate Fuel Oil No. 2 ... 0.138 [mmBtu/gallon] ... 73.96 [kg CO2/mmBtu] ... 10.21 [kg CO2/gallon]"; Table 2 Mobile Combustion CO2 (p.2): "Diesel Fuel 10.21 gallon" (kg CO2 per unit). https://www.epa.gov/system/files/documents/2025-01/ghg-emission-factors-hub-2025.pdf ; page https://www.epa.gov/climateleadership/ghg-emission-factors-hub lists 2025 as latest (P).
2. **EPA, Greenhouse Gases Equivalencies Calculator - Calculations and References** (page last updated Aug 4, 2026): "the agencies stated that they had agreed to use a common conversion factor of 10,180 grams of CO2 emissions per gallon of diesel consumed (Federal Register 2010)". https://www.epa.gov/energy/greenhouse-gases-equivalencies-calculator-calculations-and-references (P).
3. **EIA, Carbon Dioxide Emissions Coefficients**: "Diesel and Home Heating Fuel (Distillate Fuel Oil) 22.45 [lb] gallon 10.19 [kg] gallon". https://www.eia.gov/environment/emissions/co2_vol_mass.php (P).

### C.4 Electric school bus energy use (kWh/mile), measured where possible

1. **VEIC for MA DOER, Electric School Bus Pilot Project Evaluation** (April 20, 2018), three Lion buses in Amherst, Cambridge, Concord, 12-month pilot (P). PDF p.33: "The electric school buses consistently operated with an efficiency of 1.3 to 1.4 kWh per mile." PDF p.32: "In their project proposal, Lion bus estimated their bus operating efficiency to be 1.3 - 1.4 kWh. We observed a much lower level of efficiency (or higher level of energy usage per mile), 2.38 kWh/mile, after accounting for 'vampire loads' that occur during charging ... leaving the bus plugged in for longer than 10 hours ... can more than double the amount of energy used per mile, reducing overall operating efficiency from ~1.5 kWh/mile to more than 3 kWh/mile." The 1.3-1.4 figure came from battery state of charge, 2.38 from a meter at the charger. https://www.mass.gov/doc/mass-doer-electric-school-bus-pilot-project-evaluation/download
2. **Minnesota Pollution Control Agency, Electric school bus pilot project report** (May 2024), PDF pp.2, 5 (P; "the MPCA funded eight electric school buses"): "Average efficiency of the electric vehicle drivetrain was 2.2 kWh per mile." "warmer months requiring an average of 2 kWh per mile and colder months requiring an average of 2.5 kWh per mile." https://www.pca.state.mn.us/sites/default/files/p-gen4-23.pdf
3. **Blue Bird Corporation, Vehicle-to-Grid Electric School Bus Commercialization Project, DOE final report DE-EE0007995** (project period 2017-2022), PDF pp.4, 6: "An electric school bus baseline energy efficiency of 1.52 kWh/mile was established through dynamometer testing of an early prototype bus"; prototype later "achieved energy efficiency of 1.39 kWh/mile"; target changed to 1.26 kWh/mile. Dynamometer, not in service (P). https://www.osti.gov/servlets/purl/1959341
4. **Choma et al. 2024** PDF p.10: "We assume electric school buses consume 1.54 kWh per mile driven (13, 30), in addition to 4.8% electricity grid losses (115) and 10% charging losses (116)" (J; assumption from earlier sources, not a new measurement).
5. **WRI TCO note v2**, p.8-9: the note converts with "40.3 kilowatt-hours (kWh) ... as the electric energy equivalent of one gallon of diesel (EIA n.d.)"; Type C electric 22.10 MPGe (S). Not converted here.
6. **CEC final project reports** (single buses, 12 months, recipient-reported): Eureka Bus #6: 15,526 miles and 21,115.36 kWh; Hanford JUHSD Bus 21: 3,303 miles and 7,108.77 kWh; Kern (three buses): 12,212 miles and 22,148.44 kWh (the same Kern report has the arithmetic error noted in C.2). Raw numbers only (P, tiny N).
7. NREL dataset "School Bus Statistics Across Multiple Fuel Types" (OSTI dataset 17428001, 31 Aurora Public Schools buses: 7 electric, 8 diesel, 8 gasoline, 8 propane; 672 vehicle-days; CAN-logger daily distance and energy) exists and is the best candidate for measured electric and diesel values from one district; I opened its description only, did not download or analyse it (OPENED page). https://www.osti.gov/dataexplorer/biblio/dataset/17428001
8. SEARCH only, page blocked: West Virginia University study in MDPI Sustainability 18(2):838 (2026), summary says electric bus 0.37 mile/kWh annual average (about 2.7 kWh/mile) and "An Investigation into Electric School Bus Energy Consumption and Its V2G Opportunities".
9. Do not use: NREL/TP-5400-83038 is a Duluth transit-bus evaluation, not school buses (search summaries conflated it).

### C.5 Electricity emission factors by region (eGRID)

* **Latest edition**: eGRID2023, data year 2023. Released 2025-01-15; Revision 1 2025-01-17; Revision 2 2025-06-12. EPA's detailed-data page (OPENED 2026-12-05, "Last updated on November 24, 2026"): "No further information is available regarding EPA's publication of further eGRID iterations." So no 2024 or 2025 data-year values exist from EPA; 2024-2025 factors would have to be eGRID2023 held fixed or another source (NREL Cambium is on a blocked host).
* **Files**: https://www.epa.gov/egrid/summary-data (page); summary tables https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf and `.xlsx`; full data https://www.epa.gov/system/files/documents/2025-06/egrid2023_data_rev2.xlsx (sheets UNT23, GEN23, PLNT23, ST23, BA23, SRL23 subregion, NRL23, US23, GGL23 grid gross loss); technical guide https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf . All downloaded to `params/raw/` (summary tables pdf+xlsx, data xlsx, technical guide).
* **Licence**: no licence is stated on the eGRID pages. EPA's disclaimers page (OPENED) says under "Copyright Status": "The U.S. Government retains a nonexclusive, royalty-free license to publish or reproduce these documents ... These documents may be freely distributed and used for non-commercial, scientific and educational purposes. Commercial use of the documents available from the EPA websites may be protected under the U.S. and Foreign Copyright Laws. Individual documents on the EPA website may have different copyright conditions." No explicit statement for the eGRID data files: NOT VERIFIED.
* **Disagreement across EPA products**: the 2025 GHG Hub (Table 6, "Source: EPA eGRID2023, January 2025") gives CAMX 436.7 and ERCT 738.0 lb CO2/MWh; summary tables rev 2 (produced after the June 2025 revision) give CAMX 428.5 and ERCT 733.9. Use rev 2 and state it.
* **Total output emission rates, eGRID2023 rev 2, lb/MWh** (Table 1, PDF p.2; CO2 / CO2e / annual NOx): AKGD 899.6/905.1/5.6; AKMS 520.5/522.4/8.1; AZNM 703.7/706.2/0.4; CAMX 428.5/430.0/0.3; ERCT 733.9/736.6/0.4; FRCC 782.3/784.8/0.2; HIMS 1,123.4/1,133.3/7.6; HIOA 1,489.5/1,498.9/3.9; MROE 1,397.3/1,405.0/1.0; MROW 920.1/926.6/0.7; NEWE 539.3/543.2/0.3; NWPP 631.7/635.3/0.6; NYCW 864.5/865.7/0.2; NYLI 1,180.7/1,189.3/0.8; NYUP 242.1/242.8/0.1; PRMS 1,543.1/1,548.5/3.9; RFCE 596.9/599.2/0.2; RFCM 970.6/976.0/0.5; RFCW 911.4/916.1/0.4; RMPA 1,036.6/1,042.5/0.5; SPNO 862.0/867.7/0.5; SPSO 872.0/875.6/0.7; SRMV 739.7/741.7/0.5; SRMW 1,239.8/1,248.6/0.8; SRSO 842.3/846.0/0.3; SRTV 898.1/903.3/0.4; SRVC 593.4/596.3/0.3; **U.S. 767.2/770.9/0.5**. Grid gross loss 4.1% to 4.4% by subregion (PDF p.2, last column). Non-baseload rates are in the same table.
* Second source for the level: Choma et al. use an EIA projection of "492 lb. of CO2 per MWh for the 13.5-y period between 2023 and 2036" (PDF p.10; J); the two answer different questions (projected average versus 2023 actual) and are not reconciled here.

### C.6 Service life, scrappage and replacement rules the programme sets

Local copies: `epa/raw/fy22_program_guide_P1014WNH.pdf` (2022 CSB Rebates Program Guide, EPA-420-B-22-025, May 2022) and `epa/raw/fy23_program_guide_P101HJVJ.pdf` (2023 guide above). OPENED.

* **Five years**. 2022 guide PDF p.5: applicants must identify the district "that will be served by the new replacement bus for not less than five years from the date of delivery"; new bus requirement 6 (PDF p.7): "Serve the school district listed on the application for at least five years from the date of delivery". 2023 guide PDF p.8: "It is a requirement that the identified school district be served by the new replacement bus(es) for a minimum of five years from the date of delivery"; requirement 10 (PDF p.11): "Serve the school district listed on the application for at least five years from the date of delivery, unless the award is to an eligible contractor and the contract with the school district ends before the end of the 5-year period, in which case those school buses may be operated by another local educational agency eligible for prioritization within the same state". Record keeping "for five years after delivery" (2023 guide). No document I read says how long the programme assumes the bus lasts beyond this; the programme's own emission accounting uses 15 years (C.1 item 1: "Every school bus has a useful operating life of 15 years").
* **Old bus, model year**. 2022 guide PDF p.7: "Old buses to be replaced must: 1. Be vehicle model year 2010 or older diesel-powered school buses that will be scrapped if selected for funding. a. If a fleet has no eligible 2010 or older diesel school buses and is requesting zero-emission school bus replacements, the fleet can either: i. Scrap 2010 or older non-diesel internal combustion engine buses; or ii. Scrap, sell, or donate 2011 or newer internal combustion engine buses". Also GVWR 10,001 lb or more, operational at application, and "provided bus service to a public school district for at least 3 days/week on average during the 2021/2022 school year". 2023 guide PDF p.10 repeats the same rule ("2011 or newer diesel or non-diesel internal combustion engine buses") with "2022/2023 school year". Table 3 footnote (p.11): "existing, non-diesel internal combustion engine buses that are 2010 or older must be scrapped; existing, diesel or non-diesel internal combustion engine buses that are 2011 or newer may be scrapped, sold, or donated."
* **New bus, model year**. 2022 guide PDF p.7: "Be EPA certified vehicle model year 2021 or newer". 2023 guide PDF p.10: "Be model year 2022 or newer"; "Be purchased, not leased or leased-to-own"; battery-electric conversions and repowers "are not eligible for funding".
* **Scrappage method**. 2023 guide: "The preferred scrappage method is cutting a three-inch-by-three-inch hole in the engine block" with photos and a signed scrap-yard letter (Section 9, PDF p.25). Fourth Report p.43: "Every existing MY2010 or older bus replaced through the 2022 CSB Rebate Program is scrapped, as required in the 2022 Program Guide. Every existing MY2011 or newer bus ... is assumed to remain in use."
* Related from the 2023 Q&A 6.8 (PDF p.64): "No. A random lottery process is used to select rebate recipients. Scrappage plans do not impact selection."

### C.7 Diesel school bus NOx and PM2.5 by model year

No EPA document I could open gives per-mile NOx or PM2.5 by model year for school buses.

* **EPA Fourth Report**, PDF pp.44-45: "EFrunning: ... emission factors of each criteria air pollutant and GHG ... are calculated for each year using the MOVES model based on the school bus regulatory class, fuel type, MY, and emissions year." "MOVES Regulatory Class IDs 41, 42, 46, and 47 respectively correspond with vehicle class sizes Class 3, Class 4 and 5, Class 6 and 7, and Class 8a and 8b." "MOVES 4.0.1" with AFLEET 2023 for propane. No rate is printed (P).
* **EPA Diesel Emissions Quantifier release notes** (PDF p.3): "Onroad emission factors have been updated using MOVES3. (v. 9.0)"; the user guide (July 2021) has no factor table. https://cfpub.epa.gov/quantifier/assets/docs/ (M; no values).
* **EPA-420-R-26-007, Exhaust Emission Rates for Heavy-Duty Onroad Vehicles in MOVES6** (August 2026) documents rates by regulatory class; I found no school-bus-by-model-year table in the text. The rates live in the MOVES database (M).
* **MassDOT report** PDF p.68, quoting MOVES3.1: "a Class 7 MY 1993 diesel vehicle emits nearly nine times more NOx per mile (0.0219 kg/mi) than a Class 7 MY 2023 diesel vehicle (0.00237 kg/mi)" (P, state; not school-bus-specific).
* **Choma et al. 2024** (J, secondary): "MY 2005 diesel school buses are estimated to emit, per mile driven, roughly 12 times more primary PM2.5, 4 times more NOx, and 5 times more VOCs than MY 2010 diesel school buses"; "Primary PM2.5 emission factors per mile dropped by 100 times between MY 1990 and MY 2015"; "For MYs 2005, 2010, and 2020, we use U.S. average lifetime average emission factors per mile from the GREET model", tabulated in SI Table S1 (not opened).
* **CEC final reports** give per-project lifetime reductions (e.g. Hanford: "0.084 short tons of NOx ... and 0.004 short tons of PM2.5" for one bus) but state no per-mile rate.
* A 2008 EPA fact sheet (EPA420-F-08-026, MOBILE6.2-era) is reported by search to give average in-use school diesel bus rates of about 10.5 g/mile NOx and 0.56 g/mile PM2.5; I did not obtain it (SEARCH, historical, not model-year specific).

### C.8 Lifecycle or upstream estimates a careful paper must cite

1. **Choma, Robinson and Nadeau, PNAS 121(22) 2024** (J, open access): "replacing the average diesel bus in the U.S. fleet in 2017 with an electric bus yields $84,200 in total benefits. Climate benefits amount to $40,400/bus ... a reduction in GHG emissions of 181 t of CO2-eq. per bus"; electric: 1.54 kWh/mile, 4.8% grid and 10% charging losses, 492 lb CO2/MWh EIA projection, "59.5 kg of life-cycle CO2-eq. emissions per kWh of battery ... yielding 9.9 t of CO2 for a 166 kWh battery"; diesel 7.36 mpg, 10,180 g CO2/gal; "381 grams of CO2 per mile" electric against "1,383 grams of CO2 per mile" diesel (PDF p.10). Counts tailpipe for diesel and generation plus battery production for electric (no fuel-supply upstream for diesel is stated in the passages I read; NOT VERIFIED).
2. **Argonne, ANL/ESIA-25/17, Vehicle-Cycle Inventory for Type C School Buses and Intracity Transit Buses** (Oct 2025) (P): inventory for the GREET model (materials, batteries, 12-year / 350,000-mile life); no net emission comparison.
3. **West Virginia study, MDPI Sustainability 18(2):838 (2026)** (J; SEARCH summary only, page returned 403): reported to find diesel buses at 4.08 lb CO2 per mile against 5.38 lb for electric on a coal-heavy grid, i.e. no GHG advantage there. The one dissenting result; must be read in full before relying on it.
4. **Electric School Bus Initiative page "The Evidence is Clear"**, citing the Argonne AFLEET Tool 2020 (S, advocacy; OPENED): electric lifecycle GHG "38% less in the Midwest and 47% less in the South Central U.S." than propane, "76% less" in New England.
5. **Scoping review**, "Health, economic, and environmental impacts of electric school bus adoption: A scoping review", Science of the Total Environment (2025), doi 10.1016/j.scitotenv.2025.179843 (SEARCH only; not opened).
6. **EPA's own accounting** (Fourth Report) uses MOVES tailpipe and idle rates and says nothing on upstream grid or battery emissions in the passages read (PDF pp.43-45); the Massachusetts report likewise "excludes upstream emissions from electricity generation and fossil fuel manufacturing" (PDF p.51).

### C.9 Disagreements to carry into the model

* Annual miles: 7,069 (Massachusetts odometer records) to 10,000 (EPA applicant-reported) to 14,000-14,084 (EPA DERA default via WRI; Argonne; Choma) to 16,494-19,300 (FHWA, all buses).
* Diesel mpg: 6.32-6.59 (WRI Types D and C), 6.57 (AFDC), 7.36 (Choma), 7.4-7.5 (FHWA all buses).
* Electric kWh/mile: 1.3-1.4 (on-board, VEIC), 1.5-1.54 (dynamometer, Choma assumption) up to 2.2-2.4 (metered in service, MN and MA), above 3 (long idle plug-in).
* Grid: no EPA edition for 2024 or 2025; Hub and rev 2 differ by revision; EIA projection differs from eGRID actual.
* Service life: 5 years required, 12-15 years assumed.

---

## Blocked, not allowed, or not verified; what a person would have to do

| Item | Why | What a person would have to do |
|---|---|---|
| 2023 rebate selectee table with NCES ID, fuel, status | Interactive Qlik table; EPA says download only from its button | In a browser open https://awsedap.epa.gov/public/extensions/Clean_School_Bus_2023/Clean_School_Bus_2023_Rebates.html , use the download icon, record the date; or ask WRI for its FOIA file; or FOIA EPA (I contacted no one) |
| Meaning of "Round 1/2/3" in WRI v10 and why 150 rows have `#REF!` quarters; whether 2024 rebate buses are included | Not defined in Table A1 | Ask the WRI Electric School Bus Initiative; compare to the EPA awards table |
| Application deadline (Jan 31 vs Feb 14, 2024) | Conflict inside EPA documents | Find an EPA notice or the 2023 guide's first edition; or ask EPA |
| FLDOE 2024-25 profile (https://www.fldoe.org/file/7585/SchDistTrans2425.pdf) | HTTP 403 (Akamai "Access Denied"), not bypassed; saved block page in `fl_fldoe/raw/blocked_403_response.html` | Download in a browser; parse the Electric line per district |
| Kentucky KDE school bus inventory spreadsheet | HTTP 403 on both `education.ky.gov` pages tried; not retried | Browser download |
| MDPI Sustainability 18(2):838 (West Virginia study) | HTTP 403 (Akamai); not bypassed | Read in a browser; check what energy and emissions boundaries it uses |
| NREL documents (school bus Fleet DNA report; 2013 Duran and Walkowicz route-length study; Cambium grid factors) | `www.nrel.gov` is outside this session's allowed network domains (tunnel 502; fetch tool "host not allowed") | Allow `www.nrel.gov` in session network settings, or fetch elsewhere |
| NREL Aurora measured dataset (OSTI 17428001) | Not downloaded (counts only brief) | Download and read measured kWh/mile and mpg for 7 electric and 8 diesel buses |
| HVIP voucher Excel file | No download link in the static page | Open californiahvip.org in a browser, or ask CARB |
| CEC Funded School Buses dashboard | Tableau, interactive | Use the dashboard's download; data as of 2025-03-31 |
| OSPI (Washington) School Bus Information System inventory | Interactive web app; workbook name unknown | Browser download from ospi.k12.wa.us |
| Michigan, Illinois, Colorado, Washington, New Jersey, Texas award lists | Pages seen only through search summaries | Open each programme page and compile district counts |
| Post-2022 all-fuel fleet inventories for other states | No public file found; WRI's fleets data came from records requests | Public-records requests to state education agencies or DMVs (WRI-style); I made none |
| Per-mile NOx and PM2.5 by model year for school buses | No EPA document gives them | Run EPA MOVES (current version) for source type 43, regulatory classes 41/42/46/47, model years 2005-2025; or read Choma SI Table S1 |
| NYSBIP and Florida name matches to NCES IDs | Names only | Match to CCD names within state (not done: it would be a matching step for the later analysis) |
| eGRID data licence | No explicit data licence found | Confirm with EPA eGRID contact; cite the EPA copyright statement |

## Files created

* This note. `/home/user/zdata/school_bus/<folder>/SOURCES.md` for: `ny_open`, `ny_dmv`, `ma_massdot`, `ca_carb`, `ca_hvip`, `ca_cec`, `wri_fleets`, `fl_fldoe`, `ky_kde`, `state_programs`, `afdc`, `epa_sel2023`, `params`, `validation_counts`; the top-level `/home/user/zdata/school_bus/SOURCES.md` has an appended index.
* Derived: `/home/user/zdata/school_bus/validation_counts/fleets_v3_vs_adoption_v10.csv`; `/tmp/claude-0/s/850753382021/scratchpad/work/` holds the scripts (`final_cmp.py`, `cmp2.py`, `wri_load.py`) and parsed text (scratchpad, may be cleared).
