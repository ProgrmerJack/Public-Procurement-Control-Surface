# R79: how much of the world's climate law binds anyone to a number? Prior-work check and pilot (plan written 2026-12-06 before any law text is opened)

## Where this comes from
After eight candidate directions closed, I reviewed every result in the project. Its one distinctive asset is a
validated method: reading each legal instrument from its own text and coding it in layers (R45/R46: 116
instruments, three coders, one retrieving texts independently; agreement 0.76–0.84). Applied to procurement it
showed that binding numeric rules cover 2.1% of the emissions the listed rules claim. This plan asks the same
question of climate law in general, using the policy index the author uploaded on 2026-12-06 (2,266 laws in 198
countries, with a link to the text of nearly every one).

## Sentence the paper would fill
"Of N climate laws in M countries, X% bind an identifiable party to a quantified obligation, Y% of those carry a
deadline and name who is responsible, and Z% attach any consequence to failure; laws with a binding number cover
W% of global emissions."

## Population and frame
Laws (not policies, strategies or UN submissions) in the climate domain supplied to the index by the research
institute that maintains the reference database of climate laws, having a main document with a source link:
**1,492 laws in 179 countries.** Main texts are in English for 576, Spanish 194, French 104, German 62, and about
thirty other languages. Laws from other providers (505 nature laws and others) are outside the frame.

## Step 1: prior work (before any text is opened)
One thorough search for any cross-country measurement of how binding climate laws are: by the database's own
institute, by the document project that hosts the index, by legal scholars, or by anyone using language models on
legislative text; and for studies relating bindingness, rather than counts or stringency, to emissions.
Verdict as in R73: taken, partly taken (stating exactly what is left), or open. **If taken, this plan stops.**

## Step 2: pilot on 30 laws (only if step 1 does not return "taken")
**Sample:** a simple random sample of 30 from the frame, seed 20261206, drawn and saved before this plan was
committed (`research_notes/Climate law bindingness pilot/sample_30.csv`, checksum 8e823461…). I have seen its
countries, languages and link hosts, nothing else.

**Codes for each law, each with the article number and a verbatim quote (original language and English):**
* L1 *legal instrument*: the text is legislation with operative provisions (act, decree, regulation), not a
  strategy or plan filed as a law.
* L2 *obligation*: at least one operative provision obliges an identifiable party (a named public body, a class
  of firms, households) to do something bearing on emissions or adaptation. Provisions that only declare aims,
  create a body or fund without duties, or enable a minister to act if they wish, do not count.
* L3 *number*: at least one L2 obligation is quantified (a level, share, cap, rate, standard or quantity).
* L4 *deadline*: that quantified obligation has a date.
* L5 *responsible body*: the text names who must deliver or enforce it.
* L6 *consequence*: failure triggers anything: a penalty on private parties (6a), a duty on government to report,
  explain or correct, or review by an independent body or court (6b), or nothing (6c).
* Descriptors: main instrument type (target-setting or framework; regulatory standard or mandate; tax or subsidy;
  institutional; planning or procedural; information); main addressee (government or private parties);
  mitigation, adaptation or both; whether the text delegates the number to later regulation (coded separately
  as "number delegated", which does not count as L3).
* Each layer is coded yes, no, or cannot tell, the last with the reason.

**Procedure.** Coder A retrieves each text by plain request from its source link (or, failing that, from the
index's own page for the document) and codes all 30. Coder B codes a fixed subset of 15 (every second law in
sample order) blind to A's codes, from the texts A saved. Neither sees this project's earlier results.

**Pilot bars, fixed now.**
* P1 *retrieval*: full text obtained by plain request for at least 21 of 30 (70%).
* P2 *codability*: among retrieved laws, at least 85% have every layer coded yes or no with a quote.
* P3 *agreement*: on the 15 double-coded laws (those retrieved), raw agreement of at least 80% on each of L2, L3
  and L6, and no layer with agreement below 70%.
* P4 *languages*: at least 8 non-English laws coded, and agreement on them not more than 15 points below the
  English ones.
* P5 *check against an existing coding*: every sampled law that the index flags as a framework law is coded by us
  as target-setting or framework type; disagreements are listed.
The shares of laws at each layer are reported with their counts. With 30 laws they are indications, not results,
and no claim is made from them.

## What would close what
* P1 failing: the frame cannot be sampled without bias by plain requests; the design would need the author to
  fetch texts, or a restriction to hosts that open, stated as such.
* P2 or P3 failing: the layers as defined cannot be coded reliably from legislative text; one revision of the
  codebook is allowed under a new number, tested on a fresh sample.
* All passing: a full-sample plan (size, stratification, emission weighting, validation sets, cost) is written
  and reviewed before any further law is opened.

## Limits known in advance
A law that binds no one may be given force by regulations outside the sample ("number delegated" is recorded for
this reason); amendments after the main text are not read in the pilot; whether a law is still in force is taken
from the index, not verified; the layer "above existing practice" used for procurement is not attempted.

## Step 1 result: prior work (`research_notes/Climate law bindingness pilot/prior_work.md`; 2026-12-06)
**Verdict of the search: partly taken; what is left is broad and can carry a headline alone.** The pilot proceeds.
* Exists, at small scale or at the wrong grain:
  * framework laws only: 43 of 46 coded by the database's own institute on four accountability elements (about a
    quarter carry penalties or orders, about half any corrective action, 5 have judicial oversight; the authors
    call the coding "largely subjective"); about 34 scored by the World Bank on 12 elements;
  * a classifier for quantified, dated targets over 24,583 mentions in 201 governments' documents, which does not
    code who is bound, who is responsible or any consequence, and does not separate laws from policies;
  * a 73,625-policy dataset with a "binding force" field set by the document's legal form, not by its content;
  * law-firm surveys for 37–39 jurisdictions; 18 EU laws annotated at passage level.
* Not found: any reading of each law's text for obligation, number, deadline, responsible body and consequence
  across the whole body of climate laws; the emissions covered by laws with a binding number; a test of whether
  counting laws overstates binding content.
* Numbers a result will be set against: over 1,500 laws in the database; 75 framework laws in 69 countries, over
  30 with legally binding emission targets (October 2025); net zero in law in 27–31 jurisdictions; "direct climate
  laws in 56 countries covering 53% of emissions" (IPCC, 2020); about 40% of database entries are acts of
  parliament and 60% executive instruments (the 2020 emissions study).
* **Rivals, and this is the main risk:** the institute and the document project already run a target classifier
  over all documents, announced further classifiers in 2022 and published a binding-target count in October 2025.
  They could produce a version of this at any time.
* Pitfalls to carry into the full design: numbers that sit in delegated regulations; amendments and versions;
  executive instruments against acts; targets binding only procedurally (a 2026 study of Nordic laws); the
  database's inclusion rule ("demonstrably motivated by climate change concerns", with exceptions).
* Validation sets identified: the 43 framework-law codes (a table in a PDF), the World Bank scores (PDF), the
  18 annotated EU laws (open), the open target passages.
* Search limits: about 60 index and web queries; several publisher pages and the institute's own site returned
  cookie or bot pages; conference programmes barely searched.
* Retrieval note for the pilot: the database's own site answered a plain request with a cookie banner only. The
  coder may keep cookies as a browser does, and may use the document project's own page or file store for the
  same document; nothing beyond that.

## Step 2 result: the pilot (`results/revival/r79_pilot_agreement.json`; coder files in `research_notes/Climate law bindingness pilot/`; 2026-12-06)
| Bar | Required | Found | |
|---|---|---|---|
| P1 retrieval | 21 of 30 | 29 retrieved; 27 usable (1 not the sampled law, 1 a scan without text) | met |
| P2 every layer coded yes or no | 85% of retrieved laws | coder A 24 of 28 (85.7%; 82.8% of 29); coder B 11 of 14 (78.6%) | **not met** on the stricter reading |
| P3 agreement on 14 double-coded laws | 80% on L2, L3, L6; none under 70% | L2 100%, L3 85.7%, L6 100%; L1 and L5 100%, L4 85.7% | met |
| P4 languages | 8 non-English coded; gap of 15 points or less | 19 coded; on L3, 100% (6 English) against 75% (8 others) | **not met on L3** (two laws) |
| P5 framework flag | flagged laws coded as framework type | 2 flagged; coder A both; coder B coded one as "institutional" | one disagreement |

* Every disagreement between the coders is "no" against "cannot tell". There is no case of "yes" against "no".
* The "cannot tell" cases come from four gaps in my definitions, not from the texts being unreadable: whether a
  condition for receiving a tax credit is an obligation; whether a rate set by a formula whose value is left to an
  order is a number; whether a global temperature aim inside a duty sentence is a quantified obligation; and
  whether a general constitutional duty "in accordance with law" is operative.
* Depth of reading is a weakness: a 273-page act was coded from one section and its headings.
* Both coders are language models of the same family reading the same saved texts, so their agreement overstates
  what independent human coders would reach. The same caveat applied to R43 and R45.
* **What one coder found, as indications only (28 laws):** an obligation on an identifiable party in 20; a
  quantified obligation in 5; with a deadline in 4; a responsible body named in 21; any consequence in 19 (a penalty
  on private parties in 12, a duty on government in 7). The second coder, on 14: 11, 3, 3, 11 and 11.
* **What the sample contains:** besides energy and climate acts, a national constitution, a law creating an
  awareness day, the articles of association of a state company, an authorisation for one land-reclamation
  project, and several general environment acts in which climate is marginal.
* **Decision.** The method works where the definitions are clear and breaks where they are silent. As the plan
  provides, one revision of the codebook is made under a new number (R80) and tested on a fresh sample. Cost of the
  pilot: about 1.1 million tokens (search 0.24, coder A 0.50, coder B 0.37).
