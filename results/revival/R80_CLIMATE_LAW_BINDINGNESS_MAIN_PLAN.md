# R80: how much of the world's climate law binds anyone to a number? Revised codebook and main sample (plan written 2026-12-06 after the R79 pilot, before any law in the main sample is opened)

## Sentence the paper would fill
"Of the climate laws in the reference database (1,492 laws, 179 countries), X% oblige an identifiable party to
meet a number; Y% attach a deadline to it; Z% attach any consequence to failure. Weighted by national emissions
the share is W%. The rest declare aims, create bodies, set procedures or offer incentives."

## What I have seen before writing this
The R79 pilot on 30 laws under the first codebook: its counts (a quantified obligation in 5 of 28 for one coder, 3
of 14 for the other), its four definitional gaps and its retrieval routes. Nothing from the main sample except the
languages and the number of framework-law flags in its first 60 rows.

## Frame and sample
The frame is as in R79: 1,492 laws. The 30 pilot laws are set aside and reported separately, because they were
coded under the first codebook. The remaining 1,462 were shuffled with seed 20261207 and the first 270 saved in
order (`research_notes/Climate law bindingness pilot/sample_main_order_270.csv`, checksum 68841a27…). Laws are
taken in that order in batches of 60. A law that cannot be retrieved, or whose linked file is not the law, stays
in the denominator of the retrieval rate and is not replaced.

## Codebook, version 2 (changes from R79 are the decision rules; the layers are the same)
**Identity first.** Before coding, confirm from the text that it is the law in the sample row. An amending act
alone, a different act, or a scan without a text layer is recorded as "not usable" and not coded.

**L1 legal instrument.** Legislation with operative provisions.

**L2 obligation.** At least one provision obliges an identifiable party to do or not do something that the law
itself connects to greenhouse gases, energy use or supply, fuels, land-use carbon, or adaptation to climate
impacts. Decision rules:
* a declaration of aims or principles, the creation of a body, fund or plan without a duty to act on it, and a
  permissive power ("may") are not obligations;
* a condition for receiving a benefit that a party is free not to take (a subsidy, a tax credit, a voluntary
  scheme) is not an obligation; it is recorded as the descriptor "conditional incentive";
* a condition for carrying on a regulated activity (a licence condition, a product or building standard, a
  blending or quota duty, a duty to pay a tax or levy) is an obligation on those who carry on the activity;
* a general duty of the state or of citizens stated without an identifiable action ("the state shall protect
  the climate in accordance with law") is not an obligation; it is recorded as "general duty";
* a duty on a public body to produce a plan, strategy or report is an obligation (procedural).
Also recorded: whether the link to climate or energy is explicit in the text or inferred by the coder.

**L3 number.** Two kinds, coded separately:
* **L3s, substantive:** an L2 obligation whose content is a quantity of the thing regulated: an emission level
  or reduction, an energy or fuel quantity, share or efficiency level, an area, a blending share, a cap or quota,
  or the rate of a tax or levy. The number must be readable in the law, or computable from the law's own text
  without a further legal act.
* **L3p, procedural:** a number that only sets how often or how widely a procedural duty applies (reporting every
  two years; audits covering 90% of energy use; a decision within 90 days).
Not a number for either: a global aim (a temperature goal) or a national ambition with no obligated party; an
appropriation; a threshold defining who is covered; a penalty amount. Where the law leaves the number to a later
order or regulation, L3s is "no" and "number delegated" is "yes".
The headline uses L3s.

**L4 deadline.** A date or period attached to the L3s obligation. Not applicable (coded "no") where L3s is "no".

**L5 responsible body.** The text names who must deliver or enforce the L2 obligation.

**L6 consequence.** 6a: a penalty or sanction on private parties for breach of an L2 obligation. 6b: a duty on
government to report, explain or correct, or review by an independent body or a court, tied to the law's
obligations. 6c: none. Where L2 is "no", L6 is "no".

**"Cannot tell" is reserved for text that is missing or illegible.** Doubt about how a definition applies is
resolved by the rules above to "yes" or "no" and flagged "low confidence" with a sentence saying why.

**Reading rule.** The complete extracted text is searched by machine for obligation verbs in the law's language
and for numerals, percentages and years; the coder reads every sentence that is hit, in its article, and records
the number of hits and that all were read. For texts of 40 pages or fewer the whole text is read. For omnibus
acts the climate, energy and environment parts are read in full and the rest through the hits.

**Descriptors.** Main instrument type; main addressee; mitigation, adaptation or both; legal form as the text
states it (act of a legislature, executive decree or regulation, constitution, other); whether the text is the
original, a consolidated version or an amendment.

Each "yes" carries an article number and a verbatim quote (original language and English).

## Batch 1 is the test of the revised codebook
Coder A retrieves and codes rows 1–60. Coder B codes the even-numbered rows (30 laws) blind, from the saved texts.
**Bars, fixed now:**
* B1 retrieval: at least 42 of 60 usable (70%).
* B2 codability: at least 90% of usable laws with every layer "yes" or "no" for each coder.
* B3 agreement on double-coded usable laws: at least 85% on each of L2, L3s and L6, and no "yes" against "no"
  conflict on L3s in more than 10% of laws.
* B4 languages: at least 10 non-English laws double-coded; agreement on L3s not more than 15 points below English.
* B5 low-confidence flags on L3s in no more than 20% of usable laws. (If the rules settle doubts only by flagging
  a fifth of the sample, the definitions are still not doing the work.)
* B6 reading rule followed: every usable law has its hit count and the statement that all hits were read.
**If any bar fails, the design stops.** There is no further codebook revision.

## If batch 1 passes
* Batches 2 to 5 follow in sample order to a total of 300 usable or attempted rows of the 270 plus a further draw
  from the same shuffled order if needed, with every fourth law double-coded. Disagreements are settled by a third
  coder who sees both sets of quotes and the text, under the same rules.
* Estimates: shares of laws at each layer with Wilson 95% intervals; by legal form, instrument type, decade and
  World Bank income group; and weighted so that each country counts in proportion to its 2023 greenhouse gas
  emissions (each law weighted by its country's emissions divided by that country's number of laws in the frame).
* Checks against existing codings: the database's framework-law flag; the published codes for 43 framework laws
  where they fall in the sample.
* **Not claimed from a sample:** that a given country has no law binding anyone to a number, or the share of
  global emissions "covered". That would need every law of a country to be read and is a separate step.
* Expected cost, from the pilot's rates: batch 1 about 1.8 million tokens; the full 300 about 7 to 8 million.

## Limits known in advance
Numbers that sit in delegated regulations are outside the texts read ("number delegated" records how often);
amendments after the linked text are not followed; whether a law is in force is taken from the index; the two
coders are language models, and no human coder is available, so agreement overstates human agreement; the frame
is one database's definition of a climate law.

## Review by a second analyst before batch 1 (2026-12-06), and my decision: the design stops here. No main-sample law was opened.
**The reviewer's verdict, as given:** "even if batch 1 passes, a careful referee would not accept it as a
measurement. The headline would rest on 4 to 5 yes cases per 30, a definition that decides the result (taxes,
blending and delegation), and same-model coders. It would pass as a transparent, descriptive taxonomy of statutory
numbers."

**What it showed, checked against the pilot files:**
* Under the revised rules the pilot's quantified cases are 4 of 28, and they are two fuel-blending shares and two
  tax or levy rates. **None is an emission cap, an emission-reduction duty, or a product or building standard.**
  A tax rate binds no one to a quantity. A reader would not take "obliges a party to meet a number" to mean these.
* About 10 of 28 pilot laws leave their numbers to later orders or regulations. Primary legislation normally works
  that way. So "few laws state a number in the statute" is partly a fact about how law is drafted, not about
  whether anyone is bound: the definition builds the headline in.
* The rules still leave a choice on the case that matters most for framework laws: whether "the State shall cut
  emissions by 40%" is a quantified duty on an identifiable party or a general duty of the state.
* Two of my bars could not fail: with "cannot tell" banned for doubt, the codability bar is met by construction,
  and the low-confidence cap depends on coders choosing to flag.
* With about one "yes" in six, 85% raw agreement is reached by two coders who answer "no" throughout. An
  informative test needs at least 15 positives in the double-coded set, which a random 30 will almost never give.
* A machine search for "obligation verbs" is not workable across thirty languages, several without word
  boundaries, and "all hits read" in a 273-page act is a statement, not evidence.
* The emissions weighting is ill-defined for the European Union, for non-states and for sampled countries, and it
  is not "emissions covered".
* The consequence layer (19 of 28) is inflated by review and reporting clauses.

**Why I stop instead of patching.** Each defect could be patched, and the reviewer supplied the patches. But the
central one cannot: whether anyone is bound to a number is a property of a country's statute together with its
delegated regulations, not of one database entry, and the two coders are language models with no human check. A
country-level census that follows delegation would be the valid design. For emission targets that is close to
what the database's own institute has already published for framework laws (over 30 with legally binding targets;
accountability coded for 43), and it would need legal expertise to be believed.

**Diagnosis.** The question is sound and open at scale. The law-level statute-text design cannot answer it to the
standard of a measurement; it can yield a descriptive taxonomy. That would suit a data journal, not this target.
**My earlier estimate (25–35% as an Article if the pilot held) was too high.** After this review I would put a
taxonomy at about 10% as an Article here.

**Cost and what it bought.** About 1.3 million tokens (search, two coders, review). It ended a line that would
have cost 7 to 8 million before the same objection arrived.

**Kept from the pilot:** the observation that the counted "climate laws" in a random 30 include a constitution, an
awareness-day law, a state company's articles and a single project's authorisation, and that none of 28 obliges
anyone to an emission level in the statute itself. With 28 laws these are illustrations, not estimates.
