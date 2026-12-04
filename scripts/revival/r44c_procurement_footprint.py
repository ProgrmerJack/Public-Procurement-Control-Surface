"""R44c — Stage 1: GHG footprint of public procurement by region, EXIOBASE 3.9.6 (2022, industry x industry;
Zenodo 15689391), design results/revival/R44_PATH1_DESIGN.md + amendment A1.
GHG = CO2 (fossil: all CO2 rows except CO2_bio, 'CO2 - waste - biogenic' and peat decay [LULUCF]) + 28 x CH4 + 265 x N2O
+ 23500 x SF6 + HFC + PFC (kg CO2-eq in EXIOBASE) (AR5 GWP100) - F-gases added after code review #9. Intensities s = GHG / x; multipliers m = s (I - A)^-1
(one transposed solve). Footprint of a demand vector y = m . y.
Procurement demand per region = government final consumption + public share x gross fixed capital formation, where
public share = IMF ICSD mean 2015-2019 of general-government GFCF / total GFCF (lower) or (general government + PPP)
/ total (upper). Regions without ICSD data: share reported as missing; their GFCF part uses the median share of
ICSD-covered EXIOBASE countries (flagged). RoW aggregates (WA, WE, WF, WL, WM) are kept but marked unresolved.
Also: total consumption-based footprint (all final demand + direct household emissions F_Y) for shares.
Output: results/revival/r44c_procurement_footprint.csv and .json"""
import os, io, json, zipfile
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
z = zipfile.ZipFile(f"{ZD}/mrio/exio/IOT_2022_ixi.zip")
rd = lambda n, h, i: pd.read_csv(io.BytesIO(z.read(n)), sep="\t", header=h, index_col=i)
A = rd("A.txt", [0, 1], [0, 1]); x = rd("x.txt", 0, [0, 1]).iloc[:, 0]; Y = rd("Y.txt", [0, 1], [0, 1])
F = rd("air_emissions/F.txt", [0, 1], 0); FY = rd("air_emissions/F_Y.txt", [0, 1], 0)
def ghg_weights(idx):
    w = pd.Series(0.0, index=idx)
    for n in idx:
        if n.startswith("CO2") and not n.startswith("CO2_bio") and "biogenic" not in n and "peat decay" not in n: w[n] = 1.0   # peat decay = LULUCF, excluded
        elif n.startswith("CH4"): w[n] = 28.0
        elif n.startswith("N2O"): w[n] = 265.0
        elif n.startswith("SF6"): w[n] = 23500.0                  # kg SF6, AR5 GWP100
        elif n.startswith(("HFC", "PFC")): w[n] = 1.0             # already kg CO2-eq
    return w
w = ghg_weights(F.index); g = (F.mul(w, axis=0)).sum()                 # kg CO2e by (region, sector)
g = g.reindex(A.index).fillna(0.0)
xv = x.reindex(A.index).values; s = np.divide(g.values, xv, out=np.zeros_like(g.values), where=xv > 0)   # kg per M EUR
IA = np.eye(len(A)) - A.values
m = np.linalg.solve(IA.T, s)                                              # total multipliers, kg per M EUR of final demand
regions = Y.columns.get_level_values(0).unique()
cats = Y.columns.get_level_values(1).unique(); print(list(cats))
gov = [c for c in cats if "government" in c.lower()][0]; gfcf = [c for c in cats if "fixed capital" in c.lower()][0]
fd = {r: float(m @ Y[r].sum(axis=1).reindex(A.index).fillna(0).values) for r in regions}
fy_direct = FY.mul(ghg_weights(FY.index), axis=0).sum()
fy_r = fy_direct.groupby(level=0).sum()
rows = []
for r in regions:
    yg = Y[(r, gov)].reindex(A.index).fillna(0).values; yk = Y[(r, gfcf)].reindex(A.index).fillna(0).values
    cons = np.array([("construction" in sec.lower()) for sec in A.index.get_level_values(1)])
    ykc = np.where(cons, yk, 0.0); int_c = (m @ ykc)/ykc.sum() if ykc.sum() > 0 else (m @ yk)/max(yk.sum(), 1e-9)
    rows.append({"region": r, "gov_cons_Mt": m @ yg/1e9, "gfcf_Mt": m @ yk/1e9, "gfcf_constr_intensity": int_c, "total_fp_Mt": (fd[r] + fy_r.get(r, 0))/1e9,
                 "gov_cons_MEUR": yg.sum(), "gfcf_MEUR": yk.sum(),
                 "production_Mt": g.groupby(level=0).sum().get(r, 0)/1e9 + fy_r.get(r, 0)/1e9})
P = pd.DataFrame(rows)
# product-group decomposition of procurement demand (first-tier unrolling, amendment A2); central public share = pub_lo
sec = A.index.get_level_values(1); sid = {n: i for i, n in enumerate(A.loc[A.index.get_level_values(0)[0]].index)}
names = list(A.loc[A.index.get_level_values(0)[0]].index)
k_of = np.array([names.index(n) for n in sec])
GRP = np.full(len(sec), "other", dtype=object)
for a, b, gname in [(56, 56, "vehicles_fuel"), (90, 91, "vehicles_fuel"), (114, 115, "vehicles_fuel"), (95, 110, "elec_heat"),
                    (67, 72, "construction"), (112, 113, "construction"), (84, 89, "equipment"), (92, 92, "equipment"),
                    (0, 16, "food"), (34, 45, "food"), (118, 118, "food"), (135, 137, "public_direct")]:
    GRP[(k_of >= a) & (k_of <= b)] = gname
PUBS = np.where(GRP == "public_direct")[0]

GROUPS = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "public_direct", "other"]
def decompose(y):
    c = np.where(GRP == "public_direct", 0.0, m*y)                 # direct final purchases of non-public products
    c = c + m*(A.values[:, PUBS] @ y[PUBS])                      # inputs bought by public-service sectors
    inter = m[PUBS]*(A.values[np.ix_(PUBS, PUBS)] @ y[PUBS])   # purchases among public-service sectors (full footprint)
    c[PUBS] = s[PUBS]*y[PUBS]                                   # public sectors' own (scope-1) emissions only
    out = {g_: float(c[GRP == g_].sum())/1e9 for g_ in GROUPS}
    out["other"] += float(inter.sum())/1e9                      # inter-public purchases booked under 'other' (review #10)
    return out
# public share of GFCF, IMF ICSD 2015-2019
ic = pd.read_csv(f"{ZD}/mrio/icsd.csv"); ic["yr"] = ic.TIME_PERIOD.astype(int); ic = ic[ic.yr.between(2015, 2019)]
pv = ic.pivot_table(index=["COUNTRY", "yr"], columns="INDICATOR", values="v").reset_index()
G, PS, PP = "P51G_S13_Q_POGDP_PT", "P51G_PS_Q_POGDP_PT", "P51G_PUPVT_Q_POGDP_PT"   # % of GDP (ratios = shares)
pv = pv.dropna(subset=[G, PS])
pv["tot"] = pv[[G, PS]].sum(axis=1) + pv[PP].fillna(0)
pv["lo"] = pv[G]/pv.tot; pv["hi"] = (pv[G] + pv[PP].fillna(0))/pv.tot
sh = pv.groupby("COUNTRY")[["lo", "hi"]].mean()
ISO = {"AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "ES": "ESP", "FI": "FIN", "FR": "FRA",
       "GR": "GRC", "HR": "HRV", "HU": "HUN", "IE": "IRL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD", "PL": "POL",
       "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK", "GB": "GBR", "US": "USA", "JP": "JPN", "CN": "CHN", "CA": "CAN", "KR": "KOR",
       "BR": "BRA", "IN": "IND", "MX": "MEX", "RU": "RUS", "AU": "AUS", "CH": "CHE", "TR": "TUR", "TW": "TWN", "NO": "NOR", "ID": "IDN", "ZA": "ZAF"}
P["iso3"] = P.region.map(ISO); P["resolved"] = P.iso3.notna()
P["pub_lo"] = P.iso3.map(sh.lo); P["pub_hi"] = P.iso3.map(sh.hi); P["pub_share_imputed"] = P.pub_lo.isna()
med_lo, med_hi = float(P.pub_lo.median()), float(P.pub_hi.median())
P["pub_lo"] = P.pub_lo.fillna(med_lo); P["pub_hi"] = P.pub_hi.fillna(med_hi)
P["proc_lo_Mt"] = P.gov_cons_Mt + P.pub_lo*P.gfcf_Mt; P["proc_hi_Mt"] = P.gov_cons_Mt + P.pub_hi*P.gfcf_Mt
# construction-weighted upper bound: public GFCF valued at its EUR amount but at the GHG intensity of construction GFCF
P["proc_hiC_Mt"] = P.gov_cons_Mt + P.pub_hi*P.gfcf_MEUR*P.gfcf_constr_intensity/1e9
P["proc_share_lo_pct"] = 100*P.proc_lo_Mt/P.total_fp_Mt; P["proc_share_hi_pct"] = 100*P.proc_hi_Mt/P.total_fp_Mt
dec = []
for _, row in P.iterrows():
    r = row.region
    y = Y[(r, gov)].reindex(A.index).fillna(0).values + row.pub_lo*Y[(r, gfcf)].reindex(A.index).fillna(0).values
    d = decompose(y); d["region"] = r; dec.append(d)
Dg = pd.DataFrame(dec)
P = P.merge(Dg.rename(columns={g_: "grp_" + g_ for g_ in GROUPS}), on="region")
P["grp_check"] = P[["grp_" + g_ for g_ in GROUPS]].sum(axis=1) - P.proc_lo_Mt
P.round(4).to_csv(OUT/"r44c_procurement_footprint.csv", index=False)
T = P[["gov_cons_Mt", "gfcf_Mt", "total_fp_Mt", "proc_lo_Mt", "proc_hi_Mt", "proc_hiC_Mt", "production_Mt"]].sum()
R = {"world_total_footprint_Gt": round(T.total_fp_Mt/1e3, 2), "world_production_Gt_check": round(T.production_Mt/1e3, 2),
     "gov_consumption_Gt": round(T.gov_cons_Mt/1e3, 2), "gfcf_all_Gt": round(T.gfcf_Mt/1e3, 2),
     "procurement_Gt": [round(T.proc_lo_Mt/1e3, 2), round(T.proc_hi_Mt/1e3, 2)],
     "procurement_share_pct": [round(100*T.proc_lo_Mt/T.total_fp_Mt, 1), round(100*T.proc_hi_Mt/T.total_fp_Mt, 1)],
     "procurement_construction_weighted_upper_Gt": round(T.proc_hiC_Mt/1e3, 2),
     "procurement_construction_weighted_upper_share_pct": round(100*T.proc_hiC_Mt/T.total_fp_Mt, 1),
     "world_group_shares_pct": {g_: round(100*float(P["grp_" + g_].sum())/float(P.proc_lo_Mt.sum()), 1) for g_ in GROUPS},
     "decomposition_max_abs_error_Mt": round(float(P.grp_check.abs().max()), 4),
     "china_share_of_procurement_pct": round(100*float(P[P.region == "CN"].proc_lo_Mt.iloc[0])/T.proc_lo_Mt, 1),
     "public_share_median_imputed": [round(med_lo, 3), round(med_hi, 3)], "regions_imputed_share": P[P.pub_share_imputed].region.tolist(),
     "notes": ["EXIOBASE 3.9.6 2022 ixi; GHG = fossil CO2 + 28 CH4 + 265 N2O + 23500 SF6 + HFC + PFC (AR5); no LULUCF (peat decay excluded)",
               "public GFCF share from IMF ICSD 2015-2019 applied to 2022 (stability assumed)",
               "government final consumption includes purchases of market output and the cost of non-market output (SNA); "
               "its footprint is the supply-chain footprint of that output - wages carry no direct emissions"]}
json.dump(R, open(OUT/"r44c_procurement_footprint.json", "w"), indent=1); print(json.dumps(R, indent=1))
print(P.sort_values("proc_hi_Mt", ascending=False)[["region", "proc_lo_Mt", "proc_hi_Mt", "proc_share_lo_pct", "proc_share_hi_pct", "pub_share_imputed"]].head(15).round(1).to_string())
