"""R44b — Stage 2 legal audit of Oxford CPM procurement tools (design: results/revival/R44_PATH1_DESIGN.md).
Input: $ZD/oxcpm/cpm_procurement_surveys.parquet (r44a). Tool-level value per variable = majority across firms;
ties -> upper scenario 1, lower scenario 0 (both reported). Inter-firm agreement among tools coded by >= 2 firms:
percent agreement on all firm pairs and Krippendorff's alpha (nominal, multiple coders, missing allowed).
Output: results/revival/r44b_cpm_audit.json, $ZD/oxcpm/cpm_tools.parquet"""
import os, json, itertools
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
D = pd.read_parquet(f"{ZD}/oxcpm/cpm_procurement_surveys.parquet")
V = ["status_in_force", "applies_mandatory", "env_required", "env_allowed_only", "numeric", "optout", "sanction_any", "implemented", "enforced"]
def kalpha(units):   # list of lists of codes (per unit, values from coders), nominal
    units = [u for u in units if len(u) >= 2]; vals = sorted({v for u in units for v in u}); ix = {v: i for i, v in enumerate(vals)}
    o = np.zeros((len(vals), len(vals)))
    for u in units:
        m = len(u)
        for a, b in itertools.permutations(range(m), 2): o[ix[u[a]], ix[u[b]]] += 1/(m - 1)
    n = o.sum(); nc = o.sum(1); do = n - np.trace(o); de = (n*n - (nc**2).sum())/(n - 1)
    return float(1 - do/de) if de > 0 else float("nan")
R = {"surveys": int(len(D)), "tools": int(D.tool_id.nunique()), "jurisdictions": int(D.jurisdiction.nunique())}
agree = {}
multi = D.groupby("tool_id").filter(lambda g: g.firm_n.nunique() >= 2)
for v in V:
    units = [g[v].tolist() for _, g in multi.groupby("tool_id")]
    pairs = [a == b for u in units for a, b in itertools.combinations(u, 2)]
    agree[v] = {"tools": len(units), "pct_agree": round(100*np.mean(pairs), 1), "alpha": round(kalpha(units), 3)}
R["inter_firm_agreement"] = agree
T = D.groupby(["jurisdiction", "tool_id"]).agg(tool=("tool", "first"), firms=("firm_n", "nunique"),
        **{f"{v}_mean": (v, "mean") for v in V}).reset_index()
for v in V:
    T[f"{v}_lo"] = (T[f"{v}_mean"] > 0.5).astype(int); T[f"{v}_hi"] = (T[f"{v}_mean"] >= 0.5).astype(int)
T.to_parquet(f"{ZD}/oxcpm/cpm_tools.parquet")
R["tools_in_force"] = {"lower": int(T.status_in_force_lo.sum()), "upper": int(T.status_in_force_hi.sum())}
# review #7: each scenario uses its own in-force set and its own thresholds throughout
R["share_tools_pct"] = {}; R["checkbox_inflation"] = {}
for scen, suf in [("lower", "_lo"), ("upper", "_hi")]:
    inf = T[T["status_in_force" + suf] == 1]
    R["share_tools_pct"][scen] = {v: round(100*inf[v + suf].mean(), 1) for v in V if v != "status_in_force"}
    mand = inf["applies_mandatory" + suf] == 1
    R["checkbox_inflation"][scen] = {"mandatory_tools": int(mand.sum()),
        "mandatory_without_required_env_content_pct": round(100*(mand & (inf["env_required" + suf] == 0)).sum()/max(1, mand.sum()), 1),
        "mandatory_with_numeric_pct": round(100*(mand & (inf["numeric" + suf] == 1)).sum()/max(1, mand.sum()), 1)}
inf = T[T.status_in_force_hi == 1]
J = inf.groupby("jurisdiction").agg(tools=("tool_id", "size"), any_mandatory=("applies_mandatory_hi", "max"),
        any_env_required=("env_required_hi", "max"), any_numeric=("numeric_hi", "max"))
R["jurisdictions_with_upper"] = {c: int(J[c].sum()) for c in ["any_mandatory", "any_env_required", "any_numeric"]}
R["jurisdiction_table"] = J.to_dict("index")
json.dump(R, open(OUT/"r44b_cpm_audit.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in R.items() if k != "jurisdiction_table"}, indent=1, default=str))
# ---- robustness of inter-firm agreement (requested check): exact-statute matches and substantive answers only ----
ok_tools = D.groupby("tool_id").filter(lambda g: g.firm_n.nunique() >= 2 and g.match.isin(["first", "docnum", "src"]).all()
                                       and (g.answered_cells >= 30).all())
rob = {}
for v in V:
    units = [g[v].tolist() for _, g in ok_tools.groupby("tool_id")]
    pairs = [a == b for u in units for a, b in itertools.combinations(u, 2)]
    rob[v] = {"tools": len(units), "pct_agree": round(100*np.mean(pairs), 1) if pairs else None, "alpha": round(kalpha(units), 3) if units else None}
R["inter_firm_agreement_robust"] = rob
R["robust_rule"] = "tools coded by >= 2 firms, all surveys matched by first occurrence, shared legal number or identical cited source (no word-overlap merges), and every survey with >= 30 answered section-3 cells"
json.dump(R, open(OUT/"r44b_cpm_audit.json", "w"), indent=1, default=str)
print("ROBUST", json.dumps(rob))
