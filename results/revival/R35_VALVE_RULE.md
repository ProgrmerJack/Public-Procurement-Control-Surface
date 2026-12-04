# Slack-valve coding rule and test (pre-specified 2026-12-04, before any new delivery measurement)

Purpose: decide, for each of the 39 adjudicated atlas cells, whether the requirement as legally in force left an
**open valve**. An open valve is a route by which a buyer could avoid changing a purchase while still being treated as
compliant. The rule is fixed here and committed before the coders see any delivery measure. The coders are two
independent blind coders who see only instrument, jurisdiction, sector, effective date and requirement. They do not
see the ex-ante share, class or delivery.

## Coding rule
A cell is **OPEN** if the requirement's own legal text, its implementing act or guidance, or a later legal act in
force during the first three years of application contains at least one of the following:
- V1 **Buyer-judged qualifier.** The requirement applies only "where cost-effective", "economically feasible",
  "technically suitable", "subject to sufficient competition" or similar, and the buyer applies the test without
  external approval.
- V2 **Alternative compliance.** Another route counts as compliance, for example specification clauses instead of
  award weighting, or credits for vehicles that are not zero-emission.
- V3 **Aggregation.** The target is met on average across buyers, contracts or a whole fleet or country, so an
  individual purchase need not comply. Banked or traded credits count.
- V4 **Deferral or suspension.** The obligation was postponed or suspended before or within three years of its start.
- V5 **Self-definition.** The covered buyer or member state defines the standard, the limit or the compliant set.

A cell is **CLOSED** if none of V1–V5 applies. Narrow exemptions that are case-by-case, documented and approved by
an authority other than the buyer do not open a valve, for example a waiver granted by a central agency for a named
vehicle class with no compliant model.

Each coder records OPEN/CLOSED, the valve types, a verbatim quote, the source URL and a confidence level. If no legal
text can be found, the coder records UNKNOWN, which is excluded from the test.

## Adjudication
Disagreements are settled by the quoted text against V1–V5 alone, and the reason is recorded. The adjudicator does
not consult delivery measures. The adjudicated codes are committed before the test is run.

## Pre-specified test
- Outcome: the delivered change in the required quantity, expressed as the share of ex-ante headroom closed beyond
  the counterfactual: (delivered change in percentage points) / (100 × (1 − ex-ante attainment)). The counterfactual
  is a comparison group where one exists and the before–after change otherwise, flagged as such.
- H1 (slack): among measured cells, the headroom closed does not depend on attainment beyond the mechanical bound.
  Slack cells close no more of their (small) headroom than binding cells.
- H2 (valve): among BINDING cells with measured delivery, CLOSED cells close a larger share of headroom than OPEN
  cells. Report the difference in medians and an exact permutation p-value over the valve labels (one-sided, because
  the direction is predicted).
- If H2 fails or the number of cells is too small to tell (fewer than 3 cells in either group), valves are demoted to
  the Discussion and the thesis is stated without them.

## Amendment A1 (2026-12-04, before any new delivery measure is computed): headroom units
- Headroom is measured in the units of the required quantity: headroom = target level − pre-rule level, in
  percentage points.
- For per-purchase requirements (every purchase must comply, target 100%), this equals 100 × (1 − ex-ante
  attainment), as stated above.
- For quota cells (a target share T across purchases), it equals T − baseline. Here the formula above, applied to
  attainment = baseline/T, would rescale the result by T/100, so this amendment replaces it.
- Cells whose baseline already meets the target have no headroom. For them the delivered change beyond the
  counterfactual is reported in percentage points, and H1 predicts that it is about 0.
