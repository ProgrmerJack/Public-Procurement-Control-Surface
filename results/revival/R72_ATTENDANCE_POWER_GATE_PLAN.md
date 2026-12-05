# R72: can the lottery detect an effect on school attendance? Power gate (plan written 2026-12-05, 20:10 UTC, before any computation)

## Why this, and what I got wrong before
The one randomised paper this journal has published on school buses (the earlier diesel-rebate lotteries) measured
attendance. A measured attendance effect of electric buses, from the 2022 lottery, is the direct route from the
present delivery result to an Article. I recorded that route as closed on 2026-12-05 (R55) for two reasons that do
not close it:
* "absenteeism is published only to 2022–23" was true of the one federal file I used. District chronic absenteeism
  for 2023–24 and 2024–25 exists: a compiled tracker reports it for 45 states (no bulk download; the file is given
  on request), and state education agencies publish it.
* power was computed for test scores only. It was never computed for attendance.

## This stage: power only, from pre-lottery data on disk. No winner-versus-loser comparison of any attendance outcome.
1. Sample: the main lottery sample (369 selected, 889 non-selected priority districts; R69).
2. Outcome: district chronic absenteeism rate (share of pupils missing 10% or more of days), federal files for
   2021–22 and 2022–23, already on disk. Coverage of the sample in each year is reported.
3. Precision: the half-width (1.96 standard errors) of a selected-minus-non-selected difference in the change
   2021–22 to 2022–23 with state fixed effects, obtained by permuting selection within state 2,000 times. The real
   labels are used only to fix arm sizes by state; the realised difference is not computed or printed.
   Also the half-width for the level in 2022–23 controlling for 2021–22, the same way.
4. The same half-widths restricted to (a) districts in the smallest two thirds by enrolment, where an award
   replaces a larger share of the fleet, and (b) with each district weighted by the share of its fleet replaced
   where fleet size is on file; coverage reported.
5. Benchmark, read from the earlier lottery studies on disk (the funder's research report and the journal article
   text available): every attendance effect with its standard error, sample and the share of fleet replaced.
   **Conversion assumption, fixed now and labelled as mine:** one percentage point of attendance rate corresponds to
   3 to 7 points of chronic absenteeism across districts; if the report gives a better-founded figure, that is used
   and said so.
6. **Bar, fixed now: half-width at or below 0.5 percentage points of chronic absenteeism** on the best of the
   pre-specified versions in items 3 and 4. At that precision an effect of one point would be distinguishable.
   * At or below 0.5: proceed to obtain 2023–24 and 2024–25 data (the compiled file on request by the author, and
     state files for the largest applicant states collected directly), under a plan written before any outcome is
     read.
   * Between 0.5 and 1.0: report the largest effect the design could rule out, and say that a null would be
     informative only against the upper end of the benchmark.
   * Above 1.0: attendance cannot be decided with this lottery; recorded as such with the numbers, and not
     reopened unless a second round's selection list appears.

## What this cannot do
It cannot say whether an effect exists. It says only whether collecting the later years is worth the effort.
