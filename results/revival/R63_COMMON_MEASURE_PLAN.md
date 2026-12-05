# R63: one measure for the zero-emission fleet cases (plan; written 2026-12-05 before the table is built)

Purpose: put the project's cases of public buying of zero-emission vehicles and vessels on one measure, from results
already stored. No new estimate is made. Every stored number is re-run from its script and must reproduce before it
enters the table; a number that does not reproduce is left out and the reason recorded.

## The measure
For each case, on the outcome the instrument itself targets (a share of purchases, of fleet or of energy):
* **Headroom** = required or intended share − the share the comparison shows without the instrument.
* **Delivered** = share with the instrument − share without it, from the case's own design.
* **Share of headroom closed** = delivered ÷ headroom, with the interval implied by the case's own standard error
  or range. Where a case has no credible comparison, it is shown hollow and excluded from any summary.
The definitions used in the earlier headroom figure (scripts r35–r39) are kept unchanged for the cases already
there; the school-bus lottery is added with: required share 100% of selected districts with at least one bus in
service; without the instrument = non-selected prioritised districts (8.0%); with = selected (84.0%).

## Cases and their grade
| Case | Instrument | Design | Grade |
|---|---|---|---|
| US school buses 2022 (R54b) | subsidy by lottery | randomised | A |
| Norwegian ferries (R25–R31) | requirement in tenders | staggered contract dates, six estimators | B (outcome for tonnes is modelled) |
| US federal fleet (R28) | executive order, imposed then revoked | before, during, after; market share alongside | C (no comparison group) |
| EU Clean Vehicles Directive, buses (R38) | minimum shares | against non-EU countries; sign depends on the set | slack case |
| California state fleet (R35) | purchase requirement | against pre-rule trend | slack case |
| Connecticut and Maryland transit buses (R35/R39) | purchase rules, later repealed or replaced | against comparison agencies | as stored |

## Output
`results/revival/r63_common_measure.json` (one row per case: outcome, headroom, delivered, share closed, interval,
design, grade, source file, reproduced yes/no) and one figure, delivered change against headroom with the
full-compliance diagonal, cases marked by grade. Tonnes are reported in a separate column and labelled measured or
modelled.

## What is not claimed
No pooled effect across cases. No tonnes for the bus or federal cases beyond a labelled, modelled figure if one is
already stored.
