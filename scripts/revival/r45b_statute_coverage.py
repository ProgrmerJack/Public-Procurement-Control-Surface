"""R45b: carbon-weighted coverage of public-procurement emissions by climate-procurement rules, coded from each rule's
own legal text (protocol: results/revival/R45_STATUTE_CODING_PROTOCOL.md; codes: r45_statute_codes_adjudicated.csv).
Replaces the R44 survey-checkbox layers and the analyst-valued 'broad' product scope.

Cell = (region, tier, product group). Covered at a layer if >= 1 tool is in force on 2025-12-31, has the layer's code
= 1 and names the group (binding layer: all groups). Layers: paper (listed in tracker, in force) > binding on buyers >
environmental requirement > numeric requirement; the numeric layer is then split by the verdict on "numeric threshold above pre-rule practice"
(r45_binds_beyond_practice.csv) and by monitored compliance (r45_monitored_compliance.csv), see "Last layer as a range" below.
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
Last layer as a range (protocol Amendment 1). Every piece of emissions covered at the numeric layer, (region, tier, MRIO sub-piece), gets one verdict
class from the numeric tools covering it: each tool's verdict rows are intersected with its numeric scope and tier (a row with a tier value applies to that
tier only; a tool x group with no row is "unknown"); across tools precedence binds > partly > unknown > slack. Sub-pieces: vehicles_fuel, elec_heat,
construction, equipment, food, other, and public-sector direct emissions split into a fleet part (vehicles) and a building part (buildings_ops), so the
fleet/building split stays consistent; the weight of a sub-piece is 1 (a tool without the pilot restriction covers it) or the pilot fraction (only pilot
tools cover it; where both kinds cover it, the pilot fraction takes the best class over all tools and the rest the best class over non-pilot tools). Classes are
a partition of the numeric layer (residual is printed/stored); nested values: binds; binds+partly; binds+partly+unknown (slack excluded). Reported for the three
verdict columns (verdict = central, verdict_thr05, verdict_thr09). Legacy layer keys numeric_binds_beyond_practice (= binds) and numeric_binds_or_partly
(= binds+partly) are kept; numeric_binds_partly_unknown is added.
Monitored compliance (protocol Amendment 1): for the pieces in class binds, and separately in class partly, the status comes from the compliance rows of the
tools that give the piece its verdict (a region- and/or tier-specific row overrides a blank row; precedence met > part-met > not moved > reported, not comparable > unmonitored > too recent
(protocol 'Correction to the monitored-compliance statuses', 2026-12-05; 'reported, not comparable' = official monitoring exists but does not report the
rule's own measure); no row = unmonitored; an unknown status word raises). Statuses are a partition of the class (residual stored).
Added 2026-12-05: coverage() also returns denominators_by_group_Gt (world / assessed / China / not assessed Gt per MRIO group) and, per layer, by_group_Gt_precise (5 dp);
the ICIO central run gets by_product_group (per MRIO group: totals and Gt covered at every layer, excl. / incl. China) and layer_percentages (every layer as % of the
excl.-China assessed denominator and of the world).
Outputs: results/revival/r45_statute_coverage.json, r45_cell_emissions_icio.csv (region, tier, mrio_group, Gt, region_class), r45_tool_regions.csv"""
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

LAYERS = ["paper", "binding", "env", "numeric", "numeric_binds_beyond_practice", "numeric_binds_or_partly", "numeric_binds_partly_unknown"]
LAYERS4 = LAYERS[:4]
VERDICT_LAYERS = {"numeric_binds_beyond_practice": ("binds",), "numeric_binds_or_partly": ("binds", "partly"), "numeric_binds_partly_unknown": ("binds", "partly", "unknown")}
CODE_COLS = ["tool_id", "jurisdiction", "in_force_ref", "binding_on_buyers", "env_requirement", "numeric", "scope_env", "scope_numeric", "tiers"]

# ---------- verdict classes and monitored compliance ----------
VERDICT_ORDER = ["binds", "partly", "unknown", "slack"]            # precedence, strongest first
VERDICT_WORDS = set(VERDICT_ORDER)
VCOLS = {"central": "verdict", "thr05": "verdict_thr05", "thr09": "verdict_thr09"}
STATUS_ORDER = ["met", "part-met", "not moved", "reported, not comparable", "unmonitored", "too recent"]   # precedence, strongest first
SUBP = ["vehicles_fuel", "elec_heat", "construction", "equipment", "food", "other", "pd_fleet", "pd_build"]
SUBMAP = {"vehicles": ["vehicles_fuel", "pd_fleet"], "energy": ["elec_heat"], "buildings_ops": ["elec_heat", "pd_build"], "construction": ["construction"],
          "equipment": ["equipment"], "food": ["food"], "other": ["other"]}
TIERCELL = {"central": {"central"}, "subnational": {"sub"}, "both": {"central", "sub"}}

def _blank(x): return x is None or (isinstance(x, float) and np.isnan(x)) or str(x).strip().lower() in ("", "nan")
def _tierset(x, where):
    x = "both" if _blank(x) else str(x).strip().lower()
    if x not in TIERCELL: raise ValueError(f"unknown tier {x!r} {where}; allowed {sorted(TIERCELL)} or blank")
    return frozenset(TIERCELL[x])
def _gexp(x, where):
    g = parse_groups(x, where)
    if not g: raise ValueError(f"empty product-group list {where}")
    return frozenset(ALLG) if "all" in g else frozenset(g)

def load_verdicts(src, codes=None):
    """Validate the verdict file (path or DataFrame) and return a clean DataFrame. Columns: tool_id, groups, tier (optional; blank = all tiers),
    verdict (binds | partly | slack | unknown), verdict_thr05, verdict_thr09 (optional). An unknown verdict word, tier or group, a blank verdict, or a
    tool_id not in the codes raises."""
    d = pd.read_csv(src) if isinstance(src, (str, Path)) else src.copy()
    for c in ("tool_id", "groups", "verdict"):
        if c not in d.columns: raise ValueError(f"verdict file lacks column {c!r}")
    if "tier" not in d.columns: d["tier"] = ""
    d = d[d.tool_id.notna()].reset_index(drop=True)
    cols = [c for c in VCOLS.values() if c in d.columns]
    for i, r in d.iterrows():
        w = f"(verdict row {i + 2}, {r.tool_id})"
        _gexp(r.groups, w); _tierset(r.tier, w)
        for c in cols:
            v = "" if _blank(r[c]) else str(r[c]).strip().lower()
            if v not in VERDICT_WORDS: raise ValueError(f"unknown verdict {r[c]!r} in column {c} {w}; allowed {sorted(VERDICT_WORDS)}")
            d.at[i, c] = v
    if codes is not None:
        bad = sorted(set(d.tool_id) - set(codes.tool_id))
        if bad: raise ValueError(f"verdict file: tool_id not in the statute codes: {bad}")
    return d

COMPLIANCE_COLS = {"tool_id", "groups", "region", "tier", "status"}
def tool_regions_map(codes):
    """tool_id -> set of region codes the tool applies to (EU tools: every member state; california -> US)"""
    return {t.tool_id: set(regions_of(t.jurisdiction)) for t in codes.itertuples()}

def load_compliance(src, codes):
    """Validate the monitored-compliance file and return a clean DataFrame. region blank = every region the tool applies to, otherwise a 2-letter
    country code that must be a region of that tool; tier blank = all; status in STATUS_ORDER. Anything else raises."""
    d = pd.read_csv(src) if isinstance(src, (str, Path)) else src.copy()
    miss = COMPLIANCE_COLS - set(d.columns)
    if miss: raise ValueError(f"compliance file lacks columns {sorted(miss)}")
    d = d[d.tool_id.notna()].reset_index(drop=True); TR = tool_regions_map(codes); known = set(EU) | set(ISO2)
    for i, r in d.iterrows():
        w = f"(compliance row {i + 2}, {r.tool_id})"
        if r.tool_id not in TR: raise ValueError(f"compliance file: tool_id {r.tool_id!r} not in the statute codes {w}")
        _gexp(r.groups, w); _tierset(r.tier, w)
        st = "" if _blank(r.status) else str(r.status).strip().lower()
        if st not in STATUS_ORDER: raise ValueError(f"unknown compliance status {r.status!r} {w}; allowed {STATUS_ORDER}")
        d.at[i, "status"] = st
        if not _blank(r.region):
            rg = str(r.region).strip().upper()
            if rg not in known: raise ValueError(f"unknown region code {r.region!r} {w}")
            if rg not in TR[r.tool_id]: raise ValueError(f"region {rg!r} is not a region of tool {r.tool_id} (regions: {sorted(TR[r.tool_id])}) {w}")
            d.at[i, "region"] = rg
        else: d.at[i, "region"] = ""
    return d

class _VerdictTable:
    def __init__(self, d):
        self.rows = {k: {} for k, c in VCOLS.items() if c in d.columns}
        for r in d.itertuples():
            for k, c in VCOLS.items():
                if c in d.columns:
                    self.rows[k].setdefault(r.tool_id, []).append((_gexp(r.groups, ""), _tierset(r.tier, ""), getattr(r, c)))
        self.keys = list(self.rows)
        self._c = {}
    def lookup(self, vkey, tool, g, tau):
        k = (vkey, tool, g, tau)
        if k not in self._c:
            vs = [v for gs, ts, v in self.rows[vkey].get(tool, []) if g in gs and tau in ts]
            self._c[k] = min(vs, key=VERDICT_ORDER.index) if vs else "unknown"       # no row = unknown
        return self._c[k]
class _ComplianceTable:
    def __init__(self, d):
        self.rows = {}
        for r in d.itertuples():
            self.rows.setdefault(r.tool_id, []).append((_gexp(r.groups, ""), r.region or None, None if _blank(r.tier) or str(r.tier).strip().lower() == "both" else _tierset(r.tier, ""), r.status))
        self._c = {}
    def lookup(self, tool, g, region, tau):
        k = (tool, g, region, tau)
        if k not in self._c:
            m = [(int(rg is not None) + int(ts is not None), st) for gs, rg, ts, st in self.rows.get(tool, []) if g in gs and (rg is None or rg == region) and (ts is None or tau in ts)]
            if not m: self._c[k] = "unmonitored"                                    # no row = unmonitored
            else:
                top = max(sp for sp, _ in m); sts = {st for sp, st in m if sp == top}
                if len(sts) > 1: raise ValueError(f"compliance rows of {tool} / {g} / {region} / {tau} conflict at the same specificity: {sorted(sts)}")
                self._c[k] = sts.pop()                                              # most specific row wins
        return self._c[k]
_VT, _CT = {}, {}
def _vt(d):
    if id(d) not in _VT: _VT[id(d)] = (d, _VerdictTable(d))
    return _VT[id(d)][1]
def _ct(d):
    if id(d) not in _CT: _CT[id(d)] = (d, _ComplianceTable(d))
    return _CT[id(d)][1]

def _pieces(entries, tau, vt, vkey):
    """entries: [(tool_id, frozenset(groups), pilot_fraction | None)] covering one (region, tier) cell at the numeric layer.
    Returns [(sub_piece, weight, class, [(tool, group) giving the class])]. Weight is 1 for a piece a non-pilot tool covers, the pilot fraction for a
    piece only pilot tools cover; where both cover it, the pilot fraction takes the best class over all tools and the remainder the best over non-pilot tools."""
    out = []
    for s in SUBP:
        con = [(t, g, pf) for t, gs, pf in entries for g in gs if s in SUBMAP[g]]
        if not con: continue
        full = [c for c in con if c[2] is None]; pil = [c for c in con if c[2] is not None]
        fr = {c[2] for c in pil}
        if len(fr) > 1: raise ValueError(f"cell mixes pilot fractions {sorted(fr)}: not defined")
        def best(cs):
            cl = {(t, g): vt.lookup(vkey, t, g, tau) for t, g, _ in cs}; b = min(cl.values(), key=VERDICT_ORDER.index)
            return b, sorted(k for k, v in cl.items() if v == b)
        if full and pil: f = next(iter(fr)); out += [(s, f, *best(full + pil)), (s, 1 - f, *best(full))]
        elif full: out.append((s, 1.0, *best(full)))
        else: out.append((s, next(iter(fr)), *best(pil)))
    return out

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

def classify(ntools, numkeys, E, SHR, ASSESSED, CN, fleet, beyond, compliance):
    """Split the numeric layer (Mt) into verdict classes, and the binds / partly classes into compliance statuses; per verdict column."""
    vt = _vt(beyond); ct = _ct(compliance) if compliance is not None else None
    z = lambda: {"assessed": 0.0, "china": 0.0}
    acc = {vk: {"cls": {c: z() for c in VERDICT_ORDER}, "grp": {c: {"assessed": dict.fromkeys(GR, 0.0), "china": dict.fromkeys(GR, 0.0)} for c in VERDICT_ORDER},
                "st": {c: {s_: z() for s_ in STATUS_ORDER} for c in ("binds", "partly")}} for vk in vt.keys}
    for rc, regs in (("assessed", ASSESSED), ("china", CN)):
        for r in regs:
            for tier in ("central", "sub"):
                key, f = (r, tier), 1.0
                if r == "US" and tier == "sub" and key not in numkeys and (r, "sub_CA") in numkeys: key, f = (r, "sub_CA"), CA_SHARE   # same rule as covered()
                if key not in numkeys or not ntools.get(key): continue
                for vk in vt.keys:
                    for sp, w, cls, giving in _pieces(ntools[key], tier, vt, vk):
                        k_ = "public_direct" if sp.startswith("pd_") else sp
                        v = f*E[r][tier]*SHR[r][k_]*w*(fleet if sp == "pd_fleet" else (1 - fleet) if sp == "pd_build" else 1.0)
                        a = acc[vk]; a["cls"][cls][rc] += v; a["grp"][cls][rc][k_] += v
                        if cls in ("binds", "partly") and ct is not None:
                            st = min((ct.lookup(t, g, r, tier) for t, g in giving), key=STATUS_ORDER.index)     # precedence met > part-met > ... > too recent
                            a["st"][cls][st][rc] += v
    nested = {}
    for layer, cl in VERDICT_LAYERS.items():
        a = acc["central"]
        nested[layer] = (sum(a["cls"][c]["assessed"] for c in cl), {k: sum(a["grp"][c]["assessed"][k] for c in cl) for k in GR},
                         sum(a["cls"][c]["china"] for c in cl), {k: sum(a["grp"][c]["china"][k] for c in cl) for k in GR})
    return {"by_vkey": acc, "nested_layer_mt": nested}

def format_classes(v, num_ex, num_cn, world, assessed, ass_cn, cn_tot, with_comp=False):
    """JSON view of classify() output for one verdict column (Gt; residuals are numeric layer minus the sum of the parts)."""
    blk = lambda c, den: {"Gt": round(c/1e3, 4), "pct_world": round(100*c/world, 2), "pct_assessed": round(100*c/den, 2) if den else None}
    b3 = lambda ex, cn: {"excl_china": blk(ex, assessed), "incl_china": blk(ex + cn, ass_cn), "china_alone": blk(cn, cn_tot)}
    resid = lambda tot_ex, tot_cn, ex, cn: {"excl_china": (tot_ex - ex)/1e3, "incl_china": (tot_ex + tot_cn - ex - cn)/1e3, "china_alone": (tot_cn - cn)/1e3}
    cl = {c: b3(v["cls"][c]["assessed"], v["cls"][c]["china"]) for c in VERDICT_ORDER}
    sx, sc = sum(v["cls"][c]["assessed"] for c in VERDICT_ORDER), sum(v["cls"][c]["china"] for c in VERDICT_ORDER)
    out = {"numeric_layer": b3(num_ex, num_cn), "classes": cl, "classes_sum_residual_Gt": resid(num_ex, num_cn, sx, sc),
           "classes_by_group_Gt": {c: {rc: {k: round(x/1e3, 4) for k, x in v["grp"][c][rc].items()} for rc in ("assessed", "china")} for c in VERDICT_ORDER}, "nested": {}}
    for name, cs in [("binds", ("binds",)), ("binds_partly", ("binds", "partly")), ("binds_partly_unknown", ("binds", "partly", "unknown"))]:
        out["nested"][name] = b3(sum(v["cls"][c]["assessed"] for c in cs), sum(v["cls"][c]["china"] for c in cs))
    if with_comp:
        comp = {}
        for c in ("binds", "partly"):
            tot_ex, tot_cn = v["cls"][c]["assessed"], v["cls"][c]["china"]
            ex_, cn_ = sum(v["st"][c][s_]["assessed"] for s_ in STATUS_ORDER), sum(v["st"][c][s_]["china"] for s_ in STATUS_ORDER)
            comp[c] = {"class_total": b3(tot_ex, tot_cn), "statuses": {s_: b3(v["st"][c][s_]["assessed"], v["st"][c][s_]["china"]) for s_ in STATUS_ORDER},
                       "statuses_sum_residual_Gt": resid(tot_ex, tot_cn, ex_, cn_)}
        out["compliance"] = comp
    return out

def coverage(codes, P, col="proc_lo_Mt", fleet=0.5, sng_fallback=0.5, beyond=None, pilot=None, compliance=None):
    """codes: one row per tool with jurisdiction, in_force_ref, binding_on_buyers, env_requirement, numeric, scope_env,
    scope_numeric, tiers. beyond: verdict DataFrame from load_verdicts (tool_id, groups, tier, verdict[, verdict_thr05, verdict_thr09]); a tool x group
    with no row is 'unknown'. compliance: DataFrame from load_compliance (monitored-compliance rows) or None.
    With beyond given, the result also carries 'verdict_classes' (per verdict column: classes, nested values, compliance statuses) and the layers
    numeric_binds_beyond_practice / numeric_binds_or_partly / numeric_binds_partly_unknown are the nested values of the central verdict column.
    pilot: {tool_id: fraction} for pilot-city instruments (default PILOT_FRACTION).
    Every layer is returned excluding China (legacy keys), including China, and for China alone."""
    pilot = PILOT_FRACTION if pilot is None else pilot
    for k, v in pilot.items():
        if not (0.0 <= float(v) <= 1.0): raise ValueError(f"pilot fraction for {k} must lie in [0, 1], got {v}")
    cells, unmapped = {}, set()   # (region, tier, layer) -> {'full': set, 'pilot': {fraction: set}}
    ntools = {}                   # (region, tier) -> [(tool_id, groups, pilot fraction | None)] of the tools covering the numeric layer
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
                    if layer == "numeric" and gs: ntools.setdefault((r, tk), []).append((t.tool_id, frozenset(gs), None if pf is None else float(pf)))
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
    numkeys = {(r_, t_) for (r_, t_, l_) in cells if l_ == "numeric"}
    VC = classify(ntools, numkeys, E, SHR, ASSESSED, CN, fleet, beyond, compliance) if beyond is not None else None
    for layer in LAYERS:
        if VC is not None and layer in VERDICT_LAYERS: c, bg, cc, cbg = VC["nested_layer_mt"][layer]
        else: c, bg = covered(ASSESSED, layer); cc, cbg = covered(CN, layer)
        ex, inc, ch = block(c, bg, assessed), block(c + cc, {k: bg[k] + cbg[k] for k in GR}, ass_cn), block(cc, cbg, cn_tot)
        prec = lambda d: {k: round(v/1e3, 5) for k, v in d.items()}
        out[layer] = {"by_group_Gt_precise": {"excl_china": prec(bg), "incl_china": prec({k: bg[k] + cbg[k] for k in GR}), "china_alone": prec(cbg)}, "Gt": ex["Gt"], "pct_assessed": ex["pct_assessed"], "pct_world": ex["pct_world"], "by_group_Gt": ex["by_group_Gt"],
                      "incl_china_Gt": inc["Gt"], "pct_assessed_incl_china": inc["pct_assessed"], "pct_world_incl_china": inc["pct_world"], "china_alone_Gt": ch["Gt"],
                      "excl_china": ex, "incl_china": inc, "china_alone": ch}
    if VC is not None:
        num_ex, _ = covered(ASSESSED, "numeric"); num_cn, _ = covered(CN, "numeric")
        out["verdict_classes"] = {vk: format_classes(v, num_ex, num_cn, world, assessed, ass_cn, cn_tot, compliance is not None) for vk, v in VC["by_vkey"].items()}
    grp_tot = lambda regs: {k: sum((E[r]["central"] + E[r]["sub"])*SHR[r][k] for r in regs) for k in GR}
    gw, ga, gc = grp_tot(P.index), grp_tot(ASSESSED), grp_tot(CN)
    out["denominators_by_group_Gt"] = {k: {"world": round(gw[k]/1e3, 5), "assessed_excl_china": round(ga[k]/1e3, 5), "china": round(gc[k]/1e3, 5),
                                            "not_assessed": round((gw[k] - ga[k] - gc[k])/1e3, 5)} for k in GR}
    out["denominators_Gt"] = {"world": round(world/1e3, 2), "assessed": round(assessed/1e3, 2), "assessed_incl_china": round(ass_cn/1e3, 2), "china": round(cn_tot/1e3, 3)}
    out["denominators_pct_world"] = {"assessed": round(100*assessed/world, 1), "assessed_incl_china": round(100*ass_cn/world, 1)}
    out["china_Gt"] = round(cn_tot/1e3, 3); out["assessed_plus_china_pct_world"] = round(100*ass_cn/world, 1)
    out["sng_fallback_regions"] = sorted(set(fb) & set(ASSESSED)); out["china_sng_fallback"] = "CN" in fb
    out["in_force_tool_jurisdictions_without_region"] = sorted(unmapped)
    return out, E, SHR

def summ(res, layers=LAYERS):
    """compact view of a coverage() result: per layer excl / incl / China-alone blocks"""
    return {l: {k: {x: res[l][k][x] for x in ("Gt", "pct_world", "pct_assessed")} for k in ("excl_china", "incl_china", "china_alone")} for l in layers}

PRODUCT_GROUP_LAYERS = ["paper", "binding", "env", "numeric", "numeric_binds_beyond_practice", "numeric_binds_or_partly", "numeric_binds_partly_unknown"]
def by_product_group(res):
    """Per MRIO product group (GR; vehicles_fuel = fuel for vehicles, elec_heat = energy / building operations electricity and heat,
    public_direct = public-sector direct emissions, split fleet/building only inside the group weights): total public-procurement emissions (world; assessed
    excl. China; China; not assessed) and the Gt covered at each layer, excl. China / incl. China / China alone. Layer keys: paper, binding (= 'binds public buyers'),
    env, numeric; numeric_binds_beyond_practice (verdict binds), numeric_binds_or_partly, numeric_binds_partly_unknown."""
    dg = res["denominators_by_group_Gt"]
    return {"unit": "Gt CO2e per year (OECD ICIO 2022, central codes, central settings)",
            "groups": {k: {"total": dg[k], "covered_Gt": {l: {rc: res[l]["by_group_Gt_precise"][rc][k] for rc in ("excl_china", "incl_china", "china_alone")} for l in PRODUCT_GROUP_LAYERS},
                           "covered_pct_of_group_world": {l: {rc: round(100*res[l]["by_group_Gt_precise"][rc][k]/dg[k]["world"], 2) if dg[k]["world"] else None for rc in ("excl_china", "incl_china", "china_alone")} for l in PRODUCT_GROUP_LAYERS},
                           "covered_pct_of_group_assessed_excl_china": {l: round(100*res[l]["by_group_Gt_precise"]["excl_china"][k]/dg[k]["assessed_excl_china"], 2) if dg[k]["assessed_excl_china"] else None for l in PRODUCT_GROUP_LAYERS}}
                       for k in GR}}

def layer_percentages(res):
    """Every layer as a share of the excl.-China assessed denominator and of the world. excl_china: numerator and denominator both exclude China.
    incl_china / china_alone: Gt over the matching denominator (assessed incl. China / China's own procurement) and over the world; pct_of_assessed_excl_china_denominator is
    given for every numerator as asked, but for incl_china and china_alone the numerator is not inside that denominator (not like-for-like)."""
    d = res["denominators_Gt"]; den = {"excl_china": d["assessed"], "incl_china": d["assessed_incl_china"], "china_alone": d["china"]}
    return {"denominators_Gt": d, "layers": {l: {rc: {"Gt": res[l][rc]["Gt"], "pct_of_assessed_excl_china_denominator": round(100*res[l][rc]["Gt"]/d["assessed"], 2),
                                                      "pct_of_matching_denominator": round(100*res[l][rc]["Gt"]/den[rc], 2), "pct_of_world": round(100*res[l][rc]["Gt"]/d["world"], 2)}
                                             for rc in ("excl_china", "incl_china", "china_alone")} for l in LAYERS}}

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
    BL, CL = RES/"r45_binds_beyond_practice.csv", RES/"r45_monitored_compliance.csv"
    beyond = load_verdicts(BL, C) if BL.exists() else None
    comp = load_compliance(CL, C) if CL.exists() else None
    T, SC = survey_tool_table(), r44_scopes()
    no_text = sorted(C.tool_id[C.text_found != 1])
    R = {"protocol": "R45_STATUTE_CODING_PROTOCOL.md", "n_tools": int(len(C)), "n_tools_original_frame": int((C.batch != "CN").sum()), "n_tools_china": int((C.batch == "CN").sum()), "verdict_file": BL.name, "compliance_file": CL.name,
         "reference_date": "2025-12-31", "pilot_fraction": PILOT_FRACTION, "pilot_fraction_sensitivity": PILOT_FRACTION_SENS, "tools_no_text_found": no_text}
    for mrio in ["icio", "exiobase"]:
        P = load_P(mrio); R[mrio] = {}
        for name, codes in [("central", C), ("coder_lower", coder_bound(C, "lower")), ("coder_upper", coder_bound(C, "upper"))]:
            res, E, SHR = coverage(codes, P, beyond=beyond, compliance=comp); R[mrio][name] = res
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
            res, _, _ = coverage(codes, P, beyond=beyond, compliance=comp); unv[br] = (res, lg)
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
    R["icio"]["by_product_group"] = by_product_group(R["icio"]["central"]); R["icio"]["layer_percentages"] = layer_percentages(R["icio"]["central"])
    # ---- exports: the cell table of the central ICIO run (so the funnel can be recomputed without r45b) and the regions each tool applies to
    P = load_P("icio"); E, SHR, _ = _emis(P, "proc_lo_Mt", 0.5)
    ASS = set(r for r in (set(EU) | set(JR.values())) if r in P.index and r not in UNASSESSED)
    rows = [{"region": r, "tier": tier, "mrio_group": k, "Gt": E[r][tier]*SHR[r][k]/1e3, "region_class": "china" if r == "CN" else ("assessed" if r in ASS else "not_assessed")}
            for r in P.index for tier in ("central", "sub") for k in GR]
    pd.DataFrame(rows).to_csv(RES/"r45_cell_emissions_icio.csv", index=False, float_format="%.10g")
    TRm = tool_regions_map(C)
    pd.DataFrame([{"tool_id": t, "region": r} for t in C.tool_id for r in sorted(TRm[t]) if r in P.index]).to_csv(RES/"r45_tool_regions.csv", index=False)
    R["exports"] = {"cell_table": "r45_cell_emissions_icio.csv (ICIO, proc_lo_Mt, sng_fallback 0.5; Gt before the fleet/building split of public_direct and before the California share CA_SHARE=%s of US sub-national)" % CA_SHARE,
                    "tool_regions": "r45_tool_regions.csv", "tool_regions_not_in_icio": {t: sorted(r for r in TRm[t] if r not in P.index) for t in C.tool_id if any(r not in P.index for r in TRm[t])}}
    # tool x group verdict rows with a binds/partly verdict but no compliance row (they enter as 'unmonitored')
    if beyond is not None and comp is not None:
        ct = _ct(comp); miss = []
        for r_ in beyond.itertuples():
            if r_.verdict in ("binds", "partly"):
                for g in sorted(_gexp(r_.groups, "")):
                    if not any(g in gs for gs, *_ in ct.rows.get(r_.tool_id, [])): miss.append([r_.tool_id, g])
        R["verdict_rows_binds_or_partly_without_compliance_row"] = miss
    json.dump(R, open(RES/"r45_statute_coverage.json", "w"), indent=1)
    for mrio in ["icio", "exiobase"]:
        for n in ["central", "coder_lower", "coder_upper"]:
            print(mrio, n, {l: (float(R[mrio][n][l]["Gt"]), float(R[mrio][n][l]["incl_china_Gt"]), float(R[mrio][n][l]["china_alone_Gt"])) for l in LAYERS})
        for vk, v in R[mrio]["central"]["verdict_classes"].items():
            print(mrio, "verdict", vk, "classes incl China Gt", {c: v["classes"][c]["incl_china"]["Gt"] for c in VERDICT_ORDER}, "residual", v["classes_sum_residual_Gt"])
            print("   nested incl/excl/CN", {k: (b["incl_china"]["Gt"], b["excl_china"]["Gt"], b["china_alone"]["Gt"]) for k, b in v["nested"].items()})
            for c in ("binds", "partly"): print("   compliance", c, {s_: b["incl_china"]["Gt"] for s_, b in v["compliance"][c]["statuses"].items()}, "residual", v["compliance"][c]["statuses_sum_residual_Gt"])
