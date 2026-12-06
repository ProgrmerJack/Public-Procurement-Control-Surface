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
