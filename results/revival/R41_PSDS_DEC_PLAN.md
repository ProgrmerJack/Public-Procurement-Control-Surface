# R41 — PSDS boiler-replacement grants → metered heating emissions of English public buildings (plan, 2026-12-04)

Status: PLAN, not run. Gate checks done on held and open data; no outcome analysed.

## Question (answerable wrong)
Did buildings that received a Public Sector Decarbonisation Scheme (PSDS) project (Phases 1, 3a, 3b, 3c) reduce the
heating CO2 recorded in their annual Display Energy Certificates? The comparison is the same building's own trend
against non-recipient public buildings of the same property type and region. Effect sizes that would change a
sentence: ≤ −15% says binding specification plus capex delivers in a second country and sector; |effect| < 5% (CI
excludes −15%) says it does not.

## Inputs
* DECs, England, 2014–2026, held (`$ZD/uk_dec/certificates-20*.csv`, OGL).
  * Panel: UPRN × assessment year (`or_assessment_end_date`).
  * Outcome: log `heating_co2` (from metered thermal fuel). Secondary: `main_heating_fuel` switch away from gas;
    log `annual_thermal_fuel_usage` × floor area.
  * Placebo: log electric CO2, expected to rise or stay flat with heat pumps.
* PSDS project summaries (GOV.UK HTML, Phases 3a–3c) and Phase 1–2 recipient PDFs. Building names are matched to DEC
  address, postcode and local authority. Treatment year = the phase's delivery deadline: Phase 1 March 2022, 3a March
  2023, 3b March 2025 (multi-year: the final drawdown year), 3c March 2026.
* Matching rule, fixed before outcomes are viewed:
  * a name token match plus the same local authority;
  * a recipient with several buildings is matched only for buildings named in its summary;
  * unmatched projects are reported, not imputed.

## Method
* Staggered DiD with never-treated and not-yet-treated public buildings as controls. Estimators: Callaway–Sant'Anna
  (primary), Gardner two-stage and TWFE.
* Fixed effects: UPRN, and property type × year. Clustering by recipient organisation.
* Heavy tails (|residual| p99 = 1.8 log): pre-specified winsorising of log changes at the 1st and 99th percentiles,
  plus a median-regression check.

## Decidability (from held DECs)
* 23,533 English buildings with ≥ 6 annual DECs; 810 hospital buildings.
* Within-building residual SD of log heating CO2: 0.43 raw, 0.21 robust (MAD); hospitals 0.61 and 0.22.
* Expected matched treated buildings: 150–400.
* Effect: −15% to −35%. A partial heat-pump retrofit sits at the low end; a full boiler replacement can exceed −50%.
* Half-width: ~0.03–0.06 log. Ratio ≈ 2.4–12.
* Pass condition, checked before the outcome is opened: ≥ 150 matched treated buildings with ≥ 2 pre-years.
  Below that, stop.

## What would show the approach wrong
* Pre-trends (event-time leads) different from 0.
* The electric-CO2 placebo falling.
* Effects in buildings NOT named in a recipient's summary but owned by the same recipient (spillover or
  mis-assignment).

## Limits stated in advance
* PSDS is a grant with a low-carbon-heat requirement. The estimand is binding specification plus capex. It cannot
  separate the rule from the money.
* The UK "rule without money" arm is already closed at the gate (FAILURES 2026-12-04: DEC has no owner field;
  local-authority-level link ratios 0.9–1.1).
* The DESNZ PSDS evaluation plans a quasi-experimental impact analysis (Phase 1 impact evaluation, March 2025:
  "future stages … will draw upon granular project and buildings data"). As of 2026-12-04 none was found on GOV.UK
  (search API). Novelty must be re-checked before submission.

## Verification
* Re-derive the treated count by hand on 20 random matches.
* Fresh-context code review of the linkage and estimation (load-bearing).
* Reproduce one building's DEC series from the raw CSV.
