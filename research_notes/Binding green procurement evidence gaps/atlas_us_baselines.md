# US ex-ante compliance baselines for green public procurement requirements (slack atlas, US block)

Coding rule applied throughout: slack = share of buyers/facilities/products/market already meeting the requirement in the 1–2 years BEFORE it applied (ex-ante only). Class: slack ≥2/3; binding ≤1/3; intermediate otherwise; "binding on a label" when compliance is met by an attribute that does not fix the environmental outcome.
Source tags: [read] = I opened/downloaded the primary document and checked the passage; [snippet] = seen only in a search-result snippet or secondary summary (403/404/503 or not opened).
Local files: raw documents in /home/user/zdata/slack/us/raw/; NTD extract and calculations in /home/user/zdata/slack/us/ntd/ (script: /home/user/zdata/slack/us/scripts/ntd_zeb.py); one-row-per-cell table in /home/user/zdata/slack/us/us_atlas_cells.csv.
Not repeated (already coded by the parent): Buy Clean California 2022, California ICT, EPAct 1992 AFV, federal ENERGY STAR, EO 14057 ZEV.

## Q0. Which new US cells have a usable ex-ante number? (summary)

### Takeaway
This block adds 17 US cells, which fall into three types. 8 rest on a measured share: EPEAT, WaterSense, NJ Transit, MD MTA, CT, MBTA, IL CTA/Pace and the CA state-fleet escalator. 3 rest on an agency-documented percentile of a known pre-policy EPD sample (CDOT concrete, asphalt and rebar, at the 90th percentile of 278/118/25 EPDs). 6 follow from the rule itself, with no measurement: FEMP top-25%, CO-OSA, NY, MN concrete, MN rebar and GSA IRA. Buy Clean limits divide cleanly by the rule used to set them. CDOT's 90th-percentile limit is slack (~90%). New York's 150%-of-regional-average limit is slack, inferred at close to 100%. The industry-average rules (Colorado OSA, Minnesota, Maryland) put compliance at about 50% by construction: intermediate. GSA's Top-20% tier was binding at 20% by construction. Transit ZEB purchase mandates were binding almost everywhere: 0% ZEB in the ex-ante vintages at MD MTA, MBTA and CTA/Pace. NJ Transit is intermediate (6.3% vs a 10% floor). Connecticut is the exception (50% vs 30%). EPEAT (21% vs 95%) and WaterSense (8.8% market share) were binding ex ante. California's state-fleet ZEV escalator was slack at entry (21–25% vs 15%).

### Cited Findings
Summary table (details and sources in the sections below):

| Cell | Requirement (effective) | Unit | Ex-ante share (num/den, window) | Basis | Class |
|---|---|---|---|---|---|
| CO – CDOT concrete | A1–A3 GWP ≤ 360.0/365.1/346.2 kg/m³ (Class B/D/P), projects advertised ≥1 Jul 2025 | EPDs | ≈90% by construction (90th pct of 278 CO EPDs published 2 Oct 2021–18 Nov 2024) | market (EPDs of CDOT materials) | slack |
| CO – CDOT asphalt | ≤ 90.4/83.4/89.0/77.0 kg/t, Jul 2025 | EPDs | ≈90% by construction (118 EPDs) | market | slack |
| CO – CDOT rebar | ≤ 915.9 kg/t, Jul 2025 | EPDs | ≈90% by construction (25 EPDs) | market | slack |
| CO – OSA buildings | GWP ≤ "industry average" (statute), solicitations ≥1 Jan 2024; 2026 = 2025 limits | products | ≈50% by construction (indicative; see caveats) | market | intermediate |
| NY – OGS concrete | ≤150% of NRMCA Eastern avg, mandatory 1 Jan 2025 | mixes | ≈100% (inference) | market benchmark | slack |
| MN – concrete (buildings) | ≤ NRMCA North Central avg, lettings ≥15 Jul 2026 (recommended) | mixes | ≈50% by construction | market | intermediate |
| MN – rebar | ≤0.755 t/t (=CRSI 2022 industry-wide avg) | products | ≈50% by construction (no distribution found) | market | intermediate |
| Federal – GSA IRA LEC | Top-20% / Top-40% / better-than-avg, Dec 2023 | EPDs (EC3) | 20% / 40% / ~50% by construction | EPD universe | binding (Top-20%), intermediate under fallback |
| Federal – EPEAT | 95% of electronics EPEAT (EO 13423, Jan 2007) | units bought | 21% (FY2006, 64 FEC partner reports) | public buyers (self-selected) | binding |
| Federal – WaterSense | water-efficient (EO 13514, 2009); WaterSense named (EO 13693, 2015) | toilet shipments | 8.8% (2008) | market-wide | binding |
| Federal – FEMP-designated | ENERGY STAR or FEMP (top 25%) | models | ≤25% for FEMP leg by statute | market | binding by construction (FEMP leg) |
| NJ Transit ZEB | ≥10% of bus purchases ZEB by Dec 2024 | buses (by model year) | 8/126 = 6.3% (MY2022–23) | public buyer | intermediate (63% of requirement) |
| MD MTA ZEB-only | no non-ZEB contracts from FY2023 | buses | 0/139 = 0% (MY2020–21) | public buyer | binding |
| CT (CGS 4a-67d) | no diesel transit buses from 1 Jan 2024; ≥30% ZEB by 2030 | buses | 20/40 = 50% (MY2020–21) | public buyer | intermediate (no-diesel); above 30% ZEB target |
| MBTA ZEB-only | 100% ZEB purchases from 2030 | buses | 0/205 = 0% (MY2022–23); 0/60 (MY2020–21) | public buyer | binding |
| IL CTA+Pace ZEB-only | no new non-ZEB bus contracts from 1 Jul 2026 | buses | 0/330 = 0% (MY2024–25) | public buyer | binding |
| CA state fleet ZEV escalator | 15% LD ZEV FY2017/18, +5 pts/yr to 50% FY2024/25 | LD acquisitions | 21.17% (FY15/16), 24.86% (FY16/17) | public buyer | slack vs entry step; intermediate vs 50% endpoint |

### Inferences
- On the embodied-carbon side, the design choice (90th percentile / 150% of average / average / top-20%) maps almost mechanically onto slack / slack / intermediate / binding. The ex-ante number is set by statute or agency rule more than measured. For the atlas these are best flagged "by construction", separate from the measured cells.
- Transit ZEB mandates are the clearest US binding cells with public-buyer microdata. NTD revenue-vehicle inventories allow a fully reproducible count.

### Gaps
- No measured ex-ante share was found for BioPreferred, the federal 95% sustainable-acquisition goal, Oregon, New Jersey's concrete credit, Washington Buy Clean Buy Fair, Maryland Buy Clean, Washington/New York state fleets, or the NY school-bus mandate (details below).

## Q1. Buy Clean / embodied-carbon limits (CO, NY, MN, OR, NJ, WA, MD, federal GSA IRA): what share of pre-policy EPDs sat below the limit?

### Takeaway
CDOT is the only US agency found that publishes the exact rule tying its limit to the pre-policy EPD distribution: the 90th percentile of EPDs published Oct 2021–Nov 2024. That makes roughly 90% of pre-policy EPDs compliant by construction (slack). NY (150% of regional average) is slack by a wide margin. OSA, Minnesota and Maryland key limits to the "industry average" (≈50%, intermediate). GSA's IRA Top-20% tier is binding by construction. NJ, WA and OR set no binding GWP limit with an ex-ante distribution.

### Cited Findings
**Colorado – CDOT (C.R.S. 24-92-118; limits published 1 Jan 2025; apply to projects advertised on or after 1 Jul 2025)**
- CDOT's white paper quotes the BCCO Act's requirement that CDOT "strive to achieve a continuous reduction of greenhouse gas emissions over time". It also cites the Act's stipulation "that CDOT shall not adjust the policy for any eligible material to be less stringent". CDOT "decided to set the limit value thresholds at the 90th percentile of A1-A3 GWP data from collected asphalt, concrete, and steel EPDs … utilized EPD data for CDOT materials published between October 2, 2021, and November 18, 2024. The 90th percentile limit means that 90% of the collected EPDs for material subcategories will fall below the threshold and 10% will be above"; "eliminating the worst performing 10% of products … would be an appropriate initial baseline" — [CDOT White Paper, 2 May 2025, pp. 1–2 [read]](https://www.codot.gov/business/designsupport/materials-and-geotechnical/assets/epd-documents/cdot-benchmarking-white-paper-5-2-2025-_accessible.pdf)
- Concrete: 278 Colorado EPDs from EC3/NRMCA (Class B 107, Class D 114, Class P 57; Table 11). Limits (Table 13): Class B 360.0, Class D 365.1, Class P 346.2 kgCO2e/m³. At least 9 "high early" EPDs were excluded as anomalous, so the share of the raw pre-policy EPD set below the limit is ≤90% — [CDOT White Paper, pp. 9–11 [read]](https://www.codot.gov/business/designsupport/materials-and-geotechnical/assets/epd-documents/cdot-benchmarking-white-paper-5-2-2025-_accessible.pdf)
- Asphalt: 118 Emerald Eco-Label EPDs (Neat ST 7, Neat SX 52, Modified SX 33, Neat S 26; Table 6). Limits (Table 8): 90.4 / 83.4 / 89.0 / 77.0 kgCO2e/t. PPA-modified EPDs and EPDs without hydrated lime were excluded. Rebar: 25 EPDs from mills on CDOT's Qualified Manufacturers List, limit 915.9 kgCO2e/t (Table 14) — [CDOT White Paper, pp. 7–8, 11–12 [read]](https://www.codot.gov/business/designsupport/materials-and-geotechnical/assets/epd-documents/cdot-benchmarking-white-paper-5-2-2025-_accessible.pdf)
- Enforcement: limits are ISO 21678 "limit values", described as "the highest acceptable GWP level allowed for a supplied material". "Materials subject to this statute shall not be installed on the project until the contractor obtains an EPD". The limits are in Table 106-6 of the SSP Revision of Section 106 — [CDOT Buy Clean Colorado Act Policy, rev. 3 Jun 2025 [read]](https://www.codot.gov/business/designsupport/materials-and-geotechnical/assets/epd-documents/buy-clean-colorado-act-policy_accessible_6-3-25_pdf.pdf)

**Colorado – Office of the State Architect (C.R.S. 24-92-117; buildings; solicitations ≥1 Jan 2024)**
- Statute: OSA "shall base the maximum acceptable global warming potential on the industry average … by consulting nationally or internationally recognized databases of environmental product declarations". It must review "By January 1, 2026, and every four years thereafter" and "shall not adjust the number upward". Waivers apply if a compliant product "is not reasonably priced or is not available on a reasonable basis"; agencies report waivers to OSA. No penalty provisions — [C.R.S. 24-92-117 [read]](https://colorado.public.law/statutes/crs_24-92-117)
- OSA 4,000 psi concrete limit = 301 kgCO2e/m³, based on "NRMCA Rocky Mountain Region benchmark values (v3.2) for value at the high end of Colorado's strength range". Limits are reviewable annually — [MN Environmental Standards Procurement Task Force Report, 1 Dec 2025, Table 2A.4, p. 38 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- OSA states that its 2026 limits equal its 2025 limits and adds CMU, steel deck and joists as new subcategories — [OSA Max GWP Limits page [snippet; 403 on fetch]](https://osa.colorado.gov/energy-environment/buy-clean-colorado-act/max-gwp-limits)

**New York – OGS Buy Clean Concrete (State Finance Law §136-d; Phase 2 mandatory 1 Jan 2025)**
- "These limits reflect 150% of the Eastern Region average GWP figures" (NRMCA v3.2, July 2022). Limits per yd³ (per m³) by strength: 0–2500 psi 275 (360); 2501–3000 302 (395); 3001–4000 360 (471); 4001–5000 434 (568); 5001–6000 458 (599); 6001–8000 541 (707). Scope: State agency contracts ≥$1m with ≥50 yd³ of concrete; NYSDOT contracts >$3m with a concrete pay item ≥200 yd³ — [OGS NYS Buy Clean Concrete Guidelines page [read]](https://ogs.ny.gov/nys-buy-clean-concrete-guidelines-0)
- Enforcement: contractors certify at milestone or completion, with an EPD plus a GWP statement against the limit. Agencies keep the right to suspend or terminate if certifications are found false. Exemptions cover high-strength, quick-cure and emergency work. Agency-head waivers are allowed "if … a concrete mix cannot be found that meets the requirements". Limits are to be lowered from 1 Jan 2027 "or within 6 months … pending availability of sufficient data" — [NYS Buy Clean Concrete Guidelines (updated July 2025), §§V–VII [read]](https://ogs.ny.gov/system/files/documents/2025/07/nys-buy-clean-concrete-guidelines_updated-july-2025_0.pdf)
- NRMCA v3.2 regional benchmark sample, Eastern region: A1 standard deviation 10.72% of the mean (N=65 plants). North Central: 10.60% (N=28). Rocky Mountains: 18.09% (N=22) — [NRMCA Statistical Addendum v3.2, 2 Oct 2024, Table 7, p. 28 [read]](https://www.nrmca.org/wp-content/uploads/NRMCA_Statistical_Addendum.pdf)

**Minnesota – Buy Clean (Minn. Stat. 16B.312; Admin + MnDOT)**
- Statute: concrete for buildings limits due by 15 Jan 2026; rebar, structural steel, asphalt and concrete pavement by 15 Jan 2028. The commissioner "may adjust any of the values downward … if … the industry average has declined" — [MN Task Force Report, App. A, p. 92 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- Recommended building-concrete limits = NRMCA North Central v3.2 averages: ≤2500 psi 241; 3000 264; 4000 312; 5000 372; 6000 394; 8000 460 kg/m³. High-early-strength mixes get +30%. Pavement mixes are exempt pending data. Rebar: 0.755 t/t at mill gate (0.854 fabricated), from CRSI's 2022 industry-wide EPD. Proposed for lettings on or after 15 Jul 2026 — [MN Task Force Report, pp. 9, 41–42, 61–62 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- EPD supply ex ante: Minnesota product-specific ready-mix EPDs in EC3 numbered 203 in Oct 2021 and 1,618 in Sep 2025 — [MN Task Force Report, Table 2A.1, p. 34 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- NRMCA A1 4000 psi benchmarks show the average close to the median in two regions. Eastern: average 279.43 vs 50th percentile 278.46. North Central: 274.74 vs 273.84 (kgCO2e/m³). The 2024 addendum's table layout is ambiguous for some regions; e.g., for Rocky Mountains the average (275.00) appears to sit between the 20th (249.18) and 40th (285.91) percentiles — [NRMCA Statistical Addendum, Table 2, p. 21 [read]](https://www.nrmca.org/wp-content/uploads/NRMCA_Statistical_Addendum.pdf)

**Maryland – Buy Clean Maryland Act (Ch. 201/202 of 2023)**
- DGS "SHALL … BASE THE MAXIMUM ACCEPTABLE GLOBAL WARMING POTENTIAL ON THE INDUSTRY AVERAGE OF GLOBAL WARMING POTENTIAL EMISSIONS FOR THAT MATERIAL", determined "BY CONSULTING NATIONALLY OR INTERNATIONALLY RECOGNIZED DATABASES OF ENVIRONMENTAL PRODUCT DECLARATIONS" — [Ch. 201 (SB 424) 2023 [read]](https://mgaleg.maryland.gov/2023RS/Chapters_noln/CH_201_sb0424t.pdf)
- EPDs for cement/concrete were due to DGS by 31 Dec 2024 and limits by 1 Jan 2026. From 1 Jul 2026, solicitations must "prioritize proposals with the lowest carbon footprint" (a preference, not a hard cap). An EPD Assistance Fund exists — [MN Task Force Report, Table 1.2, p. 28 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)

**Federal – GSA IRA §60503 low-embodied-carbon materials**
- EPA's interim determination (22 Dec 2022) reads "substantially lower" as "best performing 20 percent". If no such material is available in the project's location, the bar drops to the best 40 percent, then to "better than the industry average". GSA develops its own 20th/40th-percentile and average estimates. EO 14057 was rescinded by EO 14148 (90 FR 8237, 2025). As of February 2025 all IRA disbursements were on hold and the program was "under review" — [GAO-25-107349, Apr 2025, fn. 19–22 and Table 1 note [read]](https://files.gao.gov/reports/GAO-25-107349/index.html)
- GSA limits for 4,000 psi concrete: Average 352, Top-40% 326, Top-20% 284 kg/m³. They are "based on EPDs uploaded to EC3 per product type, including product EPDs and industry EPDs weighted at 20x", effective 12 Dec 2023 after a pilot from 16 May 2023. An IRA-funded assembly qualifies if ≥80% of its cost or weight meets the limits — [MN Task Force Report, Table 2A.4 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf); 80% rule — [GSA IRA LEC page [snippet; 404 on fetch]](https://www.gsa.gov/real-estate/for-businesses-seeking-opportunities/ira-lec-material-requirements)
- GAO: GSA itself rated "Not being able to source compliant low embodied carbon materials in accordance with the Environmental Protection Agency's guidance" a High-priority acquisition risk. LEC funds were 36% obligated and 5% expended as of 31 Jan 2025 — [GAO-25-107349, Tables 2 and 7 [read]](https://files.gao.gov/reports/GAO-25-107349/index.html)

**New Jersey – Low Embodied Carbon Concrete Leadership Act (P.L. 2021/2023 per sources; A2234/S287)**
- The instrument is a tax credit, not a procurement cap. The credit is up to 8% of contract value for producers supplying ≥50 yd³ to state-funded projects below a DEP-set baseline, capped at $10m/yr in aggregate. Separate EPD-cost credits are capped at $3,000 per plant — [MN Task Force Report, Table 1.2, p. 29 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- As of March 2026, "Currently, no New Jersey-specific baseline for carbon emissions from concrete exists". The SAB recommends ACI 323-24 with "a 15% reduction from regional benchmarks". Its tentative NJDOT benchmark (33 mixes in 5 classes) computed 236–437 kgCO2e/m³; most supplier EPD values were higher than the SAB's calculated values — [NJDEP Science Advisory Board, Low Embodied Carbon Concrete, March 2026, §§4.3–4.4 [read]](https://dspace.njstatelib.org/server/api/core/bitstreams/be176f92-4ebd-48ca-9a67-f2a8339d99ed/content)

**Washington – Buy Clean Buy Fair (ESHB 1282, 2024; RCW 39.35H)**
- The law requires reporting of the environmental impacts of concrete, rebar/PT, structural steel and engineered wood for state buildings: >100,000 GSF from 2025, >50,000 GSF from 2027. It sets no GWP limit — [MN Task Force Report, Table 1.2, p. 30 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)
- The 2021 pilot reported EC3 product-specific EPD counts by state, not shares. Washington ranked third nationally (after CA and NJ) in Oct 2021; concrete had 55,381 product-specific EPDs nationally — [UW Carbon Leadership Forum, BCBF Progress Report, Dec 2021, §1.4 [read]](https://www.commerce.wa.gov/wp-content/uploads/2022/01/UW-Carbon-Leadership-Forum-SEEP-BCBF-Progress-Report-final.pdf)

**Oregon – HB 4139 (2022)**
- The act directs ODOT to form a technical advisory committee, perform LCAs, run an EPD grant program and report annually. "Program requirements still under development" as of March 2025; no GWP limit found — [MN Task Force Report, Table 1.2, p. 30 [read]](https://www.lrl.mn.gov/docs/2025/mandated/251810.pdf)

### Inferences
- CDOT (all three materials): ex-ante share ≈90% → **slack**. This is by construction, measured on the pre-limit EPD universe (EPDs were mandatory from 1 Jul 2022 but limits applied only from Jul 2025). Market-wide, EPD basis, not public-buyer basis. The exclusions (high-early concrete, PPA/no-lime asphalt) mean the raw-universe share is somewhat below 90%.
- New York: under a normal approximation with the NRMCA Eastern A1 SD of 10.7%, a limit at 150% of the mean is ~4.7 SD above the mean, implying ≈100% of benchmark plants comply → **slack (inferred)**. Even if mix-level total-GWP dispersion were twice as large (SD ~21%), the limit would sit ~2.4 SD above the mean (≈99%). This is a simple calculation on published summary statistics, not a measured share of NY EPDs. Waivers further loosen the requirement.
- Colorado OSA, Minnesota and Maryland ("industry average"): ≈50% compliant by construction → **intermediate**. This assumes the average ≈ median, as in the NRMCA Eastern and North Central A1 data. Two OSA features push toward slack: it uses the top-of-bin strength value, so every 3,000 psi mix is judged against the 4,000 psi average, and statewide averages are applied to Colorado plants. The ambiguous Rocky Mountain row in the NRMCA table pushes the other way. Treat ±20 pp as the uncertainty.
- GSA IRA: the Top-20% tier is **binding** by construction (20% of the weighted EC3 EPD universe). The availability fallback converts it to 40% or ~50% (intermediate) wherever top-tier product is "not available in the project's location". So the as-applied stringency is endogenous to local supply. Code as "binding (Top-20%) with availability valve" and note the rescission/hold in 2025.
- New Jersey (credit), Washington (disclosure only) and Oregon (no limit) produce no slack number. Washington's requirement is a disclosure attribute (having an EPD) that does not fix GWP. That fits the atlas's "binding on a label" logic if EPD availability was low, but no share of covered products with EPDs was found.

### Gaps
- No primary source found that reports the measured share of existing New York (Eastern-region) EPDs below the 150% limits. Building Transparency EC3 data require an account/API key; I did not access them.
- Maryland DGS's actual 2026 limit table was not found; the MN "2026 MNBuyCleanGWPLimits" PDF (mn.gov) returned 404. The Minnesota limits above are Task Force recommendations, not confirmed final values.
- OSA's limit table and training slides returned HTTP 403, so the OSA limit values beyond 4,000 psi concrete were not verified.
- No regional EPD distribution was found for CRSI rebar (MN) to check the ~50% assumption.
- The "rescinded 2025" status of GSA's limits is supported only by GAO's statement that the program was under review and disbursements were on hold (Feb 2025), plus EO 14057's revocation. I did not verify a statutory rescission of §60503 funds.

## Q2. Federal EPEAT requirement (EO 13423, FAR 23.7): ex-ante share EPEAT-registered

### Takeaway
In FY2006, before EO 13423 (signed 24 Jan 2007) and the FAR rule (26 Dec 2007), only 21% of computers bought by Federal Electronics Challenge partners were EPEAT-registered, against a 95% requirement → **binding**. Compliance jumped to 80% in FY2007 and 88% in FY2008.

### Cited Findings
- "2006 FEC Partner Reporting Results: 21% of computers purchased were EPEAT Bronze-registered or higher (EPEAT products were available starting in July 2006)". In the same year, "49% of Partners specified EPEAT preference in contract language". The basis is "64 FEC Partner reports received for FY2006"; the 2008 FEC goal was "95% of computers purchased are EPEAT® Bronze-registered" — [FEC 2006 Accomplishments Summary, p. 2 [read]](https://19january2021snapshot.epa.gov/sites/static/files/documents/accomplishments06.pdf)
- FY2007: "80% of computer desktops, laptops and monitors purchased or leased were EPEAT Bronze, Silver or Gold-registered" (FEC partners) — [FEC 2007 Accomplishments Summary, p. 2 [read]](https://19january2021snapshot.epa.gov/sites/static/files/documents/accomplishments07.pdf)
- EPEAT's director testified that EPEAT launched in 2006 with 60 products from three manufacturers [snippet from EPA archive] and had over 1,200 US-registered products by 2009. FY2008 FEC partners: 88%. In the 2008 OMB scorecard, 13 of 22 agencies met ≥95%, and the rest averaged 65–75% — [Omelchuck testimony to House Oversight, 27 Oct 2009 [read]](https://oversight.house.gov/wp-content/uploads/2012/01/20091027Omelchuck.pdf)
- FAR interim rule: agencies must meet "at least 95 percent of their annual acquisition requirement for electronic products with … EPEAT-registered" products (desktops, notebooks, monitors). The IRFA states: "As of January 2006, four of the thirteen vendors who have registered products on the EPEAT Product Registry are small businesses". Exceptions apply where no EPEAT standard exists — [72 FR 73215, 26 Dec 2007 [read]](https://www.govinfo.gov/content/pkg/FR-2007-12-26/pdf/E7-24937.pdf); final rule without change — [74 FR 2740, 15 Jan 2009 [read]](https://www.govinfo.gov/content/pkg/FR-2009-01-15/pdf/E9-549.pdf)

### Inferences
- Atlas cell: unit = units purchased; ex-ante share 21% (FY2006); requirement 95% → 22% of requirement → **binding**. Basis: public buyers, but a self-selected subset (FEC partners, likely greener than the federal average). EPEAT products existed only for the final quarter of FY2006, which biases the FY2006 share downward relative to an annualised rate.
- The fast rise (21% → 80% → 88%) shows the label was quickly supplied by major OEMs. Bronze needs only the 23 required criteria, so this cell may also be read as a label requirement that bound briefly, until the label was supplied.

### Gaps
- No government-wide (non-FEC) FY2006 EPEAT purchase share exists; OMB scorecard tracking started after the EO. No US market-wide EPEAT share for 2006 was found.

## Q3. USDA BioPreferred federal purchasing (FSRIA 2002 §9002; FAR 23.4)

### Takeaway
No ex-ante number exists. The requirement is a purchase preference "to the maximum extent practicable" for designated items, with no quantitative target until EO 13514's 95%-of-contract-actions goal (2009). Contractor reporting of biobased purchases began only in the 2010s.

### Cited Findings
- FAR 52.223-2 requires service and construction contractors to report biobased purchases annually through SAM, by 31 Oct for the prior fiscal year. In FY2021, 2,119 federal contracts reported biobased use, with $76.12m in purchases — [BioPreferred "Then and Now" infographic [snippet]](https://www.biopreferred.gov/BPResources/infographics/BioPreferred_ThenAndNow_Infographic.pdf); [USDA Biobased Markets Program rule, 89 FR (9 Dec 2024) [snippet]](https://www.federalregister.gov/documents/2024/12/09/2024-28431/biobased-markets-program)
- EO 13693 (2015) required agencies, until they reach "at least 95 percent compliance with the BioPreferred and biobased purchasing requirement", to "establish an annual target for the number of contracts to be awarded with BioPreferred and biobased criteria". Targets were to consider "the dollar value of designated BioPreferred and biobased products reported in previous years" — [EO 13693, 80 FR 15871, §3(iv) [read]](https://www.govinfo.gov/content/pkg/FR-2015-03-25/pdf/2015-07016.pdf)

### Inferences
- Record as "no ex-ante number": there is no designated-category market-share baseline at designation (2006+), and no pre-requirement federal purchase baseline. Before 2015, compliance was defined at the contract-clause level, which makes it a "binding on a label/clause" type requirement.

### Gaps
- No USDA designation rule found that reports the biobased market share in a category at designation; searches returned only counts of contracts and dollars from the 2020s.

## Q4. FEMP-designated products, EPA WaterSense and SNAP federal requirements

### Takeaway
FEMP designation is binding by statutory construction: FEMP-designated means the top 25% efficiency of comparable products. The statute, however, accepts "ENERGY STAR or FEMP", and ENERGY STAR is already coded at 23.5% median penetration. WaterSense toilets held 8.8% of US shipments in 2008, the year before EO 13514's water-efficiency procurement goal (binding, market-wide basis). SNAP adds nothing beyond the market-wide SNAP regulation (slack by construction; no number).

### Cited Findings
- 42 U.S.C. 8259b(a)(4) defines a "FEMP designated product" as one designated under FEMP "as being among the highest 25 percent of equivalent products for energy efficiency". Agencies "shall … procure" an ENERGY STAR or FEMP-designated product, unless a written finding shows it is not life-cycle cost-effective or none is "reasonably available that meets the functional requirements". GSA and DLA must stock only qualifying products — [42 U.S.C. 8259b [read]](https://www.law.cornell.edu/uscode/text/42/8259b)
- "In 2008, WaterSense labeled toilets garnered a significant 8.8 percent market share of all toilets shipped in the United States, up from 2 percent the year before". Faucets and faucet accessories earned 11.7% and 24.6% "as reported by WaterSense partners" — [EPA WaterSense 2008 Accomplishments [read]](https://19january2017snapshot.epa.gov/www3/watersense/docs/ws_accomplishments08_508.pdf)
- EO 13514 (5 Oct 2009) §2(h): "advance sustainable acquisition to ensure that 95 percent of new contract actions … are energy efficient (Energy Star or … FEMP designated), water-efficient, biobased, environmentally preferable (e.g., … EPEAT certified), non-ozone depleting, contain recycled content, or are non-toxic or less-toxic alternatives" — [EO 13514, 74 FR 52117 [read]](https://www.govinfo.gov/content/pkg/FR-2009-10-08/pdf/E9-24518.pdf)
- EO 13693 (19 Mar 2015) §3(i)(ii) names "(A) Significant New Alternative Policy (SNAP) chemicals or other alternatives to ozone-depleting substances and high global warming potential hydrofluorocarbons, where feasible, as identified by SNAP; (B) WaterSense certified products and services (water efficient products); (C) Safer Choice …; (D) SmartWay" — [EO 13693, 80 FR 15871 [read]](https://www.govinfo.gov/content/pkg/FR-2015-03-25/pdf/2015-07016.pdf)

### Inferences
- FEMP leg: ≤25% of models by definition → **binding by construction** (model-count basis). The disjunction with ENERGY STAR means the effective requirement is the union of the two sets. For FEMP-only categories (where no ENERGY STAR spec exists, e.g., some water heaters and lighting), the cell is binding by design.
- WaterSense (toilets): ex-ante 8.8% (2008) for the 2009 water-efficiency goal → **binding** on a market-wide basis. Caveat: EO 13514 says "water-efficient", not "WaterSense"; WaterSense was named explicitly only in 2015. A WaterSense share for 2013–14 (ex ante to EO 13693) was not found.
- SNAP: purchase of "SNAP-acceptable" alternatives mirrors a market-wide rule. Every lawfully sold product already complies → **slack by construction**. The "where feasible … high-GWP HFC" phrasing has no measurable threshold.

### Gaps
- No federal purchase-share data were found for FEMP-designated water heaters or lighting before EPAct 2005, and no WaterSense market share for 2013–2014.

## Q5. State transit ZEB purchase mandates: ex-ante ZEB share of affected agencies (NTD)

### Takeaway
Using the 2025 NTD Revenue Vehicle Inventory, I counted ZEBs by model year for fixed-route buses (MB/RB/CB/TB modes). Ex-ante ZEB shares were 0% at Maryland MTA, MBTA and CTA/Pace. NJ Transit was at 6.3% against a 10% floor. Connecticut's state-operated CTtransit was the outlier at 50%.

### Cited Findings
- Method: data from [NTD 2025 Annual Data – Revenue Vehicle Inventory, data.transportation.gov dataset ifzt-j53d [read; downloaded]](https://data.transportation.gov/api/views/ifzt-j53d/rows.csv?accessType=DOWNLOAD). Vehicle types: Bus, Articulated, Over-the-road, Double-decker, Trolleybus. Modes: MB, RB, CB, TB. ZEB = fuel type Electric Battery, Hydrogen or Electric Propulsion Power. Counts use Total Fleet Vehicles by Manufacture Year. Computations are in /home/user/zdata/slack/us/ntd/zeb_by_vintage_2025rvi.csv and zeb_exante_cells.csv.
- **New Jersey (P.L.2019, c.362, signed 17 Jan 2020)**: NJ Transit must buy ≥10% ZEBs by 2024, 50% by 2026 and 100% by 2032. A 2022 NJT release keys these to purchases "on or after December 2024" — [NJ Transit Zero Emission Buses page [snippet]](https://www.njtransit.com/zero-emission-buses); [Climate Policy Dashboard [read]](https://www.climatepolicydashboard.org/policies/transportation/electric-buses). NTD: MY2022–23 = 8 ZEB / 126 buses = 6.3% (the 8 are New Flyer BEBs, MY2022). MY2018–19 (pre-enactment) = 0/243.
- **Maryland (Ch. 693 of 2021; Ch. 463 of 2022)**: "beginning in fiscal year 2023, the Administration may not enter into a contract to purchase buses for the Administration's State transit bus fleet that are not zero–emission buses". Alternative-fuel buses are allowed if "no available zero–emission bus meets the performance requirements" — [Ch. 463 (SB 61) 2022 [read]](https://mgaleg.maryland.gov/2022rs/Chapters_noln/CH_463_sb0061t.pdf). The 2024 BRFA (SB 362) delayed the start to FY2027 and allows hybrids if sufficient ZEBs are not commercially available. MTA "must purchase approximately 70 buses per year" — [SB 362 (2024) Fiscal and Policy Note, pp. 73–74 [read]](https://mgaleg.maryland.gov/2024RS/fnotes/bil_0002/sb0362.pdf). NTD: MY2020–21 = 0/139 ZEB (all diesel/hybrid-diesel). MY2022–24 also 0 (206 buses, ~69/yr, consistent with the fiscal note).
- **Connecticut (CGS 4a-67d, enacted 10 May 2022)**: the state may not procure, purchase or lease diesel transit buses from 1 Jan 2024; ≥30% of transit buses bought or leased must be ZEB "by January 1, 2030" — [AFDC law 12951 [read]](https://afdc.energy.gov/laws/12951). NTD (CTDOT and its CTtransit divisions): MY2020–21 = 20 ZEB / 40 = 50%. The ZEBs are 2021 New Flyer BEBs at New Haven and Stamford. There were no MY2022–23 buses. MY2024–25 = 36/56 = 64%; however, 20 MY2025 buses at Hartford are "Hybrid Diesel", delivered after the 2024 diesel ban.
- **Massachusetts (Ch. 179 Acts 2022, H.5060)**: "100% of MBTA transit bus purchases zero-emission by 2030; 100% of MBTA transit bus fleet zero-emission by 2040" — [Climate Policy Dashboard [read]](https://www.climatepolicydashboard.org/policies/transportation/electric-buses). NTD: MY2020–21 = 0/60; MY2022–23 = 0/205 (all hybrid diesel). The only MBTA BEBs in the inventory are 5 MY2019 articulated buses (RB mode).
- **Illinois (70 ILCS 3615/2.10a, P.A. 103-0281, 2023)**: "On or after July 1, 2026, a Service Board may not enter into a new contract to purchase a bus that is not a zero-emission bus". Compliance is excused where ZEBs or funding are unavailable or infrastructure is lacking; the section was amended by P.A. 104-457 effective 1 Jun 2026 — [ILGA 70 ILCS 3615/2.10a [snippet; 503 on fetch]](https://ilga.gov/legislation/ilcs/documents/007036150K2.10a.htm). NTD: MY2024–25: CTA 0 ZEB / 330; Pace has no MY2024–25 buses. MY2021–22 (pre-enactment): 17/168 = 10.1% (CTA's 2021 Proterra BEBs).
- **New York**: no statutory transit-bus ZEB purchase mandate was found; the state mandate covers school buses (below). The Climate Policy Dashboard lists only the school-bus mandate for NY — [Climate Policy Dashboard [read]](https://www.climatepolicydashboard.org/policies/transportation/electric-buses). Reference only (agency pledge, not statute): NYCT + MTA Bus MY2023–24 = 60 ZEB / 514 = 11.7%.
- **Washington**: no statewide transit ZEB purchase mandate was found in the same tracker. Minnesota's Metropolitan Council mandate is listed as "In-Progress" (all new buses ZE by 2035) — [Climate Policy Dashboard [read]](https://www.climatepolicydashboard.org/policies/transportation/electric-buses)

### Inferences
- Cells (public-buyer basis, unit = buses by model year):
  - MD MTA: 0% → **binding**. The mandate was suspended before it bit, delayed to FY2027 with a hybrid allowance, which is an enforcement-valve example.
  - MBTA: 0% → **binding**.
  - IL CTA/Pace: 0% → **binding**, with an availability/funding excuse clause.
  - NJ Transit: 6.3% vs 10% floor → **intermediate** (63% of requirement); the single buyer is not compliant.
  - CT: **intermediate** for the 2024 no-diesel rule (50% non-diesel). For the 30% ZEB-by-2030 rule, the ex-ante share already exceeds the floor (167% of requirement), though on a small base of 40 buses. The hybrid-diesel deliveries in 2025 suggest hybrids are being treated as outside the diesel ban, which would make that ban "binding on a label".
- Model year ≠ contract date, so a 1–2-year lag is plausible. The inventory counts only vehicles still active in report year 2025; survivorship is negligible for MY≥2018 buses (12-year useful life).

### Gaps
- NTD 2021 and 2023 Revenue Vehicle Inventory datasets on data.transportation.gov are link-outs (non-tabular), so I used only the 2025 inventory. Cross-checking against earlier report years would test survivorship and reclassification.
- I could not open the statute text of NJ P.L.2019 c.362 or Massachusetts Ch. 179 of the Acts of 2022; the requirement wording above comes from NJT and the tracker.
- NY school buses (all new purchases ZE from 1 Jul 2027; extensions available): no ex-ante purchase share found. The NYSED 2025 ZEB progress report returned 503/TLS errors. NYSERDA slides say >45,000 school buses statewide [snippet]; a May 2026 report says the purchase date moved to 2032 [snippet; unverified].

## Q6. State government fleet ZEV mandates: ex-ante ZEV acquisition share

### Takeaway
California's state-fleet ZEV escalator (MM 16-07) required 15% LD ZEV acquisitions in FY2017/18. It was slack at entry, since the state was already at 21.17% (FY2015/16) and 24.86% (FY2016/17), and banked over-compliance as credits. Against the 2024/25 endpoint of 50%, the ex-ante share is intermediate (~46–50% of requirement). Washington and New York state-fleet ex-ante shares were not found.

### Cited Findings
- EO B-16-12 (23 Mar 2012): "at least 10 percent of fleet purchases of light-duty vehicles be zero-emission by 2015 and at least 25 percent … by 2020", excluding vehicles with special public-safety performance requirements. MM 16-07 adds: "By FY 2024/2025, state agency light-duty fleet acquisitions will now meet or exceed 50% ZEVs … Beginning in FY 2017/2018, state agency ZEV purchasing requirements will increase by 5% each year". "Where an agency exceeds the amount of ZEVs it is required to purchase in a given FY, the agency will receive credits that it can apply toward its ZEV purchasing requirements in future years". There is also a "ZEV/Hybrid First" rule from FY17/18 and a fleet-acquisition-plan approval gate — [SAM Management Memo 16-07 [read]](https://www.dgs.ca.gov/-/media/Divisions/AD/OTAS/Memos/Memos/2010-2019/MM16_07.pdf)
- "During fiscal years 2014–15, 2015–16, and 2016–17 ZEVs comprised 14.86 percent, 21.17 percent, and 24.86 percent of the state's new light-duty vehicles" — [DGS DriveGreenCA 2018, p. 2 [read]](https://www.green.ca.gov/fleet/Documents/DGS-DriveGreenCA-2018-ADAcompliant-FINAL-V1-1.PDF)
- FY2023-24: 71% LD ZEV purchasing vs a 45% requirement. The mandate was "not enforced" in FY2019-20 and FY2020-21 — [DGS Sustainability Insights – Transportation [snippet]](https://www.dgs.ca.gov/OS/Sustainability-Insights/Type-A-Transportation)
- Washington EO 21-04: LD fleet electrification targets of 40% by 2025, 75% by 2030 and 100% by 2035. "Only full battery electric vehicles (BEVs) count" — [WA Commerce EO 21-04 FAQ [snippet]](https://www.commerce.wa.gov/wp-content/uploads/2022/07/Executive-Order-21-04_ZEV-FAQs.pdf)

### Inferences
- CA escalator cell: ex-ante 21.17–24.86% vs 15% at entry (141–166% of requirement) → **slack** at entry. Credit banking further loosens later steps. For the original EO B-16-12 2015 10% target, the only number found is FY2014–15 (14.86%), which is the compliance year itself (not ex ante). That cell stays open, but the requirement was evidently met in its first year. DGS's "ZEV" counts here may include plug-in hybrids: DriveGreenCA separately mentions "pure ZEVs".

### Gaps
- No FY2010/11–2012/13 California state-fleet ZEV purchase share was found, so EO B-16-12 still lacks an ex-ante figure.
- The WA DES ZEV Implementation Strategy (2023) returned 403, so no WA ex-ante BEV acquisition share. No NY state-fleet figure was searched in depth.

## Q7. Federal Executive Orders 13423/13514/13693: 95% sustainable-acquisition goals

### Takeaway
No measured government-wide ex-ante share exists for the 95%-of-new-contract-actions goal (EO 13514, Oct 2009; FAR 23.103 in 2011). Agency plans from 2010 give targets, not measured baselines, and USDA said it would miss the 2011 date. EO 13423 (2007) set a numeric 95% only for EPEAT (Q2).

### Cited Findings
- EO 13514 §2(h) sets the 95% contract-action goal (quoted in Q4) — [EO 13514 [read]](https://www.govinfo.gov/content/pkg/FR-2009-10-08/pdf/E9-24518.pdf)
- SSA's June 2010 SSPP planning table lists "New Contract Actions Meeting Sustainable Acquisition Requirements … FY10 85% / FY11 95%". These are planning values, and the agency "expect[s] to … achieve the 95 percent target … during the period of 2012 through 2020" — [SSA Strategic Sustainability Plan, June 2010, p. 37 [read]](https://www.govinfo.gov/content/pkg/GOVPUB-SSA1-PURL-gpo4961/pdf/GOVPUB-SSA1-PURL-gpo4961.pdf)
- USDA: "USDA will not achieve sustainability in 95 percent of contracts by 2011 … the time it takes to overcome the human inertia of continuing current procurement processes"; it "will continue to rely on contract surveys to measure sustainability" — [USDA 2010 SSPP [read]](https://www.govinfo.gov/content/pkg/GOVPUB-A-PURL-gpo3321/pdf/GOVPUB-A-PURL-gpo3321.pdf)
- Treasury restates the 95% goal and reports 1,672 contract actions in Q1 FY2011, without a compliance share — [Treasury 2011 SSPP [read]](https://home.treasury.gov/system/files/266/Treasury-2011-SSPP-for-posting-v2.pdf)

### Inferences
- Record as "no ex-ante number". The metric (share of contract actions containing a green clause) is a clause/label attribute that does not fix outcomes, so even measured compliance would be "binding on a label" at most. USDA's admission is qualitative evidence that the 95% goal was not met at entry.

### Gaps
- OMB sustainability scorecards (FY2010–FY2015) report agency-level contract-review results, but I did not locate a scorecard with a pre-goal (FY2009) baseline. A search of OMB/CEQ archives (sustainability.gov archive) would be the next step.
