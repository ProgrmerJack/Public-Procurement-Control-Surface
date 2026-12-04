# A second binding green-procurement case outside Norway: vehicles and buses

Scope note (2026-12-04). This note asks whether any binding vehicle or bus procurement requirement outside Norway has (a) evidence that it bound, meaning the requirement exceeded pre-existing practice, (b) a measured delivered outcome, and (c) enough unit-by-time variation for causal estimation.

Source tags:
- **[read]**: I opened the page or file and read the relevant part.
- **[snippet]**: search-result text only.
- **[data-inspected]**: I downloaded the file and tabulated its fields myself. These are descriptive counts and shares only; no econometrics was run.

Downloaded samples are in `/home/user/zdata/second_case/{us_federal,us_state_zeb,eu_cvd_buses}/`, each with a README listing the file, source URL, fields, rows and years.

**Access blocks met:**
- transportenvironment.org returned HTTP 403.
- web.archive.org failed: the proxy tunnel closed mid-exchange.
- transit.dot.gov NTD pages returned Akamai "Access Denied".
- CARB pages via WebFetch returned HTTP 419. A direct PDF download worked.
- EUR-Lex judgment pages served a JavaScript challenge.
- WebFetch of the ICCT PDF returned 403. curl of the same PDF worked.

I did not circumvent any of these.

---

## Q1. US federal ZEV order (EO 14057): are agency × FY ZEV acquisitions and a delivered energy quantity available, and is the variation usable?

### Takeaway
Yes. This is the strongest candidate.

The GSA Federal Fleet Report (FFR) open data give, for about 50 agencies, comparable agency × FY panels for FY2016–FY2025:
- acquisitions by fuel type (BEV, PHEV, FCEV);
- inventory by fuel type;
- fuel consumption by fuel type: gasoline gallons, diesel, and electricity in gasoline gallon equivalents (GGE).

The requirement clearly bound:
- **Before the order:** ZEVs were 0.46–0.91% of acquisitions in FY2016–21.
- **Under the order:** 7.3% in FY2023 and 13.0% in FY2024.
- **After revocation (Jan 2025):** excluding USPS, the share fell from 13.1% in FY2024 to 2.4% in FY2025.

This gives an on/off design that the Norway ferry case lacks. The delivered energy quantity is measurable. Fleet electricity use rose about 12× (FY2022→FY2025). Petroleum displacement, however, is too small relative to agency-year noise to be decided reliably.

### Cited Findings

**Data structure** [data-inspected]
- Each FFR open-data workbook (FY2016–FY2025, in `/home/user/zdata/us_ffr`) contains agency-level tables. Relevant ones:
  - 1-1: inventory, cost, miles;
  - 5-1: worldwide fuel consumption by fuel type;
  - 5-3: inventory by fuel type;
  - 5-4: acquisitions by fuel type;
  - 5-5: disposals.
- The 5-1 footnote reads: "Fuel consumption for all non-gasoline fuels has been converted to gasoline gallon equivalents (GGE)."
- 5-1 columns in FY2025: Gasoline, Diesel, B20, B100, Renewable Diesel, CNG, Electricity, E-85, LNG, LPG, Hydrogen.
- 5-4 columns in FY2025: Gasoline, Diesel, Gasoline/Diesel LGHG, Gasoline/Diesel Hybrid, Gasoline/Diesel Plug-in Hybrid, Battery Electric, Hydrogen Fuel Cell, Low-Speed Electric, E-85, CNG, LNG, LPG.
- **Comparability break:** FY2022 and FY2023 report a single "Zero-Emission Vehicles (ZEVs)" column instead of separate BEV and PHEV columns.
- I built a derived panel: `/home/user/zdata/second_case/us_federal/ffr_agency_fy_zev_fuel_2016_2025.csv` (537 agency-years, 65 agency names, FY2016–2025).

**Government-wide ZEV acquisitions** (BEV or ZEV column + PHEV + FCEV, all agencies) [data-inspected, FFR Table 5-4]

| FY | ZEV acquisitions | Total acquisitions | ZEV share |
|---|---|---|---|
| 2016 | 266 | 67,309 | 0.40% |
| 2017 | 494 | 59,027 | 0.84% |
| 2018 | 496 | 54,549 | 0.91% |
| 2019 | 379 | 50,830 | 0.75% |
| 2020 | 299 | 49,315 | 0.61% |
| 2021 | 257 | 55,818 | 0.46% |
| 2022 | 659 | 38,411 | 1.72% |
| 2023 | 4,234 | 57,915 | 7.31% |
| 2024 | 9,735 | 75,047 | 12.97% |
| 2025 | 5,900 | 43,705 | 13.50% |

- My FY2023 figure (7.3% all agencies, 9.97% excluding USPS) is lower than the 10.6% the team quoted. The difference is probably a definition choice (light-duty only, or excluding USPS). Reconcile before writing.

**USPS dominates FY2025** [data-inspected]
- USPS BEV acquisitions: 3,222 in FY2024; 5,053 of 8,002 in FY2025.
- Excluding USPS, the ZEV share was:
  - 0.65% (FY2021)
  - 2.4% (FY2022)
  - 9.97% (FY2023)
  - 13.06% (FY2024)
  - 2.37% (FY2025)
- FY2025 civilian non-USPS BEV acquisitions were 223 of 20,070; military 196 of 15,633.

**Agency-level ZEV acquisition shares, FY2021 → FY2024 → FY2025** [data-inspected]

| Agency | FY2021 | FY2024 | FY2025 |
|---|---|---|---|
| DOT | 0.7% | 42.0% | 4.2% |
| DOE | 0.6% | 36.4% | 6.3% |
| Army Corps of Engineers (Civil Works) | 0.6% | 22.4% | 1.4% |
| Army | 0.4% | 21.5% | 3.0% |
| Defense Agencies | 0.5% | 18.7% | 2.9% |
| VA | 1.0% | 17.1% | 0.7% |
| State | 3.1% | 11.9% | 6.7% |
| USDA | 0.1% | 10.4% | 1.7% |
| DHS | 0.3% | 9.5% | 1.6% |
| Air Force | 0.2% | 6.6% | 0.2% |
| Navy | 2.1% | 5.0% | 2.1% |
| DOJ | 0.0% | 1.0% | 0.2% |

- 15 agencies had more than 300 acquisitions in FY2022. 61 agency names appear in Table 5-4.

**Delivered energy quantity** (FFR Table 5-1, all agencies) [data-inspected]
- Electricity (GGE):
  - 37,858 (FY2021)
  - 41,838 (FY2022)
  - 97,326 (FY2023)
  - 219,925 (FY2024)
  - 491,748 (FY2025), of which USPS 149,721
- Gasoline (gal):
  - 306.8M (FY2021)
  - 311.3M (FY2022)
  - 333.7M (FY2023)
  - 329.5M (FY2024)
  - 321.3M (FY2025)
- Total fuel: 396.5M GGE in FY2025.
- Agency electricity also rose. For example, DOE went from 624 GGE (FY2021) to 38,408 (FY2025), and Army from 229 to 101,507.
- Agency gasoline is noisy year to year. USDA went 15.87M (FY2019) → 24.74M (FY2021) → 14.88M (FY2022). DHS went 19.81M (FY2022) → 34.11M (FY2025).

**ZEV stock** [data-inspected, FFR Table 5-3, FY2025]
- BEV 13,650 and PHEV 11,108, out of 688,443 vehicles. That is about 3.6%.

**DOE FEMP / FAST tables for FY2000–FY2025** [read; data-inspected]
- FEMP publishes these as Excel tables, sourced from FAST and "Last updated 5/11/2026":
  - alternative fuel GGE by agency × fuel type (ff8);
  - AFVs by agency × fuel type (ff2);
  - domestic vehicles by fuel type (ff3);
  - covered petroleum by agency (ff10, already in hand).
- Sources: [FEMP Federal Fleet Performance Data](https://www.energy.gov/cmei/femp/federal-fleet-performance-data); [FEMP Federal Fleet Vehicle Inventories](https://www.energy.gov/cmei/femp/articles/federal-fleet-vehicle-inventories); [ff8 file](https://www.energy.gov/sites/default/files/2026-06/ff8_alt_fuel_agency_fuel_fy25.xlsx)
- ff3 ("Number of Domestic Vehicles in Covered Federal Agencies by Fuel Type and Year"), domestic covered-agency vehicles [data-inspected]:
  - Electric: 2,726 (2020), 2,643 (2022), 4,315 (2023), 9,314 (2024), 15,165 (2025)
  - PHEV: 1,191 (2020), 1,832 (2022), 5,982 (2023), 10,290 (2024), 10,941 (2025)
  - Total: 645,935 in 2025
  - E85 flex-fuel vehicles fell from 183,650 (2020) to 123,712 (2025).
- FEMP also hosts a page titled "Best Practices for Measuring and Reporting Electricity Use in Federal Fleet EVs". This implies EV electricity is often estimated rather than metered (inference from the page's existence; I did not read it). [read: link on FEMP page]

**OMB/CEQ sustainability scorecards (agency level)** [read]
- They report, for FY2021–FY2023:
  - LD-ZEV acquisitions as a % of light-duty orders;
  - LD ZEV vs ICE inventory;
  - charging ports;
  - Scope 1 "Covered Fleets" GHG in MTCO2e.
- Example, DOE FY2023:
  - LD-ZEV share of LDV orders: 8% (FY2021 baseline), 24% (FY2022), 52% (FY2023).
  - LD ZEVs in inventory: 218 → 709.
  - Scope 1 covered fleets: 43,897 MTCO2e (2% of agency emissions).
  - Source: [DOE FY2023 scorecard](https://sustainability.gov/pdfs/doe-scorecard-fy2023.pdf)
- FY2021 and FY2022 scorecard PDFs exist (HTTP 200). The FY2024 URL pattern returns 404. [data-inspected]

**EO 14057 requirement and shortfall** [read: GAO-25-106972]
- EO 14057 required 100% of light-duty acquisitions to be ZEVs by end of FY2027, and all acquisitions by 2035.
- In FY2023 agencies' combined self-set target was "almost 9,500" light-duty ZEVs through GSA. About 5,500 were ordered (about 42% short).
- GAO used FAST, GSA monthly ordering data and the FFR.
- Barriers cited by agencies:
  - ZEV availability, especially medium/heavy-duty and law-enforcement vehicles;
  - order cancellations;
  - charging: about 10,500 ports active and about 52,500 in process (Nov 2024) against more than 100,000 needed;
  - cost.
- Source: [GAO-25-106972](https://files.gao.gov/reports/GAO-25-106972/index.html)

**Revocation and switch-off** [snippet]
- EO 14148 (Jan 2025) revoked EO 14057.
- A GSA memo paused new ZEV orders, with exceptions for "vehicles for the federal fleet, other than zero emission vehicles".
- GSA Directive 5605.1B (3 Mar 2025) stopped authorising new EV chargers at federal facilities.
- Sources: [Federal Register, FMR rescission](https://www.federalregister.gov/documents/2025/04/17/2025-06582/federal-management-regulation-fmr-rescinding-fmr-bulletin-b-2023-55); [NPR](https://www.npr.org/2025/03/12/nx-s1-5310006/trump-government-electric-vehicles-gsa-evg); [GSA directive](https://www.gsa.gov/directives-library/92449)

**USPS confounder** [snippet]
- The Inflation Reduction Act gave USPS $1.29B for ZE delivery vehicles and $1.71B for infrastructure, usable through FY2031. USPS planned at least 66,000 battery-electric delivery vehicles. Source: [USPS OIG](https://www.uspsoig.gov/es/node/8313)
- An AP report (as summarised in the search result) said that by mid-2025 USPS had received only 300 battery NGDVs. This conflicts with FFR USPS BEV acquisitions of 5,053 in FY2025, which probably includes commercial off-the-shelf EVs; unresolved.

### Inferences

**Binding.** Pre-existing ZEV acquisition shares were under 1% government-wide and 0–3% in every large agency (FY2019–21). The requirement was 100% of light-duty acquisitions by FY2027, with agency annual targets. That is a gap of roughly 50–100 percentage points everywhere, so the order bound for every agency. The FY2025 collapse after revocation (excluding USPS, 13.1% → 2.4%) is direct evidence that the requirement, not market drift, drove purchases.
- **Caveat:** FY2025 combines removal of the requirement with an active GSA pause on ZEV orders and chargers. It is not a pure "requirement lifted" counterfactual.

**Variation.** About 15–25 agencies have enough acquisitions per year to be informative, and about 50 report fuel.
- **Timing:**
  - On: EO in Dec 2021, binding from FY2022–23.
  - Off: Jan 2025, i.e. FY2025.
- **Dose:** the agency's FY2024 response varied from 1% (DOJ, where law-enforcement exemptions apply) to 42% (DOT).
- **Possible exogenous dose measures:**
  - an agency's light-duty, non-law-enforcement share of acquisitions;
  - its GSA-leased share (GSA Fleet sourced ZEVs centrally).

**Decidability.**
- **First stage** (ZEV acquisitions or stock): very decidable. The jumps are 10–40 pp against a flat pre-trend.
- **Electricity GGE:** decidable. It rose 12× government-wide, but the series is noisy (e.g. State 17,654 GGE in FY2022, then 9,115 in FY2023), probably because of estimation and metering.
- **Petroleum displacement:** not decidable at agency-year level. Rough arithmetic: about 14k BEVs at roughly 400–600 gal/yr displaces about 6–8M gal. That is about 2% of 321M gal, while individual agencies' gasoline swings ±10–60% year to year. The paper should claim delivered vehicles and electricity use, not tonnes.

**Fit with the paper.** This is a central-government purchase requirement on its own procurement, which matches the paper's concept. The US is not an "unusual country" in the editors' sense. The off-switch gives a within-unit reversal test, which the ferry case lacks.

### Gaps
- I did not verify whether EO 14057 covered USPS. USPS is an independent establishment, and its ZEV path is IRA-funded. It should be analysed separately or as a placebo for revocation, given that USPS continued buying.
- FY2022–23 FFR tables do not separate BEV from PHEV. OMB scorecards (light-duty only, FY2021–23, about 24 agencies) give LD-ZEV shares.
- I did not find agency-level Scope 1 fleet GHG time series for FY2024–25. Scorecards stop at FY2023, and the AEMDR/FEMP comprehensive tables were not checked.
- I did not find FAST microdata (vehicle-level). FAST is an access-controlled reporting tool.
- The FY2025 FFR may be revised.

---

## Q2. EU Clean Vehicles Directive 2019/1161: can a country × year zero-emission city-bus share be built and related to the binding gap?

### Takeaway
Partly. The legal targets and timing are clean:
- clean-bus targets of 24–45% in period 1 (2 Aug 2021–2025), with half to be zero-emission;
- EEA countries added from 1 April 2024.

Open country × year data exist, but only for all buses and coaches (M2+M3, Eurostat 2013–2025), not city buses. City-bus-only series (Dataforce, ACEA, Chatrou) are proprietary and appear only as ICCT and T&E charts and summaries.

Binding is plausible in late adopters but not in front-runners:
- Front-runners where the target was slack: NL, LU, FI, DK, SE.
- Late adopters where it plausibly bound: AT, CZ, HU, SK, HR, IE, ES, FR, DE.

Confounding is heavy: national subsidies, Recovery and Resilience Facility (RRF) funds, cost declines, HDV CO2 standards. There is one EU-wide start date. I found no Commission compilation of the member-state reports.

### Cited Findings

**Legal targets** [read]
- Annex Table 4 bus (M3) clean-vehicle targets for 2 Aug 2021–31 Dec 2025 (2026–2030 in brackets):
  - 45% (65%): LU, SE, DK, DE, NL, AT, BE, IT, IE, ES, CY, MT (and UK, in the original text)
  - 43% (61%): FR
  - 42% (60%): LT
  - 41%: FI (59%), CZ (60%)
  - 37% (53%): HU
  - 35%: PT (51%), LV (50%)
  - 34% (48%): SK, BG
  - 33% (47%): EL
  - 32% (46%): PL
  - 31% (43%): EE
  - 28% (40%): SI
  - 27% (38%): HR
  - 24% (33%): RO
- Footnote: half of the clean-bus target must be met with zero-emission buses. This is lowered to a quarter in period 1 if more than 80% of buses are double-deckers.
- Source: [legislation.gov.uk Annex](https://www.legislation.gov.uk/eudr/2019/1161/annex) (local copy `/home/user/zdata/cvd_law/lg_annex.html`)

**Monitoring** [read]
- The Commission says monitoring is mainly via TED: at contract award, buyers record how many vehicles are procured, how many are clean and how many are zero-emission.
- The CVD page lists no member-state reports or evaluation. It mentions a 2027 review.
- Source: [EC CVD page](https://transport.ec.europa.eu/transport-themes/clean-transport/clean-and-energy-efficient-vehicles/clean-vehicles-directive_en)
- The earlier team note records that member-state reports were due 18 Apr 2026 and the Commission report 18 Apr 2027. A five-yearly cycle under Decision 2024/1254 is unverified. Source: [team note](/home/user/Public-Procurement-Control-Surface/research_notes/Green%20procurement%20delivered%20outcomes/eu_natural_experiments.md)

**ICCT city-bus compliance analysis (Q1 2026 spotlight)** [read]
- Method: ICCT assumes "all urban bus registrations represent public procurement". City bus is defined as above 7.5 t and used exclusively in urban environments. Data were "supplied by Dataforce", covering EU-27 except Malta.
- Results for 2021–2025: 15 of 27 member states met the clean-vehicle target; 18 met the ZEV target.
- Country detail:
  - **NL:** more than 80% clean share, almost all ZEV, against 45%/22.5%.
  - **DK:** 84% clean and ZEV against 43%. (The 43% is as ICCT states it; the Annex says 45% for DK.)
  - **FI:** 97% clean / 94% ZEV against 43%/21.5%. (Again as ICCT states; the Annex says 41% for FI.)
  - **IT:** 50% clean / 29% ZEV against 45%/22.5%.
  - **FR:** 60% clean (biogas-heavy), ZEV 25% in 2025 against 21%.
  - **DE:** ZEV 26%, clean 27%. Met the ZEV target, missed the 45% clean target.
  - **AT:** 18% clean = ZEV, missing both targets. AT's ZEV share was 39% in 2025.
- Country × year values are shown only in charts (Figures 5.1–5.4). No data table is provided.
- Source: [ICCT Q1 2026](https://theicct.org/wp-content/uploads/2026/06/ID-626-%E2%80%93-EU-HDVs-Q1-2026_market-spotlight_final.pdf) (local copy `eu_cvd_buses/icct_q1_2026.pdf`)
- The same report's Table 3 gives ZE buses and coaches by member state, Q1 2025 vs Q1 2026. EU-27: 1,816 (20.2%) → 2,732 (24.2%). Same source.

**T&E figures (via Sustainable Bus)** [read]
- ZE share of new EU city buses was about 60% in 2025 (56% battery-electric, 4% fuel-cell), up from 12% electric in 2019. Since 2021, "about two in five" new city buses were ZE against an average target of 21.5%.
- 100% ZE in 2025: BG, DK, EE, LV, SI.
- CZ 26%, HU 10%.
- NL: 99.5% ZE since 2021 against a 22.5% target.
- Five member states may have missed their targets on registration data: CZ, HU, EE, SK, HR.
- The data source is T&E based on ACEA. The article gives no downloadable data.
- Source: [Sustainable Bus](https://www.sustainable-bus.com/news/electric-buses-city-2025-europe-transport-environment/)
- The original T&E page returned 403: [T&E](https://www.transportenvironment.org/articles/past-the-inflection-point-electric-now-clearly-dominates-the-city-bus-market)
- **Conflict:** Estonia is listed both as 100% ZE in 2025 and as possibly missing. This is probably 2025-only vs cumulative 2021–25.

**Other aggregates** [read]
- European e-bus registrations above 8 t: 7,855 (2024) → 11,607 (2025). Source: DVV Media "European Bus Data"; no country table in the article. [Sustainable Bus](https://www.sustainable-bus.com/news/electric-bus-market-europe-2025/)
- An earlier ICCT report used IHS data for member-state bus sales, also proprietary. Source: [ICCT 2022](https://theicct.org/wp-content/uploads/2022/09/zero-emission-buses-europe-sept22.pdf)

**Eurostat open data test** [data-inspected]
- Downloaded:
  - `road_eqr_busmot`: new registrations of buses and motor coaches by motor energy × country, 2013–2025;
  - `road_eqs_busmot`: stock.
- ZE (ELC + HYD_FCELL) share of all new buses and coaches, EU-27: 1.3% (2017), 4.0% (2019), 6.3% (2020), 9.5% (2021), 11.2% (2022), 14.7% (2023), 17.8% (2024), 24.3% (2025).
- Selected 2019 → 2025:
  - NL 40.7% → 71.9%
  - DE 3.0% → 24.5%
  - IT 1.6% → 24.1%
  - FR 4.0% → 11.4%
  - AT 1.9% → 22.6%
  - CZ 1.0% → 5.6%
  - HU 0.0% → 7.1%
  - NO 6.7% → 59.0%
  - CH 1.7% → 42.1%
- **Anomaly:** BG shows 0% ZE in 2022–2024 after 25.6% in 2021.
- Source: [Eurostat API road_eqr_busmot](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/road_eqr_busmot?format=TSV&compressed=false)

**Binding gap from Eurostat** [data-inspected; my computation]
- Gap = ZE target (half the clean-bus target) minus the 2019–20 ZE share of all bus and coach registrations.
- Positive for 25 of 27 member states, ranging from MT +22.5 pp and IT +21.2 pp to LU +1.6 pp and RO +1.2 pp.
- Negative for LV (−0.9 pp) and NL (−29.9 pp).
- Because coaches dilute the shares, this overstates binding. On ICCT/T&E city-bus data, NL, LU, FI, DK and SE were at or above their ZE targets before or just after 2021.
- Registrations 2021–25: DE 29,122; FR 32,653; IT 25,266; MT 579; HR 752.
- Saved at `/tmp/claude-0/s/850753382021/scratchpad/cvd_gap_eurostat.csv` (scratch).

**Timing variation** [snippet]
- EEA Joint Committee Decision 288/2022 incorporated 2019/1161 into the EEA Agreement. The EFTA page lists an EEA compliance date of 1 Apr 2024. So Norway, Iceland and Liechtenstein are late-treated units rather than clean controls (EFTA's page is internally inconsistent on whether the act is in force). Source: [EFTA EEA-Lex 32019L1161](https://www.efta.int/eea-lex/32019l1161)
- Bulgaria was taken to the CJEU for failing to transpose: Case C-480/23, judgment 20 Mar 2025 (outcome not read). Source: [BAILII](https://mansfield.bailii.org/eu/cases/EUECJ/2025/C48023.html)
- The UK left before the transposition deadline (2 Aug 2021). Switzerland is outside the EU and EEA.

### Inferences
- **Design.** A continuous difference-in-differences: change in the ZE bus share (country × year) on the binding gap × post-Aug-2021.
  - Treated: 27 member states, all from one date (Aug 2021).
  - Late-treated: NO, IS, LI from Apr 2024. Norway was already at 50–59% ZE, so it was slack.
  - Untreated comparators: UK, CH.
- **Main threats:**
  - one common treatment date, coinciding with the post-COVID RRF wave;
  - national e-bus subsidy programmes (e.g. Germany), which were partly created to meet the CVD and are therefore mediators as much as confounders;
  - battery cost declines;
  - HDV CO2 standards for urban buses from 2025 (90% ZE by 2030, per ICCT).
- **Decidability.** About 27 country units with very unequal precision. Per-country registrations range from about 120 to 7,000 per year. Rough expectation: a large gap-related slope may be detectable, but standard errors with about 30 clusters will be wide.
- **Measured outcome.** Registrations are delivered vehicles. They are not energy or emissions, and no country × year bus energy series was found.
- **Validation use.** It is more valuable as a check of the team's eForms CVD counts against registrations than as the headline second case.
- **Evidence it binds in some countries.** AT, DE and FR shares took off after 2021. ICCT calls this group the "late accelerators … following the enforcement of the CVD". The front-runners (NL, FI, DK) form a natural slack group, consistent with the paper's binding/slack dichotomy.

### Gaps
- City-bus-only country × year shares (Class I / urban) for 2017–2025 are not openly available. ICCT uses Dataforce, T&E uses ACEA, and Chatrou CME and DVV Media are paid reports. I did not locate a Chatrou CME 2025 report.
- I found no DG MOVE publication or compilation of the member-state Article 10 reports (due 18 Apr 2026). The EC CVD page lists none.
- Transposition dates per member state were not established, beyond Bulgaria being late and EEA from Apr 2024.
- EAFO M2/M3 shares already in hand have the same coach dilution as Eurostat.

---

## Q3. US state transit ZEB purchase mandates with NTD outcomes: is there a binding state with variation?

### Takeaway
The data are excellent: NTD gives agency × mode × year diesel gallons, battery kWh, and miles by fuel for 2022–2025 (open), plus vintage-level vehicle inventory.

But the main mandates either did not bind or were not complied with:
- **California ICT** was slack in aggregate. ZEBs deployed or on order were 1,671 against an ICT target of 140 for 2024 (and above the 2027 target of 1,347).
- **New Jersey** shows low compliance. NJ Transit's ZE share of bus miles was 0.26% in 2025 despite a 10%-of-purchases requirement from Dec 2024.

These are good "slack/unenforced" cells for the paper's atlas, not a binding case. California's 2026 step (50% for large agencies, 25% for small) may bind for laggard agencies, but outcomes will not be observable until the NTD 2026–27 releases.

### Cited Findings

**California ICT schedule** [read]
- Large agencies: 25% of new bus purchases from 1 Jan 2023, 50% from 2026, 100% from 2029. Small agencies: 25% from 2026, 100% from 2029.
- 2023 and 2024 requirements are discharged if statewide ZEBs reach 850 by end-2020 and 1,250 by end-2021.
- Cutaway, over-the-road, double-decker and articulated buses are excluded until 2026 or later.
- Existing ZEBs count toward compliance.
- Source: [13 CCR §2023.1 (LII)](https://www.law.cornell.edu/regulations/california/13-CCR-2023.1)

**CARB / NLR Phase II review (2026)** [read]
- Large agencies (21 of them) faced 25% for standard 40-ft buses in 2023–25.
- Exemptions are available case by case, including for financial hardship.
- Based on CARB's ICT reporting data (ICTRT) through 2024, California had 1,241 BEBs and 430 FCEBs in service or on order. That is about 13% of a fleet of more than 13,000 transit buses and "significantly higher than the ICT target of 140 ZEBs for 2024 and … above the 2027 target of 1,347 ZEBs".
- Using CALSTART's counts (a different scope), California had 2,285 ZEBs. Nationally the US had 7,028 full-size ZEBs in 2024.
- The report notes many ZEB purchases "were supported by FTA incentive and formula funding programs".
- Source: [CARB ICT Phase II report](https://ww2.arb.ca.gov/sites/default/files/2026-04/ict_comp_review_phase_2_report_2026.pdf) (local copy `us_state_zeb/carb_ict_comp_review_phase2_2026.pdf`)

**New Jersey** [snippet]
- P.L.2019, c.362, signed 17 Jan 2020, requires that 10% of NJ Transit's new bus purchases be ZE by 31 Dec 2024, 50% by 31 Dec 2026, and 100% by 2032. Sources: [AFDC](https://afdc.energy.gov/fuels/laws/ELEC?state=nj); [NJ Transit](https://www.njtransit.com/zero-emission-buses)
- A Sept 2025 NJ Transit board action authorised 260 forty-foot buses plus 26 ZEBs. [snippet via search summary]
- A 2021 NJ Transit roadmap cites a 100% ZE fleet by 2040 tied to the Energy Master Plan, with an 8-bus Camden pilot. [read: NJ Transit press release](https://www.njtransit.com/press-releases/nj-transit-unveils-roadmap-100-zero-emissions-bus-fleet)

**Other states** [snippet]
- **Connecticut:** a statute bars state procurement of diesel transit buses from 1 Jan 2024 and requires at least 30% of state-purchased or leased transit buses to be ZE by 2030 (AFDC search result; exact law ID not verified).
- **New York:** the 2029 "ZE-only purchases" date is an MTA commitment. Bill A9046/S7349 was not confirmed enacted.
- **Massachusetts and Illinois:** not found in my searches.

**NTD Fuel & Energy 2022–2025** [data-inspected]
- Dataset 8ehq-7his: 5,018 rows; bus modes MB+RB: 1,895 rows.
- 407–417 agencies have bus energy rows; 142 (2022) → 175 (2025) have positive ZE bus miles.
- California: 65–66 agencies, 34 → 43 with ZE.
- ZE (battery + hydrogen) share of bus vehicle-miles:

| State | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| US | 1.06% | 1.52% | 1.84% | 2.29% |
| CA | 2.82% | 3.63% | 4.24% | 5.17% |
| WA | 1.66% | — | — | 5.04% |
| OR | 1.54% | — | — | 4.24% |
| NY | 0.37% | — | — | 1.10% |
| MA | 0.59% | — | — | 1.53% |
| IL | 0.17% | — | — | 0.65% |
| NJ | 0.00% | — | — | 0.25% |
| PA | 0.07% | — | — | 0.16% |

- NJ Transit: ZE miles 0 → 41,020 → 118,798 → 272,550, out of about 98–107M bus miles. Diesel rose from 20.9M to 22.8M gal.
- Source: [data.transportation.gov 8ehq-7his](https://data.transportation.gov/d/8ehq-7his)

**NTD Revenue Vehicle Inventory 2025** (already in hand; data.transportation.gov dataset ifzt-j53d) [data-inspected]
- Fleet rows carry Manufacture Year, Fuel Type, Vehicle Type and count, so acquisitions can be reconstructed from vintages (survivors only).
- ZE share of full-size buses (Bus, Articulated, Double-deck) by model year:
  - US: 14.5% (MY2023), 18.6% (MY2024)
  - CA: 18.8% (2018), 21.6% (2020), 25.4% (2021), 31.4% (2022), 25.6% (2023), 32.2% (2024)
  - NY: 14.7% (2023), 10.6% (2024)
  - NJ: 8 ZE buses among about 270 MY2016–25 full-size buses
- MY2025 is incomplete.

**Access block** [data-inspected]
- Pre-2022 NTD Fuel & Energy (2014–2021) and earlier RVI files are on transit.dot.gov, which returned "Access Denied" from this session.

### Inferences
- California ICT is a documented **slack** case: pre-existing and federally funded deployment exceeded the regulatory requirement through 2027. This supports the paper's claim that rules deliver only where they bind.
- New Jersey is a **binding-on-paper, unenforced** case: the requirement exceeds practice, but compliance is near zero and has no visible delivered effect. It is useful as a counterpoint showing that binding requires enforcement.
- **Confounders:** FTA Low-No and formula grants (large, competitive, staggered by agency), and California's HVIP vouchers. These make agency-level causal attribution to state mandates hard.
- **Decidability today is low.** Only 4 years of open energy data (2022–25) and no binding treated state with compliance. A design around California's 2026 50% step (large agencies with low pre-2026 ZE purchase shares) is possible but needs the 2026–27 NTD releases (around Oct 2027–2028).

### Gaps
- I did not verify the statutory texts for NY, MA, IL or CT, nor NJ Transit's official compliance reporting under c.362.
- CARB ICTRT agency-level compliance data (annual reports by agency) are not public as far as I found.
- The 2014–2021 NTD energy files could not be downloaded here. Try from another network, or via NTD "Time Series" files if mirrored elsewhere.

---

## Q4. Large e-bus procurement programmes (Santiago, Bogotá, India, China): open contract-level outcomes with staggered starts?

### Takeaway
I found no open, machine-readable fleet-by-fuel or energy time series tied to tender or contract units for any of them. Each is essentially one city (or one national scheme) with a few tender rounds, and the programmes bundle requirements with subsidies or asset-leasing models. They are low priority for a causal second case.

### Cited Findings

**Santiago** [snippet]
- Tender technical requirements: buses must be Euro VI or electric. A DTPM brochure says all new buses in future concessionaires' fleets must be zero-emission. Sources: [ICCT ZEBRA Santiago requirements](https://theicct.org/wp-content/uploads/2021/06/ZEBRA-requisitos-tecnicos-ebus-stgo-nov2020.pdf); [DTPM brochure](https://camacoes.cl/wp-content/uploads/2023/04/202304-Red-Movilidad-Licitacion-de-Uso-de-Vias-Brochure-Abril-2024.pdf)
- Press reports of the e-bus award conflict (991 vs 1,267 e-buses).
- No DTPM open fleet dataset was found. The datos.gob.cl CKAN search for "flota buses electricos" returned 0 datasets. [data-inspected]

**Bogotá** [snippet]
- 1,485 e-buses are contracted. A later tender, TMSA-LP-09-2024, covers 269 e-buses. Sources: [bogota.gov.co](https://bogota.gov.co/mi-ciudad/movilidad/transmilenio/bogota-es-la-ciudad-con-la-mayor-flota-electrica); [bogota.gov.co tender](https://bogota.gov.co/mi-ciudad/movilidad/transmilenio/nuevos-buses-electricos-para-transmilenio-distrito-abrio-licitacion)
- The TransMilenio open-data ArcGIS Hub search for "flota" returned only a stations layer. [data-inspected]

**India (CESL / PM e-Bus Sewa) and China (Shenzhen)** — not researched in this pass; see Gaps.

### Inferences
- These are poorly suited to the editors' request. A single city with one or two tender rounds gives no comparison units. Procurement is bundled with concession or asset restructuring. Outcomes are published only as press counts.

### Gaps
- India's Vahan dashboard (state × month e-bus registrations) and the CESL/PM e-Bus Sewa tender lists were not tested. Vahan is interactive with no documented bulk API. These schemes are subsidy-plus-aggregated tenders, not binding mandates.
- Shenzhen/China: no open data sought.

---

## Q5. Ranking and recommended second case

### Takeaway
Ranking:
1. **US federal EO 14057** (first choice): binding everywhere, with an on/off reversal and agency × FY delivered vehicles and electricity.
2. **EU CVD buses**: a binding-gap dose-response on open Eurostat registrations, but coach-diluted, with one start date and heavy confounding. Best used as a slack/binding contrast and a validation of eForms CVD data.
3. **US state transit mandates**: excellent NTD outcome data, but California was slack and New Jersey unenforced. Best for the slack atlas.
4. **Latin America / India / China**: no usable open panel.

### Cited Findings
- US federal numbers: see Q1 (FFR Tables 5-1, 5-3, 5-4 [data-inspected]; [GAO-25-106972](https://files.gao.gov/reports/GAO-25-106972/index.html) [read]; [DOE FY2023 scorecard](https://sustainability.gov/pdfs/doe-scorecard-fy2023.pdf) [read]).
- CVD numbers: see Q2 ([ICCT Q1 2026](https://theicct.org/wp-content/uploads/2026/06/ID-626-%E2%80%93-EU-HDVs-Q1-2026_market-spotlight_final.pdf) [read]; [Eurostat road_eqr_busmot](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/road_eqr_busmot?format=TSV&compressed=false) [data-inspected]).
- State transit: see Q3 ([CARB ICT Phase II](https://ww2.arb.ca.gov/sites/default/files/2026-04/ict_comp_review_phase_2_report_2026.pdf) [read]; [NTD 8ehq-7his](https://data.transportation.gov/d/8ehq-7his) [data-inspected]).

### Inferences

**Recommended US federal design**
- **Unit:** agency × FY, FY2016–FY2025. About 50 agencies report fuel; restrict to the 15–25 with 300 or more acquisitions per year for precision.
- **Treatment on:** EO 14057 from FY2022 (with FY2023 as first full year of agency targets).
- **Treatment off:** FY2025 (EO 14148 plus the GSA ZEV pause).
- **Binding measure:** requirement (100% light-duty by FY2027; agency annual targets in OMB scorecards) minus the FY2019–21 ZEV acquisition share. The gap is about 97–100 pp everywhere. Intensity varies with the light-duty non-exempt share.
- **Outcomes:**
  - ZEV acquisitions (Table 5-4);
  - ZEV stock (Table 5-3);
  - electricity GGE and gasoline gallons (Table 5-1);
  - light-duty ZEV share of orders and Scope 1 covered-fleet MTCO2e (scorecards FY2021–23).
- **Placebo / comparison:** USPS (IRA-funded, continued after revocation). EPAct 1992 AFV acquisition requirements by agency (FEMP, FY2000–2025, already in hand) are a possible "met on paper" contrast. Agencies largely complied, and the E85 flex-fuel stock was 123,712 in 2025, but whether E85 vehicles actually used E85 was not checked here. The ff9 table (covered petroleum vs alternative fuel) can test that.
- **Expected answer:** a large, decidable effect on delivered vehicles and EV electricity use, and a reversal on revocation. Petroleum and GHG effects are too small relative to noise to be claimed; describe them as calibrated, not estimated.

**Framing for the editors**
- Norway ferries: a binding tender requirement led to electrified connections and lower CO2e.
- US federal fleet: a binding purchase requirement led to ZEV acquisitions jumping from under 1% to 13% and electricity use rising 12×. When the requirement was removed, acquisitions collapsed within one fiscal year (excluding USPS, 13.1% → 2.4%).
- California ICT is the slack counterpart: 1,671 ZEBs against a target of 140.
- CVD front-runners (NL, FI, DK) are slack, while late accelerators (AT, DE, FR) plausibly bound.

### Gaps
- I did not estimate anything, per instructions. The decidability statements are arithmetic on descriptive totals.
- I did not verify whether OMB scorecard FY2021 baselines and targets are available for all roughly 24 scorecard agencies. Only DOE was opened; the DHS FY2023 URL returns 200.
- Reconcile the team's quoted FY2023–25 ZEV share (10.6–13.5%) with my all-agency FY2023 figure (7.3%) before publication.
