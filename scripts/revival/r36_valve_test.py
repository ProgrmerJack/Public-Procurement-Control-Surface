"""R36 — Slack-valve coding agreement and the pre-specified tests (results/revival/R35_VALVE_RULE.md, amendment A1).
Stage 1 (agreement): two blind coders ($ZD/slack/valve_c1/valve_codes.csv, valve_c2/valve_codes.csv); Krippendorff's
alpha (nominal, OPEN/CLOSED; UNKNOWN treated as missing) and raw agreement; writes the disagreement list.
Stage 2 (tests; runs only if results/revival/r36_valve_adjudicated.csv exists, adjudicated from the quoted texts):
  H1: measured cells without headroom (slack) deliver ~0 beyond the counterfactual; compare with binding cells.
  H2: among BINDING cells with measured delivery, CLOSED close a larger share of headroom than OPEN: difference in
      medians, exact one-sided permutation p over valve labels.
Outputs: results/revival/r36_valve_agreement.json, r36_valve_test.json"""
import os, json, itertools
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; ZD = os.environ["ZD"]
a = pd.read_csv(f"{ZD}/slack/valve_c1/valve_codes.csv"); b = pd.read_csv(f"{ZD}/slack/valve_c2/valve_codes.csv")
m = a[["cell_id", "code", "valve_types", "confidence"]].merge(b[["cell_id", "code", "valve_types", "confidence"]], on="cell_id", suffixes=("_1", "_2"))
for s in ["_1", "_2"]: m["code" + s] = m["code" + s].str.strip().str.upper()
both = m[m.code_1.isin(["OPEN", "CLOSED"]) & m.code_2.isin(["OPEN", "CLOSED"])]
def alpha_nominal(x, y):
    vals = sorted(set(x) | set(y)); idx = {v: i for i, v in enumerate(vals)}; o = np.zeros((len(vals),)*2)
    for p, q in zip(x, y): o[idx[p], idx[q]] += 1; o[idx[q], idx[p]] += 1
    n = o.sum(); nc = o.sum(1); do = n - np.trace(o); de = (n*n - (nc**2).sum())/(n - 1)
    return 1 - do/de if de > 0 else np.nan
A = {"cells": int(len(m)), "both_codable": int(len(both)), "raw_agreement_pct": round(float((both.code_1 == both.code_2).mean())*100, 1),
     "alpha_nominal": round(float(alpha_nominal(both.code_1, both.code_2)), 3),
     "counts_coder1": m.code_1.value_counts().to_dict(), "counts_coder2": m.code_2.value_counts().to_dict(),
     "disagreements_or_unknown": m[(m.code_1 != m.code_2)].to_dict("records")}
json.dump(A, open(RES/"r36_valve_agreement.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in A.items() if k != "disagreements_or_unknown"}, indent=1))
print(m[m.code_1 != m.code_2].to_string())
adj = RES/"r36_valve_adjudicated.csv"
if adj.exists():
    v = pd.read_csv(adj)[["cell_id", "valve_final"]]
    at = pd.read_csv(RES/"slack_atlas_adjudicated.csv")[["cell_id", "instrument", "class_final"]]
    d = pd.read_csv(RES/"r35_delivery_measures.csv").merge(at, on="cell_id").merge(v, on="cell_id")
    T = {"measured_cells": d[["cell_id", "instrument", "class_final", "valve_final", "delta_pp", "headroom_closed", "counterfactual"]].to_dict("records")}
    nohead = d[d.headroom_pp.isna()]; T["H1_no_headroom_delta_pp"] = nohead.set_index("cell_id").delta_pp.to_dict()
    bind = d[(d.class_final == "binding") & d.headroom_closed.notna() & d.valve_final.isin(["OPEN", "CLOSED"])]
    c = bind[bind.valve_final == "CLOSED"].headroom_closed.values; o = bind[bind.valve_final == "OPEN"].headroom_closed.values
    T["H2"] = {"n_closed": len(c), "n_open": len(o), "closed": sorted(map(float, c)), "open": sorted(map(float, o))}
    if len(c) >= 3 and len(o) >= 3:
        obs = np.median(c) - np.median(o); allv = np.concatenate([c, o]); cnt = tot = 0
        for comb in itertools.combinations(range(len(allv)), len(c)):
            mask = np.zeros(len(allv), bool); mask[list(comb)] = True
            tot += 1; cnt += (np.median(allv[mask]) - np.median(allv[~mask])) >= obs - 1e-12
        T["H2"].update({"median_diff": round(float(obs), 3), "perm_p_one_sided": round(cnt/tot, 4), "permutations": tot, "decision": "tested"})
    else:
        T["H2"]["decision"] = "too few cells (<3 in a group): valves demoted to Discussion per rule"
    json.dump(T, open(RES/"r36_valve_test.json", "w"), indent=1, default=str); print(json.dumps(T, indent=1, default=str))
