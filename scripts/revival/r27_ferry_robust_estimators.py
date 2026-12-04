"""R27 — Heterogeneity-robust staggered DiD for the Norwegian ferry result (R25, corrected inputs after review).
Same panel, outcomes and treatment definitions as r25_norway_ferry_emissions.py; only the estimator changes.
Estimands: ITT (first 2017-24 re-tender of any AIS-observed connection) and electrified (first 2017-24 re-tender of a
connection electrified in the 2024-25 snapshot). Outcomes: log Miljødirektoratet 'Passasjer' CO2e (mdir) and log MarU
passenger CO2e, 400-4,999 GT, non-transit (maru).
Estimators:
  (1) TWFE (reference);
  (2) Gardner two-stage / imputation (pyfixest did2s; Borusyak-Jaravel-Spiess-type);
  (3) Sun-Abraham saturated cohort x event-time model, aggregated to an overall ATT;
  (4) local-projections DiD (Dube et al.; pyfixest lpdid), post window 0..4, pre window 3;
  (5) stacked DiD with clean controls: for each cohort g, treated cohort + units not treated before g+5 (never-treated
      and later-treated), event window -3..+4, cohort x unit and cohort x year FE, CRV1 by municipality.
Cluster: municipality. Output: results/revival/r27_ferry_robust.json"""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
D = os.environ["NOF_DIR"]; MARU = os.environ["MARU_DIR"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
def outcome(kind):
    p = pd.read_parquet(f"{D}/passenger_muni.parquet"); p["m"] = p.m.astype(int); p = p[p.yr.between(2016, 2024)]
    if kind == "maru":
        mu = pd.read_parquet(f"{MARU}/maru_muni_year.parquet")
        mu = mu[(mu.vessel_type == "Passasjer") & (mu.municipality_voyage_type != "Transit") & mu.gt_group.isin(["gt2, 400-999", "gt3, 1000-2999", "gt4, 3000-4999"])]
        mu = mu.groupby(["municipality_name", "year"]).sum_co2e_tonnes.sum().reset_index()
        mu["m"] = pd.to_numeric(mu.municipality_name.str.extract(r"\((\d{4})\)")[0], errors="coerce")
        p = mu.dropna(subset=["m"]).rename(columns={"year": "yr", "sum_co2e_tonnes": "y"}).astype({"m": int})[["m", "yr", "y"]]
    nyr = p.yr.nunique(); g = p.groupby("m").y
    keep = (g.min() > 10) & (g.count() == nyr)
    return p[p.m.isin(keep[keep].index)].assign(ly=lambda d: np.log(d.y))
cm = pd.read_csv(f"{D}/conn_muni.csv"); cm["m"] = cm.m.astype(int); cm["sy"] = pd.to_datetime(cm.start).dt.year
v = pd.read_csv(f"{D}/conn_vessels_2024.csv"); v["electric"] = (v.energy1.eq("Elektrisitet") | v.battery.eq("Ja")).astype(int)
elec = v.groupby("samband").electric.max()
cm = cm[cm.samband.isin(elec.index) & cm.sy.between(2017, 2024)].assign(electrified=lambda d: d.samband.map(elec))
EV = {"itt": cm.groupby("m").sy.min(), "electrified": cm[cm.electrified == 1].groupby("m").sy.min()}
def tidy(fit, var):
    t = fit.tidy().loc[var]; return {"b": round(float(t.Estimate), 4), "se": round(float(t["Std. Error"]), 4)}
def stacked(y):
    rows = []
    for g in sorted(y.g[y.g > 0].unique()):
        clean = y[(y.g == g) | (y.g == 0) | (y.g > g + 4)]
        s = clean[clean.yr.between(g - 3, g + 4)].copy(); s["stk"] = g; s["post"] = ((s.g == g) & (s.yr >= g)).astype(int)
        rows.append(s)
    s = pd.concat(rows); s["su"] = s["stk"].astype(str) + "_" + s.m.astype(str); s["sy"] = s["stk"].astype(str) + "_" + s.yr.astype(str)
    return tidy(pf.feols("ly ~ post | su + sy", data=s, vcov={"CRV1": "m"}), "post")
R = {}
for kind in ["mdir", "maru"]:
    base = outcome(kind)
    for est_name, ev in EV.items():
        y = base.copy(); y["g"] = y.m.map(ev).fillna(0).astype(int); y["post"] = ((y.g > 0) & (y.yr >= y.g)).astype(int)
        r = {"n_munis": int(y.m.nunique()), "treated": int((y.groupby("m").g.first() > 0).sum())}
        r["twfe"] = tidy(pf.feols("ly ~ post | m + yr", data=y, vcov={"CRV1": "m"}), "post")
        # imputation needs >= 2 untreated years per unit (singleton FE are dropped in stage 1): drop such cohorts here only
        nun = y[y.post == 0].groupby("m").size(); keep2 = nun[nun >= 2].index; y2 = y[y.m.isin(keep2)]
        r["did2s_gardner"] = tidy(pf.did2s(y2, yname="ly", first_stage="~ 0 | m + yr", second_stage="~ post", treatment="post", cluster="m"), "post")
        r["did2s_gardner"]["units_dropped_lt2_untreated"] = int(y.m.nunique() - y2.m.nunique())
        sa = pf.event_study(y, yname="ly", idname="m", tname="yr", gname="g", estimator="saturated", cluster="m")
        try:
            agg = sa.aggregate(agg="period") if hasattr(sa, "aggregate") else None
            r["sun_abraham_by_event_time"] = {str(k): [round(float(a), 4), round(float(b), 4)] for k, a, b in
                                              zip(agg.index, agg.iloc[:, 0], agg.iloc[:, 1])} if agg is not None else None
        except Exception as e:
            r["sun_abraham_by_event_time"] = f"aggregate failed: {e!r}"[:200]
        try:
            lp = pf.lpdid(y, yname="ly", idname="m", tname="yr", gname="g", vcov={"CRV1": "m"}, pre_window=3, post_window=4, att=True)
            t = lp.tidy(); r["lpdid_pooled_att"] = {"b": round(float(t.Estimate.iloc[0]), 4), "se": round(float(t["Std. Error"].iloc[0]), 4)}
        except Exception as e:
            r["lpdid_pooled_att"] = f"failed: {e!r}"[:200]
        r["stacked_clean_controls"] = stacked(y)
        R[f"{kind}_{est_name}"] = r
json.dump(R, open(OUT/"r27_ferry_robust.json", "w"), indent=1); print(json.dumps(R, indent=1))
