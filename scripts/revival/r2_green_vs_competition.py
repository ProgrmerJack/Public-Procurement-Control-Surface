"""R2 — do green award criteria thin competition? eForms 2024-2025 (locked plan: results/revival/R2_ANALYSIS_PLAN.md)."""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
from pyfixest.demeaners import MapDemeaner
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
EF = Path(os.environ.get("EFORMS_DIR", "eforms_api"))
rng = np.random.default_rng(7)
a = pd.read_parquet(EF/"eforms_can.parquet")
a = a[(a.n_tenders_min >= 1) & (a.n_tenders_min <= 200)].copy()
a["year"] = a.date.str[:4]
R = {"n_notices_all": len(a)}
# award-level single-bid rate (all notices, results weighted) - extends the legacy series
R["award_level_sb_by_year"] = a.groupby("year").apply(lambda d: float((d.sb_share*d.n_results).sum()/d.n_results.sum())).round(4).to_dict()
d = a[~a.multi].copy()
d["sb"] = (d.n_tenders_min == 1).astype(float); d["lnt"] = np.log(d.n_tenders_min)
d["high"] = (d.ci > 0.4).astype(int); d["terc"] = pd.cut(d.ci, [0, 0.2, 0.4, 2], labels=["low", "mid", "high"])
d["buyer"] = d.buyer_id.fillna(d.buyer_name).fillna("na")
d["ccp"] = d.country + "_" + d.cpv2.astype(str) + "_" + d.proc.fillna("na")
lv = np.log(d.est_value.clip(lower=1e3)); d["vbin"] = pd.qcut(lv, 10, labels=False).fillna(-1).astype(int)
for s, t in [("green_i", "green"), ("gppf", "gpp_formal"), ("envimp", "env_imp"), ("clim", "clim_mitig"), ("price_only_i", "price_only")]:
    d[s] = d[t].astype(int)
R.update(n_single_lot=len(d), n_buyers=int(d.buyer.nunique()), n_countries=int(d.country.nunique()),
         sb_rate=round(d.sb.mean(), 4), green_share=round(d.green_i.mean(), 4),
         green_share_by_tercile=d.groupby("terc").green_i.mean().round(4).to_dict(),
         country_shares=d.country.value_counts(normalize=True).head(8).round(3).to_dict())
desc = d.groupby(["terc", "green"]).sb.agg(["mean", "size"]).reset_index()
R["sb_by_tercile_green"] = desc.round(4).to_dict(orient="records")
FE = "ccp + date + vbin + buyer"
def fit(f, data=d, w=None):
    m = pf.feols(f, data=data, vcov={"CRV1": "buyer"}, weights=w, demeaner=MapDemeaner(fixef_maxiter=100000) if w else None)
    t = m.tidy(); return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4),
                              "ci": [round(r["2.5%"], 5), round(r["97.5%"], 5)]} for i, r in t.iterrows()} | {"N": int(m._N)}
R["primary"] = fit(f"sb ~ green_i | {FE}")
R["sec_no_buyer_FE"] = fit("sb ~ green_i | ccp + date + vbin")
R["sec_het_high_carbon"] = fit(f"sb ~ green_i + green_i:high | {FE}")
R["sec_log_tenders"] = fit(f"lnt ~ green_i + green_i:high | {FE}")
R["components"] = {v: fit(f"sb ~ {v} | {FE}") for v in ["envimp", "gppf", "clim", "price_only_i"]}
d["cw"] = 1/d.groupby("country").sb.transform("size"); d["cw"] /= d.cw.mean()
try:
    R["sec_country_equal_weights"] = fit(f"sb ~ green_i | {FE}", w="cw")
except Exception as ex:  # weighted demeaning did not converge: report equal-weight mean of per-country estimates instead
    pc = {}
    for c, g in d.groupby("country"):
        if len(g) > 500 and g.green_i.std() > 0:
            try: pc[c] = fit(f"sb ~ green_i | {FE}", data=g)["green_i"]
            except Exception: pass
    bs = np.array([v["b"] for v in pc.values()])
    R["sec_country_equal_weights"] = {"note": f"weighted fit failed ({type(ex).__name__}); equal-weight mean of per-country estimates",
        "mean_b": round(float(bs.mean()), 5), "se_of_mean": round(float(bs.std(ddof=1)/np.sqrt(len(bs))), 5), "n_countries": len(bs),
        "share_negative": round(float((bs < 0).mean()), 3), "per_country": pc}
R["sec_leave_one_country_out"] = {c: fit(f"sb ~ green_i | {FE}", data=d[d.country != c])["green_i"]
                                  for c in d.country.value_counts().head(6).index}
# multi-lot notices included: outcome = share of lot results with a single tender
m_all = a.copy(); m_all["buyer"] = m_all.buyer_id.fillna(m_all.buyer_name).fillna("na")
m_all["ccp"] = m_all.country + "_" + m_all.cpv2.astype(str) + "_" + m_all.proc.fillna("na"); m_all["green_i"] = m_all.green.astype(int)
m_all["n_results"] = m_all.n_results.astype(float)
m_all["vbin"] = pd.qcut(np.log(m_all.est_value.clip(lower=1e3)), 10, labels=False).fillna(-1).astype(int)
# deviation from plan: weighted demeaning (by n_results) did not converge; notice-level unweighted fit
R["sec_all_notices_sb_share"] = fit(f"sb_share ~ green_i | {FE}", data=m_all)
# placebo: permute green within ccp cells, refit primary (no buyer clustering needed for the coefficient)
b0 = R["primary"]["green_i"]["b"]; perm = []
for _ in range(200):
    dd = d.assign(green_i=d.groupby("ccp").green_i.transform(lambda s: rng.permutation(s.values)))
    perm.append(pf.feols(f"sb ~ green_i | {FE}", data=dd).coef()["green_i"])
perm = np.array(perm)
R["placebo_perm"] = {"null_mean": round(perm.mean(), 5), "null_sd": round(perm.std(), 5), "p_two_sided": round(float(np.mean(np.abs(perm) >= abs(b0))), 4)}
# green labels without choice
g = d[d.green]
R["green_single_bid_share_by_tercile"] = g.groupby("terc").sb.mean().round(4).to_dict()
R["green_high_carbon_single_bid_n"] = int(g[(g.terc == "high")].sb.sum())
json.dump(R, open(OUT/"r2_green_vs_competition.json", "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))

# ---- exploratory (added after the locked run; not part of the plan) ----
EEA = "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE NOR ISL LIE".split()
e = d[d.country.isin(EEA)]
R["exploratory"] = {"eea_only_primary": fit(f"sb ~ green_i | {FE}", data=e),
                    "eea_only_het": fit(f"sb ~ green_i + green_i:high | {FE}", data=e),
                    "open_procedures_only": fit(f"sb ~ green_i + green_i:high | {FE}", data=d[d.proc == "open"]),
                    "eea_share_of_notices": round(float(d.country.isin(EEA).mean()), 4)}
json.dump(R, open(OUT/"r2_green_vs_competition.json", "w"), indent=1, default=str)
print(json.dumps(R["exploratory"], indent=1, default=str))
