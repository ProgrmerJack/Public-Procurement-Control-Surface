# R44 — Path 1 design (written 2026-12-04, commit 4f00122 at 15:44 UTC, 14 minutes before the first survey parse)

> **Status note (added with R45).** This is a dated design document, not a preregistration. The analysis it
> describes is a descriptive audit. Amendment A1 was made before any results; amendment A2 (product-scope
> weighting) was made after the first results and is post hoc. The survey-based scope coding and the firm-checkbox
> layers have been superseded by statute-text coding (R45_STATUTE_CODING_PROTOCOL.md), which was committed before
> any statute text was retrieved.

Question: what share of the greenhouse-gas emissions embodied in public procurement is covered by climate-procurement
rules:
* on paper;
* with requirements that bind (not merely allowed);
* with numeric, checkable thresholds;

and for what share is it unknowable whether the rule exceeds existing practice?

## Stage 2 — legal audit of the Oxford Climate Policy Monitor 2026 procurement tools
* **Frame:** every survey whose Q5 marks the "Public procurement" domain, in the law-firm ZIPs on all 39 CPM
  jurisdiction pages (downloaded 2026-12-04). Türkiye lists 4 tools but no ZIP, so it is reported as missing, not
  imputed.
* **Unit:** tool × law firm. Tools are matched across firms within a jurisdiction by normalised name. Unmatched
  names stay separate tools.
* **Variables, from the survey's own answer columns:**
  * `applies_mandatory`: any "Mandatory" in Q3.1.7–3.1.12 (targeted public entities);
  * `env_required`: any "Required" in Q3.18 (targets), Q3.29 (life-cycle costing), Q3.31 (tender-stage criteria),
    Q3.35 (supplier qualifications), Q3.37 (technical specifications), or Q3.39 = Required (contract performance);
  * `numeric`: any "Required" in Q3.18.1–3.18.6 (minimum % of tenders, number of criteria, % of spend, carbon
    ceiling, fossil-energy reduction, certified products) or Q3.37.4 (emissions cap);
  * `optout` (Q3.6.2), `sanction_any` (Q3.8.1–3.8.7, 3.8.10), `implemented` (Q3.10.2), `enforced` (Q3.12.2);
  * tiers: national, regional, local, sectoral actors; ISIC sections from Q3.3.
* **Checkbox inflation:** `applies_mandatory` = 1 but `env_required` = 0, i.e. a mandatory-looking tool with no
  required environmental content.
* **Narrative check:** for tools where some firm marks `env_required` = 1, two blind model coders read the narrative
  answers (Q6, Q3.21, Q3.32, Q3.38, Q3.40). They answer one question: does the quoted provision impose a
  requirement that a buyer must apply in a purchase, or only permit or recommend one? This is reported as
  narrative-confirmed binding. They are model coders, and this is disclosed.
* **Inter-firm agreement:** per variable, among tools coded by ≥ 2 firms. Report the percentage agreement and
  Krippendorff's α (nominal). Tool-level value: the majority across firms; a tie counts as 1 for the upper scenario
  and 0 for the lower.

## Stage 1 — procurement emissions denominator
* **MRIO:** EXIOBASE 3.9.6 (2022, ixi), government final-consumption column. Plus public gross fixed capital
  formation, as GFCF × public share from IMF ICSD (general government investment / total investment).
  * Lower bound: igov / itot.
  * Upper bound: (igov + PPP) / itot.
* **Coverage:** the 44 EXIOBASE countries are resolved individually. Jurisdictions inside the RoW regions are
  reported as unresolved, not imputed. GLORIA (160 countries) needs an IELab account, so it is a to-do for the
  author.
* **No double counting:** the EU is counted once at Member-State level, with national tools applied to that
  Member State only. California is counted within the USA, as a sub-national share by state GDP share; this
  share is assumed and is flagged as such.

## Linking: carbon-weighted coverage, three scenarios
* For each jurisdiction, the procurement emissions by ISIC section of the supplying sector are matched to the tool's
  covered sections (Q3.3) and tiers. The sub-national share uses the jurisdiction's own data where available.
  Otherwise it is assumed at 50% (OECD average) and flagged.
* Scenarios:
  * **Lower:** a tool counts only for the sections it marks and the tiers marked "Mandatory";
  * **Central:** marked sections, any tier marked "Mandatory" covers all public buyers of that government level;
  * **Upper:** an umbrella tool with no sector marks counts for all sections.
* Coverage layers, each in the three scenarios:
  * paper (any in-force tool);
  * `applies_mandatory`;
  * `env_required`;
  * `numeric`;
  * narrative-confirmed binding.
* **Unknowable share Z:** emissions covered by a `numeric` tool for which no public pre-rule baseline exists
  (atlas rule, R33). It is reported as its own band, never imputed.

## Not claimed
* Coverage is not delivery. Delivery evidence enters only as the existing case illustrations: R19 null, R41
  heating-fuel effect with undecided total CO2, R25 modelled ferry effect, R42 failed metered check.

## Amendment A1 (2026-12-04, before any linking was run)
* CPM Q3.3 sectors describe the targeted *purchasing entities* (e.g. utilities buyers fall under a separate
  ordinance in Germany), not the products bought. Linking by supplying ISIC sector is therefore dropped.
* Coverage is linked by government tier:
  * a national-tier tool covers central-government procurement emissions;
  * regional and local tiers cover sub-national procurement emissions.
* The sub-national share is the jurisdiction's sub-national share of general-government expenditure where an open
  source gives it. Otherwise 50% (OECD average), flagged as assumed.
* Sector marks are used only as an exclusion in the lower scenario: buyers in defence, utilities or transport marked
  "not applicable" remove that share, using the COFOG function share where available.
* Stage 1 public GFCF share: IMF ICSD, mean 2015–2019 (latest available), applied to EXIOBASE 2022. This assumes the
  share is stable from 2019 to 2022, which is flagged.

## Amendment A2 (2026-12-04, POST-HOC: found on inspecting the first coverage run)
* Defect: the first linking run counted a jurisdiction-tier's whole procurement footprint as covered whenever one
  numeric (or required) rule existed, e.g. all EU procurement under the clean-vehicles directive. That overstates
  coverage. Both versions are reported.
* Correction:
  * Coverage at the env_required and numeric layers is weighted by each rule's product scope.
  * Procurement emissions are decomposed by an exact first-tier unrolling of m.y: public-service output sectors
    (public administration, education, health) contribute their direct emissions; every other sector contributes
    the full footprint of what it sells, whether to the public sectors or directly to government final demand.
  * Product groups:
    * vehicles and fuel (EXIOBASE industries 56, 90, 91, 114, 115);
    * electricity and heat (95–110);
    * construction and materials (67–72, 112, 113);
    * equipment (84–89, 92);
    * food (0–16, 34–45, 118);
    * public-sector direct emissions (135–137 own emissions: mostly heating and fleet fuel combustion);
    * other.
  * Tool scope codes (single coder; flagged; table in r44d):
    * vehicles;
    * buildings and energy;
    * construction materials;
    * broad (targets over all purchases, e.g. "% of contracts with green criteria").
  * Scenarios for the weighting:
    * **lower:** product-specific scopes only; broad = 0; public-sector direct emissions not counted;
    * **central:** broad = equipment + food; vehicles and buildings scopes take half of public-sector direct
      emissions each;
    * **upper:** broad = all groups; vehicles and buildings scopes take all public-sector direct emissions.
