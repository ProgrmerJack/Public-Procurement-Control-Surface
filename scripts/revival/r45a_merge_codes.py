"""R45a: merge the two blind statute coders, report agreement, apply the author's adjudications.
Inputs: research_notes/R45 statute coding/coderA_*.csv, coderB_*.csv; frame = frame.csv (107 tools) plus
frame_china.csv (9 China tools, batch CN; protocol Amendment 1); results/revival/r45_adjudications.csv
(tool_id, field, value, reason) for every disagreement.
Outputs: results/revival/r45_statute_codes_adjudicated.csv (codes + _A/_B columns, 116 tools), r45_coder_agreement.json
(top-level 'agreement' = the original 107 tools, unchanged; 'agreement_china' = the 9 China tools), r45_disagreements.csv
(fields still to adjudicate, if any)."""
import json, glob
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; N = ROOT/"research_notes"/"R45 statute coding"
FC = ["tool_id", "jurisdiction", "tool", "batch"]
F0 = pd.read_csv(N/"frame.csv")[FC]; FCN = pd.read_csv(N/"frame_china.csv")[FC]
F = pd.concat([F0, FCN], ignore_index=True)
assert F.tool_id.notna().all() and F.tool_id.is_unique, "frame tool_id must be non-null and unique across frame.csv + frame_china.csv"
ORIG, CHINA = set(F0.tool_id), set(FCN.tool_id)
def load(pat):
    d = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob(str(N/pat)))], ignore_index=True)
    return d.drop_duplicates("tool_id", keep="last").set_index("tool_id")
A, B = load("coderA_*.csv"), load("coderB_*.csv")
BIN = ["text_found", "in_force_ref", "binding_on_buyers", "env_requirement", "numeric"]
SCOPE = ["scope_env", "scope_numeric"]; GROUPS = ["vehicles", "energy", "buildings_ops", "construction", "equipment", "food", "other", "all"]
def num(s): return pd.to_numeric(s, errors="coerce")
def gset(x): return {g.strip().lower() for g in str(x).split(";") if g.strip() and g.strip().lower() != "nan"}
def kappa(a, b):
    a, b = np.asarray(a, int), np.asarray(b, int); po = (a == b).mean(); pe = a.mean()*b.mean() + (1 - a.mean())*(1 - b.mean())
    return float((po - pe)/(1 - pe)) if pe < 1 else float("nan")
M = F.set_index("tool_id").join(A.add_suffix("_A"), how="left").join(B.add_suffix("_B"), how="left")
def check_groups(frame, cols, what):
    """an unknown product-group name in any scope cell is an error, never silently ignored"""
    for col in cols:
        bad = sorted({g for x in frame[col] for g in gset(x)} - set(GROUPS))
        if bad: raise ValueError(f"{what}: unknown product group(s) {bad} in column {col}; allowed {GROUPS}")
check_groups(M, [c + s_ for c in SCOPE for s_ in ("_A", "_B")], "coder files")
def agreement(M):
    """percentage agreement / kappa per code and per scope group for the tools in M; returns (agreement dict, disagreement rows)"""
    agree, dis = {}, []
    for c in BIN:
        a, b = num(M[c + "_A"]), num(M[c + "_B"]); ok = a.notna() & b.notna()
        # downstream codes are compared only where both coders found text and judged the tool in force
        if c not in ("text_found", "in_force_ref"): ok &= num(M.text_found_A).eq(1) & num(M.text_found_B).eq(1)
        agree[c] = {"n": int(ok.sum()), "pct_agree": round(100*float((a[ok] == b[ok]).mean()), 1) if ok.any() else None,
                    "kappa": round(kappa(a[ok], b[ok]), 2) if ok.sum() > 1 else None}
        for t in M.index[ok & (a != b)]: dis.append((t, c, M.at[t, c + "_A"], M.at[t, c + "_B"]))
    for c in SCOPE:
        both = num(M.env_requirement_A).eq(1) & num(M.env_requirement_B).eq(1)
        if c == "scope_numeric": both &= num(M.numeric_A).eq(1) & num(M.numeric_B).eq(1)
        agree[c] = {}
        for g in GROUPS:
            a = [g in gset(x) for x in M.loc[both, c + "_A"]]; b = [g in gset(x) for x in M.loc[both, c + "_B"]]
            if sum(a) + sum(b) == 0: continue
            agree[c][g] = {"n": int(both.sum()), "pct_agree": round(100*float(np.mean(np.array(a) == np.array(b))), 1), "kappa": round(kappa(a, b), 2)}
        for t in M.index[both]:
            if gset(M.at[t, c + "_A"]) != gset(M.at[t, c + "_B"]): dis.append((t, c, M.at[t, c + "_A"], M.at[t, c + "_B"]))
    for c in ["tiers"]:
        ok = M[c + "_A"].notna() & M[c + "_B"].notna(); a, b = M.loc[ok, c + "_A"].str.lower().str.strip(), M.loc[ok, c + "_B"].str.lower().str.strip()
        agree[c] = {"n": int(ok.sum()), "pct_agree": round(100*float((a == b).mean()), 1)}
        for t in a.index[a != b]: dis.append((t, c, M.at[t, c + "_A"], M.at[t, c + "_B"]))
    return agree, dis
agree, dis = agreement(M.loc[M.index.isin(ORIG)])          # original 107 tools: exactly as before China was added
agree_cn, dis_cn = agreement(M.loc[M.index.isin(CHINA)])    # China tools, reported separately
dis = dis + dis_cn
D = pd.DataFrame(dis, columns=["tool_id", "field", "coder_A", "coder_B"])
ADJ = RES/"r45_adjudications.csv"
adj = pd.read_csv(ADJ, dtype=str) if ADJ.exists() else pd.DataFrame(columns=["tool_id", "field", "value", "reason"])
adjk = {(r.tool_id, r.field): r.value for r in adj.itertuples()}
missing = D[[(t, f) not in adjk for t, f in zip(D.tool_id, D.field)]]
missing.to_csv(RES/"r45_disagreements.csv", index=False)
out = M.copy()
for c in BIN + SCOPE + ["tiers"]:
    out[c] = out[c + "_A"]
unknown_adj = sorted({t for t, _ in adjk} - set(out.index))
if unknown_adj: raise ValueError(f"adjudications for tool_ids not in the frame: {unknown_adj}")
for (t, f), v in adjk.items(): out.at[t, f] = v
check_groups(out, SCOPE, "adjudicated scopes")
for c in BIN: out[c] = num(out[c]); out[c + "_A"] = num(out[c + "_A"]); out[c + "_B"] = num(out[c + "_B"])
out.reset_index().to_csv(RES/"r45_statute_codes_adjudicated.csv", index=False)
adj_t = lambda S_: int(sum(t in S_ for t, _ in adjk))
R = {"n_tools_frame": int(len(F0)), "coded_A": int(M.loc[M.index.isin(ORIG)].text_found_A.notna().sum()), "coded_B": int(M.loc[M.index.isin(ORIG)].text_found_B.notna().sum()),
     "agreement": agree, "n_disagreements": int(sum(t in ORIG for t in D.tool_id)), "n_unadjudicated": int(sum(t in ORIG for t in missing.tool_id)),
     "n_adjudicated": int(len(adj)),
     "china": {"n_tools_frame": int(len(FCN)), "coded_A": int(M.loc[M.index.isin(CHINA)].text_found_A.notna().sum()),
               "coded_B": int(M.loc[M.index.isin(CHINA)].text_found_B.notna().sum()), "agreement": agree_cn,
               "n_disagreements": int(sum(t in CHINA for t in D.tool_id)), "n_unadjudicated": int(sum(t in CHINA for t in missing.tool_id)),
               "n_adjudicated_rows": adj_t(CHINA), "disagreements": [list(r) for r in D[D.tool_id.isin(CHINA)].itertuples(index=False, name=None)]},
     "n_unadjudicated_all": int(len(missing))}
json.dump(R, open(RES/"r45_coder_agreement.json", "w"), indent=1); print(json.dumps(R, indent=1))
