"""R66 items 1-5: repairs to the school-bus lottery package that need only files on disk.
Executes items 1 to 5 of the section "R66, specified 2026-12-05 before running" at the end of results/revival/R64_LOTTERY_PAPER_PLAN.md.
(Items 6 and 7 are done elsewhere, in r66b_* files.)

Run:  python3 -I scripts/revival/r66_lottery_repairs.py
Output: results/revival/r66_lottery_repairs.json

Reuse: loaders, helpers (fe_ols, make_perms, ri_diff) from scripts/revival/r54_school_bus_lottery.py; the sample construction is a copy of
scripts/revival/r54b_school_bus_itt.py main() (arms, bus-stage logic, state-adjusted difference, informative-state rule, seed 45, 1000 draws);
county classes, published values and benefit arithmetic are imported from scripts/revival/r65_published_benefit.py (main() not run).
Neither script is edited.
"""
import importlib.util, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r54 = load("r54_school_bus_lottery")
r65 = load("r65_published_benefit")
fe_ols, make_perms, ri_diff, rnd = r54.fe_ols, r54.make_perms, r54.ri_diff, r54.rnd

OUT = ROOT / "results" / "revival" / "r66_lottery_repairs.json"
R54B_JSON = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
R65_JSON = ROOT / "results" / "revival" / "r65_published_benefit.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
SEED, NDRAW = 45, 1000            # as R54b
BOOT_SEED, BOOT_DRAWS = 20261205, 2000
DELIV = "all_delivered_or_operating"
ANY = "all_committed"
NOTES = []
R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md, section 'R66, specified 2026-12-05 before running', items 1-5", "run_date": "2026-12-05",
     "randomisation": {"seed": SEED, "draws": NDRAW, "note": "as R54b: within-state permutation of selection; p = (1 + #{|perm| >= |obs|}) / (draws + 1)"},
     "bootstrap": {"seed": BOOT_SEED, "draws": BOOT_DRAWS}}


def informative(sm_):
    ct = sm_.groupby("state").win.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return sm_[sm_.state.isin(keep)].copy().reset_index(drop=True), ct, keep


# =============================================================================================== data (copy of R54b main() ingredients)
def prepare():
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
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
    # May 2022 priority list (as R54b)
    prio_xlsx = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    prio_xlsx["key"] = r54.id_series(prio_xlsx["District ID"], strict=False)[0]
    ycols = [c for c in prio_xlsx.columns if c.startswith(("Is the district", "Does the district"))]
    prio_xlsx["prior"] = prio_xlsx[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = prio_xlsx[prio_xlsx.key.notna()].drop_duplicates("key").set_index("key").prior
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    excluded = cw[cw.match_quality != "exact_normalised"].copy()
    matched["prior_cw"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool).values
    matched["prior_list"] = matched.key.map(pmap).fillna(False).astype(bool).values
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    allf = allf.set_index("id")
    return dict(w22=w22, pmap=pmap, cw=cw, matched=matched, excluded=excluded, allf=allf, dtab=dtab, sheet_ids=sheet_ids)


def frame(D):
    """One row per district on either list (matched selectee or waitlisted). Priority columns: base (as R54b), list (May 2022 list, both arms),
    flag_strict / flag_either (agency's own flag on each list; see item 1)."""
    w22, matched, allf, dtab = D["w22"], D["matched"], D["allf"], D["dtab"]
    pmap = D["pmap"]
    gm = {i: "loser" for i in w22.id}
    base = dict(zip(w22.id, w22.prior))
    listp = {i: bool(pmap.get(i, False)) for i in w22.id}
    flag_strict = dict(zip(w22.id, w22.prior)); flag_either = dict(zip(w22.id, w22.prior))
    req = dict(zip(w22.id, w22.n_total.astype(float)))
    price = {i: "waitlist_flag" for i in w22.id}
    for _, r in matched.iterrows():
        i = r.key
        assert i not in gm, "selectee on waitlist"
        gm[i] = "winner"; base[i] = bool(r.prior_cw); listp[i] = bool(r.prior_list)
        pi = r.price_implied_priority
        price[i] = pi
        flag_strict[i] = (pi == "prioritised")             # 'either' and 'non_prioritised' -> False; 'either' handled by sample rule below
        flag_either[i] = pi in ("prioritised", "either")
        req[i] = float(r.buses)
    df = pd.DataFrame({"id": list(gm), "group": list(gm.values())})
    df["win"] = (df.group == "winner").astype(int)
    df["base"] = df.id.map(base); df["list"] = df.id.map(listp)
    df["price_class"] = df.id.map(price)
    df["flag_strict"] = df.id.map(flag_strict); df["flag_either"] = df.id.map(flag_either)
    df["requested"] = df.id.map(req)
    df = df.join(allf[["state", "in_sheet"]], on="id")
    for c in [DELIV, ANY, "rebate2022_committed"]:
        df[c] = df.id.map(dtab[c]).fillna(0).where(df.in_sheet)
    return df


def sample_for(df, rule_col, exclude_either=False):
    m = df[df[rule_col] & df.in_sheet & df.state.notna()].copy()
    if exclude_either:
        m = m[m.price_class != "either"]
    m = m.reset_index(drop=True)
    samp, ct, keep = informative(m)
    return m, samp, ct, keep


def arm_n(m, samp):
    return {"all_in_sheet": {"selected": int((m.win == 1).sum()), "non_selected": int((m.win == 0).sum())},
            "informative_states_(estimation_sample)": {"selected": int((samp.win == 1).sum()), "non_selected": int((samp.win == 0).sum())}}


def estimate(samp, outs=((DELIV, "share"), (DELIV, "mean"), (ANY, "share"), (ANY, "mean")), P=None, y_override=None):
    if P is None:
        P = make_perms(samp.state.values, NDRAW, SEED)
    res = {}
    for o, kind in outs:
        v = samp[o].values.astype(float)
        yv = (v > 0).astype(float) if kind == "share" else v
        m, k, g = fe_ols(yv, samp[["win"]], samp.state.values)
        b, bp, p = ri_diff(yv, samp.win.values, samp.state.values, P)
        assert abs(b - m.params[1]) < 1e-8
        res[f"{o}|{'share_with_ge1' if kind == 'share' else 'mean_buses'}"] = {
            "difference": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
            "mean_selected": rnd(yv[samp.win.values == 1].mean()), "mean_non_selected": rnd(yv[samp.win.values == 0].mean())}
    return res


# =============================================================================================== main
def main():
    D = prepare()
    df = frame(D)
    matched, excluded, w22, cw = D["matched"], D["excluded"], D["w22"], D["cw"]

    # ------------------------------------------------------------------ baseline reproduction
    m0, s0, ct0, keep0 = sample_for(df, "base")
    n0 = arm_n(m0, s0)
    est0 = estimate(s0)
    r54b = json.load(open(R54B_JSON))["outcomes"]["differences_state_FE_informative_states"]
    chk = {}
    for key, jk in [(f"{DELIV}|share_with_ge1", f"{DELIV}|share_with_ge1"), (f"{DELIV}|mean_buses", f"{DELIV}|mean_buses"),
                    (f"{ANY}|share_with_ge1", f"{ANY}|share_with_ge1"), (f"{ANY}|mean_buses", f"{ANY}|mean_buses")]:
        j = r54b[jk]
        chk[key] = {"this_script": [est0[key]["difference"], est0[key]["se_state_clustered"], est0[key]["p_cluster"], est0[key]["randomisation_p"]],
                    "stored_R54b": [j["winner_minus_loser"], j["se_state_clustered"], j["p_cluster"], j["randomisation_p"]]}
        chk[key]["equal"] = chk[key]["this_script"] == chk[key]["stored_R54b"]
    expected = {"N_selected_all": 368, "N_non_selected_all": 917, "N_selected_informative": 365, "N_non_selected_informative": 917,
                "deliv_share": (0.7617, 0.0333), "deliv_mean": (4.8157, 0.5177), "any_share": (0.6294, 0.0340)}
    repro = {"sample_N": n0, "expected_from_task": expected, "estimates": est0, "check_against_stored_R54b_json": chk,
             "reproduced": bool(n0["all_in_sheet"] == {"selected": 368, "non_selected": 917} and n0["informative_states_(estimation_sample)"] == {"selected": 365, "non_selected": 917}
                                and (est0[f"{DELIV}|share_with_ge1"]["difference"], est0[f"{DELIV}|share_with_ge1"]["se_state_clustered"]) == (0.7617, 0.0333)
                                and (est0[f"{DELIV}|mean_buses"]["difference"], est0[f"{DELIV}|mean_buses"]["se_state_clustered"]) == (4.8157, 0.5177)
                                and (est0[f"{ANY}|share_with_ge1"]["difference"], est0[f"{ANY}|share_with_ge1"]["se_state_clustered"]) == (0.6294, 0.0340)
                                and all(v["equal"] for v in chk.values()))}
    R["baseline_reproduction"] = repro

    # ------------------------------------------------------------------ item 1
    # (a) how the baseline assigns priority, and the selectee list in and out of the sample
    sel_rows = cw.copy()
    sel_rows["in_matched"] = sel_rows.match_quality == "exact_normalised"
    sel_rows["key_in_sheet"] = sel_rows.key.isin(D["sheet_ids"])
    mm = matched.copy()
    mm["in_sheet"] = mm.key.isin(D["sheet_ids"])
    mm["state_ok"] = mm.key.map(D["allf"].state).notna()
    on_list = mm[mm.prior_cw]
    not_in_sheet = on_list[~on_list.in_sheet | ~on_list.state_ok]
    in_main = on_list[on_list.in_sheet & on_list.state_ok]
    inform_ids = set(s0[s0.win == 1].id)
    in_est = in_main[in_main.key.isin(inform_ids)]
    out_noinfo = in_main[~in_main.key.isin(inform_ids)]
    not_on_list = mm[~mm.prior_cw]
    st_counts = D["allf"].loc[out_noinfo.key, "state"].value_counts().to_dict()
    ex_rows = excluded[["row_id", "state", "applicant_org", "district_name_pdf", "buses", "amount_usd", "price_implied_priority", "match_quality", "candidate_ids"]].to_dict("records")
    prior_mismatch = int((matched.prior_cw != matched.prior_list).sum())
    assert prior_mismatch == 0
    wl_in = df[df.group == "loser"]
    item1 = {
        "baseline_priority_assignment": {
            "selected_arm": "crosswalk file /home/user/zdata/school_bus/epa/selectee_id_crosswalk.csv, field prioritised_per_2022_list (True / blank), which is the May 2022 priority list "
                            "(2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx, 'List of Prioritized Districts': any 'Yes' in the rural, high-need, Impact Aid, Bureau-funded columns), looked up by NCES ID; blank counted as not prioritised",
            "non_selected_arm": "waitlist PDF 2022-csb-applicant-waitlist_1.pdf (parsed by r54.parse_waitlist_2022), field 'Prioritized' == 'Yes' (the agency's flag on the waitlist)",
            "so_baseline_uses_different_sources_in_the_two_arms": True,
            "crosswalk_field_vs_May_list_recomputed_mismatches_among_385_matched": prior_mismatch,
            "selectee_list_has_a_priority_flag": False,
            "selectee_list_note": "List-of-CSB-Rebate-FY2022-Selectees-Final.pdf columns: applicant, district name, state, buses requested, total rebate amount awarded; no priority column (epa/SOURCES.md: 'no priority flag'). The only agency-side indicator on it is the price per bus (price_implied_priority in the crosswalk: 'prioritised' / 'non_prioritised' / 'either')."},
        "selectee_list_rows": 391,
        "selectee_list_in_and_out_of_estimation": {
            "rows_on_list": 391,
            "out_no_unique_district_ID": {"n": int(len(excluded)), "reason": "5 ambiguous (the list's district name matches two federal district IDs) and 1 unmatched (no federal district ID: Morongo Band of Mission Indians); cannot be linked to the adoption data or to a state-level district",
                                          "rows": ex_rows},
            "matched_to_one_district_ID": int(len(matched)),
            "out_matched_not_on_May_2022_priority_list": {"n": int(len(not_on_list)), "reason": "baseline sample keeps only prioritised districts; these 16 are not on the May 2022 list (levels only in R54b)",
                                                           "price_implied_priority": not_on_list.price_implied_priority.value_counts().to_dict(),
                                                           "fuel_class": not_on_list.fuel_class.value_counts().to_dict()},
            "matched_on_May_list": int(len(on_list)),
            "out_on_list_but_not_in_WRI_district_sheet_or_no_state": {"n": int(len(not_in_sheet)), "reason": "not in the adoption data's district sheet (no recorded electric-bus commitment row), so no outcome",
                                                                      "ids": not_in_sheet.key.tolist(), "state": not_in_sheet.state.tolist()},
            "in_baseline_sample_(prioritised_in_sheet)": int(len(in_main)),
            "out_of_estimation_sample_state_has_no_non_selected": {"n": int(len(out_noinfo)), "reason": "state has no within-state contrast (no prioritised non-selected district in the sheet); contributes nothing to the state-fixed-effects estimate",
                                                                    "states": st_counts},
            "in_estimation_sample": int(len(in_est)),
            "reconciliation": "391 = 6 + 16 + %d + %d + %d" % (len(not_in_sheet), len(out_noinfo), len(in_est))},
        "non_selected_arm_for_reference": {"waitlist_rows": int(len(w22)), "flagged_prioritised": int(w22.prior.sum()),
                                           "flagged_prioritised_and_in_sheet_(baseline_sample)": int((wl_in.base & wl_in.in_sheet & wl_in.state.notna()).sum())}}
    assert item1["selectee_list_in_and_out_of_estimation"]["in_estimation_sample"] == 365 and len(in_main) == 368
    assert 391 == len(excluded) + len(not_on_list) + len(not_in_sheet) + len(out_noinfo) + len(in_est)

    # waitlist: flag vs May list
    wl_df = df[df.group == "loser"].copy()
    item1["waitlist_flag_vs_May_list"] = {
        "flag_yes_and_on_list": int((wl_df.base & wl_df.list).sum()), "flag_yes_not_on_list": int((wl_df.base & ~wl_df.list).sum()),
        "flag_no_but_on_list": int((~wl_df.base & wl_df.list).sum()), "flag_no_not_on_list": int((~wl_df.base & ~wl_df.list).sum()),
        "ids_on_waitlist_not_in_May_list_file_at_all": int((~wl_df.id.isin(set(D["pmap"].index))).sum())}
    item1["price_indicator_selected_matched"] = matched.price_implied_priority.value_counts().to_dict()
    item1["price_indicator_among_baseline_368_selected"] = m0[m0.win == 1].price_class.value_counts().to_dict()

    # (b) re-estimation
    rules = {}
    # rule (i): May 2022 list both arms
    mi, si, cti, ki = sample_for(df, "list")
    rules["i_May_2022_list_both_arms"] = {
        "definition": "priority = on the May 2022 priority list (any 'Yes'), both arms, by NCES ID; waitlisted districts not on the list count as not prioritised (includes charter districts the list says may self-certify)",
        "N": arm_n(mi, si), "estimates": estimate(si)}
    # rule (ii): agency's own flag on each list
    rules["ii_agency_flag_each_list"] = {
        "exists": {"selected_arm": "no priority flag on the selectee list; price-per-bus indicator used (price_implied_priority)", "non_selected_arm": "waitlist 'Prioritized' flag (as baseline)"},
        "definition": "selected: price_implied_priority == 'prioritised'; non-selected: waitlist flag Yes. The 16 matched selectees whose price cannot separate the two cases ('either': 14 non-electric awards at USD 30,000 a bus, Hawaii DOE, Wilkes Co. GA) are shown two ways; "
                      "the choice of how to treat 'either' is not in the plan and is mine",
        "price_indicator_counts_matched_selectees": matched.price_implied_priority.value_counts().to_dict()}
    mii, sii, ctii, kii = sample_for(df, "flag_strict", exclude_either=True)
    rules["ii_agency_flag_each_list"]["ii_a_either_excluded"] = {"N": arm_n(mii, sii), "estimates": estimate(sii),
                                                                  "note": "'either' selectees dropped (priority undetermined); 'prioritised' price = priority; 'non_prioritised' (2: Colonial SD DE, Teton Co SD1 WY) not in the priority sample"}
    mii2, sii2, ctii2, kii2 = sample_for(df, "flag_either")
    rules["ii_agency_flag_each_list"]["ii_b_either_counted_prioritised"] = {"N": arm_n(mii2, sii2), "estimates": estimate(sii2)}
    item1["re_estimation"] = {"baseline": {"definition": "selected: May 2022 list via crosswalk; non-selected: waitlist flag", "N": n0, "estimates": est0}, **rules}
    R["item1_symmetric_priority_rule"] = item1

    # ------------------------------------------------------------------ item 2: balance on buses requested
    P0 = make_perms(s0.state.values, NDRAW, SEED)
    yv = s0["requested"].values.astype(float)
    m, k, g = fe_ols(yv, s0[["win"]], s0.state.values)
    b, bp, p = ri_diff(yv, s0.win.values, s0.state.values, P0)
    R["item2_balance_buses_requested"] = {
        "variable": "selected: 'Total Number of Buses Requested' on the 2022-10-26 selectee list (crosswalk column buses); non-selected: n_total (buses requested) on the October 2022 waitlist",
        "sample": "baseline estimation sample (informative states)", "N": n0["informative_states_(estimation_sample)"],
        "mean_selected": rnd(yv[s0.win.values == 1].mean(), 4), "mean_non_selected": rnd(yv[s0.win.values == 0].mean(), 4),
        "median_selected": float(np.median(yv[s0.win.values == 1])), "median_non_selected": float(np.median(yv[s0.win.values == 0])),
        "state_adjusted_difference": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
        "missing_values": int(np.isnan(yv).sum()),
        "also_on_all_in_sheet_sample_means": {"selected_368": rnd(m0.loc[m0.win == 1, "requested"].mean()), "non_selected_917": rnd(m0.loc[m0.win == 0, "requested"].mean())}}

    # ------------------------------------------------------------------ item 3: applications on neither list
    on_disk_sel, on_disk_wl = 391, int(len(w22))
    def neither(total, sel, wl):
        return total - sel - wl
    apps = {"source_prior_work_notes": "research_notes/School bus lottery prior work/notes.md item 1 (EPA, Clean School Bus Program Fourth Report to Congress FY2024): '2022 rebate: ~2,000 applications requesting ~$4bn; ... 389 selectees announced Oct 2022'; item 10 (GAO-25-106887): '>1,500 applicants waitlisted after the 2022 lottery'",
            "applications_total": {"value": 2000, "approximation": "'~2,000' (rounded; an error of +-50 either way is not excluded)"},
            "selectees_announced_public": {"value": 389, "approximation": "stated as 389 in the report; the selectee list on disk has 391 rows (2 more rows, e.g. one applicant with more than one row)"},
            "waitlist_public": {"value": ">1,500", "approximation": "lower bound only (GAO); the waitlist PDF on disk has 1,546 rows"},
            "selectee_rows_on_disk": on_disk_sel, "waitlist_rows_on_disk": on_disk_wl}
    K = neither(2000, on_disk_sel, on_disk_wl)
    apps["neither_list"] = {"main_2000_minus_391_minus_1546": K, "alt_2000_minus_389_minus_1546": neither(2000, 389, on_disk_wl),
                            "range_if_total_is_1950_to_2050_(rows_on_disk_391_and_1546)": [neither(1950, 391, on_disk_wl), neither(2050, 391, on_disk_wl)],
                            "note": "the count depends mostly on the approximate total of '~2,000'; the plan's 'about 60' is the same calculation"}
    apps["inconsistent_figure_in_notes"] = {"quote": "prior-work notes item 18 (Osia et al., IJERPH 2025): '1,918 applications to the 2022 rebate in AZ, ME, NC, WI'",
                                            "if_taken_as_the_national_total": neither(1918, on_disk_sel, on_disk_wl),
                                            "comment": "as written (four states) it does not fit next to ~2,000 nationally; the note records it without a reconciling comment; not used for the main count; taken as a national total it would make the on-neither count negative"}
    def bound(m_, k_):
        """raw (unadjusted) delivered-or-operating share and mean for selected, with k_ extra selected districts with no bus, and the raw difference."""
        sel = m_[m_.win == 1][DELIV]; non = m_[m_.win == 0][DELIV]
        n_pos = int((sel > 0).sum()); n_s = len(sel)
        out = {"n_selected": n_s, "n_non_selected": len(non), "selected_with_bus": n_pos,
               "share_selected_baseline": rnd(n_pos / n_s), "share_non_selected": rnd((non > 0).mean()),
               "raw_difference_share_baseline": rnd(n_pos / n_s - (non > 0).mean()),
               "mean_buses_selected_baseline": rnd(sel.mean()), "mean_buses_non_selected": rnd(non.mean()), "raw_difference_mean_buses_baseline": rnd(sel.mean() - non.mean())}
        for kk in k_:
            out[f"K={kk}"] = {"n_selected": n_s + kk, "share_selected": rnd(n_pos / (n_s + kk)), "raw_difference_share": rnd(n_pos / (n_s + kk) - (non > 0).mean()),
                              "mean_buses_selected": rnd(sel.sum() / (n_s + kk)), "raw_difference_mean_buses": rnd(sel.sum() / (n_s + kk) - non.mean())}
        return out
    ks = sorted({K, neither(2000, 389, on_disk_wl)})
    apps["bound_selected_priority_districts_with_no_bus_added_to_selected_arm"] = {
        "K_main": K, "assumption": "K extra selected prioritised districts, each with no bus delivered or operating, added to the selected arm; non-selected arm unchanged; raw (unadjusted) difference because the extra districts have no state",
        "baseline_sample_368_selected_917_non_selected": bound(m0, ks), "informative_states_365_selected_917_non_selected": bound(s0, ks)}
    R["item3_applications_on_neither_list"] = apps

    # ------------------------------------------------------------------ item 4: cost relabelled
    wsamp = matched[matched.prior_cw & matched.key.isin(inform_ids)].copy()
    assert len(wsamp) == 365 and int(wsamp.amount_usd.sum()) == 812720000
    D_SA, SE_SA = 4.8157, 0.5177
    assert est0[f"{DELIV}|mean_buses"]["difference"] == D_SA and est0[f"{DELIV}|mean_buses"]["se_state_clustered"] == SE_SA
    def per_bus(total):
        return {"point": rnd(total / (365 * D_SA), 0), "low_(difference_plus_1.96se)": rnd(total / (365 * (D_SA + 1.96 * SE_SA)), 0),
                "high_(difference_minus_1.96se)": rnd(total / (365 * (D_SA - 1.96 * SE_SA)), 0)}
    a = per_bus(wsamp.amount_usd.sum())
    assert a["point"] == 462369 and a["low_(difference_plus_1.96se)"] == 381901 and a["high_(difference_minus_1.96se)"] == 585800
    nobus = wsamp[wsamp.key.map(D["dtab"]["rebate2022_committed"]).fillna(0).astype(int) == 0]
    removed_usd = int(nobus.amount_usd.sum())
    b_ = per_bus(wsamp.amount_usd.sum() - removed_usd)
    OIG = {"quoted_from": "research_notes/School bus lottery prior work/notes.md item 9, EPA OIG 26-N-0021 Summary Report, 1 Apr 2026: '2022 rebate: $865m, 2,328 buses (2,211 electric); 261 of 368 districts (71%) had completed closeout as of Oct 2025'; "
                          "item 5, EPA OIG 25-P-0007: 'Audit of $836m; as of June 2024 only 22 of 360 (6.1%) recipients had completed closeout'",
           "26-N-0021": {"dollars": 865_000_000, "buses": 2328, "electric_buses": 2211, "districts": 368,
                         "dollars_per_bus_all_2328": rnd(865_000_000 / 2328, 0), "dollars_per_electric_bus_2211": rnd(865_000_000 / 2211, 0)},
           "25-P-0007": {"dollars": 836_000_000, "recipients": 360, "buses": None, "dollars_per_bus": None, "note": "the notes give no bus count for this report; dollars per bus not computed"},
           "not_used_in_the_estimates": True}
    R["item4_cost_relabelled"] = {
        "a_award_at_selection_per_additional_bus": {"label": "total award at selection (federal rebate awarded in October 2022, not money spent) for the 365 selected districts in the estimation sample, divided by 365 x 4.8157",
                                                    "numerator_usd": int(wsamp.amount_usd.sum()), "districts": 365, "denominator_additional_buses": rnd(365 * D_SA, 2), "difference_per_district": D_SA, "se": SE_SA, **a,
                                                    "reproduces_462369_[381901,585800]": True},
        "b_proxy_for_funds_not_spent": {"label": "numerator with the awards of selected districts that have no 2022-round bus at any stage (awarded, ordered, delivered or operating) in the adoption data removed; a proxy for funds not spent; denominator unchanged",
                                        "districts_removed": int(len(nobus)), "dollars_removed": removed_usd, "numerator_usd": int(wsamp.amount_usd.sum()) - removed_usd,
                                        "buses_awarded_by_removed_districts": int(nobus.buses.sum()), "removed_by_fuel_class": nobus.fuel_class.value_counts().to_dict(),
                                        "dollars_removed_by_fuel_class": {k: int(v) for k, v in nobus.groupby("fuel_class").amount_usd.sum().items()},
                                        "note": "the adoption data track electric buses only, so the 14 non-electric (CNG/propane) awards are always 'no 2022-round bus'; the plan's desk review quoted about 43 districts / USD 75 million on another basis, not recomputed here", **b_},
        "c_inspector_general_totals": OIG,
        "any_stage_dollar_figure": "dropped per the plan; not computed"}

    # ------------------------------------------------------------------ item 5: bootstrap of county shares and benefit
    main65, samp65, matched65 = r65.build_sample()
    # the copy of the sample in r65 must equal this script's baseline sample
    assert sorted(main65.id) == sorted(m0.id) and int((main65.win == 1).sum()) == 368
    main65 = r65.attach_county_class(main65)
    s_cls = main65[main65.has_class].copy(); s_cls["class_code"] = s_cls.class_code.astype(int)
    classes = r65.CLASSES
    miles = int(round(__import__("statistics").median(r["ratio"] for r in r65.ratios())))
    assert miles == 156214
    base_h, _ = r65.health_tables(miles)
    ben_total = {k: np.array(base_h[k]) + r65.CLIMATE_PER_BUS for k in r65.CASES}       # total benefit per bus by class, base variant

    def stats_from(win, deliv, cls_):
        add = np.zeros(len(classes)); undef = 0
        for j, c in enumerate(classes):
            sel = (cls_ == c) & (win == 1); non = (cls_ == c) & (win == 0)
            ns, nn = sel.sum(), non.sum()
            if ns == 0 or nn == 0:
                undef += 1; continue
            add[j] = (deliv[sel].mean() - deliv[non].mean()) * ns
        return add, undef

    def summarise(add):
        sh = add / add.sum()
        ov = {k: float((add * ben_total[k]).sum() / add.sum()) for k in r65.CASES}
        return sh, ov

    # point values from this script's own arithmetic, against the stored R65 json
    win = main65.win.values; dv = main65[DELIV].values.astype(float); cl = main65.class_code.values
    has = main65.has_class.values
    add0, undef0 = stats_from(win[has], dv[has], cl[has].astype(int))
    sh0, ov0 = summarise(add0)
    r65j = json.load(open(R65_JSON))
    stored_sh = [r65j["class_table"]["classes"][r65.class_name(c)]["share_of_additional_buses"] for c in classes]
    stored_add = [r65j["class_table"]["classes"][r65.class_name(c)]["additional_buses_raw"] for c in classes]
    stored_ov = {k: r65j["benefits"]["results"]["base"][k]["groups"]["Overall (weighted by additional buses)"]["total"]["benefit_usd_per_additional_bus"] for k in r65.CASES}
    assert undef0 == 0
    assert np.allclose(add0, stored_add, rtol=0, atol=1e-9) and np.allclose(sh0, stored_sh, rtol=0, atol=1e-12)
    assert all(abs(ov0[k] - stored_ov[k]) < 1e-6 for k in r65.CASES)
    pools = {"small_metro_micropolitan_non_core_(4+5+6)": [3, 4, 5], "micropolitan_non_core_(5+6)": [4, 5]}
    pt_pool = {n: float(sh0[ix].sum()) for n, ix in pools.items()}

    # bootstrap: resample districts with replacement within state x arm (all 1,285 prioritised in-sheet districts), then keep those with a county class
    rng = np.random.default_rng(BOOT_SEED)
    strata = main65.groupby([main65.state, main65.win]).indices
    groups = [np.asarray(v) for v in strata.values()]
    n = len(main65)
    adds = np.zeros((BOOT_DRAWS, len(classes))); shs = np.zeros_like(adds); ovs = {k: np.zeros(BOOT_DRAWS) for k in r65.CASES}
    pool_b = {nm: np.zeros(BOOT_DRAWS) for nm in pools}; undef_draws = 0
    for d in range(BOOT_DRAWS):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        w_, v_, c_, h_ = win[idx], dv[idx], cl[idx], has[idx]
        add, u = stats_from(w_[h_], v_[h_], c_[h_].astype(int))
        undef_draws += int(u > 0)
        sh, ov = summarise(add)
        adds[d] = add; shs[d] = sh
        for k in r65.CASES:
            ovs[k][d] = ov[k]
        for nm, ix in pools.items():
            pool_b[nm][d] = sh[ix].sum()
    def pct(x):
        return {"p2.5": rnd(np.percentile(x, 2.5), 4), "p97.5": rnd(np.percentile(x, 97.5), 4), "bootstrap_median": rnd(np.median(x), 4), "bootstrap_sd": rnd(np.std(x, ddof=1), 4)}
    classes_out = {}
    for j, c in enumerate(classes):
        classes_out[r65.class_name(c)] = {"additional_buses_raw": {**pct(adds[:, j]), "point": rnd(add0[j], 4), "stored_R65": rnd(stored_add[j], 4)},
                                           "share_of_additional_buses": {**pct(shs[:, j]), "point": rnd(sh0[j], 4), "stored_R65": rnd(stored_sh[j], 4)}}
    pool_out = {nm: {**pct(pool_b[nm]), "point": rnd(pt_pool[nm], 4)} for nm in pools}
    ben_out = {k: {"case": r65.CASE_LABEL[k], "point": rnd(ov0[k], 2), "stored_R65": rnd(stored_ov[k], 2), "p2.5": rnd(np.percentile(ovs[k], 2.5), 2),
                   "p97.5": rnd(np.percentile(ovs[k], 97.5), 2), "bootstrap_median": rnd(np.median(ovs[k]), 2), "bootstrap_sd": rnd(np.std(ovs[k], ddof=1), 2)} for k in r65.CASES}
    R["item5_bootstrap"] = {
        "design": "2,000 draws; districts resampled with replacement within state x arm among the 368 selected and 917 non-selected prioritised districts in the WRI district sheet (the R65 sample); "
                  "districts without a county class (3) drop out after resampling; per draw: additional buses by class = (mean delivered-or-operating, selected - non-selected) x n selected in the class (raw, as R65), shares = class / sum, "
                  "overall benefit per additional bus = sum(additional buses x total benefit per bus) / sum(additional buses), base variant (health + climate 40,400), published values and miles factor 156,214 exactly as r65_published_benefit.py",
        "point_values_reproduce_stored_R65": True, "draws": BOOT_DRAWS, "seed": BOOT_SEED,
        "draws_with_a_class_lacking_either_arm_(additional_buses_set_to_0_for_that_class)": undef_draws,
        "draws_with_nonpositive_total_additional_buses": int((adds.sum(axis=1) <= 0).sum()),
        "per_class": classes_out, "combined_shares": pool_out, "benefit_per_additional_bus_usd_by_vintage_case": ben_out,
        "stored_R65_combined_shares_from_json": {"small_metro_micropolitan_non_core": rnd(sum(stored_sh[3:]), 4), "micropolitan_non_core": rnd(sum(stored_sh[4:]), 4)}}

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Item 1 (ii): the selectee list carries no priority flag; the price-per-bus indicator is used and its 'either' category (16 matched selectees) is shown two ways (excluded; counted prioritised). That choice is not in the plan.",
        "Item 1: randomisation p uses the R54b setting (seed 45, 1,000 draws) on each sample's own permutation matrix.",
        "Item 3: 'neither' counts rest on '~2,000' applications (approximate) and on 391 rows on disk; the bound is raw (unadjusted) because the added districts have no state.",
        "Item 4(c): the notes give no bus count for OIG 25-P-0007, so dollars per bus is computed only from 26-N-0021.",
        "Item 5: three districts without a county class drop out after resampling, as in R65; a class with no selected or no non-selected district in a draw contributes 0 additional buses (count of such draws reported)."]
    json.dump(R, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT)


if __name__ == "__main__":
    main()
