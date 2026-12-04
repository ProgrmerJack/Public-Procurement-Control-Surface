"""R29 — Policy display for the proposed EU 30% quality floor (COM(2026) 590 final, Art. 98(4): quality criteria >= 30% of
total points; Art. 98(5) derogation where quality is secured by specifications/performance conditions).
Uses the cleaned R23 pivotality frame (single-lot eForms awards 2024-01..2026-11; $FRAME).
(1) Award shares by regime: price-only; quality share < 30%; quality share >= 30%; criteria/weights missing.
(2) Within country x CPV2 x year: P(winner != lowest tender) and log premium over the lowest tender by regime,
    reference = price-only (associational: buyers choose the regime), CRV1 by buyer.
(3) Implied effect if every award below the floor moved to >= 30% quality without derogation:
    share of all awards whose winner would change = sum_k share_k x (rate_{>=30} - rate_k), and the implied mean premium.
Output: results/revival/r29_quality_floor_policy.json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
d = pd.read_parquet(os.environ["FRAME"])
def regime(r):
    if r.crit == "price-only": return "price_only"
    if r.crit == "quality/cost" and r.qual_w == r.qual_w: return "q_ge30" if r.qual_w >= 30 else "q_lt30"
    return "missing"
d["regime"] = d.apply(regime, axis=1)
R = {"n": int(len(d)), "shares": d.regime.value_counts(normalize=True).round(4).to_dict()}
m = d[d.regime != "missing"].copy()
for k in ["q_lt30", "q_ge30"]: m[k] = (m.regime == k).astype(int)
est = {}
for y in ["non_lowest", "prem"]:
    t = pf.feols(f"{y} ~ q_lt30 + q_ge30 | cty", data=m, vcov={"CRV1": "buyer"}).tidy()
    est[y] = {k: {"b": round(float(t.loc[k].Estimate), 4), "se": round(float(t.loc[k]["Std. Error"]), 4)} for k in ["q_lt30", "q_ge30"]}
R["within_cty_vs_price_only"] = est
raw = m.groupby("regime")[["non_lowest", "prem"]].mean().round(4).to_dict("index"); R["raw_rates"] = raw
sh = m.regime.value_counts(normalize=True)
b_nl = {"price_only": 0.0, "q_lt30": est["non_lowest"]["q_lt30"]["b"], "q_ge30": est["non_lowest"]["q_ge30"]["b"]}
b_pr = {"price_only": 0.0, "q_lt30": est["prem"]["q_lt30"]["b"], "q_ge30": est["prem"]["q_ge30"]["b"]}
below = ["price_only", "q_lt30"]
R["implied_if_all_below_floor_move_to_ge30"] = {
    "share_of_awards_below_floor": round(float(sh[below].sum()), 4),
    "additional_winner_changes_pp_of_all_awards": round(float(sum(sh[k]*(b_nl["q_ge30"]-b_nl[k]) for k in below))*100, 2),
    "additional_mean_log_premium_all_awards": round(float(sum(sh[k]*(b_pr["q_ge30"]-b_pr[k]) for k in below)), 4),
    "caveat": "price-only vs quality contrasts are associational (regime chosen by buyers); Art. 98(5) derogations would reduce the affected share"}
json.dump(R, open(OUT/"r29_quality_floor_policy.json", "w"), indent=1); print(json.dumps(R, indent=1))
