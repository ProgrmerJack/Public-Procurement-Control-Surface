# EPA Clean School Bus rebate lotteries (2022, 2023): one-day availability check

Checked 2026-12-05. Availability only; no outcome was compared between winners and non-winners. Files are in `/home/user/zdata/school_bus/` (`SOURCES.md` there and in `epa/`).

Labels: FILE = I saw rows in a downloaded file. OPENED = I read the page or document text. SEARCH = a search-result summary only. NOT VERIFIED = not checked or not retrievable.

## Bottom line

1. **The non-winning applicants ARE in a public file, for both rounds, but only as a PDF, in alphabetical order, with no lottery rank.**
   - 2022: `2022-csb-applicant-waitlist_1.pdf` (October 2022). FILE. 1,546 districts. Still live on epa.gov.
   - 2023: `2023-csb-rebates-waitlist-2024-05.pdf` (May 2024). FILE. 338 districts. EPA removed it in fall 2024, so the live URL is now 404. I recovered it from the Internet Archive.
   - The two researchers who disagreed are each partly right. The 2022 list is still on EPA's site, and the 2023 list has been taken down.
2. The lists carry the NCES district ID, a prioritized flag, and requested buses by fuel type. They do not carry a random number. EPA says it chose not to publish one.
3. The selectee tables are interactive Qlik tables on awsedap.epa.gov with an Excel download button, which I could not use without a browser (NOT RETRIEVED). EPA declined to publish a 2023 selectee PDF (2023 Q&A 6.13). The only static selectee file is the 2022 PDF of 10/26/22 (FILE, 391 rows).
4. A prior lottery-based literature exists for the 2012-2017 diesel rebates (Pedde, Adar and co-authors). I found no study, preprint or programme item that uses the 2022 or 2023 lotteries (six web searches plus API checks; see E).

## A. Allocation mechanics (from EPA documents)

### Random selection: sentences that establish it
- 2022 Program Guide, Section 6 (FILE: `raw/fy22_program_guide_P1014WNH.pdf`): "All applications submitted to EPA by the deadline will be placed in a single ordered list using a random number generator lottery process." And: "Applicants not selected by lottery will remain in random number order on a wait list."
- 2023 Program Guide, Section 6 (FILE: `raw/fy23_program_guide_P101HJVJ.pdf`): "All eligible applications will be placed in a single ordered list using a random number generator lottery process."
- Second Report to Congress, Feb 2023 (OPENED): "All applications submitted to EPA by the deadline were placed in a random number generator lottery process and ranked by assigned lottery number."
- EPA OIG 24-E-0050 (OPENED): "The EPA selected which applications received funding via a lottery, first by randomly assigning each application a rank and then by undertaking a six-step selection process".
- 2023 Q&A 1.2 (OPENED): "a random lottery process is used to select rebate recipients, whereas competitive grant programs select recipients based on evaluation of application materials". Q&A 6.1: "Applications not selected by lottery will remain in random number order on a wait list."
- 2023 Q&A 6.8: "No. A random lottery process is used to select rebate recipients. Scrappage plans do not impact selection."

### How the lottery was run (not a simple single draw)
Random ranks are used inside a fixed sequence of steps, so selection probability depends on strata.
- 2022 (Guide Section 6, six steps, working top to bottom of the random list until both funding pools are used):
  1. ZE pool: highest-ranked ZE-only application per state/territory that is prioritized (if none, highest ZE-only non-prioritized).
  2. Clean School Bus pool: if a state had no step-1 selection, highest-ranked prioritized application there (else non-prioritized).
  3. CSB pool: remaining prioritized applications (ZE, CNG, propane).
  4. CSB pool: remaining applications.
  5. ZE pool: remaining ZE-only prioritized.
  6. ZE pool: remaining ZE-only.
- 2023 (Guide Section 6, five steps): (1) highest-ranked application per state and territory "regardless of vehicle type and prioritization"; (2) CSB pool, prioritized; (3) CSB pool, non-prioritized; (4) ZE pool, ZE-only prioritized; (5) ZE pool, ZE-only non-prioritized. EPA "currently expects to award approximately 60% of total funding ... to prioritized applicants" (Guide fn 29).
- Funding caps: statute caps a state at 10 percent of the amount made available. 2023 Guide: "it is possible for an applicant to be skipped over ... in favor of an applicant from a state that has yet to hit the 10% limit." Fourth Report: New York and California reached the $96.5 million cap in 2023.
- Funding pools: half "clean school bus" (ZE, CNG, propane), half ZE only. No partial awards (Second Report).
- Application limits: one application per school district; up to 25 buses per application in 2022 and 2023 (50 in 2024). Duplicate applications for a district were resolved by asking the district to pick one before the lottery (2023 Guide).
- Priority definitions: 2022: SAIPE >= 20% child poverty, rural locale 42/43, BIA-funded, territories. 2023: SAIPE >= 20%, Title I charters and non-SAIPE districts by self-certification, large Title I districts by self-certification (more than 35,000 students or 45 schools), territories, locale 43 only, BIA-funded, Impact Aid Indian-land districts.
- Self-certification: 2022 Q&A 6.16 says applicants not in SAIPE "can provide a self-certified poverty estimate in their application, which can qualify them as prioritized". 2023: applicants attest in the online form; EPA may contact them and requires documentation retained five years. Applications chosen in the lottery then get an additional eligibility review (Guide Section 6), and applicants who fail it are "marked ineligible" (Q&A 7.3). So the lottery pool is "all eligible applications" in 2023 and "all applications submitted" in 2022, and the post-lottery review changes who ends up selected.

### Dates
| | 2022 round | 2023 round |
|---|---|---|
| Applications | 20 May to 19 Aug 2022 (Guide Table 1; OIG) | opened 28 Sep 2023; deadline 4 PM ET 31 Jan 2024 (Guide Table 2) |
| Review and lottery | Sept 2022 | Feb 2024 (Guide); selections announced May 2024 (Fourth Report) |
| Selection notified | Oct 2022; selectee list dated 10/26/22 | "April 2024" in Guide; May 2024 per Fourth Report |
| Purchase order / Payment Request Form | within six months of notification (Oct 2022 to Apr 2023); extensions case by case (Q&A fn 12) | April to Oct 2024 in Guide; Fourth Report: PRF deadline 29 Nov 2024, extensions allowed |
| Delivery and close-out (project period) | Oct 2024 (two years from notification; Fourth Report: Close-Out Forms "due by October 31, 2024"); extensions "if a bus is on order but is experiencing manufacturing or delivery delays" | Guide: April 2026; Fourth Report: 29 May 2026; Q&A supplement 10.11 (Sept 2026): 29 May 2026, extension reviews begin 1 May 2026, initial requests due 15 May 2026; buses must be "in regular operation by the time the Close Out Form is submitted" (Q&A 3.64) |
| Waitlist pulls | until May 2023, when EPA told waitlisted applicants it was no longer pulling (Third Report) | until mid-August 2024: 61 districts, 284 buses (Fourth Report); 68 more "tentatively selected from the waitlist" at 30 Sep 2024 |
| Extensions in practice | OIG 25-P-0007: only 22 of 360 recipients had closed out by June 2024; delivery dates in EPA's list did not match what OIG saw at 17 sites | not yet reported |

### Other things that matter for design
- Pulls from the waitlist after the lottery mean "selected in the lottery" and "ended up with an award" differ. EPA's order of pulls followed the lottery steps, but the public waitlist is alphabetical (Q&A 6.11: "we are not providing a simple ordered waitlist and, instead, have placed applicants not selected for funds in alphabetical order by state and then school district name").
- Not-selected districts could and did reapply: 136 NCES IDs are on both the 2022 and 2023 waitlists (FILE match). A 2024 rebate round (applications closed 9 Jan 2025, also a lottery, "up to 50 buses") also exists (Fourth Report, GAO fn 33). I did not look for its lists. Waitlist applicants were told they must submit new applications (2023 Q&A 1.17).
- Withdrawals (Fourth Report, as of 30 Sep 2024): 2022: 56 of selectees (13 percent), 53 prioritized and 3 non-prioritized, 41 citing school board declined or voted against. 2023: 6 (1 percent). Q&A 6.22 (2022): list of selectees who declined: "No. That information is not publicly available at this time."
- 2022 sample: more than 99 percent of selectees were prioritized (Third Report), so effectively the 2022 comparison is within prioritized districts.

## B. Published lists

| File (in `epa/raw/`) | Content | What I saw in the rows |
|---|---|---|
| `2022-csb-applicant-waitlist_1.pdf` (Oct 2022) | **Non-selected 2022 applicants** | FILE. 1,546 rows, 1,546 unique district IDs, 49 states/territories. Prioritized: 928 Yes, 618 No. Requested buses: 9,499 (electric 8,502; propane 930; CNG 67). Funds requested: $2.866 billion. 1,413 districts requested at least one electric bus; 1,381 requested electric only. Identifier: 7-digit NCES district ID (two BIE codes: BIE0007, BIE0004). Fields: state, district name, NCES ID, applicant organisation (often a dealer), prioritized, CNG/propane/electric counts, total buses, funds requested. No lottery number; order is alphabetical by state then district. |
| `2023-csb-rebates-waitlist-2024-05.pdf` (May 2024) | **Non-selected 2023 applicants** | FILE. 338 rows, 338 unique IDs, 42 states. Prioritized: 267 Yes, 71 No. Requested buses: 2,742 (electric 2,380; propane 359; CNG 3). Funds requested: $774.9 million. 274 districts requested electric; 267 electric only. Same fields; no lottery number. Page text: "the waitlist is in alphabetical order rather than by lottery selection order." The PDF's metadata subject line says "waitlisted applicants from the 2022 ... program who are eligible for the 2023 ... Rebate Program", which conflicts with the page text ("Eligible 2023 CSB Rebate Program applications not selected during the lottery"). Only 136 of 338 IDs are on the 2022 waitlist, so the page text looks right. NOT VERIFIED which is correct. |
| `List-of-CSB-Rebate-FY2022-Selectees-Final.pdf` (10/26/22) | 2022 selectees at announcement | FILE. 391 rows (EPA says 389 districts), 53 state codes, 2,468 buses, $913.1 million. Fields: applicant organisation, district name, state, buses, dollars. No NCES ID, fuel, or priority flag. |
| Interactive "CSB Rebates Interactive Map and Data Table" (awsedap.epa.gov, Qlik) | Selectees, both rounds, current snapshot | NOT RETRIEVED (JavaScript app, download button). Per the awards page (OPENED): carries NCES ID ("The district's NCES ID can serve as a key data field"), a "Project Status" column (Tentatively Selected, Selected, Funds Awarded, Project Complete = Close Out Form submitted), a "Data Updated On" column, and a prioritization column (2022 Q&A 1.36). It is a moving snapshot, so it is not the lottery-time list. Q&A 6.18: Excel download is possible from the table. |
| Prioritized district lists (xlsx/pdf, 2022 and 2023) | Eligibility universe before applying | FILE. 2022: 7,676 districts with rural/high-need/Impact Aid/BIE flags. 2023: 5,572 prioritized + 6,287 self-certifiable. Useful as the denominator and to code priority; they are not applicant lists. |
| Withdrawn or declined awards | | No list. 2022 Q&A 6.22: not public. Only aggregate counts in the Fourth Report. |
| Close-out status | | Only through the Qlik table's "Project Status" (NOT RETRIEVED) and OIG's aggregate (22 of 360 closed out as of June 2024). |
| Full applicant list (including ineligible, dropped) | | Not published. 2022 waitlist note: "does not include applicants that dropped out or were deemed ineligible. It also does not include a small number of applicants that were selected for funds but are currently resolving issues". Q&A 7.3: applications deemed ineligible "will not appear on the awardee list or the waitlist". |

Plain statement: waitlisted (non-winning, eligible) applicants ARE in public files for both rounds. Excluded from those files: ineligible and dropped applicants, the lottery rank, and a few selectees under review. Coverage check: EPA says "around 2,000 applications" in 2022. 389 selectees plus 1,546 waitlisted is 1,935, so the lists cover about 97 percent of that figure. GAO-25-106887 also says "more than 1,500 applicants were placed on a waitlist" in 2022 (OPENED).

Wayback note: the awards page captures of 2024-06-01 to 2024-09-02 link to the 2023 waitlist PDF; the 2024-10-01 capture has no waitlist; the 2024-11-07 capture says EPA is "no longer pulling applicants from the 2022 and 2023 CSB Rebates waitlists".

## C. Delivery data

### World Resources Institute, Electric School Bus Initiative: "Dataset of Electric School Bus Adoption in the United States"
- URL: https://datasets.wri.org/datasets/electric-school-bus-adoption. Direct zip download, no form (OPENED page; FILE for v9 and v10). Licence CC BY. Update frequency stated as biannual.
- Ten versions: v1 Jan 2022 (data through Dec 2021) to v10 June 2026 (data through Dec 2025). v10 URL: https://wri-datalab-public-files.s3.us-east-1.amazonaws.com/datasets/esbi/esb-adoption/electric_school_bus_adoption_dataset_v10_2026-06jun.zip. v9 also downloaded.
- Unit: bus-level sheet (14,155 rows, one per bus) and district-level sheet (19,520 rows: all LEAs and some private fleet operators). Identifier: "LEA ID" (NCES), stored without the leading zero for states 01-09 (6-digit IDs), so pad to 7 digits before merging. Also state-level, utility, county and congressional sheets.
- Fields: "committed" (awarded funding or signed purchase agreement) and four stages: awarded, ordered, delivered, operating, with quarter awarded/ordered/delivered/first operating, funding source 1-4, bus maker, model, dollar amounts, district characteristics, locale, fleet size.
- Counts (v10, FILE): 1,584 district/entity rows flagged "has committed ESBs" (1,431 with an LEA ID); 14,155 committed buses: Awarded 4,971, Ordered 3,753, Delivered 406, Operating 5,025.
- Buses whose funding source lists an EPA CSB round: rebate round 1 (2022 rebates): 2,241 buses, 351 distinct LEA IDs (Operating 1,804, Delivered 330, Awarded 82, Ordered 25). Grant round 2: 2,981 buses, 238 LEAs. Rebate round 3 (2023 rebates, my reading of "Round 3"; EPA's awards page calls 2023 rebates the third round): 3,381 buses, 514 LEAs (Ordered 2,334, Awarded 960, Operating 70, Delivered 17). Rows with no CSB funding source: 5,552 buses, 754 LEA IDs (Operating 2,897, Awarded 1,412, Ordered 1,213, Delivered 30). These are counts only; no comparison was made.
- Caveats from WRI's technical note (OPENED): built from news, district web pages and trade press; "a snapshot in time"; stage dates are often estimated by counting forward quarters; ESBs owned by private fleet operators may have no known district; the dataset "may inadvertently omit ESBs". Nearly all tracked ESBs are publicly funded, so a district that bought with its own funds is likely under-recorded relative to publicly announced awards. This matters for any comparison of non-selected districts, and for anything counting "delivered".
- Companion: "Dataset of U.S. School Bus Fleets" (https://datasets.wri.org/datasets/usa-school-bus-fleets), OPENED page only, not downloaded: three versions (Dec 2022, Feb 2023, May 2024), 46 states + DC, district served, model year, fuel, manufacturer, ownership. Missing: CO, HI, LA, NH and territories (from SEARCH summary of the dataset page). Use for baseline diesel fleet age.
- WRI's interactive dashboard (monthly updates) exists (per technical note); not opened.

### EPA's own delivery data
- Public: the Qlik "Project Status" column (NOT RETRIEVED); aggregate text in Reports to Congress (Fourth Report, Jan 2025, the latest listed on EPA's page as of July 2026): 2022 awarded buses 2,357 (2,235 electric) to 368 districts as of 30 Sep 2024; 2023 selectees 555 districts, 3,631 buses (3,362 electric). The Fourth Report gives awards, not deliveries. It says close-out data will be reported in the FY2025 report, which I did not find.
- Not public: bus-level delivery dates, Payment Request Form and Close-Out Form contents, site-visit findings. EPA's own estimated delivery dates "did not coincide" with the dates seen at OIG site visits (OIG 25-P-0007).
- State registration sources: NOT VERIFIED (not searched in the time).

## D. Other outcome data (availability only)

- **Chronic absenteeism, district level**: ED Data Express (https://eddataexpress.ed.gov/resources/reports-and-files/chronic-absenteeism-data). OPENED. Zip files for SY2020-21, SY2021-22 and SY2022-23, direct download, no form. FILE for SY2022-23 (`ede/raw/SY2223_chronic_absenteeism_EDE_110724.zip`): LEA file with `LEAID` (NCES), counts of chronically absent students (data group 814) and a percent file (DG814PCT): 17,996 LEAs in the "all students" rows, 14 of them suppressed ("S"). Subgroups included. Privacy protection by perturbation noted by ED. Definition: students absent 10 percent or more of school days. Earlier years via ED's "customizable download tool" (JavaScript; not used).
  - **Gap**: the 2022 lottery was announced in Oct 2022 and most buses arrive in 2023-24 and 2024-25. The page lists nothing after SY2022-23. ED's FS195 specification for SY2023-24 exists (SEARCH), but I did not find a 2023-24 LEA file on this page. www.ed.gov returned 403 to the fetch tool and I did not work around it. NOT VERIFIED whether later years are published elsewhere.
  - State sources (California, Massachusetts and others publish their own district chronic absence files; SEARCH only). The Civil Rights Data Collection (CRDC) also has absenteeism: NOT VERIFIED.
- **Diesel bus retirements**: EPA requires scrapping model year 2010 or older buses and documents it in the Close-Out Form (photos of cut chassis rails); not public by district. The Fourth Report uses close-out data only in aggregate for emissions (2022 round). The WRI fleets dataset (v1 to v3) gives baseline fleet age before the awards. NOT VERIFIED: any public list of retired or scrapped buses.
- Test scores, health and air-quality outcomes were not checked (outside the question).

## E. Who else is working on it

Searches run (6 web searches with the general search tool, not site-restricted Scholar/SSRN/NBER; plus direct API checks):
1. "Clean School Bus rebate lottery 2022 randomized electric school buses effect attendance OR test scores working paper".
2. SSRN electric school bus lottery EPA Clean School Bus Program causal effect.
3. NBER working paper electric school buses IIJA Clean School Bus randomized lottery.
4. arXiv OR working paper electric school bus adoption subsidies lottery rebate 2022 2023 districts difference-in-differences.
5. Adar Pedde University of Michigan Clean School Bus Program 2022 2023 lottery new study (news/university).
6. 2025 2026 conference program "Clean School Bus" lottery (APPAM, AEA, AERE, ASSA).
Extras: arXiv API (2 queries; 1 irrelevant routing-optimisation paper, 0 for "Clean School Bus"); OpenAlex API (3 queries, works from June 2023: "Clean School Bus" 79 hits, "school bus rebate" 25, "electric school bus" lottery 4). I scanned titles and opened one abstract. SSRN and NBER were not searched on their own sites; conference programmes were not searched on their own sites. This rests on 6 web searches plus 5 API queries.

**Result: I found nothing that uses the 2022 or 2023 Clean School Bus lotteries to estimate effects.** What I opened:

| Item | Authors, date | Data and design | Status |
|---|---|---|---|
| Assessing the National Health, Education, and Air Quality Benefits of the EPA's School Bus Rebate Program: A Randomized Controlled Trial Design, HEI Research Report 221 (PMC11587696) | Adar, Pedde, Hirth, Szpiro; Oct 2024 | 2012, 2014-2017 DERA diesel rebate lotteries; modified intention-to-treat; attendance, test scores, PM2.5, ED visits. States that "no school districts reported purchasing an electric school bus" and that analyses should be updated to "evaluate the effects of programs to replace more of the older diesel school buses". Does not mention 2022/2023 lotteries. | Published |
| School Bus Rebate Program and Student Educational Performance Test Scores, JAMA Network Open 7(3):e243121 (PMC10955349) | Pedde, Szpiro, Hirth, Adar; 20 Mar 2024 | 1,941 district applicants, 2012, 2014-2016 lotteries; ITT. Says the authors had intended to add the 2017 and 2018 lotteries. Does not mention IIJA. | Published |
| Randomized design evidence of the attendance benefits of the EPA School Bus Rebate Program, Nature Sustainability | Pedde, Szpiro, Hirth, Adar; 2023 | Cited in EPA's Fourth Report (OPENED, reference 24) and in the Third Report. Nature's page redirected to a login endpoint, so I did not open the article. Details from EPA's text and SEARCH only. | Published |
| Fourth Report to Congress (OPENED) | EPA, Jan 2025 | Cites the two Pedde/Adar papers for the DERA lotteries (text: districts "awarded EPA rebate funds had greater attendance improvements"; footnote: test scores "as compared to districts not selected for funding"). It describes no evaluation of the 2022/2023 rounds. | Published |
| Infrastructure as Environmental Health Policy: Lessons from the Clean School Bus Program's Challenges and Innovations, IJERPH 22(8):1232 | Osia, Cutts, Fedinick, Boone; 7 Aug 2025 | Abstract only (via OpenAlex). Studies the 2022 rebate rollout: logistic regression and dasymetric mapping on how eligibility rules and district boundaries shape who received funds. Not an outcome study of lottery winners. | Published |
| Needs assessment for equitable school bus electrification in US school districts (WRI Working Paper) | Brown and Jackson; 2025 | OPENED. Surveys of districts (2022 and 2023); motivators and barriers. No lottery design. | Working paper |
| GAO-25-106887 Diesel School Bus Alternatives | GAO, June 2025 | OPENED. Programme oversight: mentions the lottery and the 2022 waitlist (more than 1,500). No outcome analysis. | Published |
| EPA OIG 24-E-0050, 25-P-0007 | EPA OIG, Jul and Dec 2024 | OPENED. Audits of selection controls and of monitoring; no outcome analysis. | Published |

Not opened (blocked or login): Deep Blue "Data and Code to Assess the US EPA School Bus Rebate Program" (Pedde, 2025; listed in OpenAlex and SEARCH; the page returned 403). It holds the earlier-lottery analysis files, so the Pedde/Adar group has the infrastructure to extend to 2022-2023 if it wished. I found no sign they have.

Absence of evidence is weak here: unpublished job-market papers, grant-funded work (for example an NIH or HEI award), or conference sessions may exist and would not show up in generic web search.

## F. Arithmetic for a later power calculation (no outcomes)

### 2022 round
| Quantity | Value | Basis |
|---|---|---|
| Applications | about 2,000 (about $4 billion; more than 12,000 buses) | EPA reports, all three |
| Selected at the lottery (Oct 2022) | 389 districts (Fourth Report); 391 rows in the 10/26/22 list (FILE) | |
| Waitlisted (Oct 2022) | 1,546 districts: 928 prioritized, 618 not (FILE) | |
| Implied eligible pool | about 1,935 | 389 + 1,546 |
| Prioritized, selected | about 385 (more than 99 percent of 389) | Third Report. Exact split not in a file I could read |
| Prioritized pool | about 1,313 (385 + 928); selection rate about 29 percent | derived |
| Non-prioritized pool | about 618 to 622; at most about 4 selected; rate about 0.6 percent or less | derived |
| After pulls and withdrawals | 376 recipients (OIG, 3 Nov 2023); 368 awarded districts, 2,357 buses (Fourth Report, 30 Sep 2024; 366 prioritized, 2 not); 56 withdrawals = 13 percent of selectees, which implies about 430 districts were ever selected, so about 40 were pulled from the waitlist (inference) | |
| Selected-and-electric | 2,235 of 2,357 awarded buses electric (95 percent) | Fourth Report |

Within prioritized districts, which is where the 2022 variation lies, the lottery-time contrast is about 385 selected against 928 waitlisted. How many of the 928 were later pulled cannot be computed from the public PDFs; it needs the Qlik table. Stratification also matters: the first-per-state steps, the ZE-only pool and the 10 percent state cap mean winning odds differ by state and by whether the request is ZE-only. The waitlist carries state, prioritized flag, fuel mix and bus count, so those strata can be built. The selectee PDF has none of these, and joining needs the Qlik table.

### 2023 round
| Quantity | Value | Basis |
|---|---|---|
| Waitlisted (May 2024) | 338 districts: 267 prioritized, 71 not (FILE) | |
| Selected, 30 Sep 2024 | 555 districts: 246 prioritized, 309 not; 3,631 buses; $928.3 million (Fourth Report Table 6) | |
| Pulled from waitlist | 61 districts, 284 buses (finalised mid-Aug 2024); 68 more tentative at 30 Sep 2024, not in Table 6 | |
| Lottery-time selected | between about 494 (if all 61 pulls are in the 555) and 555 | uncertain; Fourth Report does not say whether Table 6 includes the 61 |
| Eligible pool | about 832 to 893 | selected + 338 |
| Prioritized | at most 246 selected vs 267 waitlisted: selection rate at most about 48 percent | |
| Non-prioritized | at most 309 selected vs 71 waitlisted: rate at most about 81 percent | reversed against 2022 because of the 60 percent prioritized target and the lower non-prioritized per-bus amounts |
| Never funded | about 209 if all 61 + 68 pulls came from the 338 and none is double counted (inference) | |
| Withdrawals | 6 (1 percent) as of 30 Sep 2024 | |
| ZE-only requesters on waitlist | 231 prioritized + 36 non-prioritized | FILE |

Overlap: 136 districts are on both waitlists (lost twice among those who reapplied). The 2024 round gives a further chance, so "never electrified with CSB money" for non-winners will require checking the 2024 selectees (not examined).

Do not mix snapshots: 389 (Oct 2022), 376 (Nov 2023, OIG), 368 (Sep 2024), 360 (June 2024, OIG) all describe the 2022 round at different dates.

## What a person would have to do for anything not public
1. **Selectee tables with NCES IDs, fuel types, priority and project status** (both rounds): open the two awsedap.epa.gov Qlik pages in a browser and click the download icon on the data table (2022 Q&A 6.18 and 2023 Q&A 6.13 describe this). Date-stamp the files; these are current snapshots, not the lottery-time lists. Matching them to the two waitlist files on NCES ID tells you which waitlisted districts were later pulled.
2. **Lottery rank or random number, the full applicant list (including ineligible and dropped), application timestamps, pre-pull selection lists**: not public. A FOIA request to EPA (Office of Transportation and Air Quality, cleanschoolbus@epa.gov is the programme helpline) or a request to EPA's CSB programme office for a research data agreement. I did not contact anyone.
3. **Withdrawn or declined awards by district** (2022 Q&A 6.22 says not public): same route. Aggregate counts only are in the Fourth Report.
4. **Delivered and in-service buses and close-out dates by district** (Payment Request and Close-Out Forms; site visits): FOIA, or use WRI v10 as a proxy with the caveats in C. Check for the FY2025 Report to Congress, which the Fourth Report says will update the 2022 round.
5. **2023-24 and 2024-25 district chronic absenteeism**: check ED Data Express again (it showed only through SY2022-23), ED's EDFacts page in a browser (my fetch got 403), and state portals.
6. **Retired diesel buses**: Close-Out Form scrappage records via FOIA; WRI fleets dataset for the baseline.
7. **2024 rebate round lists** (selectees, waitlist), needed to avoid contaminated comparison groups: find them on the awards page in a browser; not examined.
8. **Re-verify the 2023 waitlist copy**: it is an Internet Archive copy; EPA's live link is dead. Cite the archive URL and keep the file's sha256 (`5c127969...` in `SOURCES.md` listing).
9. Read the Nature Sustainability attendance paper and the Deep Blue data and code (blocked for me) to learn how the earlier team coded selection and handled waitlist pulls.

## Files created
- This notes file.
- `/home/user/zdata/school_bus/SOURCES.md`, `/home/user/zdata/school_bus/epa/SOURCES.md`.
- `/home/user/zdata/school_bus/epa/raw/`, `epa/reports/`, `epa/derived/` (parsed waitlists), `wri/raw_v9`, `wri/raw_v10` (extracted in `x/`), `ede/raw/`.
