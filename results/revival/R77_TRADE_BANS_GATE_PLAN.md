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
