# R75: national targets that fell due. Data gate (plan written 2026-12-05 before any download)

## Sentence the paper would fill
"Of N quantified national climate, energy and forest targets with a deadline of 2025 or earlier, in M countries,
X% were met on independent data; delivery differs by target type, legal status and income."

## What this gate decides
Whether enough dated, quantified targets can be assembled from sources that open normally, across enough target
types, with an independent outcome series for each. **No target is scored as met or missed at this stage.**

## Sources to count (each must open normally; no account, no form)
1. The open hand-coded dataset of national renewable targets (third version; about 900 rows, 183 countries).
2. The open annotated target passages and the open stocktake text set from the climate-policy document project
   (the full corpus needs an account and is not used).
3. Structured indicators of national pledges from the open climate-data platform's interface.
4. Any of these that open: the public climate policy database's bulk file; the net-zero tracker's interim targets;
   forest restoration pledge lists; official European 2020 national targets for renewables and efficiency.
For each source: licence as stated; rows; countries; fields present (value, unit, metric, deadline year, base
year, legal status, source document).

## Counts
* Targets with a numeric value, a metric, a country and a deadline of 2025 or earlier, by type: renewables
  (share, capacity, generation), emissions, energy efficiency or intensity, coal or fossil phase-down, vehicles,
  methane or flaring, forests and restoration, other.
* For each type: whether an independent outcome series exists openly for the country and year (emissions from a
  third-party historical dataset, not self-reports; electricity from an independent tracker; forests from a
  satellite product's country statistics). A target is **scoreable** if its metric can be computed from such a
  series without a judgement call. Scoreable counts are reported by type; the share met is not computed.
* For the text-only source: a random sample of 200 annotated target passages is read; for each, whether it states
  a number, a metric and a deadline, and whether the deadline is 2025 or earlier; the count in the full set is
  projected from the sample with an interval.
* Overlap between sources (the same target counted twice) is estimated and removed.
* Legal status and country income group available for how many.

## Bars, fixed now
* **Pass:** at least 600 scoreable targets in at least 100 countries, with at least 200 outside renewables and at
  least 4 types holding 50 or more each.
* **Marginal:** at least 400 scoreable, but more than 80% renewables. That would be a paper on renewable targets
  alone, where the group that built that dataset is ahead; it is not pursued in that form.
* **Fail:** fewer than 400 scoreable.

## What would close what
* A fail closes the design on open sources, not the question: the fuller corpus needs an account, which would be
  the author's decision.
* A marginal result closes the cross-domain claim and leaves a narrower one that I would not pursue.

## Limits known in advance
Targets revised before their deadline, conditional targets, base-year ambiguity, and targets set at or above past
trend all need rules in the scoring plan; they are counted here where the fields allow and otherwise noted.

## Amendment after review by a second analyst (2026-12-05, before any download). This section governs where it differs from the text above.
The review found that the country bar could not fail (the renewables file alone covers more than 100 countries),
that rows rather than distinct targets would be counted, that "scoreable without a judgement call" would in
practice be judged by looking at outcomes, that a sample of 200 passages cannot support a projection, and that the
pass, marginal and fail rules left gaps.

**Scoreable, decided from metadata only.** A target is scoreable when all of these are filled from the source:
country; metric from a fixed list; unit; direction; value; comparator (absolute level, or relative to a stated
base year); base year where relative; one target year; scope where it matters (which gases and whether land use is
included; electricity or final energy; which technologies and whether hydropower counts; sales or stock and which
vehicles; capacity or generation); and when an independent outcome series has a non-missing entry for that country
in the target year (and base year), **established from a coverage table of which country-years each series holds,
without opening any outcome value.** Targets relative to a business-as-usual projection, conditional targets, and
restoration areas (no independent series) are counted but are not scoreable.

**Unit of count.** Distinct country, metric, target year and value combinations, after matching across sources.
Types are assigned by a fixed precedence from the metric field; "other" does not count toward the type bar.

**Passages.** Every annotated target passage is read, not a sample; a passage contributes a target only when all
fields above are stated in it.

**Deadlines.** Counts are given for target years up to 2023, 2024 and 2025 separately, because several outcome
series do not yet reach 2025.

**Decision table (replaces the bars above; every case falls in exactly one row).**
| Scoreable distinct targets | Outside renewables | Types with 50 or more | Countries with a non-renewable target | Outcome |
|---|---|---|---|---|
| 600 or more | 200 or more | 4 or more | 40 or more | **Pass** |
| 400 or more | any other combination | | | **Narrow**: a paper mostly on renewable targets, where the dataset's authors are ahead; not pursued in this form. The redesign needs the account-gated document corpus, which is the author's decision |
| under 400 | | | | **Fail** |

**Legal status.** If legal status is known for fewer than 70% of scoreable targets, the split by legal status is
removed from the sentence.

## Gate result (`results/revival/r75_targets_ledger_gate.json`, `r75_targets_counted.csv`; 2026-12-06). No target was scored; no outcome value was opened.
* **Fail: 367 scoreable distinct targets against a floor of 400**, of which 366 are renewables and 1 is not (one
  coal phase-out date). 135 countries. Types with 50 or more: 1.
* What was assembled: 4,626 distinct targets from ten open sources, of which 1,319 have a deadline of 2025 or
  earlier. A second hand-coded global file from the same group as the renewables file turned up (719 climate
  targets, 189 countries).
* Why so few are scoreable among those due by 2025: scope not stated, mostly emission targets that do not say
  whether land use is included (674); relative to a business-as-usual projection (109); conditional (82); no
  independent series for the metric, covering efficiency, vehicles, forests and methane (about 130); no
  country-year coverage (73).
* Sensitivity, not the rule: counting the dataset's stated gas coverage as sufficient scope gives 540 scoreable, 135
  outside renewables, in 64 countries, with 2 types at 50 or more. That is the "narrow" row, still not a pass.
* Incomplete: 527 of 1,026 flagged passages were read before a usage limit; the 527 added a net two scoreable
  targets, so the unread half cannot close the gap. Country labels in the passage set are wrong for many passages.
* Legal status is known for 6% of scoreable targets; that split could not have been made.
* **Decision: closed on open sources.** I do not loosen the scope rule after seeing the count.
* **Diagnosis.** The question is sound and the material is not empty: 1,319 dated targets have fallen due. But on
  open sources the ledger is renewables plus emission pledges, and both of those are hand-coded by one group that
  has presented work on about 150 countries and is ahead with better data; the 2020 emission pledges are already
  evaluated. What would be new, the other target types, is thin in open sources (about 130 targets in the half of
  the passages read) and mostly lacks an independent outcome series. A real cross-domain ledger needs the full
  document corpus, which requires an account, and a reading effort of thousands of documents; that is the author's
  decision and would still face that group.
