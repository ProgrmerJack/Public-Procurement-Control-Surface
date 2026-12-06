# R77: do legislated trade bans bite? Data gate (plan written 2026-12-06 before any register or trade file is downloaded)

## Sentence the paper would fill
"Of N national import or export bans on environmentally harmful goods, in M countries, X% were followed within
three years by a collapse of the banned trade as recorded with the partner countries' declarations; Y% of the
banned trade reappeared under neighbouring product codes or through third countries; bans backed by a treaty and
bans on goods with their own product code bit more often."

## What this gate decides
Whether enough dated, product-specific bans can be assembled from registers that open normally, whether the banned
trade was large enough beforehand to be seen, and whether a "collapse" can be told from the ordinary volatility of
trade in narrow product lines. **No banned flow is examined after its ban date at this stage.**

## Stage A: the ledger (registers only; no trade data opened)
Sources, each of which must open normally with no account or form: the WTO environmental database's spreadsheet
export; the WTO quantitative-restrictions register; the Rotterdam Convention's import responses; Basel Convention
national prohibitions and the Ban Amendment; Montreal and Minamata party records; the wildlife convention's trade
suspensions. For each: access as found, licence as stated, rows, and the fields present.
* **A ban, defined now:** a measure that prohibits import or export (not a licence, quota, tax, notification or
  labelling rule), by one country, of goods identifiable by at least one six-digit product code, with a year of
  entry into force between 1998 and 2020 (so that three years of trade data lie on each side), taken on
  environmental or health grounds as the register records them. A measure covering several product codes is one
  ban with several lines. Treaty-wide obligations count once per country at its own date of effect.
* **Domains, fixed:** waste and scrap; hazardous chemicals and pesticides; ozone-depleting substances and
  refrigerant gases; mercury and asbestos; timber and logs; wildlife products; used goods (vehicles, electronics,
  tyres); plastics other than waste; other.
* Counts: bans by domain, direction (import or export), country and year; how many have product codes given by the
  register against codes that would have to be assigned from a description; how many are backed by a treaty;
  duplicates across registers removed by country, direction, product code and year.
**Bar A:** at least 300 distinct bans meeting the definition, in at least 60 countries, with at least 4 domains
holding 30 or more, and product codes given by the register (not assigned by us) for at least 60% of them.
If Bar A fails, the gate stops; no trade data are downloaded.
The frozen ledger is written to a file with its checksum and committed before Stage B.

## Stage B: can the trade be seen, and is a collapse distinguishable (trade data; pre-ban years and non-banned pairs only)
Trade data: the reconciled bilateral dataset at six-digit level if it downloads normally and fits the disk; if not,
the gate stops and I report what file the author would need to fetch.
* **Testable ban:** in the three years before the ban, trade in the banned lines with all partners was at least
  USD 100,000 in at least two years.
* **Placebo collapse rate:** for country-and-product pairs with no ban in the ledger, matched to each testable ban
  on product line, direction, year and pre-period trade value band (ten matches per ban), the share whose trade
  falls by 90% or more between the three years before and the three years after the matched year.
**Bar B1:** at least 150 testable bans in at least 40 countries and 3 domains with 20 or more each.
**Bar B2:** the placebo collapse rate is 25% or lower. If it is higher, a 90% fall is too common by chance in
narrow product lines for a collapse rate to mean anything, and the measure would need redesign under a new number.
**Bar B3 (visibility):** for at least half of testable bans, the partners' side of the flow can be identified in
the data as distinct from the banning country's own declaration; if the dataset only gives reconciled values, this
is stated and the sentence's wording is changed from "partner countries' declarations" to "reconciled trade".

## What would close what
* Bar A failing closes the design on open registers; the question would then need national legal texts read at
  scale, which is a different and much larger project.
* Bar B1 failing means most bans codify trade that was already negligible: itself a finding, but not a paper.
* Bar B2 failing closes the collapse measure, not the question.

## Limits known in advance
Goods without their own product code cannot be tested and will be undercounted; registers begin in 2009 and 2012
for two of the sources, so earlier bans enter only through treaty records; enforcement dates may differ from legal
dates; smuggling that neither side declares is invisible to trade statistics.

## Amendment after review by a second analyst (2026-12-06, before any download). This section governs where it differs from the text above.
**The reviewer's judgement, recorded as given:** run Stage A, which is cheap; Stage B is probably not worth running
unless the number of independent bans survives, because the ledger is likely to be clustered in a few treaties
and selected by which members notify, and because countries tend to ban what is already declining.

**What the review found wrong.** Bar A could be cleared by three treaty rosters alone, whose members share one date
and are not independent events; "codes given by the register" would pass with whole chapters; the value threshold
could be met by other goods sharing a broad code; bar B2 could pass when the design could detect nothing; bar B3
could not fail; the 1998–2020 window ignored that two registers start in 2009 and 2012; the second half of the
sentence and both "bit more often" clauses had no gate at all; and a reconciled trade dataset cannot isolate the
partner's declaration, which removes the independence the sentence claims.

**Sentence (replaces).** "Of N testable national import or export bans on environmentally harmful goods, in M
countries, between 2010 and 2020, trade in the banned goods fell by X% relative to matched goods and countries
without a ban." Reappearance under other codes or through third countries, and what predicts whether a ban bites,
are removed from the sentence until each has a gate of its own.

**Stage A definitions (replace).**
* **Unit:** one record per country, instrument, direction and date. The European Union is one actor. A treaty is
  one instrument: its parties are counted, but no single instrument may supply more than 25% of the bans counted
  toward the bar.
* **Prohibition:** the register's measure-type field states a ban or prohibition for the listed code, with no
  discretionary licence. Bans conditional on age or content are flagged "partial", counted separately and not
  counted toward the bar.
* **Product code:** only a six-digit code supplied by the register itself counts. Chapters, four-digit headings
  and codes assigned by us or taken from another paper do not; such bans are counted separately as "no usable
  code".
* **Grounds:** the register's own stated objective or justification field; the accepted values are listed in the
  output before counting. Bans whose stated grounds are not environmental or health are excluded and counted.
* **Date:** the register's entry-into-force field. Records without one are excluded and counted. Notification,
  ratification and phase-out end dates are not substitutes.
* **Window:** entry into force from 2010 to 2020. Counts are also given by source and by year.
* **Duplicates:** matched on country, direction, instrument and six-digit code.
* **Domain:** assigned from the instrument and the product chapter by a table written into the output before
  counting; "other" does not count toward the domain bar.

**Bar A (replaces).** At least 300 bans meeting all the definitions above, from at least 60 actors, with at least 4
domains holding 30 or more, no instrument above 25% of the total, and **at least 8 different years each holding 15
or more bans** (so that the evidence does not rest on one or two treaty dates). If any clause fails, the gate
stops and no trade data are downloaded.

**Stage B is not specified here.** If Bar A is met, the Stage B specification is written then and reviewed before
any trade file is opened. It will use the log change in three-year mean trade for the country and product against
controls matched on pre-ban trend as well as level, a permutation of ban status for precision with a pass level
tied to the fall a working ban should produce, a declared positive control (China's 2018 ban on plastic scrap),
and a plain statement of whether the trade values are one side's declaration or reconciled.

## Stage A result (registers only; `results/revival/r77a_ban_ledger.json`, `r77a_ban_ledger.csv`, checksum a1c70773…; 2026-12-06). No trade data were opened.
**Bar A fails: 16 bans against 300, from 3 actors against 60, none in an environmental domain.**

| Clause | Required | Found |
|---|---|---|
| Bans meeting the definitions | 300 | 16 |
| Actors | 60 | 3 (Philippines 13, United Arab Emirates 2, Ecuador 1) |
| Domains with 30 or more | 4 | 0 (all 16 are animal-health and plant-pest import bans) |
| Years with 15 or more | 8 | 0 |

What each register gave, by plain request:
* WTO environmental database: the bulk spreadsheet link returned "not found" and the search export runs through
  an interactive page. Only eight static annex files (2009–2016) were obtained: 8,614 notification rows, of which
  1,537 carry a usable date and 484 a six-digit code.
* WTO quantitative-restrictions register: an interactive application; its export refused a plain request. Not
  obtained. This is the register most likely to hold dated, coded prohibitions with their legal justification.
* Rotterdam import responses: 8,046 rows for 171 parties and 58 chemicals, of which 7,792 are refusals. They carry a
  publication date but no entry-into-force date, chemical registry numbers but no product code, and no grounds
  field. Under the definitions they do not count. This is also the material the 2023 paper in this journal used.
* Basel: yes-or-no survey answers about "restrictions" without dates or codes; the Ban Amendment list has dates of
  effect for 105 parties but no codes.
* Montreal and Minamata: ratification lists only. Wildlife suspensions: blocked by a bot check; not obtained.
Of 8,798 ban-stating records, 6,412 fall on the grounds rule (almost all Rotterdam and Basel rows, whose registers
have no grounds field), 1,812 are conditional, 398 have no date and 145 no six-digit code.

**Decision: closed at Stage A. No trade data are downloaded.** I do not rewrite the definitions to let the
Rotterdam rows in: that would rebuild the 2023 paper's ledger, not a cross-domain one.

**Diagnosis: needs a person, and even then uncertain.** The design failed on what a plain request can fetch, not on
the question. The two WTO registers are public but served through interactive pages. If the author exports them in
a browser (the quantitative-restrictions register for all members and years; the environmental database search
results for measure type "ban/prohibition"), Stage A can be re-run under a new number. Whether that would reach 300
independent, dated, coded environmental bans is unknown; the reviewer expected clustering in a few treaties and
self-selected notifiers.
