"""R13 — what explains the erosion? (a) Tender-design features (procedure, price-only award, frameworks, e-auctions, EU funds,
lots, value, buyer type, buyer FE) vs the within-market trend; (b) supply side: entrant share of awards (no win in the same
country x CPV3 market in the previous 2 years) and winners per award. Env: TEDCSV_DIR. Output results/revival/r13_erosion_drivers.json"""
import os, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; T = os.environ.get("TEDCSV_DIR", "tedcsv")+"/ted_awards_2012_2023.parquet"
R = {}
d = duckdb.sql(f"""select country, substr(cpv8,1,4) cpv4, "year", n_offers, proc, crit, coalesce(framework,false) fw, coalesce(eu_funds,false) euf,
  coalesce(eauction,false) eauc, cae_type, lots, est_value, buyer from '{T}' where n_offers between 1 and 200 and country<>'UK' and country is not null
  using sample 30% (bernoulli, 42)""").df()
d["sb"] = (d.n_offers == 1).astype(float); d["t"] = d.year-2012; d["cell"] = d.country+"_"+d.cpv4; d["price_only"] = (d.crit == "L").astype(int)
d["vb"] = pd.qcut(np.log(d.est_value.clip(lower=1e3)), 10, labels=False, duplicates="drop").fillna(-1).astype(int)
d["multilot"] = (d.lots.fillna(1) > 1).astype(int); d["proc"] = d.proc.fillna("na"); d["cae"] = d.cae_type.fillna("na")
for c in ["fw", "euf", "eauc"]: d[c] = d[c].astype(int)
base = pf.feols("sb ~ t | cell", data=d, vcov={"CRV1": "country"}).tidy().loc["t"].Estimate
R["design"] = {"N_sample_30pct": len(d), "base_trend_pp_per_yr": round(100*base, 3)}
X = "price_only + fw + eauc + euf + multilot"
for k, f in {"+procedure": "sb ~ t | cell + proc", "+price_only": "sb ~ t + price_only | cell + proc", "+fw_eauction_EUfunds": "sb ~ t + price_only + fw + eauc + euf | cell + proc",
             "+value_multilot": f"sb ~ t + {X} | cell + proc + vb", "+buyer_type": f"sb ~ t + {X} | cell + proc + vb + cae", "+buyer_FE": f"sb ~ t + {X} | cell + proc + vb + buyer"}.items():
    tt = pf.feols(f, data=d, vcov={"CRV1": "country"}).tidy()
    R["design"][k] = {"trend_pp_per_yr": round(100*tt.loc["t", "Estimate"], 3), "share_explained": round(1-tt.loc["t", "Estimate"]/base, 3)}
del d
con = duckdb.connect()
con.sql(f"""create table w as select country, substr(cpv8,1,3) cpv3, "year" yr, n_offers,
  regexp_replace(upper(regexp_replace(win_name,'[^A-Za-z0-9 ]',' ','g')),'\\s+',' ','g') wn
  from '{T}' where n_offers between 1 and 200 and country<>'UK' and win_name is not null and length(win_name)>3""")
con.sql("create table fy as select distinct country,cpv3,wn,yr from w")
m = con.sql("""select w.country,w.cpv3,w.yr, count(*) n, avg((p.wn is null)::int) new_share, avg((w.n_offers=1)::int) sb, count(distinct w.wn)*100.0/count(*) firms_per100
  from w left join fy p on p.country=w.country and p.cpv3=w.cpv3 and p.wn=w.wn and p.yr between w.yr-2 and w.yr-1
  where w.yr>=2014 group by 1,2,3""").df()
m = m[m.n >= 30]; m["cell"] = m.country+"_"+m.cpv3; m["t"] = m.yr-2014
def tr(y): t = pf.feols(f"{y} ~ t | cell", data=m, weights="n", vcov={"CRV1": "country"}).tidy().loc["t"]; return {"per_yr": round(t.Estimate, 5), "se": round(t["Std. Error"], 5), "p": round(t["Pr(>|t|)"], 4)}
R["supply"] = {"entrant_share_trend": tr("new_share"), "winners_per_100_awards_trend": tr("firms_per100"), "sb_trend": tr("sb"),
               "entrant_share_by_year": m.groupby("yr").apply(lambda e: round(float(np.average(e.new_share, weights=e.n)), 4)).to_dict(),
               "sb_on_entrant_share_within_market": pf.feols("sb ~ new_share | cell + yr", data=m, weights="n", vcov={"CRV1": "country"}).tidy().loc["new_share"][["Estimate", "Std. Error", "Pr(>|t|)"]].round(4).to_dict()}
json.dump(R, open(OUT/"r13_erosion_drivers.json", "w"), indent=1, default=float); print(json.dumps(R, indent=1, default=float))
