"""R45e: law-firm tracker checkboxes (Oxford CPM surveys, tool-level firm majority >= 0.5) vs the statute-text codes
(adjudicated, R45), for tools with text found and in force on 2025-12-31. Output: results/revival/r45_tracker_vs_statute.json"""
import os, json
from pathlib import Path
import pandas as pd
RES = Path(__file__).resolve().parents[2]/"results"/"revival"
S = pd.read_parquet(f"{os.environ['ZD']}/oxcpm/cpm_procurement_surveys.parquet")
T = S.groupby("tool_id").agg(t_mand=("applies_mandatory", "mean"), t_env=("env_required", "mean"), t_num=("numeric", "mean"), t_inforce=("status_in_force", "mean"))
C = pd.read_csv(RES/"r45_statute_codes_adjudicated.csv").set_index("tool_id").join(T, how="inner")
out = {"n_tools_text_found": int((C.text_found == 1).sum()),
       "tracker_in_force_but_statute_not": sorted(C[(C.text_found == 1) & (C.t_inforce >= 0.5) & (C.in_force_ref == 0)].index)}
D = C[(C.text_found == 1) & (C.in_force_ref == 1)]
for tk, sk, name in [("t_mand", "binding_on_buyers", "binding"), ("t_env", "env_requirement", "env"), ("t_num", "numeric", "numeric")]:
    t = (D[tk] >= 0.5).astype(int); s_ = D[sk].astype(int)
    out[name] = {"n": int(len(D)), "tracker_yes": int(t.sum()), "statute_yes": int(s_.sum()), "both_yes": int((t & s_).sum()),
                 "tracker_yes_statute_no": sorted(D.index[(t == 1) & (s_ == 0)]), "tracker_no_statute_yes": sorted(D.index[(t == 0) & (s_ == 1)]),
                 "pct_agree": round(100*float((t == s_).mean()), 1),
                 "precision_of_tracker_yes": round(float((t & s_).sum()/max(1, t.sum())), 2)}
json.dump(out, open(RES/"r45_tracker_vs_statute.json", "w"), indent=1)
for k in ["binding", "env", "numeric"]: print(k, {a: (b if not isinstance(b, list) else len(b)) for a, b in out[k].items()})
print("tracker in force, statute not:", out["tracker_in_force_but_statute_not"])
