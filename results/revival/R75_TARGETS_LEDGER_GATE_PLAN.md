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
