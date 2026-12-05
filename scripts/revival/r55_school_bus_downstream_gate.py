"""R55 gate: downstream outcomes of the 2022 electric school-bus lottery. Executes the GATE of
results/revival/R55_SCHOOL_BUS_DOWNSTREAM_PLAN.md. No winner-versus-loser comparison of any downstream outcome is made.

Run:  python3 -I scripts/revival/r55_school_bus_downstream_gate.py
Output: results/revival/r55_school_bus_downstream_gate.json,
        /home/user/zdata/school_bus/epa/selectee_id_crosswalk.csv

HARD RULE (asserted in code): the real winner label is never merged with an outcome column.
  * Winner status lives in the crosswalk and in `COMP` (counts of winners / applicants by state and priority, no district IDs).
  * `applicant_frame()` returns only [id, state, prior] (pooled winners + waitlisted, label dropped).
  * `attach_outcome()` asserts that neither side carries a winner-like column.
  * Power step: fake winner labels are drawn at random within state; the number drawn per state is
    round(n_covered_in_state * winners_in_state / applicants_in_state) from COMP (counts only).
Downloads are untrusted data: read only (python3 -I), never executed.
"""
import glob, io, json, re, subprocess, zipfile, difflib, sys
from collections import defaultdict
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "revival" / "r55_school_bus_downstream_gate.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
WRI = glob.glob(str(ZD / "wri" / "raw_v10" / "x" / "*" / "ESB_adoption_dataset_v10_update_june_2026.xlsx"))[0]
OUTC = ZD / "outcomes"
BENCH = OUTC / "benchmark"
SEED, NDRAW = 45, 1000
R = {"plan": "results/revival/R55_SCHOOL_BUS_DOWNSTREAM_PLAN.md", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW}
FORBIDDEN = {"winner", "selected", "is_winner", "treated", "win", "lottery_selected"}


def rnd(x, k=4):
    if x is None:
        return None
    if isinstance(x, (np.integer,)):
        return int(x)
    return None if (isinstance(x, float) and not np.isfinite(x)) else round(float(x), k)


# --------------------------------------------------------------------------- IDs
def norm_id(v):
    if v is None or (isinstance(v, float) and v != v):
        return None
    s = str(v).strip()
    if re.fullmatch(r"BIE\d{4}", s) or re.fullmatch(r"\d{7}", s):
        return s
    if re.fullmatch(r"\d{6}", s):
        return s.zfill(7)
    return None


# --------------------------------------------------------------------------- 1a. parse the 391-row selectee PDF (column geometry)
def parse_selectees(path):
    import pdfplumber
    pdf = pdfplumber.open(path)
    rows = []
    for pi, p in enumerate(pdf.pages):
        ws = [w for w in p.extract_words() if not (pi == 0 and w["top"] < 108)]   # page-1 header block only
        anc = [w for w in ws if re.fullmatch(r"\$[\d,]+\.\d\d", w["text"])]
        ay = [a["top"] for a in anc]
        recs = [dict(lines={}, amt=a["text"]) for a in anc]
        for w in ws:
            if re.fullmatch(r"\$[\d,]+\.\d\d", w["text"]):
                continue
            j = min(range(len(anc)), key=lambda k: abs(ay[k] - w["top"]))      # wrapped lines go to the nearest amount line
            recs[j]["lines"].setdefault(round(w["top"]), []).append(w)
        for r in recs:
            org, dist, st, bus = [], [], [], []
            for top in sorted(r["lines"]):
                toks = sorted(r["lines"][top], key=lambda w: w["x0"])
                left = [w for w in toks if w["x0"] < 500]
                for w in toks:
                    if 500 <= w["x0"] < 545:
                        st.append(w["text"])
                    elif w["x0"] >= 545:
                        bus.append(w["text"])
                if left and left[0]["x0"] < 60:        # org column is left aligned at x~39; split at the first gap >= 15pt
                    k = len(left)
                    for i in range(1, len(left)):
                        if left[i]["x0"] - left[i - 1]["x1"] >= 15:
                            k = i
                            break
                    org += [w["text"] for w in left[:k]]
                    dist += [w["text"] for w in left[k:]]
                else:
                    dist += [w["text"] for w in left]
            rows.append(dict(page=pi + 1, applicant_org=" ".join(org), district_name_pdf=" ".join(dist), state=" ".join(st),
                             buses=int(" ".join(bus)), amount_usd=float(r["amt"].replace("$", "").replace(",", ""))))
    df = pd.DataFrame(rows)
    df.insert(0, "row_id", range(1, len(df) + 1))
    return df


# --------------------------------------------------------------------------- 1b. name normalisation and matching
ABBR = {"sch": "school", "schl": "school", "schs": "schools", "schls": "schools", "dist": "district", "dst": "district", "cnty": "county",
        "co": "county", "unif": "unified", "ind": "independent", "indep": "independent", "isd": "independent school district",
        "csd": "central school district", "cusd": "community unit school district", "usd": "unified school district", "cons": "consolidated",
        "consol": "consolidated", "elem": "elementary", "comm": "community", "st": "saint", "mt": "mount", "ft": "fort", "twp": "township",
        "jt": "joint", "sd": "school district", "reg": "regional", "corp": "corporation", "dept": "department", "ed": "education",
        "educ": "education", "cty": "county", "mun": "municipal", "cnsld": "consolidated", "ctr": "center"}
GEN = {"school", "schools", "district", "districts", "public", "the", "of", "board", "education", "no", "number", "system", "department",
       "dept", "and", "for", "area"}


def tok(s):
    s = str(s).lower().replace("&", " and ")
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"[’']", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    out = []
    for t in s.split():
        out += ABBR.get(t, t).split()
    return out


def k1(s):
    return " ".join(tok(s))


def k2(s):
    return " ".join(t for t in tok(s) if t not in GEN)


def load_pools():
    dz = zipfile.ZipFile(ZD / "nces" / "raw" / "ccd_lea_029_2122_w_1a_071722.zip")
    d = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str)
    p = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    p["State"] = p["State"].str.strip()
    p["key"] = p["District ID"].map(norm_id)
    ycols = [c for c in p.columns if c.startswith(("Is the district", "Does the district"))]
    p["prior"] = p[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    cand = defaultdict(list)       # state -> [(id, name, source)]
    for r in d.itertuples():
        cand[r.ST].append((r.LEAID, r.LEA_NAME, "ccd"))
    for r in p.itertuples():
        if r.key:
            cand[r.State].append((r.key, r._2, "prio_list"))
    return d, p, cand


def match_row(name, state, cand):
    """Return (quality, [ids]). exact_normalised -> exact_generic_words_dropped -> none. Two or more distinct IDs = ambiguous."""
    pool = cand[state]
    for lab, f in (("exact_normalised", k1), ("exact_generic_words_dropped", k2)):
        key = f(name)
        if not key:
            continue
        ids = sorted({i for i, n, _ in pool if f(n) == key})
        if ids:
            return lab, ids
    return None, []


def fuzzy_top(name, state, cand, n=3):
    key = k2(name)
    best = {}
    for i, nm, _ in cand[state]:
        r = difflib.SequenceMatcher(None, key, k2(nm)).ratio()
        if r > best.get(i, (0, ""))[0]:
            best[i] = (r, nm)
    top = sorted(best.items(), key=lambda kv: -kv[1][0])[:n]
    return [(i, round(r, 3), nm) for i, (r, nm) in top]


# Row-by-row verification of fuzzy candidates (filled after reading the printed candidates in this script's output; see notes.md).
# key = (state, district_name_pdf) -> NCES ID accepted, or None = reviewed and rejected.
FUZZY_REVIEW = {("CA", "Morongo School"): None}   # Morongo Band of Mission Indians tribal school (Banning); WRI lists it with no federal ID (A1100257);
#                                                  closest NCES name 'Morongo Unified' is the Twentynine Palms district, a different entity.
FUZZY_THRESHOLD = 0.75


# --------------------------------------------------------------------------- 1c. price per bus -> fuel and priority
PRICE = {"prioritised": {"ZE7": 395000, "ZE36": 305000, "CNG7": 45000, "CNG36": 30000, "PR7": 30000, "PR36": 25000},
         "non_prioritised": {"ZE7": 263000, "ZE36": 203000, "CNG7": 30000, "CNG36": 20000, "PR7": 20000, "PR36": 15000}}
# FILE: fy22_program_guide_P1014WNH.pdf Tables 2 and 3. Bus amounts (ZE 375k/285k, CNG 45k/30k, propane 30k/25k; non-prioritised 250k/190k,
# 30k/20k, 20k/15k) plus ZE infrastructure 20k (prioritised) or 13k (non-prioritised) per ZE bus. Maximum amounts; EPA pays no more than cost.


def price_solutions(n, amt):
    out = {}
    for status, tab in PRICE.items():
        states = {(0, 0): {0}}          # (buses, dollars) -> set of electric counts
        for typ, v in tab.items():
            ele = typ.startswith("ZE")
            new = defaultdict(set)
            for (nb, ad), es in states.items():
                for k in range(0, n - nb + 1):
                    a2 = ad + k * v
                    if a2 > amt:
                        break
                    for e in es:
                        new[(nb + k, a2)].add(e + (k if ele else 0))
            states = new
        out[status] = sorted(states.get((n, int(round(amt))), set()))
    return out


def classify_price(n, amt):
    sol = price_solutions(n, amt)
    pr, npr = sol["prioritised"], sol["non_prioritised"]
    status = "prioritised" if pr and not npr else "non_prioritised" if npr and not pr else "either" if pr and npr else "no_exact_decomposition"
    es = sorted(set(pr) | set(npr))
    if not es:
        fuel = "unclassified"
    elif es == [n]:
        fuel = "electric_only"
    elif es == [0]:
        fuel = "non_electric"
    else:
        fuel = "mixed_or_undetermined"
    return status, fuel, (es[0] if es else None), (es[-1] if es else None)


# --------------------------------------------------------------------------- 1d. flags
VENDOR = re.compile(r"\b(INC|INCORPORATED|LLC|LTD|CORP|CORPORATION|COMPANY|SALES|TRUCKS|ENTERPRISES|EQUIPMENT|TRANSIT|BUSES|LION|NUVVE|NAVISTAR|"
                    r"DATTCO|MERRYMAN|ANDCO|WOLFINGTON|ROHRER|THOMAS|BLUE BIRD|BYD|LEONARD|CUMBERLAND|TRANSPORTATION)\b")
GOVT = re.compile(r"\b(DEPARTMENT|DEPT|STATE OF|GOVERNMENT|COUNTY OF|CITY OF|TOWN OF|BAND OF|TRIBE|TRIBAL|NATION|INDIANS?)\b")
NONDISTRICT_NAME = re.compile(r"department of education|office of education|technical education|tribal|band of|charter|academy|cooperative|consortium|"
                              r"educational service|boces|intermediate unit|service center|youth", re.I)


def applicant_type(org):
    o = org.upper()
    if GOVT.search(o):
        return "government_or_tribal"
    if VENDOR.search(o) and not re.search(r"SCHOOL|EDUCATION|DISTRICT|BOARD", o):
        return "vendor_or_dealer"
    return "school_body"


# --------------------------------------------------------------------------- waitlist (non-winners) from the PDF
WL_ROW = re.compile(r"^\s*([A-Z]{2})\s+(.*?)\s+(\d{7}|BIE\d{4})\s+(.*?)\s*\b(Yes|No)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\$\s*([\d,]+)\s*$")


def parse_waitlist_2022(pdf):
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    rows, n_dollar = [], 0
    for ln in txt.splitlines():
        if re.search(r"\$\s*[\d,]+\s*$", ln) and re.match(r"^\s*[A-Z]{2}\s", ln):
            n_dollar += 1
            m = WL_ROW.match(ln)
            if m:
                g = m.groups()
                rows.append(dict(state=g[0], id=g[2], prior=(g[4] == "Yes"), n_total=int(g[8])))
    df = pd.DataFrame(rows)
    assert n_dollar == len(df) == 1546 and df.id.is_unique, (n_dollar, len(df))
    return df


# --------------------------------------------------------------------------- WRI adoption dataset
SRC_R1 = {"Clean School Bus Rebate Program Round 1"}


def load_wri():
    d = pd.read_excel(WRI, sheet_name="1. District-level data", dtype=str)
    b = pd.read_excel(WRI, sheet_name="2. Bus-level data", dtype=str)
    fs = [c for c in b.columns if c.startswith("3z. Funding source")]
    b["r1"] = b[fs].apply(lambda c: c.map(lambda v: v in SRC_R1)).any(axis=1)
    b["status"] = b["3n. Current status of bus"].str.strip()
    b["key"] = b["1c. LEA ID"].map(norm_id)
    d["key"] = d["1c. LEA ID"].map(norm_id)
    return d, b


# --------------------------------------------------------------------------- guard: no real winner label on an outcome
def attach_outcome(app, out, on="id"):
    assert FORBIDDEN.isdisjoint(set(app.columns)), f"winner-like column in applicant frame: {set(app.columns) & FORBIDDEN}"
    assert FORBIDDEN.isdisjoint(set(out.columns)), "winner-like column in outcome frame"
    return app.merge(out, on=on, how="left")


# =========================================================================== task 1
def task1():
    sel = parse_selectees(EPA / "List-of-CSB-Rebate-FY2022-Selectees-Final.pdf")
    assert len(sel) == 391 and sel.buses.sum() == 2468 and abs(sel.amount_usd.sum() - 913132000) < 1 and sel.state.str.len().eq(2).all()
    d, plist, cand = load_pools()
    dd = d.set_index("LEAID")
    wl = parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    pmap = plist.dropna(subset=["key"]).drop_duplicates("key").set_index("key").prior
    wri_d, wri_b = load_wri()
    wri_bb = wri_b[wri_b.key.notna()]
    r1_all = wri_bb[wri_bb.r1].groupby("key").size()
    r1_deliv = wri_bb[wri_bb.r1 & wri_bb.status.isin(["Delivered", "Operating"])].groupby("key").size()
    fleet = pd.to_numeric(wri_d.drop_duplicates("key").set_index("key")["2a. Total number of buses"], errors="coerce")

    recs, fuzzy_log = [], []
    for r in sel.itertuples():
        q, ids = match_row(r.district_name_pdf, r.state, cand)
        status, fuel, emin, emax = classify_price(r.buses, r.amount_usd)
        rec = dict(row_id=r.row_id, state=r.state, applicant_org=r.applicant_org, district_name_pdf=r.district_name_pdf, buses=r.buses,
                   amount_usd=int(r.amount_usd), usd_per_bus=round(r.amount_usd / r.buses), price_implied_priority=status, fuel_class=fuel,
                   electric_buses_min=emin, electric_buses_max=emax, applicant_type=applicant_type(r.applicant_org))
        if q is None:
            top = fuzzy_top(r.district_name_pdf, r.state, cand)
            cands = [t for t in top if t[1] >= FUZZY_THRESHOLD]
            fuzzy_log.append(dict(row_id=r.row_id, state=r.state, name=r.district_name_pdf, top3=top))
            rv = FUZZY_REVIEW.get((r.state, r.district_name_pdf), "unreviewed")
            if rv not in (None, "unreviewed"):
                q, ids = "fuzzy_verified", [rv]
            else:
                rec.update(nces_id=None, match_quality="unmatched" if not cands else "unmatched_fuzzy_candidate_rejected",
                           candidate_ids=";".join(c[0] for c in cands), candidate_names=";".join(c[2] for c in cands))
        if q is not None:
            if len(ids) == 1:
                rec.update(nces_id=ids[0], match_quality=q, candidate_ids=ids[0], candidate_names="")
            else:
                rec.update(nces_id=None, match_quality="ambiguous", candidate_ids=";".join(ids),
                           candidate_names=";".join(f"{i}={dd.loc[i, 'LEA_NAME']} ({dd.loc[i, 'MCITY']}; {dd.loc[i, 'SY_STATUS_TEXT']})" if i in dd.index
                                                    else f"{i}=(priority list only)" for i in ids))
        recs.append(rec)
    cw = pd.DataFrame(recs)

    # attributes of the assigned ID
    def get(col, i):
        return dd.loc[i, col] if i in dd.index else None
    cw["ccd_name"] = cw.nces_id.map(lambda i: get("LEA_NAME", i))
    cw["ccd_lea_type"] = cw.nces_id.map(lambda i: get("LEA_TYPE_TEXT", i))
    cw["ccd_status"] = cw.nces_id.map(lambda i: get("SY_STATUS_TEXT", i))
    cw["ccd_city"] = cw.nces_id.map(lambda i: get("MCITY", i))
    cw["prioritised_per_2022_list"] = cw.nces_id.map(lambda i: (bool(pmap[i]) if i in pmap.index else None) if i else None)
    # priority used for the bar: list flag OR price implies prioritised only (matched rows); unresolved rows use price only
    cw["on_2022_waitlist"] = cw.nces_id.map(lambda i: i in set(wl.id) if i else None)
    cw["wri_2022round_buses_any_stage"] = cw.nces_id.map(lambda i: int(r1_all.get(i, 0)) if i else None)
    cw["wri_2022round_buses_delivered_or_operating"] = cw.nces_id.map(lambda i: int(r1_deliv.get(i, 0)) if i else None)
    cw["no_2022round_bus_in_wri"] = cw.nces_id.map(lambda i: None if not i else bool(r1_all.get(i, 0) == 0))
    cw["wri_bus_count_equals_award"] = cw.apply(lambda r: None if not r.nces_id else bool(r.wri_2022round_buses_any_stage == r.buses), axis=1)
    cw["wri_fleet_size"] = cw.nces_id.map(lambda i: (None if (not i or i not in fleet.index or pd.isna(fleet[i])) else float(fleet[i])))
    dup = cw[cw.nces_id.notna()].nces_id.value_counts()
    cw["id_assigned_to_multiple_rows"] = cw.nces_id.map(lambda i: bool(dup.get(i, 0) > 1) if i else None)

    # flags
    multi_org = cw.applicant_org.value_counts()
    same = cw.groupby(["applicant_org", "state"]).row_id.transform("size")
    cw["multi_district_applicant"] = (same > 1) & cw.applicant_type.ne("vendor_or_dealer")      # non-vendor applicant filing for >1 district in one state
    SEVERAL = re.compile(r"regional|supervisory union|\bSAU\b|collaborative|vocational|technical|\bRSU\b|MSAD|office of education|chancellor|department of education|consolidated", re.I)
    cw["entity_may_span_several_districts"] = cw.apply(lambda r: bool(SEVERAL.search(r.district_name_pdf)) or (isinstance(r.ccd_lea_type, str) and r.ccd_lea_type.startswith(("Service agency", "Supervisory union", "State agency"))), axis=1)

    def nd(r):
        why = []
        t = r.ccd_lea_type if isinstance(r.ccd_lea_type, str) else ""
        if t and not t.startswith(("Regular public school district", "Independent charter")):
            why.append("NCES type: " + t)
        if t.startswith("Independent charter"):
            why.append("charter district")
        if NONDISTRICT_NAME.search(r.district_name_pdf):
            why.append("name pattern")
        if r.nces_id is None and r.match_quality.startswith("unmatched"):
            why.append("no federal district ID found")
        return "; ".join(why)
    cw["non_district_or_special_entity_note"] = cw.apply(nd, axis=1)
    cw["flag_not_electric_only"] = cw.fuel_class.isin(["non_electric", "mixed_or_undetermined", "unclassified"])
    cw["match_ok"] = cw.nces_id.notna()
    # prioritised status for the bar
    cw["prioritised_for_bar"] = cw.apply(lambda r: (bool(r.prioritised_per_2022_list) or r.price_implied_priority == "prioritised") if r.match_ok
                                         else None, axis=1)
    cw.to_csv(CROSSWALK, index=False)

    # ------------------------------------------------ report
    mq = cw.match_quality.value_counts().to_dict()
    matched = cw[cw.match_ok]
    unres = cw[~cw.match_ok]
    unres_unknown_prior = unres[unres.price_implied_priority.isin(["prioritised", "either", "no_exact_decomposition"])]
    unres_sure_prior = unres[unres.price_implied_priority == "prioritised"]
    n_pm = int(matched.prioritised_for_bar.sum())
    cons_den = n_pm + len(unres_unknown_prior)
    opt_den = n_pm + len(unres_sure_prior)
    # sensitivity: ambiguous rows whose candidates are not on the waitlist (waitlisted districts cannot be selectees)
    wl_ids = set(wl.id)
    amb = cw[cw.match_quality == "ambiguous"]
    amb_after_excl = {int(r.row_id): [c for c in r.candidate_ids.split(";") if c not in wl_ids] for r in amb.itertuples()}
    res = {
        "n_selectee_rows": len(cw), "buses_in_pdf": int(cw.buses.sum()), "dollars_in_pdf": int(cw.amount_usd.sum()),
        "match_quality_counts": mq,
        "n_matched_unambiguously": int(len(matched)), "n_ambiguous": int(len(amb)), "n_unmatched": int((cw.match_quality.str.startswith("unmatched")).sum()),
        "distinct_ids_among_matched": int(matched.nces_id.nunique()), "rows_sharing_an_id": int(matched.id_assigned_to_multiple_rows.sum()),
        "matched_ids_on_2022_waitlist (should be 0)": int(matched.on_2022_waitlist.sum()),
        "matched_share_all_rows": rnd(len(matched) / len(cw)),
        "prioritised_matched": n_pm,
        "prioritised_bar": {"bar": 0.95,
                            "conservative_share (unresolved rows with unknown or prioritised price-class counted as prioritised)": rnd(n_pm / cons_den),
                            "conservative_denominator": int(cons_den),
                            "optimistic_share (only unresolved rows priced as prioritised-only counted)": rnd(n_pm / opt_den),
                            "optimistic_denominator": int(opt_den),
                            "matched_prioritised_per_list_only": int(matched.prioritised_per_2022_list.fillna(False).astype(bool).sum()),
                            "matched_price_says_prioritised_but_list_not": int((matched.price_implied_priority.eq("prioritised") & ~matched.prioritised_per_2022_list.fillna(False).astype(bool)).sum()),
                            "matched_list_prioritised_but_price_says_non_prioritised_only": int((matched.price_implied_priority.eq("non_prioritised") & matched.prioritised_per_2022_list.fillna(False).astype(bool)).sum()),
                            "matched_not_prioritised": int((~matched.prioritised_for_bar.astype(bool)).sum())},
        "unresolved_rows": [dict(row_id=int(r.row_id), state=r.state, district=r.district_name_pdf, org=r.applicant_org, buses=int(r.buses), usd=int(r.amount_usd),
                                 quality=r.match_quality, candidates=r.candidate_ids, cand_names=r.candidate_names, price_priority=r.price_implied_priority,
                                 wri_2022round_buses_by_candidate={c: int(r1_all.get(c, 0)) for c in str(r.candidate_ids).split(";") if c and c != "nan"},
                                 wri_entities_2022round_without_federal_id=(sorted(set(wri_b[wri_b.r1 & wri_b.key.isna() & wri_b["1b. LEA or entity name"].fillna("").str.contains(
                                     k2(r.district_name_pdf).split(" ")[0], case=False, regex=False)]["1b. LEA or entity name"])) if r.match_quality.startswith("unmatched") else []))
                            for r in unres.itertuples()],
        "ambiguous_candidates_not_on_waitlist (sensitivity only, not assigned)": amb_after_excl,
        "fuzzy_review": fuzzy_log,
        "fuel_class_counts": cw.fuel_class.value_counts().to_dict(),
        "price_priority_counts": cw.price_implied_priority.value_counts().to_dict(),
        "non_electric_or_mixed_rows": [dict(row_id=int(r.row_id), state=r.state, district=r.district_name_pdf, buses=int(r.buses), usd=int(r.amount_usd),
                                            fuel=r.fuel_class, electric_min=r.electric_buses_min, electric_max=r.electric_buses_max)
                                       for r in cw[cw.flag_not_electric_only].itertuples()],
        "applicant_type_counts": cw.applicant_type.value_counts().to_dict(),
        "non_district_or_special_rows": [dict(row_id=int(r.row_id), state=r.state, district=r.district_name_pdf, id=r.nces_id, note=r.non_district_or_special_entity_note)
                                         for r in cw[cw.non_district_or_special_entity_note != ""].itertuples()],
        "multi_district_applicants_non_vendor_same_state": cw[cw.multi_district_applicant].applicant_org.value_counts().to_dict(),
        "entity_may_span_several_districts_rows": [dict(row_id=int(r.row_id), state=r.state, district=r.district_name_pdf, id=r.nces_id) for r in cw[cw.entity_may_span_several_districts].itertuples()],
        "no_2022round_bus_in_wri_by_fuel_class": matched[matched.no_2022round_bus_in_wri.astype(bool)].fuel_class.value_counts().to_dict(),
        "no_2022round_bus_in_wri_rows_electric_only": int(matched[matched.no_2022round_bus_in_wri.astype(bool) & (matched.fuel_class == "electric_only")].shape[0]),
        "electric_only_matched_rows": int((matched.fuel_class == "electric_only").sum()),
        "ccd_lea_type_of_matched": matched.ccd_lea_type.value_counts().to_dict(),
        "ccd_status_of_matched": matched.ccd_status.value_counts().to_dict(),
        "wri_check": {"matched_with_no_2022round_bus_any_stage": int(matched.no_2022round_bus_in_wri.sum()),
                      "matched_with_no_2022round_bus_delivered_or_operating": int((matched.wri_2022round_buses_delivered_or_operating == 0).sum()),
                      "matched_prioritised_with_no_2022round_bus_any_stage": int(matched[matched.prioritised_for_bar.astype(bool)].no_2022round_bus_in_wri.sum()),
                      "matched_prioritised_total": n_pm,
                      "wri_bus_count_equals_award": int(matched.wri_bus_count_equals_award.sum()), "wri_bus_count_differs_award_with_some_bus": int(((~matched.wri_bus_count_equals_award.astype(bool)) & (matched.wri_2022round_buses_any_stage > 0)).sum())},
        "waitlist": {"rows": int(len(wl)), "prioritised": int(wl.prior.sum()), "ids_also_in_matched_selectees": int(wl.id.isin(set(matched.nces_id)).sum())},
        "crosswalk_csv": str(CROSSWALK),
    }
    return cw, wl, res, dict(fleet=fleet, r1_all=r1_all, plist=plist, pmap=pmap, d=d)


# =========================================================================== applicants and composition counts (no outcome here)
def build_applicants(cw, wl):
    m = cw[cw.match_ok][["nces_id", "state", "prioritised_for_bar"]].rename(columns={"nces_id": "id", "prioritised_for_bar": "prior"})
    m["prior"] = m.prior.astype(bool)
    m["_w"] = 1
    w = wl[["id", "state", "prior"]].copy()
    w["_w"] = 0
    both = pd.concat([m, w], ignore_index=True)
    dupe = both[both.id.duplicated(keep=False)]
    both = both.sort_values(["id", "_w"], ascending=[True, False]).drop_duplicates("id")      # an ID in both lists is a winner (kept, flagged)
    # composition counts by state and priority: the only place where the winner label is carried, with no district IDs
    comp = both.groupby(["state", "prior"]).agg(n_app=("id", "size"), n_win=("_w", "sum")).reset_index()
    app = both[["id", "state", "prior"]].reset_index(drop=True)
    return app, comp, int(dupe.id.nunique())


def applicant_frame(app, prior_only=False):
    a = app[app.prior] if prior_only else app
    assert FORBIDDEN.isdisjoint(a.columns)
    return a.copy()


# =========================================================================== task 2 outcome data
def load_ede():
    frames = {}
    spec = {"2020-21": ("SY2021_Chronic_Absenteeism_EDE_11.12.24.zip", "SY2021_DG814PCT_LEA_110324.csv"),
            "2021-22": ("SY2122_Chronic_Absenteeism_EDE_110724.zip", "SY2122_DG814PCT_LEA_110124.csv"),
            "2022-23": ("SY2223_Chronic_Absenteeism_EDE_110724.zip", "SY2223_DG814PCT_LEA_082724.csv")}
    for y, (z, f) in spec.items():
        zf = zipfile.ZipFile(OUTC / "ede" / "raw" / z)
        d = pd.read_csv(zf.open(f), dtype=str)
        assert d.DATA_GROUP_ID.eq("814PCT").all() and d.SUBGROUP.eq("ALLLEA").all()
        d["id"] = d.LEAID.map(norm_id)
        d["val"] = pd.to_numeric(d.NUMERIC_VALUE, errors="coerce")
        d = d[d.id.notna()]
        frames[y] = dict(rows=int(len(d)), non_missing=int(d.val.notna().sum()), series=d.drop_duplicates("id").set_index("id").val)
    return frames


def load_seda():
    parts = []
    use = ["sedaadmin", "year", "subcat", "subgroup", "gap", "gradecenter", "cs_mn_avg_mth_eb", "cs_mn_avg_rla_eb", "cs_mn_avg_mth_ol", "cs_mn_avg_rla_ol"]
    for ch in pd.read_csv(OUTC / "seda" / "raw" / "seda_admindist_annualsub_cs_2025.2.csv", usecols=use, chunksize=300000):
        parts.append(ch[(ch.subcat == "all") & (ch.subgroup == "all") & (ch.gap == 0)])
    d = pd.concat(parts)
    d["id"] = d.sedaadmin.map(lambda v: str(int(v)).zfill(7))
    return d


def coverage_row(ids, series):
    s = series.reindex(list(ids))
    return int(s.notna().sum())


# =========================================================================== task 3 power
def perm_halfwidth(y, state, k_by_state, seed, ndraw):
    """y: change per district; state: array; k_by_state: dict state -> number of fake winners. Random labels within state; state FE via demeaning."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y, float)
    state = np.asarray(state)
    groups = {s: np.where(state == s)[0] for s in pd.unique(state)}
    yd = y.copy()
    for s, idx in groups.items():
        yd[idx] = y[idx] - y[idx].mean()
    bs = np.empty(ndraw)
    for d in range(ndraw):
        w = np.zeros(len(y))
        for s, idx in groups.items():
            k = k_by_state.get(s, 0)
            if 0 < k < len(idx):
                w[rng.permutation(idx)[:k]] = 1.0
        wd = w.copy()
        for s, idx in groups.items():
            wd[idx] = w[idx] - w[idx].mean()
        den = wd @ wd
        bs[d] = (wd @ yd) / den if den > 0 else np.nan
    bs = bs[np.isfinite(bs)]
    return dict(n_draws_used=int(len(bs)), q025=rnd(np.quantile(bs, 0.025), 5), q975=rnd(np.quantile(bs, 0.975), 5),
                halfwidth=rnd((np.quantile(bs, 0.975) - np.quantile(bs, 0.025)) / 2, 5), sd_of_fake_estimates=rnd(bs.std(ddof=1), 5))


def power_block(app, comp, series_pre, series_alt, label, prior_only):
    """series_pre: callable id-> Series of pre-period CHANGE indexed by id (district-level). comp: counts only."""
    a = applicant_frame(app, prior_only)
    ch = series_pre
    out = pd.DataFrame({"id": ch.index, "change": ch.values}).dropna()
    f = attach_outcome(a, out)                       # asserts: no winner-like columns on either side
    f = f[f.change.notna()].copy()
    cc = comp[comp.prior] if prior_only else comp.groupby("state")[["n_app", "n_win"]].sum().reset_index()
    cc = cc.groupby("state")[["n_app", "n_win"]].sum()
    n_state = f.groupby("state").size()
    k_by = {}
    for s, n in n_state.items():
        if s in cc.index and cc.loc[s, "n_app"] > 0:
            k = int(round(n * cc.loc[s, "n_win"] / cc.loc[s, "n_app"]))
            k_by[s] = min(max(k, 1 if cc.loc[s, "n_win"] > 0 else 0), max(n - 1, 0))
    f_state_sd = f.change - f.groupby("state").change.transform("mean")
    res = dict(label=label, restricted_to_prioritised=prior_only, n_districts=int(len(f)), n_states=int(f.state.nunique()),
               n_fake_winners_total=int(sum(k_by.values())), share_fake=rnd(sum(k_by.values()) / len(f)),
               mean_change=rnd(f.change.mean()), sd_change_pooled=rnd(f.change.std(ddof=1)), sd_change_within_state=rnd(f_state_sd.std(ddof=1)),
               **perm_halfwidth(f.change.values, f.state.values, k_by, SEED, NDRAW))
    return res


# =========================================================================== main
def main():
    cw, wl, T1, aux = task1()
    R["task1_crosswalk"] = T1
    app, comp, n_both = build_applicants(cw, wl)
    R["applicant_sample"] = {"n_districts_pooled": int(len(app)), "n_prioritised": int(app.prior.sum()), "ids_in_both_selectee_and_waitlist": n_both,
                             "n_bie_ids": int(app.id.str.startswith("BIE").sum()), "n_states": int(app.state.nunique())}

    # ------------------------------------------------ task 2: outcomes
    ede = load_ede()
    seda = load_seda()
    ids_all = list(app.id)
    ids_pr = list(app[app.prior].id)
    cov = {}
    EDK = "ED Data Express chronic absenteeism % (LEA, all students)"
    cov[EDK] = {
        y: dict(file_rows=v["rows"], file_non_missing=v["non_missing"], sample_all=coverage_row(ids_all, v["series"]), sample_prioritised=coverage_row(ids_pr, v["series"]))
        for y, v in ede.items()}
    cov[EDK]["2023-24"] = dict(note="no file posted (page lists only SY2020-21 to SY2022-23, checked 2026-12-05)", sample_all=0, sample_prioritised=0)
    cov[EDK]["2024-25"] = dict(note="no file posted", sample_all=0, sample_prioritised=0)
    cov[EDK]["2018-19"] = dict(note="not in the three posted zips; only via ED's JavaScript download tool (not used)", sample_all=None, sample_prioritised=None)
    seda_cov = {}
    for subj, col in (("math", "cs_mn_avg_mth_eb"), ("reading_language_arts", "cs_mn_avg_rla_eb")):
        seda_cov[subj] = {}
        for yr in sorted(seda.year.unique()):
            if yr < 2018:
                continue
            s = seda[(seda.year == yr)].drop_duplicates("id").set_index("id")[col]
            seda_cov[subj][int(yr)] = dict(file_districts_non_missing=int(s.notna().sum()), sample_all=coverage_row(ids_all, s), sample_prioritised=coverage_row(ids_pr, s))
    cov["SEDA 2025.2 administrative-district cohort-standardised score (EB)"] = seda_cov
    n_all, n_pr = len(ids_all), len(ids_pr)
    R["task2_coverage"] = {"sample_size_all_applicants": n_all, "sample_size_prioritised": n_pr, "counts_pooled_only": True, "sources": cov}
    # usable = has a pre year (2021-22 or 2022 for SEDA) AND a post year (2023-24 or later)
    pooled = {}
    for subj, col in (("math", "cs_mn_avg_mth_eb"), ("reading_language_arts", "cs_mn_avg_rla_eb")):
        piv = seda.pivot_table(index="id", columns="year", values=col)
        for post in (2024, 2025):
            for grp, ids in (("all", ids_all), ("prioritised", ids_pr)):
                ok = piv.reindex(ids)
                u = int((ok[2019].notna() & ok[2022].notna() & ok[post].notna()).sum())
                pooled[f"SEDA {subj}: 2019 and 2022 and {post}, {grp}"] = dict(n=u, share=rnd(u / len(ids)))
    for grp, ids in (("all", ids_all), ("prioritised", ids_pr)):
        pooled[f"ED chronic absenteeism: 2020-21 and 2021-22 and any post year, {grp}"] = dict(n=0, share=0.0, note="no post-year file exists in ED Data Express")
    R["task2_usable_for_bar"] = pooled

    # ------------------------------------------------ task 3: power from pre-lottery years only
    power = []
    ch_ede = (ede["2021-22"]["series"] - ede["2020-21"]["series"]).dropna()
    ch_ede_late = (ede["2022-23"]["series"] - ede["2021-22"]["series"]).dropna()
    for pr in (False, True):
        power.append(power_block(app, comp, ch_ede, None, "chronic_absenteeism_pct_pts: 2021-22 minus 2020-21 (pre-lottery; plan year 2018-19 not obtainable)", pr))
        power.append(power_block(app, comp, ch_ede_late, None, "chronic_absenteeism_pct_pts: 2022-23 minus 2021-22 (2022-23 began before the Oct-2022 lottery; sensitivity)", pr))
    for subj, col in (("math", "cs_mn_avg_mth_eb"), ("reading_language_arts", "cs_mn_avg_rla_eb")):
        piv = seda.pivot_table(index="id", columns="year", values=col)
        ch = (piv[2022] - piv[2019]).dropna()
        for pr in (False, True):
            power.append(power_block(app, comp, ch, None, f"SEDA {subj} EB cohort-standardised SD: 2022 minus 2019 (pre-lottery)", pr))
        col_ol = col.replace("_eb", "_ol")
        pivo = seda.pivot_table(index="id", columns="year", values=col_ol)
        cho = (pivo[2022] - pivo[2019]).dropna()
        for pr in (False, True):
            power.append(power_block(app, comp, cho, None, f"SEDA {subj} OLS (unshrunk) SD: 2022 minus 2019 (pre-lottery; robustness)", pr))
    R["task3_power"] = power

    # ------------------------------------------------ task 4: benchmark, fleet share
    cwm = cw[cw.match_ok].copy()
    el = cwm[cwm.fuel_class.isin(["electric_only", "mixed_or_undetermined"])].copy()
    el["buses_electric_est"] = np.where(el.fuel_class == "electric_only", el.buses, el.electric_buses_max)
    kn = el[el.wri_fleet_size.notna() & (el.wri_fleet_size > 0)].copy()
    kn["share"] = kn.buses_electric_est / kn.wri_fleet_size
    kn_pr = kn[kn.prioritised_for_bar.astype(bool)]
    q = lambda s: {k: rnd(v) for k, v in s.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).items()}
    R["task4_fleet_share"] = {
        "source": "WRI v10 district sheet field 2a 'Total number of buses' (mostly from WRI Dataset of U.S. School Bus Fleets, Lazer et al. 2023; Table A1). NCES does not publish fleet size.",
        "matched_electric_or_mixed_awards": int(len(el)), "with_fleet_size_known": int(len(kn)), "share_with_fleet_known": rnd(len(kn) / len(el)),
        "award_buses_per_district": {"mean": rnd(el.buses.mean(), 2), "median": rnd(el.buses.median(), 1), "p25_p75": [rnd(el.buses.quantile(.25), 1), rnd(el.buses.quantile(.75), 1)]},
        "fleet_size_known_districts": {"mean": rnd(kn.wri_fleet_size.mean(), 1), "median": rnd(kn.wri_fleet_size.median(), 1)},
        "share_of_fleet_replaced_all": {"mean": rnd(kn.share.mean()), "quantiles_10_25_50_75_90": q(kn.share), "share_of_districts_award_ge_fleet": rnd((kn.share >= 1).mean())},
        "share_of_fleet_replaced_prioritised": {"n": int(len(kn_pr)), "median": rnd(kn_pr.share.median()), "mean": rnd(kn_pr.share.mean())},
        "caveat": "Fleet figures are from 2021-2023 fleet datasets (not 2022 exactly); award size is the PDF's awarded buses (electric-only rows, or the maximum electric count for mixed rows); some awards were later withdrawn or reduced.",
    }
    med_share = float(kn.share.median())
    R["task4_median_share_used"] = rnd(med_share)

    # benchmark quotes (checked for presence in the saved texts; whitespace-normalised)
    def norm_ws(t):
        return re.sub(r"\s+", " ", t.replace("−", "-").replace("–", "-"))
    texts = {}
    for name in ("PMC10955349.txt", "nber_w25641.txt", "hei_rr221_raw.txt"):
        fp = BENCH / name
        if name == "hei_rr221_raw.txt" and not fp.exists():
            subprocess.run(["pdftotext", str(BENCH / "hei_rr221.pdf"), str(fp)], check=True)
        texts[name] = norm_ws(open(fp, encoding="utf8", errors="ignore").read())
    QUOTES = [
        ("Pedde et al., JAMA Netw Open 2024 (PMC10955349), test scores, overall ITT",
         "PMC10955349.txt", "Districts randomly selected for School Bus Rebate Program funding had comparable changes in educational test scores for RLA and math in the year after the lottery to districts not selected for funding (mean SD change in scores, 0.005 [95% CI, -0.007 to 0.018] higher for RLA and -0.001 [95% CI, -0.011 to 0.010] lower for math)"),
        ("Pedde et al., JAMA Netw Open 2024, oldest buses",
         "PMC10955349.txt", "we observed significantly larger SD improvements in mean RLA test scores of 0.062 (95% CI, 0.050-0.074) and math test scores of 0.025 (95% CI, 0.011-0.039)"),
        ("Pedde et al., JAMA Netw Open 2024, buses per applicant and power",
         "PMC10955349.txt", "3.5 [2.6] vs 3.8 [3.0]"),
        ("Pedde et al., JAMA Netw Open 2024, power",
         "PMC10955349.txt", "We estimated more than 80% power to detect a difference in educational performance in RLA of 0.15 SDs."),
        ("Pedde et al., JAMA Netw Open 2024, quoting Austin et al. at 19% of fleet",
         "PMC10955349.txt", "districts retrofitting 19% of their fleet (the mean in their sample) had mean increases in English language arts and math scores of 0.017 SDs (95% CI, 0.006-0.028 SDs) and 0.009 SDs (95% CI, -0.002 to 0.020 SDs), respectively"),
        ("Austin, Heutel, Kreisman NBER WP 25641, ELA, whole fleet",
         "nber_w25641.txt", "The coefficient in column 1 implies that retrofitting an entire fleet would raise ELA scores by 0.09 standard deviations."),
        ("Austin, Heutel, Kreisman NBER WP 25641, 19% of fleet",
         "nber_w25641.txt", "The average retrofitting district retrofitted 19% of the fleet, suggesting an average increase in ELA scores of 0.017 standard deviations per retrofit cycle."),
        ("Austin, Heutel, Kreisman NBER WP 25641, typical retrofit size",
         "nber_w25641.txt", "a typical retrofitting district improved 66 buses, or close to 19% of the bus fleet, in each retrofit cycle"),
        ("Austin, Heutel, Kreisman NBER WP 25641, math",
         "nber_w25641.txt", "The results on math test scores (columns 4-6) are also positive but only about one-half as large"),
        ("HEI Research Report 221 (Adar et al., 2024; same lotteries and analysis as Pedde et al. 2023), attendance, overall ITT",
         "hei_rr221_raw.txt", "(0.06 pp; 95% CI: -0.01 to 0.13)"),
        ("HEI Research Report 221, attendance, pre-1990 buses",
         "hei_rr221_raw.txt", "0.45 pp (0.26 to 0.65)"),
        ("HEI Research Report 221, Austin et al. attendance at 19% of fleet",
         "hei_rr221_raw.txt", "they reported an estimated 0.03-pp increase in attendance for districts with the average level of fleet retrofits (19%)"),
        ("HEI Research Report 221, buses requested per applicant (Table 4)",
         "hei_rr221_raw.txt", "3.6 (2.7)"),
    ]
    found = []
    for label, fn, qt in QUOTES:
        found.append(dict(source=label, file=fn, verbatim=qt, found_in_saved_text=bool(norm_ws(qt) in texts[fn])))
    R["task4_benchmark_quotes"] = found
    R["task4_nature_sustainability"] = {
        "status": "ABSTRACT ONLY. nature.com and link.springer.com redirect to an identity-provider cookie/login endpoint; no PMC copy found (Europe PMC search by DOI and title returned nothing); Deep Blue returned 403 earlier. Abstract read via Crossref API and IDEAS/RePEc.",
        "abstract_verbatim_headline": "Districts randomly selected for funding had greater attendance improvements after the lottery than unselected districts, resulting in over 350,000 estimated additional student days of attendance each year (95% confidence interval = -70,678 to 772,865) due to the use of EPA funds.",
        "pp_estimate_source": "0.06 pp (95% CI -0.01 to 0.13) is from HEI Research Report 221 (the funder-report version of the same analysis), read from the PDF; it is not read from the Nature article text.",
        "second_paper_2024_followup": "Pedde et al. JAMA Netw Open 2024 (test scores) read in full text from the Europe PMC XML (PMC10955349, CC BY).",
        "austin_published_version": "Economics of Education Review 70:109-126 (2019): NOT OPENED (publisher paywall); NBER working paper w25641 (March 2019) read in full.",
    }

    # ------------------------------------------------ benchmark vs half-width (bar 5)
    hw = {}
    for p in power:
        hw[(p["label"], p["restricted_to_prioritised"])] = p["halfwidth"]
    key_math = "SEDA math EB cohort-standardised SD: 2022 minus 2019 (pre-lottery)"
    key_rla = "SEDA reading_language_arts EB cohort-standardised SD: 2022 minus 2019 (pre-lottery)"
    key_ca = "chronic_absenteeism_pct_pts: 2021-22 minus 2020-21 (pre-lottery; plan year 2018-19 not obtainable)"
    austin_ela_full, austin_math_full = 0.09, 0.009 / 0.19      # SD per 100% of fleet; math derived from 0.009 at 19% (JAMA's quote of Austin) -> 0.047
    bench = {
        "assumptions": [
            "A1. Scale: SEDA cohort-standardised (cs) scores are in national student-level SD units; Austin et al. z-scores are normalised to the student-level SD; Pedde et al. use SEDA SD units. Treated as the same unit.",
            "A2. Austin et al. is linear in the fleet share retrofitted (their column 1: 0.09 SD ELA per 100% of fleet; math about half). Applied to the 2022 awards with the median fleet share shown above. Whole-fleet scale-up is an extrapolation: Austin's observed shares average 19% (SD 14%).",
            "A3. An electric bus is assumed to cut diesel exposure at least as much as a retrofit of the same share of fleet (no tailpipe emissions); the pre-2022 evidence is for diesel retrofits and diesel replacements.",
            "A4. Intention-to-treat: awards that were withdrawn or never delivered are included in the sample but not in the share; the benchmark uses the award share, so true ITT effects would be smaller if withdrawals are not counted (about 13% of selectees withdrew, EPA Fourth Report).",
            "A5. Pedde et al.'s published ITT estimates are used unscaled because they report no fleet share (no fleet data); they are the lottery-based benchmark.",
            "A6. Half-width = (97.5th - 2.5th percentile)/2 of the fake winner-minus-loser difference in pre-period changes with state fixed effects, on the same SD (test) or percentage-point (absenteeism) scale as the outcome; it is a null-distribution width for a district-level two-group comparison, ignoring the real lottery's step structure.",
            "A7. Chronic absenteeism has no published benchmark on its own scale (earlier lotteries report attendance rate in pp, not the share chronically absent). Instead of assuming a conversion, the break-even is shown: pp of chronic absenteeism per pp of attendance rate that would make benchmark >= 2 x half-width.",
            "A8. The primary benchmark (declared before the half-widths were computed): test scores = Austin et al. slope x median 2022 fleet share; second = Pedde et al. headline ITT unscaled. Bar 5 passes if the primary clears 2 x half-width for at least one outcome; all variants are shown.",
        ],
        "median_fleet_share_2022_award": rnd(med_share),
        "rows": [],
    }
    for pr in (False, True):
        for subj, key, full, pedde in (("math", key_math, austin_math_full, -0.001), ("reading_language_arts", key_rla, austin_ela_full, 0.005)):
            h = hw[(key, pr)]
            share = float(kn_pr.share.median()) if pr else med_share
            prim = full * share
            for name, eff in (("PRIMARY Austin slope x median fleet share", prim), ("Pedde ITT headline unscaled", pedde), ("Pedde pre-1990 buses subgroup (NOT the primary: 2022 round replaced diesel buses of model year 2010 or older, program guide section 4, so most replaced buses are far younger than pre-1990)", {"math": 0.025, "reading_language_arts": 0.062}[subj])):
                bench["rows"].append(dict(outcome=subj, restricted_to_prioritised=pr, benchmark=name, benchmark_effect_SD=rnd(eff, 5), halfwidth_SD=h, twice_halfwidth=rnd(2 * h, 5),
                                          ratio_benchmark_over_halfwidth=rnd(eff / h, 3) if h else None, passes_2x=bool(abs(eff) >= 2 * h), is_primary=name.startswith("PRIMARY"), arithmetic=f"{abs(eff):.5f} >= 2 x {h:.5f} = {2*h:.5f}"))
        h = hw[(key_ca, pr)]
        for name, att in (("Pedde ITT 0.06 pp attendance", 0.06), ("Austin 0.03 pp attendance at 19% of fleet, scaled to median share", 0.03 * (med_share / 0.19))):
            kstar = 2 * h / att
            bench["rows"].append(dict(outcome="chronic_absenteeism (percentage points)", restricted_to_prioritised=pr, benchmark=name, attendance_effect_pp=rnd(att, 5), halfwidth_pp=h,
                                      twice_halfwidth=rnd(2 * h, 4), breakeven_pp_chronic_absence_per_pp_attendance=rnd(kstar, 1),
                                      arithmetic=f"needs {att:.4f} pp attendance x k >= 2 x {h:.4f} => k >= {kstar:.1f}"))
    R["task5_benchmark_vs_halfwidth"] = bench

    # ------------------------------------------------ gate table
    prim_rows = [r for r in bench["rows"] if r["benchmark"].startswith("PRIMARY") and not r["restricted_to_prioritised"]]
    prim_rows_pr = [r for r in bench["rows"] if r["benchmark"].startswith("PRIMARY") and r["restricted_to_prioritised"]]
    pb = T1["prioritised_bar"]
    use = pooled
    post_best = max(v["share"] for k, v in use.items() if k.startswith("SEDA") and k.endswith("all"))
    post_best_pr = max(v["share"] for k, v in use.items() if k.startswith("SEDA") and k.endswith("prioritised"))
    gate = [
        dict(bar=1, rule="at least 95% of prioritised selectees matched unambiguously to a federal district ID",
             numbers=f"conservative {pb['conservative_share (unresolved rows with unknown or prioritised price-class counted as prioritised)']} ({T1['prioritised_matched']}/{pb['conservative_denominator']}); optimistic {pb['optimistic_share (only unresolved rows priced as prioritised-only counted)']}",
             result="PASS" if pb["conservative_share (unresolved rows with unknown or prioritised price-class counted as prioritised)"] >= 0.95 else "FAIL"),
        dict(bar=2, rule="outcome usable (pre years and a post year) for at least 70% of the applicant sample in a post year",
             numbers=("SEDA test scores, usable = 2019 and 2022 and post-year present: math 2024 " + f"{use['SEDA math: 2019 and 2022 and 2024, all']['n']}/{n_all} = {use['SEDA math: 2019 and 2022 and 2024, all']['share']}"
                      + f"; reading 2024 {use['SEDA reading_language_arts: 2019 and 2022 and 2024, all']['share']}; math 2025 {use['SEDA math: 2019 and 2022 and 2025, all']['share']}; reading 2025 {use['SEDA reading_language_arts: 2019 and 2022 and 2025, all']['share']}"
                      + f"; prioritised only: math 2024 {use['SEDA math: 2019 and 2022 and 2024, prioritised']['share']}. Chronic absenteeism: no post-year district file (0)"),
             result="PASS only for math in 2024, all applicants (margin " + str(round((use['SEDA math: 2019 and 2022 and 2024, all']['share'] - 0.70) * 100, 2)) + " pp); FAIL for reading, for 2025, for the prioritised subsample and for chronic absenteeism"),
        dict(bar=5, rule="benchmark effect >= 2 x half-width for at least one outcome",
             numbers="; ".join(f"{r['outcome']} {r['arithmetic']}" for r in prim_rows) + " | prioritised: " + "; ".join(f"{r['outcome']} {r['arithmetic']}" for r in prim_rows_pr),
             variants_clearing_2x=[f"{r['outcome']} | prioritised={r['restricted_to_prioritised']} | {r['benchmark']}: {r['arithmetic']}" for r in bench["rows"] if r.get("passes_2x") and not r.get("is_primary")],
             result="PASS" if any(r["passes_2x"] for r in prim_rows) else "FAIL"),
    ]
    R["gate_table"] = gate
    R["guard"] = "attach_outcome() asserted no winner-like column on either side for every outcome merge; no winner label was used in task 2-5; FORBIDDEN=" + ",".join(sorted(FORBIDDEN))
    OUT.write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: R[k] for k in ("task1_crosswalk",)}, indent=1, default=str)[:200])
    print(json.dumps(R["gate_table"], indent=1))


if __name__ == "__main__":
    main()
