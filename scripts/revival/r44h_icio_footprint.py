"""R44h — Second MRIO: public-procurement GHG footprint from OECD ICIO 2025 edition, extended tables, 2022 (uploaded by the
author: 2020-2024_EXT.zip -> 2022.csv; USD million), with production-based GHG by country x industry from the OECD
GHG Footprints 2025 SDMX dataflow DF_ICIO_GHG_MAIN_2025 (MEASURE=PROD_GHG, 2022, tonnes CO2e x 1e6 -> Mt).
China and Mexico appear in ICIO extended tables as two producer blocks each (CN1/CN2, MX1/MX2); their country-industry
emissions are split across blocks in proportion to output.
Method as r44c: s = GHG/x; m = s (I-A)^-1; procurement demand = GGFC + public share (IMF ICSD 2015-19, lower = general
government, upper = + PPP) x GFCF; footprint = m . y. Product groups via the same exact first-tier unrolling, with
public-service sectors O, P, Q. Household direct emissions are not in PROD_GHG by industry; total footprint for shares
= sum of m . (all final demand) + households' direct emissions from MAIN (activity HH) where present.
Cross-check against EXIOBASE (r44c) for the countries both resolve; resolves KEN and ZMB individually (ETH, RWA, TZA
are inside ICIO's ROW).
Output: results/revival/r44h_icio_footprint.csv and .json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
T = pd.read_csv(f"{ZD}/mrio/icio/2022.csv", index_col=0)
FDC = ["HFCE", "NPISH", "GGFC", "GFCF", "INVNT", "DPABR"]
prod = [r for r in T.index if r not in ("TLS", "VA", "OUT")]
fdcols = [c for c in T.columns if c.rsplit("_", 1)[-1] in FDC]
Z = T.loc[prod, prod].values; x = T.loc["OUT", prod].values.astype(float)
A = np.divide(Z, x, out=np.zeros_like(Z), where=x > 0)
INDS = sorted({r[4:] for r in prod if r.startswith("AUS_")}, key=len, reverse=True)
def _split(code):
    for k in INDS:
        if code.endswith("_" + k): return code[:-len(k) - 1], k
    return code, None
def cty(code): return _split(code)[0]
def ind(code): return _split(code)[1]
# emissions
E = pd.read_csv(f"{ZD}/mrio/oecd/main2022.csv", low_memory=False)
E = E[(E.MEASURE == "PROD_GHG") & (E.UNIT_MEASURE == "T_CO2E")]
E["Mt"] = E.OBS_VALUE*(10**E.UNIT_MULT.astype(float))/1e6
em = E.set_index(["REF_AREA", "ACTIVITY"]).Mt
ALIAS = {"C24A": ["C241_2431"], "C24B": ["C242_2432"], "C301": ["C301"], "C302T309": ["C30X301"]}
g = np.zeros(len(prod)); miss = set()
blocks = {"CN1": "CHN", "CN2": "CHN", "MX1": "MEX", "MX2": "MEX"}
out_by = pd.Series(x, index=prod)
for i, code in enumerate(prod):
    c, k = cty(code), ind(code); area = blocks.get(c, c)
    keys = [k] + ALIAS.get(k, [])
    val = next((em.get((area, kk)) for kk in keys if (area, kk) in em.index), None)
    if val is None: miss.add((area, k)); g[i] = np.nan; continue
    if c in blocks:   # split by output across the two blocks
        sib = [b for b, a in blocks.items() if a == area]; tot = sum(out_by.get(f"{b}_{k}", 0) for b in sib)
        val = val*(out_by[code]/tot if tot > 0 else 0.5)
    g[i] = val
# cells without country emissions (regional remainder blocks A2_X ... S8_X, ROW, and gaps): world-average intensity of
# the same industry among matched cells (flagged; share of output reported)
indv = np.array([ind(c) for c in prod]); nanm = np.isnan(g)
avg = {k: np.nansum(np.where(indv == k, g, np.nan))/x[(indv == k) & ~nanm].sum() for k in set(indv)}
g = np.where(nanm, np.array([avg[k] for k in indv])*x, g)
imputed_output_share = float(x[nanm].sum()/x.sum())
s = np.divide(g, x, out=np.zeros_like(g), where=x > 0)          # Mt per USD million
m = np.linalg.solve((np.eye(len(prod)) - A).T, s)
ctys = sorted({c.rsplit("_", 1)[0] for c in fdcols})
hh = E[E.ACTIVITY == "HH"].set_index("REF_AREA").Mt if (E.ACTIVITY == "HH").any() else pd.Series(dtype=float)
ic = pd.read_csv(f"{ZD}/mrio/icsd.csv"); ic["yr"] = ic.TIME_PERIOD.astype(int); ic = ic[ic.yr.between(2015, 2019)]
iv = ic.pivot_table(index=["COUNTRY", "yr"], columns="INDICATOR", values="v").reset_index()
G_, PS, PP = "P51G_S13_Q_POGDP_PT", "P51G_PS_Q_POGDP_PT", "P51G_PUPVT_Q_POGDP_PT"
iv = iv.dropna(subset=[G_, PS]); iv["tot"] = iv[[G_, PS]].sum(axis=1) + iv[PP].fillna(0)
iv["lo"] = iv[G_]/iv.tot; iv["hi"] = (iv[G_] + iv[PP].fillna(0))/iv.tot; sh = iv.groupby("COUNTRY")[["lo", "hi"]].mean()
med = sh.median()
indn = np.array([ind(c) for c in prod])
GRP = np.full(len(prod), "other", dtype=object)
for k_, gname in [("C19", "vehicles_fuel"), ("C29", "vehicles_fuel"), ("C301", "vehicles_fuel"), ("C302T309", "vehicles_fuel"), ("D", "elec_heat"),
                  ("F", "construction"), ("C23", "construction"), ("C24A", "construction"), ("C24B", "construction"),
                  ("C26", "equipment"), ("C27", "equipment"), ("C28", "equipment"), ("C31T33", "equipment"),
                  ("A01", "food"), ("A02", "food"), ("A03", "food"), ("C10T12", "food"), ("I", "food"),
                  ("O", "public_direct"), ("P", "public_direct"), ("Q", "public_direct")]:
    GRP[indn == k_] = gname
PUBS = np.where(GRP == "public_direct")[0]; GROUPS = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "public_direct", "other"]
def decompose(y):
    c = np.where(GRP == "public_direct", 0.0, m*y); c = c + m*(A[:, PUBS] @ y[PUBS]); inter = m[PUBS]*(A[np.ix_(PUBS, PUBS)] @ y[PUBS])
    c[PUBS] = s[PUBS]*y[PUBS]; out = {g_: float(c[GRP == g_].sum()) for g_ in GROUPS}; out["other"] += float(inter.sum()); return out
rows = []
for c in ctys:
    col = lambda k: T.loc[prod, f"{c}_{k}"].values if f"{c}_{k}" in T.columns else np.zeros(len(prod))
    yg, yk = col("GGFC"), col("GFCF"); ytot = sum(col(k) for k in FDC)
    lo, hi = (sh.loc[c].lo, sh.loc[c].hi) if c in sh.index else (med.lo, med.hi)
    d = decompose(yg + lo*yk)
    rows.append({"iso3": c, "gov_cons_Mt": float(m @ yg), "gfcf_Mt": float(m @ yk), "pub_lo": lo, "pub_imputed": c not in sh.index,
                 "proc_lo_Mt": float(m @ (yg + lo*yk)), "proc_hi_Mt": float(m @ (yg + hi*yk)),
                 "total_fp_Mt": float(m @ ytot) + float(hh.get(c, 0.0)), **{"grp_" + k: v for k, v in d.items()}})
I = pd.DataFrame(rows); I.round(4).to_csv(RES/"r44h_icio_footprint.csv", index=False)
X = pd.read_csv(RES/"r44c_procurement_footprint.csv").dropna(subset=["iso3"]).set_index("iso3")
cc = I.set_index("iso3").join(X[["proc_lo_Mt"]].rename(columns={"proc_lo_Mt": "exio_Mt"}), how="inner")
cc["pct_diff"] = 100*(cc.proc_lo_Mt/cc.exio_Mt - 1)
R = {"world_procurement_Gt_ICIO": round(I.proc_lo_Mt.sum()/1e3, 2), "world_total_footprint_Gt_ICIO": round(I.total_fp_Mt.sum()/1e3, 2),
     "world_production_Gt_check_excl_households": round(g[x > 0].sum()/1e3, 2), "households_direct_Gt_countries": round(float(hh.reindex(ctys).fillna(0).sum())/1e3, 2), "procurement_share_pct_ICIO": round(100*I.proc_lo_Mt.sum()/I.total_fp_Mt.sum(), 1),
     "group_shares_pct_ICIO": {k: round(100*I["grp_" + k].sum()/I.proc_lo_Mt.sum(), 1) for k in GROUPS},
     "crosscheck_countries": int(len(cc)), "crosscheck_median_abs_pct_diff": round(float(cc.pct_diff.abs().median()), 1),
     "crosscheck_iqr_pct_diff": [round(float(v), 1) for v in cc.pct_diff.quantile([0.25, 0.75])],
     "crosscheck_sum_ratio_ICIO_over_EXIO": round(float(cc.proc_lo_Mt.sum()/cc.exio_Mt.sum()), 3),
     "china_ICIO_Mt": round(float(I.set_index("iso3").loc["CHN", "proc_lo_Mt"]), 1), "china_EXIO_Mt": round(float(X.loc["CHN", "proc_lo_Mt"]), 1),
     "us_ICIO_Mt": round(float(I.set_index("iso3").loc["USA", "proc_lo_Mt"]), 1), "us_EXIO_Mt": round(float(X.loc["USA", "proc_lo_Mt"]), 1),
     "us_public_direct_share_ICIO": round(float(I.set_index("iso3").loc["USA", "grp_public_direct"]/I.set_index("iso3").loc["USA", "proc_lo_Mt"]), 3),
     "missing_emission_cells": len(miss), "imputed_world_average_intensity_output_share_pct": round(100*imputed_output_share, 2),
     "missing_areas": sorted({a for a, k in miss})}
json.dump(R, open(RES/"r44h_icio_footprint.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
print(cc.sort_values("exio_Mt", ascending=False)[["exio_Mt", "proc_lo_Mt", "pct_diff"]].head(15).round(1).to_string())
