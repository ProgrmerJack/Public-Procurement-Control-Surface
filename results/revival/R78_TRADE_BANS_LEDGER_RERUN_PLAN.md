# R78: trade-bans ledger, stage A re-run on the WTO registers the author exported (plan written 2026-12-06 before counting)

R77 stage A failed (16 bans against 300) because the two WTO registers could not be fetched by plain request. The
author has now exported them in a browser and uploaded them, with the climate-policy document index:
`/home/user/zdata/targets_ledger/z6_cpr_download_user/` (archive checksum 9274b7cc…).
* WTO quantitative-restrictions register: 2,420 restrictions from 62 members, with an "in force from" date, an end
  date, the measure symbol (P for prohibition, P-X for export prohibition, CP for conditional prohibition, licences
  and quotas under other symbols), the WTO justification, non-WTO commitments (treaties), and six-digit tariff lines.
* WTO environmental database: the full export (24,492 measures, 2009–2025) and a filtered one (2,053).

**What I have seen before writing this:** column names, row counts, and the most frequent values of each column,
including that the most common "in force from" dates are 1 October of 2012, 2014, 2016 and 2018 (552, 254, 165 and
318 rows). Those are the starts of the register's two-year notification periods, not the dates laws took effect.
No count of bans under the definitions has been made.

## Definitions: R77's amended stage A, unchanged, with three tightenings fixed now
1. **Period-start dates are not entry-into-force dates.** A restriction whose "in force from" is 1 October of an
   even year is flagged "period start" and does not count toward the bar. (It was in force when first notified;
   when it began is unknown from the register.)
2. **The 300 must be environmental.** Only bans in the named domains count toward the total; "other" (narcotics,
   weapons, animal disease, food safety, public morals) does not. In R77 "other" could have filled the total.
3. **Grounds.** The WTO justification names Article XX(b) or XX(g), or a non-WTO commitment names an environmental
   treaty (Basel, Montreal, wildlife trade, Rotterdam, Stockholm, Minamata). Descriptions naming narcotics,
   psychotropic substances, precursors, weapons, explosives or firearms go to "other".
Prohibition: measure symbol P or P-X (alone or with others); CP alone is "partial" and does not count. Product
code: six-digit tariff lines given by the register. Window: in force 2010–2020. Unit: one register entry (the
latest version of each restriction number); the European Union counts as one actor.
**Domain table (first match wins):** a treaty named in non-WTO commitments (Montreal: ozone and refrigerant gases;
Basel: waste; wildlife-trade convention: wildlife; Rotterdam or Stockholm: chemicals; Minamata: mercury); then by
tariff lines: 280540, 2852, 2524, 6811–6813 (mercury and asbestos); 2903, 38247, 3827 (ozone and refrigerant
gases); 2618–2621, 271091, 271099, 300692, 3825, 3915, 4004, 4707, 5505, 6310, 7001, 7204, 7404, 7503, 7602,
7802, 7902, 8002, 854810, 8549 (waste and scrap); chapter 44 (timber); 4012, 6309, or a description naming used,
second-hand, worn, retreaded or refurbished goods (used goods); 3923, 3924 or a description naming plastic bags or
single-use plastic (plastics); chapters 28, 29, 38 (chemicals); otherwise "other".

## Bar A (as amended in R77, with tightening 2)
At least 300 environmental bans, from at least 60 actors, with at least 4 domains holding 30 or more, no single
national instrument or treaty above 25% of the total, and at least 8 different years each holding 15 or more.
Also reported, not part of the bar: how many more would count if period-start dates were accepted; conditional
prohibitions; bans without tariff lines; additions from the environmental database that are not in the
quantitative-restrictions register and carry a six-digit code and a parseable date.

## What a result means
* Fail on actors (the register has 62 notifying members) or on years would close the cross-country ledger on WTO
  registers: the question would then rest on national legal texts.
* A pass leads to a stage B specification, written and reviewed before any trade file is opened.
