# R73: choosing a direction from the open search (plan written 2026-12-05 before any prior-work search or data gate)

Source: `reports/Open sustainability Article directions.md` (five independent searches, none told about this
project's earlier work; 53 raw candidates merged to 44). No candidate has been tested on data.

## What an Article from public data looks like at this journal (from its 2024–2026 record)
Of 60 papers verified as resting on public data alone, 32 are Articles. Thirty of those have multi-country scope, a
new deposited dataset or a causal design; all but one of the causal-design papers are Articles. Footprint accounting
landed as an Analysis five times in seven. Two recipes: (A) a new global measurement with one headline number;
(B) a natural experiment with a measured outcome on a contested policy.

## Lead candidates and the sentence each would fill
1. **Ship-fuel sulphur limits.** "The January 2020 worldwide limit and the May 2025 Mediterranean limit lowered
   sulphur dioxide at port-city monitors by X% relative to ports already under the stricter limit and to inland
   monitors." (B)
2. **Building in floodplains.** "Of the building volume added in low- and middle-income countries in 2016–2023, X%
   lies in the 1-in-100-year river floodplain, against Y% of the 2016 stock." (A)
3. **Fuel-price reforms.** "Removing fuel subsidies lowered nitrogen dioxide over cities by X% per 10% rise in the
   pump price, and by Z% over border cities of neighbouring countries." (B)
4. **Targets that fell due.** "Of N quantified national climate and energy targets with a deadline of 2025 or
   earlier, X% were met on independent data." (A)
5. **Gas flaring.** "Governments and companies that endorsed the 2015 zero-routine-flaring pledge cut flaring by X%
   relative to non-endorsers, and Y% of that reappeared at sites they did not operate." (B)
Reserve, entering only if a lead falls: forest loss around new mines; climate laws in countries not yet evaluated;
trade bans against partner-reported trade; tree-planting credits against observed tree cover.

## Stage 1: prior work, all five at once
Each candidate gets a search of journals, preprint servers, working-paper series, conference programmes and data
papers' citing works, 2019–2026, reading abstracts and methods (full text where open). Verdict per candidate:
**taken** (the sentence above, or one an editor would see as the same, is already filled); **partly taken** (state
exactly what is left and whether what is left carries a headline alone); **open**.
* Taken: the candidate is closed, with the paper named. A reserve candidate takes its place.
* Partly taken: it proceeds only if the remaining part is itself broad (several countries or a global total).

## Stage 2: a one-day data gate for each survivor (plans written per candidate before any outcome is read)
Counts and precision only, as in earlier gates: number of usable units on both sides of the event or in the
measurement; coverage; noise from pre-period or placebo data; file sizes against the disk. A second analyst reviews
each gate's specification on counts before it runs. A failed gate is diagnosed as closing the question, closing the
design, or needing the author, and one redesign is allowed under a new number.

## How the direction is chosen (fixed now)
Among candidates that pass both stages, in this order:
1. breadth of the claim (global or many countries beats one region; share of a global total stated);
2. fit to recipe A or B with a measured, not modelled, outcome;
3. precision shown at the gate relative to the smallest effect that would matter;
4. exposure to being overtaken (a rival known to hold the same data).
Ease of access and work already done on a candidate are not criteria. If two pass, the second is kept as a parallel
line only while it costs little; the first gets the effort. If none passes, I say so and the reserve list is opened.

## Constraints carried over
Public data only; pages that open normally; no account creation, no forms, no contact with anyone; no software
installation or third-party code without the author's explicit go-ahead; downloads treated as untrusted; plans
committed before results; failures recorded in `FAILURES.md`.

## Stage 1 results (prior work), recorded as each search returns

### Gas flaring: closed as a lead (2026-12-05)
Verdict of the search: partly taken, and what is left does not carry the headline.
* Taken: company pledges (a working paper in its third version, November 2025: reported flaring down 22–37%;
  satellite analysis for North and West Africa) and leakage through asset sales at global asset level (a draft of
  April 2026 on about 20,000 assets in 120 countries with commercial ownership data: flaring rises 40% within two
  years when the last pledged owner exits). Venezuela sanctions are also done.
* Left: government endorsers with site-level data; rules against pledges against sanctions; a decomposition of the
  2022–2025 rise.
* Why what is left is not pursued: the dated national flaring rules sit on a World Bank site that returned a block;
  ownership histories are commercial data; the public site file's operator field is a snapshot; and two groups
  with better data are already circulating drafts.
* Diagnosis: not a failure of the question. It is closed for this project because the parts that remain need data
  we cannot open and rivals are ahead. It would reopen if the regulations database opens normally.
* Search limits: about 16 searches; several indexes blocked or rate-limited; conference programmes not searched.

### Targets that fell due: survives stage 1 (2026-12-05)
Verdict of the search: partly taken; what is left is broad.
* Done: the 2020 emission pledges (34 countries, measured emissions: 12 failed, 7 met on territorial emissions;
  an earlier working paper on Kyoto and Copenhagen); EU 2020 targets; forest pledges; machine extraction of target
  paragraphs without dates, values or scoring.
* Left: one ledger across target types (renewables, coal dates, vehicles, efficiency, methane, forests, emissions)
  for more than 100 countries, with dates and values read by machine and checked against hand-coded sets, scored on
  independent data, with a share met and a split by legal status and income.
* Found on the way: an open hand-coded dataset of national renewable targets (900 rows, 183 countries, 438 with a
  target year of 2025 or earlier). It is a ready validation set and a ready first slice. Its authors presented
  work on about 150 countries in 2025 and are the group most likely to publish something close.
* Pitfalls to design around: base-year and scope mismatches; targets set at or above past trend; conditional and
  revised targets; land use and offsets; self-reported outcomes; 2020 distorted by the pandemic.
* Search limits: about 28 searches and 35 index queries; some indexes not queried; low confidence that nothing
  exists on coal, vehicle, flaring or methane targets.

### Ship-fuel sulphur limits: moved from lead to reserve (2026-12-05)
Verdict of the search: partly taken.
* Done: a 2025 paper on coastal cities worldwide using satellite sulphur dioxide (port cities down 10–28%; the
  Mediterranean down 6.4% after the 2020 limit; the older North European control areas not significant); a 2025
  economics paper on the North American control area with ground monitors (fine particles down about 4%, about 55%
  of what was forecast); the 2015 North European step (sulphur dioxide down 22%); several single ports.
* Left: any measured result for the May 2025 Mediterranean step; a ground-monitor panel across countries for 2020.
* Why it is not a lead under the rule fixed above: the worldwide claim is largely filled by the satellite paper; the
  part that is new is one sea basin with under twenty months of data, and at least three groups are positioned on
  it. The already-controlled ports, which were to be the comparison group, are reported as poor controls.
* Kept in reserve: the Mediterranean step is clean and dated, and would suit a shorter paper if the leads fail.
* Search limits: about 60 index queries; most items read at abstract level; several publishers blocked.

### Building in floodplains: closed as a lead (2026-12-05)
Verdict of the search: partly taken; the core is taken.
* Done: an anonymous data-and-code deposit dated October 2026 compares the 2016 building stock with 2016–2023 growth
  inside the 100-year river floodplain, with the same two datasets, over 8,047 urban centres in 85 countries:
  16.6% of growth exposed against 12.8% of the stock (+3.7 points, interval +1.3 to +6.1); larger in South and
  Southeast Asia, not significant in Africa. An anonymous deposit of this kind usually accompanies a manuscript
  under review. The benchmark Nature paper covers 1985–2015.
* Left: volume and height; rural areas and small towns; country numbers.
* Why what is left is not pursued: the height layer was validated mainly in rich countries and fails outside them
  (correlation with lidar 0.02 in Lima, 0.20 in Lagos); about half of 100 m cells fluctuate by 5% or more between
  years; and the effect already reported is modest.
* Diagnosis: the question is sound and someone has answered its main form. Closed for this project.
* Search limits: about 45 searches and 45 index queries; some preprint servers not searched directly.

### Fuel-price reforms read in satellite nitrogen dioxide: survives stage 1 (2026-12-05)
Verdict of the search: open for this design.
* Nothing found that runs a multi-country event study of fuel-price reforms on satellite nitrogen dioxide, reads a
  price response from it, or measures leakage to border cities from space.
* Closest: a 133-country annual panel on fuel prices and fine particles in capital cities (correlational); a 2026
  single-country study of Bolivia's December 2025 repricing (no significant step in five months); before-and-after
  studies of Nigeria 2023 without a control group (not significant); older single-city studies of Iran and Kuwait.
* Rivals: the author of the Bolivian study (also working on other fuel shocks); a World Bank group; a group that
  uses nitrogen dioxide to nowcast oil demand.
* Pitfalls: instrument processing changes (mid-2021 and December 2025); weather and season; the share of urban
  nitrogen dioxide that comes from road fuel varies by city; rationing and currency crises at the time of reform;
  short windows; signs are not guaranteed (two single-city studies found increases).
* Search limits: about 25 searches and 70 index queries; no conference programmes; very recent preprints may be
  unindexed.

## Stage 1 summary
| Lead | Verdict | Status |
|---|---|---|
| Ship-fuel sulphur limits | partly taken; worldwide claim largely filled | reserve |
| Building in floodplains | core taken (October 2026 deposit) | closed |
| Fuel-price reforms and nitrogen dioxide | open | to stage 2 (R74) |
| Targets that fell due | partly taken; broad remainder | to stage 2 (R75) |
| Gas flaring | partly taken; remainder needs blocked or commercial data | closed |
Two leads go to a data gate. The reserves (forest loss around new mines; climate laws in countries not yet
evaluated; trade bans; the Mediterranean sulphur step) get prior-work searches only if both gates fail.

## Stage 2 results (data gates)
### Fuel-price reforms and nitrogen dioxide: closed (2026-12-06)
* R74, discrete one-month price jumps: 21 usable events against a bar of 25; closed on price data alone.
* R76, the one redesign (a country's earlier pass-through of oil prices as exposure): fails three of four bars on
  price data alone (66 importers against 70; reliability 0.43 against 0.6; predicts the 2021–22 response at 0.20
  against 0.4, F 4.4 against 20). Closed. No satellite file was opened for either.
### Targets that fell due: closed on open sources (2026-12-06)
R75: 367 scoreable distinct targets against a floor of 400; 366 of them renewables. On open sources the ledger
would be a paper on renewable and emission targets, where one group holds better hand-coded data and is ahead.

## Position after stage 2 (2026-12-06)
None of the five leads passed both stages. Three fell to prior work, two to data gates. Total cost of the five
closures: five searches, one price file, ten small source downloads; no satellite data, no estimates.
As fixed above, the reserve list is opened next, prior work first.

## Reserve list: which two go to a prior-work search, and why (written 2026-12-06 before either search)
What the five closures taught, used here as selection criteria in addition to those fixed above:
* a measurement that needs one or two open downloads is made by others within months, so prefer work whose
  difficulty is in joining several registers or in a design, not in obtaining a file;
* an exposure or event definition must be testable on its own data before any outcome is opened;
* a lead whose natural owner is the group that built its key dataset is weak for us.

| Reserve candidate | Decision | Reason |
|---|---|---|
| Do legislated trade bans bite? (bans on environmentally harmful goods against partner-reported trade) | **search** | Global; the outcome is independent of the banning country's own reports; the work is in joining several registers to trade data; this journal published a narrower version for 46 chemicals in 2023, so the question is one its editors accept |
| Ships' response to the EU carbon price from 2024 (about 12,000 ships; each ship's earlier share of voyages inside Europe as exposure; diversion of port calls) | **search** | Many units, a dated and contested policy, an exposure fixed before the policy, public ship-level reports and daily port-call data; the agency's own report says "no major evasion", which is a claim to test |
| Forest loss around new mines | not searched | The report already records two 2026 papers on it and the dataset's authors as the obvious team |
| Climate laws in countries not yet evaluated | not searched | The outcome is modelled inventory data, weakest where the new countries are; the teams behind the 41- and 43-country studies are the natural owners |
| Tree-planting credits against observed trees | not searched | Project boundaries are not downloadable |
| Mediterranean sulphur step | held | Already searched: clean but one sea basin, three groups positioned |
If both of the searched candidates fall, I stop and report to the author before opening anything further.

### Ships under the EU carbon price: closed on prior work (2026-12-06)
* The ship-level design I had in mind exists: a replication package deposited in November 2026 uses each ship's
  2018–19 share of emissions in scope as exposure, on the same public reports for 2018–2025, with ship and
  ship-type-by-year effects. Its finding is a loose null (the speed response is 0.13 of the engineering
  prediction, interval −0.29 to 0.56), it is fragile to an exposure-specific trend, and its fake-2022 placebo is
  significant, which is a warning about this kind of design. A second paper (in press) finds speed down 2.1% on
  3,678 ships.
* Diversion of port calls is crowded: the Commission's consultant, a port-authority observatory and at least three
  2026 working papers, two of them on Tanger Med.
* The public reports cannot support a within-ship comparison by voyage type (distance and time are annual totals)
  and lose ships that stop calling in Europe. The Red Sea disruption began as the scheme did.
* Left: a measured diversion share linked to ship-level emissions with the Red Sea separated. Too narrow, too
  crowded, and it rests on a design whose placebo already fails for others. Closed.

### Do legislated trade bans bite? Survives stage 1 (2026-12-06)
Verdict of the search: partly taken; what is left is broad.
* Done: single bans and single treaties on mirror trade data (China's waste ban in several papers, including two
  2026 working papers on evasion and diversion; the 2023 paper in this journal on 46 chemicals under the Rotterdam
  Convention, where trade fell for over 70% of chemicals yet 27.5 Mt still went to countries that had refused
  import; the Basel plastic amendments, about −64%; mercury; logs). A World Bank paper on Nigeria's (non-
  environmental) import bans supplies the method for measuring evasion and product-code switching.
* Left: one ledger across domains; the share of bans followed by a collapse in partner-reported trade; the share of
  banned trade that reappears under neighbouring codes or through third countries; what predicts whether a ban
  bites.
* Data as found: the WTO environmental database exports to a spreadsheet (2009–2024, open licence); the WTO
  quantitative-restrictions register and the Rotterdam and Basel registers open as pages but their exports were
  not confirmed; the wildlife trade database downloads in full; the reconciled bilateral trade dataset timed out
  and is unverified.
* Pitfalls: no dedicated product code for hazardous waste, plastic waste before 2022, used vehicles or single-use
  plastics; code switching is documented; re-exports and transshipment; announcement against enforcement dates;
  stockpiling; bans that codify trade that was already zero.
* Rivals: two groups on waste, one on chemicals, one World Bank team with the method.
* Search limits: about 40 queries; several working-paper series not combed.
One lead goes to a data gate (R77).

### Do legislated trade bans bite? Closed at stage A on what a plain request can fetch (2026-12-06)
R77: 16 bans meet the definitions against a bar of 300. The two registers that could hold a cross-domain ledger
(the WTO quantitative-restrictions register and the WTO environmental database's export) are public but served
through interactive pages; the registers that did open either lack dates and product codes (Rotterdam, Basel) or
are ratification lists (Montreal, Minamata). Reopens if the author exports the two WTO registers in a browser.

## Position after the reserve list (2026-12-06). I stop here and report to the author, as fixed above.
| Candidate | Stage reached | Outcome | What would reopen it |
|---|---|---|---|
| Gas flaring | prior work | closed | the World Bank flaring-rules site opening normally |
| Building in floodplains | prior work | closed | nothing; done by others |
| Ship-fuel sulphur limits | prior work | reserve | accepting a one-basin paper |
| Fuel-price reforms (two designs) | data gate, prices only | closed | city-level prices or a dated register of price decisions |
| Targets that fell due | data gate, counts | closed on open sources | the account-gated document corpus, and a large reading effort |
| Ships under the EU carbon price | prior work | closed | nothing; done by others |
| Trade bans | data gate, registers | closed on plain requests | two WTO registers exported in a browser |
Seven candidates, none through. Cost: seven prior-work searches, four plan reviews, one price file, ten small
target sources, six register downloads. No satellite data, no trade data, no outcome estimate.
