"""R15 — further green-procurement mandate designs (sources: Nature_Sustainability_Revival/MANDATES_RESEARCH.md).
 (A) Lithuania: Gov. Resolution 1133 as amended by No. 478 (2021): >=10% of value from 1 Jul 2021, >=50% 2022, 100% from 2023,
     all authorities. DiD vs Latvia+Estonia (and vs 10 CEE countries); dose and post; buyer x CPV3 and CPV3 x year FE.
     First stage: green award-criteria text share. Data: TED CSV 2016-2023.
 (B) Norway: >=30% environmental weighting from 1 Jan 2024 (FOR-2023-08-01-1305). Exploratory only: Norway's switch to eForms
     coincides with the rule, and Norwegian eForms notices rarely fill green flags (no observable first stage).
 Pooled mandate estimate = inverse-variance mean of Italy CAM, CVD (R7) and Lithuania (post vs Baltic).
Env: TEDCSV_DIR (ted_awards_2012_2023.parquet, cvd_awards.parquet built by R7 inputs). Output results/revival/r15_mandates_extended.json"""
import os, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; TD = os.environ.get("TEDCSV_DIR", "tedcsv")
def co(m, k): t = m.tidy().loc[k]; return {"b": round(t.Estimate, 5), "se": round(t["Std. Error"], 5), "p": round(t["Pr(>|t|)"], 4), "N": int(m._N)}
d = duckdb.sql(f"""select country, substr(cpv8,1,3) cpv3, "year", n_offers, green_crit, has_crit_txt, buyer from '{TD}/ted_awards_2012_2023.parquet'
  where n_offers between 1 and 200 and not coalesce(framework,false) and "year">=2016 and country in ('LT','LV','EE','PL','FI','SK','CZ','SI','HR','HU')""").df()
d["sb"] = (d.n_offers == 1).astype(float); d["g"] = d.green_crit.astype(float); d["ltc"] = (d.country == "LT").astype(int)
d["dose"] = np.select([d.year <= 2020, d.year == 2021, d.year == 2022], [0.0, 0.05, 0.5], 1.0)*d.ltc
d["post"] = ((d.year >= 2022) & (d.ltc == 1)).astype(int); d["cy"] = d.cpv3+"_"+d.year.astype(str); d["bc"] = d.buyer+"_"+d.cpv3
A = {"raw": d[d.country.isin(["LT", "LV", "EE"])].groupby(["country", "year"]).agg(sb=("sb", "mean"), n=("sb", "size")).round(4).reset_index().to_dict(orient="records")}
for nm, sub in [("vs_LV_EE", d[d.country.isin(["LT", "LV", "EE"])]), ("vs_CEE10", d)]:
    A[nm] = {}
    for y, s2 in [("first_stage_green_text", sub[sub.has_crit_txt]), ("single_bid", sub)]:
        yy = "g" if y.startswith("first") else "sb"
        A[nm][y] = {"dose": co(pf.feols(f"{yy} ~ dose | bc + cy", data=s2, vcov={"CRV1": "buyer"}), "dose"),
                    "post": co(pf.feols(f"{yy} ~ post | bc + cy", data=s2, vcov={"CRV1": "buyer"}), "post")}
for yy in range(2016, 2024): d[f"e{yy}"] = ((d.year == yy) & (d.ltc == 1)).astype(int)
ev = " + ".join(f"e{yy}" for yy in range(2016, 2024) if yy != 2020)
A["event_study_ref2020"] = {}
for y, s2 in [("g", d[d.has_crit_txt]), ("sb", d)]:
    m = pf.feols(f"{y} ~ {ev} | bc + cy", data=s2, vcov={"CRV1": "buyer"})
    A["event_study_ref2020"][y] = {i[1:]: {"b": round(r.Estimate, 4), "se": round(r["Std. Error"], 4)} for i, r in m.tidy().iterrows()}
a = pd.read_parquet(f"{TD}/cvd_awards.parquet"); a = a[a.country.isin(["NO", "SE", "DK", "FI"])].copy()
a["sb"] = (a.n_offers == 1).astype(float); a["g"] = a.green.astype(float); a["q"] = pd.PeriodIndex(a.ym, freq="M").asfreq("Q").astype(str); a["cpv3"] = a.cpv8.str[:3]
B = {"caveat": "eForms switch coincides with the rule in Norway; Norwegian eForms rarely report green flags -> exploratory"}
for lag in ["2024-01", "2024-07"]:
    a["post"] = ((a.ym >= lag) & (a.country == "NO")).astype(int)
    B[f"post_from_{lag}"] = {y: co(pf.feols(f"{y} ~ post | country^cpv3 + cpv3^q", data=a, vcov={"CRV1": "cpv3"}), "post") for y in ["sb", "g"]}
r7 = json.load(open(OUT/"r7_green_mandates.json"))
est = [("Italy CAM", r7["italy_CAM"]["main"]["b"], r7["italy_CAM"]["code_permutation"]["null_sd"]),
       ("Clean Vehicles Directive", r7["clean_vehicles_directive"]["staggered_all"]["sb"]["b"], r7["clean_vehicles_directive"]["staggered_all"]["sb"]["se"]),
       ("Lithuania", A["vs_LV_EE"]["single_bid"]["post"]["b"], A["vs_LV_EE"]["single_bid"]["post"]["se"])]
w = np.array([1/s**2 for _, _, s in est]); b = np.array([x for _, x, _ in est]); pb = float((w*b).sum()/w.sum()); pse = float(1/np.sqrt(w.sum()))
R = {"lithuania": A, "norway_exploratory": B, "pooled_mandates": {"components": [{"design": n, "b": x, "se": s} for n, x, s in est],
     "b": round(pb, 4), "se": round(pse, 4), "ci95": [round(pb-1.96*pse, 4), round(pb+1.96*pse, 4)]}}
json.dump(R, open(OUT/"r15_mandates_extended.json", "w"), indent=1, default=float)
print(json.dumps({"LT_vs_LV_EE": A["vs_LV_EE"], "LT_vs_CEE": A["vs_CEE10"], "NO": B, "pooled": R["pooled_mandates"]}, indent=1, default=float))
