"""R5 — green award criteria vs competition and price, TED 2012-2023 (official CSV), plus buyer adoption event study.
Env: TEDCSV_DIR (ted_awards_2012_2023.parquet), DEPOSIT (carbon weights). Output: results/revival/r5_green_criteria_legacy.json"""
import os, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
T = os.environ.get("TEDCSV_DIR", "tedcsv") + "/ted_awards_2012_2023.parquet"
PQ = os.environ.get("DEPOSIT", "deposit") + "/procurement_awards_2012_2023.parquet"
R = {}
def tid(m, keep=None):
    t = m.tidy(); t = t if keep is None else t.loc[keep]
    return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4)} for i, r in t.iterrows()} | {"N": int(m._N)}
ci = duckdb.sql(f"select cpv_division, any_value(carbon_kg_per_usd) ci from '{PQ}' where source='TED' and cpv_division is not null group by 1").df()
cim = dict(zip(ci.cpv_division, ci.ci))
R["green_share_by_year"] = duckdb.sql(f"""select "year", avg(case when has_crit_txt then green_crit::int end) g from '{T}' group by 1 order by 1""").df().set_index("year").g.round(4).to_dict()
# 1. award-level: green criteria vs single bid / bidders (awards with criteria text)
d = duckdb.sql(f"""select *, substr(cpv8,1,4) cpv4 from '{T}' where has_crit_txt and n_offers between 1 and 200
                  and not coalesce(framework,false) and country<>'UK'""").df()
d["sb"] = (d.n_offers == 1).astype(float); d["g"] = d.green_crit.astype(int); d["lnb"] = np.log(d.n_offers)
d["vb"] = pd.qcut(np.log(d.est_value.clip(lower=1e3)), 10, labels=False, duplicates="drop").fillna(-1).astype(int)
d["ccy"] = d.country+"_"+d.cpv4+"_"+d.year.astype(str); d["bc"] = d.buyer+"_"+d.cpv4
d["high"] = (d.cpv2.map(cim).fillna(0.2) > 0.4).astype(int)
R["award_level"] = {"N": len(d), "green_share": round(d.g.mean(), 4), "buyers": int(d.buyer.nunique())}
for k, f in {"no_buyer_FE": "sb ~ g | ccy + proc + vb", "buyer_FE": "sb ~ g | ccy + proc + vb + buyer",
             "buyer_x_cpv4_FE": "sb ~ g | ccy + proc + vb + bc", "het_high_carbon": "sb ~ g + g:high | ccy + proc + vb + buyer",
             "log_bidders_buyer_FE": "lnb ~ g | ccy + proc + vb + buyer"}.items():
    R["award_level"][k] = tid(pf.feols(f, data=d, vcov={"CRV1": "buyer"}))
del d
# 2. prices: log(award/estimate) on single bid, bidder count, green criteria
e = duckdb.sql(f"""select *, substr(cpv8,1,4) cpv4 from '{T}' where n_offers between 1 and 200 and not coalesce(framework,false)
                  and country<>'UK' and est_value>=1e4 and award_value>=1e3 and award_value<>est_value""").df()
e["r"] = np.log(e.award_value/e.est_value); e = e[e.r.abs() < np.log(5)].copy()
e["sb"] = (e.n_offers == 1).astype(int); e["g"] = e.green_crit.astype(int)
e["vb"] = pd.qcut(np.log(e.est_value), 20, labels=False, duplicates="drop")
e["ccy"] = e.country+"_"+e.cpv4+"_"+e.year.astype(str); e["bc"] = e.buyer+"_"+e.cpv4; e["nb"] = e.n_offers.clip(upper=10).astype(str)
R["price"] = {"N": len(e), "median_award_to_estimate": round(float(np.exp(e.r.median())), 4),
              "sb_buyer_FE": tid(pf.feols("r ~ sb | ccy + proc + vb + buyer", data=e, vcov={"CRV1": "buyer"})),
              "sb_buyer_x_cpv4_FE": tid(pf.feols("r ~ sb | ccy + proc + vb + bc", data=e, vcov={"CRV1": "buyer"})),
              "bidder_count_profile": tid(pf.feols("r ~ C(nb) | ccy + proc + vb + buyer", data=e, vcov={"CRV1": "buyer"})),
              "green_MEAT_buyer_FE": tid(pf.feols("r ~ g | ccy + proc + vb + buyer", data=e[e.crit == "M"], vcov={"CRV1": "buyer"})),
              "green_MEAT_buyer_x_cpv4_FE": tid(pf.feols("r ~ g + sb | ccy + proc + vb + bc", data=e[e.crit == "M"], vcov={"CRV1": "buyer"}))}
del e
# 3. stacked event study: buyer x CPV-division market first adopts green criteria
u = duckdb.sql(f"""select buyer, cpv2, country, "year", count(*) n, avg((n_offers=1)::int) sb, avg(ln(n_offers)) lnb, max(green_crit::int) g
   from '{T}' where n_offers between 1 and 200 and not coalesce(framework,false) and country<>'UK' and buyer is not null group by 1,2,3,4""").df()
u["unit"] = u.buyer+"_"+u.cpv2.astype(str); u["gy"] = u.unit.map(u[u.g == 1].groupby("unit").year.min())
u = u[u.unit.map(u.groupby("unit").year.nunique()) >= 4]; u = u[u.gy.isna() | (u.gy >= 2014)]
st = []
for g in range(2014, 2022):
    t = u[(u.gy == g) & u.year.between(g-4, g+3)]
    if t.unit.nunique() < 20: continue
    c = u[(u.gy.isna() | (u.gy > g+3)) & u.year.between(g-4, g+3)]
    s = pd.concat([t, c]).copy(); s["stk"] = g; s["rel"] = np.where(s.gy == g, s.year-g, -99); st.append(s)
S = pd.concat(st); S["su"] = S.stk.astype(str)+"_"+S.unit; S["scy"] = S.stk.astype(str)+"_"+S.country+"_"+S.cpv2.astype(str)+"_"+S.year.astype(str)
ks = [k for k in range(-4, 4) if k != -1]
for k in ks: S[f"r{k+4}"] = (S.rel == k).astype(int)
S["post"] = (S.rel >= 0).astype(int)
R["event_study"] = {"units": int(S.unit.nunique()), "treated_units": int(S[S.rel != -99].unit.nunique()), "ref": -1}
for y in ["sb", "lnb"]:
    m = pf.feols(f"{y} ~ " + " + ".join(f"r{k+4}" for k in ks) + " | su + scy", data=S, weights="n", vcov={"CRV1": "unit"})
    R["event_study"][y] = {str(int(i[1:])-4): {"b": round(r.Estimate, 4), "se": round(r["Std. Error"], 4)} for i, r in m.tidy().iterrows()}
    R["event_study"][y+"_pooled_post"] = tid(pf.feols(f"{y} ~ post | su + scy", data=S, weights="n", vcov={"CRV1": "unit"}))
json.dump(R, open(OUT/"r5_green_criteria_legacy.json", "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str)[:6000])
