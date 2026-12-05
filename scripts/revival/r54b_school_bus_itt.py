"""R54b: exact intention-to-treat re-run of the 2022 Clean School Bus rebate lottery comparison.
Executes the section "R54b" at the end of results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md as written.

Run:  python3 -I scripts/revival/r54b_school_bus_itt.py
Output: results/revival/r54b_school_bus_itt.json

Reuses the loaders, waitlist parse, covariates, outcome construction, fixed-effects/clustering/randomisation helpers of
scripts/revival/r54_school_bus_lottery.py (imported from the file; its main() is not run). The balance test is a copy of the
function nested in R54's main(). All joins on federal district ID only (never names); invalid IDs are dropped before merging.
Winners = crosswalk rows with match_quality == exact_normalised and prioritised_per_2022_list == True (agency's prioritised list).
Losers  = prioritised (waitlist flag) districts on the October 2022 waitlist, including those later pulled from it.
"""
import importlib.util, json, re
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r54", ROOT / "scripts" / "revival" / "r54_school_bus_lottery.py")
r54 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r54)
fe_ols, make_perms, ri_diff, demean, crv1_wald, rnd = r54.fe_ols, r54.make_perms, r54.ri_diff, r54.demean, r54.crv1_wald, r54.rnd

OUT = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
R54_JSON = ROOT / "results" / "revival" / "r54_school_bus_lottery.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
SEED, NDRAW = 45, 1000
R = {"plan": "results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md (section R54b)", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW}
NOTES = []   # everything not computed as specified / caveats

STAGES = r54.STAGES
SOURCES = r54.SOURCES
CATS = ["rebate2022", "later_csb", "other_federal", "strict_nonfederal", "unknown"]   # exclusive, bus level (first match wins)
Q_SELECTION = 2022 * 4 + 3   # 2022 Q4 (selectees announced 2022-10-26)


# --------------------------------------------------------------------------- bus-level categories (checker's stricter funding split)
def add_categories(b):
    """Exclusive bus-level category from the four funding-source fields (R54 labels/patterns reused unchanged):
    rebate2022 = any source is CSB Rebate Round 1; later_csb = any source in later CSB rounds (and not Round 1);
    other_federal = no CSB source, >=1 source matching R54's OTHER_FED_PAT; strict_nonfederal = no CSB source, no federal-pattern
    source, >=1 non-blank source; unknown = all four blank."""
    fs = [c for c in b.columns if c.startswith("3z. Funding source")]
    src = b[fs].astype(object).where(b[fs].notna(), None)
    csb = r54.SRC_R1 | r54.SRC_LATER
    anyfed = src.apply(lambda c: c.map(lambda v: v is not None and v not in csb and bool(r54.OTHER_FED_PAT.search(v)))).any(axis=1)
    nonblank = src.apply(lambda c: c.map(lambda v: v is not None)).any(axis=1)
    cat = np.where(b.f_rebate2022, "rebate2022",
          np.where(b.f_later_csb_federal, "later_csb",
          np.where(anyfed, "other_federal",
          np.where(nonblank, "strict_nonfederal", "unknown"))))
    b = b.copy(); b["cat"] = cat
    assert set(b.cat) <= set(CATS) and (b.cat == "unknown").sum() == (~nonblank & ~b.f_rebate2022 & ~b.f_later_csb_federal).sum()
    return b


def category_table(buses):
    bb = buses[buses.key.notna()]
    out = {}
    for stage, sts in STAGES.items():
        s = bb[bb.status.isin(sts)]
        for c in CATS:
            out[f"cat_{c}_{stage}"] = s[s.cat == c].groupby("key").size()
    return pd.DataFrame(out).fillna(0).astype(int)


# --------------------------------------------------------------------------- balance (copy of R54 main()'s nested function)
def balance(sd, P_unused=None):
    out = {}
    covs = ["log_enrol", "loc_suburb", "loc_town", "loc_rural", "pov_rate", "pre_oct22"]
    sc = sd.dropna(subset=covs).reset_index(drop=True)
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
    m, k, g = fe_ols(sc.win.values, sc[covs], st)
    Rm = np.zeros((len(covs), len(m.params))); Rm[:, 1:1 + len(covs)] = np.eye(len(covs))
    wt = m.wald_test(Rm, use_f=True, scalar=True)
    out["joint_test"] = {"model": "winner ~ log enrolment + suburb + town + rural (city omitted) + poverty rate + pre-Oct-2022 buses + state FE (linear probability)",
                         "F": rnd(float(wt.statistic)), "df_num": len(covs), "df_den": int(wt.df_denom), "p_cluster_wald": rnd(float(wt.pvalue)), "G_clusters": int(len(np.unique(g)))}
    Xd = np.column_stack([demean(sc[c].values, st) for c in covs]); yd = demean(sc.win.values, st)
    n_fe = len(keep) - 1
    chi2, bb, V = crv1_wald(Xd, yd, g, k_full=len(covs) + 1 + n_fe)
    out["joint_test"]["numpy_twin_chi2_over_q"] = rnd(chi2 / len(covs)); out["joint_test"]["numpy_matches_statsmodels"] = bool(abs(chi2 / len(covs) - float(wt.statistic)) < 1e-6)
    P = make_perms(st, NDRAW, SEED)
    Wp = sc.win.values.astype(float)[P]
    stat = np.array([crv1_wald(Xd, demean(Wp[d], st), g, k_full=len(covs) + 1 + n_fe)[0] for d in range(NDRAW)])
    out["joint_test"]["randomisation_p_wald_chi2_within_state_perm"] = rnd((1 + np.sum(stat >= chi2 - 1e-9)) / (NDRAW + 1))
    return out


def informative(sm_):
    ct = sm_.groupby("state").win.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return sm_[sm_.state.isin(keep)].copy().reset_index(drop=True), ct, keep


# --------------------------------------------------------------------------- main
def main():
    global R
    # ----- inputs: waitlist, WRI, covariates (R54 code)
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    w22 = wl[["state", "id", "prioritized", "n_total"]].copy(); w22["prior"] = (w22.prioritized == "Yes")

    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    buses = add_categories(buses)
    dk, _ = r54.id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()
    assert dsheet.key.dropna().is_unique
    sheet_ids = set(dsheet.key.dropna())
    dtab = r54.district_table(buses).join(category_table(buses), how="outer").fillna(0).astype(int)
    latest = int(buses.max_q.max()); latest_q = f"{latest // 4} Q{latest % 4 + 1}"
    # strict-category check: bus-level categories partition all buses
    R["wri"] = {"version": "WRI v10 (June 2026)", "latest_stage_quarter_recorded": latest_q, "bus_rows": int(len(buses)),
                "bus_category_counts_all": buses.cat.value_counts().to_dict()}

    prio_xlsx = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    prio_xlsx["key"] = r54.id_series(prio_xlsx["District ID"], strict=False)[0]
    ycols = [c for c in prio_xlsx.columns if c.startswith(("Is the district", "Does the district"))]
    prio_xlsx["prior"] = prio_xlsx[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = prio_xlsx[prio_xlsx.key.notna()].drop_duplicates("key").set_index("key").prior

    cov, covmeta = r54.load_covariates()

    # ----- crosswalk (agency's 391 October-2022 selectees)
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    excluded = cw[cw.match_quality != "exact_normalised"].copy()
    assert len(excluded) == 6 and excluded.match_quality.value_counts().to_dict() == {"ambiguous": 5, "unmatched": 1}
    # crosswalk priority flag vs the agency's May-2022 list (recomputed from the xlsx)
    cw_prior = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool)
    matched["prior_cw"] = cw_prior.values
    matched["prior_list_recomputed"] = matched.key.map(pmap).fillna(False).astype(bool)
    prior_mismatch = int((matched.prior_cw != matched.prior_list_recomputed).sum())
    assert not matched.key.isin(set(w22.id)).any(), "selectee on the waitlist"
    R["crosswalk"] = {"rows": 391, "exact_normalised": 385, "ambiguous": 5, "unmatched_no_id": 1,
                      "matched_prioritised_per_2022_list": int(matched.prior_cw.sum()), "matched_not_on_prioritised_list": int((~matched.prior_cw).sum()),
                      "priority_flag_mismatch_vs_recomputed_xlsx_list": prior_mismatch,
                      "matched_selectees_found_on_2022_waitlist": 0,
                      "fuel_class_matched": matched.fuel_class.value_counts().to_dict(),
                      "fuel_class_matched_prioritised": matched[matched.prior_cw].fuel_class.value_counts().to_dict()}

    # ----- covariate/id frame
    pulled_all = sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key) & set(w22.id))
    R["pulled_from_waitlist"] = {"waitlisted_ids_with_2022_round_buses_in_WRI": len(pulled_all), "of_which_prioritised": int(w22[w22.id.isin(pulled_all)].prior.sum()),
                                 "of_which_in_WRI_district_sheet_and_prioritised": int(w22[w22.id.isin(pulled_all) & w22.prior & w22.id.isin(sheet_ids)].shape[0]),
                                 "expected_per_task": 7, "note": "identified as waitlisted IDs holding Round 1 (2022 rebate) buses in WRI; kept as losers (lottery-time status)"}
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    b1 = allf.wri_state.notna() & allf.cw_state.notna()
    R["state_check"] = {"crosswalk_state_vs_WRI_state_mismatches": int((allf.wri_state[b1] != allf.cw_state[b1]).sum()), "compared": int(b1.sum()),
                        "winner_ids_not_in_WRI_district_sheet": int((~matched.key.isin(sheet_ids)).sum()),
                        "prioritised_winner_ids_not_in_WRI_district_sheet": int((~matched[matched.prior_cw].key.isin(sheet_ids)).sum())}
    allf = allf.set_index("id")

    def build(winner_prior, label):
        """winner_prior: dict id -> prioritised bool (winners). Losers = all 1,546 waitlisted districts (prioritised flag from the waitlist)."""
        gm = {i: "loser" for i in w22.id}
        prio_of = dict(zip(w22.id, w22.prior))
        for i, p in winner_prior.items():
            assert i not in gm, f"winner {i} also on waitlist"
            gm[i] = "winner"; prio_of[i] = bool(p)
        df = pd.DataFrame({"id": list(gm), "group": list(gm.values())})
        df["prior"] = [prio_of[i] for i in df.id]
        df["pulled"] = df.id.isin(pulled_all)
        df = df.join(allf[["state", "in_sheet", "enrol", "locale", "pov_rate"]], on="id")
        df["win"] = (df.group == "winner").astype(int)
        df["log_enrol"] = np.log(df.enrol.where(df.enrol > 0))
        df["loc_broad"] = (df.locale // 10).astype("Int64")
        for k, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
            df[f"loc_{nm}"] = np.where(df.locale.notna(), (df.loc_broad == k).astype(float), np.nan)
        df["pre_oct22"] = df.id.map(dtab["pre_oct2022_committed"]).fillna(0).where(df.in_sheet)
        for c in dtab.columns:
            df[c] = df.id.map(dtab[c]).fillna(0).where(df.in_sheet)
        main_ = df[df.prior & df.in_sheet & df.state.notna()].copy()
        samp, ct, keep = informative(main_)
        return df, main_, samp, ct, keep

    OUTS = [f"{s}_{stage}" for stage in STAGES for s in ["all"] + SOURCES + ["not2022"] + [f"cat_{c}" for c in CATS]]

    def level_table(sd, outs=OUTS):
        return {o: {"share_with_ge1": rnd((sd[o] > 0).mean()), "mean_buses": rnd(sd[o].mean()), "N": int(sd[o].notna().sum())} for o in outs}

    def diff_table(sd, P, outs=OUTS):
        t = {}
        for o in outs:
            for kind, yv in [("mean_buses", sd[o].values.astype(float)), ("share_with_ge1", (sd[o].values > 0).astype(float))]:
                m, k, g = fe_ols(yv, sd[["win"]], sd.state.values)
                b, bp, p = ri_diff(yv, sd.win.values, sd.state.values, P)
                t[f"{o}|{kind}"] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
                                    "fwl_equals_ols": bool(abs(b - m.params[1]) < 1e-8), "perm_mean": rnd(bp.mean()), "perm_sd": rnd(bp.std())}
        return t

    HEAD = "all_delivered_or_operating"

    # =================== PRIMARY: new (exact) winner definition
    wp_new = dict(zip(matched.key, matched.prior_cw))
    df, main_, samp, ct, keep = build(wp_new, "R54b")
    win_all = main_[main_.win == 1]; lose_all = main_[main_.win == 0]
    prior_w = matched[matched.prior_cw]
    win_nobus = int((win_all[HEAD] == 0).sum())
    no2022_wri = prior_w.set_index("key").no_2022round_bus_in_wri
    R["sample"] = {
        "winners_matched_prioritised_total": int(len(prior_w)), "winners_in_WRI_district_sheet_(main_sample)": int(len(win_all)),
        "winners_with_no_2022_round_bus_in_WRI_(any_stage)": int((win_all["rebate2022_committed"] == 0).sum()),
        "winners_with_no_2022_round_bus_delivered_or_operating": int((win_all["rebate2022_delivered_or_operating"] == 0).sum()),
        "winners_with_no_bus_of_any_source_delivered_or_operating": win_nobus,
        "crosswalk_no_2022round_bus_in_wri_flag_among_main_sample_winners": int(win_all.id.map(no2022_wri).sum()),
        "losers_prioritised_total_on_waitlist": int(w22.prior.sum()), "losers_in_WRI_district_sheet_(main_sample)": int(len(lose_all)),
        "losers_in_main_sample_pulled_from_waitlist": int(lose_all.pulled.sum()),
        "states_total": int(len(ct)), "states_with_both": int(len(keep)), "N_informative_states": int(len(samp)),
        "winners_informative_states": int(samp.win.sum()), "losers_informative_states": int((1 - samp.win).sum()),
        "states_dropped_no_within_variation": {s: [int(ct.loc[s, "sum"]), int(ct.loc[s, "count"])] for s in ct.index.difference(keep)},
        "matched_selectees_not_on_prioritised_list_(levels_only)": int((~matched.prior_cw).sum()),
        "excluded_selectees": {"ambiguous": 5, "no_id": 1, "buses": int(excluded.buses.sum()), "award_usd": int(excluded.amount_usd.sum()),
                               "rows": excluded[["row_id", "state", "applicant_org", "district_name_pdf", "buses", "amount_usd", "price_implied_priority", "fuel_class", "match_quality", "candidate_ids"]].to_dict("records")}}
    # do any ambiguous candidate IDs sit on the waitlist (a loser who might be a winner)?
    cand = [c for s in excluded.candidate_ids.dropna() for c in s.split(";")]
    R["sample"]["excluded_selectees"]["candidate_ids_on_2022_waitlist"] = sorted(set(cand) & set(w22.id))

    # ----- balance FIRST
    bal = balance(samp)
    R["balance_verdict"] = "BALANCE REJECTED" if bal["joint_test"]["p_cluster_wald"] < 0.05 else "BALANCE NOT REJECTED"
    R["balance_decision_rule"] = "state-clustered Wald F test (joint, six covariates, state FE) at 5%, as in R54; within-state randomisation p of the same statistic reported alongside"
    R["balance"] = bal
    label = "descriptive" if R["balance_verdict"] == "BALANCE REJECTED" else "estimate"
    # reorder so the verdict is first in the JSON
    R = {k: R[k] for k in ["plan", "run_date", "seed", "draws", "balance_verdict", "balance_decision_rule", "balance"] + [k for k in R if k not in ("balance_verdict", "balance_decision_rule", "balance", "plan", "run_date", "seed", "draws")]}

    # ----- outcomes
    P_main = make_perms(samp.state.values, NDRAW, SEED)
    dt = diff_table(samp, P_main)
    R["outcomes"] = {"label": label, "data_as_of": f"WRI v10; latest stage quarter recorded {latest_q}", "headline": "all sources, delivered or operating",
                     "levels_all_in_sheet_prioritised": {"winners": {"N": int(len(win_all)), "table": level_table(win_all)}, "losers": {"N": int(len(lose_all)), "table": level_table(lose_all)}},
                     "levels_informative_states": {"winners": {"N": int(samp.win.sum()), "table": level_table(samp[samp.win == 1])}, "losers": {"N": int((1 - samp.win).sum()), "table": level_table(samp[samp.win == 0])}},
                     "differences_state_FE_informative_states": dt}
    nonp = df[(~df.prior) & df.in_sheet]
    R["outcomes"]["non_prioritised_levels_only"] = {"waitlisted_not_prioritised": {"N": int((nonp.win == 0).sum()), "table": level_table(nonp[nonp.win == 0], [HEAD])},
                                                    "selectees_matched_not_on_prioritised_list": {"N": int((nonp.win == 1).sum()), "table": level_table(nonp[nonp.win == 1], [HEAD])}}

    # ----- loser funding-source split (checker's stricter definition)
    split = {"definition": "bus-level exclusive categories, first match wins: rebate2022 (any source = CSB Rebate Round 1; i.e. losers pulled from the waitlist) > later_csb (CSB Rebate Round 3 or Grant Round 2) > other_federal (non-CSB source matching R54 pattern: Clean Heavy-Duty, DERA/Diesel Emissions Reduction, American Rescue/ARP, CMAQ) > strict_nonfederal (>=1 non-blank source, none CSB or matching a federal pattern) > unknown (all four funding fields blank). District shares are non-exclusive (a district can hold buses in several categories); mean buses per loser sum across categories to the total.",
             "N_losers": int(len(lose_all))}
    for stage in STAGES:
        split[stage] = {"all": {"share_with_ge1": rnd((lose_all[f"all_{stage}"] > 0).mean()), "mean_buses": rnd(lose_all[f"all_{stage}"].mean()), "districts": int((lose_all[f"all_{stage}"] > 0).sum())}}
        for c in CATS:
            col = f"cat_{c}_{stage}"
            split[stage][c] = {"share_with_ge1": rnd((lose_all[col] > 0).mean()), "districts_with_ge1": int((lose_all[col] > 0).sum()), "mean_buses": rnd(lose_all[col].mean()), "buses": int(lose_all[col].sum())}
        split[stage]["check_categories_sum_to_all_buses"] = bool(sum(lose_all[f"cat_{c}_{stage}"].sum() for c in CATS) == lose_all[f"all_{stage}"].sum())
    # federal-looking sources the R54 pattern does not capture (reported, not corrected)
    fs = [c for c in bsheet.columns if c.startswith("3z. Funding source")]
    lb = buses[buses.key.isin(set(lose_all.id)) & (buses.cat == "strict_nonfederal")]
    unc = {}
    for c in fs:
        for v in lb[c].dropna():
            if re.search(r"ESSER|Airshed|State Energy Program|^Grant$|MOVER", v):
                unc[v] = unc.get(v, 0) + 1
    split["strict_nonfederal_loser_buses_with_federal_looking_source_not_in_pattern_(committed_stage; count of source mentions)"] = unc
    R["loser_funding_split"] = split

    # ----- item 4: non-electric and mixed awards (levels only)
    lev4 = {}
    for fc in ["non_electric", "mixed_or_undetermined", "electric_only"]:
        for nm, sub in [("prioritised_in_sheet", matched[matched.prior_cw & matched.key.isin(sheet_ids) & (matched.fuel_class == fc)]),
                        ("all_matched", matched[matched.key.isin(sheet_ids) & (matched.fuel_class == fc)])]:
            g = df[df.id.isin(sub.key)]
            lev4[f"{fc}|{nm}"] = {"N": int(len(g)), "award_buses": int(sub.buses.sum()), "award_usd": int(sub.amount_usd.sum()),
                                  "share_with_ge1_delivered_or_operating_any_source": rnd((g[HEAD] > 0).mean()), "mean_buses_delivered_or_operating_any_source": rnd(g[HEAD].mean()),
                                  "share_with_ge1_2022round_delivered_or_operating": rnd((g["rebate2022_delivered_or_operating"] > 0).mean()),
                                  "mean_2022round_buses_delivered_or_operating": rnd(g["rebate2022_delivered_or_operating"].mean()),
                                  "share_with_no_2022round_bus_delivered_or_operating": rnd((g["rebate2022_delivered_or_operating"] == 0).mean())}
    lev4["note"] = "WRI tracks electric buses only: for non-electric awards (CNG/propane) zero 2022-round electric buses are expected. Levels only; not in the estimate."
    R["non_electric_and_mixed_levels"] = lev4

    # ----- item 5: conversion table
    ew = win_all[win_all.id.isin(matched[matched.fuel_class != "non_electric"].key)].copy()
    ew["none"] = (ew["rebate2022_delivered_or_operating"] == 0)
    chk = ew.id.map(matched.set_index("key").wri_2022round_buses_delivered_or_operating)
    conv = {"sample": "prioritised winners in the WRI district sheet whose award is electric_only or mixed_or_undetermined (fuel_class != non_electric)",
            "definition_none": "no bus funded by the 2022 round (CSB Rebate Round 1) with status Delivered or Operating in WRI v10",
            "N": int(len(ew)), "N_none": int(ew.none.sum()), "share_none": rnd(ew.none.mean()),
            "crosswalk_flag_agrees_with_recomputed": bool((chk.values == ew["rebate2022_delivered_or_operating"].values).all()), "terciles": {}}
    def tercile_rows(col, labels):
        ok = ew[col].notna()
        rk = ew.loc[ok, col].rank(method="first")
        t = pd.qcut(rk, 3, labels=labels)
        cut = [rnd(ew.loc[ok, col].quantile(q)) for q in (0, 1 / 3, 2 / 3, 1)]
        rows = {}
        for lab in labels:
            g = ew.loc[ok][t == lab]
            rows[lab] = {"N": int(len(g)), "N_none": int(g.none.sum()), "share_none": rnd(g.none.mean()), "range": [rnd(g[col].min()), rnd(g[col].max())]}
        if (~ok).any():
            g = ew[~ok]; rows["missing"] = {"N": int(len(g)), "N_none": int(g.none.sum()), "share_none": rnd(g.none.mean())}
        return {"cut_points_min_t1_t2_max": cut, "rows": rows}
    conv["terciles"]["enrolment"] = tercile_rows("enrol", ["low", "middle", "high"])
    conv["terciles"]["child_poverty_rate_SAIPE2020"] = tercile_rows("pov_rate", ["low", "middle", "high"])
    loc_map = {1: "city", 2: "suburb", 3: "town", 4: "rural"}
    lrows = {}
    for k, nm in loc_map.items():
        g = ew[ew.loc_broad == k]; lrows[nm] = {"N": int(len(g)), "N_none": int(g.none.sum()), "share_none": rnd(g.none.mean()) if len(g) else None}
    if ew.loc_broad.isna().any():
        g = ew[ew.loc_broad.isna()]; lrows["missing"] = {"N": int(len(g)), "N_none": int(g.none.sum()), "share_none": rnd(g.none.mean())}
    conv["locale"] = lrows
    # months from selection (2022 Q4) to first delivery quarter, district level, 2022-round buses with a recorded '3r. Quarter delivered'
    b1 = buses[buses.f_rebate2022 & buses.key.isin(set(ew.id))].copy()
    b1["dq"] = b1["3r. Quarter delivered"].map(r54.qidx)
    fd = b1.groupby("key").dq.min().dropna()
    months = 3 * (fd - Q_SELECTION)
    delivered_or_op = ew.loc[ew.none == False, "id"]
    conv["months_to_first_delivery"] = {
        "definition": "per district: earliest recorded '3r. Quarter delivered' among its 2022-round buses; months = 3 x (quarters elapsed since 2022 Q4, the quarter of the 2022-10-26 selection); quarter resolution only (first-quarter deliveries = 0 months)",
        "districts_with_recorded_delivery_quarter": int(len(fd)), "districts_delivered_or_operating": int(len(delivered_or_op)),
        "districts_delivered_or_operating_without_recorded_delivery_quarter": int((~delivered_or_op.isin(fd.index)).sum()),
        "median_months": rnd(months.median()), "q25_months": rnd(months.quantile(.25)), "q75_months": rnd(months.quantile(.75)), "min_months": rnd(months.min()), "max_months": rnd(months.max()),
        "distribution_of_first_delivery_quarter": {f"{int(q) // 4} Q{int(q) % 4 + 1}": int(n) for q, n in fd.value_counts().sort_index().items()}}
    R["conversion_table"] = conv

    # ----- exclusion bound (item 1)
    def with_excluded(fill):
        ex = excluded.copy()
        add = pd.DataFrame({"id": [f"EX{r}" for r in ex.row_id], "state": ex.state.values, "win": 1, "prior": True, "in_sheet": True})
        for o in [HEAD]:
            add[o] = fill
        base = main_[["id", "state", "win", HEAD]].copy()
        comb = pd.concat([base, add[["id", "state", "win", HEAD]]], ignore_index=True)
        s2, _, keep2 = informative(comb)
        res = {}
        P2 = make_perms(s2.state.values, NDRAW, SEED)
        yb = s2[HEAD].values.astype(float)
        m, k, g = fe_ols(yb, s2[["win"]], s2.state.values)
        b, bp, p = ri_diff(yb, s2.win.values, s2.state.values, P2)
        res["mean_buses"] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "randomisation_p": rnd(p, 4)}
        res["N"] = int(len(s2)); res["winners"] = int(s2.win.sum()); res["excluded_rows_retained_(state_has_losers)"] = int(s2.id.astype(str).str.startswith("EX").sum())
        return res, s2
    mean_w = float(samp.loc[samp.win == 1, HEAD].mean()); share_w = float((samp.loc[samp.win == 1, HEAD] > 0).mean())
    zero_res, s_zero = with_excluded(0.0)
    mean_res, s_mean = with_excluded(mean_w)
    # shares
    def share_scn(s2, fill_share):
        y = (s2[HEAD].values > 0).astype(float)
        ex = s2.id.astype(str).str.startswith("EX").values
        y = np.where(ex, fill_share, y)
        m, k, g = fe_ols(y, s2[["win"]], s2.state.values)
        return {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1])}
    zero_res["share_with_ge1"] = share_scn(s_zero, 0.0); mean_res["share_with_ge1"] = share_scn(s_mean, share_w)
    R["exclusion_bound"] = {"assumption": "the 6 excluded selectees (5 ambiguous, 1 no ID) are added as prioritised winners in their crosswalk state; states with no waitlisted losers drop out under the same informative-state rule; no covariates needed (outcome difference only)",
                            "baseline_headline_difference": {"mean_buses": dt[f"{HEAD}|mean_buses"]["winner_minus_loser"], "share_with_ge1": dt[f"{HEAD}|share_with_ge1"]["winner_minus_loser"]},
                            "excluded_all_zero_buses": zero_res, "excluded_each_at_matched_winner_mean": {"mean_used_buses": rnd(mean_w), "share_used": rnd(share_w), **mean_res},
                            "excluded_states": excluded.state.tolist()}

    # ----- item 6: cost arithmetic
    wsamp = prior_w[prior_w.key.isin(samp[samp.win == 1].id)]
    wmain = prior_w[prior_w.key.isin(win_all.id)]
    d0 = dt[f"{HEAD}|mean_buses"]
    def per_bus(total, nw, diff):
        return rnd(total / (diff * nw), 0) if diff and diff > 0 else None
    cost = {"basis": "dollars per additional bus in service = (total 2022-round award money of the sample's winners) / (winner-minus-loser difference in buses delivered or operating, all sources, per district x number of winners)",
            "award_usd_source": "selectee_id_crosswalk.csv column amount_usd (agency selectee list of 2022-10-26, award at selection)",
            "winners_in_estimation_sample": {"N": int(len(wsamp)), "total_award_usd": int(wsamp.amount_usd.sum()), "award_buses": int(wsamp.buses.sum()), "mean_award_usd_per_winner": rnd(wsamp.amount_usd.mean(), 0),
                                             "difference_buses_per_district": d0["winner_minus_loser"], "se": d0["se_state_clustered"],
                                             "dollars_per_additional_bus": per_bus(wsamp.amount_usd.sum(), len(wsamp), d0["winner_minus_loser"]),
                                             "at_difference_minus_1.96se": per_bus(wsamp.amount_usd.sum(), len(wsamp), d0["winner_minus_loser"] - 1.96 * d0["se_state_clustered"]),
                                             "at_difference_plus_1.96se": per_bus(wsamp.amount_usd.sum(), len(wsamp), d0["winner_minus_loser"] + 1.96 * d0["se_state_clustered"])},
            "winners_all_in_sheet_prioritised": {"N": int(len(wmain)), "total_award_usd": int(wmain.amount_usd.sum()), "dollars_per_additional_bus_using_same_difference": per_bus(wmain.amount_usd.sum(), len(wmain), d0["winner_minus_loser"])},
            "award_usd_per_awarded_bus_all_matched_prioritised": rnd(prior_w.amount_usd.sum() / prior_w.buses.sum(), 0),
            "assumptions": [
                "Money is the award at selection (October 2022), not money paid out: withdrawn or reduced awards are counted in full, which overstates cost per bus delivered.",
                "All selectee money is included, including the 14 non-electric awards (no electric bus expected) and the mixed awards, because the primary estimate keeps every selectee.",
                "Numerator excludes the 6 excluded selectees (5 ambiguous, 1 no ID) and the 16 matched selectees not on the prioritised list, and winners in states without losers; same sample as the difference.",
                "Denominator is the ITT difference in electric buses delivered or operating from all funding sources (headline), per district, assuming the lottery-based difference is caused by the award; it nets out any displacement of other-source buses.",
                "Buses delivered or operating are those recorded in WRI v10 (news/announcement-based, may omit buses); 'operating' status is imputed from delivery for this programme.",
                "Award money is federal outlay only; district co-funding, charging infrastructure and later costs are not in the numerator or the denominator.",
                "No discounting; bus in service means delivered or operating by the dataset's latest date, not a fixed horizon per district."]}
    R["cost_arithmetic"] = cost

    # =================== VERIFICATION
    V = {}
    # (a) reproduce R54 with the old winner definition
    r1_ids = set(buses[buses.f_rebate2022 & buses.key.notna()].key)
    winners_A = sorted(r1_ids - set(w22.id))
    wp_old = {i: bool(pmap.get(i, False)) for i in winners_A}
    df_o, main_o, samp_o, ct_o, keep_o = build(wp_old, "R54-old")
    old = json.load(open(R54_JSON))
    bal_o = balance(samp_o)
    P_o = make_perms(samp_o.state.values, NDRAW, SEED)
    r54_outs = [f"{s}_{stage}" for stage in STAGES for s in ["all"] + SOURCES + ["not2022"]]
    dt_o = diff_table(samp_o, P_o, r54_outs)
    old_d = old["step6_outcomes"]["differences_state_FE_informative_states"]
    mism, maxdev, ncmp = [], 0.0, 0
    for k, v in old_d.items():
        for f in ["winner_minus_loser", "se_state_clustered", "p_cluster", "randomisation_p"]:
            a, c = v[f], dt_o[k][f]; ncmp += 1
            if a is None or c is None:
                if a != c: mism.append((k, f, a, c))
                continue
            maxdev = max(maxdev, abs(a - c))
            if abs(a - c) > 1e-9: mism.append((k, f, a, c))
    lv_old = old["step6_outcomes"]["levels_all_matched_prioritised"]
    lv_new = {"winners": level_table(main_o[main_o.win == 1], r54_outs), "prioritised_losers": level_table(main_o[main_o.win == 0], r54_outs)}
    lmism = [(g, k) for g in ("winners", "prioritised_losers") for k in r54_outs if lv_old[g]["table"][k] != lv_new[g][k]]
    jt_o, jt_old = bal_o["joint_test"], old["step5_balance"]["joint_test"]
    V["reproduce_R54_with_old_winner_definition"] = {
        "old_definition": "winners = districts with Round 1 buses in WRI and not on the Oct-2022 waitlist; prioritised per agency May-2022 list; losers = waitlisted (pulled-from-waitlist counted as losers)",
        "N_winners_prioritised_in_sheet": [int((main_o.win == 1).sum()), old["sample"]["winners_A_prioritised_in_sheet"]], "N_losers": [int((main_o.win == 0).sum()), old["sample"]["losers_prioritised_in_sheet"]],
        "informative_N": [int(len(samp_o)), old["sample"]["N_in_informative_states"]],
        "balance_F": [jt_o["F"], jt_old["F"]], "balance_p_cluster": [jt_o["p_cluster_wald"], jt_old["p_cluster_wald"]], "balance_p_randomisation": [jt_o["randomisation_p_wald_chi2_within_state_perm"], jt_old["randomisation_p_wald_chi2_within_state_perm"]],
        "difference_table_entries_compared": ncmp, "difference_table_mismatches": mism, "max_abs_deviation": maxdev,
        "levels_compared_all_matched_prioritised": 2 * len(r54_outs), "level_mismatches": lmism,
        "headline_all_delivered_or_operating_mean_buses": [dt_o[f"{HEAD}|mean_buses"]["winner_minus_loser"], old_d[f"{HEAD}|mean_buses"]["winner_minus_loser"]],
        "format": "[this script, R54 json]"}
    assert not mism and not lmism and jt_o["F"] == jt_old["F"] and jt_o["p_cluster_wald"] == jt_old["p_cluster_wald"] and jt_o["randomisation_p_wald_chi2_within_state_perm"] == jt_old["randomisation_p_wald_chi2_within_state_perm"]
    # (b) permuted status gives about zero (headline, new definition)
    yv = samp[HEAD].values.astype(float)
    b, bp, p = ri_diff(yv, samp.win.values, samp.state.values, P_main)
    keep_ok = all((pd.Series(samp.win.values[P_main[d]]).groupby(samp.state.values).sum() == samp.groupby("state").win.sum()).all() for d in range(20))
    V["permuted_status_boundary_check"] = {"observed_diff": rnd(b), "mean_of_1000_permuted_diffs": rnd(bp.mean()), "sd_of_permuted_diffs": rnd(bp.std()), "first_draw_diff": rnd(bp[0]),
                                           "max_abs_permuted_diff": rnd(np.abs(bp).max()), "mean_within_0.1_sd": bool(abs(bp.mean()) < 0.1 * bp.std()), "winner_count_per_state_preserved_first_20_draws": bool(keep_ok)}
    # (c) hand re-derivation in three states
    three = samp.groupby("state").size().sort_values(ascending=False).index[:3].tolist()
    s3 = samp[samp.state.isin(three)]
    rows, num, den = [], 0.0, 0.0
    for stt in three:
        g = s3[s3.state == stt]
        nw, nl = int(g.win.sum()), int((1 - g.win).sum())
        yw, yl = g.loc[g.win == 1, HEAD].mean(), g.loc[g.win == 0, HEAD].mean()
        wgt = nw * nl / (nw + nl); num += wgt * (yw - yl); den += wgt
        rows.append({"state": stt, "n_winners": nw, "n_losers": nl, "mean_winners": rnd(yw), "mean_losers": rnd(yl), "diff": rnd(yw - yl), "weight_nw_nl_over_n": rnd(wgt)})
    hand = num / den
    m3, _, _ = fe_ols(s3[HEAD].values.astype(float), s3[["win"]], s3.state.values)
    V["hand_rederivation_three_states"] = {"outcome": HEAD + " (mean buses)", "states": rows, "hand_weighted_average_of_within_state_diffs": rnd(hand, 6),
                                          "fe_regression_on_same_districts": rnd(m3.params[1], 6), "match": bool(abs(hand - m3.params[1]) < 1e-9)}
    assert abs(hand - m3.params[1]) < 1e-9
    # (d) bus-level category partition and 2022-round totals
    b1r = buses[buses.f_rebate2022]
    V["totals_2022_rebate_buses"] = {"buses": int(len(b1r)), "expected": 2241, "operating": int((b1r.status == "Operating").sum()), "operating_expected": 1804}
    assert len(b1r) == 2241 and int((b1r.status == "Operating").sum()) == 1804
    R["verification"] = V

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Winners' priority flag is the agency's May-2022 prioritised list (crosswalk column prioritised_per_2022_list); 16 matched selectees not on that list are excluded from the main sample (levels only).",
        "Prioritised status of the 6 excluded selectees is unknown (no ID or ambiguous); the bound assumes all 6 are prioritised applicants in their state.",
        "'Electric awards' for the conversion table = fuel_class electric_only or mixed_or_undetermined (all but the 14 non-electric awards).",
        "Months to first delivery have quarter resolution (WRI records quarters only).",
        "Other-federal pattern is R54's (Clean Heavy-Duty, DERA, ARP, CMAQ); federal-looking sources outside it (e.g. ESSER, Airshed Grant, State Energy Program) fall in strict_nonfederal and are listed under loser_funding_split.",
        "Poverty: SAIPE 2020; locale: NCES EDGE 2021-22 (as in R54)."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
