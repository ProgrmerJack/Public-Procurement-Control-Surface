"""R53 gate: switch-off of street lighting and night-time injury road accidents (pre-switch data only).

Executes the "Gate" section of results/revival/R53_SWITCH_OFF_ROAD_SAFETY_PLAN.md. Nothing in the plan is changed.

HARD RULE (enforced in code): accident-level records are only ever produced by load_year_filtered(), which keeps a record
only if its date is strictly before its commune's own cutoff, BEFORE any aggregation, and asserts this:
  * communes with a detected switch-off before 2022: cutoff = first day of the month of the detected date;
  * communes detected 2022-2023 and never-detected communes: cutoff = 2022-01-01 (gate window 2014-2021, which is before
    every 2022-2023 switch-off);
  * communes detected 2024-2025, and unclassifiable communes: not in the frame, no accident record is returned.
The only tabulation not split by treatment is national_year_stats(): national totals by year (and hour band, built-up area)
that carry no commune key; it is allowed by the brief ("national totals for all years are allowed").
The Cerema file is read for: commune code, département, class (only to flag HT = not classifiable), `d_extinct` (the
detected switch-off date; first date of the list). Radiance columns and the other date lists are never loaded into frames.

Inputs:
  $ZDATA/fr_lighting/cerema/cerema_communes_attrs.json         Cerema commune file (34,875 communes; COG 2025 codes)
  $ZDATA/fr_accidents/<year>/baac_ods_joined_<year>.csv        BAAC 2014-2024, OpenDataSoft public mirror (see SOURCES.md)
  $ZDATA/fr_accidents/insee_cog/v_commune_2025.csv, v_mvt_commune_2025.csv, v_commune_comer_2025.csv, v_commune_depuis_1943.csv
Output: results/revival/r53_switch_off_safety_gate.json
Run: python3 -I scripts/revival/r53_switch_off_safety_gate.py [--nperm 500]
"""
import os, re, json, sys, time, unicodedata, multiprocessing as mp
from pathlib import Path
import numpy as np
import pandas as pd

ZDATA = Path(os.environ.get("ZDATA", "/home/user/zdata"))
ACC = ZDATA / "fr_accidents"
CEREMA = ZDATA / "fr_lighting" / "cerema" / "cerema_communes_attrs.json"
ROOT = Path("/home/user/Public-Procurement-Control-Surface")
OUT = ROOT / "results" / "revival" / "r53_switch_off_safety_gate.json"
SEED = 45
NPERM = 500
if "--nperm" in sys.argv:
    NPERM = int(sys.argv[sys.argv.index("--nperm") + 1])
YEARS_ALL = list(range(2014, 2025))
YEARS_GATE = list(range(2014, 2022))            # gate window
GATE_END = pd.Timestamp("2022-01-01")           # first masked day
SHIFT_MONTHS = 48                               # placebo: detected date moved back four years
T0 = 2014
NQ = 32                                         # quarters 2014Q1..2021Q4
BANDS = ["night", "shoulder", "evening", "day"]
BAND_DESC = {"night": "0:00-4:59", "shoulder": "22:00-23:59 and 5:00-5:59", "evening": "18:00-21:59", "day": "6:00-17:59"}
LUM_ORDER = ["Nuit sans éclairage public", "Nuit avec éclairage public non allumé", "Nuit avec éclairage public allumé",
             "Plein jour", "Crépuscule ou aube"]
KH = {"Tué", "Blessé hospitalisé"}

# Prior-work verdict, filled in by hand after the searches (see research_notes/Switch-off road safety gate/notes.md, section 6)
PRIOR_WORK = {"same_national_design_found": False,
              "set_by_hand": True,
              "opened": ["Steinbach et al. 2015 JECH (PMC4680141, via WebFetch summary): 62 local authorities in England and Wales, STATS19 2000-2013, "
                         "controlled interrupted time series, day collisions as control, night rate ratios switch-off 0.97 (0.82-1.15), part-night 0.95 (0.84-1.07); "
                         "dates supplied by local authorities, not satellite; not France",
                         "Assemblee nationale written question 12888 and answer (JO 15 Jan 2019 p. 402; pdftotext of the PDF): no safety review exists; "
                         "states no increase in accidents observed with about 12,000 communes partly or fully switched off in Nov 2017; no data or method given",
                         "Beaudet research page (WebFetch summary): crime paper (municipality-year DiD 2017-2023, satellite-based national switch-off database) and "
                         "VIIRS detection paper; no road-accident paper on the page"],
              "uses_satellite_detected_dates_at_national_scale_in_France_for_road_casualties": "none found among what was opened"}


def fold(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# ----------------------------------------------------------------------------------------------------------------------
# Cerema groups (commune level)
# ----------------------------------------------------------------------------------------------------------------------
def load_groups():
    raw = json.load(open(CEREMA))
    rows = []
    for r in raw:
        cls = r.get("changes_ep")
        assert cls is not None and str(cls).strip() != ""
        d = r.get("d_extinct")
        parts = [p.strip() for p in re.split(r"[,;]", str(d)) if p.strip()] if d is not None else []
        for p in parts:
            assert re.match(r"^\d{4}-\d{2}$", p), p
        first = min(parts) if parts else None
        rows.append((r["code_insee"], r["code_dep"], cls, first))
    del raw
    g = pd.DataFrame(rows, columns=["code", "dep", "cls", "first"])
    assert g.code.notna().all() and g.code.is_unique and g.code.str.len().eq(5).all()
    def grp(r):
        if r.cls == "HT":
            assert pd.isna(r["first"])
            return "unclassifiable"
        if pd.isna(r["first"]):
            return "never"
        if r["first"] < "2022-01":
            return "pre2022"
        if r["first"] < "2024-01":
            return "g2022_23"
        return "g2024_25"
    g["group"] = g.apply(grp, axis=1)
    g["fmonth"] = g["first"].map(lambda s: (int(s[:4]) - T0) * 12 + int(s[5:]) - 1 if isinstance(s, str) else np.nan)  # months since 2014-01
    cut = pd.to_datetime(g["first"] + "-01", errors="coerce")
    g["cutoff"] = pd.NaT
    g.loc[g.group == "pre2022", "cutoff"] = cut[g.group == "pre2022"]
    g.loc[g.group.isin(["g2022_23", "never"]), "cutoff"] = GATE_END
    g["cutoff"] = pd.to_datetime(g["cutoff"])
    return g


# ----------------------------------------------------------------------------------------------------------------------
# INSEE commune code
# ----------------------------------------------------------------------------------------------------------------------
OVS = ["971", "972", "973", "974", "975", "976"]


def build_code(dep, com, year):
    """5-character INSEE code from the BAAC `dep` and `com` fields (mirror format, see notes).
    year >= 2019: `com` is the 5-character INSEE code (Corsica 2A/2B, overseas 97x..).
    year <= 2018: `com` is a 3-character local code and `dep` the department (2 characters; Corsica '201'/'202';
                  overseas '971'-'976'): metropolitan = dep + com; Corsica = '2A'/'2B' + com;
                  overseas = '97' + dep[2] + last two characters of com (com is '016' or '416' depending on year for 974/016)."""
    dep = dep.astype("string").str.strip().str.upper()
    com = com.astype("string").str.strip().str.upper()
    if year >= 2019:
        return com.where(com.str.len() == 5)
    c3 = com.where(com.str.len() == 3)
    d = dep.where(dep.str.len() <= 2).str.zfill(2)
    d = d.where(dep.notna())
    code = d + c3
    corsica = dep.map({"201": "2A", "202": "2B"})
    code = code.where(corsica.isna(), corsica + c3)
    ovs = ("97" + dep.str[2:3] + com.str[-2:]).where(dep.isin(OVS) & (com.str.len() == 3))
    return code.where(~dep.isin(OVS), ovs)


class Cog:
    def __init__(self):
        d = ACC / "insee_cog"
        cog = pd.read_csv(d / "v_commune_2025.csv", dtype=str)
        self.cur = set(cog[cog.TYPECOM == "COM"].COM)
        sub = cog[cog.TYPECOM.isin(["COMA", "COMD", "ARM"])]
        self.parent = dict(zip(sub.COM, sub.COMPARENT))
        self.arm = dict(zip(cog[cog.TYPECOM == "ARM"].COM, cog[cog.TYPECOM == "ARM"].COMPARENT))
        comer = pd.read_csv(d / "v_commune_comer_2025.csv", dtype=str)
        self.comer = set(comer.COM_COMER)
        mv = pd.read_csv(d / "v_mvt_commune_2025.csv", dtype=str)
        mm = mv[mv.MOD.isin(["31", "32", "33", "41", "50"]) & (mv.COM_AV != mv.COM_AP) & (mv.DATE_EFF >= "2000-01-01")
                & mv.TYPECOM_AP.isin(["COM", "COMA", "COMD"])].sort_values("DATE_EFF")
        self.merge = {}
        for a, b in zip(mm.COM_AV, mm.COM_AP):
            self.merge.setdefault(a, b)           # earliest event for an old code
        self.n_merge_rules = len(self.merge)

    def resolve(self, c):
        """-> (current commune code or 'COMER:<code>' or None, route)"""
        route = "direct"
        for _ in range(6):
            if c in self.cur:
                return c, route
            if c in self.comer:
                return "COMER:" + c, "comer"
            if c in self.parent:
                if route == "direct":
                    route = "arrondissement" if c in self.arm else "delegated_or_associated_commune"
                c = self.parent[c]
                continue
            if c in self.merge:
                c = self.merge[c]; route = "merger_table"
                continue
            return None, "unresolved"
        return None, "unresolved"

    def map_series(self, code):
        u = pd.Series(code.dropna().unique())
        res = {x: self.resolve(x) for x in u}
        cur = code.map({k: v[0] for k, v in res.items()})
        route = code.map({k: v[1] for k, v in res.items()})
        return cur, route


def hour_of(hrmn):
    h = hrmn.astype("string").str.extract(r"^(\d{1,2}):(\d{2})$").astype("float")
    ok = (h[0] < 24) & (h[1] < 60)
    return h[0].where(ok), ok.fillna(False).astype(bool)


def band_of(hour):
    b = pd.Series(np.nan, index=hour.index, dtype="object")
    b[(hour >= 0) & (hour < 5)] = "night"
    b[(hour >= 22) | ((hour >= 5) & (hour < 6))] = "shoulder"
    b[(hour >= 18) & (hour < 22)] = "evening"
    b[(hour >= 6) & (hour < 18)] = "day"
    return b


def read_raw(year):
    d = pd.read_csv(ACC / str(year) / f"baac_ods_joined_{year}.csv", sep=";", dtype=str, encoding="utf-8-sig")
    assert d.num_acc.is_unique and (d["an"] == str(year)).all()
    return d


def prep(d, year, cog):
    d = d.copy()
    d["date"] = pd.to_datetime(d["an"] + "-" + d["mois"] + "-" + d["jour"], format="%Y-%m-%d", errors="coerce")
    d["hour"], d["hour_ok"] = hour_of(d["hrmn"])
    d["band"] = band_of(d["hour"])
    code = build_code(d["dep"], d["com"], year)
    d["code_raw"] = code
    d["code"], d["route"] = cog.map_series(code)
    d["builtup"] = d["agg"] == "En agglomération"
    d["n_kh"] = d["grav"].map(lambda s: sum(x in KH for x in s.split(",")) if isinstance(s, str) else 0)
    return d


# ----------------------------------------------------------------------------------------------------------------------
# national totals (no commune split, no group)
# ----------------------------------------------------------------------------------------------------------------------
def national_year_stats(year, cog):
    d = prep(read_raw(year), year, cog)
    n = len(d)
    code_ok = d["code"].notna()
    rec = {"n_accidents": n,
           "share_hour_usable": float(d.hour_ok.mean()),
           "share_commune_usable": float(code_ok.mean()),
           "share_hour_and_commune_usable": float((d.hour_ok & code_ok).mean()),
           "share_date_valid": float(d.date.notna().mean()),
           "share_hour_0000": float((d.hrmn == "00:00").mean()),
           "share_hour_and_commune_usable_excluding_0000": float((d.hour_ok & code_ok & (d.hrmn != "00:00")).mean()),
           "n_commune_unusable": int((~code_ok).sum()),
           "commune_route": d["route"].fillna("no_code").value_counts().to_dict(),
           "share_builtup": float(d.builtup.mean())}
    bu = d[d.builtup & d.hour_ok]
    rec["builtup_by_band"] = {b: int((bu.band == b).sum()) for b in BANDS}
    rec["builtup_hour_usable_total"] = int(len(bu))
    return rec


# ----------------------------------------------------------------------------------------------------------------------
# the only producer of accident-level records
# ----------------------------------------------------------------------------------------------------------------------
def load_year_filtered(year, grp, cog):
    """Accident records of one year, restricted AT LOAD TIME to communes in the frame (pre2022, g2022_23, never) and to
    dates strictly before each commune's cutoff. Returns the filtered frame only."""
    assert year in YEARS_GATE
    d = prep(read_raw(year), year, cog)
    d = d[d.date.notna() & d.hour_ok & d.code.notna()]
    frame = grp[grp.group.isin(["pre2022", "g2022_23", "never"])][["code", "dep", "group", "cutoff", "fmonth"]].rename(columns={"dep": "dep_cerema"})
    assert frame.cutoff.notna().all() and frame.code.is_unique
    d = d.merge(frame, on="code", how="inner", validate="m:1")
    d = d[d.date < d.cutoff].copy()                        # <- the filter, before any aggregation
    # assertions
    assert (d.date < d.cutoff).all()
    assert (d.date < GATE_END).all()
    p = d[d.group == "pre2022"]
    own = pd.to_datetime(p.fmonth.map(lambda m: f"{T0 + int(m) // 12}-{int(m) % 12 + 1:02d}-01"))
    assert (p.date < own).all(), "accident on/after own detected switch-off date"
    assert (d.date.dt.year == year).all()
    out = d[["num_acc", "date", "hour", "band", "code", "group", "builtup", "lum", "n_kh", "dep_cerema", "fmonth", "cutoff"]]
    return out


# ----------------------------------------------------------------------------------------------------------------------
# code-mapping tests
# ----------------------------------------------------------------------------------------------------------------------
def mapping_tests(cog):
    res = {}
    # Paris, Lyon, Marseille arrondissements (sets of codes built from raw dep/com in the two formats, selected by the
    # police-recorded place name; names are used only for this test, never for mapping)
    exp = {"Paris": ({f"751{i:02d}" for i in range(1, 21)}, "75056"),
           "Lyon": ({f"6938{i}" for i in range(1, 10)}, "69123"),
           "Marseille": ({f"132{i:02d}" for i in range(1, 17)}, "13055")}
    seen = {k: {"pre2019": set(), "from2019": set()} for k in exp}
    five = {"Bouillante": "97106", "Peypin": "13073", "Limonest": "69116", "Luzillé": "37141", "Saint-Jouvent": "87152"}
    five_seen = {k: {"pre2019": False, "from2019": False, "code_ok_pre": True, "code_ok_post": True, "name_rows_pre": 0,
                     "name_rows_post": 0} for k in five}
    cogf = pd.read_csv(ACC / "insee_cog" / "v_commune_2025.csv", dtype=str)
    for k, c in five.items():
        lab = cogf[(cogf.COM == c) & (cogf.TYPECOM == "COM")].LIBELLE
        assert len(lab) == 1 and fold(lab.iloc[0]) == fold(k), (k, c, lab.tolist())
    for y in YEARS_ALL:
        d = read_raw(y)
        code = build_code(d.dep, d.com, y)
        era = "pre2019" if y < 2019 else "from2019"
        nm = d["nom_com"].map(lambda s: fold(s) if isinstance(s, str) else "")
        cm = d["com_name"].map(lambda s: fold(s) if isinstance(s, str) else "")
        for k in exp:
            m = nm.str.match(rf"^{k.lower()} \d{{1,2}}$") | (cm == k.lower())
            seen[k][era] |= set(code[m & code.notna()])
        for k, c in five.items():
            key = fold(k)
            has = (code == c).any()
            five_seen[k][era] = five_seen[k][era] or bool(has)
            by_name = (nm == key) | (cm == key)
            nm_codes = set(code[by_name & code.notna()])
            if nm_codes:
                ok = nm_codes == {c}
                five_seen[k]["code_ok_pre" if y < 2019 else "code_ok_post"] &= ok
                five_seen[k]["name_rows_pre" if y < 2019 else "name_rows_post"] += 1   # number of year-files with a name match
    for k, (codes, parent) in exp.items():
        for era in ("pre2019", "from2019"):
            s = seen[k][era]
            ok = s <= (codes | {parent}) and len(s & codes) >= 0.9 * len(codes) if not (k == "Marseille" and era == "pre2019") \
                else (s <= (codes | {parent}) and len(s) > 0)
            res[f"{k}_{era}_codes_valid"] = bool(ok)
            res[f"{k}_{era}_n_distinct_arrondissement_codes"] = len(s & codes)
            res[f"{k}_{era}_commune_level_code_{parent}_seen"] = "yes" if parent in s else "no"
        res[f"{k}_arrondissements_in_COG_ARM_with_parent_{parent}"] = bool(all(cog.arm.get(c) == parent for c in codes))
        res[f"{k}_all_resolve_to_{parent}"] = bool(all(cog.resolve(c)[0] == parent for c in codes))
    res["pre2019_Marseille_commune_code_13055_resolves"] = cog.resolve("13055")[0] == "13055"
    res["five_named_small_communes"] = {k: {"insee_expected": five[k], "present_pre2019": v["pre2019"],
                                           "present_from2019": v["from2019"],
                                           "name_to_code_agrees_pre2019": v["code_ok_pre"],
                                           "name_to_code_agrees_from2019": v["code_ok_post"],
                                           "year_files_with_name_match_pre2019": v["name_rows_pre"],
                                           "year_files_with_name_match_from2019": v["name_rows_post"],
                                           "resolves_to_self": cog.resolve(five[k])[0] == five[k]}
                                       for k, v in five_seen.items()}
    ok = all(v for k, v in res.items() if isinstance(v, bool))
    ok &= all(v["present_pre2019"] and v["present_from2019"] and v["name_to_code_agrees_pre2019"]
              and v["name_to_code_agrees_from2019"] and v["resolves_to_self"]
              and v["year_files_with_name_match_pre2019"] > 0 and v["year_files_with_name_match_from2019"] > 0 for v in res["five_named_small_communes"].values())
    res["all_pass"] = bool(ok)
    return res


# ----------------------------------------------------------------------------------------------------------------------
# panel + Poisson fixed-effects estimator
# ----------------------------------------------------------------------------------------------------------------------
def qidx(date):
    return ((date.dt.year - T0) * 4 + (date.dt.month - 1) // 3).astype(int)


def frac_exposed(fmonth):
    """share of the three months of each quarter that are on/after the (fake) date month; fmonth: array (n,)"""
    qm = 3 * np.arange(NQ)
    return np.clip(qm[None, :] + 3 - np.asarray(fmonth, float)[:, None], 0, 3) / 3.0


def build_panel(frame):
    """frame: filtered records of groups g2022_23 and never, built-up, bands night/evening/day.
    Returns dict with communes, Y arrays for accidents and K+H victims over (commune, band, quarter)."""
    f = frame[frame.builtup & frame.band.isin(["night", "evening", "day"])].copy()
    f["q"] = qidx(f.date)
    communes = grp_communes
    cidx = {c: i for i, c in enumerate(communes.code)}
    f["ci"] = f.code.map(cidx)
    assert f.ci.notna().all()
    f["bi"] = f.band.map({"night": 0, "evening": 1, "day": 2})
    nC = len(communes)
    acc = np.zeros((nC, 3, NQ)); kh = np.zeros((nC, 3, NQ))
    np.add.at(acc, (f.ci.values.astype(int), f.bi.values.astype(int), f.q.values), 1.0)
    np.add.at(kh, (f.ci.values.astype(int), f.bi.values.astype(int), f.q.values), f.n_kh.values.astype(float))
    return acc, kh


def make_rows(cube, treated_band, isB, fmonth_c, bands_used):
    """rows = (commune, band) pairs with positive total in the used bands. Returns Y, band idx, commune idx, treated flag"""
    nC = cube.shape[0]
    sel = []
    for b in bands_used:
        tot = cube[:, b, :].sum(1)
        ci = np.where(tot > 0)[0]
        sel.append(np.column_stack([ci, np.full(len(ci), b)]))
    sel = np.vstack(sel)
    order = np.lexsort((sel[:, 0], sel[:, 1]))
    sel = sel[order]
    Y = cube[sel[:, 0], sel[:, 1], :]
    return {"Y": Y, "ci": sel[:, 0], "b": sel[:, 1], "bands_used": bands_used,
            "treated_row": (sel[:, 1] == treated_band) & isB[sel[:, 0]]}


class Fit:
    pass


def poisson_fit(R, fmonth_c, warm=None, tol=1e-11, maxit=2000, treated_row=None):
    """Poisson pseudo-likelihood with row (commune x band) effects and band x quarter effects and one treatment
    coefficient, by block coordinate ascent (exact block updates for the two sets of effects, Newton step for delta)."""
    Y = R["Y"]; b = R["b"]
    K = Y.shape[0]
    X = np.zeros_like(Y)
    tr = np.where(R["treated_row"] if treated_row is None else treated_row)[0]
    X[tr] = frac_exposed(fmonth_c[R["ci"][tr]])
    rowY = Y.sum(1)
    bands = R["bands_used"]
    bslices = {bb: np.where(b == bb)[0] for bb in bands}
    colY = {bb: Y[bslices[bb]].sum(0) for bb in bands}
    assert all((colY[bb] > 0).all() for bb in bands), "empty band-quarter"
    if warm is None:
        A = np.log(rowY / NQ); B = {bb: np.zeros(NQ) for bb in bands}; delta = 0.0
    else:
        A = warm.A.copy(); B = {bb: warm.B[bb].copy() for bb in bands}; delta = warm.delta
    Xt = X[tr]; Yt = Y[tr]
    for it in range(maxit):
        old = delta
        eD = np.exp(delta * X)
        Bm = np.empty_like(Y)
        for bb in bands:
            Bm[bslices[bb]] = np.exp(B[bb])[None, :]
        A = np.log(rowY) - np.log((Bm * eD).sum(1))
        eA = np.exp(A)[:, None]
        for bb in bands:
            s = bslices[bb]
            B[bb] = np.log(colY[bb]) - np.log((eA[s] * eD[s]).sum(0))
        for bb in bands:
            Bm[bslices[bb]] = np.exp(B[bb])[None, :]
        mu_t = (eA * Bm * eD)[tr]
        g = (Xt * (Yt - mu_t)).sum(); H = (Xt * Xt * mu_t).sum()
        delta = delta + g / H
        if abs(delta - old) < tol and abs(g) < 1e-7 * max(1.0, np.abs(Y).sum() ** 0.5):
            break
    f = Fit(); f.A = A; f.B = B; f.delta = float(delta); f.iters = it + 1
    return f


_G = {}


def _perm_worker(args):
    name, idx_chunk, mode = args
    R = _G["R"][name]; basefit = _G["base"][name]
    out = []
    for i in idx_chunk:
        if mode == "dates":            # plan: fake dates permuted across the group's communes
            out.append((i, poisson_fit(R, _G["fm_perm"][i], warm=basefit).delta))
        else:                          # supplementary: group labels (with their fake dates) permuted across all communes
            perm = _G["lab_perm"][i]
            isB2 = _G["isB"][perm]; fm2 = _G["fm_full"][perm]
            tr2 = (R["b"] == _G["tb"][name]) & isB2[R["ci"]]
            out.append((i, poisson_fit(R, fm2, warm=basefit, treated_row=tr2).delta))
    return out


def fepois_cluster(R, fmonth_c, dep_c, name):
    """Reference fit and clustered SE with pyfixest (CRV1 by département)."""
    import pyfixest as pf
    Y = R["Y"]; K = Y.shape[0]
    X = np.zeros_like(Y)
    tr = np.where(R["treated_row"])[0]
    X[tr] = frac_exposed(fmonth_c[R["ci"][tr]])
    cb = np.repeat(np.arange(K), NQ)
    bq = (R["b"][:, None] * NQ + np.arange(NQ)[None, :]).ravel()
    df = pd.DataFrame({"y": Y.ravel(), "x": X.ravel(), "cb": cb, "bq": bq, "dep": np.repeat(dep_c[R["ci"]], NQ)})
    m = pf.fepois("y ~ x | cb + bq", data=df, vcov={"CRV1": "dep"})
    return float(m.coef()["x"]), float(m.se()["x"]), int(df.dep.nunique()), len(df)


# ----------------------------------------------------------------------------------------------------------------------
def main():
    t0 = time.time()
    res = {"script": "scripts/revival/r53_switch_off_safety_gate.py", "seed": SEED, "n_permutations": NPERM,
           "bands": BAND_DESC, "labels": "all numbers are FILE (computed from files on disk in this run)"}
    grp = load_groups()
    cog = Cog()
    res["cog"] = {"source": "INSEE COG 2025 (v_commune_2025.csv, v_mvt_commune_2025.csv, v_commune_comer_2025.csv)",
                  "n_current_communes": len(cog.cur), "n_merger_rules": cog.n_merge_rules,
                  "cerema_codes_all_in_COG2025": bool(grp.code.isin(cog.cur).all())}
    # ---- groups
    gc = grp.group.value_counts().to_dict()
    res["groups"] = {"n_cerema_communes": len(grp), "n_by_group": gc,
                     "definition": {"unclassifiable": "Cerema class HT (too dim)",
                                    "pre2022": "classifiable, first d_extinct before 2022-01",
                                    "g2022_23": "classifiable, first d_extinct 2022-01..2023-12",
                                    "g2024_25": "classifiable, first d_extinct 2024-01 or later (not used)",
                                    "never": "classifiable, no d_extinct date (classes X, R, D, DR)"},
                     "never_by_class": grp[grp.group == "never"].cls.value_counts().to_dict(),
                     "g2022_23_by_class": grp[grp.group == "g2022_23"].cls.value_counts().to_dict(),
                     "pre2022_first_date_by_year": grp[grp.group == "pre2022"]["first"].str[:4].value_counts().sort_index().to_dict(),
                     "g2022_23_first_date_by_year": grp[grp.group == "g2022_23"]["first"].str[:4].value_counts().sort_index().to_dict()}
    print("groups", gc, flush=True)
    # ---- mapping tests
    res["mapping_tests"] = mapping_tests(cog)
    print("mapping tests pass:", res["mapping_tests"]["all_pass"], flush=True)
    assert res["mapping_tests"]["all_pass"], res["mapping_tests"]
    # ---- national quality and national band totals (all years; no treatment split)
    nat = {y: national_year_stats(y, cog) for y in YEARS_ALL}
    res["national_by_year"] = nat
    res["quality_bar"] = {"threshold": 0.95,
                          "min_over_years_joint": min(v["share_hour_and_commune_usable"] for v in nat.values()),
                          "min_over_years_hour": min(v["share_hour_usable"] for v in nat.values()),
                          "min_over_years_commune": min(v["share_commune_usable"] for v in nat.values()),
                          "all_years_pass": bool(all(v["share_hour_and_commune_usable"] >= 0.95 for v in nat.values()))}
    print("national done", time.time() - t0, flush=True)
    # ---- filtered accident records 2014-2021 (the only accident-level data)
    parts = [load_year_filtered(y, grp, cog) for y in YEARS_GATE]
    F = pd.concat(parts, ignore_index=True)
    assert (F.date < F.cutoff).all() and (F.date < GATE_END).all()
    assert set(F.group.unique()) <= {"pre2022", "g2022_23", "never"}
    res["filtered_records_2014_2021"] = {"n_records_all_hours_all_areas": int(len(F))}
    # ---- frame tables
    B = F[F.builtup]
    fr = {"n_communes": {k: int(v) for k, v in gc.items()}}
    for g in ("pre2022", "g2022_23", "never"):
        s = B[B.group == g]
        tab = s.groupby([s.date.dt.year, "band"]).size().unstack(fill_value=0).reindex(columns=BANDS, fill_value=0)
        tab = tab.reindex(YEARS_GATE, fill_value=0)
        fr[g] = {"builtup_injury_accidents_by_year_and_band": {int(y): {b: int(tab.loc[y, b]) for b in BANDS} for y in tab.index},
                 "totals_by_band": {b: int(tab[b].sum()) for b in BANDS},
                 "n_communes_with_any_builtup_accident": int(s.code.nunique()),
                 "n_communes_with_night_builtup_accident": int(s[s.band == "night"].code.nunique()),
                 "note": ("only accidents dated before each commune's own detected date (month start)" if g == "pre2022"
                          else "all 2014-2021, which is before every 2022-2023 switch-off" if g == "g2022_23" else "all 2014-2021")}
    res["frame"] = fr
    # ---- lum distribution in 0-5 h built-up 2014-2021 for g2022_23 and never
    lum = {}
    for g in ("g2022_23", "never"):
        s = B[(B.group == g) & (B.band == "night")]
        vc = s.lum.value_counts()
        lum[g] = {"n": int(len(s)), "counts": {k: int(vc.get(k, 0)) for k in LUM_ORDER},
                  "shares": {k: float(vc.get(k, 0) / len(s)) for k in LUM_ORDER}}
        lum[g]["other_labels"] = {k: int(v) for k, v in vc.items() if k not in LUM_ORDER}
        by = {}
        for y in YEARS_GATE:
            sy = s[s.date.dt.year == y]
            by[int(y)] = {k: int((sy.lum == k).sum()) for k in LUM_ORDER[:3]} | {"n": int(len(sy))}
        lum[g]["by_year_night_lum"] = by
    res["lum_0_5h_builtup_2014_2021"] = lum
    print("frame done", time.time() - t0, flush=True)

    # ---- placebo
    global grp_communes
    grp_communes = grp[grp.group.isin(["g2022_23", "never"])].sort_values("code").reset_index(drop=True)
    sub = F[F.group.isin(["g2022_23", "never"])]
    acc, kh = build_panel(sub)
    isB = (grp_communes.group == "g2022_23").values
    fm_true = grp_communes.fmonth.values.astype(float)         # real detected month index (2022-01 .. 2023-12)
    fm_fake = np.where(isB, fm_true - SHIFT_MONTHS, np.nan)
    assert np.nanmin(fm_fake) == 48 and np.nanmax(fm_fake) == 71          # 2018-01 .. 2019-12
    dep_c = grp_communes.dep.values
    # specification list: (name, cube, treated band index, bands used)
    specs = {"night_accidents": (acc, 0, [0, 1, 2]),
             "evening_accidents_pseudo_treated": (acc, 1, [0, 1, 2]),
             "night_killed_or_hospitalised": (kh, 0, [0, 1, 2]),
             "evening_accidents_pseudo_treated_day_only_comparison": (acc, 1, [1, 2])}
    Rs = {}
    for name, (cube, tb, used) in specs.items():
        fmc = np.where(isB, fm_fake, 0.0)
        Rs[name] = make_rows(cube, tb, isB, fmc, used)
    res["panel"] = {"n_communes": int(len(grp_communes)), "n_g2022_23": int(isB.sum()), "n_never": int((~isB).sum()),
                    "n_departements": int(pd.Series(dep_c).nunique()),
                    "accident_totals": {"night": float(acc[:, 0].sum()), "evening": float(acc[:, 1].sum()), "day": float(acc[:, 2].sum())},
                    "accident_totals_g2022_23": {"night": float(acc[isB, 0].sum()), "evening": float(acc[isB, 1].sum()), "day": float(acc[isB, 2].sum())},
                    "kh_victims_totals": {"night": float(kh[:, 0].sum()), "evening": float(kh[:, 1].sum()), "day": float(kh[:, 2].sum())},
                    "kh_victims_totals_g2022_23": {"night": float(kh[isB, 0].sum()), "evening": float(kh[isB, 1].sum()), "day": float(kh[isB, 2].sum())},
                    "n_rows_commune_band": {k: int(len(v["Y"])) for k, v in Rs.items()},
                    "quarters": NQ, "fake_date_range": "2018-01..2019-12 (real detected date minus 48 months)",
                    "exposure": "share of the three months of a quarter on/after the fake date month, in the treated band, g2022_23 communes"}
    # descriptive: night share of night+evening+day built-up accidents by year, both groups (all pre-switch)
    yr = np.arange(NQ) // 4
    tr_ = {}
    for gname, mask in (("g2022_23", isB), ("never", ~isB)):
        rows = {}
        for y in range(8):
            qs = np.where(yr == y)[0]
            n_, e_, d_ = (acc[mask][:, b, :][:, qs].sum() for b in range(3))
            rows[T0 + y] = {"night": float(n_), "evening": float(e_), "day": float(d_), "night_share": float(n_ / (n_ + e_ + d_)),
                            "night_over_day_plus_evening": float(n_ / (e_ + d_))}
        tr_[gname] = rows
    res["descriptive_night_share_by_year"] = tr_
    # permutations of the fake dates across the group's communes (seed 45)
    rng = np.random.default_rng(SEED)
    Bidx = np.where(isB)[0]
    fm_perm = []
    for r in range(NPERM):
        p = rng.permutation(len(Bidx))
        fm = np.zeros(len(isB)); fm[Bidx] = fm_fake[Bidx][p]
        fm_perm.append(fm)
    lab_perm = [rng.permutation(len(isB)) for _ in range(NPERM)]
    base = {}
    _G["R"] = Rs; _G["fm_perm"] = fm_perm; _G["lab_perm"] = lab_perm; _G["isB"] = isB
    _G["fm_full"] = np.where(isB, fm_fake, 0.0); _G["tb"] = {k: v[1] for k, v in specs.items()}
    pl = {}
    for name in specs:
        t1 = time.time()
        fmc = np.where(isB, fm_fake, 0.0)
        fit = poisson_fit(Rs[name], fmc)
        base[name] = fit
        coef, se, ncl, nobs = fepois_cluster(Rs[name], fmc, dep_c, name)
        assert abs(coef - fit.delta) < 1e-5, (name, coef, fit.delta)
        pl[name] = {"coef_log_points": coef, "own_solver_coef": fit.delta, "se_clustered_departement": se,
                    "n_clusters": ncl, "n_obs_rows_pyfixest": nobs, "ci95_clustered_normal": [coef - 1.96 * se, coef + 1.96 * se],
                    "pct_change_equivalent": float(np.expm1(coef) * 100), "solver_iterations": fit.iters,
                    "estimator": "Poisson pseudo-likelihood (pyfixest fepois, CRV1 by departement); commune-by-band and band-by-quarter effects"}
        print(name, pl[name]["coef_log_points"], pl[name]["se_clustered_departement"], f"{time.time()-t1:.0f}s", flush=True)
    _G["base"] = base
    ncpu = min(4, os.cpu_count() or 1)
    for name in specs:
        if name == "evening_accidents_pseudo_treated_day_only_comparison":
            continue               # point estimate only (no randomisation) for this sensitivity
        t1 = time.time()
        for mode in ("dates", "labels"):
            chunks = [(name, list(range(i, NPERM, ncpu)), mode) for i in range(ncpu)]
            with mp.get_context("fork").Pool(ncpu) as pool:
                outs = pool.map(_perm_worker, chunks)
            d = np.full(NPERM, np.nan)
            for o in outs:
                for i, v in o:
                    d[i] = v
            assert np.isfinite(d).all()
            lo, hi = np.percentile(d, [2.5, 97.5])
            c = pl[name]["coef_log_points"]
            key = "randomisation" if mode == "dates" else "supplementary_randomisation_group_labels"
            pl[name][key] = {"n_permutations": NPERM, "p2.5": float(lo), "p97.5": float(hi), "half_width": float((hi - lo) / 2),
                                     "mean": float(d.mean()), "sd": float(d.std(ddof=1)),
                                     "estimate_inside_interval": bool(lo <= c <= hi),
                                     "two_sided_rand_p": float((np.sum(np.abs(d - d.mean()) >= abs(c - d.mean())) + 1) / (NPERM + 1))}
            print(name, mode, pl[name][key], flush=True)
    res["placebo"] = pl

    # ---- gate table
    pn = pl["night_accidents"]["randomisation"]
    gate = {
        "bar_1_placebo_estimate_inside_randomisation_interval": {"judged_on": {"estimate": pl["night_accidents"]["coef_log_points"], "p2.5": pn["p2.5"], "p97.5": pn["p97.5"]},
                                                                  "result": "PASS" if pn["estimate_inside_interval"] else "FAIL"},
        "bar_2_randomisation_half_width_le_0.10_log_points_night_accidents": {"judged_on": pn["half_width"], "result": "PASS" if pn["half_width"] <= 0.10 else "FAIL"},
        "bar_3_commune_and_hour_identified_ge_95pct_every_year": {"judged_on": res["quality_bar"]["min_over_years_joint"],
                                                                   "result": "PASS" if res["quality_bar"]["all_years_pass"] else "FAIL"},
        "bar_4_commune_code_mappable_across_2019_format_change": {"judged_on": "arrondissement and five-commune tests", "result": "PASS" if res["mapping_tests"]["all_pass"] else "FAIL"},
        "bar_5_prior_work_has_not_published_same_national_design": {"judged_on": PRIOR_WORK, "result": "PASS" if not PRIOR_WORK["same_national_design_found"] else "FAIL"},
    }
    res["gate"] = gate
    res["runtime_seconds"] = time.time() - t0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT, f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
