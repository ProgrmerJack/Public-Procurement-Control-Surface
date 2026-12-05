# R45: Statute-text coding protocol

Committed before any statute is retrieved or coded. The git commit holding this file is the timestamp.

## Why
A fresh desk review (memo, R44 desk review) found that the R44 coverage range comes from analyst choices.

A one-at-a-time diagnosis on the ICIO central case (R45a) shows where the width comes from:

| Choice | Numeric coverage | Required coverage |
|---|---|---|
| Central case | 16.8 | 21.2 |
| Valuation of the "broad" product scope | 13.8–42.9 | 15.5–67.1 |
| Firm-majority threshold | 8.5–17.5 | — |
| Every other choice | within ±3 points | within ±3 points |

All figures are % of assessed emissions.

The two drivers have the same root:
* product scope was coded from tool titles and survey descriptions;
* binding and numeric status came from law-firm checkboxes, on which firms barely agree (α = 0.14 for
  env_required).

R45 replaces both with codes read from each instrument's own legal text.

## Frame and reference date
* **Frame:** every tool in the Oxford CPM 2025/2026 procurement surveys (107 tools;
  `research_notes/R45 statute coding/frame.csv`). China is coded separately (R44 China supplement).
* **Reference date:** 31 December 2025. A tool revoked, rescinded, paused or not yet in force on that date is
  coded as not in force (`in_force_ref = 0`), whatever the survey says. Its revocation instrument and date are
  recorded.

## Unit and source
* **Unit:** one tool.
* **Source:** the primary legal or official text of the tool, retrieved from an official site. That means an
  official gazette, legislation portal, ministry or agency page, EUR-Lex, eCFR, or Federal Register.
* **Secondary text:** law-firm summaries and news are used only to find the primary text. Never use them as the
  basis for a code.
* **No text found:** code `text_found = 0` and leave the other codes blank. These tools go to an "unverified"
  band. They are not imputed.

## Codes per tool (coder records a verbatim quote and article/section number for every 1)
1. **`in_force_ref`** (1/0): in force on 2025-12-31.
2. **`binding_on_buyers`** (1/0): the text obliges public buyers. Look for "shall/must" or a binding regulation or
   decree. Guidance, strategies, roadmaps, "may", "should" and "encourage" all count as 0.
3. **`env_requirement`** (1/0): the text obliges buyers to apply an environmental criterion, specification,
   minimum standard or quantified target to purchases of named products or services. A duty only to "consider",
   "take into account" or "promote" environmental aspects counts as 0. So does a permission to use criteria.
4. **`numeric`** (1/0): an `env_requirement` that includes a quantified threshold buyers must meet. Examples: a
   minimum share of purchases; an energy class or efficiency level; a CO2/GWP limit; a renewable share; a
   minimum number or weight of criteria.
5. **`scope_groups`**: the product groups to which the binding environmental requirement applies. Use these
   groups, separated by semicolons:
   * `vehicles` (vehicles and their fuel);
   * `energy` (purchased electricity and heat);
   * `buildings_ops` (energy performance and operation of public buildings, including their heating fuel);
   * `construction` (works, construction materials such as cement, steel, asphalt and glass);
   * `equipment` (ICT, appliances, lighting, furniture and other manufactured goods);
   * `food` (food and catering);
   * `other` (cleaning, textiles, paper and other services);
   * `all` (only if the requirement explicitly binds every purchase of every product type).

   Name a group only if the text, or a binding annex or catalogue it incorporates, names products in that group.
   Example: a law requiring the use of ministerial criteria wherever criteria exist covers exactly the
   categories with adopted criteria, and those categories are listed. Code scope for codes 3 and 4 separately
   (`scope_env`, `scope_numeric`).
6. **`tiers`**: the buyers to which the text applies. One of `central` (national or federal government bodies),
   `subnational` (regional or local authorities), `both`, or `sectoral` (named sectors only, for example
   utilities).

Every code of 1 carries the following:
* `quote_*`: a verbatim excerpt of at most 60 words, in the original language, with an English translation if the
  original is not English;
* `article_*`: the article or section number;
* `url`: the source.

## Coders, blinding, adjudication
* **Coder A:** retrieves the text, saves the relevant verbatim articles to
  `research_notes/R45 statute coding/excerpts/<tool_id>.md`, and codes the tool into `coderA_<batch>.csv`. The
  saved articles must include, besides the provisions coded 1:
  * the scope-of-application article;
  * the obligation article;
  * any annex list of products.
* **Coder B:** codes the tool from the excerpt file, and may also read the URLs listed in it. Coder B never sees
  the coder A CSV, the survey checkboxes, or any earlier R44 code.
* **Model coders:** both coders are model coders, and this is disclosed. Human validation is described below.
* **Agreement:** per code, report percentage agreement and Cohen's κ. For `scope_*`, report agreement on each
  group indicator.
* **Adjudication:** the author resolves every disagreement against the saved text and records a one-line reason
  in `r45_statute_codes_adjudicated.csv`.
* **Pre-specified bounds:** the coder interval is not a scenario. It is computed from the codes as follows:
  * lower bound: a 1 only where both coders gave 1;
  * upper bound: a 1 where either coder gave 1;
  * central value: the adjudicated codes.

## Human validation (pre-specified; carried out by the author, not by a model)
* **Sample:** a random sample (seed 45) of 30 tools, stratified by batch. Plus the 10 tools carrying the most
  adjudicated numeric coverage.
* **Coding:** coded by the author from the excerpt files, blind to the model codes, on the sheet
  `R45_HUMAN_VALIDATION_SHEET.csv`.
* **Reporting:** κ between the human and the adjudicated codes. Until the sheet is filled, results are labelled
  "model-coded, human validation pending".

## Coverage computation (R45b)
* **Rule:** a (region, tier, product group) cell is covered at a layer if at least one tool has all three of:
  * in force at the reference date;
  * the layer's code set to 1;
  * the group in its scope.
* **Layers:**
  * paper: any tool listed in CPM;
  * binding: `binding_on_buyers`;
  * env requirement;
  * numeric.
* **Mapping from groups to MRIO product groups:**
  * vehicles → vehicles_fuel;
  * energy → elec_heat;
  * buildings_ops → elec_heat plus the building share of public-sector direct emissions;
  * construction → construction;
  * equipment → equipment;
  * food → food;
  * other → other;
  * all → every group.
* **Public-sector direct emissions:**
  * the vehicles group brings the fleet share of public-sector direct emissions;
  * buildings_ops brings the building share.
  * Central split 0.5/0.5. Sensitivities: 0.3/0.7 and 0.7/0.3.
* **MRIO:** OECD ICIO 2025 (2022) is primary. EXIOBASE 3.9.6 is a sensitivity.
* **Remaining stated uncertainties, each reported separately with one source per row; corners are not stacked:**
  * coder interval;
  * MRIO;
  * public-direct split;
  * sub-national split fallback;
  * China green-building-materials fraction;
  * public-investment boundary.
* **Survey comparison:** the R44 survey-based layers are reported only as a tracker-versus-statute comparison.

## What is exploratory
* **Before any results were computed (R44, commit 4f00122, 2026-12-04 15:44 UTC):**
  * the R44 design;
  * amendment A1.
* **Post hoc (commit 105a3ce):** amendment A2, product-scope weighting.
* **Previously used R44 data:** this protocol is written after the R44 results were seen. It is not a
  preregistration of a hypothesis test. Its purpose is to fix the coding rules and the reported bounds before
  the statute texts are read.
* **Description in the paper:** a descriptive audit (Analysis), with the dated design and amendments disclosed.

## Amendment 1 (2026-12-05; written after the R45 results and a desk review, before any step below was run)
Post hoc. It answers the review points that coder B read excerpts chosen by coder A, and that China sat outside
this protocol. Nothing below changes the R45 codes already reported.

### Coder C: independent retrieval
* **Who:** a third model coder. It finds and reads the primary text itself and follows the coder A rules. It sees
  only this protocol and `frame.csv`. It never opens the excerpt files, the coder A or B files, the adjudicated
  codes, the baselines or the memo.
* **Sample (25 tools), fixed here:** the 10 "top numeric" tools on `R45_HUMAN_VALIDATION_SHEET.csv`, plus the
  1st, 3rd, 5th, … 29th of that sheet's 30 "random" rows in sheet order.
* **Files:** `research_notes/R45 statute coding/coderC_independent.csv` and `excerptsC/`.
* **Reporting:** percentage agreement and Cohen's κ between coder C and the adjudicated codes, per code, for the
  15 random tools and the 10 top tools separately, whatever they show. Adjudicated codes are not changed on the
  strength of coder C; any tool where C differs is listed with both readings.
* **Propagation into the funnel:** from the 15 random tools, the two error rates of each code (C = 1 where the
  adjudicated code is 0, and C = 0 where it is 1) get Jeffreys Beta posteriors. In 2,000 draws, every tool's
  adjudicated codes are flipped with those probabilities, keeping the nesting binding ≥ environmental ≥ numeric,
  and coverage is recomputed (ICIO, central settings). The 2.5–97.5 percentile range is reported beside the
  coder A/B interval. When the human sheet is filled, the same calculation is repeated with the human codes.

### China under this protocol
* **Frame:** the instruments identified in the R44 China supplement
  (`research_notes/China green public procurement statutes/`), one tool per instrument, listed in
  `research_notes/R45 statute coding/frame_china.csv` before coding.
* **Coding:** coder A (retrieval from official sites, excerpts saved) and coder B (from the excerpts), as above;
  adjudication by the same rule; files `coderA_CN.csv`, `coderB_B_CN.csv`.
* **Coverage:** China enters `r45b` through the same cell rule as every other jurisdiction. One adjustment stays
  and is stated: an instrument that applies only in named pilot cities covers the pilot cities' share of
  sub-national spending (R44g fraction), not all of sub-national China.
* **Reporting:** every funnel layer is reported with and without China.

### Last layer as a range
The "numeric threshold above pre-rule practice" layer is reported as three nested values, not one: rules with a
"binds" verdict; plus "partly"; plus rules with no baseline found ("unknown"). Rules judged slack are outside
all three.

### The 14 tools with no text found (count corrected from 13 on 2026-12-05; the frame has 14)
Bounded, not imputed: the funnel is recomputed with all 14 coded 0 at every layer (the reported case) and with
all 14 coded as the law-firm majority coded them in the surveys.

### Verdict rule for "above pre-rule practice" (added 2026-12-05, before the baselines are re-sourced)
Written after the first baselines were seen, so it is post hoc; it is fixed here before any figure is re-sourced.
* **Baseline:** the share of the covered public purchases that already met the rule's numeric threshold in the
  last year with data before the rule was adopted. A whole-market share may stand in for public purchases; it is
  then flagged "market proxy".
* **Accepted sources:** official statistics, government or audit reports, peer-reviewed studies, and statistics
  published directly by an industry body. Trade press, search-engine summaries and third-party aggregators are
  not accepted; a rule left with only those is "unknown".
* **Verdict per tool and product group**, with r = baseline ÷ required share:
  * binds: r ≤ 0.75 for the whole group named;
  * partly: 0.75 < r < 1, or the rule binds for only part of the group, or its threshold is defined to follow the
    market (for example "top label class" lists that are revised with the market);
  * slack: r ≥ 1;
  * unknown: no accepted pre-rule figure.
* **Sensitivity:** thresholds 0.5 and 0.9 in place of 0.75.
* **Record per row:** the figure, its year, a verbatim quote of at most 40 words, the document and page, the URL,
  and whether it is public purchases or a market proxy.

### Monitored-compliance layer (added 2026-12-05, before any compliance figure is collected)
A sixth funnel layer, below "numeric threshold above pre-rule practice". It is descriptive: it reports what
official monitoring says, and makes no causal claim.
* **Rows:** every tool × product group with a "binds" or "partly" verdict.
* **Figure sought:** the share of covered public purchases that met the rule's numeric threshold in the most
  recent monitored period after the rule took effect, from the body the rule charges with monitoring, a national
  audit office, an official statistical office, or a peer-reviewed study. Same source rule as the baselines.
* **Status per row:**
  * met: monitored share ≥ required share;
  * part-met: monitored share above the baseline but below the requirement (the share of the gap closed is
    reported: (monitored − baseline) ÷ (required − baseline));
  * not moved: monitored share ≤ baseline;
  * unmonitored: no accepted post-rule figure found after searching the monitoring body's publications.
* **Reported:** Gt in each status (ICIO, central codes), with "unmonitored" shown as its own segment; and the
  list of rows with their figures, years and quotes. A rule that took effect less than 12 months before the
  reference date is "too recent" and shown separately.

### Correction to the monitored-compliance statuses (2026-12-05, post hoc, after a desk review of the first results)
The first run coded Germany's federal administration "met" although its report gives no shares, and Italy
"part-met" on a measure looser than the rule ("applied at least in part"). Neither satisfies the definitions
above. A sixth status is added for such rows, shown as its own segment: **reported, not comparable** (official
monitoring exists but does not report the rule's own measure). Precedence: met > part-met > not moved > reported,
not comparable > unmonitored > too recent.

### Clarification of "before the rule was adopted" (2026-12-05, post hoc, after the source check of baseline dates)
The verdict rule did not say whether "the rule" is the listed instrument or the requirement it carries. One reading
is now applied to every row: **the baseline must predate the first binding version of the same numeric
requirement.** A figure measured under an earlier mandatory version is compliance with that version, not pre-rule
practice, and the row is "no baseline found". Consequences, all applied together:
* UK recycled paper (figure from 2007–09, after the 2003 mandatory standard): partly → no baseline found.
* China's energy-saving list (figure from 2018, after the 2007 mandatory list): partly → no baseline found.
* Italy's minimum criteria (figure from 2015, before the first mandate of 2016): unchanged.
* EU public-building renovation: the requirement to renovate to nearly-zero-energy standard is new for both tiers,
  and the 0.2% a year figure is on that metric, so "binds" now applies to central government too (it was "partly"
  on the strength of a predecessor rule with a lower standard).
