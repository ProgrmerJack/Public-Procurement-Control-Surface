"""R10 — (a) replicate the within-market rise in single bidding on the independent official TED CSV build;
(b) descriptive mechanism: bidder composition and distinct winners; (c) order-of-magnitude excess cost of single-bid awards.
Env: TEDCSV_DIR, DEPOSIT. Output results/revival/r10_replication_mechanism_cost.json"""
import os, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
T = os.environ.get("TEDCSV_DIR", "tedcsv")+"/ted_awards_2012_2023.parquet"; PQ = os.environ.get("DEPOSIT", "deposit")+"/procurement_awards_2012_2023.parquet"
R = {}
c = duckdb.sql(f"""select country, cpv2, "year", count(*) n, avg((n_offers=1)::int) sb, avg(n_offers) mb,
  avg(case when n_sme is not null and n_sme<=n_offers then n_sme end) sme_bids, avg(case when n_sme is not null and n_sme<=n_offers then n_offers-n_sme end) nonsme_bids,
  avg(case when n_foreign is not null and n_foreign<=n_offers then n_foreign end) foreign_bids, count(distinct win_name) winners
  from '{T}' where n_offers between 1 and 200 and not coalesce(framework,false) and country<>'UK' group by 1,2,3""").df()
c = c[(c.n >= 20) & c.country.notna()].copy(); c["cell"] = c.country+"_"+c.cpv2.astype(str); c["wpa"] = 100*c.winners/c.n
def tr(y, d):
    d = d.dropna(subset=[y]).copy(); d["t"] = d.year-d.year.min()
    t = pf.feols(f"{y} ~ t | cell", data=d, weights="n", vcov={"CRV1": "country"}).tidy().loc["t"]
    return {"per_year": round(t.Estimate, 5), "se": round(t["Std. Error"], 5), "p": round(t["Pr(>|t|)"], 4)}
R["replication_sb_within_market"] = {"2012-2023": tr("sb", c), "2017-2023": tr("sb", c[c.year >= 2017])}
R["mechanism_2017_2023"] = {k: tr(k, c[c.year >= 2017]) for k in ["mb", "sme_bids", "nonsme_bids", "foreign_bids"]}
R["mechanism_distinct_winners_per_100_awards_2012_2023"] = tr("wpa", c)
R["bids_by_year_2017_2023"] = c[c.year >= 2017].groupby("year").apply(lambda d: {k: round(float(np.average(d[k].fillna(0), weights=d.n)), 3)
                                                                                  for k in ["mb", "sme_bids", "nonsme_bids", "foreign_bids"]}).to_dict()
ci = duckdb.sql(f"select cpv_division, any_value(carbon_kg_per_usd) ci from '{PQ}' where source='TED' and cpv_division is not null group by 1").df()
q = duckdb.sql(f"""select "year", n_offers, least(award_value,5e8) v, cpv2 from '{T}' where n_offers between 1 and 200 and not coalesce(framework,false)
                  and country<>'UK' and award_value>=1e3""").df()
q["ci"] = q.cpv2.map(dict(zip(ci.cpv_division, ci.ci))).fillna(0.2); q["sb"] = q.n_offers == 1; q["high"] = q.ci > 0.4
P = json.load(open(OUT/"r5_green_criteria_legacy.json"))["price"]
b_central = P["sb_buyer_FE"]["sb"]["b"]; b_cons = -P["bidder_count_profile"]["C(nb)[T.2]"]["b"]
y = q.groupby("year").apply(lambda d: pd.Series({"value_bn": d.v.sum()/1e9, "sb_value_bn": d[d.sb].v.sum()/1e9, "sb_highC_value_bn": d[d.sb & d.high].v.sum()/1e9}))
y["excess_cost_bn_central"] = y.sb_value_bn*(1-np.exp(-b_central)); y["excess_cost_bn_conservative_2bids"] = y.sb_value_bn*(1-np.exp(-b_cons))
R["cost"] = {"note": "award values capped at EUR 500m; notified values are noisy -> order of magnitude only",
             "log_premium_central": b_central, "log_premium_conservative": b_cons, "by_year": y.round(2).to_dict(orient="index")}
json.dump(R, open(OUT/"r10_replication_mechanism_cost.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["replication_sb_within_market", "mechanism_2017_2023", "mechanism_distinct_winners_per_100_awards_2012_2023"]}, indent=1))
print(y.loc[2019:].round(1).to_string())
