"""R14 — magnitudes on one consistent sample (TED CSV award values, frameworks excluded, values capped at EUR 500m):
emissions embodied in single-bid awards (EXIOBASE weights), excess cost of single bids (R5 premia), cost of applying green
criteria to the same contracts (R5 green premium), and an EU ETS carbon-price benchmark. Env: TEDCSV_DIR, DEPOSIT.
Output results/revival/r14_magnitudes.json. Values are notified values -> order-of-magnitude only."""
import os, json
from pathlib import Path
import duckdb, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
T = os.environ.get("TEDCSV_DIR", "tedcsv")+"/ted_awards_2012_2023.parquet"; PQ = os.environ.get("DEPOSIT", "deposit")+"/procurement_awards_2012_2023.parquet"
P = json.load(open(OUT/"r5_green_criteria_legacy.json"))["price"]
b_sb = P["sb_buyer_FE"]["sb"]["b"]; b_2 = -P["bidder_count_profile"]["C(nb)[T.2]"]["b"]
g = P["green_MEAT_buyer_FE"]["g"]; g_hi = g["b"]+1.96*g["se"]
ci = duckdb.sql(f"select cpv_division, any_value(carbon_kg_per_usd) ci from '{PQ}' where source='TED' and cpv_division is not null group by 1").df()
q = duckdb.sql(f"""select "year", n_offers=1 sb, least(award_value,5e8) v, cpv2 from '{T}' where n_offers between 1 and 200
                  and not coalesce(framework,false) and country<>'UK' and award_value>=1e3""").df()
q["ci"] = q.cpv2.map(dict(zip(ci.cpv_division, ci.ci))).fillna(0.2); q["e"] = q.v*q.ci*1.1/1e9   # Mt CO2e (EUR->USD 1.1)
y = q.groupby("year").apply(lambda d: pd.Series({"value_bn": d.v.sum()/1e9, "sb_value_bn": d[d.sb].v.sum()/1e9, "emis_Mt": d.e.sum(), "sb_emis_Mt": d[d.sb].e.sum()}))
y["sb_emis_share"] = y.sb_emis_Mt/y.emis_Mt
base = y.loc[2012:2016, "sb_emis_share"].mean(); y["extra_uncontested_Mt_vs_2012_16"] = (y.sb_emis_share-base)*y.emis_Mt
y["excess_cost_bn_central"] = y.sb_value_bn*(1-np.exp(-b_sb)); y["excess_cost_bn_conservative"] = y.sb_value_bn*(1-np.exp(-b_2))
y["green_criteria_cost_bn_on_sb_contracts"] = y.sb_value_bn*(np.exp(g["b"])-1); y["green_cost_bn_upper95"] = y.sb_value_bn*(np.exp(g_hi)-1)
for p in [70, 90]: y[f"carbon_value_bn_of_sb_emissions_at_EUR{p}"] = y.sb_emis_Mt*p/1e3
w = y.loc[2019:2023]
R = {"premia": {"single_bid_log": b_sb, "two_bid_log": b_2, "green_log": g["b"], "green_log_upper95": g_hi},
     "by_year": y.round(3).to_dict(orient="index"),
     "avg_2019_2023": w.mean().round(2).to_dict(),
     "ratios_2019_2023": {"excess_cost_over_green_cost_central": round(float((w.excess_cost_bn_central/w.green_criteria_cost_bn_on_sb_contracts).mean()), 2),
                          "excess_cost_conservative_over_green_cost_upper95": round(float((w.excess_cost_bn_conservative/w.green_cost_bn_upper95).mean()), 2),
                          "excess_cost_central_over_carbon_value_at_EUR90": round(float((w.excess_cost_bn_central/w["carbon_value_bn_of_sb_emissions_at_EUR90"]).mean()), 2)},
     "scope_note": "TED-visible above-threshold awards only (~1/4-1/3 of EU public procurement); notified values; EXIOBASE sector weights."}
json.dump(R, open(OUT/"r14_magnitudes.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["premia", "avg_2019_2023", "ratios_2019_2023"]}, indent=1, default=float))
