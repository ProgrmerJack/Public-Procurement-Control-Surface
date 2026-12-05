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
China (Amendment 1): the 9 China instruments (frame_china.csv, two coders, adjudicated) go through the same cell rule as every
other jurisdiction. One stated adjustment: an instrument that applies only in named pilot cities (PILOT_FRACTION; china#4)
covers the pilot cities' share of sub-national spending (r44g coverage_fraction), not all of it. In a cell, product groups covered
by a non-pilot tool count fully; groups covered only by pilot tools count at the fraction (weights come from the union of groups).
Every layer is reported three ways: incl_china / excl_china / china_alone (Gt, % of world, % of the matching denominator;
for china_alone the denominator is China's own procurement emissions). Legacy keys (Gt, pct_assessed, ... = excl. China;
incl_china_Gt, ...) are kept.
Alternative runs: unverified_as_tracker (tools with no statute text take the law-firm majority codes of the R44 survey);
tracker_layers (law-firm majority codes for all tools on the same denominator and cell rule; China = statute codes).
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
      "china": "CN", "chile": "CHL", "colombia": "COL", "costa-rica": "CRI", "egypt": "EGY", "saudi-arabia": "SAU", "united-arab-emirates": "ARE",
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

GROUPS_OK = {"vehicles", "energy", "buildings_ops", "construction", "equipment", "food", "other", "all"}
ALLG = GROUPS_OK - {"all"}
TIERS_OK = {"central", "subnational", "both", "sectoral"}
def parse_groups(x, where=""):
    """scope string -> set of group names. Blank/NaN -> empty set. An unknown group name raises (never silently ignored)."""
    if isinstance(x, (set, frozenset, list, tuple)): raw = list(x)
    else: raw = str(x).split(";")
    g = {t.strip().lower() for t in raw if t.strip() and t.strip().lower() != "nan"}
    bad = g - GROUPS_OK
    if bad: raise ValueError(f"unknown product group(s) {sorted(bad)} in scope {x!r} {where}; allowed: {sorted(GROUPS_OK)}")
    return g

def regions_of(jur): return EU if jur == "european-union" else ([JR[jur]] if jur in JR else (["US"] if jur == "california" else []))
def tiers_of(t):
    t = str(t).strip().lower()
    if t not in TIERS_OK: raise ValueError(f"unknown tiers value {t!r}; allowed {sorted(TIERS_OK)} (or blank = both)")
    return {"central": ["central"], "subnational": ["sub"], "both": ["central", "sub"]}.get(t, [])   # 'sectoral' covers no general tier

def group_weights(groups, fleet=0.5):
    w = dict.fromkeys(GR, 0.0); g = parse_groups(groups)
    if "all" in g: return dict.fromkeys(GR, 1.0)
    if "vehicles" in g: w["vehicles_fuel"] = 1.0; w["public_direct"] += fleet
    if "energy" in g: w["elec_heat"] = 1.0
    if "buildings_ops" in g: w["elec_heat"] = 1.0; w["public_direct"] += 1 - fleet
    for k in ["construction", "equipment", "food", "other"]:
        if k in g: w[k] = 1.0
    w["public_direct"] = min(1.0, w["public_direct"]); return w

LAYERS = ["paper", "binding", "env", "numeric", "numeric_binds_beyond_practice", "numeric_binds_or_partly"]
LAYERS4 = LAYERS[:4]
CODE_COLS = ["tool_id", "jurisdiction", "in_force_ref", "binding_on_buyers", "env_requirement", "numeric", "scope_env", "scope_numeric", "tiers"]

# Pilot instruments: apply only in named pilot cities, so they cover the pilot cities' share of sub-national spending.
# Fraction = share of China's sub-national public construction purchases that are green-building-materials purchases
# (r44g coverage_fraction; central is used in every run, lower/upper are the stated 'China GBM fraction' sensitivity).
_GBM = json.load(open(RES/"r44g_china_gbm_fraction.json"))["coverage_fraction"]
PILOT_FRACTION = {"china#4": _GBM["central"]}
PILOT_FRACTION_SENS = {k: {"china#4": _GBM[k]} for k in ("lower", "upper")}

_EC = {}
def _emis(P, col, sng_fallback):
    k = (id(P), col, sng_fallback)
    if k not in _EC:
        E, SHR, fb = {}, {}, []
        for r in P.index:
            E[r], SHR[r], f = emissions(P, r, col, sng_fallback)
            if f: fb.append(r)
        _EC[k] = (P, E, SHR, fb)   # P kept alive so id(P) cannot be reused
    return _EC[k][1:]

def cell_weights(ent, fleet):
    """ent = {'full': groups covered by non-pilot tools, 'pilot': {fraction: groups covered by pilot tools}}.
    Weights come from the UNION of groups (never max of weights). Groups covered only by pilot tools count at the fraction."""
    w_full = group_weights(ent["full"], fleet)
    if not ent["pilot"]: return w_full
    if len(ent["pilot"]) > 1: raise ValueError(f"cell mixes pilot fractions {sorted(ent['pilot'])}: not defined")
    (f, pg), = ent["pilot"].items()
    w_all = group_weights(ent["full"] | pg, fleet)
    return {k: w_full[k] + f*(w_all[k] - w_full[k]) for k in GR}

def coverage(codes, P, col="proc_lo_Mt", fleet=0.5, sng_fallback=0.5, beyond=None, pilot=None):
    """codes: one row per tool with jurisdiction, in_force_ref, binding_on_buyers, env_requirement, numeric, scope_env,
    scope_numeric, tiers. beyond: DataFrame (tool_id, groups, verdict) of 'above pre-rule practice' verdicts (rows only for
    tool x group pairs with a sourced verdict; a tool x group with no row is 'unknown' and is not counted).
    pilot: {tool_id: fraction} for pilot-city instruments (default PILOT_FRACTION).
    Every layer is returned excluding China (legacy keys), including China, and for China alone."""
    pilot = PILOT_FRACTION if pilot is None else pilot
    for k, v in pilot.items():
        if not (0.0 <= float(v) <= 1.0): raise ValueError(f"pilot fraction for {k} must lie in [0, 1], got {v}")
    cells, unmapped = {}, set()   # (region, tier, layer) -> {'full': set, 'pilot': {fraction: set}}
    for _, t in codes.iterrows():
        if t.in_force_ref != 1: continue
        ts = str(t.tiers).strip().lower()
        tiers = ["central", "sub"] if ts in ("", "nan") else tiers_of(ts)
        spec = [("paper", "all")]
        if t.binding_on_buyers == 1:
            spec.append(("binding", "all"))
            if t.env_requirement == 1: spec.append(("env", t.scope_env))
            if t.env_requirement == 1 and t.numeric == 1:
                spec.append(("numeric", t.scope_numeric))
                if beyond is not None:
                    # only groups that are both in the numeric scope and carry a sourced baseline verdict
                    num_g = parse_groups(t.scope_numeric, f"({t.tool_id} scope_numeric)"); num_g = ALLG if "all" in num_g else num_g
                    for lay, verd in [("numeric_binds_beyond_practice", ("binds",)), ("numeric_binds_or_partly", ("binds", "partly"))]:
                        bg = set().union(*[parse_groups(r.groups, f"({r.tool_id} baseline groups)") for r in beyond.itertuples() if r.tool_id == t.tool_id and r.verdict in verd] or [set()])
                        g_ = sorted((ALLG if "all" in bg else bg) & num_g)
                        if g_: spec.append((lay, ";".join(g_)))
        regs = regions_of(t.jurisdiction)
        if not regs: unmapped.add(t.jurisdiction)
        pf = pilot.get(t.tool_id)
        for r in regs:
            for tier in tiers:
                tk = "sub_CA" if (t.jurisdiction == "california" and tier == "sub") else tier
                if t.jurisdiction == "california" and tier == "central": continue
                for layer, grp in spec:   # union of covered groups per cell; weights computed once from the union
                    ent = cells.setdefault((r, tk, layer), {"full": set(), "pilot": {}})
                    gs = parse_groups(grp, f"({t.tool_id} {layer})"); gs = ALLG if "all" in gs else gs   # expand 'all' before any set operation
                    if pf is None: ent["full"] |= gs
                    else: ent["pilot"].setdefault(float(pf), set()).update(gs)
    cells = {k: cell_weights(v, fleet) for k, v in cells.items()}
    ASSESSED = sorted(r for r in (set(EU) | set(JR.values())) if r in P.index and r not in UNASSESSED)
    CN = ["CN"] if "CN" in P.index else []
    E, SHR, fb = _emis(P, col, sng_fallback)
    world = sum(E[r]["central"] + E[r]["sub"] for r in P.index); assessed = sum(E[r]["central"] + E[r]["sub"] for r in ASSESSED)
    cn_tot = sum(E[r]["central"] + E[r]["sub"] for r in CN); ass_cn = assessed + cn_tot
    def covered(regs, layer):
        c = 0.0; by_group = dict.fromkeys(GR, 0.0)
        for r in regs:
            for tier in ["central", "sub"]:
                key, f = (r, tier, layer), 1.0
                if r == "US" and tier == "sub" and key not in cells and (r, "sub_CA", layer) in cells: key, f = (r, "sub_CA", layer), CA_SHARE
                if key not in cells: continue
                for k in GR:
                    v = f*E[r][tier]*cells[key][k]*SHR[r][k]; c += v; by_group[k] += v
        return c, by_group
    def block(c, bg, den): return {"Gt": round(c/1e3, 3), "pct_world": round(100*c/world, 1), "pct_assessed": round(100*c/den, 1) if den else None,
                                   "by_group_Gt": {k: round(v/1e3, 3) for k, v in bg.items()}}
    out = {}
    for layer in LAYERS:
        c, bg = covered(ASSESSED, layer); cc, cbg = covered(CN, layer)
        ex, inc, ch = block(c, bg, assessed), block(c + cc, {k: bg[k] + cbg[k] for k in GR}, ass_cn), block(cc, cbg, cn_tot)
        out[layer] = {"Gt": ex["Gt"], "pct_assessed": ex["pct_assessed"], "pct_world": ex["pct_world"], "by_group_Gt": ex["by_group_Gt"],
                      "incl_china_Gt": inc["Gt"], "pct_assessed_incl_china": inc["pct_assessed"], "pct_world_incl_china": inc["pct_world"], "china_alone_Gt": ch["Gt"],
                      "excl_china": ex, "incl_china": inc, "china_alone": ch}
    out["denominators_Gt"] = {"world": round(world/1e3, 2), "assessed": round(assessed/1e3, 2), "assessed_incl_china": round(ass_cn/1e3, 2), "china": round(cn_tot/1e3, 3)}
    out["denominators_pct_world"] = {"assessed": round(100*assessed/world, 1), "assessed_incl_china": round(100*ass_cn/world, 1)}
    out["china_Gt"] = round(cn_tot/1e3, 3); out["assessed_plus_china_pct_world"] = round(100*ass_cn/world, 1)
    out["sng_fallback_regions"] = sorted(set(fb) & set(ASSESSED)); out["china_sng_fallback"] = "CN" in fb
    out["in_force_tool_jurisdictions_without_region"] = sorted(unmapped)
    return out, E, SHR

def summ(res, layers=LAYERS):
    """compact view of a coverage() result: per layer excl / incl / China-alone blocks"""
    return {l: {k: {x: res[l][k][x] for x in ("Gt", "pct_world", "pct_assessed")} for k in ("excl_china", "incl_china", "china_alone")} for l in layers}

def coder_bound(C, which):
    """pre-specified coder interval: lower = both coders 1 (scope: intersection); upper = either coder 1 (scope: union)"""
    d = C.copy()
    for c in ["in_force_ref", "binding_on_buyers", "env_requirement", "numeric"]:
        a, b = d[c + "_A"].fillna(0), d[c + "_B"].fillna(0)
        d[c] = (a*b) if which == "lower" else np.maximum(a, b)
    for c in ["scope_env", "scope_numeric"]:
        def comb(x, y):
            def gs(v): g = parse_groups(v, f"({c})"); return set(ALLG) if "all" in g else g
            sx, sy = gs(x), gs(y)
            s_ = (sx & sy) if which == "lower" else (sx | sy); return "all" if s_ == ALLG else ";".join(sorted(s_))
        d[c] = [comb(x, y) for x, y in zip(d[c + "_A"], d[c + "_B"])]
    return d

# ---------- law-firm tracker codes (Oxford CPM surveys), same footing as the statute codes ----------
R44_SCOPE = {"V": "vehicles", "C": "construction", "E": "energy", "B": "buildings_ops;equipment", "CV": "vehicles;construction"}
BR_VALUATION = {"central": "equipment;food", "none": "", "all": "all"}   # R44 A2: 'BR' (broad) scope valued equipment+food (central), nothing (lower), all (upper)
def survey_tool_table():
    """Tool-level law-firm majority (share of firms marking >= 0.5; same aggregation as r45e) plus tier sets (r44d central tier rule:
    national -> central; regional/local -> sub; 'unspecified' covers both; tier must be marked mandatory (voluntary also counts for paper))."""
    S = pd.read_parquet(f"{ZD}/oxcpm/cpm_procurement_surveys.parquet"); S = S[S.tool_id.notna()]
    T = S.groupby("tool_id").agg(t_mand=("applies_mandatory", "mean"), t_env=("env_required", "mean"), t_num=("numeric", "mean"), t_inforce=("status_in_force", "mean"))
    def tiers(g, want):
        out = set()
        for t, tier in {"national": "central", "regional": "sub", "local": "sub"}.items():
            if g[f"tier_{t}"].isin(want).mean() >= 0.5: out.add(tier)
        if g["tier_unspecified"].isin(want).mean() >= 0.5: out |= {"central", "sub"}
        return {frozenset(["central", "sub"]): "both", frozenset(["central"]): "central", frozenset(["sub"]): "subnational"}.get(frozenset(out))
    G = S.groupby("tool_id")
    T["tiers_paper"] = [tiers(G.get_group(i), ["mandatory", "voluntary"]) for i in T.index]
    T["tiers_mand"] = [tiers(G.get_group(i), ["mandatory"]) for i in T.index]
    return T

def r44_scopes():
    SC = pd.read_csv(RES/"r44_tool_scope_codes.csv"); SC = SC[SC.tool_id.notna()].set_index("tool_id").scope
    bad = sorted(set(SC.dropna()) - set(R44_SCOPE) - {"BR"})
    if bad: raise ValueError(f"unknown R44 scope code(s) {bad}")
    return SC

def tracker_rows(C, T, SC, mode="nested", br="central", only=None, log=None, missing_scope="none"):
    """Code rows (same schema as the statute codes) built from the tracker's tool-level majority codes. Never invents a code:
    binding = applies_mandatory majority; env = env_required majority; numeric = numeric majority; in force = status_in_force majority;
    scope from r44_tool_scope_codes.csv (no scope code -> env/numeric not covered for that tool; logged); tiers from survey tier marks.
    mode 'nested': env needs binding, numeric needs env (funnel footing). 'binding'/'env'/'numeric': that layer's own majority only
    (binding=1 / env=1 assumed for the layers above it, so only the named layer is read). China tools keep their statute codes (flagged).
    missing_scope: 'none' (default; a tool with no R44 scope code has no scope, so env/numeric are not covered for it) or 'BR' (the r44d
    convention, scope 'BR' for tools without a scope code; reported as a sensitivity only).
    only: restrict to these tool_ids (the tools replaced); others are not returned."""
    log = {} if log is None else log; log.setdefault("no_scope_code", []); log.setdefault("not_in_force", []); log.setdefault("empty_tier_set", []); log.setdefault("tools", {})
    rows = []
    for t in C.itertuples():
        if only is not None and t.tool_id not in only: continue
        if t.jurisdiction == "china":
            rows.append({c: getattr(t, c) for c in CODE_COLS}); continue
        if t.tool_id not in T.index: raise KeyError(f"{t.tool_id} has no survey row (tracker codes would have to be invented)")
        m = T.loc[t.tool_id]
        if m.t_inforce < 0.5: log["not_in_force"].append(t.tool_id); continue
        mand, env, nm = int(m.t_mand >= 0.5), int(m.t_env >= 0.5), int(m.t_num >= 0.5)
        if mode == "nested": b, e, n = mand, env*mand, nm*env*mand
        elif mode == "binding": b, e, n = mand, 0, 0
        elif mode == "env": b, e, n = 1, env, 0
        elif mode == "numeric": b, e, n = 1, 1, nm
        else: raise ValueError(mode)
        sc = SC.get(t.tool_id, np.nan)
        if missing_scope == "BR" and (isinstance(sc, float) and np.isnan(sc)): sc = "BR"
        elif missing_scope not in ("none", "BR"): raise ValueError(missing_scope)
        scope = "" if (isinstance(sc, float) and np.isnan(sc)) else (BR_VALUATION[br] if sc == "BR" else R44_SCOPE[sc])
        if (e == 1 or n == 1) and not scope and not (isinstance(sc, str) and sc == "BR" and br == "none"): log["no_scope_code"].append(t.tool_id)
        log["tools"][t.tool_id] = {"in_force": 1, "applies_mandatory": mand, "env_required": env, "numeric": nm, "r44_scope_code": None if isinstance(sc, float) else sc,
                                   "scope_groups": scope}
        base = {"tool_id": t.tool_id, "jurisdiction": t.jurisdiction, "in_force_ref": 1}
        tp = m.tiers_paper if pd.notna(m.tiers_paper) else None; tm = m.tiers_mand if pd.notna(m.tiers_mand) else None   # None = no tier marked
        log["tools"][t.tool_id].update({"tiers_paper": tp, "tiers_mandatory": tm})
        if tp: rows.append({**base, "binding_on_buyers": 0, "env_requirement": 0, "numeric": 0, "scope_env": "", "scope_numeric": "", "tiers": tp})
        if tm: rows.append({**base, "binding_on_buyers": b, "env_requirement": e, "numeric": n, "scope_env": scope if e else "", "scope_numeric": scope if n else "", "tiers": tm})
        else: log["empty_tier_set"].append(t.tool_id)
    return pd.DataFrame(rows, columns=CODE_COLS)

def tracker_layer_runs(C, T, SC, P, br="central", missing_scope="none", **kw):
    """Gt per layer from tracker majority codes for ALL tools (China: statute codes, flagged). Nested = funnel footing;
    unnested = each layer from its own majority only."""
    lg = {}; nested, _, _ = coverage(tracker_rows(C, T, SC, "nested", br, log=lg, missing_scope=missing_scope), P, **kw)
    un = {}
    for mode, layer in [("binding", "binding"), ("env", "env"), ("numeric", "numeric")]:
        r, _, _ = coverage(tracker_rows(C, T, SC, mode, br, missing_scope=missing_scope), P, **kw); un[layer] = r[layer]
    un["paper"] = nested["paper"]
    return nested, un, lg

if __name__ == "__main__":
    C = pd.read_csv(RES/"r45_statute_codes_adjudicated.csv")
    BL = RES/"r45_binds_beyond_practice.csv"
    beyond = pd.read_csv(BL) if BL.exists() else None
    T, SC = survey_tool_table(), r44_scopes()
    no_text = sorted(C.tool_id[C.text_found != 1])
    R = {"protocol": "R45_STATUTE_CODING_PROTOCOL.md", "n_tools": int(len(C)), "n_tools_original_frame": int((C.batch != "CN").sum()), "n_tools_china": int((C.batch == "CN").sum()),
         "reference_date": "2025-12-31", "pilot_fraction": PILOT_FRACTION, "pilot_fraction_sensitivity": PILOT_FRACTION_SENS, "tools_no_text_found": no_text}
    for mrio in ["icio", "exiobase"]:
        P = load_P(mrio); R[mrio] = {}
        for name, codes in [("central", C), ("coder_lower", coder_bound(C, "lower")), ("coder_upper", coder_bound(C, "upper"))]:
            res, E, SHR = coverage(codes, P, beyond=beyond); R[mrio][name] = res
        # reported coder interval: the pre-specified bounds, widened to include the adjudicated central value where an
        # adjudication departs from both coders (france#1: both coders' scope, not credited)
        IVK = ["Gt", "incl_china_Gt", "china_alone_Gt", "pct_assessed", "pct_assessed_incl_china", "pct_world_incl_china"]
        R[mrio]["interval"] = {l: {k: [min(R[mrio]["coder_lower"][l][k], R[mrio]["central"][l][k]), max(R[mrio]["coder_upper"][l][k], R[mrio]["central"][l][k])]
                                   for k in IVK} for l in LAYERS}
        # sensitivity: California's pre-amendment Advanced Clean Fleets rule (13 CCR 2013(d), 50% ZEV purchases from 2024)
        # was in force on 2025-12-31 even though the coded tool (the 2025 amendments) was not
        Cca = C.copy(); Cca.loc[Cca.tool_id == "california#1", "in_force_ref"] = 1
        sens = {"california_base_ACF_in_force": coverage(Cca, P, beyond=beyond)[0]}
        # one-at-a-time sensitivities on the ICIO/EXIOBASE central codes
        for lab, kw in [("fleet_share_0.3", {"fleet": 0.3}), ("fleet_share_0.7", {"fleet": 0.7}),
                        ("sng_fallback_0.3", {"sng_fallback": 0.3}), ("sng_fallback_0.7", {"sng_fallback": 0.7}),
                        ("public_investment_incl_PPP", {"col": "proc_hi_Mt"}),
                        ("china_gbm_fraction_lower", {"pilot": PILOT_FRACTION_SENS["lower"]}), ("china_gbm_fraction_upper", {"pilot": PILOT_FRACTION_SENS["upper"]})]:
            sens[lab] = coverage(C, P, beyond=beyond, **kw)[0]
        R[mrio]["sens"] = {k: summ(v) for k, v in sens.items()}
        for k, v in sens.items():   # legacy flat rows: % of assessed (excluding China), as before
            R[mrio]["sens_" + k] = {l: v[l]["pct_assessed"] for l in LAYERS}
        # --- the tools with no statute text found: bounded, not imputed. Reported case = all coded 0 (central). Alternative: law-firm majority codes
        unv = {}
        for br in ["central", "none", "all"]:
            codes = pd.concat([C[C.text_found == 1][CODE_COLS], tracker_rows(C, T, SC, "nested", br, only=set(no_text), log=(lg := {}))], ignore_index=True)
            res, _, _ = coverage(codes, P, beyond=beyond); unv[br] = (res, lg)
        R[mrio]["unverified_as_tracker"] = {**unv["central"][0], "tools": unv["central"][1]["tools"], "tools_no_scope_code_env_or_numeric_not_covered": sorted(set(unv["central"][1]["no_scope_code"])),
            "tools_not_in_force_per_survey": unv["central"][1]["not_in_force"], "tools_empty_tier_set": unv["central"][1]["empty_tier_set"],
            "scope_valuation": "R44 scope codes mapped to R45 groups (V vehicles; C construction; E energy; B buildings_ops+equipment; CV vehicles+construction); 'BR' (broad) valued equipment+food as in R44 A2 central",
            "sens_BR_scope_none": summ(unv["none"][0]), "sens_BR_scope_all": summ(unv["all"][0]), "reported_case_all_coded_0": summ(R[mrio]["central"])}
        # --- tracker comparison on the same footing (ghost bars)
        nested, un, lg = tracker_layer_runs(C, T, SC, P)
        nested_all, un_all, _ = tracker_layer_runs(C, T, SC, P, br="all"); nested_none, un_none, _ = tracker_layer_runs(C, T, SC, P, br="none")
        nested_mBR, un_mBR, _ = tracker_layer_runs(C, T, SC, P, missing_scope="BR")
        R[mrio]["tracker_layers"] = {**summ(nested, LAYERS4), "china_source": "statute codes (adjudicated; trackers do not cover China)", "footing": "nested (env needs binding, numeric needs env), tracker in-force/tier marks, same ICIO denominator and cell rule",
            "unnested_each_layer_own_majority": summ(un, LAYERS4), "sens_BR_scope_none": summ(nested_none, LAYERS4), "sens_BR_scope_all": summ(nested_all, LAYERS4),
            "sens_missing_scope_code_as_BR_(r44d_convention)": {"nested": summ(nested_mBR, LAYERS4), "unnested_each_layer_own_majority": summ(un_mBR, LAYERS4)},
            "tools_no_scope_code_env_or_numeric_not_covered": sorted(set(lg["no_scope_code"])), "tools_not_in_force_per_survey": lg["not_in_force"], "tools_empty_tier_set": lg["empty_tier_set"],
            "scope_valuation": R[mrio]["unverified_as_tracker"]["scope_valuation"]}
    json.dump(R, open(RES/"r45_statute_coverage.json", "w"), indent=1)
    for mrio in ["icio", "exiobase"]:
        for n in ["central", "coder_lower", "coder_upper"]:
            print(mrio, n, {l: (R[mrio][n][l]["Gt"], R[mrio][n][l]["incl_china_Gt"], R[mrio][n][l]["china_alone_Gt"]) for l in LAYERS})
