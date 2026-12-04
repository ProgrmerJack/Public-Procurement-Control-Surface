"""R44d — Carbon-weighted coverage of public-procurement emissions by climate-procurement rules (design R44 + A1).
Inputs: $ZD/oxcpm/cpm_procurement_surveys.parquet (r44a), results/revival/r44c_procurement_footprint.csv (EXIOBASE
2022 procurement footprint by region), $ZD/mrio/sng_shares.csv (OECD SNG-WOFI: state+local share of general
government intermediate consumption E112 and direct investment E121, latest year).
Layers per jurisdiction x tier (central / sub-national): paper (tool in force targeting the tier, mandatory or
voluntary) > mandatory (tier marked Mandatory) > env_required (+ required environmental content) > numeric
(+ numeric requirement). Scenarios: lower (tier-specific marks; firm majority > 0.5), central (majority >= 0.5;
'unspecified' tier mandatory covers both tiers), upper (any firm; unspecified/sectoral cover both tiers).
EU-level tools apply to all 27 EU members; Member-State tools to that state. California tools cover California's
share of US sub-national procurement = its GDP share (14%, assumed, flagged). Jurisdictions inside EXIOBASE RoW
regions are listed as unresolved (GLORIA needed). Unsurveyed: China (tool listed, scoping form only), Tuerkiye.
Unknowable band Z: emissions covered at the numeric layer by tools with no measured pre-rule baseline in the atlas
(R33 cells with a measured ex-ante share: EU CVD, EU EED annex products, US federal ZEV (EO 14057; revoked)).
Output: results/revival/r44d_carbon_coverage.json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
S = pd.read_parquet(f"{ZD}/oxcpm/cpm_procurement_surveys.parquet")
S = S[S.status_in_force == 1].copy()
P = pd.read_csv(RES/"r44c_procurement_footprint.csv")
sh = pd.read_csv(f"{ZD}/mrio/sng_shares.csv"); sh = sh[sh.SECTOR == "S13M"].set_index("REF_AREA")
EU = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
JR = {"australia": "AU", "brazil": "BR", "canada": "CA", "china": "CN", "denmark": "DK", "france": "FR", "germany": "DE", "india": "IN", "indonesia": "ID",
      "italy": "IT", "japan": "JP", "republic-of-korea": "KR", "mexico": "MX", "netherlands": "NL", "poland": "PL", "russia": "RU", "south-africa": "ZA",
      "sweden": "SE", "united-kingdom-of-great-britain-and-northern-ireland": "GB", "united-states-of-america": "US", "turkiye": "TR"}
CA_SHARE = 0.14
# emissions by region x tier (central scenario uses proc_lo; bounds reported separately)
def split(r, col):
    row = P[P.region == r].iloc[0]; iso = row.iso3
    s_ic = sh.E112.get(iso, np.nan)/100; s_iv = sh.E121.get(iso, np.nan)/100
    s_ic = 0.5 if np.isnan(s_ic) else s_ic; s_iv = 0.5 if np.isnan(s_iv) else s_iv
    pub = row[col] - row.gov_cons_Mt
    return {"central": row.gov_cons_Mt*(1 - s_ic) + pub*(1 - s_iv), "sub": row.gov_cons_Mt*s_ic + pub*s_iv}
TIERS = {"national": "central", "regional": "sub", "local": "sub"}
def cov(g, layer, scen):
    """g: surveys of one tool (several firms). returns set of tiers covered at this layer"""
    out = set()
    thr = {"lower": lambda m: m > 0.5, "central": lambda m: m >= 0.5, "upper": lambda m: m > 0}[scen]
    flag = {"paper": None, "mandatory": None, "env_required": "env_required", "numeric": "numeric"}[layer]
    if flag is not None and not thr(g[flag].mean()): return out
    want = ["mandatory", "voluntary"] if layer == "paper" else ["mandatory"]
    for t, tier in TIERS.items():
        if thr(g[f"tier_{t}"].isin(want).mean()): out.add(tier)
    for t in ["unspecified", "sectoral", "supranational"]:
        if thr(g[f"tier_{t}"].isin(want).mean()):
            out |= ({"central"} if scen == "lower" else {"central", "sub"})
    return out
LAY = ["paper", "mandatory", "env_required", "numeric"]
covered = {}   # (region, tier, layer, scen) -> bool ; plus tool lists
tools = S.groupby(["jurisdiction", "tool_id"])
for (jur, tid), g in tools:
    regs = EU if jur == "european-union" else ([JR[jur]] if jur in JR else (["US"] if jur == "california" else []))
    for scen in ["lower", "central", "upper"]:
        for layer in LAY:
            for tier in cov(g, layer, scen):
                for r in regs:
                    key = (r, tier if jur != "california" else "sub_CA", layer, scen); covered[key] = True
R = {"unresolved_jurisdictions_RoW": sorted(set(S.jurisdiction) - set(JR) - {"european-union", "california"}),
     "unsurveyed": ["china (1 tool listed; scoping form only)", "turkiye (4 tools listed; no survey files)"]}
for col in ["proc_lo_Mt", "proc_hiC_Mt"]:
    E = {r: split(r, col) for r in P.region}
    tot = sum(v["central"] + v["sub"] for v in E.values())
    res = {}
    for scen in ["lower", "central", "upper"]:
        res[scen] = {}
        for layer in LAY:
            c = 0.0
            for r, v in E.items():
                c += v["central"]*covered.get((r, "central", layer, scen), False)
                sub = v["sub"]*covered.get((r, "sub", layer, scen), False)
                if r == "US" and not covered.get((r, "sub", layer, scen), False):
                    sub = v["sub"]*CA_SHARE*covered.get((r, "sub_CA", layer, scen), False)
                c += sub
            res[scen][layer] = {"Gt": round(c/1e3, 2), "pct_of_world_procurement": round(100*c/tot, 1)}
    res["world_procurement_Gt"] = round(tot/1e3, 2)
    res["china_pct"] = round(100*(E["CN"]["central"] + E["CN"]["sub"])/tot, 1)
    res["RoW_regions_pct"] = round(100*sum(E[r]["central"] + E[r]["sub"] for r in ["WA", "WE", "WF", "WL", "WM"])/tot, 1)
    R[col] = res
# unknowable band: numeric-covered emissions whose tools have a measured baseline (atlas) vs not
known_regs_tools = {"european-union": ["2019/1161", "2023/1791"], "united-states-of-america": []}   # EO 14057 revoked -> not in force
R["Z_rule"] = "numeric-layer emissions minus those covered only through EU CVD (2019/1161) or EED (2023/1791), the numeric tools with a measured ex-ante baseline (atlas cells 6, 13-20)"
num = S.groupby(["jurisdiction", "tool_id"]).filter(lambda g: g.numeric.mean() >= 0.5)
num_known = num[num.tool.str.contains("2019/1161|2023/1791", regex=True)]
R["numeric_tools_central"] = num.groupby(["jurisdiction", "tool_id"]).tool.first().str.slice(0, 80).tolist()
R["numeric_tools_with_measured_baseline"] = num_known.groupby(["jurisdiction", "tool_id"]).tool.first().str.slice(0, 80).tolist()
# ---- Amendment A2: product-scope weighting (post-hoc correction) ----
SC = pd.read_csv(RES/"r44_tool_scope_codes.csv").set_index("tool_id").scope
GR = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "public_direct", "other"]
def wts(scope, scen):
    w = dict.fromkeys(GR, 0.0); pd_ = {"lower": 0.0, "central": 0.5, "upper": 1.0}[scen]
    if "V" in scope: w["vehicles_fuel"] = 1.0; w["public_direct"] = max(w["public_direct"], pd_)
    if "C" in scope: w["construction"] = 1.0
    if scope == "E": w["elec_heat"] = 1.0
    if scope == "B":
        w["elec_heat"] = w["equipment"] = 1.0; w["public_direct"] = max(w["public_direct"], pd_)
        if scen == "upper": w["construction"] = 1.0
    if scope == "BR":
        if scen == "central": w["equipment"] = w["food"] = 1.0
        if scen == "upper": w = dict.fromkeys(GR, 1.0)
    return w
GS = P.set_index("region")[["grp_" + g for g in GR]].div(P.set_index("region").proc_lo_Mt, axis=0)   # group shares per region
cover_w = {}   # (region, tier, layer, scen) -> {group: weight}
for (jur, tid), g in tools:
    regs = EU if jur == "european-union" else ([JR[jur]] if jur in JR else (["US"] if jur == "california" else []))
    scope = SC.get(tid, "BR")
    for scen in ["lower", "central", "upper"]:
        for layer in ["env_required", "numeric"]:
            w = wts(scope, scen)
            for tier in cov(g, layer, scen):
                for r in regs:
                    key = (r, tier if jur != "california" else "sub_CA", layer, scen)
                    cur = cover_w.setdefault(key, dict.fromkeys(GR, 0.0))
                    for k in GR: cur[k] = max(cur[k], w[k])
E = {r: split(r, "proc_lo_Mt") for r in P.region}; tot = sum(v["central"] + v["sub"] for v in E.values())
RW = {}
for scen in ["lower", "central", "upper"]:
    RW[scen] = {}
    for layer in ["env_required", "numeric"]:
        c = 0.0
        for r, v in E.items():
            shr = GS.loc[r]
            for tier in ["central", "sub"]:
                w = cover_w.get((r, tier, layer, scen))
                f = 1.0
                if w is None and r == "US" and tier == "sub":
                    w = cover_w.get((r, "sub_CA", layer, scen)); f = CA_SHARE
                if w: c += f*v[tier]*sum(w[k]*shr["grp_" + k] for k in GR)
        RW[scen][layer] = {"Gt": round(c/1e3, 2), "pct_of_world_procurement": round(100*c/tot, 1)}
R["scope_weighted_A2"] = RW
R["scope_codes_note"] = "single coder (flagged); results/revival/r44_tool_scope_codes.csv; uncoded tools default BR"
json.dump(R, open(RES/"r44d_carbon_coverage.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
