"""R45b: carbon-weighted coverage of public-procurement emissions by climate-procurement rules, coded from each rule's
own legal text (protocol: results/revival/R45_STATUTE_CODING_PROTOCOL.md; codes: r45_statute_codes_adjudicated.csv).
Replaces the R44 survey-checkbox layers and the analyst-valued 'broad' product scope.

Cell = (region, tier, product group). Covered at a layer if >= 1 tool is in force on 2025-12-31, has the layer's code
= 1 and names the group (binding layer: all groups). Layers: paper (listed in tracker, in force) > binding on buyers >
environmental requirement > numeric requirement > numeric with threshold above pre-rule practice (baselines.csv).
Groups -> MRIO groups: vehicles -> vehicles_fuel + fleet share of public-sector direct emissions; energy -> elec_heat;
buildings_ops -> elec_heat + building share of public-sector direct emissions; construction, equipment, food, other ->
same; all -> every group. Fleet/building split of public-sector direct emissions: 0.5/0.5 (sensitivity 0.3/0.7,
0.7/0.3). Tiers: central / subnational / both; 'sectoral' covers no general tier (reported).
Primary MRIO: OECD ICIO 2025 (r44h). Sensitivity: EXIOBASE 3.9.6 (r44c + r44e RoW resolution).
Coder interval (pre-specified): lower = both coders 1 (scope: intersection), upper = either coder 1 (scope: union);
central = adjudicated. Other uncertainties are reported one row each, never stacked.
China: primary-statute supplement (R44; two coders; green-building-materials fraction from data, r44g).
Outputs: results/revival/r45_statute_coverage.json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
GR = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "public_direct", "other"]
EU = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
ISO2 = {"AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "ES": "ESP", "FI": "FIN",
        "FR": "FRA", "GR": "GRC", "HR": "HRV", "HU": "HUN", "IE": "IRL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD",
        "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK", "GB": "GBR", "US": "USA", "JP": "JPN", "CN": "CHN", "CA": "CAN",
        "KR": "KOR", "BR": "BRA", "IN": "IND", "MX": "MEX", "RU": "RUS", "AU": "AUS", "CH": "CHE", "TR": "TUR", "TW": "TWN", "NO": "NOR",
        "ID": "IDN", "ZA": "ZAF"}
JR = {"australia": "AU", "brazil": "BR", "canada": "CA", "denmark": "DK", "france": "FR", "germany": "DE", "india": "IN", "indonesia": "ID",
      "italy": "IT", "japan": "JP", "republic-of-korea": "KR", "mexico": "MX", "netherlands": "NL", "poland": "PL", "russia": "RU", "south-africa": "ZA",
      "sweden": "SE", "united-kingdom-of-great-britain-and-northern-ireland": "GB", "united-states-of-america": "US",
      "chile": "CHL", "colombia": "COL", "costa-rica": "CRI", "egypt": "EGY", "saudi-arabia": "SAU", "united-arab-emirates": "ARE",
      "singapore": "SGP", "viet-nam": "VNM", "philippines": "PHL", "kenya": "KEN", "ethiopia": "ETH"}
ROWREG = ["WA", "WE", "WF", "WL", "WM"]; UNASSESSED = ["CN", "TR", "ARG", "THA", "NGA"]
CA_SHARE = 0.14   # California share of US sub-national procurement (state GDP share; assumed, flagged)

def load_P(mrio):
    P = pd.read_csv(RES/"r44c_procurement_footprint.csv").set_index("region")
    if mrio == "icio":
        I = pd.read_csv(RES/"r44h_icio_footprint.csv"); inv = {v: k for k, v in ISO2.items()}
        rem = {"ROW": "WA", "A2_X": "WE", "A7_X": "WE", "A9_X": "WA", "F4_X": "WF", "F6_X": "WF", "S2_X": "WL", "S3_X": "WL", "S4_X": "WL", "S7_X": "WL", "S8_X": "WL"}
        I["region"] = I.iso3.map(lambda c: rem.get(c, inv.get(c, c)))
        I = I.groupby("region").sum(numeric_only=True)
        I["iso3"] = [ISO2.get(r, r) if r not in ROWREG else np.nan for r in I.index]
        return I
    NR = pd.read_csv(RES/"r44e_oecd_resolve_row.csv"); NR = NR[NR.resolved == True]
    GRC = [c for c in P.columns if c.startswith("grp_")]
    for _, n in NR.iterrows():
        reg = n.row_region; base = P.loc[reg]; f = n.proc_lo_Mt/base.proc_lo_Mt
        new = {c: base[c]*f for c in ["proc_lo_Mt", "proc_hi_Mt", "proc_hiC_Mt", "total_fp_Mt"] + GRC}
        new.update({"gov_cons_Mt": n.gov_cons_Mt, "iso3": n.iso3, "pub_lo": n.pub_share}); P.loc[n.iso3] = pd.Series(new)
        for c in ["proc_lo_Mt", "proc_hi_Mt", "proc_hiC_Mt", "total_fp_Mt", "gov_cons_Mt"] + GRC:
            P.loc[reg, c] = P.loc[reg, c] - (new[c] if c != "gov_cons_Mt" else n.gov_cons_Mt)
    return P

SH = pd.read_csv(f"{ZD}/mrio/sng_shares.csv"); SH = SH[SH.SECTOR == "S13M"].set_index("REF_AREA")
def emissions(P, r, col="proc_lo_Mt", sng_fallback=0.5):
    row = P.loc[r]; iso = row.iso3 if isinstance(row.iso3, str) else None
    a = SH.E112.get(iso, np.nan)/100 if iso else np.nan; b = SH.E121.get(iso, np.nan)/100 if iso else np.nan
    fb = bool(np.isnan(a) or np.isnan(b)); a = sng_fallback if np.isnan(a) else a; b = sng_fallback if np.isnan(b) else b
    gov, pub = row.gov_cons_Mt, row[col] - row.gov_cons_Mt
    shares = (row[["grp_" + g for g in GR]]/row.proc_lo_Mt).rename(lambda c: c[4:])
    return {"central": gov*(1 - a) + pub*(1 - b), "sub": gov*a + pub*b}, shares, fb

def regions_of(jur): return EU if jur == "european-union" else ([JR[jur]] if jur in JR else (["US"] if jur == "california" else []))
def tiers_of(t):
    t = str(t).strip().lower()
    return {"central": ["central"], "subnational": ["sub"], "both": ["central", "sub"]}.get(t, [])

def group_weights(groups, fleet=0.5):
    w = dict.fromkeys(GR, 0.0); g = {x.strip().lower() for x in str(groups).split(";") if x.strip() and x.strip().lower() != "nan"}
    if "all" in g: return dict.fromkeys(GR, 1.0)
    if "vehicles" in g: w["vehicles_fuel"] = 1.0; w["public_direct"] += fleet
    if "energy" in g: w["elec_heat"] = 1.0
    if "buildings_ops" in g: w["elec_heat"] = 1.0; w["public_direct"] += 1 - fleet
    for k in ["construction", "equipment", "food", "other"]:
        if k in g: w[k] = 1.0
    w["public_direct"] = min(1.0, w["public_direct"]); return w

LAYERS = ["paper", "binding", "env", "numeric", "numeric_binds_beyond_practice", "numeric_binds_or_partly"]
def coverage(codes, P, col="proc_lo_Mt", fleet=0.5, sng_fallback=0.5, beyond=None):
    """codes: one row per tool with jurisdiction, in_force_ref, binding_on_buyers, env_requirement, numeric, scope_env,
    scope_numeric, tiers. beyond: set of tool_ids whose numeric threshold exceeds pre-rule practice."""
    cells = {}   # (region, tier, layer) -> weights
    for _, t in codes.iterrows():
        if t.in_force_ref != 1: continue
        tiers = tiers_of(t.tiers) if str(t.tiers).lower() not in ("", "nan") else ["central", "sub"]
        spec = [("paper", "all")]
        if t.binding_on_buyers == 1:
            spec.append(("binding", "all"))
            if t.env_requirement == 1: spec.append(("env", t.scope_env))
            if t.env_requirement == 1 and t.numeric == 1:
                spec.append(("numeric", t.scope_numeric))
                if beyond is not None:
                    # only groups that are both in the numeric scope and carry a sourced baseline verdict
                    num_g = {x.strip() for x in str(t.scope_numeric).split(";")}
                    for lay, verd in [("numeric_binds_beyond_practice", ("binds",)), ("numeric_binds_or_partly", ("binds", "partly"))]:
                        g_ = sorted(set().union(*[set(str(r.groups).split(";")) for r in beyond.itertuples() if r.tool_id == t.tool_id and r.verdict in verd] or [set()]) & (num_g | ({"vehicles", "energy", "buildings_ops", "construction", "equipment", "food", "other"} if "all" in num_g else set())))
                        if g_: spec.append((lay, ";".join(g_)))
        for r in regions_of(t.jurisdiction):
            for tier in tiers:
                tk = "sub_CA" if (t.jurisdiction == "california" and tier == "sub") else tier
                if t.jurisdiction == "california" and tier == "central": continue
                for layer, grp in spec:   # union of covered groups per cell; weights computed once from the union
                    cells.setdefault((r, tk, layer), set()).update(x.strip().lower() for x in str(grp).split(";") if x.strip() and x.strip().lower() != "nan")
    cells = {k: group_weights(";".join(sorted(v)), fleet) for k, v in cells.items()}
    ASSESSED = sorted(r for r in (set(EU) | set(JR.values())) if r in P.index and r not in UNASSESSED)
    E, SHR, fb = {}, {}, []
    for r in P.index:
        E[r], SHR[r], f = emissions(P, r, col, sng_fallback)
        if f: fb.append(r)
    world = sum(E[r]["central"] + E[r]["sub"] for r in P.index); assessed = sum(E[r]["central"] + E[r]["sub"] for r in ASSESSED)
    out = {}
    for layer in LAYERS:
        c = 0.0; by_group = dict.fromkeys(GR, 0.0)
        for r in ASSESSED:
            for tier in ["central", "sub"]:
                key, f = (r, tier, layer), 1.0
                if r == "US" and tier == "sub" and key not in cells and (r, "sub_CA", layer) in cells: key, f = (r, "sub_CA", layer), CA_SHARE
                if key not in cells: continue
                for k in GR:
                    v = f*E[r][tier]*cells[key][k]*SHR[r][k]; c += v; by_group[k] += v
        out[layer] = {"Gt": round(c/1e3, 3), "pct_assessed": round(100*c/assessed, 1), "pct_world": round(100*c/world, 1),
                      "by_group_Gt": {k: round(v/1e3, 3) for k, v in by_group.items()}}
    out["denominators_Gt"] = {"world": round(world/1e3, 2), "assessed": round(assessed/1e3, 2)}
    out["denominators_pct_world"] = {"assessed": round(100*assessed/world, 1)}
    out["sng_fallback_regions"] = sorted(set(fb) & set(ASSESSED))
    return out, E, SHR

def china_cov(P, scen, fleet=0.5):
    """China supplement (R44 coding of verified official texts; two coders). Layers: binding/env: energy-saving
    mandatory (star) items -> equipment; NEV circular (in principle; excluded in lower) -> vehicles; green building
    materials -> data-based fraction of construction (r44g). Numeric: NEV 30% floor (central/upper) + GBM fraction."""
    E, shr, _ = emissions(P, "CN"); tot = E["central"] + E["sub"]
    GBM = json.load(open(RES/"r44g_china_gbm_fraction.json"))["coverage_fraction"][scen]
    nev = 0.0 if scen == "lower" else 1.0
    env = (shr["equipment"] + nev*(shr["vehicles_fuel"] + fleet*shr["public_direct"]) + GBM*shr["construction"])*tot
    num = (nev*(shr["vehicles_fuel"] + fleet*shr["public_direct"]) + GBM*shr["construction"])*tot
    return {"paper": tot, "binding": env, "env": env, "numeric": num}, tot

if __name__ == "__main__":
    C = pd.read_csv(RES/"r45_statute_codes_adjudicated.csv")
    BL = RES/"r45_binds_beyond_practice.csv"
    beyond = pd.read_csv(BL) if BL.exists() else None
    def bound(which):
        d = C.copy()
        for c in ["in_force_ref", "binding_on_buyers", "env_requirement", "numeric"]:
            a, b = d[c + "_A"].fillna(0), d[c + "_B"].fillna(0)
            d[c] = (a*b) if which == "lower" else np.maximum(a, b)
        for c in ["scope_env", "scope_numeric"]:
            ALLG = {"vehicles", "energy", "buildings_ops", "construction", "equipment", "food", "other"}
            def comb(x, y):
                def gs(v):
                    s_ = {t.strip().lower() for t in str(v).split(";") if t.strip() and t.strip().lower() != "nan"}
                    return ALLG if "all" in s_ else s_
                sx, sy = gs(x), gs(y)
                s_ = (sx & sy) if which == "lower" else (sx | sy); return "all" if s_ == ALLG else ";".join(sorted(s_))
            d[c] = [comb(x, y) for x, y in zip(d[c + "_A"], d[c + "_B"])]
        return d
    R = {"protocol": "R45_STATUTE_CODING_PROTOCOL.md", "n_tools": int(len(C)), "reference_date": "2025-12-31"}
    for mrio in ["icio", "exiobase"]:
        P = load_P(mrio); R[mrio] = {}
        for name, codes in [("central", C), ("coder_lower", bound("lower")), ("coder_upper", bound("upper"))]:
            res, E, SHR = coverage(codes, P, beyond=beyond)
            scen = {"central": "central", "coder_lower": "lower", "coder_upper": "upper"}[name]
            cn, cntot = china_cov(P, scen); world = res["denominators_Gt"]["world"]*1e3; ap = res["denominators_Gt"]["assessed"]*1e3 + cntot
            for layer in LAYERS:
                cv = cn.get(layer, cn["numeric"] if layer == "numeric_binds_beyond_practice" else 0.0)
                if layer.startswith("numeric_binds"): cv = 0.0   # China: NEV 30% floor and star list are slack (baselines.csv)
                res[layer]["incl_china_Gt"] = round((res[layer]["Gt"]*1e3 + cv)/1e3, 3)
                res[layer]["pct_assessed_incl_china"] = round(100*(res[layer]["Gt"]*1e3 + cv)/ap, 1)
                res[layer]["pct_world_incl_china"] = round(100*(res[layer]["Gt"]*1e3 + cv)/world, 1)
            res["china_Gt"] = round(cntot/1e3, 3); res["assessed_plus_china_pct_world"] = round(100*ap/world, 1)
            R[mrio][name] = res
        # reported coder interval: the pre-specified bounds, widened to include the adjudicated central value where an
        # adjudication departs from both coders (france#1: both coders' scope, not credited)
        R[mrio]["interval"] = {l: {k: [min(R[mrio]["coder_lower"][l][k], R[mrio]["central"][l][k]), max(R[mrio]["coder_upper"][l][k], R[mrio]["central"][l][k])]
                                   for k in ["Gt", "incl_china_Gt", "pct_assessed", "pct_assessed_incl_china", "pct_world_incl_china"]} for l in LAYERS}
        # sensitivity: California's pre-amendment Advanced Clean Fleets rule (13 CCR 2013(d), 50% ZEV purchases from 2024)
        # was in force on 2025-12-31 even though the coded tool (the 2025 amendments) was not
        Cca = C.copy(); Cca.loc[Cca.tool_id == "california#1", "in_force_ref"] = 1
        res, _, _ = coverage(Cca, P, beyond=beyond); R[mrio]["sens_california_base_ACF_in_force"] = {l: res[l]["pct_assessed"] for l in LAYERS}
        # one-at-a-time sensitivities on the ICIO/EXIOBASE central codes
        for lab, kw in [("fleet_share_0.3", {"fleet": 0.3}), ("fleet_share_0.7", {"fleet": 0.7}),
                        ("sng_fallback_0.3", {"sng_fallback": 0.3}), ("sng_fallback_0.7", {"sng_fallback": 0.7}),
                        ("public_investment_incl_PPP", {"col": "proc_hi_Mt"})]:
            res, _, _ = coverage(C, P, beyond=beyond, **kw)
            R[mrio]["sens_" + lab] = {l: res[l]["pct_assessed"] for l in LAYERS}
    json.dump(R, open(RES/"r45_statute_coverage.json", "w"), indent=1)
    for mrio in ["icio", "exiobase"]:
        print(mrio, {n: {l: (R[mrio][n][l]["pct_assessed"], R[mrio][n][l]["pct_assessed_incl_china"]) for l in LAYERS} for n in ["central", "coder_lower", "coder_upper"]})
