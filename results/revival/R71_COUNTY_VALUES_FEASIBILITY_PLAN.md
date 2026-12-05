# R71: county-level benefit values from the valuation's public replication deposit (feasibility stage; plan written 2026-12-05 before any download)

## Why
Three desk reviews agree the allocation result's weak point is its input: six county-class averages read from one
figure of the published valuation. The valuation's authors deposited their code and inputs publicly. If their model
can be run, it yields a per-bus health value for each county and bus vintage, which would replace the six averages
with about 3,100 county values and let the allocation be redone application by application.

## This stage only decides whether that is possible. It produces no result for the paper.
1. Download the deposit from its public repository page (open access; no login). If any file is behind a login,
   browser check or request form, it is not fetched and the stage ends there.
2. Inventory: files, sizes, licence or terms of use (quoted), language and packages, what the code writes, and
   whether county-level per-mile or per-bus health values by vintage are an output or an intermediate.
3. Whether the environment can run it (interpreter, packages, memory, time), tested on the smallest step that
   exercises the inputs.
4. **Reproduction gate, if it runs:** the six county-class per-bus values and the national average printed in the
   paper (85,800; 43,200; 39,600; 26,400; 20,400; 16,800; 43,800) must be reproduced within 2%, and the printed
   per-mile values within rounding. If not, the county values are not used.
5. Report: possible or not, with the reason; time and disk needed; any terms that restrict reuse.

## Fixed now, for the stage after this one (only if the gate passes)
The allocation would be redone with county values, by application, holding dollars as awarded and the state
constraint as drawn, for the same rules as R70 (as run; proportional among priority applicants; proportional among
all applicants; priority applicants ranked), with the "all applicants ranked" rule kept only as an outer limit.
The named sentence stays the same as R70's. A ratio for the ranked-within-priority rule below 1.2 or above 2.5
would mean the six-class version was misleading and R70's figures would be withdrawn in favour of the new ones.

## Limits known in advance
County values still leave out exposure on the bus and still assume one vintage everywhere; the vintage of the
buses scrapped remains unknown. This improves the input's resolution, not its scope.

## Status, 2026-12-05: not run
Launching this stage was refused by the session's permission check (it involves installing an interpreter and
running third-party code). I have not worked around that. Nothing was downloaded or installed. The stage waits on
the author's explicit go-ahead; the plan above is unchanged.
