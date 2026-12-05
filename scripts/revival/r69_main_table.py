"""R69: one table, one sample (main specification only).
Executes the section "R69, specified before running: one table, one sample" of results/revival/R68_AWARD_RECORDS_PLAN.md.

Run:  python3 -I scripts/revival/r69_main_table.py
Output: results/revival/r69_main_table.json, results/revival/r69_main_table.md

Main specification used for EVERY quantity:
  * priority = on the May 2022 priority list, both arms (r66 rule "list");
  * the selectees whose district ID the agency's award table resolves (5 of the 6 unassigned) are added to the selected arm
    (r68 prepare_ids(); one of the five, Chickasaw Co MS, is not in the adoption data's district sheet and so cannot enter);
  * all levels and differences are on the estimation sample = states with both arms; differences are state fixed effects OLS with
    state-clustered SE (CRV1); randomisation inference permutes selection within state, 1,000 draws, seed 20261205,
    p = (1 + #{|perm| >= |obs|}) / (draws + 1).
Reuse (imported or copied, never edited): r66_lottery_repairs (frame, sample_for, estimate), r68_award_records (prepare_ids, load_export,
export/spending-record matching, per_bus), r54b_school_bus_itt (add_categories, category_table, balance), r64e (quarter series logic copied),
r64b (group / equality-test logic copied). Downloaded and user-supplied files are read only.
"""
import importlib.util, json, math, re, subprocess, tempfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r68 = load("r68_award_records")
r66, r54 = r68.r66, r68.r54
r54b = load("r54b_school_bus_itt")
fe_ols, make_perms, ri_diff, demean, rnd = r54.fe_ols, r54.make_perms, r54.ri_diff, r54.demean, r54.rnd
DELIV, ANY = r66.DELIV, r66.ANY
SEED, NDRAW = 20261205, 1000
OUT_JSON = ROOT / "results" / "revival" / "r69_main_table.json"
OUT_MD = ROOT / "results" / "revival" / "r69_main_table.md"
EPA = Path("/home/user/zdata/school_bus/epa/raw")
R = {"plan": "results/revival/R68_AWARD_RECORDS_PLAN.md, section 'R69, specified before running: one table, one sample'", "run_date": "2026-12-05",
     "specification": {"priority": "May 2022 priority list, both arms", "selected_arm": "October 2022 selectees matched by name/ID, plus the selectees the agency's award table resolves to a federal district ID",
                       "estimation_sample": "districts in states with both arms; all levels, counts and differences below are on it unless stated",
                       "difference": "state fixed effects OLS, state-clustered SE (CRV1)",
                       "randomisation": f"within-state permutation of selection, {NDRAW} draws, seed {SEED}; p = (1 + #{{|perm| >= |obs|}}) / ({NDRAW} + 1)"}}
NOTES = []
Q_FIRST = 2022 * 4 + 3   # 2022 Q4
qlab = lambda q: f"{int(q) // 4} Q{int(q) % 4 + 1}"


# ============================================================================================ helpers
def est(y, s, P):
    """State-FE difference with clustered SE and randomisation p; y is a 0/1 or count vector aligned to s."""
    y = np.asarray(y, float)
    m, k, g = fe_ols(y, s[["win"]], s.state.values)
    b, bp, p = ri_diff(y, s.win.values, s.state.values, P)
    assert abs(b - m.params[1]) < 1e-8
    w = s.win.values
    return {"difference": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
            "mean_selected": rnd(y[w == 1].mean()), "mean_non_selected": rnd(y[w == 0].mean()), "sum_selected": rnd(y[w == 1].sum(), 4), "sum_non_selected": rnd(y[w == 0].sum(), 4),
            "n_selected": int((w == 1).sum()), "n_non_selected": int((w == 0).sum()), "states": int(s.state.nunique())}


def share_est(ind, s, P):
    """Share with >=1 (ind boolean), with numerators and denominators."""
    r = est(ind.astype(float), s, P)
    r["selected_count"], r["selected_denominator"] = int(round(r.pop("sum_selected"))), r.pop("n_selected")
    r["non_selected_count"], r["non_selected_denominator"] = int(round(r.pop("sum_non_selected"))), r.pop("n_non_selected")
    r["share_selected"], r["share_non_selected"] = r.pop("mean_selected"), r.pop("mean_non_selected")
    return r


def mean_est(cnt, s, P):
    r = est(cnt, s, P)
    r["buses_selected"], r["buses_non_selected"] = int(round(r.pop("sum_selected"))), int(round(r.pop("sum_non_selected")))
    r["mean_buses_selected"], r["mean_buses_non_selected"] = r.pop("mean_selected"), r.pop("mean_non_selected")
    r["n_selected"], r["n_non_selected"] = r["n_selected"], r["n_non_selected"]
    return r


def fwl_beta(y, w, st):
    yd, wd = demean(y, st), demean(w, st)
    den = float(wd @ wd)
    return float((wd @ yd) / den) if den > 0 else float("nan")


def perm_betas(y, Wp, st):
    Wd = Wp - pd.DataFrame(Wp.T).groupby(np.asarray(st)).transform("mean").values.T
    yd = demean(y, st)
    den = (Wd * Wd).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Wd @ yd) / den, np.nan)


def informative(sm_):
    ct = sm_.groupby("state").win.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return sm_[sm_.state.isin(keep)].copy().reset_index(drop=True)


def shr(k, n):
    return {"count": int(k), "of": int(n), "share": rnd(k / n) if n else None}


def tex_pages(pdf):
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return [re.sub(r"\s+", " ", p) for p in out.split("\f")]


# ============================================================================================ main
def main():
    EX = r68.load_export()
    E22, E23 = EX[EX.fy == "2022"].copy(), EX[EX.fy == "2023"].copy()
    assert E22.id.is_unique and E23.id.is_unique
    # ---------------------------------------------------------------- selectees the agency table resolves (r68 A1 logic)
    D0 = r66.prepare()
    cw0 = D0["cw"].copy()
    cw0["k"] = cw0.district_name_pdf.map(r68.norm)
    ex_name = E22.set_index(["st", "k"])
    overrides = {}
    for _, r in cw0[cw0.nces_id.isna()].iterrows():
        if (r.state, r.k) in ex_name.index:
            eid = ex_name.loc[(r.state, r.k)]["id"]
            if r68.is_fed_id(eid):
                overrides[int(r.row_id)] = eid
    assert overrides == {26: "0620790", 139: "2300069", 205: "2800960", 263: "3904912", 273: "4013530"}, overrides
    for _, r in cw0[cw0.nces_id.notna()].iterrows():     # existing IDs that disagree with the export's name match (none in r68)
        if (r.state, r.k) in ex_name.index and ex_name.loc[(r.state, r.k)]["id"] != r.nces_id and r68.is_fed_id(ex_name.loc[(r.state, r.k)]["id"]):
            raise AssertionError("an existing crosswalk ID disagrees with the export")
    D = r68.prepare_ids(overrides)
    df = r66.frame(D)
    m, s, ct, keep = r66.sample_for(df, "list")
    dtab, allf, matched = D["dtab"], D["allf"], D["matched"]
    N_all = {"selected": int((m.win == 1).sum()), "non_selected": int((m.win == 0).sum())}
    N_est = {"selected": int((s.win == 1).sum()), "non_selected": int((s.win == 0).sum())}
    P = make_perms(s.state.values, NDRAW, SEED)

    # ---------------------------------------------------------------- reproduction check (before anything else)
    e_chk = r66.estimate(s, P=P)
    e_chk45 = r66.estimate(s)       # r66 default: seed 45, as in r68
    r68j = json.load(open(ROOT / "results" / "revival" / "r68_award_records.json"))["A1_ids"]["rerun_with_export_ids"]["new"]
    keys = [f"{DELIV}|share_with_ge1", f"{DELIV}|mean_buses", f"{ANY}|share_with_ge1", f"{ANY}|mean_buses"]
    same = {k: all(e_chk[k][f] == r68j[k][f] for f in ("difference", "se_state_clustered", "p_cluster", "mean_selected", "mean_non_selected")) for k in keys}
    same45 = {k: e_chk45[k] == r68j[k] for k in keys}
    exp_ok = (N_all == {"selected": 372, "non_selected": 889} and
              e_chk[keys[0]]["difference"] == 0.7588 and e_chk[keys[0]]["se_state_clustered"] == 0.0331 and
              e_chk[keys[1]]["difference"] == 4.7797 and e_chk[keys[1]]["se_state_clustered"] == 0.5132 and e_chk[keys[2]]["difference"] == 0.6302)
    R["reproduction_check_r68_A1_rerun"] = {
        "N_all_in_sheet": N_all, "N_estimation_sample_(states_with_both_arms)": N_est, "states_with_both_arms": int(len(keep)),
        "expected": {"selected": 372, "non_selected": 889, "delivered_share": [0.7588, 0.0331], "delivered_mean_buses": [4.7797, 0.5132], "any_stage_share": 0.6302},
        "this_run": {k: {f: e_chk[k][f] for f in ("difference", "se_state_clustered", "p_cluster", "randomisation_p", "mean_selected", "mean_non_selected")} for k in keys},
        "equal_to_stored_r68_json_new_(all_fields_except_randomisation_p)": same,
        "with_r66_default_seed_45_equal_to_stored_r68_json_new_(incl_randomisation_p)": same45,
        "reproduced": bool(exp_ok and all(same.values())),
        "overrides_applied_(crosswalk_row_id: export_ID)": overrides,
        "override_districts_in_estimation_sample": {i: bool(i in set(s.id)) for i in overrides.values()}}
    assert R["reproduction_check_r68_A1_rerun"]["reproduced"], "reproduction of r68 A1 re-run failed"

    # ---------------------------------------------------------------- bus-level data and category columns
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    buses = r54b.add_categories(buses)
    ctab = r54b.category_table(buses)
    last = int(buses.max_q.max())
    R["data"] = {"adoption_data": "WRI v10 (June 2026) bus-level sheet", "latest_stage_quarter_recorded": qlab(last)}

    # ---------------------------------------------------------------- sample columns
    s = s.merge(allf[["enrol", "locale", "pov_rate"]], left_on="id", right_index=True, how="left")
    s["fuel_class"] = s.id.map(matched.set_index("key").fuel_class)
    for c in ctab.columns:
        s[c] = s.id.map(ctab[c]).fillna(0).astype(int)
    for c in ["later_csb_federal_delivered_or_operating", "later_csb_federal_committed", "rebate2022_committed", "pre_oct2022_committed"]:
        s[c] = s.id.map(dtab[c]).fillna(0).astype(int)
    s["pre_oct22"] = s.pre_oct2022_committed.astype(float)
    s["log_enrol"] = np.log(s.enrol.where(s.enrol > 0))
    s["loc_broad"] = (s.locale // 10)
    for k_, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
        s[f"loc_{nm}"] = np.where(s.locale.notna(), (s.loc_broad == k_).astype(float), np.nan)
    assert len(s) == 369 + 889 and (s.win == 1).sum() == 369
    w = s.win.values
    deliv_cnt = s[DELIV].values.astype(float)
    any_cnt = s[ANY].values.astype(float)

    # ================================================================== 1. levels and differences, five readings
    def exp_buses(statuses):
        rows = EX[EX.status.isin(statuses) & (EX.nelec >= 1)]
        return rows.groupby("id").nelec.sum()
    readings = {
        "a_recorded_delivered_or_operating": {"definition": "adoption data: >=1 electric bus with status Delivered or Operating (any funding source)", "export_statuses": None},
        "b_agency_completion_records": {"definition": "(a) OR an agency-table project (funding year 2022 or 2023) with status 'Project Complete' and >=1 electric bus", "export_statuses": ["Project Complete"]},
        "c_rebates_funded_or_closed_out": {"definition": "(a) OR an agency-table project (either funding year) with status 'Project Complete' or 'Funds Awarded' and >=1 electric bus", "export_statuses": ["Project Complete", "Funds Awarded"]},
        "d_any_agency_project": {"definition": "(a) OR any agency-table project (either funding year, any status) with >=1 electric bus", "export_statuses": ["Project Complete", "Funds Awarded", "Selected", "Tentatively Selected"]},
        "e_any_stage_adoption_data": {"definition": "adoption data: >=1 electric bus at any stage (awarded, ordered, delivered, operating)", "export_statuses": None}}
    assert set(EX.status) == {"Project Complete", "Funds Awarded", "Selected", "Tentatively Selected"}
    item1 = {"sample": {"selected": N_est["selected"], "non_selected": N_est["non_selected"], "states_with_both_arms": int(s.state.nunique())}, "readings": {}}
    flags, bus_cnt, bus_cnt_sum = {}, {}, {}
    for nm, d in readings.items():
        if nm.startswith("a_"):
            cnt = deliv_cnt.copy(); cnt_sum = cnt.copy(); flag = cnt > 0
        elif nm.startswith("e_"):
            cnt = any_cnt.copy(); cnt_sum = cnt.copy(); flag = cnt > 0
        else:
            eb = s.id.map(exp_buses(d["export_statuses"])).fillna(0).values.astype(float)
            cnt = np.maximum(deliv_cnt, eb); cnt_sum = deliv_cnt + eb; flag = (deliv_cnt > 0) | (eb > 0)
        flags[nm], bus_cnt[nm], bus_cnt_sum[nm] = flag, cnt, cnt_sum
        row = {"definition": d["definition"], "share_with_ge1_bus": share_est(flag, s, P), "mean_buses": mean_est(cnt, s, P)}
        if d["export_statuses"]:
            row["mean_buses_definition"] = "per district: max(adoption-data delivered or operating buses, electric buses on the qualifying agency projects summed over both funding years)"
            row["mean_buses_alternative_sum_of_both_sources"] = mean_est(cnt_sum, s, P)
            ex_only = flag & ~(deliv_cnt > 0)
            row["agency_only_districts_(not_in_a)"] = {"selected": int(ex_only[w == 1].sum()), "non_selected": int(ex_only[w == 0].sum())}
        item1["readings"][nm] = row
    R["item1_levels_and_differences"] = item1

    # ================================================================== 2. by-quarter series, (a) and (e)
    ids = s.id.values
    bb = buses[buses.key.notna() & buses.key.isin(set(ids))].copy()
    QCOLS = {"awarded": "3p. Quarter awarded", "ordered": "3q. Quarter ordered", "delivered": "3r. Quarter delivered", "operating": "3s. Quarter first operating"}
    for st_, c in QCOLS.items():
        bb[f"q_{st_}"] = bb[c].map(r54.qidx)

    def series_date(b, stages_for_status):
        out = pd.Series(np.nan, index=b.index)
        for st_, sts in stages_for_status.items():
            idx = b.status == st_
            out[idx] = b.loc[idx, [f"q_{x}" for x in sts]].min(axis=1)
        return out
    bb["in_a"] = bb.status.isin(["Delivered", "Operating"])
    bb["date_a"] = series_date(bb, {"Delivered": ["delivered"], "Operating": ["delivered", "operating"]})
    bb.loc[~bb.in_a, "date_a"] = np.nan
    bb["date_b"] = series_date(bb, {"Awarded": ["awarded"], "Ordered": ["awarded", "ordered"], "Delivered": ["awarded", "ordered", "delivered"],
                                    "Operating": ["awarded", "ordered", "delivered", "operating"]})
    bb["in_b"] = True

    def counts_at(q, flag_col, date_col):
        sub = bb[bb[flag_col]]
        ok = (sub[date_col] <= q) | ((q == last) & sub[date_col].isna())
        return sub[ok].groupby("key").size().reindex(ids).fillna(0).astype(int).values
    rows = []
    for q in range(Q_FIRST, last + 1):
        row = {"quarter": qlab(q)}
        for tag, flag, dcol in [("a", "in_a", "date_a"), ("e", "in_b", "date_b")]:
            n = counts_at(q, flag, dcol)
            y = (n > 0).astype(float)
            mm_, k_, g_ = fe_ols(y, s[["win"]], s.state.values)
            row[f"{tag}_selected_count"], row[f"{tag}_selected_of"] = int(y[w == 1].sum()), int((w == 1).sum())
            row[f"{tag}_non_selected_count"], row[f"{tag}_non_selected_of"] = int(y[w == 0].sum()), int((w == 0).sum())
            row[f"{tag}_share_selected"], row[f"{tag}_share_non_selected"] = rnd(y[w == 1].mean()), rnd(y[w == 0].mean())
            row[f"{tag}_diff"], row[f"{tag}_se"] = rnd(mm_.params[1]), rnd(mm_.bse[1])
            if q == Q_FIRST and tag == "a":
                a_q4_ri = ri_diff(y, w, s.state.values, P)[2]
                a_q4_vec = y.copy()
        rows.append(row)
    lastrow = rows[-1]
    R["item2_by_quarter"] = {
        "sample": "estimation sample (all counts, shares, differences and SE on the same 369 / 889 districts)",
        "series_a": "bus status Delivered or Operating; dated by the earliest recorded quarter among the delivery / first-operating stage columns the bus has reached",
        "series_e": "any stage; dated by the earliest recorded quarter among the stage columns the bus has reached",
        "undated_buses": "a bus with no recorded date in its series' stage columns is counted from the last recorded quarter only (r64e rule)",
        "last_recorded_quarter": qlab(last), "table": rows,
        "check_last_quarter_equals_item1_(a)_and_(e)": {
            "a": bool(lastrow["a_diff"] == item1["readings"]["a_recorded_delivered_or_operating"]["share_with_ge1_bus"]["difference"] and lastrow["a_se"] == item1["readings"]["a_recorded_delivered_or_operating"]["share_with_ge1_bus"]["se_state_clustered"]),
            "e": bool(lastrow["e_diff"] == item1["readings"]["e_any_stage_adoption_data"]["share_with_ge1_bus"]["difference"] and lastrow["e_se"] == item1["readings"]["e_any_stage_adoption_data"]["share_with_ge1_bus"]["se_state_clustered"])}}

    # ================================================================== 3. non-selected arm
    ns = s[s.win == 0]
    nN = len(ns)
    CATL = [("strict_nonfederal", "strictly non-federal"), ("later_csb", "later federal rebate or grant round (CSB Rebate Round 3 / Grant Round 2)"),
            ("other_federal", "other federal (Clean Heavy-Duty, DERA, ARP, CMAQ)"), ("unknown", "unknown (all four funding fields blank)"),
            ("rebate2022", "pulled into the 2022 round (CSB Rebate Round 1)")]
    item3 = {"sample": f"non-selected arm of the estimation sample, N = {nN}",
             "category_definition": "bus-level exclusive funding category, first match wins in the order rebate2022 > later_csb > other_federal > strict_nonfederal > unknown (r54b add_categories); a district counts in every category in which it has a bus, so district counts overlap",
             "districts_with_bus_delivered_or_operating": shr((ns[DELIV] > 0).sum(), nN), "districts_with_bus_at_any_stage": shr((ns[ANY] > 0).sum(), nN)}
    for stage, lab_ in [("delivered_or_operating", "by_category_delivered_or_operating"), ("committed", "by_category_any_stage")]:
        item3[lab_] = {c: {"label": l_, **shr((ns[f"cat_{c}_{stage}"] > 0).sum(), nN), "buses": int(ns[f"cat_{c}_{stage}"].sum())} for c, l_ in CATL}
        item3[lab_]["_districts_with_bus_in_more_than_one_category"] = int((sum((ns[f"cat_{c}_{stage}"] > 0).astype(int) for c, _ in CATL) > 1).sum())
    # later federal award with no delivery recorded
    later_adopt = (ns.later_csb_federal_committed > 0)
    e23ids = set(E23.id)
    e23_elec = set(E23[E23.nelec >= 1].id)
    in23 = ns.id.isin(e23ids); in23_elec = ns.id.isin(e23_elec)
    nodel = (ns[DELIV] == 0)
    item3["later_federal_award_with_no_delivery_recorded"] = {
        "definition_primary": "later federal award = a bus funded by CSB Rebate Round 3 or Grant Round 2 at any stage in the adoption data (later_csb_federal flag) OR a funding-year-2023 project with >=1 electric bus in the agency table; no delivery recorded = reading (a) is zero, i.e. no electric bus of any funding source with status Delivered or Operating in the adoption data",
        "primary_union": shr((((later_adopt) | in23_elec) & nodel).sum(), nN),
        "later_award_total_(union)": shr(((later_adopt) | in23_elec).sum(), nN),
        "adoption_data_only_component": shr(((later_adopt) & nodel).sum(), nN),
        "agency_table_2023_project_component": shr(((in23_elec) & nodel).sum(), nN),
        "in_both_components": shr(((later_adopt) & in23_elec & nodel).sum(), nN),
        "alternative_definition_no_later-round_bus_delivered_or_operating_(other_deliveries_allowed)": shr((((later_adopt) | in23_elec) & (ns.later_csb_federal_delivered_or_operating == 0)).sum(), nN),
        "adoption_data_later_round_bus_any_stage_(count)": shr(later_adopt.sum(), nN),
        "adoption_data_later_round_bus_delivered_or_operating_(count)": shr((ns.later_csb_federal_delivered_or_operating > 0).sum(), nN)}
    has23 = ns[in23]
    stat_order = ["Project Complete", "Funds Awarded", "Selected", "Tentatively Selected"]
    e23s = E23.set_index("id")
    tab23 = {}
    for stt in stat_order:
        g = has23[has23.id.map(e23s.status) == stt]
        tab23[stt] = {"districts": int(len(g)), "adoption_data_later_round_bus_delivered_or_operating": int((g.later_csb_federal_delivered_or_operating > 0).sum()),
                      "adoption_data_any_bus_delivered_or_operating_(a)": int((g[DELIV] > 0).sum()), "with_>=1_electric_bus_in_agency_table": int(g.id.map(e23s.nelec).ge(1).sum())}
    item3["agency_table_2023_round_projects_in_non_selected_arm"] = {
        "districts": int(len(has23)), "by_status": tab23,
        "total_adoption_data_later_round_bus_delivered_or_operating": int((has23.later_csb_federal_delivered_or_operating > 0).sum()),
        "total_adoption_data_any_bus_delivered_or_operating_(a)": int((has23[DELIV] > 0).sum()),
        "note": "'delivered' = adoption data show >=1 bus funded by CSB Rebate Round 3 / Grant Round 2 with status Delivered or Operating (primary, as r68 A4); the count on any funding source is beside it"}
    R["item3_non_selected_arm_levels"] = item3

    # ================================================================== groups (enrolment thirds, locale) on the estimation sample
    v = s.enrol.dropna().astype(float)
    q1, q2 = float(v.quantile(1 / 3)), float(v.quantile(2 / 3))
    s["g_enrolment"] = np.where(s.enrol.isna(), "missing", np.where(s.enrol <= q1, "low", np.where(s.enrol <= q2, "middle", "high")))
    s["g_locale"] = s.loc_broad.map({1: "city", 2: "suburb", 3: "town", 4: "rural"}).fillna("missing")
    ORDER = {"enrolment_third": ("g_enrolment", ["low", "middle", "high", "missing"]), "locale": ("g_locale", ["city", "suburb", "town", "rural", "missing"])}
    R["groups"] = {"enrolment_third_cut_points": {"q1_(1/3_quantile)": rnd(q1), "q2_(2/3_quantile)": rnd(q2), "n_nonmissing": int(len(v)),
                                                 "rule": "low: enrolment <= q1; middle: q1 < enrolment <= q2; high: > q2; quantiles of the non-missing CCD 2021-22 enrolment over the estimation sample (selected and non-selected pooled)"},
                   "locale": "NCES EDGE 2021-22 locale code // 10: 1 city, 2 suburb, 3 town, 4 rural", "group_sizes": {k: {lab: {"selected": int(((s[col] == lab) & (s.win == 1)).sum()), "non_selected": int(((s[col] == lab) & (s.win == 0)).sum())} for lab in labs}
                                                                                                    for k, (col, labs) in ORDER.items()}}

    # ================================================================== 4. non-conversion, selected arm
    sel = s[s.win == 1].copy()
    sel["elec_or_mixed"] = sel.fuel_class != "non_electric"
    sel["none_2022_any_stage"] = sel.rebate2022_committed == 0
    sel["absent_fy2022"] = ~sel.id.isin(set(E22.id))
    sel["absent_both_years"] = ~sel.id.isin(set(EX.id))

    def nc_row(g):
        ge = g[g.elec_or_mixed]
        return {"selected_districts": int(len(g)),
                "i_no_2022_round_bus_at_any_stage_among_electric_or_mixed_awards": shr(ge.none_2022_any_stage.sum(), len(ge)),
                "ii_absent_from_agency_table_(funding_year_2022)_all_selected": shr(g.absent_fy2022.sum(), len(g)),
                "ii_absent_from_agency_table_(funding_year_2022)_among_electric_or_mixed": shr(ge.absent_fy2022.sum(), len(ge)),
                "ii_absent_from_agency_table_(either_funding_year)_all_selected": shr(g.absent_both_years.sum(), len(g))}
    item4 = {"sample": f"selected arm of the estimation sample, N = {len(sel)}",
             "fuel_class": "from the October 2022 selectee list's award prices (crosswalk fuel_class): electric_only / mixed_or_undetermined = 'electric or mixed'; non_electric = the CNG / propane awards",
             "definitions": {"i": "no bus funded by CSB Rebate Round 1 at any stage (awarded, ordered, delivered, operating) in the adoption data; denominator = selected districts with an electric or mixed award",
                             "ii": "the district ID has no row for funding year 2022 in the agency's award table (also shown: no row for either funding year)"},
             "fuel_class_counts": sel.fuel_class.value_counts().to_dict(),
             "overall": nc_row(sel), "by_enrolment_third": {lab: nc_row(sel[sel.g_enrolment == lab]) for lab in ORDER["enrolment_third"][1]},
             "by_locale": {lab: nc_row(sel[sel.g_locale == lab]) for lab in ORDER["locale"][1]}}
    se_ = sel[sel.elec_or_mixed]
    item4["cross_tab_among_electric_or_mixed_(i)_by_(ii)"] = {"no_bus_and_absent": int((se_.none_2022_any_stage & se_.absent_fy2022).sum()), "no_bus_and_present": int((se_.none_2022_any_stage & ~se_.absent_fy2022).sum()),
                                                           "bus_and_absent": int((~se_.none_2022_any_stage & se_.absent_fy2022).sum()), "bus_and_present": int((~se_.none_2022_any_stage & ~se_.absent_fy2022).sum())}
    item4["agency_status_of_selected_present_in_fy2022_table"] = sel[~sel.absent_fy2022].id.map(E22.set_index("id").status).value_counts().to_dict()
    R["item4_non_conversion_selected_arm"] = item4

    # ================================================================== 5. heterogeneity of (a)
    Wp = s.win.values.astype(float)[P]
    item5 = {"sample": "estimation sample; each group's difference is a separate-sample estimate (state FE within the group, states with both arms in the group, state-clustered SE)",
             "outcome": "(a) recorded as delivered or operating",
             "equality_test": f"statistic = variance (ddof = 1) of the group-specific differences (group 'missing' excluded); permutation of selection within state over the whole estimation sample, {NDRAW} draws, seed {SEED} (same permutations as item 1); p = (1 + #{{perm statistic >= observed}}) / (valid draws + 1); draws with an undefined group difference are dropped and counted",
             "splits": {}}
    ya = {"share": (deliv_cnt > 0).astype(float), "mean_buses": deliv_cnt}
    for split, (col, labs) in ORDER.items():
        res = {"groups": {}, "equality_test": {}}
        idx = {lab: np.where(s[col].values == lab)[0] for lab in labs}
        betas = {o: {} for o in ya}
        for lab in labs:
            g = s.iloc[idx[lab]]
            row = {"districts": int(len(g)), "selected": int(g.win.sum()), "non_selected": int((1 - g.win).sum())}
            for o, yv in ya.items():
                gi = informative(g.assign(_y=yv[idx[lab]]))
                if len(gi) == 0:
                    row[o] = None; continue
                try:
                    mm_, k_, cl_ = fe_ols(gi._y.values.astype(float), gi[["win"]], gi.state.values)
                    d = {"difference": rnd(mm_.params[1]), "se_state_clustered": rnd(mm_.bse[1]), "p_cluster": rnd(mm_.pvalues[1])}
                except Exception as exc:       # no residual degrees of freedom
                    d = {"difference": None, "se_state_clustered": None, "p_cluster": None, "note": f"not estimable: {type(exc).__name__}"}
                d.update({"selected_used": int(gi.win.sum()), "non_selected_used": int((1 - gi.win).sum()), "states_used": int(gi.state.nunique()),
                          "mean_selected_in_group": rnd(gi.loc[gi.win == 1, "_y"].mean()), "mean_non_selected_in_group": rnd(gi.loc[gi.win == 0, "_y"].mean())})
                row[o] = d
                betas[o][lab] = fwl_beta(yv[idx[lab]], g.win.values.astype(float), g.state.values)
            res["groups"][lab] = row
        tested = [lab for lab in labs if lab != "missing" and all(res["groups"][lab][o] is not None for o in ya)]
        res["equality_test"]["groups_in_test"] = tested
        for o, yv in ya.items():
            obs = np.array([betas[o][lab] for lab in tested])
            perm = np.column_stack([perm_betas(yv[idx[lab]], Wp[:, idx[lab]], s.state.values[idx[lab]]) for lab in tested])
            ok = ~np.isnan(perm).any(axis=1)
            st_obs = float(np.var(obs, ddof=1)); st_p = np.var(perm[ok], axis=1, ddof=1)
            res["equality_test"][o] = {"statistic_variance_of_group_differences": rnd(st_obs, 6), "permutation_mean_of_statistic": rnd(st_p.mean(), 6),
                                       "randomisation_p": rnd((1 + np.sum(st_p >= st_obs - 1e-12)) / (ok.sum() + 1), 4), "draws_used": int(ok.sum()),
                                       "draws_dropped_undefined": int((~ok).sum()), "group_differences_(unrounded_fwl)": {lab: rnd(betas[o][lab], 6) for lab in tested}}
        item5["splits"][split] = res
    R["item5_heterogeneity_reading_a"] = item5

    # ================================================================== 6. balance at the draw
    r54b.SEED = SEED       # the copied r54b.balance() reads this module constant for its permutations (this module instance only)
    bal = r54b.balance(s)
    cov_all = ["log_enrol", "loc_suburb", "loc_town", "loc_rural", "pov_rate", "pre_oct22"]
    comp = s.dropna(subset=cov_all)
    n_used = bal["N_complete_cases_informative_states"]
    a_first = rows[0]
    req = s.requested.values.astype(float)
    item6 = {"sample": "estimation sample",
             "reading_a_at_2022_Q4": {**{k: a_first[k] for k in a_first if k.startswith("a_")}, "randomisation_p": rnd(a_q4_ri, 4), "quarter": a_first["quarter"]},
             "buses_requested": {**est(req, s, P), "variable": "selected: 'Total Number of Buses Requested' on the 2022-10-26 selectee list; non-selected: buses requested on the October 2022 waitlist",
                                 "missing_values": int(np.isnan(req).sum()), "median_selected": float(np.median(req[w == 1])), "median_non_selected": float(np.median(req[w == 0]))},
             "joint_covariate_test_as_r54b": {"covariates": cov_all, "F": bal["joint_test"]["F"], "df_num": bal["joint_test"]["df_num"], "df_den": bal["joint_test"]["df_den"],
                                              "p_cluster_wald": bal["joint_test"]["p_cluster_wald"], "randomisation_p_wald_chi2": bal["joint_test"]["randomisation_p_wald_chi2_within_state_perm"],
                                              "clusters": bal["joint_test"]["G_clusters"], "model": bal["joint_test"]["model"],
                                              "N_in_estimation_sample": int(len(s)), "N_used": int(n_used), "N_dropped_total": int(len(s) - n_used),
                                              "dropped_for_missing_covariate": bal["dropped_for_missing_covariate"],
                                              "dropped_for_no_within_state_variation_after_that": int(len(comp) - n_used), "selected_used": bal["winners"], "non_selected_used": int(n_used - bal["winners"]), "states_used": bal["states"],
                                              "numpy_matches_statsmodels": bal["joint_test"]["numpy_matches_statsmodels"], "permutation_seed": SEED}}
    item6["covariate_differences_state_FE"] = bal["covariate_differences_state_FE"]
    R["item6_balance_at_the_draw"] = item6

    # ================================================================== 7. dollars per additional bus
    d_bus, se_bus = item1["readings"]["a_recorded_delivered_or_operating"]["mean_buses"]["difference"], item1["readings"]["a_recorded_delivered_or_operating"]["mean_buses"]["se_state_clustered"]
    n_sel = int((s.win == 1).sum())
    cwf = D["cw"].copy()
    win_ids = set(s[s.win == 1].id)
    mw = D["matched"][D["matched"].key.isin(win_ids)].copy()
    assert len(mw) == n_sel
    at_selection = float(mw.amount_usd.sum())
    exp_awarded = E22.set_index("id").awarded
    tot_awarded = float(mw.key.map(exp_awarded).fillna(0).sum())
    n_awarded_present = int(mw.key.isin(set(E22.id)).sum())
    # spending records (r68 A3(b) matching rules; cw ID overrides applied)
    USA = r68.USA
    A = pd.read_csv(USA / "Assistance_PrimeAwardSummaries_2026-12-05_H19M05S49_1.csv", dtype=str)
    T = pd.read_csv(USA / "Assistance_PrimeTransactions_2026-12-05_H19M06S10_1.csv", dtype=str)
    A["desc"] = A.prime_award_base_transaction_description.fillna("")
    md = A.desc.str.extract(r"^(?:CANCELLED\s*-\s*)?(?:CSB PROGRAM:\s*)?(20\d\d)\s+(.*)$")
    A["yr"], A["dname"] = md[0], md[1]
    A["st"] = A.primary_place_of_performance_state_name.map(r68.STATE_ABBR)
    A["obl"] = pd.to_numeric(A.total_obligated_amount); A["out"] = pd.to_numeric(A.total_outlayed_amount)
    T["fao"] = pd.to_numeric(T.federal_action_obligation)
    A["has_deobligation"] = A.assistance_award_unique_key.isin(set(T[T.fao < 0].assistance_award_unique_key))
    A22 = A[A.yr == "2022"].copy(); A22["k"] = A22.dname.map(r68.norm)
    cwk = cwf.assign(k_pdf=cwf.district_name_pdf.map(r68.norm), k_ccd=cwf.ccd_name.map(r68.norm))
    cwk["k_exp"] = cwk.key.map(E22.set_index("id")["k"])
    A22["row_id"] = np.nan; A22["stage"] = None
    for sname, col in [("S1_selectee_list_district_name", "k_pdf"), ("S2_export_2022_district_name_for_the_selectee_ID", "k_exp"), ("S3_federal_district_directory_name_(CCD)", "k_ccd")]:
        kk = cwk.dropna(subset=[col]).groupby(["state", col]).row_id.agg(["nunique", "first"])
        kk = kk[kk["nunique"] == 1]["first"]
        todo = A22.row_id.isna()
        hit = pd.Series([kk.get(x, np.nan) for x in zip(A22.st, A22.k)], index=A22.index)
        A22.loc[todo & hit.notna(), "row_id"] = hit[todo & hit.notna()]
        A22.loc[todo & hit.notna(), "stage"] = sname
    A22["row_id"] = A22.row_id.astype("Int64")
    rowset = set(mw.row_id.astype(int))
    a_ = A22[A22.row_id.isin(rowset)]
    covered = int(a_.row_id.nunique())
    net_obl = float(a_.obl.sum())
    coverage = covered / n_sel
    unmatched_sel = mw[~mw.row_id.astype(int).isin(set(A22.row_id.dropna().astype(int)))]
    bases = {"award_at_selection": at_selection, "agency_current_total_awarded_(absent_selectees_count_zero)": tot_awarded, "net_federal_obligations_spending_records_(unmatched_count_zero)": net_obl}
    item7 = {"divisor": {"selected_districts_in_states_with_both_arms": n_sel, "difference_in_buses_(a)": d_bus, "se": se_bus, "additional_buses": rnd(n_sel * d_bus, 2),
                         "interval": "total / (n_selected x (difference +/- 1.96 SE)); low uses difference + 1.96 SE, high uses difference - 1.96 SE"},
             "bases": {nm: r68.per_bus(tot, n_sel, d_bus, se_bus) for nm, tot in bases.items()},
             "numerator_detail": {"award_at_selection": {"selected_districts": n_sel, "usd": int(at_selection)},
                                  "agency_current_total_awarded": {"selected_districts_present_in_fy2022_table": n_awarded_present, "selected_districts_absent_counted_zero": n_sel - n_awarded_present, "usd": rnd(tot_awarded, 2)},
                                  "net_obligations": {"selected_districts_with_a_matched_award": covered, "selected_districts": n_sel, "coverage_share": rnd(coverage, 4),
                                                      "matched_awards": int(len(a_)), "awards_with_a_negative_transaction": int(a_.has_deobligation.sum()), "usd": rnd(net_obl, 2),
                                                      "coverage_rule": "state coverage; below 90% the spending-record figure would be reported as partial",
                                                      "coverage_rule_passed": bool(coverage >= 0.90),
                                                      "unmatched_selected_districts": [{"state": r.state, "name": r.district_name_pdf, "award_at_selection": int(r.amount_usd)} for r in unmatched_sel.itertuples()],
                                                      "matching": "r68 A3(b): spending-record award descriptions '[CSB PROGRAM:] 2022 <name>', normalised name = selectee list name, export name for the ID, or federal directory name, same state of performance, unique match, in that order; net obligation = total_obligated_amount of the award summary"}}}
    R["item7_dollars_per_additional_bus"] = item7

    # ================================================================== 8. awards at the per-bus cap
    EXa = EX.copy()
    EXa["perbus"] = EXa.awarded / EXa.ntot.where(EXa.ntot > 0)
    EXa["atype"] = np.where((EXa.nelec == EXa.ntot) & (EXa.ntot > 0), "all_electric", "other")

    def dist(g):
        x = g.perbus.dropna().round(2)
        if len(x) == 0:
            return {"projects": int(len(g))}
        vc = x.value_counts()
        mode = float(vc.index[0]); ties = [float(i) for i in vc[vc == vc.iloc[0]].index]
        return {"projects": int(len(g)), "projects_with_per_bus_defined": int(len(x)), "projects_with_zero_total_awarded": int((g.awarded == 0).sum()), "projects_with_zero_buses_(per_bus_undefined)": int((g.ntot == 0).sum()), "min": float(x.min()), "q25": float(x.quantile(.25)), "median": float(x.median()), "q75": float(x.quantile(.75)), "max": float(x.max()),
                "mode": mode, "mode_ties": ties if len(ties) > 1 else None, "projects_exactly_at_mode": int(vc.iloc[0]), "share_exactly_at_mode": rnd(vc.iloc[0] / len(x)),
                "top_3_values_(value: projects)": {str(float(i)): int(n) for i, n in vc.head(3).items()}}
    item8 = {"definition": "Total Awarded / Total Number of Buses per project row of the agency table; all_electric = electric buses equal total buses (> 0), other = all remaining rows; priority status = the table's 'Prioritization' column (Yes / Yes, Self-Certified / No); mode on values rounded to cents",
             "rows_with_zero_or_missing_buses_or_award": int(EXa.perbus.isna().sum()), "by_funding_year": {}}
    for fy in ["2022", "2023"]:
        g = EXa[EXa.fy == fy]
        blk = {"all_projects": dist(g), "by_award_type": {t: dist(g[g.atype == t]) for t in ["all_electric", "other"]},
               "by_priority_status": {p: dist(g[g.prio == p]) for p in ["Yes", "Yes, Self-Certified", "No"]},
               "by_priority_status_and_award_type": {f"{p} | {t}": dist(g[(g.prio == p) & (g.atype == t)]) for p in ["Yes", "Yes, Self-Certified", "No"] for t in ["all_electric", "other"]}}
        item8["by_funding_year"][fy] = blk
    # programme guides
    g22, g23 = EPA / "fy22_program_guide_P1014WNH.pdf", EPA / "fy23_program_guide_P101HJVJ.pdf"
    pg22, pg23 = tex_pages(g22), tex_pages(g23)

    def find(pages, needle):
        hits = [i + 1 for i, p in enumerate(pages) if needle in p]
        return hits[::-1]      # last occurrence first (a table heading also appears in the contents page)
    def printed(pages, i):
        m_ = re.findall(r"Page (\d+) of (\d+)", pages[i - 1])
        return m_[-1] if m_ else None
    def q(pages, quote):
        quote = re.sub(r"\s+", " ", quote); h = find(pages, quote)
        return {"quote": quote, "found_verbatim": bool(h), "pdf_page": h[0] if h else None, "printed_page": ("%s of %s" % printed(pages, h[0])) if h and printed(pages, h[0]) else None}
    guides = {"fy22_program_guide_P1014WNH.pdf": {
        "maximum_rebate_per_bus_by_class_and_priority": {
            "Table 2 heading": q(pg22, "Table 2: Maximum Bus Funding Amount per Replacement School Bus"),
            "prioritized row (ZE Class 7+, ZE Class 3-6, CNG 7+, CNG 3-6, Propane 7+, Propane 3-6)": q(pg22, "$375,000 $285,000 $45,000 $30,000 $30,000 $25,000"),
            "not prioritized row (same order)": q(pg22, "$250,000 $190,000 $30,000 $20,000 $20,000 $15,000"),
            "sentence": q(pg22, "The maximum rebate amount per bus is dependent on (1) the bus fuel type, (2) the bus size, 9 and (3) whether the school district to be served by the buses meets one or more prioritization criteria.")},
        "maximum_charging_infrastructure_per_ZE_bus_(Class 3+)": {
            "Table 3 heading": q(pg22, "Table 3: Maximum Charging Infrastructure Amount per Replacement ZE School Bus"),
            "prioritized": q(pg22, "districts that meet one or $20,000"), "not prioritized": q(pg22, "districts that are not $13,000")},
        "values_as_read": {"bus_USD": {"prioritized": {"ZE_class_7+": 375000, "ZE_class_3-6": 285000, "CNG_7+": 45000, "CNG_3-6": 30000, "propane_7+": 30000, "propane_3-6": 25000},
                                        "not_prioritized": {"ZE_class_7+": 250000, "ZE_class_3-6": 190000, "CNG_7+": 30000, "CNG_3-6": 20000, "propane_7+": 20000, "propane_3-6": 15000}},
                           "charger_USD_per_ZE_bus_(class_3+)": {"prioritized": 20000, "not_prioritized": 13000},
                           "bus_plus_charger_USD_ZE": {"prioritized": {"class_7+": 395000, "class_3-6": 305000}, "not_prioritized": {"class_7+": 263000, "class_3-6": 203000}, "note": "sums of Table 2 and Table 3 figures; the guide gives them separately"}}},
        "fy23_program_guide_P101HJVJ.pdf": {
        "maximum_funding_per_bus_by_class_and_priority": {
            "Table 4 heading": q(pg23, "Table 4: Maximum Funding Amount per Replacement School Bus"),
            "sentence_combined": q(pg23, "See Table 4 below for the amounts that EPA will allocate for selected applicants. Funding levels include combined bus and EV charging infrastructure."),
            "sentence_ADA_shipping": q(pg23, "Applicants are able to request up to $20,000 per bus in additional funds for ADA-compliant replacement buses equipped with wheelchair lifts."),
            "sentence_shipping": q(pg23, "can be awarded up to an additional $20,000 per bus for increased shipping costs if selected for funding")},
        "table_4_form": "the table is an image in the PDF (no extractable text)"}}
    # OCR of the FY23 table image (page found by the heading's next page) as a machine check of the values read by eye
    ocr = {"attempted": False}
    try:
        pg_tab = find(pg23, "Table 4: Maximum Funding Amount per Replacement School Bus")[0]
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdftoppm", "-f", str(pg_tab), "-l", str(pg_tab), "-r", "250", "-png", str(g23), f"{td}/p"], check=True)
            png = next(Path(td).glob("p*.png"))
            txt = subprocess.run(["tesseract", str(png), "-", "--psm", "6"], capture_output=True, text=True, check=True).stdout
        toks = {t: (t in txt) for t in ["$345,000", "$265,000", "$200,000", "$145,000", "$45,000", "$30,000", "$35,000", "$25,000", "$20,000"]}
        ocr = {"attempted": True, "pdf_page": pg_tab, "printed_page": ("%s of %s" % printed(pg23, pg_tab)) if printed(pg23, pg_tab) else None, "tokens_found_in_ocr_of_the_table_image": toks}
    except Exception as exc:
        ocr = {"attempted": True, "failed": f"{type(exc).__name__}: {exc}"}
    guides["fy23_program_guide_P101HJVJ.pdf"]["ocr_check_of_table_image"] = ocr
    guides["fy23_program_guide_P101HJVJ.pdf"]["values_as_read_from_the_rendered_table_image"] = {
        "bus_plus_charging_USD": {"prioritized": {"ZE_class_7+": 345000, "ZE_class_3-6": 265000, "CNG_7+": 45000, "CNG_3-6": 30000, "propane_7+": 35000, "propane_3-6": 30000},
                                  "not_prioritized": {"ZE_class_7+": 200000, "ZE_class_3-6": 145000, "CNG_7+": 30000, "CNG_3-6": 20000, "propane_7+": 25000, "propane_3-6": 20000}},
        "separate_amounts": "ZE entries are labelled '(Bus + Charging Infrastructure)'; the guide gives no separate charger amount for 2023",
        "extra_per_bus_not_in_table": "up to USD 20,000 per bus for ADA-compliant buses with wheelchair lifts; up to USD 20,000 per bus for shipping to AK, HI, PR, USVI, GU, AS, CNMI",
        "note": "values transcribed by the executor from the rendered table image; the OCR check above is a machine confirmation of the tokens only"}
    item8["programme_guides_on_disk"] = guides
    R["item8_awards_at_per_bus_cap"] = item8

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Item 1 mean buses for readings (b)-(d): the spec gives no bus-count rule for agency-table projects; used per district max(adoption-data delivered or operating buses, summed electric buses on the qualifying agency projects); the sum of both sources is in the JSON beside it.",
        "Item 3 'later federal award with no delivery recorded': definition stated in the item (adoption-data later-round bus at any stage OR a FY2023 agency project with >=1 electric bus; no delivery = reading (a) zero); alternatives beside it.",
        "Item 4: thirds of enrolment use cut points from the estimation sample pooled over both arms (the same groups as item 5), not thirds within the selected arm; 'absent from the agency's award table' is absent from funding year 2022 rows (either-year count beside it).",
        "Item 5: group differences are separate-sample state-FE estimates; groups with no state holding both arms have no estimate; the 'missing' group is reported but excluded from the equality test.",
        "Item 6: the joint covariate test is r54b.balance() run on this sample; its permutation seed is set to 20261205 (r54b's own constant is 45).",
        "Item 7: FY2023 and FY2022 agency-table rows are not mixed: 'Total Awarded' is taken from the funding-year-2022 row for the selected district's ID only.",
        "Item 8: FY2023 guide Table 4 is an image in the PDF; its values are transcribed from the rendered page (and OCR-checked at the token level), not machine-quoted. OCR (tesseract) returned 8 of the 9 value tokens; it read the not-prioritised ZE Class 7+ cell as '£500,000', while the rendered image shows $200,000 (value used).",
        "Randomisation p-values use seed 20261205; the reproduction check also gives the r66-default seed-45 run, which matches r68's stored file."]
    json.dump(R, open(OUT_JSON, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    write_md(R)
    print("written", OUT_JSON, OUT_MD)


# ============================================================================================ markdown
def pp(x, k=2):
    return "" if x is None else f"{100 * x:.{k}f}"


def write_md(R):
    L = []
    A = L.append
    A("# R69: one table, one sample (generated by scripts/revival/r69_main_table.py; do not edit by hand)")
    sp = R["specification"]
    A(f"\nSpecification: {sp['priority']}; selected arm = {sp['selected_arm']}; estimation sample = {sp['estimation_sample']}; difference = {sp['difference']}; randomisation = {sp['randomisation']}. Differences in points (percentage points for shares), SE in the same units.\n")
    rc = R["reproduction_check_r68_A1_rerun"]
    A("## 0. Reproduction of r68 A1 re-run")
    A(f"* Samples: all in sheet {rc['N_all_in_sheet']['selected']} selected / {rc['N_all_in_sheet']['non_selected']} non-selected; estimation sample (states with both arms, {rc['states_with_both_arms']} states) {rc['N_estimation_sample_(states_with_both_arms)']['selected']} / {rc['N_estimation_sample_(states_with_both_arms)']['non_selected']}.")
    t = rc["this_run"]
    A("\n| Outcome | Difference | SE | Randomisation p (seed 20261205) | Mean selected | Mean non-selected | Expected |\n|---|---|---|---|---|---|---|")
    exp = {f"{DELIV}|share_with_ge1": "0.7588 / 0.0331", f"{DELIV}|mean_buses": "4.7797 / 0.5132", f"{ANY}|share_with_ge1": "0.6302", f"{ANY}|mean_buses": "(not specified; r68 stored 4.3024)"}
    for k, v in t.items():
        A(f"| {k} | {v['difference']} | {v['se_state_clustered']} | {v['randomisation_p']} | {v['mean_selected']} | {v['mean_non_selected']} | {exp[k]} |")
    A(f"* Equal to the stored r68 file on every field except randomisation p: {rc['equal_to_stored_r68_json_new_(all_fields_except_randomisation_p)']}.")
    A(f"* With the r66 default seed 45 equal to the stored r68 file including randomisation p: {rc['with_r66_default_seed_45_equal_to_stored_r68_json_new_(incl_randomisation_p)']}.")
    A(f"* Reproduced: {rc['reproduced']}. Overrides (crosswalk row: export ID): {rc['overrides_applied_(crosswalk_row_id: export_ID)']}; in the estimation sample: {rc['override_districts_in_estimation_sample']}.")

    A("\n## 1. Levels and differences, five readings (estimation sample)")
    A("\n| Reading | Selected: count / N (share %) | Non-selected: count / N (share %) | Difference (points) | SE | p cluster | Randomisation p |\n|---|---|---|---|---|---|---|")
    for nm, r in R["item1_levels_and_differences"]["readings"].items():
        x = r["share_with_ge1_bus"]
        A(f"| {nm} | {x['selected_count']} / {x['selected_denominator']} ({pp(x['share_selected'], 1)}) | {x['non_selected_count']} / {x['non_selected_denominator']} ({pp(x['share_non_selected'], 1)}) | {pp(x['difference'])} | {pp(x['se_state_clustered'])} | {x['p_cluster']} | {x['randomisation_p']} |")
    A("\n| Reading | Selected: buses / N (mean) | Non-selected: buses / N (mean) | Difference (buses per district) | SE | p cluster | Randomisation p |\n|---|---|---|---|---|---|---|")
    for nm, r in R["item1_levels_and_differences"]["readings"].items():
        x = r["mean_buses"]
        A(f"| {nm} | {x['buses_selected']} / {x['n_selected']} ({x['mean_buses_selected']}) | {x['buses_non_selected']} / {x['n_non_selected']} ({x['mean_buses_non_selected']}) | {x['difference']} | {x['se_state_clustered']} | {x['p_cluster']} | {x['randomisation_p']} |")
    for nm, r in R["item1_levels_and_differences"]["readings"].items():
        A(f"* {nm}: {r['definition']}." + (f" Agency-only districts (not in (a)): selected {r['agency_only_districts_(not_in_a)']['selected']}, non-selected {r['agency_only_districts_(not_in_a)']['non_selected']}. Mean buses: {r['mean_buses_definition']}; sum-of-sources variant: difference {r['mean_buses_alternative_sum_of_both_sources']['difference']} (SE {r['mean_buses_alternative_sum_of_both_sources']['se_state_clustered']})." if "agency_only_districts_(not_in_a)" in r else ""))

    i2 = R["item2_by_quarter"]
    A("\n## 2. By-quarter series, readings (a) and (e) (estimation sample)")
    A(f"Last recorded quarter in the data: {i2['last_recorded_quarter']}. Undated buses: {i2['undated_buses']}.\n")
    A("| Quarter | (a) selected n/N (%) | (a) non-selected n/N (%) | (a) diff (points) | (a) SE | (e) selected n/N (%) | (e) non-selected n/N (%) | (e) diff (points) | (e) SE |\n|---|---|---|---|---|---|---|---|---|")
    for r in i2["table"]:
        A(f"| {r['quarter']} | {r['a_selected_count']}/{r['a_selected_of']} ({pp(r['a_share_selected'], 1)}) | {r['a_non_selected_count']}/{r['a_non_selected_of']} ({pp(r['a_share_non_selected'], 1)}) | {pp(r['a_diff'])} | {pp(r['a_se'])} | "
          f"{r['e_selected_count']}/{r['e_selected_of']} ({pp(r['e_share_selected'], 1)}) | {r['e_non_selected_count']}/{r['e_non_selected_of']} ({pp(r['e_share_non_selected'], 1)}) | {pp(r['e_diff'])} | {pp(r['e_se'])} |")
    A(f"\nLast quarter equals item 1 (a) / (e): {i2['check_last_quarter_equals_item1_(a)_and_(e)']}.")

    i3 = R["item3_non_selected_arm_levels"]
    A(f"\n## 3. Non-selected arm, levels ({i3['sample']})")
    A(f"\nCategory definition: {i3['category_definition']}.\n")
    A(f"* Districts with a bus delivered or operating: {i3['districts_with_bus_delivered_or_operating']['count']} / {i3['districts_with_bus_delivered_or_operating']['of']} ({pp(i3['districts_with_bus_delivered_or_operating']['share'], 1)}%); at any stage: {i3['districts_with_bus_at_any_stage']['count']} / {i3['districts_with_bus_at_any_stage']['of']} ({pp(i3['districts_with_bus_at_any_stage']['share'], 1)}%).")
    A("\n| Funding category | Delivered or operating: districts / N (%) | buses | Any stage: districts / N (%) | buses |\n|---|---|---|---|---|")
    for c, _ in CATL_ORDER():
        a, b = i3["by_category_delivered_or_operating"][c], i3["by_category_any_stage"][c]
        A(f"| {a['label']} | {a['count']} / {a['of']} ({pp(a['share'], 1)}) | {a['buses']} | {b['count']} / {b['of']} ({pp(b['share'], 1)}) | {b['buses']} |")
    A(f"\nDistricts with buses in more than one category: delivered or operating {i3['by_category_delivered_or_operating']['_districts_with_bus_in_more_than_one_category']}; any stage {i3['by_category_any_stage']['_districts_with_bus_in_more_than_one_category']}.")
    lf = i3["later_federal_award_with_no_delivery_recorded"]
    A(f"\n**Later federal award, no delivery recorded.** Definition: {lf['definition_primary']}.\n")
    for k, v in lf.items():
        if isinstance(v, dict):
            A(f"* {k}: {v['count']} / {v['of']} ({pp(v['share'], 1)}%)")
    a23 = i3["agency_table_2023_round_projects_in_non_selected_arm"]
    A(f"\n**Funding-year-2023 agency projects in the non-selected arm: {a23['districts']} districts.**\n")
    A("| Status | Districts | Adoption data: later-round bus delivered or operating | Adoption data: any bus delivered or operating (a) | With >=1 electric bus in agency table |\n|---|---|---|---|---|")
    for k, v in a23["by_status"].items():
        A(f"| {k} | {v['districts']} | {v['adoption_data_later_round_bus_delivered_or_operating']} | {v['adoption_data_any_bus_delivered_or_operating_(a)']} | {v['with_>=1_electric_bus_in_agency_table']} |")
    A(f"| Total | {a23['districts']} | {a23['total_adoption_data_later_round_bus_delivered_or_operating']} | {a23['total_adoption_data_any_bus_delivered_or_operating_(a)']} | |")
    A(f"\n{a23['note']}.")

    g = R["groups"]
    A(f"\n## Groups used in items 4 and 5\n* Enrolment thirds: cut points {g['enrolment_third_cut_points']['q1_(1/3_quantile)']} and {g['enrolment_third_cut_points']['q2_(2/3_quantile)']} (n non-missing {g['enrolment_third_cut_points']['n_nonmissing']}); {g['enrolment_third_cut_points']['rule']}.\n* Locale: {g['locale']}.\n")
    A("| Group | Selected | Non-selected |\n|---|---|---|")
    for k, v in g["group_sizes"].items():
        for lab, c in v.items():
            A(f"| {k}: {lab} | {c['selected']} | {c['non_selected']} |")

    i4 = R["item4_non_conversion_selected_arm"]
    A(f"\n## 4. Non-conversion, selected arm ({i4['sample']})")
    A(f"\n* (i): {i4['definitions']['i']}.\n* (ii): {i4['definitions']['ii']}.\n* Fuel class counts: {i4['fuel_class_counts']}.\n")
    A("| Group | Selected | (i) none from 2022 round, any stage: n / electric-or-mixed (%) | (ii) absent FY2022, all selected: n / N (%) | (ii) absent FY2022, electric-or-mixed: n / N (%) | absent from either year, all: n / N (%) |\n|---|---|---|---|---|---|")
    def nrow(lab, r):
        a = r["i_no_2022_round_bus_at_any_stage_among_electric_or_mixed_awards"]; b = r["ii_absent_from_agency_table_(funding_year_2022)_all_selected"]
        c = r["ii_absent_from_agency_table_(funding_year_2022)_among_electric_or_mixed"]; d = r["ii_absent_from_agency_table_(either_funding_year)_all_selected"]
        f = lambda x: f"{x['count']} / {x['of']} ({pp(x['share'], 1)})"
        A(f"| {lab} | {r['selected_districts']} | {f(a)} | {f(b)} | {f(c)} | {f(d)} |")
    nrow("Overall", i4["overall"])
    for lab, r in i4["by_enrolment_third"].items(): nrow(f"Enrolment: {lab}", r)
    for lab, r in i4["by_locale"].items(): nrow(f"Locale: {lab}", r)
    A(f"\nCross-tab among electric or mixed awards, (i) by (ii): {i4['cross_tab_among_electric_or_mixed_(i)_by_(ii)']}. Agency status of selected districts present in the FY2022 table: {i4['agency_status_of_selected_present_in_fy2022_table']}.")

    i5 = R["item5_heterogeneity_reading_a"]
    A(f"\n## 5. Heterogeneity of reading (a) ({i5['sample']})")
    A(f"\nEquality test: {i5['equality_test']}\n")
    for split, res in i5["splits"].items():
        A(f"\n**{split}**\n")
        A("| Group | Districts (sel / non-sel) | Used (sel / non-sel / states) | Share: difference (points) | SE | Mean buses: difference | SE |\n|---|---|---|---|---|---|---|")
        for lab, r in res["groups"].items():
            s_, m_ = r["share"], r["mean_buses"]
            if s_ is None:
                A(f"| {lab} | {r['selected']} / {r['non_selected']} | no state with both arms | | | | |"); continue
            A(f"| {lab} | {r['selected']} / {r['non_selected']} | {s_['selected_used']} / {s_['non_selected_used']} / {s_['states_used']} | {pp(s_['difference']) if s_['difference'] is not None else 'n/a'} | {pp(s_['se_state_clustered']) if s_['se_state_clustered'] is not None else 'n/a'} | {m_['difference'] if m_['difference'] is not None else 'n/a'} | {m_['se_state_clustered'] if m_['se_state_clustered'] is not None else 'n/a'} |")
        et = res["equality_test"]
        A(f"\nGroups in test: {et['groups_in_test']}.")
        for o in ("share", "mean_buses"):
            e = et[o]
            A(f"* {o}: statistic (variance of group differences) = {e['statistic_variance_of_group_differences']}, permutation mean {e['permutation_mean_of_statistic']}, randomisation p = {e['randomisation_p']} ({e['draws_used']} draws used, {e['draws_dropped_undefined']} dropped).")

    i6 = R["item6_balance_at_the_draw"]
    q4 = i6["reading_a_at_2022_Q4"]
    A(f"\n## 6. Balance at the draw ({i6['sample']})")
    A(f"\n* Reading (a) at {q4['quarter']}: selected {q4['a_selected_count']} / {q4['a_selected_of']} ({pp(q4['a_share_selected'], 1)}%), non-selected {q4['a_non_selected_count']} / {q4['a_non_selected_of']} ({pp(q4['a_share_non_selected'], 1)}%), difference {pp(q4['a_diff'])} points (SE {pp(q4['a_se'])}), randomisation p {q4['randomisation_p']}.")
    br = i6["buses_requested"]
    A(f"* Buses requested: mean selected {br['mean_selected']} (n {br['n_selected']}), non-selected {br['mean_non_selected']} (n {br['n_non_selected']}); difference {br['difference']} (SE {br['se_state_clustered']}), p cluster {br['p_cluster']}, randomisation p {br['randomisation_p']}; medians {br['median_selected']} / {br['median_non_selected']}; missing {br['missing_values']}. {br['variable']}.")
    jt = i6["joint_covariate_test_as_r54b"]
    A(f"* Joint covariate test (r54b): F = {jt['F']} (df {jt['df_num']}, {jt['df_den']}), clustered p = {jt['p_cluster_wald']}, randomisation p = {jt['randomisation_p_wald_chi2']} (seed {jt['permutation_seed']}); clusters {jt['clusters']}; N used {jt['N_used']} of {jt['N_in_estimation_sample']} (selected {jt['selected_used']}, non-selected {jt['non_selected_used']}, states {jt['states_used']}); dropped {jt['N_dropped_total']}: {jt['dropped_for_missing_covariate']} for a missing covariate, {jt['dropped_for_no_within_state_variation_after_that']} for no within-state variation afterwards. Covariates: {jt['covariates']}.")
    A("\n| Covariate | Mean selected | Mean non-selected | Difference | SE | p |\n|---|---|---|---|---|---|")
    for c, v in i6["covariate_differences_state_FE"].items():
        A(f"| {c} | {v['mean_winners']} | {v['mean_losers']} | {v['winner_minus_loser']} | {v['se_state_clustered']} | {v['p']} |")

    i7 = R["item7_dollars_per_additional_bus"]
    dv = i7["divisor"]
    A(f"\n## 7. Dollars per additional bus")
    A(f"\nDivisor: {dv['selected_districts_in_states_with_both_arms']} selected districts x {dv['difference_in_buses_(a)']} buses (SE {dv['se']}) = {dv['additional_buses']} additional buses. Interval: {dv['interval']}.\n")
    A("| Basis | Numerator (USD) | Per additional bus (USD) | Low (USD) | High (USD) |\n|---|---|---|---|---|")
    for nm, b in i7["bases"].items():
        A(f"| {nm} | {b['numerator_usd']:,.0f} | {b['point']:,.0f} | {b['low_(difference_plus_1.96se)']:,.0f} | {b['high_(difference_minus_1.96se)']:,.0f} |")
    nd = i7["numerator_detail"]
    A(f"\n* Award at selection: {nd['award_at_selection']['selected_districts']} selected districts, USD {nd['award_at_selection']['usd']:,}.")
    A(f"* Agency current Total Awarded: {nd['agency_current_total_awarded']['selected_districts_present_in_fy2022_table']} present in the FY2022 table, {nd['agency_current_total_awarded']['selected_districts_absent_counted_zero']} absent counted zero, USD {nd['agency_current_total_awarded']['usd']:,.0f}.")
    n_ = nd["net_obligations"]
    A(f"* Net obligations: {n_['selected_districts_with_a_matched_award']} of {n_['selected_districts']} selected districts matched to a spending record (coverage {pp(n_['coverage_share'], 1)}%; 90% rule passed: {n_['coverage_rule_passed']}); {n_['matched_awards']} awards, {n_['awards_with_a_negative_transaction']} with a negative transaction; USD {n_['usd']:,.0f}. Unmatched: {n_['unmatched_selected_districts']}. Matching: {n_['matching']}.")

    i8 = R["item8_awards_at_per_bus_cap"]
    A(f"\n## 8. Awards at the per-bus cap")
    A(f"\nDefinition: {i8['definition']}. Rows with zero or missing buses or award: {i8['rows_with_zero_or_missing_buses_or_award']}.\n")
    def drow(lab, d):
        if "min" not in d:
            return f"| {lab} | {d['projects']} | | | | | | | | | | |"
        ties = (" (ties " + ", ".join(f"{x:,.2f}" for x in d["mode_ties"]) + ")") if d["mode_ties"] else ""
        return f"| {lab} | {d['projects']} | {d['projects_with_zero_total_awarded']} | {d['projects_with_zero_buses_(per_bus_undefined)']} | {d['min']:,.0f} | {d['q25']:,.0f} | {d['median']:,.0f} | {d['q75']:,.0f} | {d['max']:,.0f} | {d['mode']:,.0f}{ties} | {d['projects_exactly_at_mode']} | {pp(d['share_exactly_at_mode'], 1)} |"
    for fy, blk in i8["by_funding_year"].items():
        A(f"\n**Funding year {fy}** (Total Awarded per bus, USD)\n")
        A("| Group | Projects | Zero award | Zero buses | Min | Q1 | Median | Q3 | Max | Mode | At mode | Share at mode (%) |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        A(drow("All projects", blk["all_projects"]))
        for k, v in blk["by_priority_status"].items(): A(drow(f"Priority: {k}", v))
        for k, v in blk["by_award_type"].items(): A(drow(f"Award type: {k}", v))
        for k, v in blk["by_priority_status_and_award_type"].items(): A(drow(f"{k}", v))
    A("\n**Programme guides on disk**\n")
    for gname, gd in i8["programme_guides_on_disk"].items():
        A(f"\n`{gname}`\n")
        def walk(d, pre=""):
            for k, v in d.items():
                if isinstance(v, dict) and "quote" in v:
                    A(f"* {pre}{k}: \"{v['quote']}\" (PDF page {v['pdf_page']}; printed page {v['printed_page']}; found verbatim: {v['found_verbatim']})")
                elif isinstance(v, dict):
                    A(f"* {pre}{k}:"); walk(v, pre + "  ")
                else:
                    A(f"* {pre}{k}: {v}")
        walk(gd)
    A("\n## Not computed as specified, or definitions chosen\n")
    for n in R["not_computed_as_specified_or_caveats"]:
        A(f"* {n}")
    open(OUT_MD, "w").write("\n".join(L) + "\n")


def CATL_ORDER():
    return [("strict_nonfederal", ""), ("later_csb", ""), ("other_federal", ""), ("unknown", ""), ("rebate2022", "")]


if __name__ == "__main__":
    main()
