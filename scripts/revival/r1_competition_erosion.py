"""Revival analysis R1 — erosion of competition in EU above-threshold procurement, 2012-2023,
by sector carbon intensity, on the clean raw-TED rebuild (Zenodo 10.5281/zenodo.21176249).

Inputs : $DEPOSIT/procurement_awards_2012_2023.parquet, $DEPOSIT/transposition_dates.csv
Outputs: results/revival/r1_competition_erosion.json, results/revival/r1_cells.parquet
"""
import json, os, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, statsmodels.formula.api as smf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
DEP = Path(os.environ.get("DEPOSIT", ROOT / "deposit"))
OUT = ROOT / "results" / "revival"; OUT.mkdir(parents=True, exist_ok=True)
PQ = str(DEP / "procurement_awards_2012_2023.parquet")
EEA = ('AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT',
       'NL','PL','PT','RO','SK','SI','ES','SE','NO','IS','LI')
TERC = [0, 0.2, 0.4, 2]; LAB = ['low', 'mid', 'high']
rng = np.random.default_rng(20261204)
con = duckdb.connect()
con.sql(f"""create table t as select *, split_part(id_award,'-',1) nid from read_parquet('{PQ}')
            where source='TED' and country in {EEA}""")
R = {}

# 1. annual single-bidder rate (observed bids) + bounds for undisclosed bid counts
yr = con.sql("""select year, count(*) awards,
   avg(case when n_bidders>=1 then (n_bidders=1)::int end) sb_obs,
   avg(case when n_bidders>=1 then (n_bidders=1)::int else 0 end) sb_lower,
   avg(case when n_bidders>=1 then (n_bidders=1)::int else 1 end) sb_upper,
   avg(coalesce((n_bidders>=1)::int,0)) disclosed
   from t group by 1 order by 1""").df()
R["annual"] = yr.round(4).to_dict(orient="records")
nt = con.sql("""with n as (select nid, any_value(year) as yr, count(*) lots, avg((n_bidders=1)::int) sbl
   from t where n_bidders>=1 group by nid) select yr as year, count(*) notices, avg(lots) lots_per_notice,
   avg(sbl) notice_sb from n group by yr order by yr""").df()
R["notice_level"] = nt.round(4).to_dict(orient="records")
ex = con.sql("""select year, avg(case when country<>'PL' then (n_bidders=1)::int end) sb_exPL,
   avg(case when cpv_division<>33 and country<>'PL' then (n_bidders=1)::int end) sb_exPL_ex33
   from t where n_bidders>=1 group by 1 order by 1""").df()
R["exclusions"] = ex.round(4).to_dict(orient="records")

# 2. country x CPV x year cells
cell = con.sql("""select country, cpv_division cpv, year, any_value(carbon_kg_per_usd) ci, count(*) n,
   avg((n_bidders=1)::int) sb,
   sum(case when not is_framework and value_eur>1000 then least(value_eur,1e7) else 0 end) v,
   sum(case when not is_framework and value_eur>1000 and n_bidders=1 then least(value_eur,1e7) else 0 end) vsb
   from t where n_bidders>=1 and cpv_division is not null group by 1,2,3""").df()
cell["cell"] = cell.country + "_" + cell.cpv.astype(str)
cell["terc"] = pd.cut(cell.ci, TERC, labels=LAB)
cell.to_parquet(OUT / "r1_cells.parquet")
w = lambda d: np.average(d.sb, weights=d.n)
R["sb_by_tercile_award_weighted"] = {str(k): v for k, v in cell.groupby(["terc", "year"]).apply(w).unstack(0).round(4).to_dict().items()}
cw = cell.groupby(["country", "terc", "year"]).apply(w).reset_index(name="sb")
R["sb_by_tercile_country_equal"] = {str(k): v for k, v in cw.groupby(["terc", "year"]).sb.mean().unstack(0).round(4).to_dict().items()}

def trend(d, lo):
    d = d.copy(); d["yr"] = d.year - lo
    m = smf.wls("sb~yr+C(cell)", data=d, weights=d.n).fit(cov_type="cluster",
          cov_kwds={"groups": d.country.astype("category").cat.codes})
    return {"pp_per_yr": round(100*m.params["yr"], 3), "se": round(100*m.bse["yr"], 3), "cells": int(d.cell.nunique())}
R["within_cell_trend"] = {f"{lo}-{hi}": {t: trend(cell[(cell.terc == t) & cell.year.between(lo, hi)], lo) for t in LAB}
                          for lo, hi in [(2012, 2023), (2012, 2016), (2017, 2023)]}
d = cell.copy(); d["yr"] = d.year - 2012; d["lci"] = np.log(d.ci)
m = smf.wls("sb~yr+yr:lci+C(cell)", data=d, weights=d.n).fit(cov_type="cluster", cov_kwds={"groups": d.country.astype("category").cat.codes})
R["trend_x_log_carbon"] = {"yr": round(m.params["yr"], 5), "yr_x_lnCI": round(m.params["yr:lci"], 5), "p": round(m.pvalues["yr:lci"], 4)}

# 3. shift-share 2012-14 -> 2021-23
def per(a, b):
    e = cell[cell.year.between(a, b)].assign(sbn=lambda x: x.sb*x.n).groupby("cell")[["n", "sbn"]].sum()
    e["sb"] = e.sbn/e.n; return e
j = per(2012, 2014).join(per(2021, 2023), lsuffix="0", rsuffix="1", how="inner")
j["w0"] = j.n0/j.n0.sum(); j["w1"] = j.n1/j.n1.sum()
R["shift_share_pp"] = {"total": 100*((j.w1*j.sb1).sum()-(j.w0*j.sb0).sum()), "within": 100*(j.w0*(j.sb1-j.sb0)).sum(),
                       "composition": 100*((j.w1-j.w0)*j.sb0).sum(), "interaction": 100*((j.w1-j.w0)*(j.sb1-j.sb0)).sum(), "cells": len(j)}
k = j[(j.n0 >= 100) & (j.n1 >= 100)].copy()
k["terc"] = pd.cut(cell.groupby("cell").ci.first().reindex(k.index), TERC, labels=LAB)
R["cells_rising"] = {t: {"cells": int(len(g)), "share_rising": round(float((g.sb1 > g.sb0).mean()), 3),
                         "median_change_pp": round(float(100*(g.sb1-g.sb0).median()), 2)} for t, g in k.groupby("terc")}
e = cell.assign(sbn=cell.sb*cell.n)
ea = e[e.year.between(2012, 2014)].groupby("country")[["n", "sbn"]].sum(); la = e[e.year.between(2021, 2023)].groupby("country")[["n", "sbn"]].sum()
chg = (100*(la.sbn/la.n - ea.sbn/ea.n)).dropna()
R["country_change_pp_2012_14_to_2021_23"] = chg.round(2).sort_values().to_dict()
R["countries_rising"] = f"{int((chg > 0).sum())} of {len(chg)}"

# 4. uncontested procurement-embodied emissions (value capped at EUR 10m, frameworks excluded; EUR->USD 1.1)
em = con.sql("""select year, sum(v)/1e9 value_bn, sum(case when sb then v end)/sum(v) sb_value_share,
   sum(v*ci*1.1)/1e9 emis_Mt, sum(case when sb then v*ci*1.1 end)/sum(v*ci*1.1) sb_emis_share,
   sum(case when sb and ci>0.4 then v*ci*1.1 end)/nullif(sum(case when ci>0.4 then v*ci*1.1 end),0) sb_share_of_highC_emis,
   sum(case when sb then v*ci*1.1 end)/1e9 sb_emis_Mt
   from (select year, n_bidders=1 sb, least(value_eur,1e7) v, carbon_kg_per_usd ci from t
         where n_bidders>=1 and not is_framework and value_eur>1000) group by 1 order by 1""").df()
R["uncontested_emissions"] = em.round(4).to_dict(orient="records")

# 5. Directive 2014/24 staggered DiD (not-yet-treated), clean panel
tr = pd.read_csv(DEP / "transposition_dates.csv")
tr["g"] = tr.transposition_month.str[:4].astype(int) + (tr.transposition_month.str[5:7].astype(int) > 6).astype(int)
p = con.sql(f"""select country, year, avg((n_bidders=1)::int) sb, avg((n_bidders>=3)::int) c3 from t
   where n_bidders>=1 and country in {tuple(tr.country)} group by 1,2""").df().merge(tr[["country", "g"]])
def att(p, y, H=3):
    out, wt = [], []
    for g in sorted(p.g.unique()):
        for tt in range(g, min(g+H, 2023)+1):
            ctrl = p[p.g > tt]
            if ctrl.country.nunique() < 2: continue
            tg = p[p.g == g]
            dd = lambda df: (df[df.year == tt].set_index("country")[y] - df[df.year == g-1].set_index("country")[y]).dropna().mean()
            out.append(dd(tg)-dd(ctrl)); wt.append(tg.country.nunique())
    return np.average(out, weights=wt), len(out)
gmap = tr.set_index("country").g
R["directive_did"] = {}
for y in ["sb", "c3"]:
    a, kc = att(p, y); cl = p.country.unique(); bs = []
    for _ in range(500):
        s = rng.choice(cl, len(cl), replace=True)
        bs.append(att(pd.concat([p[p.country == c].assign(country=f"{c}_{i}") for i, c in enumerate(s)]), y)[0])
    perm = [att(p.assign(g=p.country.map(dict(zip(gmap.index, rng.permutation(gmap.values))))), y)[0] for _ in range(500)]
    bs = np.array(bs); bs = bs[~np.isnan(bs)]
    R["directive_did"][y] = {"att_pp": round(100*a, 2), "cells": kc, "boot95_pp": [round(100*np.percentile(bs, 2.5), 2), round(100*np.percentile(bs, 97.5), 2)],
                             "perm_p_two_sided": round(float(np.mean(np.abs(perm) >= abs(a))), 3)}
R["directive_did"]["cohorts"] = tr.g.value_counts().sort_index().to_dict()
json.dump(R, open(OUT / "r1_competition_erosion.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["within_cell_trend", "shift_share_pp", "cells_rising", "countries_rising", "directive_did", "trend_x_log_carbon"]}, indent=1, default=float))
