# R50: electricity contract renewal timing and street-light switch-off — design phase only (outcome masked)

Written 2026-12-05. A new design with its own number; R49 stays closed and on the record. This file fixes a design
phase in which no night-light or switch-off data are loaded. Nothing is estimated on the outcome until every stop
rule below is passed and a second, separate plan is committed.

Disclosure: the lead already knows from R49 that switch-off in 2022–23 rose smoothly with commune size and persisted.
That knowledge does not inform cohort definitions here, which depend only on contract dates.

## Idea
Replace commune size with the date at which the electricity supply contract covering a commune was renewed. Contracts
signed before the 2022 price spike and still running through it shielded their buyers; contracts renewed during it
did not. Renewal dates were set by earlier contract lengths, before anyone knew of the crisis.

## Sentence each outcome would change (only if the design phase passes)
* Effect: "Communes whose supply contract was renewed during the 2022–23 price spike switched off street lighting X
  points more than communes of the same size still under an earlier contract, and Y% of the gap remained in 2025."
* No effect with a strong first stage: "Communes facing a three-fold price difference switched off at the same rate:
  the wave was not a response to price."

## Design-phase tasks (no outcome data)
1. From award notices already held (TED, eForms, French DECP): every French electricity-supply award 2018–2025 by
   a commune, an intercommunal body or an energy syndicate; notification date, duration, start date where given,
   price form (fixed, indexed) from the text, estimated volume and value.
2. Assign each commune a renewal cohort: (a) direct buyers by their own contract; (b) members of a syndicate's
   purchasing group, only where the member list is in the notice or the syndicate's published documents. Communes
   assigned merely because they lie in a syndicate's territory are kept in a separate, flagged set.
3. First stage on price, not spending: unit price (value ÷ volume) by award date; and, if open metered data exist,
   public-lighting kWh by commune and year (grid operators' open data), to be scouted.
4. Balance across cohorts on 2021 population, receipts, personnel spending, pre-2022 electricity spending per
   inhabitant, lighting-competence membership, region.
5. Attrition: share of communes with a usable contract date, by size band.

## Stop rules (all must hold, else the design is closed and logged)
* At least 30 independent buyers and 1,000 communes in each of the two main cohorts (renewed with effect
  2022-07..2023-06; locked until at least 2023-12 by a contract signed before 2021-09), counting only set (a) and
  the verified part of set (b).
* Unit price computable for at least half of the awards, and awards notified in 2022-03..2022-12 priced at least
  1.5 times those notified in 2020-01..2021-06, with a first-stage F above 20 using buyer-clustered errors.
* No cohort difference in pre-2022 covariates larger than 0.2 standard deviations after region fixed effects.
* Fixed-price share of the "locked" cohort at least two thirds (an indexed contract does not shield).

## Design-phase result (2026-12-05; outcome never loaded; `results/revival/r50_design_phase.json`): all four stop rules fail
* Contracts: 6,509 French electricity-supply awards 2018–2025 from 1,973 buyers.
* Cohorts: 237 communes renewed during the spike and 36 locked (bar 1,000 each). Only 2.9% of communes have a usable
  contract date; 0.3% of communes with 6–9 employees. None of the 15 largest syndicates publishes a member list.
* Price: a unit price can be computed for 20 awards (0.3%); no first stage.
* Balance: differences up to 0.49 standard deviations. Price form unknown for 99.7% of awards.
* Diagnosis: public notices cannot show which contract covers a small commune or at what price. The question (did
  price exposure drive switch-off?) is not answered either way. This design is closed.
* What the phase found that opens another route: grid operators publish metered annual electricity use by commune
  and activity code. With the commune accounts this could give each commune's realised price per kWh, which is the
  exposure itself. That is taken up as a separate design (R51).
