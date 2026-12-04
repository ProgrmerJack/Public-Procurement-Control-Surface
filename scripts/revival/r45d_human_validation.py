"""R45d: human-validation kit (pre-specified in R45_STATUTE_CODING_PROTOCOL.md) and, once filled, scoring.
Sample: 30 tools with text found, stratified by batch (6 per batch), seed 45, plus the 10 tools carrying the most
adjudicated numeric coverage (ICIO, central) not already sampled. The human coder works from the excerpt files only,
blind to the model codes.
Mode 'make' writes results/revival/R45_HUMAN_VALIDATION_SHEET.csv (codes blank) if it does not exist.
Mode 'score' compares the filled sheet with the adjudicated codes: % agreement and Cohen's kappa per code.
Usage: python3 r45d_human_validation.py make|score"""
import sys, json, os
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; N = ROOT/"research_notes"/"R45 statute coding"
SHEET = RES/"R45_HUMAN_VALIDATION_SHEET.csv"
C = pd.read_csv(RES/"r45_statute_codes_adjudicated.csv")
CODES = ["in_force_ref", "binding_on_buyers", "env_requirement", "numeric"]; SCOPES = ["scope_env", "scope_numeric"]
if sys.argv[1] == "make":
    if SHEET.exists(): sys.exit(f"{SHEET} exists; not overwritten")
    pool = C[C.text_found == 1]
    rng = np.random.default_rng(45)
    samp = []
    for b, g in pool.groupby("batch"):
        samp += list(rng.choice(sorted(g.tool_id), size=min(6, len(g)), replace=False))
    os.environ.setdefault("ZD", "/home/user/zdata")
    sys.path.insert(0, str(ROOT/"scripts"/"revival")); import r45b_statute_coverage as cv
    P = cv.load_P("icio"); contrib = []
    for _, t in C[(C.numeric == 1) & (C.in_force_ref == 1)].iterrows():
        res, _, _ = cv.coverage(C[C.tool_id == t.tool_id], P); contrib.append((t.tool_id, res["numeric"]["Gt"]))
    top = [t for t, v in sorted(contrib, key=lambda x: -x[1]) if t not in samp][:10]
    rows = [{"tool_id": t, "tool": C.set_index("tool_id").at[t, "tool"], "why_sampled": "random" if t in samp else "top numeric",
             "excerpt_file": str(N/"excerpts"/(t.replace("#", "_") + ".md")), **{c: "" for c in CODES + SCOPES + ["tiers", "notes"]}}
            for t in samp + top]
    pd.DataFrame(rows).to_csv(SHEET, index=False); print(f"wrote {len(rows)} rows to {SHEET}")
elif sys.argv[1] == "score":
    H = pd.read_csv(SHEET, dtype=str).set_index("tool_id"); A = C.set_index("tool_id")
    out = {}
    for c in CODES:
        h = pd.to_numeric(H[c], errors="coerce"); a = A.loc[H.index, c]; ok = h.notna() & a.notna()
        if ok.sum() < 2: out[c] = {"n": int(ok.sum())}; continue
        x, y = h[ok].astype(int).values, a[ok].astype(int).values; po = (x == y).mean(); pe = x.mean()*y.mean() + (1 - x.mean())*(1 - y.mean())
        out[c] = {"n": int(ok.sum()), "pct_agree": round(100*po, 1), "kappa": round((po - pe)/(1 - pe), 2) if pe < 1 else None}
    json.dump(out, open(RES/"r45_human_validation.json", "w"), indent=1); print(json.dumps(out, indent=1))
