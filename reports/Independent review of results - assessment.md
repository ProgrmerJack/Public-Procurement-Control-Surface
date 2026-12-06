# Independent review of results: assessment

Date: 2026-12-06. Reviewer: independent, no part in the project. Nothing in the repository was edited except this file.

**What I read.** `FAILURES.md`; the whole analysis memo; plan files R54, R55, R68, R70–R80 in full and the others in part; `r69_main_table.md`; the lottery summary; the open-search report and the prior-work notes; the main figures.

**What I checked myself.**
- Result files: `r45_statute_coverage.json`, `r72_attendance_power_gate.json`, `r75_targets_ledger_gate.json`, and the numbers in the lottery summary against the R69 table. All matched.
- Files on disk: the law-firm survey archives and the Norwegian ferry workbook.
- Web (pages that opened normally; nobody contacted): the federal absenteeism page, the compiled absenteeism tracker and one state news release from the agency were opened; the rest are search results. Sources are listed at the end, marked by which.

All probabilities below are my judgement as a former handling editor. They are not measurements.

**Bottom line.** The project has one result that is clean and new (the 2022 school-bus lottery), one measurement that is broad but unvalidated (the global audit of procurement rules), and a set of sound but ordinary procurement findings. None is a Nature Sustainability Article as it stands. The project's most important recent stop decision, closing the 2023 lottery round, rests on a statement that its own notes contradict. Fixing that is the best next move.

## 1. What the results show

### Findings I judge solid

| # | Finding | Key number | Biggest reason a referee would doubt it |
|---|---|---|---|
| 1 | Winning the 2022 lottery put electric buses in districts that would not otherwise have them | 83.7% of 369 selected districts against 7.9% of 889 non-selected had a delivered bus three years on: +75.9 points (SE 3.3); 74.3 on the agency's own completion records; 63.0 if every bus at any stage counts | It is a count of deliveries under a near-full subsidy. "Paying for buses yields buses" is the first reaction, and nothing downstream is measured |
| 2 | Districts that lost did not catch up | 7.9% delivered after three years; 5.1% have a bus with no federal source | The adoption data are compiled from announcements and miss state-funded buses (three districts in the New York check), so the non-selected level is a floor |
| 3 | Take-up was incomplete even at full subsidy, and dropout fell with district size | 42 of 369 winners (11.4%) left; 15.1% of the smallest third against 5.9% of the largest. Award per additional bus USD 425,000 (351,000–538,000); 37% of 2022 awards sit exactly at the USD 395,000 cap | Descriptive within winners. The cost figure is close to mechanical: the cap divided by the share of buses that are additional |
| 4 | Voluntary green criteria carry no competition penalty in EU tenders | −2.2 points single bidding within buyer (2024–25); 0.0 (SE 0.4) in 2012–23; held-out 2026 test −1.0, upper bound +0.4 | An association within buyers, not an experiment. And the project's own text audit shows that only 1 in 7 green-flagged awards states a checkable requirement, so this may mean "empty labels cost nothing" |
| 5 | Public procurement is about a sixth of the global greenhouse-gas footprint | 7.4 Gt CO2e, 16% (range 6.1–8.9 Gt); two input-output models agree within 10%; China 47%; construction 36% | The public share of investment, above all China's 36.5%, moves the total by more than 1 Gt. The consultancy figure of 15% already exists |
| 6 | Lawyers disagree on what the same procurement law requires | Agreement between law firms on "requires environmental content": α 0.14 on the 33 best-matched tools (0.36 on all 62), where the same firms agree at 0.79 on "applies mandatorily" | 62 tools. Low agreement may reflect the survey form as much as the law |
| 7 | Numeric climate rules cover a small part of procurement emissions and sit in the wrong product groups | 0.93 of 7.4 Gt (12.6%) under any numeric rule; 0.37 Gt excluding China. Construction 2.5% covered, equipment 68% (my tabulation from `r45_statute_coverage.json`) | Coded by language models with no human check; a rule naming a few products is credited with its whole product group; China's energy-saving list drives the equipment figure |
| 8 | Norway's ferry requirement was followed by electrification | Battery share of energy +20 points (SE 3.7) on re-tendered connections; flat leads; non-electrified re-tenders show nothing | One country, grants available at the same time, and see below on the emissions figure |

Two bounded nulls are also sound and under-used: single bidding does not lower the organic share of food Swedish municipalities buy (interval −0.4 to +1.4 points), and competition does not change the zero-emission share of vehicles bought (−0.3 points, SE 1.5).

### Findings I judge unsupported or overstated

- **"0.155 Gt (2.1%) sits under a rule above prior practice" and "none is shown as met."** Only 12 of 41 baseline rows have an accepted source; 13 of 73 source checks mismatched; 0.59 Gt is "no baseline found". These two layers are not citable and should not be a headline.
- **"5.11 Gt under a rule that binds public buyers."** This is China's general procurement law, which has no environmental content. The fall from 69% to 19% is a definition, not a finding.
- **Ferries: "modelled CO2e −24%, six estimators, p = 0.0001."** The emissions model assigns lower emissions to vessels registered as electric. The estimate is the electrification first stage expressed in tonnes. The one metered check (R42) failed its placebo. The cost bound of 6,950–7,980 NOK per tonne attributes all cost growth to the rule and should be dropped.
- **"No crowding out" (−0.09 buses, SE 0.09).** The outcome data record federally funded buses better than others, which pushes this toward zero.
- **The allocation result ("1.6 times the health benefit").** It rests on six county-class averages from one outside study. It is fine as a labelled side calculation and wrong for a title.
- **"A validated method" (R79's description of the statute coding).** Agreement of 0.76–0.84 between language models of one family is consistency, not validation. No human has coded a single instrument.
- **"Pre-specified."** Most plans precede their results by minutes or hours on the same day. That is useful discipline and should be described as such, not as preregistration. The 2026 held-out test (R12) is the one real exception.
- **The desk-review percentages.** About a dozen simulated reviews produced figures between 4% and 40%, which the memo reads as evidence. They are opinions from the same kind of reader. Their arguments are useful; their numbers are not data.
- **The rule of thumb from the journal's record** ("a causal design makes an Article"). It comes from one reader coding 60 published papers from abstracts, with no rejected papers in view.
- Already withdrawn by the project, correctly: the cost and tonnage "stakes", the Europe-specific erosion claim, the Lithuanian price step, and "rules often ask for what is already bought" as a tested claim.

## 2. Was anything closed wrongly?

### Closed for a reason that does not hold

**The 2023 lottery round (R68 part B). This is the most consequential error.**
- The round was closed because 24–31% of the districts selected in 2023 are missing from the agency's current table and "cannot be identified".
- The project's own input notes say otherwise (`research_notes/School bus lottery inputs/notes.md`, part B(i)): the agency issued a static news release for each state on 28–29 May 2024 that names every selected district with its dollars and number of buses. Iowa was saved and Wisconsin was read. The note says "I did not harvest all states".
- I opened the Wisconsin release today. It loads normally and lists 24 recipients with amounts.
- Dollars per bus reveal the tier: USD 345,000 is a priority electric award, 200,000 a non-priority electric award, 25,000–35,000 a propane bus.
- Right next step: harvest every state's release (from the agency's site or the public web archive), match names to district IDs as was done for 2022 (98.5% matched), and re-run the count gate under a new number.
- Why it matters more than a replication: the 2023 round selected many non-priority districts under a much lower cap (USD 200,000 a bus against 345,000; 197 such projects are still in the table). Selection was random within priority status, so the round offers a randomised effect at a near-full subsidy and at a partial one. The 2024 rebate round was cancelled, so 2023 losers had no later rebate round to enter, which gives a cleaner comparison than 2022.

**The marine-fuel sulphur lead (ranked first by the open search, never gated).**
- It was moved to reserve because "the worldwide claim is largely filled". The paper cited is a satellite study with spatial models in a minor journal, read as an abstract. The project's own prior-work note lists three unfilled items: the May 2025 Mediterranean step, a multi-country ground-monitor panel for 2020, and both steps in one design.
- After all seven other candidates failed, this one was still not gated. The project went instead to a coding idea of its own (R79).
- "One sea basin" is not disqualifying by the project's own count: 15 of 32 public-data Articles cover one country or less.
- A fair caution: the same design for the 2015 North European step was published in a transport journal, so the ceiling is modest.
- Right next step: the one-day count the search report specified (coastal sulphur-dioxide monitors with signal above the detection floor on both sides of May 2025).

### Closed too strictly, or by a prior commitment and not by evidence

**Targets that fell due (R75).**
- The count missed an arbitrary floor by 33 (367 against 400). The miss comes from a scope rule that excludes any emission target without a stated land-use scope. Scoring such targets both ways is the normal remedy; the project's own sensitivity gives 540.
- The decisive reason was a commitment made in advance not to write a renewables-only paper because another group "is ahead". The prior-work note shows that group has studied how ambitious targets were against past trend, not the share met by the deadline. My search found no cross-country figure for that share.
- 366 dated renewable targets in 135 countries, and the independent outcome series, are on disk. Scoring them takes about two days. The project stopped one step before learning the number.
- Right next step: score them under a plan fixed first, with emission targets on two land-use readings, and judge by the result.

**Fuel-price events (R74).**
- The count was 21 against 25, and 25 was tied to nothing. The event rule also excludes the reforms the paper would be about (Nigeria 2023, Indonesia 2022, Pakistan, Ghana), which is a flaw in the rule, not a fact about the world.
- The informative test was the placebo precision in stage B, about a day's work, and it never ran.
- I expect it would have failed (an expected effect near 2.5% against city-level noise several times larger). So the outcome is probably right and the reason wrong. Low priority.
- The second design (R76) was closed correctly: an exposure that correlates 0.43 with itself is no exposure.

**Attendance (R72).**
- The plan's own rule for a half-width between 0.5 and 1.0 was "report the largest effect the design could rule out". The project closed the line instead.
- The 0.90 is pessimistic: it comes from the most volatile attendance years on record, with one prior year as control. The conversion from attendance to chronic absenteeism (3 to 7) is the author's assumption.
- I agree the likely result is a bounded null, and that collecting state files now is not the best use of time. I do not agree it would be "a footnote". The predecessor paper in this journal reported an overall effect whose interval included zero (0.06 points, −0.01 to 0.13). A randomised bound on the same outcome is what turns a delivery count into a paper with a consequence.
- The federal file still stops at 2022–23 (checked today). The compiled 45-state file needs an e-mail.
- Right next step: write the attendance plan now, for the pooled 2022 and 2023 rounds, and run it when the 2025–26 data exist.

### Closed correctly

- **Trade bans (R77, R78).** The failure is deep: the register gives notification periods, not start dates. One gap: the standard source for dated, product-coded prohibitions in trade research, the UN trade agency's non-tariff measures database, appears nowhere in the plans or notes. Its portal returned an empty page to me, so I could not confirm access. Worth ten minutes of the owner's time in a browser before the question is called closed.
- **Climate-law coding (R79, R80).** Stopped for the right reason: whether anyone is bound sits in statute plus regulations. It should not have been started. It reused the project's own idea after an open search, and it has the same missing human check that already blocks the procurement audit.
- **Composites, the seven framings, and the "already bought" atlas.** Every composite scored below its parts. I agree.
- **Test scores (R55), neighbours (R58), street lighting (R49–R51, R53), rivers (R57–R62), and the gates of 4 December.** Correct. The street-light result refuted by its own placebo line is the best piece of discipline in the record. One loose end: the EU-wide river design was left "waiting" and never run or closed.
- **UK building grants (R41).** Correctly not claimed. But it is one of the few designs with a metered outcome, and its sample grows with every year of certificates. Park it with a date, do not bury it.

### Results kept that should not be, or bars that were too lenient

- The last two audit layers, the "binds buyers" layer and the ferry tonnes and cost, as listed in section 1.
- "Independent re-creation" of the lottery covers only the first two readings on the final sample. The consolidated table came from one analyst. The summary says so, but a paper should not say "independently re-created" without that limit.
- Text-audit agreement of κ 0.97 between two model coders (R43) is reported next to a headline figure. It is not evidence of accuracy.

## 3. Is there a paper at Nature-family level in these results?

Not at Nature. Not as a Nature Sustainability Article on what exists today. There are four candidates below that level, and one of them can be improved materially.

**Paper A. The lottery, with both rounds.**
- Claim: two national lotteries show that federal money for electric school buses was almost entirely additional at full subsidy, with one winner in nine dropping out, and show how far that holds at partial subsidy.
- Carried by: R54–R69 (2022 round), the cap bunching, the dropout gradient.
- Missing: the 2023 selection as drawn; 2023 outcomes by arm; ideally one measured consequence.
- Obtainable under the constraints: yes, probably, from the state news releases. If some states' releases are gone, a public-records request to the agency is the single relaxation.
- Sent to review, as it stands (one round): Nature Sustainability Article 5–8%, Analysis about 20%, Brief Communication 20–25%, Nature Communications 15–20%, Nature Climate Change under 5%.
- Sent to review, with a second round that replicates and a partial-subsidy contrast: Article 12–18%, Analysis 30–35%, Nature Communications about 30%, Nature Climate Change 5–8%, Nature under 2%.
- Strongest objection: no measured consequence; the cost and benefit figures are borrowed or mechanical.
- Honest alternative: Environmental Research Letters, or an economics field journal, at better than even odds.

**Paper B. The audit, reframed.**
- Claim: public procurement is a sixth of global emissions; numeric climate rules cover an eighth of that and almost none of construction; lawyers do not agree on what the rules require.
- Carried by: the two-model footprint, the statute coding down to the numeric layer, the product-group table, the law-firm agreement figures.
- Change from the project's version: lead with figures excluding China, drop the "binds buyers" layer, and move "above practice" and "monitored compliance" to supplementary material as a labelled attempt.
- Missing: a human check of the codes.
- Sent to review under present constraints: Nature Sustainability Analysis 15–20%, Nature Communications 10–15%, Nature Climate Change about 10%. With a human validator: 30–40%, about 25%, about 15%. As an Article anywhere: under 5%.
- Strongest objection: law coded by language models, and China at 47% of the denominator read from a handful of instruments.

**Paper C. A short paper on tracker reliability.**
- Claim: professional lawyers coding the same climate policy for the leading policy tracker agree little on what it requires.
- Carried by: the procurement agreement figures now. The archives on disk hold 1,164 completed surveys across all policy areas for 38 jurisdictions, 30 of them with two or more firms (my count). The project analysed only the procurement surveys (about 185).
- Missing: the all-domain computation, about a week. No human coders are needed, because the coders are the law firms.
- Sent to review: Brief Communication at Nature Sustainability or Nature Climate Change 10–15%; a policy field journal well above half. I found no published reliability figures for this tracker.
- Strongest objection: narrow interest; the tracker reconciles firms' answers before it scores.

**Paper D. Evidence for the EU procurement reform.**
- Claim: green criteria as now used cost nothing in competition because most are empty; the proposed 30% quality floor would change the winner in about 6% of awards at about 1% in price.
- Carried by: R2, R5, R12, R23, R29, R43. The Commission adopted its proposal on 9 September 2026, so the timing is live.
- Sent to review: Nature Sustainability Analysis under 10%; a field journal 50–60%.
- Strongest objection: associations, the EU only, no environmental outcome.

**Not a paper as it stands.** The ferry case without metered data, any composite, and the "already bought" atlas.

## 4. What the project missed

1. **The 2023 selection list is rebuildable from public pages** (section 2). It gives a second round, a randomised partial-subsidy arm, a cleaner comparison group and about twice the sample for any later outcome.
2. **District transport spending as a measured consequence.** The Census school-finance files report pupil-transportation spending by district. Fiscal 2024 was released on 7 May 2026; fiscal 2025 is due in spring 2027. Whether electric buses cut operating costs is central to the agency's 2026 redesign of the programme. No gate was run. My rough arithmetic puts the expected effect near 2% of transport spending in small districts against a half-width near 1.5%, which is marginal. A one-day power check on pre-lottery years would settle whether it is worth doing.
3. **Law-firm agreement across all policy areas,** from archives already on disk (Paper C).
4. **The product-group mismatch as the audit's headline.** Construction is 2.69 Gt with 0.07 Gt under any numeric rule; equipment is 0.70 Gt with 0.48 Gt. This contrast does not depend on the fragile baseline layer. Excluding China it still holds (4.6% against 37% of assessed emissions). Editors care because low-carbon construction materials are the declared priority of buy-clean policy.
5. **An untested data model inside a file already on disk.** The ferry market workbook (`/home/user/zdata/no_ferry/mo2026.xlsx`) contains a 368 kB embedded model with an energy table by connection, year and energy carrier. The research note records that its contents are "untested". The owner can open it in desktop Excel in ten minutes; earlier editions of the workbook should be tried too. It was last refreshed in 2021, so I put the chance of usable multi-year data at about one in four. If it is there, the ferry outcome becomes measured without contacting anyone.
6. **The renewable-target score** (section 2): data on disk, about two days.
7. **The earlier lottery team's public data and code deposit.** It can replace the assumed attendance conversion and the borrowed power benchmark with computed ones.

## 5. The honest ceiling

"A Nature-family paper" below includes Nature Communications. Figures are for publication within about a year, not for being sent to review.

| Condition | Best realistic outcome | Probability |
|---|---|---|
| Present constraints, nothing new | Lottery as a Brief Communication or Analysis, or at Nature Communications | 10–12%; Nature Sustainability Article about 3% |
| Present constraints, 2023 round recovered | Two-round lottery paper | 15–20%; Article 5–8% |
| Plus a human validator | Adds the audit as an Analysis | At least one paper 25–30% |
| Plus public-records requests | Norwegian ferry data (replies usually within days) give a measured ferry paper; the agency's 2023 list if the releases fail | At least one paper 25–30% |
| Plus free accounts | Opens new directions; changes little for results in hand | About the same as present constraints |
| Accepting an Analysis | This is already the realistic target | Analysis or Brief Communication at Nature Sustainability 10–12% now, 15–18% with the 2023 round |
| All relaxations together | Two or three submissions | At least one paper 35–40%; Article still 10–12% at most |

A sound field-journal paper from the lottery is available now at 70–80%.

## 6. Recommended plan

1. **Rebuild the 2023 selection list** from the state news releases and the public web archive; fix the plan first; re-run the count gate. Effort: two to three days. Changes: reopens the only route that raises the lottery's ceiling.
2. **Run the transport-spending power check** on pre-lottery years, and write the attendance plan for the pooled rounds. Effort: one to two days. Changes: decides whether a measured consequence exists now or only in 2027.
3. **Write the lottery paper** for Nature Communications or as a Nature Sustainability Analysis, with a named field-journal fallback. One human expert read before submission; no further simulated desk reviews. Effort: two to three weeks.
4. **Recast the audit** around the footprint, numeric coverage by product group and law-firm disagreement in all policy areas. Ask the owner to decide on a human validator; without one, send it to a field journal. Effort: one week, plus two to four weeks for the validator.
5. **Three small asks of the owner,** in one batch (about thirty minutes): open the ferry workbook's data model in Excel; check whether the UN non-tariff measures file downloads; decide whether to send the drafted Norwegian access requests.
6. **Only then test new directions:** the Mediterranean monitor count (one day) and the renewable-target score (two days). Choose by result. No further open search before these are done.

## 7. Process

**Where effort was wasted.**
- The review loop: seven framings and about a dozen simulated desk reviews, each patched to the last.
- About twenty gates on one family of designs (tender competition against a delivered outcome) that shared one flaw: the buyer's specification fixes the outcome.
- Re-testing questions already closed (the project logged this itself).
- R79 and R80: 1.3 million tokens on an idea with a known missing ingredient.
- Speed. Nearly everything dates from three days. Plans and results are minutes apart, leads are closed within hours, and the same class of summary error recurred three times in one day.

**Where discipline helped.**
- Placebo lines and specificity checks overturned results that looked publishable: the street-light contrast (R49), the ferry electricity result (R42, randomisation p = 0.005 before its placebo), and the gate ratios built on clustered errors with few treated units (R17).
- Independent re-creation and fresh review caught real errors: a join on missing keys that falsely electrified 15 connections, subtotals counted twice, 76.0 against 76.2.
- Splitting gates so that the exposure is frozen before any outcome is opened.
- The failure log, and one generated table as the only source of summary numbers.

**What to do differently.**
- Tie every bar to power or to what a reader would count. For ledger papers a round number (400 targets, 300 bans, 25 events) is not a test.
- Before closing anything, search the project's own notes for what would repair it. The 2023 round was closed against a note written the same day.
- Record whether a closure rests on evidence or on a prior commitment, and revisit the commitments when everything else has failed.
- After an open search, do not fall back on an in-house idea while the search's top-ranked candidate is untested.
- Batch small by-hand requests to the owner early.
- Stop using simulated reviewers as probability meters.
- Choose the journal after the result exists, and be willing to take a good field-journal paper.

## Web sources for this review

Opened:
- [Federal chronic absenteeism files](https://eddataexpress.ed.gov/resources/reports-and-files/chronic-absenteeism-data)
- [Compiled district absenteeism tracker](https://www.returntolearntracker.net/)
- [Agency news release naming Wisconsin's 2023 selectees](https://www.epa.gov/node/289892)
- [UN non-tariff measures portal (returned an empty page)](https://trainsonline.unctad.org/home)

Seen in search results only:
- [Nature Sustainability 2023 attendance paper, bibliographic record](https://ideas.repec.org/a/nat/natsus/v6y2023i7d10.1038_s41893-023-01088-7.html)
- [Census school-finance release, 7 May 2026](https://www.census.gov/newsroom/press-releases/2026/school-system-finances.html)
- [Commentary on the Commission's September 2026 procurement proposal](https://sustainablefutures.linklaters.com/post/102o5g2/eu-public-procurement-act-esg-aspects-of-the-commissions-proposal)
- [Consultancy estimate of procurement's share of global emissions](https://www.weforum.org/publications/green-public-procurement-catalysing-the-net-zero-economy/)
- [Policy tracker methodology](https://climatepolicymonitor.ox.ac.uk/methodology)
