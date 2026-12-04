# R45 human validation: instructions for the author

This is the one step a model cannot do. Until it is done, the R45 codes are labelled "model-coded, human validation
pending".

## What to code
1. Open `R45_HUMAN_VALIDATION_SHEET.csv`. It has 40 rows:
   * 30 random tools, 6 per batch, drawn with seed 45;
   * the 10 tools carrying the most numeric coverage.
2. For each row, read only its `excerpt_file`, under `research_notes/R45 statute coding/excerpts/`.
   * Do not open `r45_statute_codes_adjudicated.csv`, any `coderA_*` or `coderB_*` file, or the agreement files
     until you have finished.
3. Fill in the codes following `R45_STATUTE_CODING_PROTOCOL.md`. Each takes 1 or 0:

| Code | Question |
|---|---|
| `in_force_ref` | Is it in force on 2025-12-31? |
| `binding_on_buyers` | Does it oblige buyers? "Shall" or "must" counts; guidance, "may" and "should" do not. |
| `env_requirement` | Does it oblige buyers to apply an environmental criterion or specification to named products? "Consider" counts as 0. |
| `numeric` | Does that requirement carry a quantified threshold? |

4. Fill in the scope and tier columns:
   * `scope_env` and `scope_numeric`: groups from vehicles, energy, buildings_ops, construction, equipment, food,
     other and all, separated by semicolons;
   * `tiers`: central, subnational, both or sectoral.

Expect about 5–10 minutes per tool, so about 4–6 hours in all.

## Scoring
Save the sheet and run:

    python3 scripts/revival/r45d_human_validation.py score

This writes `r45_human_validation.json`, with agreement and Cohen's κ between your codes and the adjudicated codes.
Report it in the paper whatever it shows.
