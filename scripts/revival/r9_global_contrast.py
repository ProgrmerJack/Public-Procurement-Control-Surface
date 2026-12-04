"""R9 — is the erosion of competition European or global? EU (TED clean rebuild, country-year single-bid share)
vs 14 non-EU national/sub-national OCDS series (results/revival/global/, built by scripts/revival/ocds/).
Env: DEPOSIT. Output results/revival/r9_global_contrast.json"""
import os, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; PQ = os.environ.get("DEPOSIT", "deposit")+"/procurement_awards_2012_2023.parquet"
EEA = ('AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','NO','IS','LI')
eu = duckdb.sql(f"""select country ser, "year", count(*) n, avg((n_bidders=1)::int) sb from '{PQ}' where source='TED' and n_bidders>=1
                   and country in {EEA} group by 1,2 having count(*)>=200""").df(); eu["eu"] = 1
g = pd.read_csv(OUT/"global"/"ocds_country_year.csv")
g = g[(g.category == "all") & (g.n_with_bidcount >= 200) & (g.year <= 2025)]
g = g[~(g.publisher.str.startswith("PER") & (g.year >= 2014))]          # SEACE definitional break (see README)
g = g.assign(ser=g.publisher, n=g.n_with_bidcount, sb=g.sb_share, eu=0)[["ser", "year", "n", "sb", "eu"]]
g = g[g.ser.map(g.groupby("ser").year.nunique()) >= 4]
p = pd.concat([eu, g]); p["t"] = p.year - 2012; p["t_eu"] = p.t*p.eu
def co(m, k): t = m.tidy().loc[k]; return {"b_pp_per_yr": round(100*t.Estimate, 3), "se": round(100*t["Std. Error"], 3), "p": round(t["Pr(>|t|)"], 4)}
R = {"eu_series": int(eu.ser.nunique()), "non_eu_series": int(g.ser.nunique()), "non_eu_list": sorted(g.ser.unique()),
     "eu_trend": co(pf.feols("sb ~ t | ser", data=p[p.eu == 1], vcov={"CRV1": "ser"}), "t"),
     "non_eu_trend": co(pf.feols("sb ~ t | ser", data=p[p.eu == 0], vcov={"CRV1": "ser"}), "t"),
     "difference_eu_minus_non_eu": co(pf.feols("sb ~ t + t_eu | ser", data=p, vcov={"CRV1": "ser"}), "t_eu"),
     "difference_common_window_2012_2023": co(pf.feols("sb ~ t + t_eu | ser", data=p[p.year.between(2012, 2023)], vcov={"CRV1": "ser"}), "t_eu")}
sl = {}
for s, d in p.groupby("ser"):
    if d.year.nunique() >= 4:
        b, a_ = np.polyfit(d.year, d.sb, 1); sl[s] = {"slope_pp_per_yr": round(100*b, 3), "eu": int(d.eu.iloc[0]), "years": f"{d.year.min()}-{d.year.max()}"}
R["series_slopes"] = sl
R["share_rising"] = {"eu": round(np.mean([v["slope_pp_per_yr"] > 0 for v in sl.values() if v["eu"]]), 3),
                     "non_eu": round(np.mean([v["slope_pp_per_yr"] > 0 for v in sl.values() if not v["eu"]]), 3)}
json.dump(R, open(OUT/"r9_global_contrast.json", "w"), indent=1); print(json.dumps({k: v for k, v in R.items() if k != "series_slopes"}, indent=1))
