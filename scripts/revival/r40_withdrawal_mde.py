"""R40 — (1) Are more demanding rules withdrawn more often? Withdrawal = V4 (deferred, revoked, replaced, repealed,
rescinded within three years) coded by BOTH blind valve coders (R36). Headroom proxy for all codable cells =
100 x (1 - ex-ante attainment) (R33 positions). Exact permutation test of the difference in mean headroom (withdrawn
minus not), one-sided as suggested by the review, and Fisher's exact test of withdrawal for binding vs other classes.
(2) Minimum detectable effects (80% power, 5% two-sided: 2.8 x SE) for the null delivery estimates.
Output: results/revival/r40_withdrawal_mde.json"""
import json, itertools
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import fisher_exact
RES = Path(__file__).resolve().parents[2]/"results"/"revival"
x = pd.read_csv(RES/"fig1_slack_atlas_data.csv")[["cell_id", "instrument", "class_final", "x"]]
v = pd.read_csv(RES/"r36_valve_adjudicated.csv")
v["withdrawn"] = (v.valve_types_c1.fillna("").str.contains("V4") & v.valve_types_c2.fillna("").str.contains("V4")).astype(int)
d = x.merge(v[["cell_id", "withdrawn"]], on="cell_id"); d["head"] = 100*(1 - d.x)
w, o = d[d.withdrawn == 1]["head"].values, d[d.withdrawn == 0]["head"].values
obs = w.mean() - o.mean(); allv = d["head"].values; k = len(w); cnt = tot = 0
for comb in itertools.combinations(range(len(allv)), k):
    m = np.zeros(len(allv), bool); m[list(comb)] = True; tot += 1; cnt += (allv[m].mean() - allv[~m].mean()) >= obs - 1e-9
tab = pd.crosstab(d.class_final == "binding", d.withdrawn); OR, pf = fisher_exact(tab.values)
R = {"withdrawn_cells": d[d.withdrawn == 1][["cell_id", "instrument", "class_final", "head"]].to_dict("records"),
     "n_withdrawn": int(k), "n_cells": int(len(d)), "mean_headroom_withdrawn": round(float(w.mean()), 1), "mean_headroom_other": round(float(o.mean()), 1),
     "perm_p_one_sided": round(cnt/tot, 4), "permutations": tot,
     "withdrawal_rate_binding": round(float(d[d.class_final == "binding"].withdrawn.mean()), 3), "withdrawal_rate_other": round(float(d[d.class_final != "binding"].withdrawn.mean()), 3),
     "fisher_p_two_sided": round(float(pf), 3)}
dm = pd.read_csv(RES/"r35_delivery_measures.csv"); u = json.load(open(RES/"r38_unit_headroom.json"))
c = pd.read_csv(Path(__file__).resolve().parents[2]/"data"/"revival"/"ca_state_fleet_zev.csv"); pre = c[c.fy_start.between(2014, 2016)]
res = pre.actual_pct - np.polyval(np.polyfit(pre.fy_start, pre.actual_pct, 1), pre.fy_start); sd = float(np.sqrt((res**2).sum()/max(len(pre)-2, 1)))
R["mde_pp"] = {"CA_ICT_cell": round(2.8*float(dm[dm.cell_id == 3].se_pp.iloc[0]), 1),
               "CA_ICT_slack_agencies": round(2.8*u["ICT"]["slack_se"], 1), "CA_ICT_binding_agencies": round(2.8*u["ICT"]["binding_se"], 1),
               "CA_fleet_trend_residual_sd_pp": round(sd, 2), "CA_fleet_note": "trend fitted on 3 pre-rule years; the residual SD is not a sampling SE",
               "ferry_battery_share": round(2.8*float(dm[dm.cell_id == 7].se_pp.iloc[0]), 1)}
json.dump(R, open(RES/"r40_withdrawal_mde.json", "w"), indent=1); print(json.dumps(R, indent=1))
