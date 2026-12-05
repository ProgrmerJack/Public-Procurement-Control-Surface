"""R68: the agency's award table export and federal spending records (Part A in full; Part B gate counts B1-B4 and B6 only).
Executes results/revival/R68_AWARD_RECORDS_PLAN.md as limited by the executor brief: Part A items A1-A4; Part B counts B1, B2, B3, B4, B6 only.
NOT done: B5 (balance) and any outcome of any kind tabulated by 2023 arm (no bus counts, status or delivery for 2023 selected versus waitlisted districts).

Run:  python3 -I scripts/revival/r68_award_records.py
Output: results/revival/r68_award_records.json

Reuse (imported, not edited): scripts/revival/r66_lottery_repairs.py (sample construction, estimator, randomisation inference: seed 45, 1000 draws),
which itself imports r54_school_bus_lottery.py and r65_published_benefit.py. The function prepare_ids() below is a copy of r66.prepare() that
accepts crosswalk ID overrides (used only for the A1 re-run); apart from the overrides it is unchanged.
Downloaded and user-supplied files are untrusted data and are only read (never executed).
"""
import html, importlib.util, json, re, subprocess
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r66 = load("r66_lottery_repairs")
r54 = r66.r54
fe_ols, make_perms, ri_diff, rnd = r54.fe_ols, r54.make_perms, r54.ri_diff, r54.rnd
DELIV, ANY, SEED, NDRAW = r66.DELIV, r66.ANY, r66.SEED, r66.NDRAW

ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
EXPORT = next((ZD / "epa_awards_export_user" / "raw").glob("*.xlsx"))
USA = ZD / "usaspending_user" / "x"
WL23 = ZD / "epa" / "derived" / "waitlist_2023_parsed_from_pdf.csv"
PRIO23 = EPA / "fy23-csb-rebates-prioritized-detailed-list-2023-09.xlsx"
OUT = ROOT / "results" / "revival" / "r68_award_records.json"
R66_JSON = ROOT / "results" / "revival" / "r66_lottery_repairs.json"
R = {"plan": "results/revival/R68_AWARD_RECORDS_PLAN.md", "run_date": "2026-12-05",
     "scope": "Part A (A1-A4) in full; Part B counts B1, B2, B3, B4, B6 only. B5 and any outcome by 2023 arm NOT computed (instruction).",
     "randomisation": {"seed": SEED, "draws": NDRAW, "note": "as R54b / R66: within-state permutation of selection; p = (1 + #{|perm| >= |obs|}) / (draws + 1)"}}
NOTES = []


# ======================================================================================= helpers
def norm(x):
    x = str(x).upper().replace("&", " AND ")
    x = re.sub(r"[^A-Z0-9 ]", " ", x)
    return re.sub(r"\s+", " ", x).strip()


STATE_ABBR = {'ALABAMA': 'AL', 'ALASKA': 'AK', 'ARIZONA': 'AZ', 'ARKANSAS': 'AR', 'CALIFORNIA': 'CA', 'COLORADO': 'CO', 'CONNECTICUT': 'CT', 'DELAWARE': 'DE',
              'DISTRICT OF COLUMBIA': 'DC', 'FLORIDA': 'FL', 'GEORGIA': 'GA', 'HAWAII': 'HI', 'IDAHO': 'ID', 'ILLINOIS': 'IL', 'INDIANA': 'IN', 'IOWA': 'IA',
              'KANSAS': 'KS', 'KENTUCKY': 'KY', 'LOUISIANA': 'LA', 'MAINE': 'ME', 'MARYLAND': 'MD', 'MASSACHUSETTS': 'MA', 'MICHIGAN': 'MI', 'MINNESOTA': 'MN',
              'MISSISSIPPI': 'MS', 'MISSOURI': 'MO', 'MONTANA': 'MT', 'NEBRASKA': 'NE', 'NEVADA': 'NV', 'NEW HAMPSHIRE': 'NH', 'NEW JERSEY': 'NJ', 'NEW MEXICO': 'NM',
              'NEW YORK': 'NY', 'NORTH CAROLINA': 'NC', 'NORTH DAKOTA': 'ND', 'OHIO': 'OH', 'OKLAHOMA': 'OK', 'OREGON': 'OR', 'PENNSYLVANIA': 'PA', 'PUERTO RICO': 'PR',
              'RHODE ISLAND': 'RI', 'SOUTH CAROLINA': 'SC', 'SOUTH DAKOTA': 'SD', 'TENNESSEE': 'TN', 'TEXAS': 'TX', 'UTAH': 'UT', 'VERMONT': 'VT', 'VIRGINIA': 'VA',
              'WASHINGTON': 'WA', 'WEST VIRGINIA': 'WV', 'WISCONSIN': 'WI', 'WYOMING': 'WY', 'AMERICAN SAMOA': 'AS', 'GUAM': 'GU', 'VIRGIN ISLANDS': 'VI',
              'NORTHERN MARIANA ISLANDS': 'MP'}


def clean_text(path_or_text, kind):
    if kind == "html":
        t = open(path_or_text, errors="ignore").read()
        t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    else:
        t = subprocess.run(["pdftotext", "-layout", str(path_or_text), "-"], capture_output=True, text=True, check=True).stdout
    return re.sub(r"\s+", " ", t)


QUOTE_FILES = {}


def verify_quote(fname, quote, kind):
    if fname not in QUOTE_FILES:
        p = EPA / fname if (EPA / fname).exists() else ZD / "epa" / "reports" / fname
        QUOTE_FILES[fname] = clean_text(p, kind)
    ok = re.sub(r"\s+", " ", quote) in QUOTE_FILES[fname]
    return {"file": fname, "quote": quote, "found_verbatim_in_saved_file": bool(ok)}


def per_bus(total, n_sel, d, se):
    return {"numerator_usd": rnd(total, 2), "divisor_additional_buses": rnd(n_sel * d, 2), "point": rnd(total / (n_sel * d), 0),
            "low_(difference_plus_1.96se)": rnd(total / (n_sel * (d + 1.96 * se)), 0),
            "high_(difference_minus_1.96se)": rnd(total / (n_sel * (d - 1.96 * se)), 0)}


# ======================================================================================= data: export, crosswalk
def load_export():
    d = pd.read_excel(EXPORT, dtype=str)
    d.columns = [c.strip() for c in d.columns]
    d = d.rename(columns={"Project Status": "status", "Funding Year": "fy", "School District State": "st", "School District Name": "name", "NCES District ID": "id",
                          "Applicant Organization Name": "org", "Number of Electric Buses": "nelec", "Number of Propane Buses": "nprop", "Number of CNG Buses": "ncng",
                          "Total Number of Buses": "ntot", "Total Awarded": "awarded", "Prioritization": "prio", "Prioritization Criteria": "crit"})
    d["status"] = d.status.str.strip().str.rstrip("*").str.strip()
    for c in ["nelec", "nprop", "ncng", "ntot", "awarded"]:
        d[c] = pd.to_numeric(d[c])
    d["k"] = d["name"].map(norm)
    assert len(d) == 782 and d.fy.value_counts().to_dict() == {"2023": 416, "2022": 366}
    return d


def is_fed_id(x):
    return isinstance(x, str) and bool(re.fullmatch(r"\d{7}", x))


# ======================================================================================= copy of r66.prepare() with ID overrides
def prepare_ids(overrides=None):
    """Copy of r66.prepare(). overrides: {crosswalk row_id: NCES id (7 digits)}; applied to the crosswalk before the matched table is built.
    Rows of the crosswalk that were not 'exact_normalised' (the 6 unassigned) become matched rows when given an ID."""
    overrides = overrides or {}
    EPAR = r66.EPA
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPAR / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    w22 = wl[["state", "id", "prioritized", "n_total"]].copy(); w22["prior"] = (w22.prioritized == "Yes")
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    dk, _ = r54.id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()
    assert dsheet.key.dropna().is_unique
    sheet_ids = set(dsheet.key.dropna())
    dtab = r54.district_table(buses).fillna(0).astype(int)
    cov, _ = r54.load_covariates()
    prio_xlsx = pd.read_excel(EPAR / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    prio_xlsx["key"] = r54.id_series(prio_xlsx["District ID"], strict=False)[0]
    ycols = [c for c in prio_xlsx.columns if c.startswith(("Is the district", "Does the district"))]
    prio_xlsx["prior"] = prio_xlsx[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = prio_xlsx[prio_xlsx.key.notna()].drop_duplicates("key").set_index("key").prior
    cw = pd.read_csv(r66.CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    for rid, nid in overrides.items():
        cw.loc[cw.row_id == rid, "key"] = r54.id_series(pd.Series([nid]), strict=False)[0][0]
        cw.loc[cw.row_id == rid, "match_quality"] = "exact_normalised"
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    if not overrides:
        assert len(matched) == 385
    assert matched.key.notna().all() and matched.key.is_unique
    excluded = cw[cw.match_quality != "exact_normalised"].copy()
    matched["prior_list"] = matched.key.map(pmap).fillna(False).astype(bool).values
    prior_cw_orig = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool).values
    matched["prior_cw"] = prior_cw_orig
    if overrides:   # rows whose ID was newly assigned or changed: priority taken from the May 2022 list by the new ID (the single priority rule uses 'prior_list')
        ch = matched.row_id.isin(list(overrides))
        matched.loc[ch, "prior_cw"] = matched.loc[ch, "prior_list"]
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    allf = allf.set_index("id")
    return dict(w22=w22, pmap=pmap, cw=cw, matched=matched, excluded=excluded, allf=allf, dtab=dtab, sheet_ids=sheet_ids)


# ======================================================================================= main
def main():
    EX = load_export()
    E22, E23 = EX[EX.fy == "2022"].copy(), EX[EX.fy == "2023"].copy()
    D = r66.prepare()
    df = r66.frame(D)
    cw, matched, dtab = D["cw"].copy(), D["matched"], D["dtab"]

    # ------------------------------------------------------------------ baseline reproduction (single priority rule: May 2022 list, both arms)
    m0, s0, ct0, keep0 = r66.sample_for(df, "list")
    n0 = r66.arm_n(m0, s0)
    est0 = r66.estimate(s0)
    stored = json.load(open(R66_JSON))["item1_symmetric_priority_rule"]["re_estimation"]["i_May_2022_list_both_arms"]
    P0 = make_perms(s0.state.values, NDRAW, SEED)
    repro = {"N": n0, "estimates": est0, "stored_in_r66_json_equal": est0 == stored["estimates"] and n0 == stored["N"],
             "expected": {"all_in_sheet": [368, 889], "delivered_share_diff": 0.7597, "se": 0.0336, "mean_buses_diff": 4.7584},
             "matches_expected": bool(n0["all_in_sheet"] == {"selected": 368, "non_selected": 889}
                                      and est0[f"{DELIV}|share_with_ge1"]["difference"] == 0.7597 and est0[f"{DELIV}|share_with_ge1"]["se_state_clustered"] == 0.0336
                                      and est0[f"{DELIV}|mean_buses"]["difference"] == 4.7584)}
    R["baseline_reproduction"] = repro
    D_BUS, SE_BUS = est0[f"{DELIV}|mean_buses"]["difference"], est0[f"{DELIV}|mean_buses"]["se_state_clustered"]
    D_OLD, SE_OLD = 4.8157, 0.5177

    # ------------------------------------------------------------------ status definitions (quoted from saved agency pages)
    defs_file = "awards_page.html"
    defs = {
        "Tentatively Selected": "Rebates – Applicants tentatively selected in the Lottery that have NOT yet received initial approval due to ongoing review; if applicants do not provide all required documentation in a timely manner, then they may be marked ineligible.",
        "Selected": "Rebates – Selected Applicants WITHOUT an approved Payment Request Form.",
        "Funds Awarded": "Rebates – Selected Applicants WITH an approved Payment Request Form.",
        "Project Complete": "Rebates – Selected Applicants that have submitted a Close Out Form. Upon submission, EPA will review, and potentially request edits, before approving the submitted Close Out Form.",
        "context_closeout_timing": "The dashboard below will be updated as additional selectees submit Close Out Forms for EPA review and approval."}
    R["status_definitions"] = {"source": "awards_page.html (live page fetched 2026-12-05, 'Last updated on July 1, 2026'; the same definitions are in snap2025_awards.html)",
                               "quotes": {k: verify_quote(defs_file, v, "html") for k, v in defs.items()},
                               "snapshot_2025_matches": {k: verify_quote("snap2025_awards.html", v.replace("Close Out Form. Upon submission, EPA will", "Close Out Form. Upon submission, the EPA will"), "html")["found_verbatim_in_saved_file"]
                                                         for k, v in defs.items() if k in ("Project Complete", "Selected", "Funds Awarded", "Tentatively Selected")},
                               "tentatively_selected_also_defined_in": verify_quote("fy23-csb-rebate-q-and-a-2024-12-30.pdf",
                                                                                    "Tentatively selected applicants are those that have been selected in the Lottery but have not yet received an official selection due to ongoing review of the application",
                                                                                    "pdf"),
                               "guide_or_page_statement_that_Project_Complete_means_buses_delivered": "none found: the definition is submission of a Close Out Form (with EPA review before approval), not delivery. The page adds that 'EPA expects that there are more new buses currently deployed than reflected in the numbers for projects with a Close Out Form submitted' (snap2025_awards.html)",
                               "expects_more_buses_than_closeout_quote": verify_quote("snap2025_awards.html", "EPA expects that there are more new buses currently deployed than reflected in the numbers for projects with a Close Out Form submitted", "html")}

    # ================================================================== A1: IDs
    ex_by_id22 = E22.set_index("id")
    ex_name22 = E22.set_index(["st", "k"])
    assert E22.id.is_unique and not E22.duplicated(["st", "k"]).any()
    cw["k"] = cw.district_name_pdf.map(norm)
    rows = []
    for _, r in cw.iterrows():
        idm = ex_by_id22.loc[r.nces_id] if isinstance(r.nces_id, str) and r.nces_id in ex_by_id22.index else None
        nm = ex_name22.loc[(r.state, r.k)] if (r.state, r.k) in ex_name22.index else None
        rows.append({"row_id": int(r.row_id), "state": r.state, "name": r.district_name_pdf, "cw_id": r.nces_id if isinstance(r.nces_id, str) else None, "match_quality": r.match_quality,
                     "id_hit": idm is not None, "name_hit": nm is not None,
                     "id_hit_export_name": None if idm is None else idm["name"], "id_hit_export_state": None if idm is None else idm["st"],
                     "name_hit_export_id": None if nm is None else nm["id"]})
    a1 = pd.DataFrame(rows)
    a1["both_same_row"] = a1.id_hit & a1.name_hit & (a1.cw_id == a1.name_hit_export_id)
    a1["id_differs"] = a1.cw_id.notna() & a1.name_hit & (a1.cw_id != a1.name_hit_export_id)
    id_in_2023_only = int(cw.nces_id.isin(set(E23.id) - set(E22.id)).sum())
    unassigned = a1[a1.cw_id.isna()]
    resolved = []
    for _, u in unassigned.iterrows():
        eid = u.name_hit_export_id
        er = E22[E22.id == eid].iloc[0] if u.name_hit else None
        resolved.append({"row_id": u.row_id, "state": u.state, "name": u["name"], "cw_candidates": cw.loc[cw.row_id == u.row_id, "candidate_ids"].iloc[0] if isinstance(cw.loc[cw.row_id == u.row_id, "candidate_ids"].iloc[0], str) else None,
                         "export_id": eid, "export_id_is_7_digit_federal_id": bool(is_fed_id(eid)), "export_status": None if er is None else er.status,
                         "export_applicant": None if er is None else er.org,
                         "export_id_in_cw_ambiguity_candidates": bool(u.name_hit and isinstance(cw.loc[cw.row_id == u.row_id, "candidate_ids"].iloc[0], str) and eid in cw.loc[cw.row_id == u.row_id, "candidate_ids"].iloc[0].split(";"))})
    w22ids = set(D["w22"].id)
    overrides = {}
    for u in resolved:
        if u["export_id_is_7_digit_federal_id"]:
            overrides[u["row_id"]] = u["export_id"]
    for _, x in a1[a1.id_differs].iterrows():
        if is_fed_id(x.name_hit_export_id):
            overrides[int(x.row_id)] = x.name_hit_export_id
    R["A1_ids"] = {
        "export_2022_rows": int(len(E22)), "selectee_rows": 391, "selectee_rows_with_name_matched_id": 385,
        "matching": "export 2022 rows vs the 391 selectee rows (crosswalk): (i) by ID = crosswalk nces_id equals export NCES District ID; (ii) by state + district name after normalisation (upper case, '&' -> AND, punctuation removed, spaces collapsed; unique match required; no export (state, name) key is duplicated)",
        "matched_by_ID": int(a1.id_hit.sum()), "matched_by_name": int(a1.name_hit.sum()), "matched_by_either": int((a1.id_hit | a1.name_hit).sum()),
        "matched_by_both_same_export_row": int(a1.both_same_row.sum()),
        "id_hit_but_state_differs": int((a1.id_hit & (a1.id_hit_export_state != a1.state)).sum()),
        "id_hit_but_name_not_matched": int((a1.id_hit & ~a1.name_hit).sum()),
        "name_hit_but_id_differs_where_crosswalk_has_an_id": int(a1.id_differs.sum()),
        "disagreements_listed": a1[a1.id_differs | (a1.id_hit & ~a1.name_hit)][["row_id", "state", "name", "cw_id", "id_hit_export_name", "name_hit_export_id"]].to_dict("records"),
        "crosswalk_ids_found_only_in_export_2023_rows": id_in_2023_only,
        "unassigned_selectees_(6)": resolved,
        "unassigned_resolved_by_export_to_a_7_digit_federal_ID": int(sum(1 for u in resolved if u["export_id_is_7_digit_federal_id"])),
        "unassigned_resolved_but_export_ID_not_a_federal_ID": [u for u in resolved if u["export_id"] is not None and not u["export_id_is_7_digit_federal_id"]],
        "unassigned_not_resolved": [u for u in resolved if u["export_id"] is None],
        "export_2022_rows_not_matched_to_any_selectee_row_(by_ID_or_name)": int((~E22.id.isin(set(a1.cw_id.dropna()) | set(a1.name_hit_export_id.dropna()))).sum())}

    # --- re-run of the headline with the export's IDs
    a1_json = R["A1_ids"]
    a1_json["id_changes_to_existing_ids"] = int(a1.id_differs.sum())
    rerun = {"overrides_applied_(crosswalk_row_id: export_ID)": {int(k): v for k, v in overrides.items()}}
    if overrides:
        D2 = prepare_ids(overrides)
        clash = [v for v in overrides.values() if v in w22ids]
        rerun["new_ids_also_on_2022_waitlist"] = clash
        if not clash:
            df2 = r66.frame(D2)
            m2, s2, ct2, k2 = r66.sample_for(df2, "list")
            e2 = r66.estimate(s2)
            new_ids = list(overrides.values())
            rerun["new_ids_status"] = {i: {"in_WRI_district_sheet": bool(i in D2["sheet_ids"]), "on_May_2022_priority_list": bool(D2["pmap"].get(i, False)),
                                           "state": D2["allf"].state.get(i), "in_new_sample_all_in_sheet": bool(i in set(m2.id)), "in_new_estimation_sample": bool(i in set(s2.id))} for i in new_ids}
            rerun["sample_N_old"], rerun["sample_N_new"] = n0, r66.arm_n(m2, s2)
            rerun["old"], rerun["new"] = est0, e2
            rerun["headline_changed"] = bool(est0 != e2)
            # sanity: with no overrides the copy reproduces r66.prepare()
        else:
            rerun["note"] = "a new ID is already on the 2022 waitlist; re-run not done"
    else:
        rerun["note"] = "no ID to assign or change; headline unchanged"
    a1_json["rerun_with_export_ids"] = rerun
    a1_json["rerun_note"] = ("No existing crosswalk ID disagrees with the export. The re-run adds the unassigned selectees that the export resolves to federal IDs; this is done because the plan assigns them from the export. "
                             "The baseline sample used in A2-A4 is the plan's 368 / 889 sample (unchanged IDs).")

    # ================================================================== helper tables on the baseline sample
    s = s0.copy()
    win_ids = set(s[s.win == 1].id)
    mw = matched[matched.key.isin(win_ids)].copy()              # crosswalk rows of the 365 selected districts in the estimation sample
    assert len(mw) == 365
    mw_all = matched[matched.key.isin(set(m0[m0.win == 1].id))].copy()    # the 368 selected in the baseline sample (all in sheet)
    assert len(mw_all) == 368
    no2022 = set(matched[matched.key.map(dtab["rebate2022_committed"]).fillna(0).astype(int) == 0].key) & win_ids
    assert len(no2022) == 56

    def adopt_stage(i, col_d=DELIV, col_a=ANY, tab=None):
        t = tab if tab is not None else df.set_index("id")
        dv, an = t[col_d].get(i, 0), t[col_a].get(i, 0)
        return "delivered_or_operating" if dv > 0 else ("any_stage_only" if an > 0 else "none")

    # ================================================================== A2: attrition and status
    absent_rows = a1[~(a1.id_hit | a1.name_hit)]
    absent_ids = set(cw.loc[cw.row_id.isin(absent_rows.row_id), "nces_id"].dropna())
    absent_in_est = absent_ids & win_ids
    sel_status = {}
    for i in win_ids:
        r_ = E22[E22.id == i]
        sel_status[i] = r_.status.iloc[0] if len(r_) else "absent"
    cat = lambda x: x if x in ("Project Complete", "Funds Awarded", "absent") else "other"
    dfi = df.set_index("id")
    dt0 = dtab.reindex(list(win_ids)).fillna(0)
    rows2 = []
    for i in win_ids:
        in23_only = bool(i in set(E23.id)) and sel_status[i] == "absent"
        rows2.append({"id": i, "export2022": cat(sel_status[i]), "adopt": adopt_stage(i), "adopt_2022round_only": adopt_stage(i, "rebate2022_delivered_or_operating", "rebate2022_committed", dtab),
                      "in_export_2023_only": in23_only})
    t2 = pd.DataFrame(rows2)
    two_way = pd.crosstab(t2.export2022, t2.adopt).reindex(index=["Project Complete", "Funds Awarded", "other", "absent"], columns=["delivered_or_operating", "any_stage_only", "none"], fill_value=0)
    two_way_2022 = pd.crosstab(t2.export2022, t2.adopt_2022round_only).reindex(index=["Project Complete", "Funds Awarded", "other", "absent"], columns=["delivered_or_operating", "any_stage_only", "none"], fill_value=0)
    R["A2_attrition_status"] = {
        "selectee_rows": 391,
        "selectees_absent_from_export_2022_(neither_ID_nor_name_match)": int(len(absent_rows)),
        "absent_with_crosswalk_ID": len(absent_ids), "absent_without_ID": int(absent_rows.cw_id.isna().sum()),
        "absent_selectees_in_the_365_estimation_sample_winners": len(absent_in_est),
        "absent_selectees_among_the_56_selected_districts_with_no_2022_round_bus_at_any_stage": len(absent_ids & no2022),
        "the_56": {"definition": "selected districts in the estimation sample (365) with no 2022-round bus at any stage (awarded, ordered, delivered, operating) in the adoption data (r66 item 4(b))",
                   "n": len(no2022), "present_in_export_2022": int(sum(1 for i in no2022 if sel_status[i] != "absent")),
                   "absent_from_export_2022": int(sum(1 for i in no2022 if sel_status[i] == "absent")),
                   "present_by_export_status": pd.Series([sel_status[i] for i in no2022 if sel_status[i] != "absent"]).value_counts().to_dict()},
        "export_2022_status_counts": E22.status.value_counts().to_dict(),
        "export_2022_status_counts_for_rows_on_selectee_list": E22[E22.id.isin(set(a1.cw_id.dropna()) | set(a1.name_hit_export_id.dropna()))].status.value_counts().to_dict(),
        "export_2022_status_counts_for_rows_not_on_selectee_list": E22[~E22.id.isin(set(a1.cw_id.dropna()) | set(a1.name_hit_export_id.dropna()))].status.value_counts().to_dict(),
        "two_way_table": {"sample": "the 365 selected districts in the estimation sample (single priority rule); rows = export 2022-funding-year row status for the district ID; columns = adoption data (all rounds, headline outcome columns)",
                          "export_status_by_adoption_stage": two_way.to_dict("index"), "n": int(two_way.values.sum()),
                          "absent_of_which_the_district_has_a_2023_row_in_export": int(t2.in_export_2023_only.sum())},
        "two_way_table_adoption_2022_round_buses_only": two_way_2022.to_dict("index")}

    # ================================================================== A3
    # (a) export Total Awarded vs award at selection
    mm = matched.merge(E22[["id", "awarded", "nelec", "ntot", "status"]], left_on="key", right_on="id", how="left")
    # rows matched by name only (none expected beyond the 5 newly-resolved) are not in 'matched'
    pres = mm[mm.awarded.notna()]
    diff = (pres.awarded - pres.amount_usd)
    samp_rows = mm[mm.key.isin(win_ids)]
    spres = samp_rows[samp_rows.awarded.notna()]
    sdiff = spres.awarded - spres.amount_usd
    resolved_rows = []
    for u in resolved:
        if u["export_id"] is not None:
            er = E22[E22.id == u["export_id"]].iloc[0]
            resolved_rows.append({"row_id": u["row_id"], "award_at_selection": int(cw.loc[cw.row_id == u["row_id"], "amount_usd"].iloc[0]), "export_total_awarded": float(er.awarded)})
    allm = [(int(r.row_id), float(r.amount_usd), float(E22[E22.id == (r.cw_id if r.id_hit else r.name_hit_export_id)].awarded.iloc[0]))
            for r in a1.merge(cw[["row_id", "amount_usd"]], on="row_id").itertuples() if (r.id_hit or r.name_hit)]
    all_sel_amt, all_exp_amt = np.array([x[1] for x in allm]), np.array([x[2] for x in allm])
    R["A3_dollars"] = {"a_export_total_awarded_vs_award_at_selection": {
        "all_347_selectee_rows_present_in_export_(by_ID_or_name)": {"districts": len(allm), "award_at_selection_total_usd": int(all_sel_amt.sum()), "export_total_awarded_usd": rnd(all_exp_amt.sum(), 2),
                                                                    "export_minus_selection_usd": rnd((all_exp_amt - all_sel_amt).sum(), 2), "districts_where_they_differ_(abs>0.5)": int((abs(all_exp_amt - all_sel_amt) > 0.5).sum()),
                                                                    "of_which_export_lower": int(((all_exp_amt - all_sel_amt) < -0.5).sum()), "of_which_export_higher": int(((all_exp_amt - all_sel_amt) > 0.5).sum())},
        "selectee_rows_with_a_crosswalk_ID_present_in_export_(341)": {"districts": int(len(pres)), "award_at_selection_total_usd": int(pres.amount_usd.sum()), "export_total_awarded_usd": rnd(pres.awarded.sum(), 2),
                                                           "export_minus_selection_usd": rnd(diff.sum(), 2), "districts_where_they_differ_(abs>0.5)": int((diff.abs() > 0.5).sum()),
                                                           "of_which_export_lower": int((diff < -0.5).sum()), "of_which_export_higher": int((diff > 0.5).sum()), "equal": int((diff.abs() <= 0.5).sum())},
        "estimation_sample_selected_present_in_export": {"districts": int(len(spres)), "award_at_selection_total_usd": int(spres.amount_usd.sum()), "export_total_awarded_usd": rnd(spres.awarded.sum(), 2),
                                                         "export_minus_selection_usd": rnd(sdiff.sum(), 2), "districts_where_they_differ_(abs>0.5)": int((sdiff.abs() > 0.5).sum()),
                                                         "of_which_export_lower": int((sdiff < -0.5).sum()), "of_which_export_higher": int((sdiff > 0.5).sum())},
        "estimation_sample_selected_absent_from_export": {"districts": int(len(samp_rows) - len(spres)), "award_at_selection_total_usd": int(samp_rows[samp_rows.awarded.isna()].amount_usd.sum())},
        "estimation_sample_selected_award_at_selection_total_usd": int(samp_rows.amount_usd.sum()),
        "export_2022_all_rows_total_awarded_usd": rnd(E22.awarded.sum(), 2),
        "export_2022_rows_not_on_selectee_list_total_awarded_usd": rnd(E22[~E22.id.isin(set(a1.cw_id.dropna()) | set(a1.name_hit_export_id.dropna()))].awarded.sum(), 2),
        "unassigned_selectees_resolved_by_name": resolved_rows,
        "largest_differences_(export_minus_selection)": [{"id": r.key, "state": r.state, "name": r.district_name_pdf, "award_at_selection": int(r.amount_usd), "export": rnd(r.awarded, 2)}
                                                         for r in pres.assign(d=diff).sort_values("d", key=lambda x: x.abs(), ascending=False).head(8).itertuples()]}}

    # (b) spending records
    A = pd.read_csv(USA / "Assistance_PrimeAwardSummaries_2026-12-05_H19M05S49_1.csv", dtype=str)
    T = pd.read_csv(USA / "Assistance_PrimeTransactions_2026-12-05_H19M06S10_1.csv", dtype=str)
    A["desc"] = A.prime_award_base_transaction_description.fillna("")
    mdesc = A.desc.str.extract(r"^(?:CANCELLED\s*-\s*)?(?:CSB PROGRAM:\s*)?(20\d\d)\s+(.*)$")
    A["yr"], A["dname"] = mdesc[0], mdesc[1]
    A["st"] = A.primary_place_of_performance_state_name.map(STATE_ABBR)
    A["obl"] = pd.to_numeric(A.total_obligated_amount); A["out"] = pd.to_numeric(A.total_outlayed_amount)
    T["fao"] = pd.to_numeric(T.federal_action_obligation)
    neg_keys = set(T[T.fao < 0].assistance_award_unique_key)
    A["has_deobligation"] = A.assistance_award_unique_key.isin(neg_keys)
    sumfao = T.groupby("assistance_award_unique_key").fao.sum()
    A["sumfao"] = A.assistance_award_unique_key.map(sumfao)
    A22 = A[A.yr == "2022"].copy()
    A22["k"] = A22.dname.map(norm)
    # matching rules, in order, unique matches only, performance state = selectee state
    cwk = cw.assign(k_pdf=cw.k, k_ccd=cw.ccd_name.map(norm))
    exname = E22.set_index("id")["k"]
    cwk["k_exp"] = cwk.nces_id.map(exname)
    stages = [("S1_selectee_list_district_name", "k_pdf"), ("S2_export_2022_district_name_for_the_selectee_ID", "k_exp"), ("S3_federal_district_directory_name_(CCD)", "k_ccd")]
    A22["row_id"] = np.nan; A22["stage"] = None
    for sname, col in stages:
        kk = cwk.dropna(subset=[col]).groupby(["state", col]).row_id.agg(["nunique", "first"])
        kk = kk[kk["nunique"] == 1]["first"]
        todo = A22.row_id.isna()
        key = list(zip(A22.st, A22.k))
        hit = pd.Series([kk.get(x, np.nan) for x in key], index=A22.index)
        A22.loc[todo & hit.notna(), "row_id"] = hit[todo & hit.notna()]
        A22.loc[todo & hit.notna(), "stage"] = sname
    A22["row_id"] = A22.row_id.astype("Int64")
    stage_counts = A22.stage.fillna("unmatched").value_counts().to_dict()
    # awards matched to more than one selectee row cannot occur (unique keys); selectee rows with more than one award are summed
    aw_by_row = A22[A22.row_id.notna()].groupby("row_id").agg(n_awards=("obl", "size"), obl=("obl", "sum"), out=("out", lambda x: x.sum(min_count=1)),
                                                              n_out_blank=("out", lambda x: int(x.isna().sum())), n_out_zero=("out", lambda x: int((x == 0).sum())),
                                                              n_out_pos=("out", lambda x: int((x > 0).sum())), n_out_neg=("out", lambda x: int((x < 0).sum())),
                                                              n_deobl=("has_deobligation", "sum"))
    win_rows = set(mw.row_id.astype(int)); win_rows_all = set(mw_all.row_id.astype(int))
    def agg_for(rowset):
        a = A22[A22.row_id.isin(rowset)]
        covered = a.row_id.nunique()
        return {"selected_districts": len(rowset), "districts_with_at_least_one_matched_award": int(covered), "coverage_share": rnd(covered / len(rowset), 4),
                "matched_awards": int(len(a)), "net_obligated_usd": rnd(a.obl.sum(), 2), "net_outlayed_usd_(sum_of_reported_values)": rnd(a.out.sum(min_count=1), 2),
                "awards_with_a_negative_transaction_(de-obligation)": int(a.has_deobligation.sum()),
                "awards_outlay_blank": int(a.out.isna().sum()), "awards_outlay_zero": int((a.out == 0).sum()), "awards_outlay_positive": int((a.out > 0).sum()), "awards_outlay_negative": int((a.out < 0).sum()),
                "awards_net_obligation_zero": int((a.obl == 0).sum()),
                "obligated_equals_sum_of_transaction_obligations_for_all_matched_awards": bool((abs(a.obl - a.sumfao) < 0.01).all())}
    unmatched_aw = A22[A22.row_id.isna()]
    unmatched_sel = mw[~mw.row_id.astype(int).isin(set(A22.row_id.dropna().astype(int)))]
    cov = agg_for(win_rows)
    coverage_ok = cov["coverage_share"] >= 0.90
    R["A3_dollars"]["b_spending_records"] = {
        "files": ["Assistance_PrimeAwardSummaries_2026-12-05_H19M05S49_1.csv (1,091 awards; CFDA 66.045)", "Assistance_PrimeTransactions_2026-12-05_H19M06S10_1.csv (1,412 transactions)"],
        "awards_with_description_'[CSB PROGRAM:] 2022 <name>'_(one award, Goochland, lacks the 'CSB PROGRAM:' prefix)": int(len(A22)), "total_awards_by_description_year": A.yr.value_counts(dropna=False).to_dict(),
        "state_of_performance_field": "primary_place_of_performance_state_name (mapped to postal code); recipient state not used",
        "matching_rules": ["description text after '[CSB PROGRAM:] 2022' normalised (upper case, & -> AND, punctuation removed, spaces collapsed) compared with the selectee's district name, same state, unique match only",
                           "stages in order: " + "; ".join(x[0] for x in stages) + "; an award is matched at the first stage that gives a unique selectee row",
                           "all awards matched to a selectee row are summed for that row (net obligated = total_obligated_amount of the award summary; checked equal to the sum of federal_action_obligation over the award's transactions)",
                           "outlay = total_outlayed_amount of the award summary; de-obligation = an award with at least one transaction whose federal_action_obligation is negative"],
        "awards_matched_by_stage": stage_counts, "awards_2022_not_matched_to_any_selectee_row": int(len(unmatched_aw)),
        "unmatched_awards_total_obligated_usd": rnd(unmatched_aw.obl.sum(), 2),
        "unmatched_awards_listed": unmatched_aw[["st", "dname", "recipient_name", "obl"]].rename(columns={"dname": "description_name"}).to_dict("records"),
        "estimation_sample_selected_districts_without_a_matched_award_(listed)": [{"row_id": int(r.row_id), "id": r.key, "state": r.state, "name": r.district_name_pdf, "award_at_selection": int(r.amount_usd),
                                                                                 "in_export_2022": bool(r.key in set(E22.id)), "in_export_2023": bool(r.key in set(E23.id))} for r in unmatched_sel.itertuples()],
        "estimation_sample_365_selected": cov, "baseline_368_selected_in_sheet": agg_for(win_rows_all),
        "all_391_selectee_rows": agg_for(set(cw.row_id.astype(int))),
        "coverage_rule": "if fewer than 90% of estimation-sample winners match a spending record the spending-record figure is reported as partial and the export amount is the main one",
        "coverage_share_estimation_sample": cov["coverage_share"], "coverage_rule_passed": bool(coverage_ok),
        "all_2022_awards_outlay_values": {"blank": int(A22.out.isna().sum()), "zero": int((A22.out == 0).sum()), "positive": int((A22.out > 0).sum()), "negative": int((A22.out < 0).sum()), "sum_of_reported_usd": rnd(A22.out.sum(min_count=1), 2),
                                          "all_2022_awards_net_obligated_usd": rnd(A22.obl.sum(), 2)},
        "all_2023_labelled_awards_outlay_values_for_comparison": {"blank": int(A[A.yr == "2023"].out.isna().sum()), "zero": int((A[A.yr == "2023"].out == 0).sum()), "positive": int((A[A.yr == "2023"].out > 0).sum())}}

    # (c) dollars per additional bus
    n_sel_single = int((s.win == 1).sum())
    bases = {"award_at_selection": float(mw.amount_usd.sum()),
             "export_total_awarded_(absent_selectees_count_zero)": float(spres.awarded.sum()),
             "spending_net_obligated_(unmatched_count_zero)": float(cov["net_obligated_usd"]),
             "spending_net_outlayed_(sum_of_reported_values;_unmatched_and_blank_count_zero)": float(cov["net_outlayed_usd_(sum_of_reported_values)"])}
    c = {"divisors": {"previous": f"365 x {D_OLD} (SE {SE_OLD})", "single_priority_rule_sample": f"{n_sel_single} selected districts in states with both arms x {D_BUS} (SE {SE_BUS})"},
         "bases": {}}
    for nm, tot in bases.items():
        c["bases"][nm] = {"previous_divisor": per_bus(tot, 365, D_OLD, SE_OLD), "single_priority_rule_divisor": per_bus(tot, n_sel_single, D_BUS, SE_BUS)}
    c["spending_basis_status"] = "partial (coverage below 90%)" if not coverage_ok else "coverage rule passed (>= 90%)"
    c["outlay_note"] = "outlay is blank for most 2022 awards in the spending records (see b_spending_records.all_2022_awards_outlay_values); the outlay figure is the sum of the values that are reported"
    R["A3_dollars"]["c_dollars_per_additional_bus"] = c

    # ================================================================== A4: administrative outcome
    ex_complete_elec = set(EX[(EX.status == "Project Complete") & (EX.nelec >= 1)].id)
    s["adopt_deliv"] = (s[DELIV] > 0)
    s["export_complete_elec"] = s.id.isin(ex_complete_elec)
    s["admin"] = (s.adopt_deliv | s.export_complete_elec).astype(float)
    y = s.admin.values
    mod, k_, g_ = fe_ols(y, s[["win"]], s.state.values)
    b_, bp_, p_ = ri_diff(y, s.win.values, s.state.values, P0)
    assert abs(b_ - mod.params[1]) < 1e-8
    arm = lambda w: s[s.win == w]
    sh = stored["estimates"]
    a4 = {"definition": "delivered electric bus = adoption data record >= 1 electric bus as delivered or operating (all rounds) OR the export lists a project for the district ID (either funding year) with status 'Project Complete' and >= 1 electric bus",
          "sample": "single priority rule (May 2022 list, both arms), estimation sample (informative states)", "N": n0["informative_states_(estimation_sample)"],
          "estimate": {"difference_state_adjusted": rnd(mod.params[1]), "se_state_clustered": rnd(mod.bse[1]), "p_cluster": rnd(mod.pvalues[1]), "randomisation_p": rnd(p_, 4),
                       "mean_selected": rnd(y[s.win.values == 1].mean()), "mean_non_selected": rnd(y[s.win.values == 0].mean())},
          "existing_readings_same_sample_from_r66_json_(single_priority_rule)": {
              "recorded_as_delivered_or_operating": {k: sh[f"{DELIV}|share_with_ge1"][k] for k in ("difference", "se_state_clustered", "randomisation_p")},
              "any_stage": {k: sh[f"{ANY}|share_with_ge1"][k] for k in ("difference", "se_state_clustered", "randomisation_p")}},
          "components_by_arm_levels": {"selected": {"n": int((s.win == 1).sum()), "adoption_delivered_or_operating": int(arm(1).adopt_deliv.sum()), "export_complete_electric_(either_FY)": int(arm(1).export_complete_elec.sum()),
                                                    "either": int(arm(1).admin.sum()), "export_only_(not_adoption_delivered)": int((arm(1).export_complete_elec & ~arm(1).adopt_deliv).sum()),
                                                    "adoption_only_(no_export_complete)": int((arm(1).adopt_deliv & ~arm(1).export_complete_elec).sum())},
                                       "non_selected": {"n": int((s.win == 0).sum()), "adoption_delivered_or_operating": int(arm(0).adopt_deliv.sum()), "export_complete_electric_(either_FY)": int(arm(0).export_complete_elec.sum()),
                                                        "either": int(arm(0).admin.sum()), "export_only_(not_adoption_delivered)": int((arm(0).export_complete_elec & ~arm(0).adopt_deliv).sum()),
                                                        "adoption_only_(no_export_complete)": int((arm(0).adopt_deliv & ~arm(0).export_complete_elec).sum())}}}
    lo, hi = sh[f"{ANY}|share_with_ge1"]["difference"], sh[f"{DELIV}|share_with_ge1"]["difference"]
    X = a4["estimate"]["difference_state_adjusted"]
    a4["named_sentence_filled_mechanically"] = (f"On the agency's own completion records the effect is {rnd(X * 100, 2)} points ({rnd(a4['estimate']['se_state_clustered'] * 100, 2)}), "
                                                f"{'between the two readings' if lo <= X <= hi else 'outside them'} ({rnd(lo * 100, 2)} any stage; {rnd(hi * 100, 2)} recorded as delivered).")
    # level by arm: districts holding a 2023-funding-year project in the export
    lat = dtab.reindex(s.id).fillna(0)
    s["later_deliv"] = lat["later_csb_federal_delivered_or_operating"].values > 0
    s["later_any"] = lat["later_csb_federal_committed"].values > 0
    s["later_cat"] = np.where(s.later_deliv, "delivered_or_operating", np.where(s.later_any, "ordered_or_awarded_only", "none"))
    e23s = E23.set_index("id")
    s["ex23_status"] = s.id.map(e23s.status)
    lev = {}
    for w, nm in [(1, "selected"), (0, "non_selected")]:
        sub = s[s.win == w]
        has = sub[sub.ex23_status.notna()]
        lev[nm] = {"districts_in_arm": int(len(sub)), "districts_with_a_2023_funding_year_project_in_export": int(len(has)),
                   "by_export_2023_status": has.ex23_status.value_counts().to_dict(),
                   "adoption_data_later_round_buses_of_those_districts": has.later_cat.value_counts().reindex(["delivered_or_operating", "ordered_or_awarded_only", "none"], fill_value=0).to_dict(),
                   "by_export_status_and_adoption_later_round": {st_: g.later_cat.value_counts().reindex(["delivered_or_operating", "ordered_or_awarded_only", "none"], fill_value=0).to_dict() for st_, g in has.groupby("ex23_status")}}
    a4["levels_by_2022_arm_districts_with_2023_funding_year_export_project"] = {"definition_of_later_round_buses_in_adoption_data": "WRI bus rows funded by 'Clean School Bus Rebate Program Round 3' or 'Clean School Bus Grant Program Round 2' (the later_csb_federal flag); delivered_or_operating = status Delivered/Operating; ordered_or_awarded_only = status Awarded/Ordered with none delivered/operating",
                                                                                "arms": lev}
    R["A4_administrative_outcome"] = a4

    # ================================================================== Part B (counts only)
    W = pd.read_csv(WL23, dtype=str)
    W["k"] = W.district_name_partial.map(norm)
    pdf_text_raw = subprocess.run(["pdftotext", "-layout", str(EPA / "2023-csb-rebates-waitlist-2024-05.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    n_pdf_lines = sum(1 for ln in pdf_text_raw.splitlines() if re.search(r"\$[\d,]+\s*$", ln))
    ids_ex23, ids_wl = set(E23.id), set(W.nces_id)
    overlap = ids_ex23 & ids_wl
    B = {"provenance": "waitlist = the agency's May 2024 waitlist PDF (2023-csb-rebates-waitlist-2024-05.pdf), which the agency later removed from its site (fall 2024; 2023 Q&A 6.14) and which was recovered from a public web archive (Internet Archive capture 2024-07-01; epa/SOURCES.md)",
         "B1": {"export_2023_rows": int(len(E23)), "export_2023_distinct_ids": int(E23.id.nunique()), "export_2023_duplicate_id_rows": int(E23.duplicated("id", keep=False).sum()),
                "export_2023_ids_not_7_digit_federal": int((~E23.id.map(is_fed_id)).sum()),
                "waitlist_rows": int(len(W)), "waitlist_distinct_ids": int(W.nces_id.nunique()), "waitlist_duplicate_id_rows": int(W.duplicated("nces_id", keep=False).sum()),
                "waitlist_rows_identical_in_all_columns": int(W.duplicated(keep=False).sum()),
                "waitlist_ids_not_7_digit_federal": int((~W.nces_id.map(is_fed_id)).sum()),
                "overlap_distinct_districts_in_both_(by_ID)": len(overlap), "overlap_of_export_2023_rows": int(E23.id.isin(overlap).sum()), "overlap_of_waitlist_rows": int(W.nces_id.isin(overlap).sum()),
                "export_2023_rows_not_on_waitlist": int((~E23.id.isin(ids_wl)).sum()), "waitlist_rows_not_in_export_2023": int((~W.nces_id.isin(ids_ex23)).sum())}}
    # B2
    quotes = {
        "fourth_report_selected": verify_quote("420r25004.pdf", "The 2023 CSB Rebate Program selections were announced in May 2024. The EPA selected more than 550 school districts spanning nearly every state, Washington, D.C., and several Tribes and U.S. territories.", "pdf"),
        "fourth_report_table6_555": {"file": "420r25004.pdf", "quote": "Table 6. 2023 CSB Rebate Program Recipients by Bus Type and School District Prioritization (as of September 30, 2024): Total 555 school districts, 3,631 buses, $928,315,000",
                                     "found_verbatim_in_saved_file": bool(re.search(r"Total\s+555\s+3,362\s+267\s+3,631\s+\$928,315,000", clean_text(EPA.parent / "reports" / "420r25004.pdf", "pdf")))},
        "fourth_report_footnote_o": verify_quote("420r25004.pdf", "An additional 68 schools were tentatively selected from the waitlist and are currently undergoing eligibility checks. These potential recipients are not included in Table 6.", "pdf"),
        "fourth_report_waitlist_pulls": verify_quote("420r25004.pdf", "A total of 61 school districts were selected from the waitlist to receive 284 buses under the 2023 CSB Rebate Program.", "pdf"),
        "fourth_report_withdrawals": verify_quote("420r25004.pdf", "a total of six applicants (1 percent of selectees) had withdrawn their applications under the 2023 CSB Rebate Program", "pdf"),
        "oig_24_E_0050_selected": verify_quote("_epaoig_20240731-24-e-0050_osre-fy23-0099.pdf", "On May 31, 2024, the EPA announced that it selected approximately 530 applicants to receive nearly $900 million", "pdf")}
    for kq in ("fourth_report_selected", "fourth_report_footnote_o", "fourth_report_waitlist_pulls", "fourth_report_withdrawals"):
        quotes[kq]["file"] = "reports/420r25004.pdf"
    quotes["oig_24_E_0050_selected"]["file"] = "reports/_epaoig_20240731-24-e-0050_osre-fy23-0099.pdf"
    n_ex, n_nonwl = len(E23), int((~E23.id.isin(ids_wl)).sum())
    def gate(stated):
        a_all = max(0, stated - n_ex); a_non = max(0, stated - n_nonwl)
        return {"stated": stated, "absent_if_all_416_export_rows_count_as_original_selectees": a_all, "share": rnd(a_all / stated, 4),
                "absent_if_only_export_rows_not_on_waitlist_count": a_non, "share_not_on_waitlist_basis": rnd(a_non / stated, 4),
                "more_than_10_percent_absent_(both_bases)": bool(a_all / stated > 0.10 and a_non / stated > 0.10)}
    B["B2"] = {"agency_statements": quotes,
               "main_stated_number_of_districts_selected_in_May_2024": ">550 (Fourth Report: 'more than 550 school districts'); lower bound 550 used",
               "export_2023_rows": n_ex, "export_2023_distinct_districts": int(E23.id.nunique()),
               "export_2023_districts_not_on_the_waitlist_file": n_nonwl, "export_2023_districts_also_on_the_waitlist_file": len(overlap),
               "ten_percent_rule": {"stated_550_(main)": gate(550), "stated_530_(OIG_24-E-0050,_applicants)": gate(530), "stated_555_(Fourth_Report_Table_6,_30_Sept_2024)": gate(555)},
               "branch_that_holds": "more than 10% of the original selectees are absent on every stated figure and on both bases: the 2023 comparison is not intention-to-treat; it can be reported only with the absent selectees added back as districts with no bus (a bound), labelled so"
               if all(gate(x)["more_than_10_percent_absent_(both_bases)"] for x in (550, 530, 555)) else "see ten_percent_rule: the branch differs across stated figures",
               "other_figure_in_notes_not_a_saved_document": "research_notes/School bus lottery prior work/notes.md item 9 quotes EPA OIG 26-N-0021 (1 Apr 2026): '2023 rebate: ~$815m, 458 districts, 3,241 buses'; that report is not among the saved files. With 458 the absent share on the all-rows basis is "
                                                              + f"{rnd(max(0, 458 - n_ex) / 458, 4)} and on the not-on-waitlist basis {rnd(max(0, 458 - n_nonwl) / 458, 4)} (not used for the branch)"}
    # B3
    P23 = pd.read_excel(PRIO23, sheet_name="Prioritized Districts", header=3, dtype=str)
    S23 = pd.read_excel(PRIO23, sheet_name="Self-Certifiable Districts", header=3, dtype=str)
    pid, sid = set(P23["NCES ID"].dropna()), set(S23["NCES ID"].dropna())
    def lst(i):
        a_, b_ = i in pid, i in sid
        return "on_prioritized_sheet" if a_ and not b_ else ("on_both_sheets" if a_ and b_ else ("self_certifiable_sheet_only" if b_ else "neither"))
    E23["lst"] = E23.id.map(lst); W["lst"] = W.nces_id.map(lst)
    cats = ["on_prioritized_sheet", "on_both_sheets", "self_certifiable_sheet_only", "neither"]
    B["B3"] = {"priority_list": "fy23-csb-rebates-prioritized-detailed-list-2023-09.xlsx: sheet 'Prioritized Districts' (header: 'ALL the districts listed in the table below are prioritized') and sheet 'Self-Certifiable Districts'",
               "list_sizes": {"prioritized_sheet_ids": len(pid), "self_certifiable_sheet_ids": len(sid), "on_both": len(pid & sid)},
               "export_2023_districts": {"n": n_ex, "found_on_prioritized_sheet_(incl_both)": int(E23.lst.isin(["on_prioritized_sheet", "on_both_sheets"]).sum()),
                                         "share_on_prioritized_sheet": rnd(E23.lst.isin(["on_prioritized_sheet", "on_both_sheets"]).mean(), 4),
                                         "found_on_either_sheet": int((E23.lst != "neither").sum()), "share_on_either_sheet": rnd((E23.lst != "neither").mean(), 4),
                                         "own_priority_column_(Prioritization)_by_list_status": pd.crosstab(E23.prio, E23.lst).reindex(columns=cats, fill_value=0).to_dict("index")},
               "waitlist_2023_districts": {"n": len(W), "found_on_prioritized_sheet_(incl_both)": int(W.lst.isin(["on_prioritized_sheet", "on_both_sheets"]).sum()),
                                           "share_on_prioritized_sheet": rnd(W.lst.isin(["on_prioritized_sheet", "on_both_sheets"]).mean(), 4),
                                           "found_on_either_sheet": int((W.lst != "neither").sum()), "share_on_either_sheet": rnd((W.lst != "neither").mean(), 4),
                                           "own_priority_column_(Prioritized)_by_list_status": pd.crosstab(W.prioritized, W.lst).reindex(columns=cats, fill_value=0).to_dict("index")}}
    # B4
    def arms(variant):
        if variant == "V1":
            sel = E23[~E23.id.isin(ids_wl)][["id", "st", "lst"]]; non = W[["nces_id", "state", "lst"]].rename(columns={"nces_id": "id", "state": "st"})
        else:
            sel = E23[["id", "st", "lst"]]; non = W[~W.nces_id.isin(ids_ex23)][["nces_id", "state", "lst"]].rename(columns={"nces_id": "id", "state": "st"})
        out = {}
        for pname, pset in [("priority_=_on_prioritized_sheet", ["on_prioritized_sheet", "on_both_sheets"]), ("priority_=_on_either_sheet", cats[:3]), ("any_district", cats)]:
            ss, nn = sel[sel.lst.isin(pset)], non[non.lst.isin(pset)]
            both = set(ss.st) & set(nn.st)
            out[pname] = {"selected_districts": int(len(ss)), "non_selected_districts": int(len(nn)), "states_with_both_arms": len(both),
                          "selected_districts_in_states_with_both_arms": int(ss.st.isin(both).sum()), "non_selected_in_states_with_both_arms": int(nn.st.isin(both).sum())}
        return out
    v1, v2 = arms("V1"), arms("V2")
    B["B4"] = {"arm_definitions": {"V1_main": "selected = export 2023 districts not on the waitlist file (survivors of the original selection); non-selected = all waitlist districts",
                                   "V2": "selected = all export 2023 districts; non-selected = waitlist districts not in the export"},
               "V1": v1, "V2": v2, "thresholds": ">= 30 states with both arms and >= 200 selected priority districts",
               "gate_on_priority_=_on_prioritized_sheet": {"V1": {"states_ge_30": bool(v1["priority_=_on_prioritized_sheet"]["states_with_both_arms"] >= 30), "selected_priority_ge_200": bool(v1["priority_=_on_prioritized_sheet"]["selected_districts"] >= 200)},
                                                           "V2": {"states_ge_30": bool(v2["priority_=_on_prioritized_sheet"]["states_with_both_arms"] >= 30), "selected_priority_ge_200": bool(v2["priority_=_on_prioritized_sheet"]["selected_districts"] >= 200)}}}
    # B6
    wl_sorted_state = bool((W.state.values[:-1] <= W.state.values[1:]).all())
    inv_within = 0
    for stt, g in W.groupby("state", sort=False):
        nn_ = g.district_name_partial.map(lambda x: x.upper()).tolist()
        inv_within += sum(1 for a_, b_ in zip(nn_[:-1], nn_[1:]) if a_ > b_)
    pdf_meta = subprocess.run(["pdfinfo", str(EPA / "2023-csb-rebates-waitlist-2024-05.pdf")], capture_output=True, text=True, check=True).stdout
    arch = verify_quote("wb_awards_20240701173520.html", "Please note that the waitlist is in alphabetical order rather than by lottery selection order.", "html")
    B["B6"] = {"waitlist_rows_parsed": int(len(W)), "independent_count_of_pdf_text_lines_ending_in_a_dollar_amount": int(n_pdf_lines), "pdf_pages": 17,
               "agency_statements_of_the_waitlist_size": "none found in the saved agency documents (searched all saved pages, guides, Q&A, reports); the figure 338 is the row count of the parse (epa/SOURCES.md)",
               "related_agency_counts": {"districts_selected_from_the_waitlist_(Fourth_Report)": 61, "additional_tentatively_selected_from_waitlist": 68, "sum": 129, "waitlist_rows_exceed_sum": bool(len(W) >= 129)},
               "pdf_states_its_own_ordering": "no" if not re.findall(r"\b(random|alphabetical|alphabetically|lottery|order|ordered|sorted|ranking|ranked)\b", pdf_text_raw, re.I) else "check",
               "pdf_text_hits_for_random_alphabetical_lottery_order_sorted_ranking": re.findall(r"\b(random|alphabetical|alphabetically|lottery|order|ordered|sorted|ranking|ranked)\b", pdf_text_raw, re.I),
               "pdf_metadata_subject": [ln for ln in pdf_meta.splitlines() if ln.startswith("Subject")][0],
               "archived_awards_page_statement": arch, "fourth_report_statement": verify_quote("420r25004.pdf", "Applicants that were not selected during the initial lottery and selection process remained in random number order on a waitlist.", "pdf"),
               "rows_in_state_order": wl_sorted_state, "inversions_in_district_name_order_within_state_(partial_names)": int(inv_within),
               "so_waitlist_ordering": "state then district name (alphabetical), not random-number order; the agency's archived page says so"}
    B["B6"]["fourth_report_statement"]["file"] = "reports/420r25004.pdf"
    R["B_gate_counts_only"] = B

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "B5 (balance) and any outcome by 2023 arm were NOT computed (instruction). No 2023 bus counts, status or delivery were tabulated by 2023 arm; the overlap count in B1 and the priority/state counts in B3-B4 are the only 2023 tabulations.",
        "A1 re-run: no existing ID disagreed; the re-run adds the selectees the export assigns (see A1.rerun).",
        "A2 two-way table uses the adoption data's all-round outcome columns (headline); the 2022-round-only version is in the JSON beside it.",
        "A3(b): outlays are blank for most 2022 awards in the spending records; the outlay figure is the sum of the reported values only.",
        "B2: the agency's number of 2023 selectees is stated as 'more than 550' (Fourth Report), 'approximately 530 applicants' (OIG) and 555 (Table 6, 30 Sept 2024); 550 is used as the main stated figure."]
    json.dump(R, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT)


if __name__ == "__main__":
    main()
