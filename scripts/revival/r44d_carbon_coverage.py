"""R44d — Carbon-weighted coverage of public-procurement emissions by climate-procurement rules (design R44, A1, A2).
Rewritten after the fresh code review (defects #1-#3, #8): tool-level in-force decision, docstring tier rules,
additive public-direct weights, emissions-valued unknown band, conditional (assessed) shares, sensitivity rows.
Inputs: $ZD/oxcpm/cpm_procurement_surveys.parquet (r44a); results/revival/r44c_procurement_footprint.csv (r44c);
$ZD/mrio/sng_shares.csv (OECD SNG-WOFI state+local share of GG intermediate consumption E112 / direct investment E121);
results/revival/r44_tool_scope_codes.csv (adjudicated scope codes, two coders).
Scenario thresholds on a tool's firm-majority (share of firms marking): lower > 0.5, central >= 0.5, upper > 0.
In force: the same threshold on status_in_force, decided per tool; all surveys of an in-force tool are then used.
Tiers: national -> central government; regional/local -> sub-national. lower: tier-specific marks only. central:
'unspecified' covers both tiers. upper: 'unspecified', 'sectoral' and 'supranational' cover both tiers.
Layers: paper (tier marked mandatory or voluntary) > mandatory > env_required > narrative (env_required and the firm's
own narrative cites a provision obliging buyers, two blind coders, adjudicated) ; numeric reported alongside; A2 product-scope weighting
for env_required and numeric (public_direct: V and B scopes add 0.5 each in central, 1 each in upper, capped at 1).
Denominators: (i) world procurement emissions; (ii) assessed = CPM jurisdictions resolved in EXIOBASE with surveys
(EU27 via EU and Member-State tools; JR jurisdictions; Russia counted as assessed with 0 tools listed);
unassessed slices reported: China (tool listed, no survey), Tuerkiye (no files), CPM jurisdictions inside EXIOBASE
RoW regions, and non-CPM countries (outside the frame).
Unknown-baseline band Z (governance blindness): A2 numeric coverage from tools without a measured ex-ante baseline in
the atlas (only EU CVD 2019/1161 and EED 2023/1791 have one).
Sensitivities: without public-sector direct emissions (numerator and denominator); US public_direct share capped at
the median of peer high-income regions (EXIOBASE gives US public services 735 Mt direct emissions, ~10x peers).
Output: results/revival/r44d_carbon_coverage.json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
S = pd.read_parquet(f"{ZD}/oxcpm/cpm_procurement_surveys.parquet")
NC = pd.read_csv(RES/"r44_narrative_codes_adjudicated.csv")[["tool_id", "firm_n", "M"]]   # two blind coders, adjudicated
S = S.merge(NC, on=["tool_id", "firm_n"], how="left"); S["narr_M"] = (S.env_required.eq(1) & S.M.eq(1)).astype(int)
MRIO = os.environ.get("MRIO", "exiobase")
P = pd.read_csv(RES/"r44c_procurement_footprint.csv").set_index("region")
if MRIO == "icio":   # second-MRIO run: OECD ICIO 2025 (r44h), countries resolved directly; regional remainders -> RoW bucket
    I = pd.read_csv(RES/"r44h_icio_footprint.csv")
    inv = {v: k for k, v in {"AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "ES": "ESP", "FI": "FIN",
           "FR": "FRA", "GR": "GRC", "HR": "HRV", "HU": "HUN", "IE": "IRL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD",
           "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK", "GB": "GBR", "US": "USA", "JP": "JPN", "CN": "CHN", "CA": "CAN",
           "KR": "KOR", "BR": "BRA", "IN": "IND", "MX": "MEX", "RU": "RUS", "AU": "AUS", "CH": "CHE", "TR": "TUR", "TW": "TWN", "NO": "NOR",
           "ID": "IDN", "ZA": "ZAF"}.items()}
    rem = {"ROW": "WA", "A2_X": "WE", "A7_X": "WE", "A9_X": "WA", "F4_X": "WF", "F6_X": "WF", "S2_X": "WL", "S3_X": "WL", "S4_X": "WL", "S7_X": "WL", "S8_X": "WL"}
    I["region"] = I.iso3.map(lambda c: rem.get(c, inv.get(c, c)))
    I = I.groupby("region").sum(numeric_only=True); I["iso3"] = [{v: k for k, v in inv.items()}.get(r, r) if r not in ("WA", "WE", "WF", "WL", "WM") else np.nan for r in I.index]
    I["proc_hiC_Mt"] = I.proc_hi_Mt
    P = I
# R44e: CPM jurisdictions inside EXIOBASE RoW regions resolved with OECD GHGFP 2025 (calibrated on EXIOBASE); taken out of
# their RoW region and added as own regions, with the RoW region's product-group shares
NR = pd.read_csv(RES/"r44e_oecd_resolve_row.csv"); NR = NR[NR.resolved == True]
if MRIO == "icio": NR = NR.iloc[0:0]   # ICIO resolves these countries directly
GRC = [c for c in P.columns if c.startswith("grp_")]
for _, n in NR.iterrows():
    reg = n.row_region; base = P.loc[reg]; f = n.proc_lo_Mt/base.proc_lo_Mt
    new = {c: base[c]*f for c in ["proc_lo_Mt", "proc_hi_Mt", "proc_hiC_Mt", "total_fp_Mt"] + GRC}
    new.update({"gov_cons_Mt": n.gov_cons_Mt, "iso3": n.iso3, "pub_lo": n.pub_share})
    P.loc[n.iso3] = pd.Series(new)
    for c in ["proc_lo_Mt", "proc_hi_Mt", "proc_hiC_Mt", "total_fp_Mt", "gov_cons_Mt"] + GRC: P.loc[reg, c] = P.loc[reg, c] - (new[c] if c != "gov_cons_Mt" else n.gov_cons_Mt)
sh = pd.read_csv(f"{ZD}/mrio/sng_shares.csv"); sh = sh[sh.SECTOR == "S13M"].set_index("REF_AREA")
SC = pd.read_csv(RES/"r44_tool_scope_codes.csv").set_index("tool_id").scope
EU = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
JR = {"australia": "AU", "brazil": "BR", "canada": "CA", "china": "CN", "denmark": "DK", "france": "FR", "germany": "DE", "india": "IN", "indonesia": "ID",
      "italy": "IT", "japan": "JP", "republic-of-korea": "KR", "mexico": "MX", "netherlands": "NL", "poland": "PL", "russia": "RU", "south-africa": "ZA",
      "sweden": "SE", "united-kingdom-of-great-britain-and-northern-ireland": "GB", "united-states-of-america": "US", "turkiye": "TR",
      "chile": "CHL", "colombia": "COL", "costa-rica": "CRI", "egypt": "EGY", "saudi-arabia": "SAU", "united-arab-emirates": "ARE",
      "singapore": "SGP", "viet-nam": "VNM", "philippines": "PHL", "argentina": "ARG", "thailand": "THA", "nigeria": "NGA", "kenya": "KEN"}
ROW = ["WA", "WE", "WF", "WL", "WM"]; UNASSESSED = ["CN", "TR", "ARG", "THA", "NGA"]   # in frame, tools listed, no parseable survey
ASSESSED = sorted(set(EU) | set(JR.values()) - set(UNASSESSED))
OUTSIDE = sorted(set(P.index) - set(ASSESSED) - set(UNASSESSED) - set(ROW))
ASSESSED = [r for r in ASSESSED if r in P.index]; UNASSESSED = [r for r in UNASSESSED if r in P.index]; ROW = [r for r in ROW if r in P.index]
_missing = sorted((set(EU) | set(JR.values())) - set(P.index))
assert set(P.index) == set(ASSESSED) | set(UNASSESSED) | set(ROW) | set(OUTSIDE), "region partition broken"
CA_SHARE = 0.14
GR = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "public_direct", "other"]
THR = {"lower": lambda m: m > 0.5, "central": lambda m: m >= 0.5, "upper": lambda m: m > 0}
# R45 diagnosis: KNOBS='{"firm":"upper",...}' overrides one analyst choice in the central scenario only (tornado);
# dims: firm (firm-majority threshold on flags and tiers), inforce, tier ('unspecified'/'sectoral' tier rule),
# scope (valuation of broad 'BR' and 'B' scopes), pdw (public-sector direct-emission weight)
KNOBS = json.loads(os.environ.get("KNOBS", "{}"))
def K(dim, scen): return KNOBS.get(dim, scen) if scen == "central" else scen
fallback = []
def split_shares(r):
    iso = P.loc[r, "iso3"] if isinstance(P.loc[r, "iso3"], str) else None
    a, b = (sh.E112.get(iso, np.nan)/100, sh.E121.get(iso, np.nan)/100) if iso else (np.nan, np.nan)
    if np.isnan(a) or np.isnan(b): fallback.append(r)
    return (0.5 if np.isnan(a) else a), (0.5 if np.isnan(b) else b)
def tier_emissions(r, col, drop_public_direct=False, us_cap=None):
    row = P.loc[r]; s_ic, s_iv = split_shares(r)
    gov, pub = row.gov_cons_Mt, row[col] - row.gov_cons_Mt
    shares = row[["grp_" + g for g in GR]]/row.proc_lo_Mt
    if us_cap is not None and r == "US":
        shares = shares.copy(); shares["grp_public_direct"] = us_cap; shares = shares/shares.sum()
    scale = 1.0
    if drop_public_direct: scale = 1 - shares["grp_public_direct"]
    return {"central": (gov*(1 - s_ic) + pub*(1 - s_iv))*scale, "sub": (gov*s_ic + pub*s_iv)*scale}, shares
def tiers_covered(g, layer, scen):
    thr = THR[K("firm", scen)]; out = set()
    flag = {"paper": None, "mandatory": None, "env_required": "env_required", "numeric": "numeric", "narrative": "narr_M"}[layer]
    if flag is not None and not thr(g[flag].mean()): return out
    want = ["mandatory", "voluntary"] if layer == "paper" else ["mandatory"]
    for t, tier in {"national": "central", "regional": "sub", "local": "sub"}.items():
        if thr(g[f"tier_{t}"].isin(want).mean()): out.add(tier)
    ts = K("tier", scen); both = [] if ts == "lower" else (["unspecified"] if ts == "central" else ["unspecified", "sectoral", "supranational"])
    for t in both:
        if thr(g[f"tier_{t}"].isin(want).mean()): out |= {"central", "sub"}
    return out
def wts(scope, scen):
    w = dict.fromkeys(GR, 0.0); pdw = {"lower": 0.0, "central": 0.5, "upper": 1.0}[K("pdw", scen)]; scen = K("scope", scen)
    if "V" in scope: w["vehicles_fuel"] = 1.0; w["public_direct"] += pdw
    if "C" in scope: w["construction"] = 1.0
    if scope == "E": w["elec_heat"] = 1.0
    if scope == "B":
        w["elec_heat"] = w["equipment"] = 1.0; w["public_direct"] += pdw
        if scen == "upper": w["construction"] = 1.0
    if scope == "BR":
        if scen == "central": w["equipment"] = w["food"] = 1.0
        if scen == "upper": w = dict.fromkeys(GR, 1.0)
    return w
def regions_of(jur): return EU if jur == "european-union" else ([JR[jur]] if jur in JR else (["US"] if jur == "california" else []))
def coverage(col="proc_lo_Mt", drop_public_direct=False, us_cap=None, only_tools=None, exclude_tools=None):
    cov_flag, cov_w = {}, {}
    for (jur, tid), g in S.groupby(["jurisdiction", "tool_id"]):
        if only_tools is not None and tid not in only_tools: continue
        if exclude_tools is not None and tid in exclude_tools: continue
        scope = SC.get(tid, "BR")
        for scen in THR:
            if not THR[K("inforce", scen)](g.status_in_force.mean()): continue          # in force decided per tool (review #1)
            for layer in ["paper", "mandatory", "env_required", "narrative", "numeric"]:
                tiers = tiers_covered(g, layer, scen)
                for r in regions_of(jur):
                    for tier in tiers:
                        key = (r, tier if jur != "california" else "sub_CA", layer, scen)
                        cov_flag[key] = True
                        if layer in ("env_required", "numeric", "narrative"):
                            cur = cov_w.setdefault(key, {"public_direct_add": 0.0, **dict.fromkeys(GR, 0.0)}); w = wts(scope, scen)
                            for k in GR:
                                if k != "public_direct": cur[k] = max(cur[k], w[k])
                            cur["public_direct_add"] = min(1.0, cur["public_direct_add"] + w["public_direct"])   # review #2: additive
    res, E, SHR = {}, {}, {}
    for r in P.index: E[r], SHR[r] = tier_emissions(r, col, drop_public_direct, us_cap)
    def tot(regs): return sum(E[r]["central"] + E[r]["sub"] for r in regs)
    world = tot(P.index); assessed = tot(ASSESSED)
    for scen in THR:
        res[scen] = {}
        for layer in ["paper", "mandatory", "env_required", "narrative", "numeric"]:
            for weighted in ([False, True] if layer in ("env_required", "numeric", "narrative") else [False]):
                c = 0.0
                for r in ASSESSED:
                    for tier in ["central", "sub"]:
                        key = (r, tier, layer, scen); f = 1.0
                        if key not in cov_flag and r == "US" and tier == "sub" and (r, "sub_CA", layer, scen) in cov_flag:
                            key = (r, "sub_CA", layer, scen); f = CA_SHARE
                        if key not in cov_flag: continue
                        if not weighted: c += f*E[r][tier]; continue
                        w = cov_w[key]; shr = SHR[r]
                        frac = sum(w[k]*shr["grp_" + k] for k in GR if k != "public_direct") + w["public_direct_add"]*shr["grp_public_direct"]
                        if drop_public_direct: frac = frac - w["public_direct_add"]*shr["grp_public_direct"]; frac /= max(1e-9, 1 - shr["grp_public_direct"])
                        c += f*E[r][tier]*frac
                name = layer + ("_scope_weighted" if weighted else "")
                res[scen][name] = {"Gt": round(c/1e3, 3), "pct_world": round(100*c/world, 1), "pct_assessed": round(100*c/assessed, 1)}
    res["denominators_Gt"] = {"world": round(world/1e3, 2), "assessed": round(assessed/1e3, 2),
        "china_unsurveyed": round(tot(["CN"])/1e3, 2), "other_unsurveyed_TR_ARG_THA_NGA": round(tot(["TR", "ARG", "THA", "NGA"])/1e3, 3),
        "RoW_remainder_nonCPM_and_KEN_ETH_RWA_TZA": round(tot(ROW)/1e3, 2), "outside_frame_resolved": round(tot(OUTSIDE)/1e3, 2)}
    res["denominators_pct_world"] = {k: round(100*v*1e3/world, 1) for k, v in res["denominators_Gt"].items()}
    return res
R = {"main_proc_lo": coverage("proc_lo_Mt"), "construction_weighted_upper_denominator": coverage("proc_hiC_Mt"),
     "sensitivity_without_public_direct": coverage("proc_lo_Mt", drop_public_direct=True)}
peers = ["DE", "FR", "GB", "JP", "IT", "CA", "AU"]
cap = float((P.loc[peers, "grp_public_direct"]/P.loc[peers, "proc_lo_Mt"]).median())
R["sensitivity_US_public_direct_capped"] = {"cap_share": round(cap, 3), "us_raw_share": round(float(P.loc["US", "grp_public_direct"]/P.loc["US", "proc_lo_Mt"]), 3),
                                            **coverage("proc_lo_Mt", us_cap=cap)}
known = set(S[S.tool.str.contains("2019/1161|2023/1791", regex=True, na=False)].tool_id)
kn = coverage("proc_lo_Mt", only_tools=known)
R["unknown_baseline_band_Z"] = {scen: {"numeric_scope_weighted_Gt_total": R["main_proc_lo"][scen]["numeric_scope_weighted"]["Gt"],
                                       "with_measured_baseline_Gt": kn[scen]["numeric_scope_weighted"]["Gt"],
                                       "Z_Gt": round(R["main_proc_lo"][scen]["numeric_scope_weighted"]["Gt"] - kn[scen]["numeric_scope_weighted"]["Gt"], 3)}
                                for scen in THR}
R["tools_with_measured_baseline"] = sorted(known)
R["subnational_share_fallback_50pct_regions"] = sorted(set(fallback))
R["assessed_regions"] = ASSESSED; R["outside_frame_regions"] = OUTSIDE; R["frame_codes_absent_from_mrio"] = _missing
OUTF = Path(os.environ["OUTF"]) if "OUTF" in os.environ else RES/("r44d_carbon_coverage.json" if MRIO == "exiobase" else "r44d_carbon_coverage_icio.json")
json.dump(R, open(OUTF, "w"), indent=1, default=str)
m = R["main_proc_lo"]
print(json.dumps({s: {k: (v["pct_world"], v["pct_assessed"]) for k, v in m[s].items()} for s in THR}, indent=1))
print(m["denominators_pct_world"]); print(json.dumps(R["unknown_baseline_band_Z"])); print("fallback:", R["subnational_share_fallback_50pct_regions"])
for k in ["sensitivity_without_public_direct", "sensitivity_US_public_direct_capped"]:
    print(k, {s: {l: R[k][s][l]["pct_assessed"] for l in ["numeric_scope_weighted", "env_required_scope_weighted"]} for s in THR})

# ---- China primary-statute supplement (separate row; single coder, verified official texts; tracker-only result stays main) ----
# Codes: results/revival/r44_china_supplement_codes.csv (research_notes/China green public procurement statutes/notes.md).
CNE, CNS = tier_emissions("CN", "proc_lo_Mt")
GBM = json.load(open(RES/"r44g_china_gbm_fraction.json"))["coverage_fraction"]
cn_sh = CNS
def cn_cov(layer, scen):
    """returns Mt of China procurement emissions covered at this layer (scope-weighted for env/narrative/numeric)"""
    fr = {"lower": "coverage_fraction_lower", "central": "coverage_fraction_central", "upper": "coverage_fraction_upper"}[scen]
    tot = CNE["central"] + CNE["sub"]
    if layer == "paper": return tot
    if layer == "mandatory": return tot                     # energy-saving ★ items apply mandatorily to all GPL buyers (both tiers)
    w = dict.fromkeys(GR, 0.0)
    # energy-saving catalogue: equipment (Q) - env_required and narrative, not numeric
    if layer in ("env_required", "narrative"): w["equipment"] = 1.0
    # NEV circular: vehicles; 'in principle' -> excluded in lower for narrative/numeric/env
    if scen != "lower": w["vehicles_fuel"] = 1.0; w["public_direct"] = {"central": 0.5, "upper": 1.0}[scen]
    # green building materials: data-based fraction of China's public construction (r44g: official cumulative GBM purchases,
    # annualised, over EXIOBASE public-construction material purchases), applied to the construction group, both tiers
    f = GBM[scen]
    c = sum(w[k]*cn_sh["grp_" + k] for k in GR)*tot + f*cn_sh["grp_construction"]*tot
    return c
CNR = {}
for scen in THR:
    CNR[scen] = {}
    for layer in ["paper", "mandatory", "env_required", "narrative", "numeric"]:
        key = layer if layer in ("paper", "mandatory") else layer + "_scope_weighted"
        base = R["main_proc_lo"][scen][key]["Gt"]*1e3
        cnc = cn_cov(layer, scen)
        assessed_plus = R["main_proc_lo"]["denominators_Gt"]["assessed"]*1e3 + CNE["central"] + CNE["sub"]
        world = R["main_proc_lo"]["denominators_Gt"]["world"]*1e3
        CNR[scen][key] = {"china_Gt": round(cnc/1e3, 3), "china_pct_of_china": round(100*cnc/(CNE["central"] + CNE["sub"]), 1),
                          "pct_world": round(100*(base + cnc)/world, 1), "pct_assessed_incl_china": round(100*(base + cnc)/assessed_plus, 1)}
R["china_supplement"] = CNR
R["china_supplement_note"] = ("codes on verified official texts (two coders, see r44_china_codes_agreement); green-building-materials coverage "
                              "fraction data-based (r44g: 0.021/0.040/0.076 of public construction); Tendering and Bidding Law has no green requirement")
json.dump(R, open(OUTF, "w"), indent=1, default=str)
print(json.dumps(CNR, indent=1))
