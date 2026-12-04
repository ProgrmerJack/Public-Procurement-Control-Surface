# Non-European green public procurement: delivered-outcome data linkable to contracts, and natural experiments

Scope note: research done 2026-12-04 with web search and fetch, about 25 tool calls. Primary documents I read in full text: DGS 2023 BCCA Obstacles & Effectiveness Report; the Federal Buy Clean "Progress and Path Forward" factsheet; Minnesota's Dec 2025 Environmental Standards Procurement Task Force report; GAO-25-106972. Everything else comes from search snippets or official landing pages, and is marked as such where it matters. Bottom line: no non-EU programme I found publishes delivered environmental outcomes (GWP of delivered material, emissions of purchased product) at the level of an individual contract with a contract ID that joins to FPDS or a state award file. The closest candidates are supplier- or facility-level outcomes (facility EPDs in EC3) and agency-by-year outcomes (FAST fleet data, Korean institution green-purchase totals).

## 1. Buy Clean California Act (BCCA): published EPD/GWP data, linkability, evaluations

### Takeaway
DGS publishes GWP limits, a compliance guide and legislative reports. It does not publish a per-contract EPD submission file. Its own 2023 effectiveness report said there was not enough information to assess whether BCCA reduced GWP, with only 14 eligible projects in the first 8 months. The usable outcome is facility-level GWP from facility-specific EPDs, which are public via EC3, not contract-level delivered GWP.

### Cited Findings
- The DGS BCCA page lists GWP limit tables (Table 1 current, Table 2 earlier) for structural steel, concrete reinforcing steel, flat glass and mineral wool board insulation. It also links a 2022 Legislative Report, a 2023 Obstacles & Effectiveness Report and a GWP adjustment study. It has no list of EPDs submitted and no per-contract data. The page was last updated 27 Apr 2026, and the compliance report was updated 23 Apr 2026. — [DGS BCCA page](https://www.dgs.ca.gov/PD/Resources/Page-Content/Procurement-Division-Resources-List-Folder/Buy-Clean-California-Act)
- Timeline: Table 2 limits took effect 1 Jan 2022. Public works contracts awarded on or after 1 Jul 2022 must comply. Table 1 (tighter) limits took effect 1 Jan 2025. Rebar limits fell from 890 to 755 kg CO2e/t (unfabricated) and from 920 to 778 (fabricated). Light-density insulation fell from 3.33 to 2.68 and heavy-density from 8.16 to 6.82 kg CO2e/m² at RSI=1. DGS reviews limits every 3 years and can only lower them. The next update is 1 Jan 2028. SB 1207 (2024) broadened "mineral wool board insulation" to "Insulation". — [DGS BCCA page](https://www.dgs.ca.gov/PD/Resources/Page-Content/Procurement-Division-Resources-List-Folder/Buy-Clean-California-Act)
- Awarding authorities: Department of Transportation (Caltrans), Water Resources, Parks & Recreation, Corrections & Rehabilitation, Military Department, DGS, High-Speed Rail Authority, UC Regents, CSU Trustees, and agencies authorized under Management Memo 18-01. — [DGS BCCA page](https://www.dgs.ca.gov/PD/Resources/Page-Content/Procurement-Division-Resources-List-Folder/Buy-Clean-California-Act)
- Eligibility thresholds differ by authority. These are a candidate discontinuity:
  - Caltrans: project cost > $1M AND ≥175 working days, plus minimum quantities (structural steel ≥5,000 lb, rebar ≥20,000 lb, flat glass ≥2,000 sq ft, mineral wool ≥4,000 sq ft).
  - UC: ≥ $1M.
  - DWR: ≥175 working days.
  - CSU: > $10M.
  - DGS RESD: major capital outlay only.
  - Parks, Military, HSR and CDCR set no extra thresholds.
  — [DGS 2023 Obstacles & Effectiveness Report, Table 2](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2023/Buy-Clean-California-Act-Obstacles-and-Effectiveness-Report-FINAL.pdf)
- Between 1 Jul 2022 and 1 Mar 2023, 14 projects were subject to BCCA. Caltrans had 3 (estimated 13.8 t structural steel, 301.4 t rebar), Parks 5, UC 1, DWR 1 and CSU 4. There was no reported glass or mineral wool. DGS wrote: "The reader is cautioned against making any conclusions," and there is "not enough information available to assess the BCCA's effectiveness to reduce GWP." — [DGS 2023 report](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2023/Buy-Clean-California-Act-Obstacles-and-Effectiveness-Report-FINAL.pdf)
- Facility-specific EPDs available in EC3 at the time of the 2023 report (compliant facilities in brackets):
  - Hot-rolled sections: 5 EPDs, 3 manufacturers, 6 facilities (5/6 compliant).
  - HSS: 7 EPDs, 5 manufacturers, 22 facilities (14/22).
  - Plate: 3 EPDs, 5 facilities (5/5).
  - Rebar: 11 EPDs, 6 manufacturers, 25 facilities (24/25).
  - Flat glass: 1 EPD, 5 facilities (4/5).
  - Mineral wool: 1 EPD, 2 facilities (2/2).
  Initial limits were set from industry-wide EPDs because too few facility-specific EPDs existed. — [DGS 2023 report, Table 1](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2023/Buy-Clean-California-Act-Obstacles-and-Effectiveness-Report-FINAL.pdf)
- Compliance logic: EPD validity is checked first, then GWP against the limit. A product over the limit is rejected. Structural steel uses GWP-fossil where reported. Rebar sums A1–A3 if unfabricated and uses A1 if fabricated. — [DGS BCCA EPD compliance guide 2026 Rev C](https://www.dgs.ca.gov/-/media/Divisions/PD/Engineering/EPP/Buy-Clean-California-Act/BCCA-EPD-compliance-guide_2026Rev-C-final.pdf)
- Fabrication typically adds 10% or less of rebar GWP. — [DGS 2022 Legislative Report](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2022/BCCA-Legislative-Report_final.pdf?hash=C970382B9DC8530385F0F0FFCD1928D2B7533B99&la=en)
- The GWP adjustment study describes how the 2025 downward revision was decided from facility-specific EPD data. — [DGS GWP adjustment study](https://www.dgs.ca.gov/-/media/Divisions/PD/Engineering/EPP/Buy-Clean-California-Act/BCCA-GWP-adjustment-study-final.pdf)
- The Minnesota task force reports that an updated hot-rolled structural steel industry EPD from Oct 2025 shows embodied carbon more than 10% lower than the 2021 version, while DGS reference values still use 2021 data. This is a secondary source. — [MN Environmental Standards Procurement Task Force report, Dec 2025](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- I found no peer-reviewed causal evaluation of BCCA. A ProMarket commentary (F. Chiaradia, 4 Aug 2026) argues that the competition effects of Buy Clean (fixed EPD compliance costs, consolidation such as Heidelberg/Giant Cement ~$600M and CRH/Eco Material $2.1B) are "empirical questions" still unanswered. It contains no estimates. — [ProMarket 2026](https://www.promarket.org/2026/08/04/green-public-procurement-was-supposed-to-reduce-emissions-its-also-reducing-competition/)

### Inferences
- There is no public contract-to-EPD crosswalk. Contract-level delivered GWP would need a California Public Records Act request for EPD submittals by contract to Caltrans, UC, CSU, DWR or DGS. Given 14 projects in the first 8 months, the treated sample is small.
- The more feasible design is supplier- or facility-side. Track facility-specific GWP in EC3 for rebar and steel plants before and after 1 Jul 2022 and 1 Jan 2025, comparing plants serving California with others. Caltrans bid tabulations, which are public on Caltrans contract pages, could supply bidder counts for steel-heavy contracts above and below the $1M/175-day threshold. This is a regression discontinuity or diff-in-diff on competition, not on delivered GWP. I did not verify the format of Caltrans bid data in this session.
- BCCA covers state-funded California work, which is not in FPDS. It cannot be joined to the team's FPDS data except as a comparison policy.

### Gaps
- I could not confirm whether DGS or Caltrans keep a structured database of EPDs submitted per contract. The 2023 report shows only aggregate project counts. No post-2023 effectiveness report was found.
- I found no academic study (2019–2026) estimating BCCA effects on GWP, prices or bidder numbers.

## 2. US federal Buy Clean / IRA low-embodied-carbon (GSA LEC, FHWA LCTM, EPA EPD/Label)

### Takeaway
GSA required product-specific Type III EPDs at bid and tiered GWP limits for IRA-funded concrete, asphalt, steel and glass from 2023, and reported about $2 billion of LEC materials used by Feb 2025. GSA has published no project- or contract-level delivered-GWP data, and the programme webpages are archived after EO 14057 was revoked. FHWA LCTM funds were mostly rescinded in 2025. The publicly observable outcome is EPD supply (23,800+ new North American EPDs), which is a market-level outcome, not a contract-level one.

### Cited Findings
- GSA IRA LEC requirements: eligible concrete, asphalt, glass and steel must meet GSA LEC GWP limits and supply a product-specific Type III EPD at bid, plus plant location. An assembly qualifies if ≥80% by cost or weight is compliant material. — [GSA IRA LEC requirements](https://www.gsa.gov/real-estate/for-businesses-seeking-opportunities/ira-lec-material-requirements)
- Before IRA, GSA P100 (March 2022 onwards) required an EPD with each concrete mix design on all projects using ≥10 cubic yards of a mix, with GWP limits by mix and strength class, and a waiver route. — [GSA P100 2024](https://www.gsa.gov/system/files?file=P100+2024+Final+%281%29.pdf); [GSA LEC concrete standard Mar 2022](https://www.emccement.com/pdf/US_GSA_Low_embodied_carbon_concrete_3-29-22.pdf)
- More on the requirements and their status:
  - The LEC pilot began May 2023, and requirements were published Dec 2023.
  - Limits were tiered: Best 20th percentile, Best 40th percentile, and Better-than-Average, set from EPDs in EC3.
  - About $2 billion of LEC materials had been "utilized on projects" by Feb 2025.
  - P100 was replaced by the PBS Core Building Standards in 2025, and the GSA LEC programme was archived in 2025.
  — [MN Task Force report Dec 2025](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- The pilot started with 11 projects, with more than $300M of estimated LEC materials. May 2024 announcements give glass quantities: ~21 t LEC glass for the Richmond courthouse and >100 t for the Kansas City courthouse. GSA projected >40,000 tCO2e avoided if all IRA projects met top-20% limits; this is a projection. The Dec 2023 pilot report estimated 888 tCO2e avoided for one project. — [GSA May 2024 release](https://www.gsa.gov/about-us/newsroom/news-releases/bidenharris-administration-officials-tout-federal-05162024); [GSA LEC Pilot Report Dec 2023](https://origin-www.gsa.gov/system/files/GSA%20LEC%20Pilot%20Report%20-%20External%20Stakeholders%20-%20December%202023.pdf)
- Federal Buy Clean progress factsheet:
  - GSA had $2.15B for low-carbon materials across 150 projects in nearly 40 states.
  - DOT awarded $1.2B to 39 state DOTs in Nov 2024.
  - EPA awarded >$160M to 38 recipients in July 2024 for EPDs.
  - Suppliers published 23,800+ additional North American EPDs, and 153+ companies, including two major US steel companies, published their first EPDs.
  — [sustainability.gov Federal Buy Clean progress factsheet](https://www.sustainability.gov/pdfs/federal-buy-clean-initiative_progress-and-path-forward.pdf)
- A 2022 GSA RFI drew more than 130 responses. Over 60% said they had developed a product-specific EPD. — [GSA search snippet, FedCenter](https://www.fedcenter.gov/_kd/Items/actions.cfm?action=Show&item_id=39362&destination=ShowItem)
- FHWA LCTM (23 USC 179) reimbursed the incremental cost of low-carbon asphalt, concrete and steel, or paid a 2% incentive. Most funding was rescinded in 2025; "only about 5 states out of 39 that applied" received some or all funding. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf); rescission via the 2025 reconciliation act (H.R.1) — [Georgetown Climate Center summary via ENR](https://www.enr.com/ext/resources/2026/02/23/Understanding-Recent-Federal-Actions-_-Transportation-Funding--Programs---Georgetown-Climate-Center.pdf); Massachusetts lost $31.9M — [Mass.gov](https://www.mass.gov/news/president-trump-cancels-32-million-in-funding-for-transportation-construction-materials-for-massachusetts)
- EPA Label Program (implementation approach Aug 2024) and EPD grants (renamed C-MORE in early 2025): the MN report flags that these "may no longer be active." — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf); EPA grant cuts — [Inside Climate News](https://insideclimatenews.org/?p=92822)
- The ProMarket commentary notes that public procurement buys roughly half of US concrete and a quarter of steel. — [ProMarket 2026](https://www.promarket.org/2026/08/04/green-public-procurement-was-supposed-to-reduce-emissions-its-also-reducing-competition/); [Federal Buy Clean factsheet](https://www.sustainability.gov/pdfs/federal-buy-clean-initiative_progress-and-path-forward.pdf)

### Inferences
- These GSA PBS contracts are in FPDS. A feasible FPDS-only design: GSA PBS construction awards (PSC Y1/Z2 families, NAICS 236/237) before and after the May 2023 LEC pilot or the Mar 2022 P100 concrete rule, against other agencies' construction (USACE, VA) as controls, with number of offers as the outcome. This identifies competition effects, but there is no delivered-GWP outcome.
- I have not verified whether USAspending tags IRA-funded GSA obligations with a dedicated Disaster Emergency Fund Code. If such a tag exists, it would identify the treated contracts cleanly; check the USAspending DEFC list.
- Delivered GWP for GSA projects exists only in contractor submittals. Getting it would need a FOIA request to GSA's embodied carbon office. The programme's archival and the EO revocation make the response uncertain and slow, so it is not feasible on a weeks timescale.
- A plausible proxy outcome: facility-level GWP and new-EPD counts in EC3 for plants near GSA LEC projects, compared with distant plants. This is a market-response design, not contract-delivered GWP.

### Gaps
- I found no published list of GSA LEC contracts with the GWP actually delivered, no final LEC results report, and no peer-reviewed evaluation.
- The status of GSA LEC requirements in solicitations after 2025 is unclear. One source says GSA still has LEC performance requirements; the MN report says the programme was archived.

## 3. Other US state Buy Clean laws (CO, NY, NJ, OR, WA, MN, MD)

### Takeaway
State programmes are mostly young (effective 2022–2026). Several require EPD submission at the project level and plan state databases, often built on EC3, but none I found publishes a contract-linked delivered-GWP dataset yet. New York's EO 22 annual agency reporting (from Aug 2024) and Washington's Buy Clean Buy Fair database are the most promising for future contract-level data.

### Cited Findings
- 13 states are in the State Buy Clean Partnership: CA, CO, HI, IL, ME, MD, MA, MI, NJ, NY, OR, WA and MN. — [MN Task Force report Dec 2025](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- Colorado (Buy Clean Colorado Act, 2022) requires EPDs and GWP limits, set by the Office of State Architect for vertical projects and CDOT for horizontal ones. Materials: asphalt, concrete, glass, post-tensioned/prestressed concrete steel, rebar, structural steel and wood structural elements. Eligibility: buildings ≥$500k project cost; infrastructure ≥$3M material costs. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- New York EO 22 (Sept 2022) requires agencies to collect material quantities and EPDs, using EC3 or another database. Contracts must require data collection from 1 Oct 2023, and agencies must report annually from 31 Aug 2024. Thresholds:
  - Buildings: >$1M with concrete >50 yd³, or other material quantity thresholds.
  - Transportation: concrete >200 yd³ per mix, asphalt >8,000 short tons, rebar >20,000 lb.
  — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf); [NY OGS EO22 guidance](https://ogs.ny.gov/system/files/documents/2025/12/eo22-embodied-carbon-guidance_v1-2023.pdf)
- New York Buy Clean Concrete (State Finance Law 135-d, effective June 2022) applies to state building contracts >$1M with >50 yd³ of concrete and NYSDOT contracts >$3M with >200 yd³. Limits were set initially at 150% of the NRMCA Eastern average. From 2027 they will be revised downward using NY-specific data. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf); [NYS Buy Clean Concrete Guidelines, July 2025](https://ogs.ny.gov/system/files/documents/2025/07/nys-buy-clean-concrete-guidelines_updated-july-2025_0.pdf)
- New Jersey (A2234, adopted 2022, implemented 2024) gives tax credits for low-carbon concrete and for EPD costs. DEP sets GWP baselines. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- Maryland (SB 424, 2023): bidders submit cement/concrete EPDs to DGS by 31 Dec 2024, GWP limits are due by 1 Jan 2026, and prioritization applies from 1 Jul 2026. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- Washington Buy Clean Buy Fair: a 2021 pilot built a reporting database with UW and the Carbon Leadership Forum, described as the first database collecting environmental and labor data for a Buy Clean-type programme. The 2024 law has Commerce maintain a public database and require data covering ≥90% of covered product cost on large projects. EPDs must be supply-chain-specific where available. — [WA House bill report 1282](https://lawfilesext.leg.wa.gov/Biennium/2023-24/Htm/Bill%20Reports/House/1282-S.E2%20HBR%20FBR%2024.htm); [UW CLF progress report](https://www.commerce.wa.gov/wp-content/uploads/2022/01/UW-Carbon-Leadership-Forum-SEEP-BCBF-Progress-Report-final.pdf)
- Minnesota's Dec 2025 report plans EPD submission through an online form feeding a state database, which is still under development. In the interim, EPDs would be collected by email. EC3 is the preferred external database. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- Oregon DOT has an EPD/GHG-inventory programme for pavement materials. I saw this only as a search hit and did not read it. — [ODOT EPD infosheet](https://www.oregon.gov/odot/climate/Documents/EPDs_InfoSheet-ODOTghginventory.pdf)

### Inferences
- New York's EO 22 annual reports, if obtainable from OGS or agencies, are the only state source I found that by design pairs contract-level material quantities with EPD GWP. They cover data from 1 Oct 2023 and are worth a records request. They are not FPDS-linkable.
- Staggered state adoption (CA 2022, CO 2022–24, NY 2022–25, MD 2024–26) supports a state-level staggered diff-in-diff on EC3 facility GWP or on state DOT bidder counts. State DOT bid tabulations would be needed, and they are outside the team's data.

### Gaps
- I could not confirm whether Colorado OSA/CDOT or Washington Commerce publish the submitted EPD data. I found no evaluation results for any state programme.

## 4. US federal fleet: FAST data on AFV/ZEV acquisitions; linkability to FPDS

### Takeaway
FAST gives agency × fiscal-year counts of acquisitions, inventory, fuel use and costs, with AFV/ZEV breakdowns. DOE FEMP publishes downloadable tables. These are agency-year outcomes, not contract-level. Most federal vehicles are bought or leased through GSA, so FPDS shows only part of the flow. Linking works at agency-year level, not contract by contract.

### Cited Findings
- DOE FEMP's "Federal fleet performance data" page publishes Excel tables from FAST: AFV acquisitions, petroleum reduction, alternative fuel use, AFVs by fuel type, and domestic fleet AFVs by agency and year. Archived versions cover FY2000–FY2015. — [DOE FEMP fleet performance data](https://www.energy.gov/eere/femp/federal-fleet-performance-data); [archived page](https://webarchive.library.unt.edu/web/20201220234003/https://www.energy.gov/eere/femp/federal-fleet-performance-data)
- AFDC hosts a federal AFV requirements, acquisitions and credits chart from FY2000. — [AFDC federal fleets data](https://www.afdc.energy.gov/data/categories/federal-fleets)
- Agencies enter previous-FY inventory, acquisition, cost, mileage and fuel data into FAST each year from about 1 Oct to 15 Dec. — [DOE FEMP reporting summary](https://www.energy.gov/node/4441098)
- DOE FEMP has guidance on capturing and reporting ZEV and EVSE data. — [DOE FEMP ZEV reporting](https://www.energy.gov/femp/capturing-and-reporting-zero-emission-vehicle-and-electric-vehicle-supply-equipment-data)
- GAO-25-106972 (17 Dec 2024):
  - Data: GSA fleet data, GSA FY2023/24 Federal Fleet Reports and monthly GSA ordering data. FAST is "the government-wide source for agency fleet data."
  - Orders: in FY2023 agencies targeted ~9,500 light-duty ZEV orders through GSA but ordered ~5,500.
  - Costs: an average ZEV 4X2 SUV purchase was $41,008 vs $38,828 for gas. Average monthly lease was $291 (ZEV sedan) vs $269 (gas).
  - Leasing: about 49% of affected passenger vehicles are GSA-leased.
  - Automakers cancelled some ZEV orders in FY2021–22.
  — [GAO-25-106972](https://files.gao.gov/reports/GAO-25-106972/index.html)
- EO 14057 (Dec 2021) set 100% light-duty ZEV acquisitions by FY2027 and all acquisitions by 2035. — [GAO-25-106972](https://files.gao.gov/reports/GAO-25-106972/index.html). It was revoked in 2025. — [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- EPA publishes its own annual AFV acquisition reports, e.g. FY2023. — [EPA FY23 AFV report](https://www.epa.gov/system/files/documents/2024-02/fy23-afv-report.pdf)

### Inferences
- This is the most usable non-EU delivered-outcome series for a weeks-scale study: share of ZEV/AFV acquisitions by agency × FY, from FAST or FEMP. The design would be agency-year panel regressions on FPDS-derived procurement characteristics (vehicle PSC 23xx obligations, offers, share of sustainability clauses), or event studies around EO 13834 (2018), EO 14057 (Dec 2021) and its 2025 revocation.
- Caveat: GSA-leased vehicles (about half) and GSA AutoChoice purchases are bought centrally under GSA vehicle contracts. Agency competition measured in FPDS therefore doesn't map cleanly to vehicle outcomes. GSA's own purchase contracts with OEMs appear in FPDS (PSC 2310), but per-order fuel-type detail would need GSA data.
- Federal fleet ZEV mandates are a natural experiment for an "outcome responds to procurement policy" test. Competition is weakly linked, because vehicles are bought off GSA schedules or contracts.

### Gaps
- I did not find the current live FAST public download for FY2016–FY2025 with ZEV-specific columns. FEMP links showed mostly archived versions. I did not verify whether FAST data after 2025 are still published.

## 5. US federal sustainable acquisition (FAR 23, EPEAT/ENERGY STAR) reporting with product-level outcomes

### Takeaway
Federal sustainable acquisition reporting relies on FPDS clause and "sustainability" fields and on agency self-reports to OMB and CEQ. EPA's own evaluation found no comprehensive source of federal green-purchase data. There is no product-level delivered-outcome dataset, such as EPEAT units or energy use per contract.

### Cited Findings
- A 2017 OMB report measured sustainable acquisition from FPDS (percentage of procurement dollars containing sustainability clauses) and agency sustainability plans. It reported clause use up more than 50% since FY13. — [OMB 2017 RCRA report](https://trumpwhitehouse.archives.gov/sites/whitehouse.gov/files/omb/procurement/reports/2017_rcra_report.pdf)
- Agencies reported EPEAT-registered purchases in Strategic Sustainability Performance Plans and OMB scorecards. — [EPA EPEAT federal guidance](https://www.epa.gov/sites/default/files/documents/epeat.pdf); [FedCenter sustainable acquisition reporting](https://www.fedcenter.gov/members/workgroups/sustainableacquisition/reporting/)
- An EPA EPP programme evaluation found no comprehensive federal green-purchasing data source and estimated EPEAT penetration among federal buyers at 33%. This is old, about 2012–2015. — [EPA EPP evaluation](https://19january2021snapshot.epa.gov/sites/static/files/2015-09/documents/eval-epp-program.pdf)

### Inferences
- The team's FPDS sustainability clause codes are themselves the "treatment" measure. No independent product-level outcome joins to them. EPEAT's registry has product-level environmental attributes but no purchase records. This line is not feasible on a weeks timescale for delivered outcomes.

### Gaps
- I did not verify current (2024–2026) OMB/CEQ scorecard methods or whether agency-level EPEAT purchase shares are published.

## 6. South Korea mandatory green purchasing (2005 Act; KONEPS; eco-label/GR)

### Takeaway
Korea has the richest transaction-level flagging outside the EU. Green products, meaning Korea Eco-label or GR mark products, are coded in KONEPS and PPS systems. Institutions file annual plans and purchase records, and PPS posts monthly green-supply statistics. Public access to institution- or transaction-level data needs Korean-language navigation of the Public Green Purchasing Integrated Information Network and the KONEPS open-data portal. I found no English peer-reviewed causal study of competition or SME effects.

### Cited Findings
- Institutions must submit annual GPP implementation plans with self-set targets and keep performance records. Indicators include volume, value and share of green purchases. Green products are mainly Korean Ecolabel or Good Recycled (GR) Mark certified. Minimum Green Standards (MGS) restrict some categories. — [Open Contracting Partnership, Sept 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/)
- Green purchase share of goods (unit 100 million KRW, per a KIP table):
  - 2020: 47,013 of 277,465 (16.9%)
  - 2021: 18.7%
  - 2022: 17.5%
  - 2023: 60,176 of 336,938 (17.9%)
  - 2024 Jan–Apr: 16.6%
  The share was under 1% of goods in 2010, above 16% by 2014, and stable since. — [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/)
- A separate MPG review says green purchase value grows each year but not faster than total procurement, so the share is about 2%. The difference is likely a product-scope or denominator difference, and the two figures conflict. — [forourclimate.org MPG review](https://content.forourclimate.org/files/research/f9lkFUe.pdf); contrasts with [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/)
- Estimated benefits for 2017: ~665,000 tCO2e reduced, US$35.4M pollution costs saved and 4,415 jobs. — [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/). UNEP estimated a 3.71 Mt CO2 reduction using LCA data for 19 eco-labelled product groups. — [UNEP comparative report (China, Japan, Korea, Thailand)](https://www.greenpolicyplatform.org/sites/default/files/downloads/resource/UNEP_green_public_procurement_ecolabelling_China_Japan_Korea_Thailand_report.pdf). These are modelled, not measured, benefits based on actual purchase quantities.
- KIP found low use of life-cycle-cost evaluation, applied to only 10 product categories. — [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/); KIP study at kip.re.kr/publication/view/base?ridx=67 (cited by OCP; not read)
- MGS product counts: 17 (2010), 50 (2011), 100 (2013), 120 (2017), 109 (2019). This is a staggered category-level mandate rollout. — [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/)
- PPS posts monthly "public procurement green product supply performance statistics" (공공조달 녹색제품 공급실적 통계). Listings run through Oct 2026. The site links to the Public Green Purchasing Integrated Information Network. — [PPS green goods board](https://www.pps.go.kr/green/bbs/list.do?key=01145)
- OCP mentions a KONEPS open data platform (data.g2b.go.kr:1443) and an OCP project on monitoring SPP implementation and CO2 in Korea. — [OCP 2024](https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/)
- KEITI's evaluation work estimated environmental benefits against institutional purchase data. — [Korea GPP evaluation 2018, UNPSA submission](https://publicadministration.un.org/unpsa/Portals/0/UNPSA_Submitted_Docs/2019/373639f9-df3c-4a81-95ea-0f6239a596dc/2020%20UNPSA_Korea%20Green%20Public%20Procurement_Key%20achievements_27112019_065832_f229f66e-2e76-41e6-b6a7-08cecdaa2286.pdf?ver=1441-03-30-065832-440); [One Planet Network decade review](https://www.oneplanetnetwork.org/sites/default/files/green_public_procurement_in_the_republic_of_korea-_a_decade_of_progress_and_lessons_learned.pdf)

### Inferences
- Staggered MGS category additions (2010–2019) and the 2005 Act give a category × year design. The outcome would be green-certified share of PPS purchases by product category. The competition measure would be bidders or suppliers per KONEPS tender. This is promising but depends on KONEPS open-data access, Korean-language field mapping and possibly an API key from data.go.kr. Feasible in weeks only with a Korean-reading team member.
- The "delivered outcome" is certification share, an eco-label flag, not measured emissions, which matches the EU green-label outcome limitation.

### Gaps
- I could not confirm that institution-level green purchase records (per agency, per year) are publicly downloadable, rather than only aggregate statistics. I found no English peer-reviewed study on Korean GPP and competition or SME participation. Korean-language KCI journals were not searched in depth.

## 7. Japan Green Purchasing Act (2001) and China government green procurement lists

### Takeaway
Japan publishes aggregate national-government procurement achievement by item and runs a municipal survey that has been used in cross-sectional studies. These are not contract-linkable. China has the strongest quasi-experimental literature outside Europe: the 2006 environmental-labelling list and the 2004 energy-saving list used as shocks in firm-level DiD with industrial-enterprise data. The outcomes are firm emissions and energy efficiency, not contract-level delivered outcomes. The data are Chinese industrial-enterprise and listed-firm panels.

### Cited Findings
- Japan: the MOE municipal survey covers all prefectures and municipalities with ~96% response. — [Waseda RIEEM discussion paper](https://prj-rieem.w.waseda.jp/dp/dp2005.pdf). A Statista chart attributed to MOE shows the local-government green purchasing implementation rate at almost 66% in 2018, down from 90% in 2013. The definition was not verified. — [Statista](https://statista.com/statistics/1203707/japan-green-purchasing-implementation-rate-local-government)
- A Sustainability (MDPI, 2020) paper analyses municipal green purchasing rates by category. Air conditioners have low rates; paper and stationery are high. It tests whether a GPP policy or plan helps implementation. — [MDPI Sustainability 12(21):8979](https://www.mdpi.com/2071-1050/12/21/8979)
- An ASU SPRI survey of 1,800 directors in 860 municipalities found 53% reported green purchasing policies, and 34% called them unsuccessful. Success rose from 51% to 63% when vendors helped. — [ASU SPRI Japan](https://sustainability-innovation.asu.edu/spri/japan); [SPRI Japan GPP report](https://sustainability-innovation.asu.edu/spri/wp-content/uploads/sites/45/2019/08/SPRI-Japan-GPP-Report.pdf)
- China list history: the joint MOF/SEPA environmental-labelling procurement list of 24 Oct 2006 covered 859 products in 14 categories and was implemented at all levels from 2008. The energy-saving list started in 2004. From 2019 product lists were discontinued in favour of category lists and certification. — [Mongabay 2006](https://news.mongabay.com/2006/12/china-launches-green-buying-policy/); [UNEP China eco-label/GPP doc](https://wedocs.unep.org/bitstream/handle/20.500.11822/37010/CELPGPP.pdf)
- Zhang & Jiang, "Can green public procurement change energy efficiency? Evidence from a quasi-natural experiment in China," Energy Economics (2022): uses the 2006 environmental-labelling list as an exogenous shock on Chinese industrial enterprise data, 2001–2010. I did not read the paper, so its results are unverified. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0140988322003875); [SSRN 4092283](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4092283)
- "Green public procurement and firms' pollution emissions: Does demand-side environmental policy matter?" Economic Analysis and Policy (2024): a 2006-list DiD on 2001–2010 industrial firms. The snippet reports reduced pollutant emissions. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0313592624003230)
- "Navigating the green transition: assessing the impact of Chinese GPP on corporate pollution emissions," IJCCSM: sample 2001–2014; the snippet says GPP "significantly reduced firms' pollution emissions." — [doi:10.1108/IJCCSM-09-2024-0161](https://doi.org/10.1108/IJCCSM-09-2024-0161)
- Further studies:
  - Government green procurement and ESG, A-share firms 2009–2022, with positive effects per the snippet — [J. Cleaner Production 2024](https://www.sciencedirect.com/science/article/abs/pii/S0959652624033948)
  - Government procurement and green technology innovation — [ScienceDirect 2025](https://www.sciencedirect.com/science/article/abs/pii/S014971892500059X)
  - Heterogeneous GPP effects on green innovation — [ResearchGate](https://www.researchgate.net/publication/379463276_The_heterogeneous_impact_of_green_public_procurement_on_corporate_green_innovation)
- IISD modelled GPP benefits in China with a modelling approach, not quasi-experimental. — [IISD discussion paper](https://www.iisd.org/publications/report/green-public-procurement-china-quantifying-benefits-discussion-paper)

### Inferences
- The China list literature is the main non-EU precedent for "procurement rule → measured firm environmental outcome." It identifies effects on listed or certified suppliers, not on contracts or competition. Chinese contract-level award data (ccgp.gov.cn notices) exist but are not structured. Replicating this in weeks is infeasible without existing access to the Chinese industrial enterprise database (ASIF).
- Japan's data are aggregate or survey-based. They are not suitable for contract-level linkage.

### Gaps
- I did not read the full texts, so I could not verify effect sizes, treatment definitions or robustness of the Chinese papers. Snippets suggest uniformly positive findings, which raises publication-bias concerns. I found no prior work on Chinese GPP lists and bidder competition. I did not locate Japan MOE's national-government achievement table URL.

## 8. Latin America (Chile ChileCompra, Brazil)

### Takeaway
Chile's ChileCompra publishes open transaction data (OCDS-style datos abiertos) with evaluation criteria text, and sustainability-criteria use rose sharply in 2011–2014. I found no dataset of delivered environmental outcomes and no causal study linking sustainable criteria to competition or outcomes. One 2021 thesis hand-coded 1,694 tenders.

### Cited Findings
- A DIPRES institutional evaluation found the share of purchases with sustainability criteria rose from under 10% (2011) to over 40% (2014). — [DIPRES ChileCompra evaluation](https://www.dipres.gob.cl/597/articles-139786_r_ejecutivo_institucional.pdf)
- A Universidad de Chile thesis (González Soto, 2021) coded 1,694 public tenders' award documents for sustainable criteria and their effectiveness. Results varied by product category. — [Repositorio UChile](https://repositorio.uchile.cl/handle/2250/184341)
- The Ministry of Environment issued a guide to applying sustainable criteria (Oct 2025/2026 release). It covers criteria by category and supplier criteria such as eco-labels and clean production agreements. — [MMA CCPS guide](https://ccps.mma.gob.cl/wp-content/uploads/2026/05/GUIA-V.FINAL_-1.pdf)
- Ongoing FEN-UChile work (M. Olivares) uses DiD on ChileCompra and SII data to study the Compra Ágil reform's effects on prices and competition. It is not about green criteria. — [La Tercera/FEN](https://fen.uchile.cl/wp-content/uploads/2025/06/La-Tercera-pag-8-Marcelo-Olivares_compressed.pdf)
- A UK-funded report covers sustainable public procurement actors and limits in Chile and Brazil. — [GOV.UK report](https://assets.publishing.service.gov.uk/media/57a08a9240f0b64974000678/60956-Reporte-Compras-publicas-en-Chile.pdf)

### Inferences
- Chile is feasible for a competition-side analysis: number of bidders vs presence or weight of sustainability criteria, from ChileCompra open data. This replicates the team's EU design. It has no delivered environmental outcome, apart from possibly framework-agreement (Convenio Marco) product attributes such as vehicle type or energy class, which would need checking.

### Gaps
- I did not search Brazil's data (Compras.gov.br / PNCP sustainable-criteria flags) in depth. I found no Latin American dataset with measured delivered environmental outcomes linked to contracts.

## 9. Feasibility for a weeks-scale study: what is actually usable

### Takeaway
No non-EU source offers contract-level delivered environmental outcomes joinable to FPDS. The realistic weeks-scale options are listed below in rank order.
- (a) Federal fleet: FAST/FEMP agency × FY ZEV/AFV acquisition shares linked to FPDS at the agency-year level. Natural experiments: EO 14057 (Dec 2021) and its 2025 revocation.
- (b) GSA construction: competition-only diff-in-diff in FPDS around the GSA P100 low-carbon concrete rule (Mar 2022) and the IRA LEC pilot (May 2023), with other agencies' construction as controls. The outcome is offers; there is no delivered GWP.
- (c) Facility-level GWP in EC3 as a market-level outcome around BCCA dates (Jul 2022, Jan 2025) and state adoptions.
Contract-level delivered GWP (BCCA, NY EO 22, GSA LEC) would need public records or FOIA requests and is not feasible in weeks.

### Cited Findings
- FAST/FEMP agency-year fleet data — [DOE FEMP](https://www.energy.gov/eere/femp/federal-fleet-performance-data); GAO uses GSA ordering data and FAST — [GAO-25-106972](https://files.gao.gov/reports/GAO-25-106972/index.html)
- GSA LEC/P100 dates and scope — [GSA IRA LEC](https://www.gsa.gov/real-estate/for-businesses-seeking-opportunities/ira-lec-material-requirements); [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- EC3 holds the facility-specific EPDs that DGS and GSA use for limits — [DGS 2023 report](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2023/Buy-Clean-California-Act-Obstacles-and-Effectiveness-Report-FINAL.pdf); [MN Task Force report](https://mn.gov/admin/assets/2025%20Environmental%20Standards%20Procurement%20Task%20Force%20Report_tcm36-714938.pdf)
- DGS itself could not assess BCCA effectiveness for lack of data — [DGS 2023 report](https://www.dgs.ca.gov/-/media/Divisions/DGS/LegReports/Accessible-Reports/2023/Buy-Clean-California-Act-Obstacles-and-Effectiveness-Report-FINAL.pdf)

### Inferences
- EC3 linkage: EPDs carry manufacturer and plant names and locations, which could be fuzzy-matched to FPDS vendor or UEI names for direct federal steel or glass suppliers. Most construction materials, though, are bought by prime contractors, not the government. FPDS records the prime, not the material supplier. This breaks contract-level linkage for construction materials in principle, not just in practice.
- For "an outcome that responds to procurement policy or competition," fleet ZEV share is the only US federal outcome measured independently of the contract record, and it exists as a consistent annual panel. It is aggregate (agency-year) and partly determined by GSA central contracting.
- EC3 access: Building Transparency's EC3 is free with registration and has an API. I know this from background knowledge and did not re-verify it this session, so terms of use for bulk extraction should be checked.

### Gaps
- I did not verify current EC3 API terms, USAspending DEFC tagging of IRA funds, or whether FAST data for FY2016–FY2025 with ZEV columns are publicly downloadable now.
