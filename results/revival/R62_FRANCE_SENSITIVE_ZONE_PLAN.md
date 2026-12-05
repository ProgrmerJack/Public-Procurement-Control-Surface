# R62: a binding treatment requirement with a regulatory date, and rivers below the affected plants (France)

Written 2026-12-05 after an outcome-blind inventory of the yearly plant exports
(`results/revival/r61_france_export_inventory.json`) and before any river value is read for this design. To be
reviewed by the second agent before anything runs. Link 3 of the R56 plan; it replaces timing by works dates, which
failed in France (R57) and Poland (R60) because works follow river deterioration.

## Why this design
The inventory shows that the plant exports carry, per plant, a required nitrogen and phosphorus treatment level,
the date of the sensitive-zone order that created the requirement, the deadline for meeting it, and the date it was
met. About 640 plants have a nitrogen deadline in 2013, from zone orders dated 2006. That date was set by
regulation for whole zones, not by the state of any one plant.

## Question
Did rivers below plants that the 2006 zone orders newly required to remove nitrogen or phosphorus by 2013 improve,
relative to rivers below plants of similar size whose requirement was already in force or that had none?

## Sentence each outcome would change
* Effect: "After the 2006 orders, phosphorus [or nitrogen] downstream of newly bound plants fell by X% relative to
  comparable rivers by 2013–2016 (N plants); Y% of the plants had met the requirement by the deadline."
* Bounded null with a first stage: "Plants complied, and no downstream change larger than Z% followed."
* No first stage: the requirement was not met on time, and the design says so and stops.

## Data
* Plants and requirement fields: the yearly exports (latest year in which each field is filled; conflicts between
  years listed). Newly bound = plants of the regulated size class whose nitrogen or phosphorus deadline is 2013 and
  whose zone order is dated 2006. Comparison A = same size class, requirement deadline 2006 or earlier.
  Comparison B = same size class, no nitrogen or phosphorus requirement. Reported separately.
* Rivers: Hub'Eau annual station means of log concentration, 2000–2019; phosphorus forms for the phosphorus
  requirement, nitrogen forms for the nitrogen requirement; nearest station downstream within 20 km along
  HydroRIVERS; flagged values at half the row's limit.
* The register lists plants existing in 2016–2024; plants closed earlier are missing. Stated as a limit.

## Design (for the later estimate)
Event study in calendar years relative to 2006: newly bound against each comparison group, station effects and
basin-by-year effects, one station per plant, clustering by plant; leads 2000–2005 shown; primary contrast
2014–2016 against 2003–2005. Inference by permuting group status across plants within basin (1,000 draws,
2.5–97.5 percentiles). First stage: share of newly bound plants with a recorded "requirement met" date, by year.

## Gate (river values dated 2006 or later are not read)
1. Sample (presence only): at least 150 newly bound plants and 150 comparison plants (A and B together) with a
   downstream station having at least three annual values in 2000–2005 and at least five in 2007–2019.
2. Pre-trend: change from 2000–2002 to 2003–2005, newly bound minus comparison: inside its randomisation interval,
   half-width at most 0.15 log points, for the primary outcome of each requirement.
3. Balance: 2003–2005 level differs by at most 0.25 standard deviations within basin; if not, the comparison is
   matched on level before the estimate (caliper 0.25) and the matched share must be at least 80%.
4. First stage (from the exports only): at least half of newly bound plants have a "requirement met" date between
   2007 and 2015.
5. Quantification limit: under 40% of 2000–2005 downstream station-years mostly flagged.
6. Field check: the deadline and zone-order fields agree across export years for at least 90% of newly bound plants.
If all hold, the estimate is run once. If the pre-trend bar fails, nothing is estimated and the design is closed.

## Limits stated in advance
* Other things changed for all rivers in these years (for example detergent phosphate rules); the comparison within
  basin and year is what removes them, and it is the assumption a reader should question.
* The effect is of being newly bound, not of a given plant upgrade.
* Station coverage before 2006 is thinner than later.
