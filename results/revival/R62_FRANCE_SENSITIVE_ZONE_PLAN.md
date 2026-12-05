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

## Review result (2026-12-05): the specification fails before running; not run
The second agent tested it against the plant exports and station presence (no river value read). Demonstrated:
* **No comparison inside the treated basins.** The 2006 orders covered whole basins. Newly bound plants sit in
  Seine-Normandie, Loire-Bretagne, Artois-Picardie and Rhône-Méditerranée; comparison plants sit mostly in
  Adour-Garonne and Rhin-Meuse. Within basin the real contrast is 44 plants against about 75.
* **First stage fails:** 37% of the 691 plants have a "requirement met" date in 2007–2015 (bar 50%). More than
  40% were already compliant before the order.
* **Deadline fields are unstable:** they agree across export years for 24–48% of plants (bar 90%); 332 plants show
  a 1998 deadline in early exports and 2013 later. Zone-order dates agree for 99%.
* Also: "nearest station" ambiguous (flips the sample bar), outcome forms not named (nitrate was never fetched),
  size class undefined, shared stations unhandled, basin labels differ between export years, and my "about 640
  plants" was one year's count (the union is 691).
Diagnosis: the zone orders do give regulatory timing, but I compared the wrong groups and classified on an
unstable field. The finding that over 40% of "newly bound" plants were already compliant is itself the key: it
splits the bound plants into those the rule asked something of and those it did not.

## R62b (specified 2026-12-05, after the review, before any river value is read; to be reviewed again)
* **Question.** Within the basins covered by the 2006 phosphorus zone orders, did rivers improve below large plants
  that were newly bound and not yet compliant, relative to rivers below (i) large plants that were bound but
  already compliant and (ii) smaller plants that were not bound?
* **Sentence each outcome would change.** Effect where the rule asked for more, none where it did not: "Phosphorus
  fell by X% below plants the 2006 orders newly bound and that were not yet compliant; it did not change below
  plants already compliant." Any other pattern is reported as it is; a fall below already-compliant plants as
  large as below the others would mean the contrast is not the rule.
* **Fields used.** Phosphorus zone-order date (stable across exports; conflicts dropped), size band ("Tranche
  obligation"), and the date the phosphorus requirement was met, taken from the earliest export year in which it
  is filled; plants whose met date differs by more than one year between exports are dropped and counted.
* **Groups, all in basins where the phosphorus order is dated 2006.** G1: band 10,000 population-equivalents and
  above, order 2006, met date 2007 or later, or blank. G2: same band and order, met date 2005 or earlier. Met
  dates in 2006 are excluded (many are 1 January placeholders). G3: band 2,000–10,000 in the same basins, with no
  phosphorus requirement recorded.
* **Outcome.** Annual station mean of log total phosphorus (primary; orthophosphate secondary), 2000–2019; flagged
  values at half the row's limit. Nitrogen is not tested: nitrate was not collected.
* **Stations.** For each plant, the nearest downstream station within 20 km along HydroRIVERS among those with at
  least three annual values in 2000–2005 and five in 2007–2019. The unit is the station. A station serving plants
  of different groups is dropped; one serving several plants of one group counts once.
* **Design.** Event study by calendar year relative to 2006, station effects and basin-by-year effects (basin as
  labelled in the 2020 export); contrasts G1−G3, G2−G3 and G1−G2; primary window 2014–2016 against 2003–2005;
  1,000 permutations of group labels across stations within basin, 2.5–97.5 percentiles.
* **Gate (no river value dated 2006 or later is read).**
  1. At least 100 stations in each group (presence only).
  2. Pre-trend, 2000–2002 to 2003–2005, for each contrast: inside its interval, half-width at most 0.15.
  3. Level balance in 2003–2005 within basin, G1 against G3, at most 0.25 standard deviations; otherwise matched
     on level (caliper 0.25) with at least 80% of G1 stations keeping a match.
  4. First stage: at least half of G1 plants with a met date have it in 2007–2015; the share of G1 with a blank
     met date is reported and must be under 40%.
  5. Met-date agreement across export years (same year) for at least 80% of plants classified into G1 or G2.
  6. Under 40% of 2000–2005 station-years mostly below the quantification limit.
  If all hold, the estimate is run once. If the pre-trend bar fails for G1−G3, nothing is estimated.
* **Stop.** This is the last specification for the river-quality link on these data. If its review or gate fails,
  the link is closed for France, and the stop rule of the unified plan (R56) is applied as written.

## R62b review result (2026-12-05): fails before running; the river-quality link is closed for France on these data
The second agent counted the groups and stations (no river value read).
* **The sample bar fails under the plan's own order of operations.** The unit is the station and stations serving
  plants of different groups are dropped: that leaves 54 stations for G1, 68 for G2 and 292 for G3 (bar: 100 in
  each). 93 stations serve plants of more than one group, because bound and unbound plants sit on the same rivers.
* **The met-date bar depends on an order I did not state:** 77% same-year agreement before dropping unstable
  plants (fails), 95% after (passes).
* Also demonstrated: no minimum number of analyses for an "annual value" (the sample count flips at six); size
  band differs by export year for 67 plants; "same basins" for G3 is ambiguous (1,173 plants by order date, 1,396
  by basin); 32 plants of 2,000–10,000 carry a requirement with a 2006 order, so the size threshold does not
  cleanly separate bound from unbound; the first-stage bar is nearly mechanical (88% by construction); two bars
  conflict on what stops the estimate.
* Group sizes: G1 252 plants, G2 203, G3 1,173, in three basins.
* As stated before the review, this was the last specification for this link on these data. Not run; closed.
* What would lift it: more monitoring stations per group (the EU river tables may add some), or a rule for
  assigning a shared station to its nearest plant, specified before any value is read and reviewed first.
