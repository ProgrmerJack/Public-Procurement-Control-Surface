#!/usr/bin/env python3
"""R47 gate check: Italian municipal waste-collection tenders x ISPRA separate-collection share.

ONE-DAY FEASIBILITY GATE. It counts, matches and sizes noise. It never estimates any relationship
between a contract event and the outcome after it.

Guard rails
-----------
* build_panel() reads every ISPRA year to write the municipality x year panel file (coverage numbers
  only are summarised from it, never by event status).
* After the events are built, `apply_guard()` sets every outcome value at or after a municipality's
  first observed award to NaN (hard guard). The selection step (3) then only sees years < first award
  (the 2012 value is used only for municipalities whose first award is 2013 or later), and the placebo
  step (4) only sees years <= first award - 2 (plus all years of never-matched municipalities).
  No function below ever returns an outcome value for a matched municipality-year at/after the first award.
* The placebo estimator returns the coefficient of a randomly assigned dummy only. The real post-award
  estimate is never computed.

Inputs (read-only): /home/user/zdata/it_waste/ispra/<year>/DettaglioComunale_<year>.csv (downloaded 2026-12-05),
  /home/user/zdata/it_waste/istat/Elenco-comuni-italiani.csv, /home/user/zdata/tedcsv/can_<year>.parquet,
  /home/user/zdata/eforms_api/*.jsonl, /home/user/zdata/eforms_2026/*.jsonl
Outputs: results/revival/r47_it_waste_gate.json ; /home/user/zdata/it_waste/panel_entity_year.parquet
Run: python3 -I scripts/revival/r47_it_waste_gate.py
"""
import glob
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path("/home/user/Public-Procurement-Control-Surface")
ZD = Path("/home/user/zdata")
OUT = REPO / "results" / "revival" / "r47_it_waste_gate.json"
PANEL_OUT = ZD / "it_waste" / "panel_entity_year.parquet"
YEARS = list(range(2010, 2025))
SEED = 45
N_DRAWS = 500
EFFECT = 3.0
RES = {}  # everything that goes to the json


# ------------------------------------------------------------------------------------------ helpers
def unacc(s):
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c))


def key(s):
    """Name key: lower, no accents, no apostrophes/spaces/punctuation."""
    return re.sub(r"[^a-z0-9]", "", unacc(s).lower())


def num(s):
    s = s.strip()
    if s in ("", "-"):
        return np.nan
    return float(s.replace(".", "").replace(",", "."))


NORTH = {"Piemonte", "Valle d'Aosta", "Lombardia", "Trentino-Alto Adige", "Veneto", "Friuli-Venezia Giulia",
         "Liguria", "Emilia-Romagna"}
CENTRE = {"Toscana", "Umbria", "Marche", "Lazio"}


def macro(reg):
    if reg in NORTH:
        return "North"
    if reg in CENTRE:
        return "Centre"
    return "South"  # Abruzzo, Molise, Campania, Puglia, Basilicata, Calabria, Sicilia, Sardegna


# ------------------------------------------------------------------------------------------ step 1: panel
COLS = ["code", "reg", "prov", "name", "pop", "ref", "umido", "verde", "carta", "vetro", "legno", "metallo",
        "plastica", "raee", "tessili", "selettiva", "CeD", "spazz", "ingr_rec", "altro", "RD", "ingr_sm",
        "indiff", "RU", "pct"]
NUMC = COLS[6:24]


def parse_ispra(year):
    p = ZD / f"it_waste/ispra/{year}/DettaglioComunale_{year}.csv"
    rows = []
    with open(p, encoding="utf-8-sig", errors="replace", newline="") as fh:
        for line in fh:
            f = [x.strip() for x in line.rstrip("\r\n").split(";")]
            if len(f) < 20 or not f[0].isdigit():
                continue
            f = (f + [""] * 25)[:25]
            rows.append(f)
    d = pd.DataFrame(rows, columns=COLS)
    d["year"] = year
    d["pop"] = pd.to_numeric(d["pop"], errors="coerce")
    for c in NUMC:
        d[c] = d[c].map(num)
    return d


def load_istat():
    E = pd.read_csv(ZD / "it_waste/istat/Elenco-comuni-italiani.csv", sep=";", encoding="latin1", dtype=str)
    E.columns = ["reg", "uts", "prov_st", "prog", "c6", "den", "den_it", "den_alt", "rip", "rip_n", "reg_n",
                 "uts_n", "uts_tipo", "cap", "sigla", "num", "num110", "num107", "num103", "catast",
                 "n1_21", "n2_21", "n3_21", "n1_24", "n2_24", "n3_24"]
    return E


def build_panel():
    """ISPRA files -> entity x year panel. Entities = stable ISTAT codes or merger clusters."""
    E = load_istat()
    cur = set(E.c6)
    A = pd.concat([parse_ispra(y) for y in YEARS], ignore_index=True)
    A["c6"] = A.code.str[-6:]  # ISPRA code = region(2)+province(3)+municipality(3); ISTAT code = last 6
    cov = {}
    for y, g in A.groupby("year"):
        ok = g[g.ref == "Comune"]
        cov[int(y)] = {"rows_in_file": int(len(g)), "rows_municipal_data_reference_Comune": int(len(ok)),
                       "rows_aggregated_elsewhere": int(len(g) - len(ok)),
                       "rows_with_RU_and_pop_positive": int(((ok.RU > 0) & (ok["pop"] > 0)).sum())}
    RES["ispra_coverage_by_year"] = cov
    # --- code recoding (Sardinia 2016/17 province reorganisation etc.): ISTAT alternate-code columns
    alt = defaultdict(set)
    for col in ("num110", "num107", "num103"):
        for c6, a in zip(E.c6, E[col]):
            if isinstance(a, str) and a.strip().isdigit():
                alt[a.strip().zfill(6)].add(c6)

    def rec(c):
        if c in cur:
            return c
        a = alt.get(c)
        return next(iter(a)) if a and len(a) == 1 else c

    A["c6c"] = A.c6.map(rec)
    n_recoded = int((A.c6c != A.c6).groupby(A.year).sum().max())
    assert not A.duplicated(["year", "c6c"]).any()
    # --- mergers: codes that vanish for good / appear for the first time, grouped region x province x year
    A["pv"] = A.prov.map(lambda s: re.sub(r"\s*\[.*\]", "", s).strip().lower())
    first = A.groupby("c6c").year.min()
    last = A.groupby("c6c").year.max()
    D = last[last < YEARS[-1]]
    N = first[first > YEARS[0]]
    G = A.set_index(["c6c", "year"])
    cluster = {}  # c6c -> entity id
    unresolved = set()
    clusters_info = []
    for t in sorted(set(D + 1) | set(N)):
        d = [c for c, l in D.items() if l + 1 == t]
        n = [c for c, f in N.items() if f == t]
        for reg in sorted(set(G.loc[(c, t - 1), "reg"] for c in d) | set(G.loc[(c, t), "reg"] for c in n)):
            dd = [c for c in d if G.loc[(c, t - 1), "reg"] == reg]
            nn = [c for c in n if G.loc[(c, t), "reg"] == reg]
            pvs = set(G.loc[(c, t - 1), "pv"] for c in dd) | set(G.loc[(c, t), "pv"] for c in nn)
            for p in pvs:
                d2 = [c for c in dd if G.loc[(c, t - 1), "pv"] == p]
                n2 = [c for c in nn if G.loc[(c, t), "pv"] == p]
                pd_ = sum(G.loc[(c, t - 1), "pop"] for c in d2)
                pn = sum(G.loc[(c, t), "pop"] for c in n2)
                if d2 and n2 and pn > 0 and abs(pd_ / pn - 1) <= 0.12:
                    ent = "M" + min(n2)
                    for c in d2 + n2:
                        cluster[c] = ent
                    clusters_info.append({"year": int(t), "province": p, "n_old": len(d2), "n_new": len(n2)})
                else:
                    unresolved.update(d2 + n2)
    A["ent"] = A.c6c.map(lambda c: cluster.get(c, c))
    A["unresolved"] = A.c6c.isin(unresolved)
    RES["code_changes"] = {
        "ispra_codes_recoded_via_istat_alt_code_columns_max_per_year": n_recoded,
        "codes_vanishing_after_last_year": int(len(D)),
        "codes_appearing_after_2010": int(len(N)),
        "merger_clusters_resolved_by_province_year_and_population_sum_within_12pct": len(clusters_info),
        "codes_in_resolved_clusters": int(len(cluster)),
        "codes_unresolved_excluded": int(len(unresolved)),
        "unresolved_cases": "incorporations into an existing municipality (no new code), splits, and groups whose "
                            "population sum does not reconcile; excluded from the analysis panel",
        "istat_aggregate_counts_for_cross_check": "ISTAT Tavola 3 (2011-2020): 116 municipalities created by merger, 291 "
                                                  "suppressed by merger, 17 incorporations; Tavola 4 (2021-2025): 6 created, "
                                                  "13 suppressed, 1 incorporation (no municipality-level table obtained)",
    }
    # --- outcomes (valid municipal observations only)
    ok = (A.ref == "Comune") & (A["pop"] > 0) & (A.RU > 0) & A.RD.notna()
    X = A[ok].copy()
    z = X[["CeD", "spazz"]].fillna(0).sum(axis=1)
    X["share_head"] = 100 * X.RD / X.RU  # headline ISPRA definition of that year
    X["share_harm"] = 100 * (X.RD - z) / (X.RU - z)  # excludes C&D and street-sweeping recovery (2016+ additions)
    X["resid_kg_pc"] = 1000 * X.indiff / X["pop"]
    X = X[(X.share_head.between(0, 100)) & (X.share_harm.between(0, 100)) & (X.resid_kg_pc.between(0, 1500))]
    # --- entity x year: sum components over the codes of the entity (cluster members present that year)
    agg = X.groupby(["ent", "year"]).agg(pop=("pop", "sum"), RD=("RD", "sum"), RU=("RU", "sum"),
                                         indiff=("indiff", "sum"), z=("CeD", "sum"), nmem=("c6c", "size"),
                                         reg=("reg", "first")).reset_index()
    # a cluster entity is valid in a year only if all its members of that year had valid data
    members = A.groupby(["ent", "year"]).size().rename("nmem_all").reset_index()
    agg = agg.merge(members, on=["ent", "year"], how="left")
    agg = agg[agg.nmem == agg.nmem_all].drop(columns=["nmem_all"])
    X2 = X.assign(z=z).groupby(["ent", "year"]).z.sum().rename("zz").reset_index()
    agg = agg.merge(X2, on=["ent", "year"], how="left")
    agg["share_head"] = 100 * agg.RD / agg.RU
    agg["share_harm"] = 100 * (agg.RD - agg.zz) / (agg.RU - agg.zz)
    agg["resid_kg_pc"] = 1000 * agg.indiff / agg["pop"]
    agg["total_kg_pc"] = 1000 * agg.RU / agg["pop"]
    agg["macro"] = agg.reg.map(macro)
    pop_all = A.groupby(["ent", "year"])["pop"].sum().rename("pop_all").reset_index()
    agg = agg.merge(pop_all, on=["ent", "year"], how="outer")  # keep entity-years with no valid outcome
    reg_ent = A.groupby("ent").reg.first()
    agg["reg"] = agg.ent.map(reg_ent)
    agg["macro"] = agg.reg.map(macro)
    bad = A[A.unresolved].ent.unique()
    agg["unresolved"] = agg.ent.isin(bad)
    agg["merger_entity"] = agg.ent.str.startswith("M")
    agg = agg.rename(columns={"pop": "pop_valid"})
    agg.to_parquet(PANEL_OUT, index=False)
    # coverage tables (all municipalities; not by event status)
    cvr = {}
    for y in YEARS:
        g = agg[(agg.year == y) & ~agg.unresolved]
        cvr[y] = {"entities_in_file": int(g.ent.nunique()), "entities_with_valid_outcome": int(g.share_head.notna().sum()),
                  "population_covered_valid_millions": round(g.loc[g.share_head.notna(), "pop_valid"].sum() / 1e6, 2),
                  "population_in_file_millions": round(g.pop_all.sum() / 1e6, 2)}
    RES["panel_coverage_by_year_after_entity_harmonisation"] = cvr
    # national aggregates under both definitions (for the comparability statement)
    nat = {}
    for y in YEARS:
        g = X[X.year == y]
        z_ = g[["CeD", "spazz"]].fillna(0).sum(axis=1)
        nat[y] = {"national_share_headline": round(100 * g.RD.sum() / g.RU.sum(), 2),
                  "national_share_harmonised_excl_CeD_spazz": round(100 * (g.RD.sum() - z_.sum()) / (g.RU.sum() - z_.sum()), 2),
                  "share_of_municipalities_reporting_CeD": round(float(g.CeD.notna().mean()), 3),
                  "share_reporting_spazz_a_recupero": round(float(g.spazz.notna().mean()), 3)}
    RES["national_share_by_year_valid_municipalities"] = nat
    names = {}  # entity -> sorted name keys (for later matching)
    return agg, A, E


# ------------------------------------------------------------------------------------------ step 2: events
def build_name_dictionary(A, E):
    """normalised name -> set of entities (and current codes -> sigla for homonym resolution)."""
    d = defaultdict(set)
    ent_of = dict(zip(A.c6c, A.ent))
    for c6, a, b, c in zip(E.c6, E.den, E.den_it, E.den_alt):
        for nm in (a, b, c):
            if isinstance(nm, str):
                for part in re.split(r"/| - ", nm):
                    k = key(part)
                    if k:
                        d[k].add(ent_of.get(c6, c6))
        # bilingual full string as well
    for c6c, nm in zip(A.c6c, A.name):
        if "?" in nm:  # ISPRA files lost non-ASCII letters for some names; do not use those
            continue
        k = key(nm)
        if k:
            d[k].add(ent_of.get(c6c, c6c))
    d[key("Roma Capitale")] = d[key("Roma")]
    sigla = dict(zip(E.c6, E.sigla))
    sig_of_ent = {}
    for c6 in E.c6:
        sig_of_ent.setdefault(ent_of.get(c6, c6), set()).add(sigla[c6])
    return d, sig_of_ent


MUNI_RX = re.compile(r"^\s*(?:comune|citt[aà]|citta'|municipio)\s+(?:di|del|dello|dell['’]|della|dei|degli|delle|d['’])?\s*(.+)$",
                     re.I)
CUT_RX = re.compile(r"\s+[-–—]+\s*|---|\s*,\s*|\s*\(|\s*;|\s+prov(?:incia)?\b|\s+\b(?:area|settore|servizio|ufficio|ripartizione|"
                    r"dipartimento|direzione|centro di costo|unit[aà]|sede|c/o|presso|stazione|ente|ex)\b", re.I)
SIGLA_RX = re.compile(r"\(([A-Za-z]{2})\)")
MUNI_FLAG_RX = re.compile(r"c\.\s?u\.\s?c\.|comun[ei] di .+comun[ei] di|unione|comunit[aà] montana|consorzio|centrale|\bcuc\b|stazione unica|stazione appaltante|\bsua\b|"
                          r"ente delegato|\bato\b|\baro\b|\bsrr\b|bacino|associazion|\bcomuni\b|;|\be\s+comune\b|"
                          r"comune di .+ e comune", re.I)
NONMUNI_CLASSES = [
    ("province_or_metro_city", re.compile(r"provincia|amministrazione provinciale|citt[aà] metropolitana", re.I)),
    ("union_or_mountain_community", re.compile(r"unione|comunit[aà] montana", re.I)),
    ("consortium_ato_aro_srr_bacino", re.compile(r"consorzio|\bato\b|\baro\b|\bsrr\b|bacino|ente d.ambito|ente di governo|associazion", re.I)),
    ("central_purchasing_or_sua", re.compile(r"centrale|\bcuc\b|stazione unica|stazione appaltante|\bsua\b|provveditorato|ente delegato", re.I)),
    ("company_in_house_or_utility", re.compile(r"s\.?\s?p\.?\s?a\b|s\.?\s?r\.?\s?l\b|societ[aà]|azienda|multiservizi|\bamia\b|\bama\b|"
                                               r"ecologia|ambiente|servizi|igiene|s\.?c\.?a\.?r\.?l|cooperativa|consortile", re.I)),
    ("state_university_health_other", re.compile(r"ministero|universit|\basl\b|\basp\b|ospedal|azienda sanit|autorit|parco|reggimento|"
                                                 r"regione|istituto|aeroporto|porto|ferrov|trenitalia|poste", re.I)),
]
TITLE_MULTI_RX = re.compile(r"\bcomuni\b|unione dei comuni|forma associata|forma aggregata|\bato\b|\baro\b|bacino|consorzio|"
                            r"comprensorio|\bunione\b", re.I)
CPV_CORE_RX = re.compile(r"^90511[0-4]00$")
COLLECT_POS_RX = re.compile(r"raccolta|igiene urbana|igiene ambientale|nettezza urbana|spazzamento|porta a porta|"
                            r"rifiuti solidi urbani|\bRSU\b", re.I)
COLLECT_NEG_RX = re.compile(r"(?:prov\w+|deriv\w+) dalla raccolta|impianto|trattamento|conferimento|smaltimento|"
                            r"recupero|speciali", re.I)
COLLECT_KEEP_RX = re.compile(r"igiene urbana|porta a porta|raccolta(?:[, e]+)trasporto|spazzamento|nettezza", re.I)

PLACEHOLDER = {"", "nan", "none", "null", "na", "n/a", "nd", "n.d.", "0", "-", "--", "x", "xx", "non disponibile",
               "non assegnato", "unknown", "ns", "n.a."}
LEGAL_RX = re.compile(r"\b(s\.?\s?p\.?\s?a\.?|s\.?\s?r\.?\s?l\.?s?|s\.?\s?c\.?\s?a?\s?r\.?\s?l\.?|s\.?\s?c\.?\s?p\.?\s?a|soc\.?|"
                      r"societ[aà]|cooperativa|coop\.?|consortile|a\s?r\.?\s?l|unipersonale|onlus|rti|ati|raggruppamento|"
                      r"temporaneo|imprese|capogruppo|mandataria|mandante|costituendo|costituito|consorzio|stabile|"
                      r"rappresentata da .*|in persona di .*|con sede .*|p\.? ?iva.*|c\.f\..*)\b", re.I)


def clean_name(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def extract_place(name):
    """Return (place_key, sigla_hint, raw_place) or None."""
    m = MUNI_RX.match(name)
    if not m:
        return None
    rest = m.group(1)
    sig = SIGLA_RX.search(rest)
    sig = sig.group(1).upper() if sig else None
    place = CUT_RX.split(rest, maxsplit=1)[0].strip(" .'’\"")
    if not place:
        return None
    return key(place), sig, place


DIC_FOR_BARE = {}


def classify_buyer(name, title):
    """-> (class, place info). class in {'municipality','multi_flag_<x>','nonmuni_<x>','unparsed'}"""
    n = clean_name(name)
    pl = extract_place(n)
    if re.match(r"^\s*citt[aà]\s+metropolitana", n, re.I):
        return "nonmuni_province_or_metro_city", None
    if pl is not None:
        if MUNI_FLAG_RX.search(n):
            return "flag_intermediary_or_multi_in_buyer_name", None
        if title and TITLE_MULTI_RX.search(title):
            return "flag_multi_in_title", None
        return "municipality_candidate", pl
    for lab, rx in NONMUNI_CLASSES:
        if rx.search(n):
            return "nonmuni_" + lab, None
    if re.match(r"^\s*roma capitale", n, re.I):
        return "municipality_candidate", (key("Roma Capitale"), None, "Roma Capitale")
    if key(n) in DIC_FOR_BARE and not re.search(r"\d", n):
        return "municipality_candidate", (key(n), None, n)
    return "nonmuni_other_or_unparsed", None


def resolve_municipality(pl, town, dic, sig_of_ent):
    """pl=(placekey,sigla,raw). town = CAE_TOWN or None. Returns (entity|None, tier, reason)."""
    k, sig, raw = pl
    cand = dic.get(k, set())
    if not cand:
        return None, None, "name_not_in_istat_or_ispra_lists"
    if len(cand) > 1:  # homonyms: need province hint
        hint = sig
        if hint is None and town:
            s2 = SIGLA_RX.search(town)
            hint = s2.group(1).upper() if s2 else None
        if hint:
            c2 = [e for e in cand if hint in sig_of_ent.get(e, set())]
            if len(c2) == 1:
                cand = set(c2)
        if len(cand) > 1:
            return None, None, "homonym_no_province_hint"
    ent = next(iter(cand))
    if town is None:
        return ent, "B_name_only", "ok"
    t = SIGLA_RX.sub("", town)
    t = re.sub(r"^\s*(?:comune|citt[aà]|citta')\s+(?:di|del|dell['’]|della|d['’])?\s*", "", t, flags=re.I)
    t = re.split(r"\s*[–—,;(]|\s+-\s+|---|\s+prov", t, maxsplit=1, flags=re.I)[0]
    tk = key(t)
    if not tk:
        return ent, "B_name_only", "ok"
    if tk == k or ent in dic.get(tk, set()):
        return ent, "A_name_and_town_agree", "ok"
    return None, None, "town_disagrees_with_name"


def norm_winner_members(name):
    """Set of member keys for a winner string (RTI/ATI split into members); placeholders dropped."""
    if name is None or (isinstance(name, float) and np.isnan(name)):
        return set()
    s = unacc(str(name)).lower()
    parts = re.split(r"\s+[—–-]+\s+|\s*/\s*|;|,|\s+e\s+(?=[a-z])|\s+con\s+", s)
    out = set()
    for p in parts:
        p = re.sub(r"[«»\"'`’]", "", p)
        p = LEGAL_RX.sub(" ", p)
        k = re.sub(r"[^a-z0-9]", "", p)
        if k in PLACEHOLDER or len(k) <= 2:
            continue
        out.add(k)
    return out


def norm_ids(x):
    out = set()
    if isinstance(x, (list, tuple)):
        vals = x
    else:
        vals = [x]
    for v in vals:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            continue
        d = re.sub(r"\D", "", str(v))
        if len(d) >= 8:
            out.add(d[-11:])
    return out


def pdate(s):
    """TED CSV dates: 'dd-MON-yy' in 2012-2016 files, 'dd/mm/yy' from 2017 on."""
    a = pd.to_datetime(s, format="%d-%b-%y", errors="coerce")
    b = pd.to_datetime(s, format="%d/%m/%y", errors="coerce")
    return a.fillna(b)


def read_legacy():
    cols = ["ID_NOTICE_CAN", "YEAR", "DT_DISPATCH", "CANCELLED", "CAE_NAME", "CAE_TOWN", "CAE_TYPE", "CPV",
            "ADDITIONAL_CPVS", "TITLE", "ID_LOT_AWARDED", "INFO_ON_NON_AWARD", "WIN_NAME", "WIN_NATIONALID",
            "DT_AWARD", "ISO_COUNTRY_CODE", "TYPE_OF_CONTRACT"]
    fr = []
    for y in range(2012, 2024):
        d = pd.read_parquet(ZD / f"tedcsv/can_{y}.parquet", columns=cols)
        d = d[d.ISO_COUNTRY_CODE == "IT"]
        d["cpv"] = d.CPV.fillna("")
        d["addc"] = d.ADDITIONAL_CPVS.fillna("")
        d = d[d.cpv.str.match(r"^(9051|90500000)") | d.addc.str.contains(r"90511[0-4]00")]
        fr.append(d)
    d = pd.concat(fr, ignore_index=True)
    d = d[d.CANCELLED != "1"]
    return d


def read_eforms():
    rows = []
    files = sorted(glob.glob(str(ZD / "eforms_api/*.jsonl"))) + sorted(glob.glob(str(ZD / "eforms_2026/*.jsonl")))
    for f in files:
        with open(f) as fh:
            for line in fh:
                r = json.loads(line)
                if "ITA" not in str(r.get("organisation-country-buyer")):
                    continue
                cp = [str(c) for c in (r.get("classification-cpv") or [])] + [str(c) for c in (r.get("BT-262-Lot") or [])]
                if not any(re.match(r"^(9051|90500000)", c) for c in cp):
                    continue
                rows.append((f, r, cp))
    return rows


def first_lang(v):
    if isinstance(v, dict):
        for lang in ("ita", "eng"):
            if v.get(lang):
                return v[lang][0]
        for vv in v.values():
            if vv:
                return vv[0]
    return None


def build_events(A, E):
    dic, sig_of_ent = build_name_dictionary(A, E)
    DIC_FOR_BARE.update({k_: 1 for k_ in dic})
    L = read_legacy()
    # ---- legacy rows -> notice-level records
    L["awd"] = pdate(L.DT_AWARD)
    L["dsp"] = pdate(L.DT_DISPATCH)
    fy = L.YEAR.astype(int)
    use_awd = L.awd.notna() & (L.awd.dt.year.between(fy - 3, fy))
    L["date"] = np.where(use_awd, L.awd, L.dsp)
    L["date"] = pd.to_datetime(L["date"])
    L["core"] = L.cpv.str.match(CPV_CORE_RX) | L.addc.str.contains(r"90511[0-4]00")
    ti = L.TITLE.fillna("")
    L["title_collect"] = ti.str.contains(COLLECT_POS_RX) & (~ti.str.contains(COLLECT_NEG_RX) | ti.str.contains(COLLECT_KEEP_RX))
    L["collection_S1"] = L.core
    L["collection_S2"] = L.core | (L.cpv.str.match(r"^9051|^90500000") & L.title_collect)
    legacy_all = L.copy()
    L = L[L.cpv.str.match(r"^(9051|90500000)") | L.core]
    RES["awards_9051_all_italy_by_year"] = {
        "legacy_notices_with_main_or_additional_CPV_9051": {int(y): int(n) for y, n in
                                                          L.groupby(L.date.dt.year).ID_NOTICE_CAN.nunique().items()}}
    # one record per notice x buyer: winners union over lots, title concatenated
    def agg_notice(g):
        wins = set()
        ids = set()
        for w, i in zip(g.WIN_NAME, g.WIN_NATIONALID):
            wins |= norm_winner_members(w)
            ids |= norm_ids(i)
        return pd.Series({
            "buyer": g.CAE_NAME.iloc[0], "town": g.CAE_TOWN.iloc[0], "caetype": g.CAE_TYPE.iloc[0],
            "title": " | ".join(sorted(set(g.TITLE.dropna()))), "date": g.date.min(),
            "S1": bool(g.collection_S1.any()), "S2": bool(g.collection_S2.any()), "cpv": g.cpv.iloc[0],
            "winners": frozenset(wins), "wids": frozenset(ids), "n_rows": len(g),
            "nonaward": bool(g.INFO_ON_NON_AWARD.notna().all() and g.WIN_NAME.isna().all()),
            "src": "ted_csv_legacy", "dur_m": np.nan})
    N1 = L.groupby("ID_NOTICE_CAN").apply(agg_notice, include_groups=False).reset_index().rename(columns={"ID_NOTICE_CAN": "nid"})
    # ---- eForms
    rows = read_eforms()
    ef = []
    for f, r, cp in rows:
        if "can" not in str(r.get("notice-type", "")):
            continue
        res = r.get("BT-142-LotResult") or []
        if res and all(x != "selec-w" for x in res):
            continue  # no winner selected
        bn = first_lang(r.get("buyer-name"))
        wn = first_lang(r.get("winner-name"))
        core = any(CPV_CORE_RX.match(c) for c in cp)
        dur = np.nan
        for x in (r.get("BT-36-Lot") or []):
            if isinstance(x, dict) and x.get("value"):
                try:
                    v = float(x["value"])
                    u = x.get("unit", "")
                    dur = v if u == "MONTH" else v * 12 if u == "YEAR" else v / 30.44 if u == "DAY" else v * 12 / 52 if u == "WEEK" else np.nan
                except ValueError:
                    pass
                break
        ef.append({"nid": "EF" + str(r.get("publication-number")) + "|" + "/".join(r.get("BT-137-Lot") or []),
                   "buyer": bn, "town": None, "caetype": ",".join(r.get("buyer-legal-type") or []),
                   "title": "", "date": pd.to_datetime(str(r.get("dispatch-date"))[:10], errors="coerce"),
                   "S1": core, "S2": core, "cpv": cp[0], "winners": frozenset(norm_winner_members(wn)),
                   "wids": frozenset(norm_ids(r.get("winner-identifier"))), "n_rows": 1, "nonaward": False,
                   "src": "eforms", "dur_m": dur, "f": f})
    EF = pd.DataFrame(ef)
    # one record per publication x lot already; collapse lots of the same notice into one notice record
    EF["pub"] = EF.nid.str.split("|").str[0]
    def agg_ef(g):
        w = frozenset().union(*g.winners)
        i = frozenset().union(*g.wids)
        r = g.iloc[0].copy()
        r["winners"] = w
        r["wids"] = i
        r["S1"] = bool(g.S1.any())
        r["S2"] = bool(g.S2.any())
        r["dur_m"] = g.dur_m.max()
        r["n_rows"] = len(g)
        return r
    EF = EF.groupby("pub").apply(agg_ef, include_groups=False).reset_index()
    EF = EF.drop(columns=["f", "nid"], errors="ignore").rename(columns={"pub": "nid"})
    N = pd.concat([N1, EF], ignore_index=True)
    n_nodate = int(N.date.isna().sum())
    N = N[N.date.notna()].copy()
    N["year"] = N.date.dt.year
    # ---- funnel
    fun = {}
    fun["notices_cpv_9051_main_or_additional_90511_by_year"] = {int(k): int(v) for k, v in N.groupby("year").nid.nunique().items()}
    fun["notices_total"] = int(len(N))
    fun["notices_dropped_no_valid_date"] = n_nodate
    for lab in ("S1", "S2"):
        s = N[N[lab]]
        fun[f"{lab}_notices_by_year"] = {int(k): int(v) for k, v in s.groupby("year").nid.nunique().items()}
        fun[f"{lab}_notices_total"] = int(len(s))
    fun["definitions"] = {"S1": "main or additional CPV in 90511000-90511400 (refuse collection)",
                          "S2": "S1 plus main CPV 9051xxxx/90500000 whose title matches collection words and is not a treatment/disposal title "
                                "(titles exist for ~70% of legacy notices; eForms extracts carry no title, so eForms S2 = S1)"}
    # ---- buyer classification and mapping (S2 only)
    S = N[N.S2].copy()
    cls, ents, tiers, reasons, nonm = [], [], [], [], []
    for b, t, ti_ in zip(S.buyer, S.town, S.title):
        if not isinstance(b, str) or not b.strip():
            cls.append("no_buyer_name"); ents.append(None); tiers.append(None); reasons.append("empty"); continue
        town = t if isinstance(t, str) and t.strip() else None
        c, pl = classify_buyer(b, ti_)
        if c == "municipality_candidate":
            e, tier, why = resolve_municipality(pl, town, dic, sig_of_ent)
            cls.append(c if e is not None else "municipality_candidate_unresolved")
            ents.append(e); tiers.append(tier); reasons.append(why)
        else:
            cls.append(c); ents.append(None); tiers.append(None); reasons.append(c)
    S["bclass"] = cls
    S["ent"] = ents
    S["tier"] = tiers
    S["why"] = reasons
    # analysis set: name AND town agree (legacy); eForms extracts carry no town, so name + local-authority legal type
    S["analysis_ok"] = (S.tier == "A_name_and_town_agree") | ((S.tier == "B_name_only") & (S.src == "eforms") &
                                                              S.caetype.fillna("").str.contains(r"\b(?:la|ra)\b"))
    fun["S2_mapped_analysis_set_name_and_town_or_eforms_name_plus_local_authority_type"] = int((S.ent.notna() & S.analysis_ok).sum())
    fun["S2_mapped_excluded_from_analysis_set_single_field_only"] = int((S.ent.notna() & ~S.analysis_ok).sum())
    fun["S2_buyer_classes"] = dict(Counter(cls))
    fun["S2_unresolved_reasons"] = dict(Counter(r for r, c in zip(reasons, cls) if c == "municipality_candidate_unresolved"))
    fun["S2_mapped_to_exactly_one_municipality"] = int(S.ent.notna().sum())
    fun["S2_mapped_tierA_name_and_town"] = int((S.tier == "A_name_and_town_agree").sum())
    fun["S2_mapped_tierB_name_only"] = int((S.tier == "B_name_only").sum())
    fun["S2_mapped_by_source"] = S[S.ent.notna()].groupby("src").size().to_dict()
    fun["S1_mapped_to_exactly_one_municipality"] = int((S.ent.notna() & S.S1).sum())
    fun["S2_mapped_by_year"] = {int(k): int(v) for k, v in S[S.ent.notna()].groupby("year").size().items()}
    # buyers flagged multi-municipality / intermediary (not assigned)
    fun["S2_notices_flagged_not_assigned_multi_or_non_municipal"] = int(S.bclass.str.startswith(("flag", "nonmuni")).sum())
    RES["funnel"] = fun
    return S


def operator_changes(S, min_gap_days=365):
    """Per entity: ordered mapped awards; first award; operator-change awards (winner sets disjoint from previous award's)."""
    M = S[S.ent.notna() & S.analysis_ok].copy()
    M = M.sort_values(["ent", "date", "nid"]).reset_index(drop=True)
    first_year, change_year, change_year_nogap = {}, {}, {}
    n_awards = M.groupby("ent").size()
    comparable_pairs = 0
    changes_any = 0
    changes_gap = 0
    same_pairs_gap = 0
    for ent, g in M.groupby("ent"):
        first_year[ent] = int(g.date.iloc[0].year)
        prev = None
        for _, r in g.iterrows():
            if prev is not None and r.winners and prev.winners:
                comparable_pairs += 1
                same = bool(r.winners & prev.winners) or bool(r.wids & prev.wids)
                gap = (r.date - prev.date).days
                if not same:
                    changes_any += 1
                    change_year_nogap.setdefault(ent, int(r.date.year))
                    if gap >= min_gap_days:
                        changes_gap += 1
                        change_year.setdefault(ent, int(r.date.year))
                elif gap >= min_gap_days:
                    same_pairs_gap += 1
            if r.winners:
                prev = r
    out = {"mapped_awards_single_municipality": int(len(M)),
           "distinct_municipalities_with_>=1_award": int(M.ent.nunique()),
           "distinct_municipalities_with_>=2_awards": int((n_awards >= 2).sum()),
           "awards_with_comparable_previous_winner": comparable_pairs,
           "operator_change_awards_any_gap": changes_any,
           "operator_change_awards_gap>=365d": changes_gap,
           "municipalities_with_>=1_operator_change_any_gap": len(change_year_nogap),
           "municipalities_with_>=1_operator_change_gap>=365d": len(change_year),
           "award_pairs_same_operator_gap>=365d": same_pairs_gap,
           "awards_with_missing_or_placeholder_winner": int((M.winners.map(len) == 0).sum())}
    return M, first_year, change_year, change_year_nogap, out


# ------------------------------------------------------------------------------------------ guard + selection
def apply_guard(panel, first_year):
    """Hard guard: outcome columns NaN at/after first award year of matched entities."""
    P = panel.copy()
    F = P.ent.map(first_year)
    late = F.notna() & (P.year >= F)
    for c in ("share_head", "share_harm", "resid_kg_pc", "total_kg_pc"):
        P.loc[late, c] = np.nan
    P["F"] = F
    return P


def selection(P, matched_ents, pop2012):
    ents = P[(P.year == 2012) & ~P.unresolved].ent.unique()
    s12 = P[(P.year == 2012) & ~P.unresolved].set_index("ent")
    out = {}
    allm = pd.DataFrame({"ent": ents}).set_index("ent")
    allm["pop12"] = pop2012.reindex(allm.index)
    allm["macro"] = s12.macro.reindex(allm.index)
    allm["share12"] = s12.share_head.reindex(allm.index)  # guard already NaN for matched with F<=2012
    allm["matched"] = allm.index.isin(matched_ents)
    def summ(g):
        return {"n": int(len(g)), "median_pop2012": float(g.pop12.median()), "mean_pop2012": float(g.pop12.mean()),
                "share_pop_ge_10000": float((g.pop12 >= 10000).mean()),
                "pct_North": float((g.macro == "North").mean() * 100), "pct_Centre": float((g.macro == "Centre").mean() * 100),
                "pct_South": float((g.macro == "South").mean() * 100),
                "n_with_2012_share": int(g.share12.notna().sum()), "mean_share2012": float(g.share12.mean()),
                "median_share2012": float(g.share12.median())}
    out["all_municipalities"] = summ(allm)
    out["matched_single_municipality_award"] = summ(allm[allm.matched])
    out["never_matched"] = summ(allm[~allm.matched])
    # pop-weighted national check is not needed; also compare within-region mean share
    m = allm[allm.matched & allm.share12.notna()]
    n_ = allm[~allm.matched & allm.share12.notna()]
    out["share2012_diff_matched_minus_never_points"] = float(m.share12.mean() - n_.share12.mean()) if len(m) and len(n_) else None
    # within macro-region difference
    wd = {}
    for r in ("North", "Centre", "South"):
        a = allm[(allm.macro == r) & allm.matched & allm.share12.notna()].share12
        b = allm[(allm.macro == r) & ~allm.matched & allm.share12.notna()].share12
        wd[r] = {"n_matched": int(len(a)), "mean_matched": float(a.mean()) if len(a) else None,
                 "mean_never": float(b.mean()) if len(b) else None}
    out["within_macro_region_share2012"] = wd
    return out


# ------------------------------------------------------------------------------------------ step 4: placebo engine
def twfe_beta(y, x, u, g, iters=300, tol=1e-9):
    """FWL: residualise y and x on unit and group (region x year) FE by alternating projections; return beta."""
    nu = u.max() + 1
    ng = g.max() + 1
    cu = np.bincount(u, minlength=nu).astype(float)
    cg = np.bincount(g, minlength=ng).astype(float)
    cu[cu == 0] = 1
    cg[cg == 0] = 1
    out = []
    for v in (y, x):
        v = v.astype(float).copy()
        for _ in range(iters):
            v0 = v.copy()
            v -= (np.bincount(u, v, nu) / cu)[u]
            v -= (np.bincount(g, v, ng) / cg)[g]
            if np.max(np.abs(v - v0)) < tol:
                break
        out.append(v)
    ry, rx = out
    den = float((rx * rx).sum())
    return float((rx * ry).sum() / den) if den > 1e-12 else np.nan


class Placebo:
    """Placebo event-study on guarded data. Allowed obs: matched entity years <= F-2; never-matched all years."""

    def __init__(self, P, outcome, first_year, pop_dec):
        ents = sorted(P.ent[~P.unresolved].unique())
        self.ents = ents
        idx = {e: i for i, e in enumerate(ents)}
        self.idx = idx
        U, T = len(ents), len(YEARS)
        Y = np.full((U, T), np.nan)
        for e, yr, v in zip(P.ent, P.year, P[outcome]):
            if e in idx and not np.isnan(v):
                Y[idx[e], yr - YEARS[0]] = v
        self.Fv = np.array([first_year.get(e, 0) for e in ents])  # 0 = never matched
        yrs = np.array(YEARS)
        allowed = np.where(self.Fv[:, None] > 0, yrs[None, :] <= (self.Fv[:, None] - 2), True)
        # defence in depth: an observation at or after F-1 must already be NaN or is removed here
        Y = np.where(allowed, Y, np.nan)
        assert np.all(np.isnan(Y[(self.Fv[:, None] > 0) & (yrs[None, :] >= self.Fv[:, None] - 1)]))
        self.Y = Y
        self.V = ~np.isnan(Y)
        reg = P.drop_duplicates("ent").set_index("ent").reg.reindex(ents)
        self.reg = pd.Categorical(reg).codes
        self.never = self.Fv == 0
        self.dec = np.array([pop_dec.get(e, -1) for e in ents])
        self.T = T
        # feasibility of placebo year d (index) per unit: >=1 valid pre obs and >=1 valid post obs (d+1..d+3)
        cs = np.cumsum(self.V, axis=1)
        self.feas = np.zeros((U, T), bool)
        for di in range(T):
            pre = cs[:, di - 1] if di >= 1 else np.zeros(U)
            hi = min(di + 3, T - 1)
            post = (cs[:, hi] - cs[:, di]) if di + 1 <= T - 1 else np.zeros(U)
            self.feas[:, di] = (pre > 0) & (post > 0)

    def _fit(self, treated_units, d_idx):
        """Build sample for given pseudo-treated units with placebo year indices; return beta."""
        U, T = self.V.shape
        tmat = np.arange(T)[None, :]
        dvec = np.full(U, -99)
        dvec[treated_units] = d_idx
        is_t = dvec >= 0
        rel = tmat - dvec[:, None]
        keep = self.V.copy()
        keep &= ~(is_t[:, None] & ((rel == 0) | (rel > 3)))
        post = (is_t[:, None] & (rel >= 1) & (rel <= 3)).astype(float)
        ui, ti = np.nonzero(keep)
        u = ui
        g = self.reg[ui] * T + ti
        _, u = np.unique(u, return_inverse=True)
        _, g = np.unique(g, return_inverse=True)
        return twfe_beta(self.Y[ui, ti], post[ui, ti], u, g), int(is_t.sum())

    def run(self, true_units, true_years, scenario, seed, n_draws=N_DRAWS):
        """true_units: indices of units that are really treated; true_years: their true event years.
        scenario 'P1': pseudo-treated = the same units, dates drawn from true-year distribution restricted to feasible dates.
        scenario 'P2': pseudo-treated = never-matched units size-matched (population decile) to the true units, dates drawn from the
                       true-year distribution."""
        rng = np.random.default_rng(seed)
        T = self.T
        w = np.zeros(T)
        for y in true_years:
            if YEARS[0] <= y <= YEARS[-1]:
                w[y - YEARS[0]] += 1
        w /= w.sum()
        betas, ntr = [], []
        pool_by_dec = {d: np.where(self.never & (self.dec == d))[0] for d in np.unique(self.dec)}
        for _ in range(n_draws):
            if scenario == "P1":
                feas = self.feas[true_units] & (w[None, :] > 0)
                p = feas * w[None, :]
                ok = p.sum(1) > 0
                units = np.array(true_units)[ok]
                p = p[ok] / p[ok].sum(1, keepdims=True)
                cum = p.cumsum(1)
                r = rng.random(len(units))[:, None]
                d_idx = (r > cum).sum(1)
            else:
                chosen = []
                kd = Counter(self.dec[true_units].tolist())
                for d, k in kd.items():
                    pool = pool_by_dec.get(d, np.array([], int))
                    if len(pool):
                        chosen.extend(rng.permutation(pool)[:k].tolist())
                units = np.array(chosen, dtype=int)
                dr = rng.choice(T, size=len(units), p=w)
                ok = self.feas[units, dr]
                units, d_idx = units[ok], dr[ok]
            if len(units) < 3:
                continue
            b, n = self._fit(units, d_idx)
            if not np.isnan(b):
                betas.append(b)
                ntr.append(n)
        betas = np.array(betas)
        lo, hi = np.percentile(betas, [2.5, 97.5])
        return {"n_draws_ok": int(len(betas)), "p2.5": float(lo), "p97.5": float(hi), "half_width": float((hi - lo) / 2), "half_width_about_zero": float(max(abs(lo), abs(hi))),
                "median": float(np.median(betas)), "sd": float(betas.std()),
                "n_pseudo_treated_mean": float(np.mean(ntr)), "n_pseudo_treated_min": int(np.min(ntr)),
                "n_pseudo_treated_max": int(np.max(ntr))}


# ------------------------------------------------------------------------------------------ main
PLS, TRUE = {}, {}


def _worker(task):
    oc, st, scen, nd, sd = task
    tu, ty = TRUE[oc][st]
    return PLS[oc].run(tu, ty, scen, sd, n_draws=nd)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    panel, A, E = build_panel()
    # --- events (uses names/codes only; no outcomes)
    S = build_events(A, E)
    unres = set(panel[panel.unresolved].ent)
    M, first_year, change_year, change_year_nogap, ev = operator_changes(S)
    # drop mapped entities that are unresolved code-change entities (cannot be followed in the panel)
    ev["mapped_to_unresolved_code_change_entity_dropped"] = int(M.ent.isin(unres).sum())
    M = M[~M.ent.isin(unres)]
    first_year = {e: y for e, y in first_year.items() if e not in unres}
    change_year = {e: y for e, y in change_year.items() if e not in unres}
    in_panel = set(panel.ent)
    ev["mapped_entities_not_in_ispra_panel"] = int(sum(1 for e in first_year if e not in in_panel))
    # contract start / duration availability
    ev["contract_start_year"] = "not in legacy TED CSV nor in the eForms extracts on disk (no BT-536); award year (DT_AWARD, else dispatch) used as proxy"
    dm = M.dur_m.dropna()
    ev["duration_months_available_n"] = int(len(dm))
    ev["duration_months_median"] = float(dm.median()) if len(dm) else None
    ev["duration_months_quartiles"] = [float(x) for x in dm.quantile([.25, .75])] if len(dm) else None
    ev["first_award_year_distribution_mapped_municipalities"] = {int(k): int(v) for k, v in pd.Series(first_year).value_counts().sort_index().items()}
    ev["operator_change_year_distribution_gap365"] = {int(k): int(v) for k, v in pd.Series(change_year).value_counts().sort_index().items()}
    ev["tierA_only_municipalities_with_>=1_award"] = int(M[M.tier == "A_name_and_town_agree"].ent.nunique())
    ev["by_source_mapped_awards"] = M.groupby("src").size().to_dict()
    RES["events"] = ev
    # municipalities with a mapped award in the outcome-usable set
    matched = set(first_year)
    # --- 2012 population from ISPRA (not an outcome) for deciles and selection
    pop2012 = panel[panel.year == 2012].set_index("ent").pop_all
    P = apply_guard(panel, first_year)
    RES["guard"] = {"outcome_values_set_to_NaN_at_or_after_first_award": int(((P.F.notna()) & (P.year >= P.F) & panel.share_head.notna()).sum()),
                    "note": "counted only for audit; these values are not read afterwards"}
    # --- step 3: selection (pre-period only)
    RES["selection"] = selection(P, matched, pop2012)
    # --- step 4: placebo
    base = P[~P.unresolved]
    pop_dec = pd.qcut(pop2012.rank(method="first"), 10, labels=False).to_dict()
    ev_elig = {e: y for e, y in first_year.items() if 2012 <= y <= 2023}
    chg_elig = {e: y for e, y in change_year.items() if 2013 <= y <= 2023}
    global PLS, TRUE
    PLS, TRUE = {}, {}
    out = {}
    tasks = []
    for oc in ("share_harm", "share_head", "resid_kg_pc"):
        pl = Placebo(base, oc, first_year, pop_dec)
        idx = pl.idx
        have = {e: y for e, y in ev_elig.items() if e in idx and pl.V[idx[e]].any()}  # >=1 valid pre-period obs
        have_c = {e: y for e, y in chg_elig.items() if e in idx and pl.V[idx[e]].any() and e in first_year}
        ta = np.array([idx[e] for e in have])
        tb = np.array([idx[e] for e in have_c])
        PLS[oc] = pl
        TRUE[oc] = {"a": (ta, list(have.values())), "b": (tb, list(have_c.values()))}
        out[oc] = {"n_true_events_a_with_valid_pre_obs": len(have), "n_true_events_b_with_valid_pre_obs": len(have_c),
                   "n_a_feasible_for_any_placebo_date_P1": int(pl.feas[ta].any(1).sum()),
                   "n_b_feasible_for_any_placebo_date_P1": int(pl.feas[tb].any(1).sum())}
        sets = ("a", "b") if oc == "share_harm" else ("a",)
        for st in sets:
            for scen in ("P1", "P2"):
                tasks.append((oc, st, scen, N_DRAWS if oc == "share_harm" else 200, SEED if st == "a" else SEED + 1000))
    import multiprocessing as mp
    with mp.get_context("fork").Pool(4) as pool:
        results = pool.map(_worker, tasks)
    names = {"a": "a_all_single_municipality_first_awards", "b": "b_operator_change_only"}
    for (oc, st, scen, nd, sd), r in zip(tasks, results):
        out[oc].setdefault(names[st], {})[{"P1": "P1_same_matched_units_dates_feasible_pre_period",
                                           "P2": "P2_size_matched_never_matched_units_true_calendar"}[scen]] = r
    # sensitivity: harmonised share, 2016-2024 only (post-DM-2016 block) is not possible for the pre-period design when
    # most matched municipalities have first awards before 2018; recorded as a limitation, not run.
    RES["placebo"] = out
    # gate arithmetic
    gate = {}
    pa = out["share_harm"]["a_all_single_municipality_first_awards"]
    pb = out["share_harm"]["b_operator_change_only"]
    for nm, p in (("a", pa), ("b", pb)):
        r1 = p["P1_same_matched_units_dates_feasible_pre_period"]
        r2 = p["P2_size_matched_never_matched_units_true_calendar"]
        hw = max(r1["half_width"], r2["half_width"])
        hz = max(r1["half_width_about_zero"], r2["half_width_about_zero"])
        gate[nm] = {"half_width_range_over_2_P1": r1["half_width"], "half_width_range_over_2_P2": r2["half_width"],
                    "placebo_median_P1": r1["median"], "placebo_median_P2": r2["median"],
                    "half_width_about_zero_P1": r1["half_width_about_zero"], "half_width_about_zero_P2": r2["half_width_about_zero"],
                    "effect_points": EFFECT,
                    "ratio_effect_over_half_width_max_of_P1_P2": EFFECT / hw, "ratio_P1": EFFECT / r1["half_width"],
                    "ratio_P2": EFFECT / r2["half_width"],
                    "ratio_effect_over_half_width_about_zero_max_of_P1_P2": EFFECT / hz,
                    "n_pseudo_treated_P1_mean": r1["n_pseudo_treated_mean"], "n_pseudo_treated_P2_mean": r2["n_pseudo_treated_mean"]}
    RES["gate"] = gate
    RES["meta"] = {"seed": SEED, "n_draws": N_DRAWS, "estimator": "TWFE: municipality FE + region(20) x year FE, post = 1..3 years after "
                   "date, placebo year and years >3 after dropped for pseudo-treated; coefficient on post only",
                   "outcome": "separate-collection share, harmonised (excl. C&D and street-sweeping recovery), points",
                   "real_effect_computed": False}
    with open(OUT, "w") as fh:
        json.dump(RES, fh, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps({"events": RES["events"], "gate": RES["gate"], "selection": RES["selection"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
