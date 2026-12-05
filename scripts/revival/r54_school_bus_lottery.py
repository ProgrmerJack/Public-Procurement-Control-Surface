"""R54: what the 2022 Clean School Bus rebate lottery bought. Executes results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md as written.

Run:  python3 -I scripts/revival/r54_school_bus_lottery.py
Output: results/revival/r54_school_bus_lottery.json

Order: (1) winners, (2) parse 2022 waitlist, (3) ID-only joins, (4) covariates, (5) balance, (6) outcomes, (7) verification.
All joins are on the federal district (NCES LEA) ID only, never on names. Keys that are NaN/invalid are dropped before
any merge (FAILURES.md, 2026-12-04, NaN join keys). Downloads are untrusted data: read only, never executed.
"""
import io, json, re, subprocess, zipfile, random
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "revival" / "r54_school_bus_lottery.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
WRI = next((ZD / "wri" / "raw_v10" / "x").glob("*")) / "ESB_adoption_dataset_v10_update_june_2026.xlsx"
NCES = ZD / "nces"
SEED, NDRAW = 45, 1000
R = {"plan": "results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW}
SKIPPED = []   # everything that could not be done as specified


def rnd(x, k=4):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), k)


# --------------------------------------------------------------------------- ID handling
def norm_id(v):
    """Strict federal district ID. 7-digit NCES LEA ID (6-digit values lose the leading zero in WRI -> pad), or BIE####.
    Anything else (NaN, None, '17COOKI', 5-digit private-school codes, 8 digits) raises ValueError."""
    if v is None or (isinstance(v, float) and v != v):
        raise ValueError("missing district ID")
    if isinstance(v, (int, np.integer)):
        v = str(int(v))
    elif isinstance(v, float):
        if v != int(v):
            raise ValueError(f"non-integer ID {v!r}")
        v = str(int(v))
    s = str(v).strip()
    if re.fullmatch(r"BIE\d{4}", s):
        return s
    if re.fullmatch(r"\d{7}", s):
        return s
    if re.fullmatch(r"\d{6}", s):
        return s.zfill(7)
    raise ValueError(f"not a federal district ID: {v!r}")


def id_series(series, strict):
    """Normalise a column of IDs. strict=True raises on the first invalid value; strict=False returns (keys, n_invalid) with
    invalid -> None (never NaN: NaN keys would match each other in a merge)."""
    out, bad = [], 0
    for v in series:
        try:
            out.append(norm_id(v))
        except ValueError:
            if strict:
                raise
            out.append(None); bad += 1
    return out, bad


# --------------------------------------------------------------------------- step 2: parse the 2022 waitlist
ROW = re.compile(r"^\s*([A-Z]{2})\s+(.*?)\s+(\d{7}|BIE\d{4})\s+(.*?)\s*\b(Yes|No)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\$\s*([\d,]+)\s*$")


def waitlist_text(pdf):
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout


def parse_waitlist_2022(pdf):
    rows, bad, lines = [], [], waitlist_text(pdf).splitlines()
    n_dollar = 0
    for i, ln in enumerate(lines):
        if re.search(r"\$\s*[\d,]+\s*$", ln) and re.match(r"^\s*[A-Z]{2}\s", ln):
            n_dollar += 1
            m = ROW.match(ln)
            if m:
                g = m.groups()
                # header order in the PDF: CNG, Propane, Electric, Total (checked below against per-bus dollar amounts)
                rows.append(dict(state=g[0], nces_raw=g[2], prioritized=g[4], n_cng=int(g[5]), n_propane=int(g[6]),
                                 n_electric=int(g[7]), n_total=int(g[8]), funds=int(g[9].replace(",", "")), raw=ln.strip(), line_no=i + 1))
            else:
                bad.append(ln)
    df = pd.DataFrame(rows)
    return df, n_dollar, bad


def parse_waitlist_2023_ids(pdf):
    # 2023 list: only used as an ID flag. Column order differs (Electric, Propane, CNG); counts are not used.
    ids, n = [], 0
    for ln in waitlist_text(pdf).splitlines():
        if re.search(r"\$\s*[\d,]+\s*$", ln) and re.match(r"^\s*[A-Z]{2}\s", ln):
            n += 1
            m = re.match(r"^\s*([A-Z]{2})\s+.*?\b(\d{7}|BIE\d{4})\b", ln)
            if m:
                ids.append(m.group(2))
    return ids, n


# --------------------------------------------------------------------------- WRI data
STAGES = {"operating": ["Operating"], "delivered_or_operating": ["Delivered", "Operating"], "committed": ["Awarded", "Ordered", "Delivered", "Operating"]}
SRC_R1 = {"Clean School Bus Rebate Program Round 1"}
SRC_LATER = {"Clean School Bus Rebate Program Round 3", "Clean School Bus Grant Program Round 2"}
OTHER_FED_PAT = re.compile(r"Clean Heavy-Duty|DERA|Diesel Emissions Reduction|American Rescue|ARP|CMAQ|Congestion Mitigation", re.I)
SOURCES = ["rebate2022", "later_csb_federal", "state_local_other", "unknown"]


def qidx(q):
    if not isinstance(q, str):
        return np.nan
    m = re.fullmatch(r"\s*(\d{4}) Q([1-4])\s*", q)
    return int(m.group(1)) * 4 + int(m.group(2)) - 1 if m else np.nan


def load_wri():
    d = pd.read_excel(WRI, sheet_name="1. District-level data", dtype=str)
    b = pd.read_excel(WRI, sheet_name="2. Bus-level data", dtype=str)
    return d, b


def prep_buses(b):
    fs = [c for c in b.columns if c.startswith("3z. Funding source")]
    src = b[fs].astype(object).where(b[fs].notna(), None)
    b = b.copy()
    b["status"] = b["3n. Current status of bus"].str.strip()
    b["f_rebate2022"] = src.apply(lambda c: c.map(lambda v: v in SRC_R1)).any(axis=1)
    b["f_later_csb_federal"] = src.apply(lambda c: c.map(lambda v: v in SRC_LATER)).any(axis=1)
    csb = SRC_R1 | SRC_LATER
    b["f_state_local_other"] = src.apply(lambda c: c.map(lambda v: v is not None and v not in csb)).any(axis=1)
    b["f_unknown"] = src.apply(lambda c: c.map(lambda v: v is None)).all(axis=1)
    b["f_not2022"] = ~b["f_rebate2022"]          # any bus not funded (in whole or part) by the 2022 rebate
    b["f_other_fed_noncsb"] = src.apply(lambda c: c.map(lambda v: v is not None and v not in csb and bool(OTHER_FED_PAT.search(v)))).any(axis=1)
    qs = ["3p. Quarter awarded", "3q. Quarter ordered", "3r. Quarter delivered", "3s. Quarter first operating"]
    qm = pd.concat([b[q].map(qidx) for q in qs], axis=1)
    b["commit_q"] = qm.min(axis=1)                # earliest recorded stage quarter = proxy for commitment date
    b["max_q"] = qm.max(axis=1)
    b["pre_oct2022"] = b["commit_q"] <= 2022 * 4 + 2   # 2022 Q3 or earlier
    keys, nbad = id_series(b["1c. LEA ID"], strict=False)
    b["key"] = keys
    return b, nbad


def district_table(buses):
    """Per-ID counts from the bus-level sheet (rows with a valid federal ID only)."""
    bb = buses[buses["key"].notna()]
    out = {}
    for stage, sts in STAGES.items():
        s = bb[bb["status"].isin(sts)]
        out[f"all_{stage}"] = s.groupby("key").size()
        for name, flag in [("rebate2022", "f_rebate2022"), ("later_csb_federal", "f_later_csb_federal"), ("state_local_other", "f_state_local_other"),
                           ("unknown", "f_unknown"), ("not2022", "f_not2022")]:
            out[f"{name}_{stage}"] = s[s[flag]].groupby("key").size()
    out["pre_oct2022_committed"] = bb[bb["pre_oct2022"]].groupby("key").size()
    out["other_fed_noncsb_committed"] = bb[bb["f_other_fed_noncsb"]].groupby("key").size()
    return pd.DataFrame(out).fillna(0).astype(int)


# --------------------------------------------------------------------------- NCES covariates (step 4)
def load_covariates():
    der = NCES / "derived"; der.mkdir(exist_ok=True)
    f_enr = der / "ccd_lea_2122_enrollment.csv"
    if not f_enr.exists():
        outer = zipfile.ZipFile(NCES / "raw" / "ccd_lea_052_2122_l_1a_071722.zip")
        inner = zipfile.ZipFile(io.BytesIO(outer.read("ccd_lea_052_2122_l_1a_071722_CSV.zip")))
        parts = []
        with inner.open("ccd_lea_052_2122_l_1a_071722.csv") as fh:
            for ch in pd.read_csv(fh, dtype=str, usecols=["LEAID", "STUDENT_COUNT", "TOTAL_INDICATOR", "DMS_FLAG"], chunksize=500000):
                parts.append(ch[ch.TOTAL_INDICATOR.isin(["Education Unit Total", "Derived - Education Unit Total minus Adult Education Count"])])
        pd.concat(parts).to_csv(f_enr, index=False)
    e = pd.read_csv(f_enr, dtype=str)
    e["n"] = pd.to_numeric(e.STUDENT_COUNT, errors="coerce")
    e = e[e.n.notna() & (e.DMS_FLAG == "Reported")]
    a = e[e.TOTAL_INDICATOR.str.startswith("Derived")].set_index("LEAID").n       # pre-K-12 enrolment excluding adult education
    t = e[e.TOTAL_INDICATOR == "Education Unit Total"].set_index("LEAID").n
    enr = a.combine_first(t)
    edge = pd.read_excel(NCES / "raw" / "xedge" / "EDGE_GEOCODE_PUBLICLEA_2122" / "EDGE_GEOCODE_PUBLICLEA_2122.xlsx", dtype={"LEAID": str})
    loc = edge.set_index("LEAID")["LOCALE"].astype(int)
    rows = []
    for ln in open(NCES / "raw" / "ussd20.txt", encoding="latin-1"):
        m = re.match(r"^(\d\d) (\d{5}) (.*?)\s+(\d+)\s+(\d+)\s+(\d+) ussd20\.txt", ln)
        if m:
            rows.append((m.group(1) + m.group(2), int(m.group(5)), int(m.group(6))))
    sa = pd.DataFrame(rows, columns=["LEAID", "kids", "pov"]).set_index("LEAID")
    sa = sa[sa.kids > 0]
    pov = sa.pov / sa.kids
    dz = zipfile.ZipFile(NCES / "raw" / "ccd_lea_029_2122_w_1a_071722.zip")
    dr = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str, usecols=["LEAID", "ST", "LEA_NAME"]).set_index("LEAID")
    cov = pd.DataFrame({"enrol": enr, "locale": loc, "pov_rate": pov, "ccd_state": dr.ST})
    return cov, {"ccd_enrol_rows": int(len(enr)), "edge_locale_rows": int(len(loc)), "saipe2020_rows": int(len(sa)), "ccd_directory_rows": int(len(dr))}


# --------------------------------------------------------------------------- estimation helpers
def fe_ols(y, x, state):
    """OLS of y on x (columns) with state fixed effects; state-clustered (CRV1) SE. x: DataFrame. Returns coef, se, p, n, G."""
    st = pd.Series(state).reset_index(drop=True)
    D = pd.get_dummies(st, drop_first=True, dtype=float)
    X = pd.concat([x.reset_index(drop=True).astype(float), D], axis=1)
    X.insert(0, "const", 1.0)
    g = pd.factorize(st)[0]
    m = sm.OLS(np.asarray(y, float), X.values).fit(cov_type="cluster", cov_kwds={"groups": g})
    k = x.shape[1]
    return m, k, g


def make_perms(state, ndraw, seed):
    """Within-state permutation index matrix (ndraw x N)."""
    rng = np.random.default_rng(seed)
    state = np.asarray(state)
    groups = [np.where(state == s)[0] for s in pd.unique(state)]
    P = np.empty((ndraw, len(state)), dtype=np.int32)
    for d in range(ndraw):
        for idx in groups:
            P[d, idx] = idx[rng.permutation(len(idx))]
    return P


def demean(v, state):
    v = np.asarray(v, float)
    s = pd.Series(v).groupby(np.asarray(state)).transform("mean").values
    return v - s


def ri_diff(y, w, state, P):
    """FWL coefficient on w with state FE; randomisation p permuting w within state (rows of P index into w)."""
    yd = demean(y, state)
    wd = demean(w, state)
    b = (wd @ yd) / (wd @ wd)
    Wp = np.asarray(w, float)[P]                      # ndraw x N permuted labels
    Wd = Wp - pd.DataFrame(Wp.T).groupby(np.asarray(state)).transform("mean").values.T
    bp = (Wd @ yd) / (Wd * Wd).sum(axis=1)
    p = (1 + np.sum(np.abs(bp) >= abs(b) - 1e-12)) / (len(bp) + 1)
    return b, bp, p


def crv1_wald(Xd, yd, g, k_full):
    """Cluster-robust Wald test that all coefficients of demeaned regression yd ~ Xd are zero (CRV1, statsmodels-style correction)."""
    n, q = Xd.shape
    A = Xd.T @ Xd
    Ai = np.linalg.inv(A)
    b = Ai @ (Xd.T @ yd)
    e = yd - Xd @ b
    meat = np.zeros((q, q))
    for c in np.unique(g):
        s = Xd[g == c].T @ e[g == c]
        meat += np.outer(s, s)
    G = len(np.unique(g))
    V = Ai @ meat @ Ai * (G / (G - 1)) * ((n - 1) / (n - k_full))
    chi2 = float(b @ np.linalg.solve(V, b))
    return chi2, b, V


# =========================================================================== main
def main():
    # ---------------- step 1: winners as a file?
    R["step1_winners_file"] = {
        "attempted": [
            "https://www.epa.gov/cleanschoolbus/awarded-clean-school-bus-program-rebates (one plain GET; redirects to the awards page, which links no xlsx/csv/pdf selectee file; 2022-11 to 2023-09 Wayback captures link only the waitlist PDF)",
            "https://catalog.data.gov/api/3/action/package_search?q=clean+school+bus+rebate (one plain GET; HTTP 404)",
            "awsedap.epa.gov Qlik selectee tables: NOT attempted (interactive, needs a browser; plan forbids scripting around it)"],
        "only_static_selectee_file": "List-of-CSB-Rebate-FY2022-Selectees-Final.pdf (10/26/22): 391 rows with names, state, buses, dollars; NO NCES ID, so it cannot be joined (name matching is barred). Not used for winners.",
        "obtained_selectee_file_with_ids": False,
        "withdrawn_selectees_flagged": False,
        "winner_definition_used": "districts (by NCES LEA ID) with at least one bus funded by 'Clean School Bus Rebate Program Round 1' (2022 rebates) in WRI v10. Withdrawn selectees (EPA: 56 of 389) are missing."}
    SKIPPED.append("Agency selectee file with IDs not obtainable without the Qlik browser table; winners = WRI 2022-rebate districts (undercount; withdrawn winners missing).")

    # ---------------- step 2: parse waitlist
    wl, n_dollar, bad = parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    keys, nb = id_series(wl.nces_raw, strict=True)
    wl["id"] = keys
    chk = {"rows_parsed": int(len(wl)), "lines_ending_in_dollar_amount": n_dollar, "unparsed_lines": len(bad),
           "prioritized_yes": int((wl.prioritized == "Yes").sum()), "unique_ids": int(wl.id.nunique()),
           "fuel_counts_sum_to_total": bool((wl.n_cng + wl.n_propane + wl.n_electric == wl.n_total).all()),
           "states": int(wl.state.nunique()), "requested_buses": int(wl.n_total.sum()), "electric_requested": int(wl.n_electric.sum()),
           "propane_requested": int(wl.n_propane.sum()), "cng_requested": int(wl.n_cng.sum())}
    assert len(wl) == 1546 and chk["prioritized_yes"] == 928 and chk["unique_ids"] == 1546 and not bad, chk
    # column-order check: dollars per bus by column among prioritised rows (electric rebate is the largest per-bus amount)
    pr = wl[wl.prioritized == "Yes"]
    coef = np.linalg.lstsq(pr[["n_cng", "n_propane", "n_electric"]].values.astype(float), pr.funds.values.astype(float), rcond=None)[0]
    chk["dollars_per_bus_by_column_prioritised(cng,propane,electric)"] = [round(float(c)) for c in coef]
    # hand check: 30 random rows against PDF text
    rs = random.Random(SEED)
    sample = sorted(rs.sample(range(len(wl)), 30))
    hc = []
    for i in sample:
        r = wl.iloc[i]
        toks = r.raw.split()
        ok = (toks[0] == r.state and r.nces_raw in toks and r.prioritized in toks and toks[-1].replace(",", "") == str(r.funds)
              and [int(t) for t in toks[-6:-2]] == [r.n_cng, r.n_propane, r.n_electric, r.n_total]
              and r.n_cng + r.n_propane + r.n_electric == r.n_total)
        hc.append({"line_no_in_pdftotext_layout": int(r.line_no), "pdf_line": r.raw[:150], "parsed": [r.state, r.nces_raw, r.prioritized, int(r.n_cng), int(r.n_propane), int(r.n_electric), int(r.n_total), int(r.funds)], "token_recheck_ok": bool(ok)})
    chk["hand_check_30_rows"] = hc
    chk["hand_check_all_ok"] = all(h["token_recheck_ok"] for h in hc)
    R["step2_waitlist_parse"] = chk
    w22 = wl[["state", "id", "prioritized", "n_cng", "n_propane", "n_electric", "n_total", "funds"]].copy()
    w22["prior"] = (w22.prioritized == "Yes")

    ids23, n23 = parse_waitlist_2023_ids(EPA / "2023-csb-rebates-waitlist-2024-05.pdf")
    ids23 = set(id_series(pd.Series(ids23), strict=True)[0])
    R["waitlist_2023_parse"] = {"lines": n23, "unique_ids": len(ids23), "expected": 338}

    # ---------------- step 3: WRI + ID-only joins
    dsheet, bsheet = load_wri()
    buses, n_bus_noid = prep_buses(bsheet)
    dk, n_d_noid = id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()    # drops the single blank trailing row
    dsheet["has_id"] = dsheet.key.notna()
    dtab = district_table(buses)
    sheet_ids = set(dsheet.key.dropna())
    assert dsheet.key.dropna().is_unique
    latest_q = int(buses.max_q.max()); latest_q = f"{latest_q // 4} Q{latest_q % 4 + 1}"

    noid = dsheet[~dsheet.has_id]
    noid_buses = buses[buses.key.isna()]
    R["step3_wri"] = {
        "version": "WRI Dataset of Electric School Bus Adoption v10 (released 2026-06; technical note April 2026)",
        "latest_stage_quarter_recorded": latest_q,
        "district_sheet_rows": int(len(dsheet)), "district_rows_with_federal_id": int(dsheet.has_id.sum()), "district_rows_without_federal_id": int((~dsheet.has_id).sum()),
        "district_rows_without_id_with_committed_buses": int((noid["0a. Has Committed ESBs?"].str.lower() == "yes").sum()),
        "bus_rows": int(len(buses)), "bus_rows_without_federal_id": int(buses.key.isna().sum()),
        "buses_without_id_by_entity_type": noid.assign(n=pd.to_numeric(noid["3a. Number of ESBs committed "], errors="coerce").fillna(0)).groupby("1l. LEA type (name)").n.sum().astype(int).to_dict(),
        "buses_without_id_funded_by_2022_rebate": int(noid_buses.f_rebate2022.sum()),
        "entities_without_id_with_2022_rebate_buses": int(noid_buses[noid_buses.f_rebate2022]["1b. LEA or entity name"].nunique()),
        "bus_ids_not_in_district_sheet": int((~buses.key.dropna().isin(sheet_ids)).sum()),
        "coverage_quote": ("Technical note (Sheet 1): 'The approximately 19,500 LEAs in the United States make up the rows of this dataset... This ESB adoption dataset "
                           "includes all LEA types because there may eventually be ESBs owned by any of these LEA types.' Rows come from the NCES provisional 2022-23 LEA directory. "
                           "Limitations: 'the dataset may inadvertently omit ESBs'; buses owned by private fleet operators 'would not be represented' at district level."),
        "zero_rule": ("The sheet has a row for every LEA in the 2022-23 NCES directory, so a district ID present in the sheet with no committed buses is coded 0. A district ID ABSENT from the sheet "
                      "(closed/merged before 2022-23, or not in the directory) is NOT coded 0: it is flagged and excluded. The dataset is NOT documented as covering only districts with any electric bus, "
                      "and buses held by contractors are not attributed to districts, so zeros are 'no recorded bus', not 'no bus'.")}

    # cross-check: my per-district counts vs the district sheet columns
    ds = dsheet[dsheet.has_id].set_index("key")
    for col, mycol in [("3a. Number of ESBs committed ", "all_committed"), ("3f. Number of ESBs operating", "all_operating"), ("3b. Number of delivered or operating ESBs", "all_delivered_or_operating")]:
        a = pd.to_numeric(ds[col], errors="coerce").fillna(0).astype(int)
        mine = dtab[mycol].reindex(a.index).fillna(0).astype(int)
        R["step3_wri"][f"crosscheck_{mycol}_mismatching_districts"] = int((a != mine).sum())

    # winners
    r1_ids = set(buses[buses.f_rebate2022 & buses.key.notna()].key)
    wl_ids = set(w22.id)
    prio_xlsx = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    pk, _ = id_series(prio_xlsx["District ID"], strict=False)
    prio_xlsx["key"] = pk
    ycols = [c for c in prio_xlsx.columns if c.startswith(("Is the district", "Does the district"))]
    prio_xlsx["prior"] = prio_xlsx[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = prio_xlsx[prio_xlsx.key.notna()].drop_duplicates("key").set_index("key").prior
    w22["prior_list"] = w22.id.map(pmap)
    agree = w22.prior_list.notna()
    R["step3_priority"] = {"prioritized_list_rows": int(len(prio_xlsx)), "rows_with_federal_id": int(prio_xlsx.key.notna().sum()),
                           "waitlisted_ids_found_in_priority_list": int(agree.sum()),
                           "waitlist_flag_agrees_with_priority_list": int((w22.prior[agree] == w22.prior_list[agree].astype(bool)).sum()),
                           "waitlist_yes_not_in_list_or_list_no": int((w22.prior & ~w22.prior_list.fillna(False).astype(bool)).sum()),
                           "waitlist_no_but_list_yes": int((~w22.prior & w22.prior_list.fillna(False).astype(bool)).sum())}
    winners_A = sorted(r1_ids - wl_ids)           # 2022-rebate districts not on the October-2022 waitlist
    pulled_B = sorted(r1_ids & wl_ids)            # on the waitlist AND have 2022-rebate buses (pulled later, or a joint ID)
    win = pd.DataFrame({"id": winners_A})
    win["prior_list"] = win.id.map(pmap)
    win["prior"] = win.prior_list.fillna(False).astype(bool)
    R["step3_winners"] = {"districts_with_2022_rebate_buses_valid_id": len(r1_ids), "expected_distinct_ids_from_notes": "351 (= 350 valid IDs + 1 entity without a federal ID holding 4 of the 2,241 buses)",
                          "of_which_on_oct2022_waitlist_B": len(pulled_B), "of_which_not_on_waitlist_A": len(winners_A),
                          "A_prioritised_per_EPA_2022_list": int(win.prior.sum()), "A_not_prioritised_or_not_in_list": int((~win.prior).sum()),
                          "A_not_in_list_at_all": int(win.prior_list.isna().sum()),
                          "waitlisted_ids_in_wri_district_sheet": int(w22.id.isin(sheet_ids).sum()), "waitlisted_ids_total": int(len(w22)),
                          "waitlisted_prioritised_in_sheet": int(w22[w22.prior].id.isin(sheet_ids).sum()), "waitlisted_prioritised_total": int(w22.prior.sum()),
                          "winners_A_in_sheet": int(win.id.isin(sheet_ids).sum()),
                          "waitlisted_ids_not_in_sheet_list": sorted(set(w22.id) - sheet_ids)[:40]}
    R["step3_winners"]["match_rate_waitlist_to_wri_sheet"] = rnd(R["step3_winners"]["waitlisted_ids_in_wri_district_sheet"] / len(w22))
    R["step3_winners"]["match_rate_waitlist_prioritised_to_wri_sheet"] = rnd(R["step3_winners"]["waitlisted_prioritised_in_sheet"] / int(w22.prior.sum()))

    # ---------------- step 4: covariates
    cov, covmeta = load_covariates()
    R["step4_covariates"] = {"sources": ["CCD LEA membership 2021-22 (ccd_lea_052_2122_l_1a_071722): 'Derived - Education Unit Total minus Adult Education Count' (fallback 'Education Unit Total'), Reported only",
                                          "NCES EDGE public LEA geocodes 2021-22: LOCALE (the CCD 2021-22 LEA directory file carries no locale field)",
                                          "Census SAIPE 2020 school-district estimates (ussd20.txt, released 2021-11): poverty rate = relevant children 5-17 in poverty / relevant children 5-17 (the vintage available at the 2022 application)",
                                          "CCD LEA directory 2021-22 (ST used only to cross-check state)"],
                             "file_rows": covmeta}
    allcov_ids = sorted(set(w22.id) | set(win.id) | set(pulled_B))

    def frame(ids):
        f = pd.DataFrame({"id": ids})
        f["in_sheet"] = f.id.isin(sheet_ids)
        f = f.join(cov, on="id")
        f["wri_state"] = f.id.map(dsheet[dsheet.has_id].set_index("key")["1g. State"])
        return f

    allf = frame(allcov_ids)
    for col in ["enrol", "locale", "pov_rate"]:
        R["step4_covariates"][f"missing_{col}_among_all_sample_ids"] = int(allf[col].isna().sum())
    # state: WRI state (state in the district sheet); fall back to the waitlist PDF state for IDs absent from the sheet
    pdf_state = w22.set_index("id").state
    allf["pdf_state"] = allf.id.map(pdf_state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.ccd_state)
    both = allf.wri_state.notna() & allf.pdf_state.notna()
    R["step4_covariates"]["state_pdf_vs_wri_mismatch"] = int((allf.wri_state[both] != allf.pdf_state[both]).sum())
    both2 = allf.ccd_state.notna() & allf.state.notna()
    R["step4_covariates"]["state_ccd_vs_used_mismatch"] = int((allf.ccd_state[both2] != allf.state[both2]).sum())
    R["step4_covariates"]["ids_without_state"] = int(allf.state.isna().sum())
    allf = allf.set_index("id")

    # analysis frame (lottery-time status: on the Oct-2022 waitlist = loser; 2022-rebate district not on it = winner)
    gm = {i: "loser" for i in w22.id}
    prio_of = {**{i: bool(pmap.get(i, False)) for i in winners_A}, **dict(zip(w22.id, w22.prior))}   # waitlist flag for waitlisted; EPA 2022 list for winners
    for i in winners_A:
        gm[i] = "winner"
    df = pd.DataFrame({"id": list(gm), "group": list(gm.values())})
    df["prior"] = [prio_of[i] for i in df.id]
    df["pulled_B"] = df.id.isin(pulled_B)
    df = df.join(allf[["state", "in_sheet", "enrol", "locale", "pov_rate"]], on="id")
    df["win"] = (df.group == "winner").astype(int)
    df["log_enrol"] = np.log(df.enrol.where(df.enrol > 0))
    df["loc_broad"] = (df.locale // 10).astype("Int64")
    for k, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
        df[f"loc_{nm}"] = np.where(df.locale.notna(), (df.loc_broad == k).astype(float), np.nan)
    df["pre_oct22"] = df.id.map(dtab["pre_oct2022_committed"]).fillna(0).where(df.in_sheet)
    for c in dtab.columns:
        df[c] = df.id.map(dtab[c]).fillna(0).where(df.in_sheet)

    sample_main = df[df.prior & df.in_sheet & df.state.notna()].copy()
    R["sample"] = {"winners_A_prioritised_in_sheet": int((sample_main.win == 1).sum()), "losers_prioritised_in_sheet": int((sample_main.win == 0).sum()),
                   "losers_prioritised_total_waitlist": int(w22.prior.sum()), "prioritised_losers_also_with_2022_rebate_buses_B": int(sample_main[(sample_main.win == 0)].pulled_B.sum()),
                   "winners_A_not_prioritised_levels_only": int(((df.win == 1) & ~df.prior).sum()),
                   "waitlisted_not_prioritised_in_sheet": int(((df.win == 0) & ~df.prior & df.in_sheet).sum())}
    # informative states
    ct = sample_main.groupby("state").win.agg(["sum", "count"])
    inf_states = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    samp = sample_main[sample_main.state.isin(inf_states)].copy().reset_index(drop=True)
    R["sample"]["states_total"] = int(len(ct)); R["sample"]["states_with_both_winners_and_losers"] = int(len(inf_states))
    R["sample"]["N_in_informative_states"] = int(len(samp)); R["sample"]["winners_in_informative_states"] = int(samp.win.sum())
    R["sample"]["losers_in_informative_states"] = int((1 - samp.win).sum())
    R["sample"]["states_dropped_no_within_variation"] = {s: [int(ct.loc[s, "sum"]), int(ct.loc[s, "count"])] for s in ct.index.difference(inf_states)}

    # ---------------- step 5: balance (run first)
    def balance(sd, label):
        out = {"label": label}
        covs = ["log_enrol", "loc_suburb", "loc_town", "loc_rural", "pov_rate", "pre_oct22"]
        sc = sd.dropna(subset=covs).reset_index(drop=True)
        st = sc.state.values
        # restrict to states still informative after dropping missing covariates
        cts = sc.groupby("state").win.agg(["sum", "count"]); keep = cts[(cts["sum"] > 0) & (cts["sum"] < cts["count"])].index
        sc = sc[sc.state.isin(keep)].reset_index(drop=True); st = sc.state.values
        out["N_complete_cases_informative_states"] = int(len(sc)); out["winners"] = int(sc.win.sum()); out["states"] = int(len(keep))
        out["dropped_for_missing_covariate"] = int(len(sd) - len(sd.dropna(subset=covs)))
        rows = {}
        for c in covs:
            m, k, g = fe_ols(sc[c].values, sc[["win"]], st)
            rows[c] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p": rnd(m.pvalues[1]),
                       "mean_winners": rnd(sc.loc[sc.win == 1, c].mean()), "mean_losers": rnd(sc.loc[sc.win == 0, c].mean())}
        out["covariate_differences_state_FE"] = rows
        # joint test: winner on all covariates with state FE (LPM), state-clustered Wald (statsmodels) and my numpy twin
        m, k, g = fe_ols(sc.win.values, sc[covs], st)
        R_ = np.zeros((len(covs), len(m.params))); R_[:, 1:1 + len(covs)] = np.eye(len(covs))
        wt = m.wald_test(R_, use_f=True, scalar=True)
        out["joint_test"] = {"model": "winner ~ log enrolment + suburb + town + rural (city omitted) + poverty rate + pre-Oct-2022 buses + state FE (linear probability)",
                             "F": rnd(float(wt.statistic)), "df_num": len(covs), "df_den": int(wt.df_denom), "p_cluster_wald": rnd(float(wt.pvalue)), "G_clusters": int(len(np.unique(g)))}
        Xd = np.column_stack([demean(sc[c].values, st) for c in covs]); yd = demean(sc.win.values, st)
        n_fe = len(keep) - 1
        chi2, bb, V = crv1_wald(Xd, yd, g, k_full=len(covs) + 1 + n_fe)
        out["joint_test"]["numpy_twin_chi2_over_q"] = rnd(chi2 / len(covs)); out["joint_test"]["numpy_matches_statsmodels"] = bool(abs(chi2 / len(covs) - float(wt.statistic)) < 1e-6)
        P = make_perms(st, NDRAW, SEED)
        Wp = sc.win.values.astype(float)[P]
        stat = []
        for d in range(NDRAW):
            ypd = demean(Wp[d], st)
            stat.append(crv1_wald(Xd, ypd, g, k_full=len(covs) + 1 + n_fe)[0])
        stat = np.array(stat)
        out["joint_test"]["randomisation_p_wald_chi2_within_state_perm"] = rnd((1 + np.sum(stat >= chi2 - 1e-9)) / (NDRAW + 1))
        return out
    bal = balance(samp, "A. winners (WRI 2022-rebate districts not on the waitlist) vs prioritised waitlisted; pulled-from-waitlist districts counted as losers")
    R["step5_balance"] = bal
    p_joint = bal["joint_test"]["p_cluster_wald"]
    R["balance_verdict"] = "BALANCE REJECTED" if p_joint < 0.05 else "BALANCE NOT REJECTED"
    R["balance_decision_rule"] = "state-clustered Wald F test (joint, all six covariates, state FE) at 5%; the within-state randomisation p of the same statistic is reported alongside, not used for the decision"
    label = "descriptive" if R["balance_verdict"] == "BALANCE REJECTED" else "estimate"

    # ---------------- step 6: outcomes
    OUTS = []
    for stage in STAGES:
        for s in ["all"] + SOURCES + ["not2022"]:
            OUTS.append(f"{s}_{stage}")
    # stage 'all' = every bus; per-source columns are non-exclusive flags (a bus with two funders is counted under each)

    def level_table(sd):
        t = {}
        for o in OUTS:
            t[o] = {"share_with_ge1": rnd((sd[o] > 0).mean()), "mean_buses": rnd(sd[o].mean()), "N": int(sd[o].notna().sum())}
        return t

    P_main = make_perms(samp.state.values, NDRAW, SEED)

    def diff_table(sd, P):
        t = {}
        for o in OUTS:
            for kind, yv in [("mean_buses", sd[o].values.astype(float)), ("share_with_ge1", (sd[o].values > 0).astype(float))]:
                m, k, g = fe_ols(yv, sd[["win"]], sd.state.values)
                b, bp, p = ri_diff(yv, sd.win.values, sd.state.values, P)
                t[f"{o}|{kind}"] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
                                    "fwl_equals_ols": bool(abs(b - m.params[1]) < 1e-8), "perm_mean": rnd(bp.mean()), "perm_sd": rnd(bp.std())}
        return t

    win_all = df[(df.win == 1) & df.prior & df.in_sheet]
    lose_all = df[(df.win == 0) & df.prior & df.in_sheet]
    R["step6_outcomes"] = {
        "label": label, "data_as_of": f"WRI v10 (released 2026-06); latest stage quarter recorded in bus sheet: {latest_q}",
        "construction_note": "Winners are defined BY having 2022-rebate buses in WRI, so every winner has >=1 committed bus and >=1 bus from source 'rebate2022' by construction (shares of 1.0 for those rows are not findings). Pulled-from-waitlist districts have 2022-rebate buses but are counted as losers (lottery-time status).",
        "source_definitions": {"rebate2022": "any funding source = Clean School Bus Rebate Program Round 1", "later_csb_federal": "any funding source = Clean School Bus Rebate Program Round 3 (2023 rebates) or Clean School Bus Grant Program Round 2 (2023/2024 grants as labelled by WRI)",
                              "state_local_other": "any funding source that is none of the CSB rounds above (state, local, utility, other federal such as Clean Heavy-Duty Vehicles, DERA, ARP 2021, district funds, donations)",
                              "unknown": "all four funding-source fields blank", "not2022": "buses with no Round-1 funding source (all other buses)",
                              "overlap": "categories are non-exclusive flags: a bus with two funders counts under each; 'all' counts every bus once"},
        "levels_all_matched_prioritised": {"winners": {"N": int(len(win_all)), "table": level_table(win_all)}, "prioritised_losers": {"N": int(len(lose_all)), "table": level_table(lose_all)}},
        "levels_informative_states": {"winners": {"N": int(samp.win.sum()), "table": level_table(samp[samp.win == 1])}, "prioritised_losers": {"N": int((1 - samp.win).sum()), "table": level_table(samp[samp.win == 0])}},
        "differences_state_FE_informative_states": diff_table(samp, P_main)}
    nonp = df[(~df.prior) & df.in_sheet]
    R["step6_outcomes"]["non_prioritised_levels_only"] = {
        "waitlisted_not_prioritised": {"N": int((nonp.win == 0).sum()), "table": level_table(nonp[nonp.win == 0])},
        "winners_not_prioritised_or_not_in_EPA_list": {"N": int((nonp.win == 1).sum()), "table": level_table(nonp[nonp.win == 1])}}
    # context counts for the loser group
    ctx = {}
    L = lose_all
    ctx["prioritised_losers_in_sheet"] = int(len(L))
    ctx["of_which_pulled_B_have_2022_rebate_buses"] = int(L.pulled_B.sum())
    ctx["losers_ge1_bus_not_2022rebate_committed"] = int((L["not2022_committed"] > 0).sum())
    ctx["losers_ge1_later_csb_committed"] = int((L["later_csb_federal_committed"] > 0).sum())
    ctx["losers_ge1_state_local_other_committed"] = int((L["state_local_other_committed"] > 0).sum())
    ctx["losers_ge1_other_federal_noncsb_committed(subset of state_local_other)"] = int((L["other_fed_noncsb_committed"] > 0).sum())
    ctx["losers_ge1_later_csb_and_ge1_other"] = int(((L["later_csb_federal_committed"] > 0) & (L["state_local_other_committed"] > 0)).sum())
    ctx["losers_ge1_unknown_committed"] = int((L["unknown_committed"] > 0).sum())
    ctx["losers_no_later_csb_but_ge1_other_or_unknown_committed"] = int(((L["later_csb_federal_committed"] == 0) & ((L["state_local_other_committed"] > 0) | (L["unknown_committed"] > 0))).sum())
    ctx["losers_zero_committed_any_source"] = int((L["all_committed"] == 0).sum())
    ctx["losers_pulled_excluded_ge1_not2022_committed"] = int((L[~L.pulled_B]["not2022_committed"] > 0).sum())
    ctx["losers_excluding_pulled_N"] = int((~L.pulled_B).sum())
    R["step6_outcomes"]["loser_funding_context"] = ctx

    # 2023 waitlist flag
    ids23_in = lambda s: int(s.isin(ids23).sum())
    R["step6_waitlist2023_flag"] = {"provenance": "2023 waitlist is an Internet Archive copy (live EPA URL 404 since fall 2024); used only as an ID flag",
                                    "waitlist_2023_ids": len(ids23),
                                    "all_2022_losers_on_2023_list": ids23_in(w22.id), "all_2022_losers_total": int(len(w22)),
                                    "prioritised_2022_losers_on_2023_list": ids23_in(w22[w22.prior].id), "prioritised_2022_losers_total": int(w22.prior.sum()),
                                    "non_prioritised_2022_losers_on_2023_list": ids23_in(w22[~w22.prior].id),
                                    "winners_A_on_2023_list": ids23_in(win.id)}

    # ---------------- secondary readings of the plan (reported, never used for the verdict)
    keyouts = ["all_operating", "all_delivered_or_operating", "all_committed", "not2022_operating", "not2022_committed", "later_csb_federal_committed", "state_local_other_committed"]

    def variant(group_of, prior_of, note, label_):
        d2 = pd.DataFrame({"id": list(group_of), "group": list(group_of.values())})
        d2["prior"] = [prior_of[i] for i in d2.id]
        d2["win"] = (d2.group == "winner").astype(int)
        d2 = d2.join(allf[["state", "in_sheet", "enrol", "locale", "pov_rate"]], on="id")
        d2["log_enrol"] = np.log(d2.enrol.where(d2.enrol > 0))
        d2["loc_broad"] = (d2.locale // 10).astype("Int64")
        for k, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
            d2[f"loc_{nm}"] = np.where(d2.locale.notna(), (d2.loc_broad == k).astype(float), np.nan)
        d2["pre_oct22"] = d2.id.map(dtab["pre_oct2022_committed"]).fillna(0).where(d2.in_sheet)
        for c in dtab.columns:
            d2[c] = d2.id.map(dtab[c]).fillna(0).where(d2.in_sheet)
        s2 = d2[d2.prior & d2.in_sheet & d2.state.notna()]
        c2 = s2.groupby("state").win.agg(["sum", "count"])
        sp = s2[s2.state.isin(c2[(c2["sum"] > 0) & (c2["sum"] < c2["count"])].index)].reset_index(drop=True)
        P2 = make_perms(sp.state.values, NDRAW, SEED)
        b2 = balance(sp, label_)
        dt2 = diff_table(sp, P2)
        return {"note": note, "N": int(len(sp)), "winners": int(sp.win.sum()), "balance_joint_p_cluster": b2["joint_test"]["p_cluster_wald"],
                "balance_joint_p_randomisation": b2["joint_test"]["randomisation_p_wald_chi2_within_state_perm"],
                "differences_mean_buses": {k: dt2[f"{k}|mean_buses"] for k in keyouts}}

    gm2 = dict(gm)
    for i in pulled_B:
        gm2[i] = "winner"
    R["secondary_alt_pulled_as_winners"] = variant(gm2, prio_of, "Plan wording is ambiguous for districts on the Oct-2022 waitlist that have 2022-rebate buses (pulled later). Primary treats lottery-time status (waitlist = loser). This is the literal 'winner = has 2022-rebate buses' reading; pulled districts keep their waitlist priority flag.", "alt B")
    prio_of3 = {i: (True if (i in set(winners_A)) else v) for i, v in prio_of.items()}
    R["secondary_unlisted_winners_as_prioritised"] = variant(gm, prio_of3, "The EPA 2022 priority list contains only prioritised districts (all 7,676 rows have at least one Yes), so a winner absent from it is non-prioritised or self-certified prioritised (not distinguishable). Primary codes absent winners as non-prioritised (levels only); this variant counts all winners as prioritised (EPA: more than 99% of selectees were).", "alt C")

    # ---------------- step 7: verification
    V = {}
    b1 = buses[buses.f_rebate2022]
    V["totals_2022_rebate_buses"] = {"computed_buses": int(len(b1)), "expected": 2241, "operating_computed": int((b1.status == "Operating").sum()), "operating_expected": 1804,
                                     "distinct_valid_ids": int(b1.key.nunique()), "expected_ids_from_notes": 351,
                                     "status_counts": b1.status.value_counts().to_dict(), "all_bus_rows": int(len(buses)), "all_status": buses.status.value_counts().to_dict()}
    assert len(b1) == 2241 and int((b1.status == "Operating").sum()) == 1804
    V["boundary_check_permuted_status"] = {"outcome": "all_operating (mean buses)", "observed_diff": R["step6_outcomes"]["differences_state_FE_informative_states"]["all_operating|mean_buses"]["winner_minus_loser"]}
    yv = samp["all_operating"].values.astype(float)
    b, bp, p = ri_diff(yv, samp.win.values, samp.state.values, P_main)
    V["boundary_check_permuted_status"].update({"mean_over_1000_permuted_diffs": rnd(bp.mean()), "sd_over_permuted_diffs": rnd(bp.std()), "single_draw_1_diff": rnd(bp[0]),
                                                "mean_within_0.1_sd": bool(abs(bp.mean()) < 0.1 * bp.std()) })
    # share of permuted draws that keep the within-state winner count
    keep_ok = all((pd.Series(samp.win.values[P_main[d]]).groupby(samp.state.values).sum() == samp.groupby("state").win.sum()).all() for d in range(5))
    V["boundary_check_permuted_status"]["winner_count_preserved"] = bool(keep_ok)
    # wrong input: non-numeric ID raises
    raised = {}
    for bad_v in ["17COOKI", "ABC1234", float("nan"), None, "80916", "12345678"]:
        try:
            norm_id(bad_v); raised[repr(bad_v)] = "NOT raised"
        except ValueError:
            raised[repr(bad_v)] = "ValueError"
    try:
        id_series(bsheet["1c. LEA ID"], strict=True); strict_col = "NOT raised"
    except ValueError as ex:
        strict_col = f"ValueError: {ex}"
    V["wrong_input_check"] = {"norm_id": raised, "strict_normalisation_of_full_WRI_bus_ID_column": strict_col,
                              "valid_ids": {"'1100390'": norm_id("1100390"), "100390 (6-digit padded)": norm_id(100390), "BIE0007": norm_id("BIE0007")}}
    assert all(v == "ValueError" for v in raised.values()) and strict_col.startswith("ValueError")
    assert not any(k is None for k in sample_main.id) and sample_main.id.notna().all()
    # re-derive one difference by hand within three states
    three = samp.groupby("state").size().sort_values(ascending=False).index[:3].tolist()
    s3 = samp[samp.state.isin(three)]
    o = "all_operating"
    hand_rows, num, den = [], 0.0, 0.0
    for stt in three:
        g = s3[s3.state == stt]
        nw, nl = int(g.win.sum()), int((1 - g.win).sum())
        yw, yl = g.loc[g.win == 1, o].mean(), g.loc[g.win == 0, o].mean()
        wgt = nw * nl / (nw + nl)
        num += wgt * (yw - yl); den += wgt
        hand_rows.append({"state": stt, "n_winners": nw, "n_losers": nl, "mean_winners": rnd(yw), "mean_losers": rnd(yl), "diff": rnd(yw - yl), "weight_nw_nl_over_n": rnd(wgt)})
    hand = num / den
    m3, _, _ = fe_ols(s3[o].values.astype(float), s3[["win"]], s3.state.values)
    V["hand_rederivation_three_states"] = {"outcome": "operating buses per district (all sources)", "states": hand_rows, "hand_weighted_average_of_within_state_diffs": rnd(hand, 6),
                                          "fe_regression_on_same_districts": rnd(m3.params[1], 6), "match": bool(abs(hand - m3.params[1]) < 1e-9)}
    assert abs(hand - m3.params[1]) < 1e-9
    R["step7_verification"] = V

    R["skipped_or_not_as_specified"] = SKIPPED + [
        "Poverty: SAIPE 2020 (pre-lottery vintage), not CCD; no CCD poverty field used.",
        "Locale from NCES EDGE 2021-22 (CCD LEA directory file has no locale).",
        "Withdrawn selectees cannot be identified or added; selectee list with IDs not available as a file.",
        "Districts in the sample absent from the WRI district sheet are excluded, not coded zero."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print(json.dumps({k: R[k] for k in ["balance_verdict", "step5_balance", "sample", "step3_winners", "step7_verification"]}, indent=1, default=str)[:12000])


if __name__ == "__main__":
    main()
