# Failure log

## 2026-06-11 — Processed TED extract carries a corrupted 2018 vintage
Tried: pooled estimates on Data/processed/gprd_with_carbon.parquet (21.6M rows).
Failed: 2018 = 5.79M rows (24× official CAN count); drove N and several DiD results (results/audit/).
Rule: use the raw-CAN rebuild (Zenodo 21176249) or the official TED CSV; reconcile annual counts first.

## 2026-06-11 — Placeholder supplier IDs inflate concentration
Tried: supplier-level metrics on supplier_id.
Failed: literal "nan" held 7.3M contracts; concentration/lock-in figures were artefacts.
Rule: drop placeholder IDs (nan, empty, 0, ≤2 chars) before any supplier statistic.

## 2026-06-11 — Degraded n_bidders field manufactured a −17 pp DiD
Tried: coverage-stable not-yet-treated DiD on the old extract's n_bidders.
Failed: rebuilt raw-TED panel gives +3.5 pp [−0.4, 7.4] (results/revival/r1_*.json).
Rule: validate the outcome field against the raw source before identification.

## 2026-06-11 — Value-threshold RDD picks up curvature, not legal jumps
Tried: local-linear RDD of bidder counts at EU thresholds (incl. buyer-type cutoffs, diff-in-disc).
Failed: real and placebo cutoffs all significant with inconsistent signs.
Rule: no threshold RDD without placebo-cutoff nulls; treat value-running-variable RDDs as suspect.

## 2026-06-11 — Facility-level emissions gap was a size artefact
Tried: E-PRTR facility match of single- vs multi-bid winners (+65% CO2).
Failed: gap collapses to ≈0 within emission deciles.
Rule: compare emissions within size strata or as intensity; never raw levels.

## 2026-06-11 — Subset significance collapses under reweighting and placebo
Tried: high-carbon green × win interaction in eForms bid sets (asymptotic p=0.0035).
Failed: reweighting reverses sign; random-flag placebo significant in 15/50 draws.
Rule: pre-register; run placebo/permutation inference before any subset result is reported.

## 2026-12-04 — Loose CPV mapping inflated the Italy CAM effect
Tried: CAM categories mapped to CPV from memory.
Failed: +4.5 pp shrank to +1.8 pp (perm p=0.61) with the sourced decree list.
Rule: treatment code lists come from primary legal sources before estimation.

## 2026-12-04 — Exploratory complementarity not confirmed out of sample
Tried: green criteria × contested → SBTi winner (2024–25, p=0.04, within-buyer only).
Failed: pre-registered 2026 replication: contested +0.12 pp, p1=0.23 (results/revival/r12_*.json).
Rule: never headline an exploratory within-FE result; hold it until a held-out test.

## 2026-12-04 — Mandate designs without an observable first stage
Tried: Germany AVV Klima (federal) and Norway 30% rule (2024) via notice-level green flags/text.
Failed: no first stage visible (AVV text; Norway leaves eForms green flags blank; eForms switch coincides).
Rule: confirm the treatment is visible in the data before estimating its effect.

## 2026-12-04 — Delivered vehicle outcomes do not respond to competition
Tried: CVD vehicle counts (OPT-155/156) vs contested/single-bid, green flags (results/revival/r11_*.json).
Failed: contested −0.3 pp (SE 1.5) ZEV share; unit price N=1,232, SE 12%.
Rule: the buyer specification fixes vehicle type; seek outcomes not fixed ex ante by the spec.

## 2026-12-04 — Locked plan put an emitter registry inside a "green" union
Tried: R12 secondary outcome = SBTi ∪ EMAS ∪ Ecolabel ∪ EU ETS.
Failed: EU ETS marks regulated emitters, not green firms; reported as specified and flagged.
Rule: define each outcome signal's meaning before locking a plan.

## 2026-12-04 — Left-censored "new entrant" measure trends mechanically
Tried: entrant = first win in market since 2012.
Failed: share falls by construction as history lengthens (43%→28%).
Rule: use a fixed lookback window (here 2 years) for entry measures.

## 2026-12-04 — Value-weighted aggregates dominated by notified-value outliers
Tried: value-weighted single-bid shares and € totals from TED values.
Failed: annual totals jump (e.g. 2023 €833bn); value-weighted trend unstable.
Rule: trends on counts; € figures only as capped, order-of-magnitude bounds.

## 2026-12-04 — Hosts that refuse automated access from this session
Tried: ANAC open data (dati.anticorruzione.it), www/static.data.gouv.fr, Lithuanian legal portals.
Failed: WAF rejection / connection resets; UA spoofing was correctly refused.
Rule: do not route around; ask the user to provide files or change the environment's network policy.

## 2026-12-04 — CVD targets vs zero-emission bus registrations: closed at the decidability gate
Tried: plan for a country-level DiD of CVD zero-emission-bus targets on registrations (not run).
Failed: targets non-binding for most states (ICCT: 18/27 met; NL 99.5% vs 22.5%); ~9 informative of 27 clusters; est. ratio <1.
Rule: do not run country-level CVD outcome designs; would need operator- or concession-level fleet data.

## 2026-12-04 — French canteen organic share × catering competition: below decidability with current data
Tried: gate check only (not run): ma cantine 2021–24 (SD 15.1 pp; within-canteen Δ SD 7.3 pp) × TED FR catering 2017–23 (586 buyers).
Failed: half-width ~2.0–4.8 pp vs 3 pp target effect → ratio 0.6–1.5; DECP has no offers/env fields before 2024.
Rule: gate validated by run (R17): honest ratios 0.4–1.6; for the 2025 ANCOVA budget ~2.5–3 (not 3.5): rerun gate on real 2025 data.

## 2026-12-04 — UK DEC measured energy × energy-contract competition/criteria: below decidability
Tried: gate check only (not run): DEC 2008–26 (622k certs; LA-year Δ mean log CO2/m² SD 0.106) × UK TED energy awards 2012–20.
Failed: DEC has no owner field → link only at LA level; 421 matched awards, ~11 green, ~9 single-bid → ratio ~0.75.
Rule: validated by run (R17): honest ratios 0.9 (green, 5 LAs) / 1.1 (single bid, 8 LAs); needs a building-level contract link.

## 2026-12-04 — Clustered SEs with few treated clusters overstate decidability
Tried: R17 realised half-widths from CRV1 SEs (UK green: 4 treated LAs → ratio 2.29; FR panel: ratio 1.38).
Failed: placebo reassignment rejected a true null 15–21% of the time; honest ratios 0.9 and 0.59.
Rule: with <~30 treated clusters, size and test with placebo/randomisation inference, never CRV1 alone.

## 2026-12-04 — Sweden waste-collection renewable fuel × competition: closed at the gate
Tried: R18 gate (not run): Kolada U07488 (resid SD 20.8 pp) × single-bid in municipal waste tenders (57 treated).
Failed: placebo half-width 6.0 pp vs 5 pp effect → ratio 0.83. Denmark: no municipal outcome series found (DST).
Rule: do not pursue waste-fuel or Danish municipal designs without a less noisy outcome series.

## 2026-12-04 — Norway municipal building energy (KOSTRA 13231) × energy-tender competition: closed at the gate
Tried: gate only: KOSTRA kWh/m² (FGK6; resid SD 0.30 log) × single-bid municipal energy awards in TED (7 treated).
Failed: placebo half-width 0.28 log vs 0.05 effect → ratio 0.18.
Rule: KOSTRA building energy too noisy and too few treated municipalities; do not pursue with TED treatments.

## 2026-12-04 — US federal fleet AFV/ZEV outcomes × agency procurement competition: closed (access found, design fails)
Tried: GSA FFR dashboard (JWT-embedded Tableau; not circumvented) → DOE public xlsx (EPAct AFV acquisitions FY2000–25, fuel use by agency).
Failed: only 28 agencies (C3); vehicles mostly procured centrally via GSA Fleet, so agency contract competition is not the buyer of the outcome (C2).
Rule: federal fleet outcomes need sub-agency/bureau-level data with agency-run vehicle procurement; not available publicly.

## 2026-12-04 — Organic requirements in Swedish TED food notices: treatment not visible
Tried: text match (ekologisk/KRAV/eko) in titles and criteria of 2,244 municipal food awards (2013–23).
Failed: 0.5% of awards, 8 municipalities — requirements sit in tender documents, not notices (C3/C4).
Rule: use eForms green flags (2024+; 53 municipalities) for criteria treatments in Sweden.

## 2026-12-04 — Sweden H2 (eForms green flags → organic share) gate miscounted, then failed
Tried: placebo gate counting green-flagged municipalities from 2024–25 notices (53 → ratio 2.56) against a 2024-only plan.
Failed: with the plan's own 2024 window only 23 treated → ratio 1.82; the 2.56 mixed in outcome-year notices.
Rule: compute the gate on exactly the treatment definition written in the plan; H2 re-gated on Kolada 2026.

## 2026-12-04 — Italy certified-organic school canteens × catering competition: closed at the gate
Tried: GU annex lists of organic canteens by comune (2023: 211, 2024: 261 comuni parsed) × TED IT comune catering single bid (427 comuni).
Failed: 2023→2024 only 54 comuni switch treatment, 5 of them on any list; est. ratio <0.5. Organic share is set in the catering contract (C1).
Rule: Italian canteen outcomes are fixed by the tender spec; do not pursue as a delivered-outcome test.

## 2026-12-04 — Environmental award criteria in Swedish municipal food notices (legacy TED): treatment not visible
Tried: legacy green_crit flag on 2,244 mapped municipal food awards (2013–23) as a long-history H2 treatment.
Failed: 14 awards, 11 municipalities; 95% of notices carry no criteria text (lowest-price awards; requirements sit in specs).
Rule: Swedish criteria treatments only from eForms (2024+); H2 waits for Kolada 2026.

## 2026-12-04 — Second-country organic-share series (Denmark, Finland): none public
Tried: search for municipal organic food-purchase shares by year (DK: SKI Indkøbsdatasamarbejdet, Økologisk Landsforening; FI: Ruralia).
Failed: DK figures exist only in single-municipality reports (e.g. Copenhagen, Albertslund); FI only national/regional survey shares.
Rule: Sweden (Kolada U07514) is the only open municipal panel; breadth must come from other outcomes, not other Nordic food series.

## 2026-12-04 — Sweden gate (R18) built treatment from org nrs that TED lacks before 2017
Tried: R18 gate and R19 draft script mapped only 10-digit buyer org nrs to municipalities.
Failed: pre-2017 buyers are names ("lunds kommun|lund"): 2012–15 had 0–5 treated municipalities instead of 10–17; lead coded coverage start.
Rule: check identifier coverage by year before building a treatment; R18b (name matching) gives ratio 3.51.

## 2026-12-04 — eForms CVD vehicle counts cannot measure national target compliance
Tried: country × category clean/ZE shares from OPT-155/156 (2024–26) vs Directive 2019/1161 Annex targets (legislation.gov.uk text).
Failed: inconsistent reporting (ZE > clean in DNK; DEU service contracts report ~96k "vehicles"); FRA/ITA/POL nearly absent.
Rule: judge CVD bindingness on registrations or national CVD reports, not on eForms vehicle counts.

## 2026-12-04 — eForms winning vs lowest tender values carry national reporting conventions
Tried: pivotality (winner ≠ lowest tender) from BT-720 / BT-710 in single-lot awards, pooled (Jan–Apr 2024 prototype).
Failed: Spain reports winning values incl. VAT (932/2,005 at r = 1.21); DEU often winner < lowest. Raw "green 43% vs 64%" gap vanished within country × CPV × year (+3.6 pp, SE 5.8).
Rule: compare only within country × market or buyer; drop r < 1 and countries with VAT-inclusive winning values.

## 2026-12-04 — Connection-level ferry electrification from open Norwegian sources
Tried: vegvesen market overview (xlsx, PDF; embedded Power Pivot model), Kystdatahuset open API (AIS + ship registry), Havbase.
Failed: overview has contracts but no vessels/energy (model compressed, not decoded); the open ship registry has no propulsion/fuel field; Havbase unreachable.
Rule: connection × year energy/CO₂ needs Ferjedatabanken (Skyttel access request); municipal AIS passenger emissions give ratio only 1.2–3.

## 2026-12-04 — eForms award weights and tender values mix units and conventions
Tried: quality share = 100 − price weight; any lowest/winning pair; all countries (R23 first full run).
Failed: weights come as fractions or points; 'cost' counted as quality; CHE reports winning = lowest always; 26% of non-lowest rows had winner > highest tender.
Rule: normalise weights to shares, treat cost as price-like, require one result/one lowest, drop winner > highest and no-variation countries.

## 2026-12-04 — NaN join keys and name-vote geocoding silently corrupt a treatment
Tried: vessel register joined on coerced IMO; ferry endpoints mapped to municipalities by place-name votes (R24/R22).
Failed: pandas matched NaN IMOs to one electric vessel (15 connections falsely electrified); ~11 endpoints mapped to same-named places elsewhere.
Rule: drop NaN keys before merges; map locations by coordinates (point-in-polygon), never by name votes.

## 2026-12-04 — Re-tested questions the record had already closed (ICT, CVD)
Tried: R35/R38 re-ran California ICT (NTD) and EU CVD (Eurostat bus+coach) delivery tests after R21 and the CVD entry above had closed both.
Failed: same limits as before: ICT MDE 28–66 pp; CVD sign flips with the comparison set (−15.5 to −0.9 pp). No new information.
Rule: before any test, grep FAILURES.md and the R-ledger for the same data and question; a closed question needs new data of a different kind, not a re-slice.

## 2026-12-04 — Pre-specified valve test returned a near-constant variable
Tried: two blind coders coded legal "slack valves" (V1–V5) in 39 rules to test closed vs open valves (R35/R36).
Failed: 38/39 OPEN; H2 untestable. The rule's V1 (buyer-judged qualifier) is in almost every procurement law.
Rule: check the expected variance of a new coding variable on 5 cells before coding all; a near-universal property cannot discriminate.

## 2026-12-04 — Reviewer-driven reframing loop
Tried: seven headline framings in two days (v1 competition → v7 "often ask for what is already bought"), each patched to the last desk review using data already on disk.
Failed: three fresh-context desk reviews stayed at 15–30%; each patch exposed a new gap; derived tests (withdrawal p=0.30) were leftovers of earlier ones.
Rule: after three failed framings, stop and report (CLAUDE.md §8); reviewer suggestions pass the decidability and sentence filters before adoption.

## 2026-12-04 — Market spillover of procurement (lead-market) not decidable with open data
Tried: gate check of private-market spillover from Norway ferries, China Ten Cities and Japan GPA (literature plus data access).
Failed: Norway and Japan have one treated country; county-level Norway is grant-driven (ratio < 2); China needs paid registration data.
Rule: a lead-market test needs many treated jurisdictions with private/public buyer splits; check that before any work.

## 2026-12-04 — DEC CO2 fields hide heat-pump effects; gate noise underestimated
Tried: R41, PSDS-linked DEC buildings (222 treated), outcome DEC heating_co2 and total CO2, gate SE predicted 0.015–0.03.
Failed: DEC converts electricity at a fixed 0.55 kgCO2/kWh (all years), so total CO2 cannot fall with heat pumps; realised SE 0.06–0.11 (recipient clustering, heavy tails).
Rule: use DEC metered kWh with current factors; size gates with clustered SEs from a placebo run, not from residual SD alone.

## 2026-12-04 — Municipal electricity (SSB 10314) cannot isolate ferry chargers
Tried: R42, staggered DiD of log services electricity on electrified ferry contract starts (52 units, flat leads, RI p=0.005).
Failed: non-electrified re-tenders show the same +8% rise; GWh level effect −0.7 (SE 2.6) vs ~5–7 expected.
Rule: a municipal aggregate needs a specificity placebo and a level check before any log effect is read as a mechanism.

## 2026-12-04 — Policy-tracker ZIPs are not one-jurisdiction-one-firm
Tried: R44a took jurisdiction and firm from the ZIP file name on each Oxford CPM jurisdiction page.
Failed: multi-country firms' ZIPs appear on several pages (a French survey under Poland); one ZIP was a byte-identical copy; firm names vary across editions, so 12 surveys were silently dropped.
Rule: take jurisdiction and firm from each survey's own answers; deduplicate by file hash; log every drop.

## 2026-12-05 — Public-vs-private buyer test of the Clean Vehicles Directive: closed at the data gate
Tried: scouted open registrations by owner sector × fuel in 17 countries (DE, FR, SE, DK, NL, NO, UK, AT, ES, CH, FI, IE, IT, PL, BE, PT, CZ).
Failed: none has a public-sector holder category crossed with fuel before 2021 (KBA FZ 24: sector, no fuel; FZ 28: fuel, no sector; FR RSVERO: 2022+ only).
Rule: this design needs paid custom tables from statistical offices (KBA, Trafikanalys, SSB, DST, CBS); do not re-scout open portals.

## 2026-12-05 — Norway zero-emission vehicle requirement × municipal fleets (KOSTRA): closed at the gate
Tried: R46 gate on pre-rule years only (SSB 13227/14725, 339 municipalities; placebo slope of 2018–21 change on local headroom).
Failed: leased vehicles excluded, cars and vans not separable, 2023 carried forward, definition break in 2024 (+25% vehicles), median fleet 15; placebo SE 0.32, ratio ≈ 2 at best and a null could not be read.
Rule: do not test this rule on KOSTRA own-fleet counts; it needs DFØ's purchase reports under FOR-2022-12-20-2384 (not yet published).

## 2026-12-05 — Error propagation from a 15-tool sample excluded its own central value
Tried: pre-specified Jeffreys error rates from 15 random tools re-coded by an independent coder, flipped across all tools.
Failed: only 2 random tools had numeric = 1 and one differed, so the rate was 0.5; the range (0–0.33 Gt) excludes the central 0.37.
Rule: size a validation sample by the rarest code (aim for 20+ positives) before committing to propagate its error rates.

## 2026-12-05 — First-round baselines were not checked against rule dates
Tried: R45 verdicts took the earliest available compliance figure as the baseline (US 2008, Japan FY2001, UK 2007–09).
Failed: a source check showed these post-date the rules; under the pre-stated rule six instruments moved from "binds" to "no baseline".
Rule: record rule adoption and effective dates beside every baseline and reject any figure dated after adoption.

## 2026-12-05 — Italian waste re-tendering → recycling (ISPRA × EU awards): closed at the gate
Tried: R47 gate; 7,964 Italian refuse-collection notices matched to ISPRA municipal waste data 2010–2024; placebo-date event study.
Failed: only 695 municipalities matched (69% of buyers are companies, consortia or central bodies), 68% southern; placebo estimates are not centred on zero (+1.8 / −5.7 points); ratio about 1.1, and 0.4 for operator changes.
Rule: municipal waste designs need the national contract register (ANAC, not reachable here) to map contracts to municipalities; EU notices alone select too few.

## 2026-12-05 — French street-light switch-off × regulated-tariff eligibility: refuted by its placebo line
Tried: R49, pre-specified; 7,819 classifiable communes, 6–9 vs 10–19 employees (tariff line), Cerema satellite switch-off dates; gate passed on pre-2022 data.
Failed: fake line at 20 employees gives the same contrast (+7.1 vs +6.8 points), no jump near the line (+0.4, SE 2.5), first stage negative; switch-off simply rises with commune size.
Rule: a size-band contrast is not an eligibility test; require a local discontinuity and a placebo line before reading it, and never use post-response spending as a first stage.

## 2026-12-05 — France's 2017 pesticide ban for public bodies → stream concentrations: parked at the gate (question open)
Tried: R48 gate on pre-2016 data; sales register by product class, Hub'Eau glyphosate at 2,631 stations, urban-vs-rural placebo.
Failed: professional non-farm use was 268 t of 66,000 t in 2015 and had already fallen 68% since 2008 with no relative decline in urban streams (placebo +0.05 log, SE 0.04); expected effect ≈ 0.1–0.35 log vs detectable 0.11; no national list of early-adopter communes.
Rule: not dead; needs purchase data by buyer postcode (official files blocked here) and regional early-adopter lists; as it stands it can only show full compliance on a tiny base.

## 2026-12-05 — Lighting × contract-renewal timing from public notices: closed in the outcome-blind design phase
Tried: R50; 6,509 French electricity-supply awards (TED, eForms, DECP) to date each commune's contract renewal; outcome masked.
Failed: usable contract date for 2.9% of communes (0.3% of small ones), 36 communes in the "locked" cohort, unit price for 0.3% of awards; syndicates publish no member lists.
Rule: notices cannot assign a contract or price to small communes; measure realised price (spending ÷ metered kWh) or obtain syndicate member lists and price schedules from the syndicates.

## 2026-12-05 — Italian waste redesign: no open operator-by-municipality source; parked (question open)
Tried: scouting for operator, entrustment form/expiry and collection-system data covering all municipalities (ARERA, ISPRA, ANAC, ReOPEN, regional observatories).
Failed: ARERA's operator registry is login-only, ANAC's entrustment reports are blocked here, ReOPEN does not resolve, regional data are PDF snapshots; ISPRA has costs and aggregations but no operator.
Rule: needs a data request to ARERA or ANAC (or a browser download of ANAC's entrustment reports); note Lear/AGCM (June 2026) already ran a cross-section of 2,400 municipalities on tender vs no tender.

## 2026-12-05 — Lighting × realised electricity price: closed in the outcome-blind design phase; limit now treated as real
Tried: R51; price = commune electricity spending ÷ metered use (grid operators' open data, activity code 84).
Failed: code 84 covers only supply points above 36 kVA and public lighting is not a published category, so the ratio is not a price (median EUR 381/MWh vs tariff 128).
Rule: three designs (R49–R51) hit the same wall: commune-level electricity price or tariff status is not in open data. Do not try a fourth without supplier, syndicate or grid-operator data.

## 2026-12-05 — Street-light switch-off → night road casualties: closed after one redesign (precision)
Tried: R53 then R53b; national accident file 2014–2024 × satellite switch-off dates; placebo with dates shifted back four years.
Failed: first gate's bar (shuffling dates within the treated group) hid a +0.15 placebo; redesign removed the bias but the half-width is 0.22 log points (bar 0.10): 0.045 night injury accidents per commune-year.
Rule: a randomisation bar must permute treatment status, not dates within the treated group; and count events per unit before designing a rare-event test.

## 2026-12-05 — School-bus lottery → attendance and test scores: cannot be decided yet (question open)
Tried: R55 gate, pre-lottery years and random fake labels only; SEDA district scores, ED Data Express absenteeism.
Failed: detectable effect ±0.02 SD against a benchmark of 0.008–0.015 SD (awards replaced a median 16.7% of a fleet); no absenteeism file after 2022-23.
Rule: district averages cannot see a few buses; wait for 2023-24+ attendance, pool later lottery rounds, or use pupil- or route-level data.

## 2026-12-05 — Bus lottery demonstration effect (winners nearby → later adoption): closed after one redesign (precision)
Tried: R58 then R58b; recentred exposure to randomly drawn winners within 50 km; 917, 1,534, then 18,942 non-selected districts.
Failed: balance held, but precision allows only ±0.96 points per nearby winner; with 41 neighbours per winner that bounds spread at half the direct effect (bar: a quarter).
Rule: with a 4% base rate of later adoption, one lottery round cannot see neighbour effects; pool rounds or use adoption timing before retrying.

## 2026-12-05 — France: new treatment plants → downstream river quality: gate fails on a pre-trend (question open)
Tried: R57 gate; 2,050 plants ≥ 2,000 EH commissioned 2005–2021, Hub'Eau stations paired along HydroRIVERS; placebo four years before commissioning, pre-event data only.
Failed: downstream ammonium already rising before commissioning (+0.09 vs upstream, +0.04 vs later plants); 342 placeholder dates (2006-01-01); a 2024 ministry working paper already reports −26% at water-body level in one basin.
Rule: plants are replaced when failing, so commissioning dates are not exogenous; take timing from regulatory deadlines or recorded treatment-level changes, show leads, and bound the effect.

## 2026-12-05 — Poland: treatment-plant works → river quality: closed at the gate after one redesign
Tried: R60 (within-plant and across-plant) and R60b (comparison rivers matched on starting ammonium); programme files 2018–2024 × inspectorate river data 2016–2025; pre-works data only.
Failed: within-plant design has 19–33 plants (three-yearly sampling, shared stations); matched across-plant design keeps 76.8% of plants (bar 80%); placebo positive in both countries (+0.04 to +0.09).
Rule: treatment works follow river deterioration; do not use works dates as if exogenous, and check sampling frequency before planning a within-plant design.

## 2026-12-05 — France: 2006 sensitive-zone orders → rivers below newly bound plants: closed in review (twice)
Tried: R62 (newly bound vs other basins) and R62b (bound-not-compliant vs bound-compliant vs unbound, within basin); plant exports 2016–2024 × Hub'Eau stations; reviewed on counts before any river value was read.
Failed: zone orders cover whole basins (no within-basin comparison); deadline fields unstable across exports; after dropping stations shared between groups only 54 and 68 stations remain for the two bound groups (bar 100).
Rule: have the second agent count groups, stations and field stability before writing bars; four of five specifications this week had defects only a count could show.

## 2026-12-05 — School-bus lottery as a stand-alone paper: holds as a result, declined as an Article at desk
Tried: R64–R66; funding pool, small-district analysis, modelled carbon and published benefits, by-quarter series, New York records check, eleven repairs after a fresh desk review; every result re-created independently.
Failed: no sustainability outcome is measured (absenteeism published only to 2022–23; test scores under-powered, R55); the 2023 round needs the agency's award-table export; reviewer's odds Article 10%, Analysis 30%.
Rule: a randomised first stage on a delivery count is Analysis-grade at this journal; an Article needs a measured consequence or a second round, so check outcome-data vintage before promising one.

## 2026-12-05 — Lessons from the lottery repairs (errors of mine caught by checkers or review)
Tried: writing headline sentences and a parameter list from memory of the tables.
Failed: "three-fifths" was 52.6%; a 1.35 kWh/mile "source value" was my own midpoint; "federal outlay" was the award at selection; "mainly later federal rounds" held only for buses on order; "uniform across locale" depended on an unspecified test.
Rule: every number or adjective in a summary is copied from the result file with its key beside it, and any test in a plan names its statistic; have the reviewer check the summary against the files before it is shown.

## 2026-12-05 — Outcome data compiled from announcements: status lags and state-funded buses go missing
Tried: New York state voucher list against the adoption dataset by lottery arm (R64d), then Florida, Massachusetts and California records (R66).
Failed: three districts with completed state-funded buses absent; four with completed later-round buses still "ordered"; only New York supports the check (Florida's inventory is eighteen months older, the rest are totals); vintage coverage 44% against a bar of 50%, bracket kept.
Rule: report an announcement-based outcome on two readings (recorded as delivered; any stage) from the start, and do not call either a bound; a coverage bar that fails on the named field is not rescued by a broader field found afterwards.

## 2026-12-05 — 2023 school-bus lottery as a second round: closed at the gate
Tried: R68 Part B on the agency's award table (author-supplied) and the May 2024 waitlist; counts only, no outcome by arm.
Failed: the table lists current awards; of about 555 districts selected, 416 remain (378 original selections), so 24–31% of the selected arm is missing and unidentifiable; listed-priority selectees 147–167 against a bar of 200; a "bound" I specified was shown by the checker to be mechanical and was dropped.
Rule: an award table is not a selection list; before planning a replication on a programme's later round, check that the as-drawn selection is public, and never call an imputed-attrition contrast a bound.

## 2026-12-05 — Hand-edited summary: same class of error three times in one day
Tried: updating the lottery summary by hand after each new result (R66, R68).
Failed: levels from one sample beside differences from another; a cost using the old divisor; sensitivities quoted from plan text with no result file; "no bus to rural priority districts" when 15% of buses went to rural-flagged districts; a plan heading timed after its commit.
Rule: one generated table on one sample (R69) is the only source for summary numbers, and a line-by-line check against the files precedes any review; the check found 17 items even after the table existed.

## 2026-12-06 — Fuel-price reforms read in satellite nitrogen dioxide: closed on price data before any satellite file was opened
Tried: R74 (events: a 20% one-month rise in both local and dollar pump prices in a stable series) and R76 (exposure: a country's 2016–2018 pass-through of world oil prices), World Bank fuel price file, 144 countries, 2015–2025.
Failed: 21 usable gasoline events against 25 (three of them artefacts); pass-through is not a stable trait (split-half 0.43 against 0.6; predicts 2021–22 at 0.20 against 0.4; F 4.4 against 20); 66 importers against 70.
Rule: before designing on a "policy regime" exposure, test on the exposure data alone that it is reliable across sub-periods and predicts the later shock; and check event counts with the full rule (both currencies, stability) before believing a list of well-known reforms.

## 2026-12-06 — Open direction search, stage 1: three of five leads fell to prior work in one evening
Tried: thorough prior-work searches on five leads ranked from an unseeded 44-candidate search (ship-fuel sulphur limits, floodplain building, fuel reforms, targets ledger, gas flaring).
Failed: flaring (company pledges and asset-sale leakage done by two groups with commercial data); floodplain building (same two datasets, October 2026 anonymous deposit, 85 countries); sulphur (2025 satellite paper on coastal cities worldwide).
Rule: a global measurement that needs only one or two open datasets is made by others within months of the data appearing; search preprints and data deposits, not only journals, before any gate, and prefer questions whose difficulty is in the joining or reading, not in the download.

## 2026-12-06 — Targets that fell due: fails on open sources
Tried: R75; ten open sources (two hand-coded target files, annotated passages, pledge indicators, a policy database, restoration pledges, EU 2020 targets); 4,626 distinct targets, 1,319 due by 2025; scoreability decided from metadata only.
Failed: 367 scoreable against 400, 366 of them renewables; emission targets lack stated land-use scope (674), others are relative to projections or conditional; no independent series for efficiency, vehicle, forest or methane targets.
Rule: for a ledger paper, count scoreable units by type from metadata before any reading effort; if the only scoreable type is one another group has hand-coded, the lead is theirs.

## 2026-12-06 — Trade bans against partner-reported trade: 16 bans against a bar of 300
Tried: R77 stage A; WTO environmental database (static annexes only), Rotterdam import responses, Basel reports and Ban Amendment, Montreal and Minamata rosters; registers by plain request only.
Failed: the two registers with dated, coded prohibitions sit behind interactive exports; Rotterdam's 7,792 refusals have no entry-into-force date, product code or grounds field; treaty rosters state no prohibition.
Rule: verify that a register's export works by plain request, and read its field list, before writing a design on it; "the page opened" is not "the data are obtainable".

## 2026-12-06 — Trade-bans ledger on the WTO registers themselves (author-exported): 35 dated bans against 300
Tried: R78; WTO quantitative-restrictions register, 2,420 restrictions from 62 members, rules fixed before counting, counted directly.
Failed: 345 environmental prohibitions in all, but most carry a notification-period start, not an entry-into-force date; 35 have a real date in 2010–2020, from 16 actors; only 62 members notify at all.
Rule: a register of measures "in force" is not a register of when they began; check the date field's frequency table for notification-period artefacts before designing an event study on it.

## 2026-12-06 — How binding is climate law? Statute-level sample design stopped at review, before the main sample
Tried: R79 pilot (30 random laws from the reference database, two blind coders, six layers) and R80 (revised codebook, frozen main sample of 270); a second analyst reviewed R80 before any main-sample law was opened.
Failed: the pilot's "quantified" cases were two blending shares and two tax rates, no emission duty; a third of laws delegate their numbers to regulations, so the headline was built into the unit; two bars could not fail; raw agreement is uninformative when positives are one in six; coders are same-family models.
Rule: before coding legal texts, ask whether the property lives in the unit sampled (a statute) or in the system (statute plus regulations); size the double-coded set by the rarest code; and price the idea only after a reviewer has applied the codebook to the pilot's hard cases.
