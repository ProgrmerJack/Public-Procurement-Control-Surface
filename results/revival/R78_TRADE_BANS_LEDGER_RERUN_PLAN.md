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

## Result (`results/revival/r78_ban_ledger.json`, `r78_ban_ledger.csv`; 2026-12-06). Counted directly, no trade data opened.
**Bar A fails: 35 environmental bans with a real start date in 2010–2020, from 16 actors.**

| Clause | Required | Found |
|---|---|---|
| Environmental bans | 300 | 35 |
| Actors | 60 | 16 |
| Domains with 30 or more | 4 | 0 (largest: waste and scrap, 12) |
| Years with 15 or more | 8 | 0 (largest: 2020, 11) |

* The register holds 2,420 restrictions from 62 members; 969 are prohibitions; 345 of those are in the
  environmental domains (waste 92, chemicals 86, ozone and refrigerant gases 40, timber 39, mercury and asbestos 37,
  used goods 23, plastics 14, wildlife 14).
* Most of those 345 carry a notification-period start as their date (1,474 of all rows do), so when they began is
  not in the register. Accepting those dates anyway would give 165 bans from about 34 actors, and 251 with any
  year; still short of 300 and of 60 actors, and with dates that are not dates.
* The register cannot reach 60 actors in any case: only 62 members notify at all.
**Decision: the cross-country ledger of dated environmental trade bans is closed.** The best public register holds
about 345 such prohibitions in total and a start date for about a tenth of them. The question would need national
legal texts read country by country; that is a different project.

## Side count on the policy-document index the author also uploaded (no reading by any model; a pattern search over summaries)
7,723 laws and policies in 203 countries; 7,019 have a summary (median 640 characters). Sentences in those summaries
that state a quantity and a target year: 947; with a year of 2025 or earlier: 522 (emissions 119, renewables 107,
efficiency 91, coal or fossil 47, forests 33, vehicles 13, methane 4, other 108). The pattern search is crude and
over-counts (several examples are taxes or programme sizes, not targets). The summaries therefore hold a few
hundred candidate targets, mostly emissions, renewables and efficiency. A cross-domain ledger of the size R75
required would need the full text of several thousand documents to be read, which I estimate at tens of millions
of tokens, with one group already ahead on the two largest target types. Not started.
