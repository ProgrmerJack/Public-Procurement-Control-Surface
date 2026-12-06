"""R82: the 2023 school-bus lottery, executed as specified in results/revival/R82_LOTTERY_2023_ESTIMATION_PLAN.md, with the section
"Amendment after review" governing (ten changes). Executor: no specification added.

Run:  python3 -I scripts/revival/r82_lottery_2023.py
Outputs: results/revival/r82_stage_a.json, results/revival/r82_analysis_sample_2023.csv (+ .sha256), and, only if Stage A passes,
         results/revival/r82_lottery_2023.json

STAGE A uses no outcome of any kind: the award table is read with usecols = (Funding Year, NCES District ID) and only the Funding Year 2022 rows
are kept (2022-round holders, for exclusion); the adoption data's bus sheet is read with usecols = (LEA ID, status, quarter delivered, quarter first
operating) and used only for the pre-draw covariate "a bus delivered or operating by 2023 Q4" (date <= 2023 Q4); nothing dated later is used.
Hard stop between stages: priority-group precision half-width > 15 points or fewer than 60 districts in either arm -> Stage B is not run.

Reuse (imported, never edited): r54_school_bus_lottery (loaders, covariates, ID helpers, make_perms/demean), r68_award_records (STATE_ABBR).
"""
import hashlib, importlib.util, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "revival"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r54 = load("r54_school_bus_lottery")
r68 = load("r68_award_records")
rnd, make_perms, demean = r54.rnd, r54.make_perms, r54.demean

ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
SEED, NDRAW = 20261206, 2000
M81B = RES / "r81b_announced_2023_matched.csv"
WAIT23 = ZD / "epa" / "derived" / "waitlist_2023_parsed_from_pdf.csv"
PRIO_XLSX = EPA / "fy23-csb-rebates-prioritized-detailed-list-2023-09.xlsx"
GUIDE = EPA / "fy23_program_guide_P101HJVJ.pdf"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
EXPORT = next((ZD / "epa_awards_export_user" / "raw").glob("*.xlsx"))
RELEASES = ZD / "epa_sel2023" / "releases"
WRI = r54.WRI
OUT_A = RES / "r82_stage_a.json"
OUT_CSV = RES / "r82_analysis_sample_2023.csv"
OUT_SHA = RES / "r82_analysis_sample_2023.sha256"
OUT_B = RES / "r82_lottery_2023.json"
Q_2023Q4 = 2023 * 4 + 3
GROUPS = ["priority", "standard", "selfcert_only"]
ELEC_RATE = {"priority": 345000, "standard": 200000, "selfcert_only": None}   # large (class 7+) electric rate, programme guide Table 4
COVS = ["log_enrol", "pov_rate", "loc_suburb", "loc_town", "loc_rural", "applied_2022", "delivered_by_2023q4", "buses"]
ADJ = ["log_enrol", "pov_rate", "loc_suburb", "loc_town", "loc_rural", "applied_2022", "delivered_by_2023q4"]   # point 7 covariates
NOTES = []


# ======================================================================================= generic helpers
def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fe_fit(y, X, strata, cov_type="HC1"):
    """OLS of y on [X columns] with stratum fixed effects; heteroskedasticity-robust SE (HC1). X: DataFrame. Returns fitted model (params: const, X..., dummies)."""
    st = pd.Series(np.asarray(strata)).reset_index(drop=True)
    D = pd.get_dummies(st, drop_first=True, dtype=float)
    Z = pd.concat([X.reset_index(drop=True).astype(float), D], axis=1)
    Z.insert(0, "const", 1.0)
    return sm.OLS(np.asarray(y, float), Z.values).fit(cov_type=cov_type)


def design_matrix(X, strata):
    st = pd.Series(np.asarray(strata)).reset_index(drop=True)
    D = pd.get_dummies(st, drop_first=True, dtype=float)
    Z = pd.concat([X.reset_index(drop=True).astype(float), D], axis=1)
    Z.insert(0, "const", 1.0)
    return Z.values


def stratified_cells(df):
    """strata with both arms -> index mask"""
    ct = df.groupby("stratum").selected.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return df.stratum.isin(keep)


def joint_f(Xd, wd, n_strata, n):
    """F of covariates (already demeaned within stratum, Xd n x k) in wd ~ Xd + stratum FE."""
    k = Xd.shape[1]
    b = np.linalg.lstsq(Xd, wd, rcond=None)[0]
    ess = float(wd @ Xd @ b); rss = float(wd @ wd) - ess
    return (ess / k) / (rss / (n - k - n_strata))


# ======================================================================================= STAGE A
def build_sample():
    """Everything in Stage A: no outcome of any kind."""
    log = {}
    # ---------------------------------------------------------------- agency priority lists (September 2023)
    xl = pd.ExcelFile(PRIO_XLSX)
    P = pd.read_excel(PRIO_XLSX, sheet_name="Prioritized Districts", header=3, dtype=str)
    S = pd.read_excel(PRIO_XLSX, sheet_name="Self-Certifiable Districts", header=3, dtype=str)
    assert P["NCES ID"].notna().all() and S["NCES ID"].notna().all()
    nonstd = {"prioritized": sorted(P["NCES ID"][~P["NCES ID"].map(lambda v: bool(re.fullmatch(r"\d{7}", v)))]),
              "self_certifiable": sorted(S["NCES ID"][~S["NCES ID"].map(lambda v: bool(re.fullmatch(r"\d{7}", v)))])}
    assert P["NCES ID"].is_unique and S["NCES ID"].is_unique
    Pset, Sset = set(P["NCES ID"]), set(S["NCES ID"])
    log["priority_lists_file"] = {
        "file": PRIO_XLSX.name, "sheets": xl.sheet_names,
        "prioritized_sheet": {"name": "Prioritized Districts", "header_row_0based": 3, "rows": int(len(P)), "id_field": "NCES ID (all present, unique; non-7-digit codes listed in non_7_digit_ids)",
                              "columns": P.columns.tolist()},
        "self_certifiable_sheet": {"name": "Self-Certifiable Districts", "header_row_0based": 3, "rows": int(len(S)), "id_field": "NCES ID (all present, unique)",
                                   "columns": S.columns.tolist()},
        "non_7_digit_ids": nonstd, "ids_on_both_sheets": int(len(Pset & Sset)),
        "group_rule": "priority = NCES ID on 'Prioritized Districts'; standard = on neither sheet; selfcert_only = on 'Self-Certifiable Districts' and not on 'Prioritized Districts'"}

    def group_of(i):
        return "priority" if i in Pset else ("selfcert_only" if i in Sset else "standard")

    # ---------------------------------------------------------------- selected (announced) rows
    sel = pd.read_csv(M81B, dtype=str)
    assert len(sel) == 533
    sel["dollars_n"] = pd.to_numeric(sel.dollars)
    sel["buses_n"] = pd.to_numeric(sel.buses)
    n_rows = len(sel)
    unm = sel.r81b_district_id.isna()
    log["selected_rows"] = {"announced_rows": int(n_rows), "unmatched_rows_(left_out)": int(unm.sum()), "matched_rows": int((~unm).sum()),
                            "distinct_matched_ids": int(sel.r81b_district_id.nunique())}
    sm_ = sel[~unm].copy()
    sm_["id"] = sm_.r81b_district_id
    sm_["group"] = sm_.id.map(group_of)
    log["selected_rows"]["matched_rows_by_group_(before_any_other_exclusion)"] = sm_.group.value_counts().reindex(GROUPS).fillna(0).astype(int).to_dict()
    # a district matched from two release rows (same ID): one unit per district (the agency required one application per district)
    dups = sm_[sm_.id.duplicated(keep=False)].copy()
    dedupe_log = []
    drop_idx = []
    for i_, g_ in dups.groupby("id"):
        keep_ = g_[g_.state == g_.district_state]
        assert len(keep_) == 1, f"cannot choose between duplicate rows for {i_}"
        for ix in g_.index:
            if ix not in keep_.index:
                drop_idx.append(ix)
        dedupe_log.append({"id": i_, "rows": g_[["row", "state", "district_name_as_printed", "second_name_as_printed", "dollars", "buses", "district_state"]].to_dict("records"),
                           "kept_row": int(keep_.iloc[0].row), "rule": "kept the row whose release state equals the district's own state"})
    sm_ = sm_.drop(index=drop_idx)
    assert sm_.id.is_unique
    log["selected_rows"]["duplicate_id_rows_collapsed"] = dedupe_log
    log["selected_rows"]["districts_after_collapse"] = int(len(sm_))
    log["selected_rows"]["release_state_differs_from_district_state_after_collapse"] = int((sm_.state != sm_.district_state).sum())
    log["selected_rows"]["priority_list_flag_in_r81b_csv_agrees_with_recomputed_(rows)"] = bool(
        ((sel[~unm].id_on_2023_priority_list == "yes") == sel[~unm].r81b_district_id.isin(Pset)).all())
    sel_df = pd.DataFrame({"id": sm_.id.values, "state": sm_.state.values, "arm": "selected", "group": sm_.group.values,
                           "printed_dollars": sm_.dollars_n.values, "buses": sm_.buses_n.values, "n_elec_req": np.nan, "n_prop_req": np.nan, "n_cng_req": np.nan})
    sel_df["buses_basis"] = "awarded (printed in release)"

    # ---------------------------------------------------------------- waitlisted
    w = pd.read_csv(WAIT23, dtype=str)
    assert len(w) == 338 and w.nces_id.is_unique
    for c in ["n_electric", "n_propane", "n_cng", "n_total"]:
        w[c] = pd.to_numeric(w[c])
    assert (w.n_electric + w.n_propane + w.n_cng == w.n_total).all()
    w["group"] = w.nces_id.map(group_of)
    wl_df = pd.DataFrame({"id": w.nces_id.values, "state": w.state.values, "arm": "waitlist", "group": w.group.values, "printed_dollars": pd.to_numeric(w.rebate_requested_usd).values,
                          "buses": w.n_total.values.astype(float), "n_elec_req": w.n_electric.values, "n_prop_req": w.n_propane.values, "n_cng_req": w.n_cng.values})
    wl_df["buses_basis"] = "requested (waitlist)"
    assert not (set(sel_df.id) & set(wl_df.id)), "district both selected and waitlisted"
    log["waitlist_rows"] = {"rows": int(len(w)), "by_group_(Sept_2023_lists)": wl_df.group.value_counts().reindex(GROUPS).fillna(0).astype(int).to_dict(),
                            "waitlist_own_priority_flag_yes_(not_used)": int((w.prioritized == "Yes").sum())}
    df = pd.concat([sel_df, wl_df], ignore_index=True)

    # ---------------------------------------------------------------- application type
    def sel_type(r):
        rate = ELEC_RATE[r.group]
        if rate is None:
            return "not_determined"
        return "electric_only" if (r.printed_dollars > 0 and r.printed_dollars % rate == 0) else "unknown"

    def wl_type(r):
        if r.n_cng_req == 0 and r.n_prop_req == 0 and r.n_elec_req > 0:
            return "electric_only"
        if r.n_cng_req == 0 and r.n_elec_req == 0 and r.n_prop_req > 0:
            return "propane_only"
        return "other_mixed_or_cng"
    df["app_type"] = [sel_type(r) if r.arm == "selected" else wl_type(r) for r in df.itertuples()]
    df["electric_only"] = (df.app_type == "electric_only")

    # diagnostics for the divides-exactly rule (selected only)
    s_ = df[df.arm == "selected"]
    amounts = {}
    for g in ["priority", "standard"]:
        rate = ELEC_RATE[g]
        sg = s_[s_.group == g]
        ok = sg[sg.app_type == "electric_only"]
        amounts[g] = {
            "electric_rate_used_(programme_guide_Table_4,_ZE_class_7+)": rate,
            "qualifying_amounts_are_k_x_rate_for_k_=_1..25_(25_buses_max_per_application)": [rate * k for k in range(1, 26)],
            "observed_qualifying_amounts_and_counts": {int(k): int(v) for k, v in ok.printed_dollars.value_counts().sort_index().items()},
            "observed_amounts_not_qualifying_(type_unknown)_and_counts": {int(k): int(v) for k, v in sg[sg.app_type == "unknown"].printed_dollars.value_counts().sort_index().items()},
            "n_electric_only": int(len(ok)), "n_unknown": int((sg.app_type == "unknown").sum()),
            "diagnostic_qualifying_rows_where_amount/rate_differs_from_printed_buses": int((ok.printed_dollars / rate != ok.buses).sum()),
            "diagnostic_unknown_rows_whose_amount_is_a_multiple_of_the_smaller_electric_rate_(not_applied)": int(sg[(sg.app_type == "unknown") & (sg.printed_dollars % {"priority": 265000, "standard": 145000}[g] == 0)].shape[0])}
    sc = s_[s_.group == "selfcert_only"]
    amounts["selfcert_only"] = {
        "rule": "no electric rate is stated for this group in the amendment; application type of selected districts left 'not_determined' (not chosen)",
        "n_selected_after_collapse": int(len(sc)),
        "diagnostic_amount_divides_by_345000_or_200000_(not_applied)": int(((sc.printed_dollars % 345000 == 0) | (sc.printed_dollars % 200000 == 0)).sum()),
        "observed_amounts_and_counts": {int(k): int(v) for k, v in sc.printed_dollars.value_counts().sort_index().items()}}
    log["divides_exactly_rule"] = {"reading": "printed total dollars is an exact integer multiple of the group's large-bus electric rate (345,000 priority; 200,000 standard)", "by_group": amounts}

    # ---------------------------------------------------------------- exclusions
    files = sorted(p.name for p in RELEASES.glob("epa_node*.html"))
    rel_states = set()
    for f in files:
        nm = re.sub(r"^epa_node\d+_|_\d{4}-\d{2}-\d{2}\.html$", "", f).replace("_", " ").upper()
        if nm != "NATIONAL":
            rel_states.add(r68.STATE_ABBR[nm])
    universe = set(r68.STATE_ABBR[k] for k in r68.STATE_ABBR if r68.STATE_ABBR[k] not in ("GU", "VI", "MP"))
    no_release = sorted(universe - rel_states)
    log["states_without_release"] = {"release_files": len(files), "states_with_release": sorted(rel_states), "states_and_DC_and_PR_without_release_file": no_release,
                                     "waitlisted_districts_in_these_states": int(df[(df.arm == "waitlist") & df.state.isin(no_release)].shape[0]),
                                     "selected_districts_in_these_states": int(df[(df.arm == "selected") & df.state.isin(no_release)].shape[0]),
                                     "waitlist_states": sorted(wl_df.state.unique()), "states_with_release_and_no_waitlisted_district": sorted(rel_states - set(wl_df.state))}
    # 2022-round holders: crosswalk IDs + Funding Year 2022 rows of the award table (ID column only; the 2023 rows are not read)
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    cw_ids = set(cw.loc[cw.match_quality == "exact_normalised", "nces_id"])
    ex = pd.read_excel(EXPORT, dtype=str, usecols=["Funding Year", "NCES District ID"])
    ex.columns = [c.strip() for c in ex.columns]
    e22 = ex[ex["Funding Year"].str.strip() == "2022"]["NCES District ID"]
    assert e22.notna().all()
    e22_nonstd = sorted(set(e22[~e22.map(lambda v: bool(re.fullmatch(r"\d{7}", v)))]))
    ex_ids = set(e22)
    holders = cw_ids | ex_ids
    unres = cw[cw.match_quality != "exact_normalised"]
    unres_rows = []
    for r in unres.itertuples():
        cands = [c for c in str(r.candidate_ids).split(";") if c and c != "nan"]
        unres_rows.append({"row_id": int(r.row_id), "state": r.state, "name": r.district_name_pdf, "match_quality": r.match_quality, "candidates": cands,
                           "candidates_in_FY2022_award_table": [c for c in cands if c in ex_ids],
                           "candidates_in_this_sample": [c for c in cands if c in set(df.id)]})
    log["round_2022_holders"] = {"crosswalk_rows": int(len(cw)), "crosswalk_exact_ids": len(cw_ids), "FY2022_award_table_rows": int(len(e22)), "FY2022_award_table_distinct_ids": len(ex_ids), "FY2022_non_7_digit_ids": e22_nonstd,
                                 "union": len(holders), "crosswalk_exact_not_in_award_table_2022": len(cw_ids - ex_ids), "award_table_2022_not_in_crosswalk_exact": len(ex_ids - cw_ids),
                                 "crosswalk_rows_without_exact_ID": unres_rows}
    # applied in 2022 (covariate): crosswalk + 2022 waitlist parse
    wl22, nd, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    assert len(wl22) == 1546 and not bad
    ids22 = set(r54.id_series(wl22.nces_raw, strict=True)[0])
    applied22 = ids22 | cw_ids
    log["applied_2022_covariate"] = {"2022_waitlist_ids": len(ids22), "crosswalk_exact_ids": len(cw_ids), "union": len(applied22)}

    df["is_2022_holder"] = df.id.isin(holders)
    df["no_release_state"] = df.state.isin(no_release)
    df["applied_2022"] = df.id.isin(applied22).astype(float)

    # ---------------------------------------------------------------- covariates
    cov, covmeta = r54.load_covariates()
    df = df.join(cov[["enrol", "locale", "pov_rate"]], on="id")
    df["log_enrol"] = np.log(df.enrol.where(df.enrol > 0))
    df["loc_broad"] = df.locale // 10
    for k_, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
        df[f"loc_{nm}"] = np.where(df.locale.notna(), (df.loc_broad == k_).astype(float), np.nan)
    # a bus delivered or operating by 2023 Q4 (pre-draw): only buses dated <= 2023 Q4 enter
    b = pd.read_excel(WRI, sheet_name="2. Bus-level data", dtype=str,
                      usecols=["1c. LEA ID", "3n. Current status of bus", "3r. Quarter delivered", "3s. Quarter first operating"])
    b["key"] = r54.id_series(b["1c. LEA ID"], strict=False)[0]
    b["status"] = b["3n. Current status of bus"].str.strip()
    b["q_del"] = b["3r. Quarter delivered"].map(r54.qidx)
    b["q_op"] = b["3s. Quarter first operating"].map(r54.qidx)
    date_a = np.where(b.status == "Delivered", b.q_del, np.where(b.status == "Operating", b[["q_del", "q_op"]].min(axis=1), np.nan))
    pre = b[(date_a <= Q_2023Q4) & b.key.notna()]
    cnt_pre = pre.groupby("key").size()
    df["delivered_by_2023q4"] = df.id.map(cnt_pre).fillna(0).gt(0).astype(float)
    df["n_buses_by_2023q4"] = df.id.map(cnt_pre).fillna(0)
    log["pre_draw_delivered"] = {"rule": "electric bus with status Delivered or Operating and its delivery quarter (Delivered) or earlier of delivery / first-operating quarter (Operating) <= 2023 Q4 (r64e dating); undated buses not counted",
                                 "bus_rows_read_(columns_LEA_ID,status,quarter_delivered,quarter_first_operating_only)": int(len(b))}
    df["covariates_complete"] = df[ADJ].notna().all(axis=1)

    # ---------------------------------------------------------------- funnel
    def tally(d, label):
        out = {}
        for g in GROUPS:
            dg = d[d.group == g]
            out[g] = {"selected": int((dg.arm == "selected").sum()), "waitlist": int((dg.arm == "waitlist").sum()),
                      "selected_by_type": dg[dg.arm == "selected"].app_type.value_counts().to_dict(),
                      "waitlist_by_type": dg[dg.arm == "waitlist"].app_type.value_counts().to_dict()}
        return label, out
    funnel = {}
    steps = []
    # step 0: matched rows (selected not collapsed) and waitlist rows
    rows_by_group = {g: int(((sel.r81b_district_id.notna()) & (sel.r81b_district_id.map(lambda i: group_of(i) if isinstance(i, str) else None) == g)).sum()) for g in GROUPS}
    funnel["0_matched_selected_rows_before_collapse_and_waitlist_rows"] = {g: {"selected_rows": rows_by_group[g], "waitlist": int(((wl_df.group == g)).sum())} for g in GROUPS}
    d1 = df.copy()
    funnel["1_after_collapsing_duplicate_ID_rows"] = tally(d1, "")[1]
    d2 = d1[~d1.no_release_state]
    funnel["2_after_removing_states_with_no_release"] = tally(d2, "")[1]
    d3 = d2[~d2.is_2022_holder]
    funnel["3_after_removing_2022_round_award_holders_(post_exclusion_sample)"] = tally(d3, "")[1]
    removed_2022 = d2[d2.is_2022_holder]
    funnel["2022_holders_removed_by_group_and_arm"] = {g: {"selected": int(((removed_2022.group == g) & (removed_2022.arm == "selected")).sum()), "waitlist": int(((removed_2022.group == g) & (removed_2022.arm == "waitlist")).sum())} for g in GROUPS}
    removed_nr = d1[d1.no_release_state]
    funnel["no_release_states_removed_by_group_and_arm"] = {g: {"selected": int(((removed_nr.group == g) & (removed_nr.arm == "selected")).sum()), "waitlist": int(((removed_nr.group == g) & (removed_nr.arm == "waitlist")).sum())} for g in GROUPS}
    post = d3.copy()
    # strata: state x electric-only (non-electric-only types form their own cells; none can contain both arms among the selected)
    post["stratum"] = post.state + "|" + np.where(post.electric_only, "elec", post.app_type)
    post["selected"] = (post.arm == "selected").astype(int)
    post["in_group_candidate"] = post.electric_only
    cand = post[post.electric_only].copy()
    cand_keep = pd.Series(False, index=post.index)
    for g in GROUPS:
        cg = cand[cand.group == g]
        if len(cg):
            m_ = stratified_cells(cg)
            cand_keep.loc[cg.index[m_.values]] = True
    post["in_stratified_sample"] = cand_keep
    funnel["4_electric_only_(type_known)_before_dropping_strata"] = {g: {"selected": int(((cand.group == g) & (cand.arm == "selected")).sum()), "waitlist": int(((cand.group == g) & (cand.arm == "waitlist")).sum())} for g in GROUPS}
    funnel["5_electric_only_in_strata_with_both_arms"] = {g: {"selected": int(((post.group == g) & (post.arm == "selected") & post.in_stratified_sample).sum()),
                                                              "waitlist": int(((post.group == g) & (post.arm == "waitlist") & post.in_stratified_sample).sum()),
                                                              "strata": int(post[(post.group == g) & post.in_stratified_sample].stratum.nunique()),
                                                              "states": int(post[(post.group == g) & post.in_stratified_sample].state.nunique())} for g in GROUPS}
    funnel["type_unknown_selected_left_out_(after_all_exclusions)"] = {g: int(((post.group == g) & (post.arm == "selected") & post.app_type.isin(["unknown"])).sum()) for g in ["priority", "standard"]}
    funnel["type_unknown_selected_left_out_(before_2022_exclusion,_after_collapse)"] = {g: int(((d2.group == g) & (d2.arm == "selected") & (d2.app_type == "unknown")).sum()) for g in ["priority", "standard"]}
    funnel["selfcert_only_selected_type_not_determined_(after_all_exclusions)"] = int(((post.group == "selfcert_only") & (post.arm == "selected")).sum())
    funnel["waitlisted_propane_only_(reported_separately)_after_all_exclusions"] = {g: int(((post.group == g) & (post.arm == "waitlist") & (post.app_type == "propane_only")).sum()) for g in GROUPS}
    funnel["waitlisted_other_mixed_or_cng_after_all_exclusions"] = {g: int(((post.group == g) & (post.arm == "waitlist") & (post.app_type == "other_mixed_or_cng")).sum()) for g in GROUPS}
    # by application type at the post-exclusion step, full table
    post["is_priority_contrast"] = (post.group == "priority") & post.in_stratified_sample
    return df, post, funnel, log, covmeta, Pset, Sset


def balance_and_precision(a):
    """a: priority-group analysis sample (columns selected, stratum, covariates)."""
    out = {}
    n_sel, n_non = int((a.selected == 1).sum()), int((a.selected == 0).sum())
    st = a.stratum.values
    # ---------------- precision check (point 6)
    cnt = a.groupby("stratum").selected.agg(["sum", "count"])
    cnt["non"] = cnt["count"] - cnt["sum"]
    S = float((cnt["sum"] * cnt["non"] / cnt["count"]).sum())            # sum_s n_s p_s (1 - p_s)
    se_design = 0.5 / np.sqrt(S)
    rng = np.random.default_rng(SEED)
    wd = demean(a.selected.values.astype(float), st)
    Y = rng.binomial(1, 0.5, size=(NDRAW, len(a))).astype(float)
    Yd = Y - pd.DataFrame(Y.T).groupby(st).transform("mean").values.T
    bs = (Yd @ wd) / (wd @ wd)
    se_sim = float(bs.std(ddof=1))
    out["precision"] = {
        "sample": {"selected": n_sel, "waitlisted": n_non, "strata": int(len(cnt)), "states": int(a.state.nunique())},
        "formula": "SE(b) = sqrt(sigma^2 / sum_s n_s p_s (1 - p_s)) with sigma^2 = 0.5 * 0.5 = 0.25 (binary outcome, share 0.5 in both arms, so residual variance 0.25) and p_s = share selected in stratum s; sum_s n_s p_s (1 - p_s) = sum_s n_sel,s * n_non,s / n_s = variance of the within-stratum selection indicator summed over the sample; half-width = 1.96 * SE",
        "sum_over_strata_n_p_(1-p)": rnd(S, 4), "se_design": rnd(se_design, 5), "half_width_design_points": rnd(1.96 * se_design * 100, 3),
        "simulation": {"draws": NDRAW, "seed": SEED, "outcome": "independent Bernoulli(0.5), coefficient on selection with stratum fixed effects (Frisch-Waugh)", "sd_of_coefficient": rnd(se_sim, 5),
                       "half_width_points_(1.96_x_sd)": rnd(1.96 * se_sim * 100, 3)}}
    # ---------------- balance (point 8)
    cc = a.dropna(subset=COVS).reset_index(drop=True)
    sc = cc.stratum.values
    out["balance"] = {"covariates": COVS, "N_complete_cases": int(len(cc)), "selected": int((cc.selected == 1).sum()), "waitlisted": int((cc.selected == 0).sum()),
                      "dropped_for_missing_covariate": int(len(a) - len(cc)), "missing_by_covariate": {c: int(a[c].isna().sum()) for c in COVS},
                      "buses_basis": "awarded buses (printed in the release) for selected districts; requested buses (waitlist) for waitlisted districts",
                      "locale_note": "locale dummies suburb, town, rural (city omitted)"}
    rows = {}
    for c in COVS:
        m = fe_fit(cc[c].values, cc[["selected"]], sc)
        rows[c] = {"mean_selected": rnd(cc.loc[cc.selected == 1, c].mean()), "mean_waitlisted": rnd(cc.loc[cc.selected == 0, c].mean()),
                   "difference_stratum_FE": rnd(m.params[1]), "se_robust_HC1": rnd(m.bse[1]), "p_robust": rnd(m.pvalues[1])}
    out["balance"]["by_covariate"] = rows
    Xd = np.column_stack([demean(cc[c].values.astype(float), sc) for c in COVS])
    wd_ = demean(cc.selected.values.astype(float), sc)
    n_str = cc.stratum.nunique()
    F = joint_f(Xd, wd_, n_str, len(cc))
    P = make_perms(sc, NDRAW, SEED)
    Wp = cc.selected.values.astype(float)[P]
    Wd = Wp - pd.DataFrame(Wp.T).groupby(sc).transform("mean").values.T
    G = np.linalg.pinv(Xd.T @ Xd)
    ess = np.einsum("ij,jk,ik->i", Wd @ Xd, G, Wd @ Xd)
    rss = (Wd * Wd).sum(axis=1) - ess
    k = Xd.shape[1]
    Fp = (ess / k) / (rss / (len(cc) - k - n_str))
    out["balance"]["joint_test"] = {"statistic": "F for the covariates in selection ~ covariates + stratum fixed effects (linear probability)", "F": rnd(F, 4), "k": k, "n": int(len(cc)), "strata": int(n_str),
                                    "randomisation_p": rnd((1 + int((Fp >= F - 1e-9).sum())) / (NDRAW + 1), 4), "draws": NDRAW, "seed": SEED, "permutation": "selection permuted within stratum"}
    return out


def write_sample(post):
    cols = ["id", "state", "arm", "group", "app_type", "stratum", "in_priority_group_contrast", "printed_dollars", "buses", "buses_basis", "enrol", "log_enrol", "pov_rate", "locale",
            "loc_suburb", "loc_town", "loc_rural", "applied_2022", "delivered_by_2023q4"]
    d = post.copy()
    d["in_priority_group_contrast"] = d.is_priority_contrast.astype(int)
    d = d.sort_values(["group", "arm", "id"]).reset_index(drop=True)
    d = d[cols].rename(columns={"app_type": "application_type"})
    d.to_csv(OUT_CSV, index=False, float_format="%.10g")
    h = sha256_file(OUT_CSV)
    OUT_SHA.write_text(f"{h}  {OUT_CSV.name}\n")
    return h, d


def programme_guide():
    import subprocess
    out = subprocess.run(["pdftotext", "-layout", "-f", "17", "-l", "17", str(GUIDE), "-"], capture_output=True, text=True, check=True).stdout
    return {"file": GUIDE.name, "table": "Table 4: Maximum Funding Amount per Replacement School Bus (printed page 16 of 33; PDF page 17; the table is an image, read from the rendered page)",
            "caption_found_in_text_layer_of_pdf_page_17": "Table 4: Maximum Funding Amount per Replacement School Bus" in out,
            "values_read_from_image": {
                "priority_(buses_serving_districts_that_meet_one_or_more_prioritization_criteria)": {"ZE_class_7+": 345000, "ZE_class_3-6": 265000, "CNG_class_7+": 45000, "CNG_class_3-6": 30000, "propane_class_7+": 35000, "propane_class_3-6": 30000},
                "standard_(districts_that_are_not_prioritized)": {"ZE_class_7+": 200000, "ZE_class_3-6": 145000, "CNG_class_7+": 30000, "CNG_class_3-6": 20000, "propane_class_7+": 25000, "propane_class_3-6": 20000}},
            "note": "ZE figures include bus plus charging infrastructure; the table notes separate additions of up to 20,000 per bus for ADA wheelchair lifts and for shipping to non-contiguous states and territories. The brief's 'propane 35,000/25,000' are the class 7+ propane rates; class 3-6 propane is 30,000 (priority) / 20,000 (standard)."}


def stage_a():
    df, post, funnel, log, covmeta, Pset, Sset = build_sample()
    a = post[post.is_priority_contrast].copy()
    a = a.reset_index(drop=True)
    big = a.groupby("stratum").selected.agg(n="count", selected="sum")
    big["waitlisted"] = big.n - big.selected
    big = big.sort_values("n", ascending=False)
    bp = balance_and_precision(a)
    h, csv = write_sample(post)
    n_sel, n_non = bp["precision"]["sample"]["selected"], bp["precision"]["sample"]["waitlisted"]
    hw = bp["precision"]["half_width_design_points"]
    hw_sim = bp["precision"]["simulation"]["half_width_points_(1.96_x_sd)"]
    gate_pass = bool(hw <= 15.0 and n_sel >= 60 and n_non >= 60)
    A = {"plan": "results/revival/R82_LOTTERY_2023_ESTIMATION_PLAN.md, 'Amendment after review' (ten changes)", "run_date": "2026-12-06", "stage": "A (no outcome of any kind)",
         "seed": SEED, "draws": NDRAW,
         "programme_guide_funding_table": programme_guide(),
         "inputs_and_group_rule": log["priority_lists_file"],
         "selected_rows": log["selected_rows"], "waitlist_rows": log["waitlist_rows"], "states_without_release": log["states_without_release"],
         "round_2022_holders": log["round_2022_holders"], "applied_2022_covariate": log["applied_2022_covariate"], "pre_draw_delivered": log["pre_draw_delivered"],
         "divides_exactly_rule": log["divides_exactly_rule"], "covariate_build": {"source": "r54.load_covariates(): CCD 2021-22 enrolment, EDGE locale, SAIPE 2020 poverty rate", "meta": covmeta},
         "funnel_by_group": funnel,
         "priority_group_analysis_sample": {
             "selected": n_sel, "waitlisted": n_non, "strata": int(len(big)), "states": int(a.state.nunique()),
             "largest_strata": [{"stratum": k, "n": int(v.n), "selected": int(v.selected), "waitlisted": int(v.waitlisted)} for k, v in big.head(10).iterrows()],
             "all_strata": {k: [int(v.selected), int(v.waitlisted)] for k, v in big.iterrows()}},
         "balance_and_precision_priority_group": bp,
         "gate": {"half_width_design_points": hw, "half_width_simulation_points": hw_sim, "threshold_points": 15.0, "min_districts_per_arm": 60,
                  "priority_selected": n_sel, "priority_waitlisted": n_non, "passes": gate_pass, "stage_B_runs": gate_pass},
         "analysis_sample_file": {"path": "results/revival/r82_analysis_sample_2023.csv", "rows": int(len(csv)), "sha256": h,
                                  "contents": "every district after the three exclusions, all three groups; column in_priority_group_contrast = 1 marks the priority-group analysis sample; no outcome columns"},
         "decisions_and_deviations": [
             "Self-certifiable-only group: the amendment names no electric rate for this group, so application type of its selected districts is 'not_determined' (diagnostic count of amounts dividing by 345,000 or 200,000 is in divides_exactly_rule).",
             "'Divides exactly into the electric rate' read as: the printed total is an exact integer multiple of the large-bus (class 7+) electric rate of the group (345,000 priority; 200,000 standard); smaller-bus electric rates are not used.",
             "One district (Picayune School District, 2803630) appears in two release rows (MS and KY, both 345,000 for 1 bus); collapsed to one unit, keeping the row whose release state equals the district's state (MS).",
             "Non-electric-only waitlisted applicants and all type-unknown selected districts are outside the strata (no selected district of non-electric type can be identified).",
             "Selected-district state = release state; waitlisted-district state = waitlist state.",
         ]}
    json.dump(A, open(OUT_A, "w"), indent=1, default=str)
    return A, post, a, h, Pset, Sset



# ======================================================================================= STAGE B (outcomes; runs only if Stage A passes)
Q_2024Q2 = 2024 * 4 + 1
OVERRIDES_2022 = {26: "0620790", 139: "2300069", 205: "2800960", 263: "3904912", 273: "4013530"}   # as r69_main_table.py (asserted there)


def validate_strata(d):
    """Raises ValueError if any stratum label is not state|elec consistent with the row's own state and electric-only flag."""
    for r in d.itertuples():
        want = f"{r.state}|elec" if r.electric_only else None
        if r.in_priority_group_contrast == 1 and r.stratum != want:
            raise ValueError(f"stratum label {r.stratum!r} does not match state/application type of district {r.id}")
    return True


def load_outcomes(ids):
    """District-level outcome table for the given IDs."""
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    last = int(buses.max_q.max())
    dsheet["key"] = r54.id_series(dsheet["1c. LEA ID"], strict=False)[0]
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()]
    in_sheet = set(dsheet.key.dropna())
    b = buses[buses.key.notna()].copy()
    b["q_del"] = b["3r. Quarter delivered"].map(r54.qidx)
    b["q_op"] = b["3s. Quarter first operating"].map(r54.qidx)
    b["in_a"] = b.status.isin(["Delivered", "Operating"])
    b["date_a"] = np.where(b.status == "Delivered", b.q_del, np.where(b.status == "Operating", b[["q_del", "q_op"]].min(axis=1), np.nan))
    b["counts_1a"] = b.in_a & ((b.date_a >= Q_2024Q2) | pd.isna(b.date_a))
    b["undated_counted"] = b.in_a & pd.isna(b.date_a)
    bs = b[b.key.isin(set(ids))]
    n1a = bs[bs.counts_1a].groupby("key").size()
    nund = bs[bs.counts_1a & bs.undated_counted].groupby("key").size()
    ex = r68.load_export()
    e23 = ex[ex.fy == "2023"].copy()
    assert e23.id.is_unique
    e23 = e23[e23.id.isin(set(ids))].set_index("id")
    o = pd.DataFrame(index=pd.Index(sorted(set(ids)), name="id"))
    o["in_wri_district_sheet"] = o.index.isin(in_sheet)
    o["n_1a"] = pd.Series(o.index.map(n1a), index=o.index).fillna(0).values
    o["n_1a_undated"] = pd.Series(o.index.map(nund), index=o.index).fillna(0).values
    o["in_table_2023"] = o.index.isin(set(e23.index))
    o["status_2023"] = pd.Series(o.index.map(e23.status), index=o.index)
    o["nelec_2023"] = pd.Series(o.index.map(e23.nelec), index=o.index).fillna(0).values
    complete = (o.status_2023 == "Project Complete") & (o.nelec_2023 >= 1)
    awarded = (o.status_2023 == "Funds Awarded") & (o.nelec_2023 >= 1)
    o["y_1a"] = (o.n_1a > 0).astype(float)
    o["y_1b"] = ((o.n_1a > 0) | complete).astype(float)
    o["buses_1a"] = o.n_1a.astype(float)
    o["buses_1b"] = np.maximum(o.n_1a, np.where(complete, o.nelec_2023, 0)).astype(float)
    o["y_funded_or_complete"] = ((o.y_1b > 0) | awarded).astype(float)
    o["y_any_project"] = o.in_table_2023.astype(float)
    o["y_absent_from_table"] = (~o.in_table_2023).astype(float)
    meta = {"last_recorded_quarter": f"{last // 4} Q{last % 4 + 1}", "bus_rows_with_federal_id": int(len(b)),
            "buses_counted_in_1a_in_sample_districts": int(bs.counts_1a.sum()), "of_which_undated_(counted_as_in_last_quarter,_r64e_rule)": int((bs.counts_1a & bs.undated_counted).sum()),
            "award_table_2023_rows": int(len(ex[ex.fy == "2023"])), "award_table_status_counts_2023_all_rows": ex[ex.fy == "2023"].status.value_counts().to_dict()}
    return o, meta, e23


def est_diff(sub, ycol, covs):
    """sub: sample frame with columns selected, stratum, covariates and outcome ycol."""
    cc = sub.dropna(subset=covs).reset_index(drop=True) if covs else sub.reset_index(drop=True)
    y = cc[ycol].values.astype(float); w = cc.selected.values.astype(float); st = cc.stratum.values
    X = cc[["selected"] + covs]
    m = fe_fit(y, X, st, "HC1")
    # randomisation inference: coefficient on selection in the same regression, selection permuted within stratum, covariates and strata fixed
    Z = design_matrix(cc[covs] if covs else cc[[]], st)           # const, covs, stratum dummies (no selection column)
    M = np.eye(len(cc)) - Z @ np.linalg.pinv(Z)
    ry = M @ y
    rw = M @ w
    b_obs = float(rw @ ry / (rw @ rw))
    assert abs(b_obs - m.params[1]) < 1e-7, (b_obs, m.params[1])
    P = make_perms(st, NDRAW, SEED)
    Wp = w[P]
    RW = Wp @ M                                                    # M symmetric
    den = (RW * RW).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        bp = np.where(den > 1e-12, (RW @ ry) / den, np.nan)
    ok = np.isfinite(bp)
    p = (1 + int((np.abs(bp[ok]) >= abs(b_obs) - 1e-12).sum())) / (int(ok.sum()) + 1)
    return {"difference": rnd(m.params[1], 4), "se_robust_HC1": rnd(m.bse[1], 4), "p_robust": rnd(m.pvalues[1], 4), "randomisation_p": rnd(p, 4),
            "n": int(len(cc)), "n_selected": int((w == 1).sum()), "n_waitlisted": int((w == 0).sum()), "dropped_for_missing_covariate": int(len(sub) - len(cc)),
            "strata_in_model": int(cc.stratum.nunique()), "permutations_used": int(ok.sum())}


def level_row(d, ycol, buses=False):
    out = {}
    for arm in ["selected", "waitlist"]:
        x = d.loc[d.arm == arm, ycol]
        out[arm] = ({"districts": int(len(x)), "buses": int(round(x.sum())), "mean_buses_per_district": rnd(x.mean())} if buses else
                    {"districts": int(len(x)), "count": int(round(x.sum())), "share": rnd(x.mean()) if len(x) else None})
    return out


def stage_b(A, post, a, Pset, Sset, frozen_hash):
    B = {"plan": A["plan"], "run_date": "2026-12-06", "stage": "B (outcomes)", "seed": SEED, "draws": NDRAW}
    # ------------------------------------------------ verification 1: the analysis sample equals the frozen Stage A file
    file_hash = sha256_file(OUT_CSV)
    stored = OUT_SHA.read_text().split()[0]
    frozen = pd.read_csv(OUT_CSV, dtype={"id": str})
    chk = {"sha256_of_file_now": file_hash, "sha256_in_.sha256_file": stored, "sha256_recorded_in_stage_a_json": A["analysis_sample_file"]["sha256"],
           "sha256_from_first_run_before_this_run": frozen_hash,
           "all_equal": bool(file_hash == stored == A["analysis_sample_file"]["sha256"] and (frozen_hash is None or frozen_hash == file_hash))}
    assert chk["all_equal"], chk
    fz = frozen[frozen.in_priority_group_contrast == 1].sort_values("id").reset_index(drop=True)
    aa = a.sort_values("id").reset_index(drop=True)
    chk["stage_b_priority_sample_ids_equal_frozen_file"] = bool((fz.id.values == aa.id.values).all() and (fz.stratum.values == aa.stratum.values).all() and (fz.arm.values == aa.arm.values).all())
    assert chk["stage_b_priority_sample_ids_equal_frozen_file"]
    # Stage B works from the frozen file's rows
    F = frozen.copy()
    F["selected"] = (F.arm == "selected").astype(int)
    F["electric_only"] = (F.application_type == "electric_only")
    # ------------------------------------------------ outcomes
    o, meta, e23 = load_outcomes(F.id.tolist())
    B["data"] = meta
    D = F.join(o, on="id")
    pr = D[D.in_priority_group_contrast == 1].reset_index(drop=True)
    B["sample_priority_group"] = {"selected": int((pr.selected == 1).sum()), "waitlisted": int((pr.selected == 0).sum()), "strata": int(pr.stratum.nunique()),
                                  "not_in_wri_district_sheet_by_arm": {arm: int((~pr.loc[pr.arm == arm, "in_wri_district_sheet"]).sum()) for arm in ["selected", "waitlist"]}}
    measures = {"1a": ("y_1a", "buses_1a"), "1b": ("y_1b", "buses_1b")}
    process = {"funded_or_complete": "y_funded_or_complete", "any_project_in_table_2023_rows": "y_any_project"}
    B["definitions"] = {
        "1a": "electric bus recorded as Delivered or Operating in the adoption data (WRI v10) with delivery / first-operating quarter (r64e dating) 2024 Q2 or later; a delivered/operating bus with no recorded date is counted as dated in the last recorded quarter (r64e rule)",
        "1b": "1a, or a Funding Year 2023 project in the agency award table with status 'Project Complete' and at least one electric bus",
        "buses_1a": "number of such buses per district", "buses_1b": "per district max(1a buses, electric buses on the district's Project Complete 2023-round project) (r69 convention)",
        "process_funded_or_complete": "1b, or a 2023-round project with status 'Funds Awarded' and at least one electric bus",
        "process_any_project": "any Funding Year 2023 row for the district in the award table, any status", "process_absent_from_table": "no Funding Year 2023 row for the district (selected arm only reported)",
        "estimator": "OLS of the outcome on selection + stratum fixed effects + log enrolment, poverty rate, locale (suburb, town, rural), applied in 2022, a bus delivered or operating by 2023 Q4; complete cases on these covariates; HC1 standard errors; randomisation p permutes selection within stratum (2000 draws, seed 20261206) on the same regression, two-sided, p = (1 + #{|perm| >= |obs|}) / (draws + 1)"}
    # ------------------------------------------------ priority group: levels and differences
    res = {}
    for nm, (yc, bc) in measures.items():
        res[nm] = {"levels_all_priority_analysis_sample": level_row(pr, yc),
                   "difference_main": est_diff(pr, yc, ADJ),
                   "buses_per_district_levels": level_row(pr, bc, buses=True),
                   "buses_per_district_difference_main": est_diff(pr, bc, ADJ),
                   "sensitivities": {
                       "without_NY_and_CA": est_diff(pr[~pr.state.isin(["NY", "CA"])], yc, ADJ),
                       "without_covariates": est_diff(pr, yc, []),
                       "clustered_by_applicant": "not computed: applicant is not recorded comparably in the two arms (the waitlist's applicant field is truncated text fragments such as 'Inc', 'District'; release rows print vendor and district in inconsistent order by state)"}}
    B["priority_group"] = {"readings": res}
    B["priority_group"]["process_measures"] = {nm: {"levels": level_row(pr, yc)} for nm, yc in process.items()}
    B["priority_group"]["process_measures"]["absent_from_table_2023_rows_(selected_arm_only)"] = {"selected": {"districts": int((pr.arm == "selected").sum()), "count": int(pr.loc[pr.arm == "selected", "y_absent_from_table"].sum()),
                                                                                                    "share": rnd(pr.loc[pr.arm == "selected", "y_absent_from_table"].mean())}}
    B["priority_group"]["status_2023_by_arm"] = {arm: pr.loc[pr.arm == arm, "status_2023"].fillna("not_in_table").value_counts().to_dict() for arm in ["selected", "waitlist"]}
    # ------------------------------------------------ other groups: levels only
    others = {}
    for g in ["standard", "selfcert_only"]:
        G = D[D.group == g]
        blocks = {"all_districts_after_exclusions": G}
        if g == "standard":
            blocks["electric_only_type_known"] = G[G.application_type == "electric_only"]
        og = {}
        for bn, d in blocks.items():
            og[bn] = {"districts": {arm: int((d.arm == arm).sum()) for arm in ["selected", "waitlist"]},
                      "1a": level_row(d, "y_1a"), "1b": level_row(d, "y_1b"), "funded_or_complete": level_row(d, "y_funded_or_complete"), "any_project_in_table_2023_rows": level_row(d, "y_any_project"),
                      "absent_from_table_selected_arm_only": {"count": int(d.loc[d.arm == "selected", "y_absent_from_table"].sum()), "of": int((d.arm == "selected").sum()),
                                                              "share": rnd(d.loc[d.arm == "selected", "y_absent_from_table"].mean())},
                      "buses_1a": level_row(d, "buses_1a", True), "buses_1b": level_row(d, "buses_1b", True)}
        others[g] = og
    others["note"] = "levels by arm only: no differences, tests or interpretation. The standard-group strata with both arms are two states; the third group's selected application type is not determined."
    B["other_groups_levels_only"] = others
    # ------------------------------------------------ point 8: overlap and later selection
    r66 = r68.r66
    Dd = r68.prepare_ids(OVERRIDES_2022)
    dfm = r66.frame(Dd)
    m_, s_, ct_, keep_ = r66.sample_for(dfm, "list")
    comp = set(s_.id[s_.win == 0]); sel22 = set(s_.id[s_.win == 1])
    assert len(comp) == 889 and len(sel22) == 369, (len(comp), len(sel22))
    sel_all = pd.read_csv(M81B, dtype=str)
    announced_ids = set(sel_all.r81b_district_id.dropna())
    wl23 = set(pd.read_csv(WAIT23, dtype=str).nces_id)
    holders = set(pd.read_csv(CROSSWALK, dtype=str).query("match_quality == 'exact_normalised'").nces_id) | set(
        pd.read_excel(EXPORT, dtype=str, usecols=["Funding Year", "NCES District ID"]).query("`Funding Year` == '2022'")["NCES District ID"])
    gof = lambda i: "priority" if i in Pset else ("selfcert_only" if i in Sset else "standard")
    comp_sel = sorted(comp & announced_ids)
    B["point_9_overlap_with_2022"] = {
        "source_of_889": "regenerated with the r69 code path (r68.prepare_ids with the five r69 overrides, r66.frame, r66.sample_for 'list'); 889 non-selected and 369 selected 2022 districts, as asserted in r69 (the 889 IDs are not stored in r69_main_table.json)",
        "2022_comparison_group": len(comp), "of_which_selected_in_2023_(announced_matched_rows)": len(comp_sel),
        "by_2023_group": {g: sum(1 for i in comp_sel if gof(i) == g) for g in GROUPS},
        "of_which_on_2023_waitlist": len(comp & wl23),
        "of_the_889_that_hold_a_2022-round_award_in_the_agency_table_or_crosswalk_(excluded_from_2023_sample)": len(comp & holders),
        "of_the_selected_in_2023_that_are_in_the_priority_analysis_sample": len([i for i in comp_sel if i in set(pr.id)]),
        "note": "19 announced rows are unmatched, so a 2022 comparison district among them cannot be counted"}
    wl_post = D[(D.arm == "waitlist")]
    wl_pr = pr[pr.arm == "waitlist"]
    def later(d):
        return {"waitlisted_districts": int(len(d)), "hold_a_2023_round_project_in_award_table": int(d.y_any_project.sum()),
                "share": rnd(d.y_any_project.mean()) if len(d) else None, "by_status": d.loc[d.y_any_project == 1, "status_2023"].value_counts().to_dict()}
    B["point_10_waitlisted_selected_later"] = {
        "by_group_all_districts_after_exclusions": {g: later(wl_post[wl_post.group == g]) for g in GROUPS},
        "priority_group_analysis_sample": later(wl_pr),
        "waitlisted_electric_only_by_group_after_exclusions": {g: later(wl_post[(wl_post.group == g) & (wl_post.application_type == "electric_only")]) for g in GROUPS}}
    # ------------------------------------------------ verification
    # (a) shares recomputed by hand for one stratum (largest), from raw rows with plain Python loops, independent of the pandas pipeline
    big = pr.groupby("stratum").size().idxmax()
    ids_big = pr.loc[pr.stratum == big, ["id", "arm"]].values.tolist()
    dsheet_b = pd.read_excel(WRI, sheet_name="2. Bus-level data", dtype=str, usecols=["1c. LEA ID", "3n. Current status of bus", "3r. Quarter delivered", "3s. Quarter first operating"])
    ex_raw = pd.read_excel(EXPORT, dtype=str)
    ex_raw.columns = [c.strip() for c in ex_raw.columns]
    hand = {"selected": {"n": 0, "1a": 0, "1b": 0}, "waitlist": {"n": 0, "1a": 0, "1b": 0}}
    for i, arm in ids_big:
        hand[arm]["n"] += 1
        one_a = False
        for _, r in dsheet_b.iterrows():
            lid = str(r["1c. LEA ID"]).strip()
            if lid.zfill(7) != i and lid != i:
                continue
            stt = str(r["3n. Current status of bus"]).strip()
            def qq(v):
                if isinstance(v, str) and re.fullmatch(r"\s*\d{4} Q[1-4]\s*", v):
                    y_, q_ = v.split(); return int(y_) * 4 + int(q_[1]) - 1
                return None
            qd, qo = qq(r["3r. Quarter delivered"]), qq(r["3s. Quarter first operating"])
            if stt == "Delivered":
                dt = qd
            elif stt == "Operating":
                cand = [x for x in (qd, qo) if x is not None]; dt = min(cand) if cand else None
            else:
                continue
            if dt is None or dt >= Q_2024Q2:
                one_a = True
        comp_ = False
        for _, r in ex_raw.iterrows():
            if r["Funding Year"].strip() == "2023" and r["NCES District ID"] == i:
                st_ = r["Project Status"].strip().rstrip("*").strip()
                if st_ == "Project Complete" and float(r["Number of Electric Buses"]) >= 1:
                    comp_ = True
        hand[arm]["1a"] += int(one_a); hand[arm]["1b"] += int(one_a or comp_)
    pipe = {arm: {"n": int((pr[(pr.stratum == big) & (pr.arm == arm)]).shape[0]), "1a": int(pr[(pr.stratum == big) & (pr.arm == arm)].y_1a.sum()), "1b": int(pr[(pr.stratum == big) & (pr.arm == arm)].y_1b.sum())} for arm in ["selected", "waitlist"]}
    # (b) a deliberately wrong stratum label must raise
    validate_strata(F)
    bad = F.copy()
    ix = bad.index[(bad.in_priority_group_contrast == 1)][0]
    bad.loc[ix, "stratum"] = "XX|elec"
    raised = False
    try:
        validate_strata(bad)
    except ValueError as e:
        raised = True; err = str(e)
    B["verification"] = {"frozen_sample": chk, "hand_check_one_stratum": {"stratum": big, "by_hand_(python_loops_over_raw_rows)": hand, "pipeline": pipe, "equal": hand == pipe},
                         "wrong_stratum_label_raises": {"raised": raised, "message": err if raised else None, "valid_labels_pass": True}}
    assert hand == pipe and raised
    B["decisions_and_not_computed"] = [
        "Sensitivity 'clustering by applicant where the applicant is known' was not computed (see priority_group.readings.*.sensitivities).",
        "Complete-case on the seven covariates for adjusted estimates; 'without covariates' uses all districts in the priority sample.",
        "Process measure 'funded or complete' defined as 1b or a 2023-round 'Funds Awarded' project with at least one electric bus; 'any project' = any 2023-round row, any status."]
    json.dump(B, open(OUT_B, "w"), indent=1, default=str)
    return B


if __name__ == "__main__":
    frozen_hash = OUT_SHA.read_text().split()[0] if OUT_SHA.exists() else None
    A, post, a, h, Pset, Sset = stage_a()
    print("Stage A written; sha256", h, "| frozen hash from before this run:", frozen_hash)
    print(json.dumps(A["gate"], indent=1))
    if A["gate"]["stage_B_runs"]:
        B = stage_b(A, post, a, Pset, Sset, frozen_hash)
        print(json.dumps(B, indent=1, default=str)[:20000])
    else:
        print("Stage B NOT run: gate failed")
