"""R44e — Resolve CPM jurisdictions that EXIOBASE lumps into RoW regions, using the OECD GHG Footprints 2025 edition
(SDMX DF_ICIO_GHG_EXPD_2025: emissions embodied in final demand by category CONS/CAP and by product activity; Mt CO2e;
2022), and a two-model cross-check on the countries both models resolve.
Calibration on EXIOBASE-resolved countries (r44c, 2022):
  k_gov = EXIOBASE government final consumption footprint / OECD CONS footprint of products O-Q (public admin,
          education, health; government buys most of these);
  k_cap = EXIOBASE GFCF footprint / OECD CAP footprint.
Procurement for an RoW jurisdiction = median(k_gov) * OECD CONS_OTQ + public share (IMF ICSD 2015-19, as r44c) *
median(k_cap) * OECD CAP; bounds from the interquartile range of k_gov and k_cap.
Cross-check: the same OECD-based estimate for EXIOBASE-resolved countries vs EXIOBASE (median absolute % difference).
Product-group shares (for A2 scope weighting): those of the EXIOBASE RoW region the country belongs to.
Output: results/revival/r44e_oecd_resolve_row.csv and .json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
d = pd.read_csv(f"{ZD}/mrio/oecd/expd.csv", low_memory=False); d = d[d.TIME_PERIOD == 2022]
pv = d.pivot_table(index="FINAL_DEMAND_AREA", columns=["FINAL_DEMAND_CATEGORY", "ACTIVITY"], values="OBS_VALUE", aggfunc="sum")
O = pd.DataFrame({"cons_OTQ": pv[("CONS", "OTQ")], "cons_T": pv[("CONS", "_T")], "cap_T": pv[("CAP", "_T")]})
P = pd.read_csv(RES/"r44c_procurement_footprint.csv")
X = P.dropna(subset=["iso3"]).set_index("iso3")
X["pub_gfcf_Mt"] = X.proc_lo_Mt - X.gov_cons_Mt
cal = X.join(O, how="inner"); cal = cal[(cal.cons_OTQ > 0) & (cal.cap_T > 0)]
cal["k_gov"] = cal.gov_cons_Mt/cal.cons_OTQ; cal["k_cap"] = cal.gfcf_Mt/cal.cap_T
kg = cal.k_gov.quantile([0.25, 0.5, 0.75]).values; kc = cal.k_cap.quantile([0.25, 0.5, 0.75]).values
ic = pd.read_csv(f"{ZD}/mrio/icsd.csv"); ic["yr"] = ic.TIME_PERIOD.astype(int); ic = ic[ic.yr.between(2015, 2019)]
iv = ic.pivot_table(index=["COUNTRY", "yr"], columns="INDICATOR", values="v").reset_index()
G_, PS, PP = "P51G_S13_Q_POGDP_PT", "P51G_PS_Q_POGDP_PT", "P51G_PUPVT_Q_POGDP_PT"
iv = iv.dropna(subset=[G_, PS]); iv["tot"] = iv[[G_, PS]].sum(axis=1) + iv[PP].fillna(0); iv["pub"] = iv[G_]/iv.tot
pub = iv.groupby("COUNTRY").pub.mean(); med_pub = float(X.pub_lo.median())
# cross-check on resolved countries (leave-one-out median k)
cc = []
for iso, r in cal.iterrows():
    o = cal.drop(iso); est = o.k_gov.median()*r.cons_OTQ + r.pub_lo*o.k_cap.median()*r.cap_T
    cc.append({"iso3": iso, "exiobase_Mt": r.proc_lo_Mt, "oecd_based_Mt": est, "pct_diff": 100*(est/r.proc_lo_Mt - 1)})
CC = pd.DataFrame(cc)
ROWREG = {"ARG": "WL", "CHL": "WL", "COL": "WL", "CRI": "WL", "EGY": "WF", "NGA": "WF", "KEN": "WF", "ETH": "WF", "RWA": "WF", "TZA": "WF",
          "SAU": "WM", "ARE": "WM", "SGP": "WA", "VNM": "WA", "PHL": "WA", "THA": "WA"}
rows = []
for iso, reg in ROWREG.items():
    if iso not in O.index: rows.append({"iso3": iso, "row_region": reg, "resolved": False}); continue
    o = O.loc[iso]; ps = pub.get(iso, np.nan); ps_imp = np.isnan(ps); ps = med_pub if ps_imp else ps
    est = [kg[i]*o.cons_OTQ + ps*kc[i]*o.cap_T for i in range(3)]
    gov = kg[1]*o.cons_OTQ
    rows.append({"iso3": iso, "row_region": reg, "resolved": True, "proc_lo_Mt": est[1], "proc_q25_Mt": est[0], "proc_q75_Mt": est[2],
                 "gov_cons_Mt": gov, "pub_share": ps, "pub_share_imputed": ps_imp})
N = pd.DataFrame(rows); N.to_csv(RES/"r44e_oecd_resolve_row.csv", index=False)
R = {"calibration_countries": int(len(cal)), "k_gov_q25_med_q75": [round(float(v), 3) for v in kg], "k_cap_q25_med_q75": [round(float(v), 3) for v in kc],
     "cross_check_median_abs_pct_diff": round(float(CC.pct_diff.abs().median()), 1), "cross_check_iqr_pct_diff": [round(float(v), 1) for v in CC.pct_diff.quantile([0.25, 0.75])],
     "cross_check_world_sum_ratio": round(float(CC.oecd_based_Mt.sum()/CC.exiobase_Mt.sum()), 3),
     "resolved_now": N[N.resolved].iso3.tolist(), "still_unresolved": N[~N.resolved].iso3.tolist(),
     "resolved_Mt": round(float(N.proc_lo_Mt.sum()), 1)}
json.dump(R, open(RES/"r44e_oecd_resolve_row.json", "w"), indent=1); print(json.dumps(R, indent=1)); print(N.round(1).to_string())
