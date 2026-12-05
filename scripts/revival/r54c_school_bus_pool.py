"""R54c: conditioning the 2022 Clean School Bus lottery comparison on the funding pool.
Executes the section "R54c" at the end of results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md as written.

Run:  python3 -I scripts/revival/r54c_school_bus_pool.py
Output: results/revival/r54c_school_bus_pool.json

Imports r54b_school_bus_itt.py (and through it r54_school_bus_lottery.py) for the loaders, waitlist parse, covariates,
outcome construction, helpers, constants and the R54b balance function. r54b's sample builder is nested inside its main(), so
the few lines that build the sample frame (R54b "build" for the exact winner definition) are copied here unchanged.
Pool rule (plan): "zero-emission" if every bus requested (waitlist) or awarded (selectee file) is electric; "clean" if any
non-electric bus; otherwise undetermined and excluded.
  Losers : waitlist columns n_cng, n_propane, n_electric (checked to sum to n_total).
  Winners: crosswalk fuel_class (derived from award price per bus): electric_only -> zero-emission; non_electric -> clean;
           mixed_or_undetermined -> clean if the maximum electric count compatible with the price (electric_buses_max) is below the
           number of buses awarded (some bus must be non-electric); otherwise (all-electric not excluded by the price) undetermined.
Estimation with pool: fixed effects = state x pool cells with both winners and losers; standard errors clustered by state;
permutation of winner status within state x pool cell (seed 45, 1,000 draws).
"""
import importlib.util, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r54b", ROOT / "scripts" / "revival" / "r54b_school_bus_itt.py")
r54b = importlib.util.module_from_spec(spec); spec.loader.exec_module(r54b)
r54 = r54b.r54
sm = r54.sm
make_perms, ri_diff, demean, crv1_wald, rnd = r54.make_perms, r54.ri_diff, r54.demean, r54.crv1_wald, r54.rnd
OUT = ROOT / "results" / "revival" / "r54c_school_bus_pool.json"
R54B_JSON = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
EPA, CROSSWALK, STAGES, SEED, NDRAW = r54b.EPA, r54b.CROSSWALK, r54b.STAGES, r54b.SEED, r54b.NDRAW
HEAD = "all_delivered_or_operating"
NOT22 = "not2022_delivered_or_operating"
OUTS = [HEAD, NOT22]
COVS = ["log_enrol", "loc_suburb", "loc_town", "loc_rural", "pov_rate", "pre_oct22"]
R = {"plan": "results/revival/R54_SCHOOL_BUS_LOTTERY_PLAN.md (section R54c)", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW}
NOTES = []


# --------------------------------------------------------------------------- estimation with separate FE and cluster labels
def fe_ols2(y, x, fe, cl):
    """OLS of y on x with fixed effects for labels `fe`, CRV1 SE clustered on labels `cl`. With fe == cl this is r54.fe_ols."""
    fe = pd.Series(np.asarray(fe)).reset_index(drop=True)
    D = pd.get_dummies(fe, drop_first=True, dtype=float)
    X = pd.concat([x.reset_index(drop=True).astype(float), D], axis=1)
    X.insert(0, "const", 1.0)
    g = pd.factorize(pd.Series(np.asarray(cl)))[0]
    m = sm.OLS(np.asarray(y, float), X.values).fit(cov_type="cluster", cov_kwds={"groups": g})
    return m, x.shape[1], g


def informative_cells(d, fe_col):
    ct = d.groupby(fe_col).win.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return d[d[fe_col].isin(keep)].copy().reset_index(drop=True), ct, keep


def balance2(sd, fe_col):
    """R54b balance() generalised: FE = fe_col cells, clusters = state, permutation within cells. fe_col='state' == R54b."""
    out = {}
    sc = sd.dropna(subset=COVS).reset_index(drop=True)
    sc, ct, keep = informative_cells(sc, fe_col)
    fe, cl = sc[fe_col].values, sc.state.values
    out["N_complete_cases_informative_cells"] = int(len(sc)); out["winners"] = int(sc.win.sum()); out["cells"] = int(len(keep)); out["states"] = int(sc.state.nunique())
    out["dropped_for_missing_covariate"] = int(len(sd) - len(sd.dropna(subset=COVS)))
    rows = {}
    for c in COVS:
        m, k, g = fe_ols2(sc[c].values, sc[["win"]], fe, cl)
        rows[c] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p": rnd(m.pvalues[1]),
                   "mean_winners": rnd(sc.loc[sc.win == 1, c].mean()), "mean_losers": rnd(sc.loc[sc.win == 0, c].mean())}
    out["covariate_differences"] = rows
    m, k, g = fe_ols2(sc.win.values, sc[COVS], fe, cl)
    Rm = np.zeros((len(COVS), len(m.params))); Rm[:, 1:1 + len(COVS)] = np.eye(len(COVS))
    wt = m.wald_test(Rm, use_f=True, scalar=True)
    jt = {"F": rnd(float(wt.statistic)), "df_num": len(COVS), "df_den": int(wt.df_denom), "p_cluster_wald": rnd(float(wt.pvalue)), "G_clusters": int(len(np.unique(g)))}
    Xd = np.column_stack([demean(sc[c].values, fe) for c in COVS]); yd = demean(sc.win.values, fe)
    n_fe = len(keep) - 1
    chi2, bb, V = crv1_wald(Xd, yd, g, k_full=len(COVS) + 1 + n_fe)
    jt["numpy_twin_chi2_over_q"] = rnd(chi2 / len(COVS)); jt["numpy_matches_statsmodels"] = bool(abs(chi2 / len(COVS) - float(wt.statistic)) < 1e-6)
    P = make_perms(fe, NDRAW, SEED)
    Wp = sc.win.values.astype(float)[P]
    stat = np.array([crv1_wald(Xd, demean(Wp[d], fe), g, k_full=len(COVS) + 1 + n_fe)[0] for d in range(NDRAW)])
    jt["randomisation_p_wald_chi2_within_cell_perm"] = rnd((1 + np.sum(stat >= chi2 - 1e-9)) / (NDRAW + 1))
    out["joint_test"] = jt
    return out


def diffs(sd, fe_col, outs=OUTS):
    """Headline differences with FE = fe_col, clustering by state, permutation within fe_col cells."""
    fe, cl = sd[fe_col].values, sd.state.values
    P = make_perms(fe, NDRAW, SEED)
    t = {}
    for o in outs:
        for kind, yv in [("mean_buses", sd[o].values.astype(float)), ("share_with_ge1", (sd[o].values > 0).astype(float))]:
            m, k, g = fe_ols2(yv, sd[["win"]], fe, cl)
            b, bp, p = ri_diff(yv, sd.win.values, fe, P)
            t[f"{o}|{kind}"] = {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]), "randomisation_p": rnd(p, 4),
                                "fwl_equals_ols": bool(abs(b - m.params[1]) < 1e-8), "perm_mean": rnd(bp.mean()), "perm_sd": rnd(bp.std()),
                                "perm_mean_over_perm_sd": rnd(bp.mean() / bp.std())}
    return t


def levels(sd, outs=OUTS):
    return {o: {"share_with_ge1": rnd((sd[o] > 0).mean()), "mean_buses": rnd(sd[o].mean())} for o in outs}


def main():
    global R
    # ----- inputs (as in r54b.main)
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    w22 = wl[["state", "id", "prioritized", "n_total", "n_cng", "n_propane", "n_electric"]].copy(); w22["prior"] = (w22.prioritized == "Yes")
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    dk, _ = r54.id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()
    assert dsheet.key.dropna().is_unique
    sheet_ids = set(dsheet.key.dropna())
    dtab = r54.district_table(buses)
    prio_xlsx = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    prio_xlsx["key"] = r54.id_series(prio_xlsx["District ID"], strict=False)[0]
    cov, covmeta = r54.load_covariates()
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    matched["prior_cw"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool).values
    assert not matched.key.isin(set(w22.id)).any()
    pulled_all = sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key) & set(w22.id))
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    allf = allf.set_index("id")

    # ----- sample frame: r54b build() for the exact winner definition, copied unchanged
    winner_prior = dict(zip(matched.key, matched.prior_cw))
    gm = {i: "loser" for i in w22.id}
    prio_of = dict(zip(w22.id, w22.prior))
    for i, p in winner_prior.items():
        assert i not in gm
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
    samp, ct, keep = r54b.informative(main_)

    # ----- pool assignment (plan definition)
    wl_i = w22.set_index("id"); mi = matched.set_index("key")
    pool, why = {}, {}
    for i in main_.id:
        if i in wl_i.index:
            r = wl_i.loc[i]
            if r.n_total <= 0 or r.n_cng + r.n_propane + r.n_electric != r.n_total:
                pool[i], why[i] = "undetermined", "waitlist fuel counts do not sum to total"
            elif r.n_cng + r.n_propane == 0:
                pool[i], why[i] = "zero-emission", "waitlist: all requested buses electric"
            else:
                pool[i], why[i] = "clean", f"waitlist: {int(r.n_cng)} CNG, {int(r.n_propane)} propane, {int(r.n_electric)} electric requested"
        else:
            r = mi.loc[i]
            if r.fuel_class == "electric_only":
                pool[i], why[i] = "zero-emission", "selectee: price per bus implies all electric"
            elif r.fuel_class == "non_electric":
                pool[i], why[i] = "clean", "selectee: price per bus implies no electric bus"
            elif r.fuel_class == "mixed_or_undetermined":
                if r.electric_buses_max < r.buses:
                    pool[i], why[i] = "clean", f"selectee: price per bus allows at most {int(r.electric_buses_max)} electric of {int(r.buses)} awarded"
                else:
                    pool[i], why[i] = "undetermined", f"selectee: price per bus allows {int(r.electric_buses_min)} to {int(r.electric_buses_max)} electric of {int(r.buses)} awarded; all-electric not excluded"
            else:
                pool[i], why[i] = "undetermined", f"selectee fuel_class {r.fuel_class}"
    main_["pool"] = main_.id.map(pool); main_["pool_reason"] = main_.id.map(why)
    main_["cell"] = main_.state + "|" + main_.pool
    und = main_[main_.pool == "undetermined"]
    det = main_[main_.pool != "undetermined"].copy()

    def counts(d):
        o = {}
        for p in ["zero-emission", "clean", "undetermined"]:
            g = d[d.pool == p]
            o[p] = {"winners": int(g.win.sum()), "losers": int((1 - g.win).sum()), "total": int(len(g)),
                    "selection_share": rnd(g.win.mean()) if len(g) else None}
        o["all"] = {"winners": int(d.win.sum()), "losers": int((1 - d.win).sum()), "total": int(len(d)), "selection_share": rnd(d.win.mean())}
        return o
    R["pool_definition_check_against_documents"] = {
        "quotes_from_agency_documents": [
            {"source": "2022 Program Guide, Section 4 (epa/raw/fy22_program_guide_P1014WNH.pdf)", "text": "For the 2022 CSB Rebates, EPA anticipates offering $500 million, split in two equal pools of $250 million for clean school buses and ZE school buses."},
            {"source": "2022 Program Guide, Section 6", "text": "All applications submitted to EPA by the deadline will be placed in a single ordered list using a random number generator lottery process. EPA will select applicants for funding in the following order, working from the top (highest rank) to the bottom (lowest rank) of the list, until all funds are allocated from both the Clean School Bus and Zero Emission halves of funding:"},
            {"source": "2022 Program Guide, Section 6, steps 1-6", "text": "1. Zero Emission Funding Pool: The single highest ranked application in the lottery from each state and territory that meet one or more prioritizations and is exclusively requesting ZE buses. [If none, next highest ZE application not prioritised.] 2. Clean School Bus Funding Pool: If no application was selected from a state or territory in step one, then the single highest ranked application in the lottery from each state and territory that meet one or more of the prioritizations and is requesting clean school buses will be selected. [If none, next highest not prioritised.] 3. Clean School Bus Funding Pool: Remaining applications requesting ZE, CNG, propane, or any combination thereof and that meet one or more prioritizations 4. Clean School Bus Funding Pool: Remaining applications until Clean School Bus funding pool is allocated 5. Zero Emission Funding Pool: Remaining applications exclusively requesting ZE buses and that meet one or more prioritizations 6. Zero Emission Funding Pool: Remaining applications exclusively requesting ZE buses until funding pool is allocated"},
            {"source": "2022 Program Guide, Section 6", "text": "Pursuant to the CSB statute, EPA will ensure that the amount of funds awarded to bus fleets in a state does not exceed 10 percent of the amount made available in this funding opportunity."},
            {"source": "2022 Q&A 3.11", "text": "An application that requests funding for only battery-electric buses may be selected for funding from either the ZE or clean school bus funding pools. An application that includes any propane or CNG buses will only be considered for funding from the clean school bus pool of funding."},
            {"source": "2022 Q&A 3.33", "text": "Yes, an application requesting exclusively zero emission buses could be funded out of either the Zero Emission funding pool or the Clean School Bus funding pool."},
            {"source": "2022 Q&A 4.12", "text": "For the Clean School Bus Funding Pool lottery steps outlined in Section 6 of the Program Guide (steps 2, 3, and 4), there is no prioritization in the selection process for applications listing zero emission buses."},
            {"source": "2022 Q&A 6.11", "text": "If leftover funds become available, EPA will continue to follow the selection process outlined in Section 6 of the 2022 CSB Program Guide, including the geographic preference for at least one selectee per state/territory and the different pools of funding. This means that the identity of the next applicant in line for funds is dependent on the step in the selection process those funds were originally allocated under."},
            {"source": "2022 Q&A 3.46", "text": "EPA awards funds out of two separate pools, one for Zero-Emission (ZE) Buses and one for Clean School Buses, which can include alt-fuels in addition to electric buses."},
            {"source": "Report to Congress EPA-420-R-25-004 (epa/reports/420r25004.pdf)", "text": "Under the CSB Program statute, half of the allocated funds must be awarded to ZE school bus replacement projects and the other half must be awarded to ZE and clean school bus replacement projects."}],
        "differences_from_plan_definition": [
            "The documents define two FUNDING pools (half for zero-emission buses, half for 'clean school buses' = ZE, CNG, propane), not two groups of applicants. An application requesting only electric buses is eligible for BOTH pools (Q&A 3.11, 3.33); only an application with any propane or CNG bus is confined to the clean-school-bus pool. The plan's 'zero-emission' group is therefore the set of applications eligible for steps 1, 5 and 6 as well as steps 2-4; the plan's 'clean' group is eligible for steps 2-4 only. The plan's definition is an application-type split, not a pool the application is drawn from.",
            "The documents classify by what each APPLICATION requests ('exclusively requesting ZE buses'). The plan classifies per DISTRICT from the waitlist row (requested buses by fuel) or from the selectee file (award price per bus). Applicants other than districts may submit several applications, each for a different district, so one application per district is the working assumption.",
            "Selectee fuel is inferred from the award price per bus (selectee file has no fuel field), and awards may differ from requests (fuel changes allowed case by case, Q&A 3.46). Request and award are mixed in the plan's rule as stated.",
            "The draw order is by priority within pool and step (priority is a stratifier in steps 1-3 and 5, none in steps 4 and 6); step 2 applies only in states without a step-1 selection; one selection per state/territory is guaranteed in steps 1-2; the 10 percent state cap can skip applicants. The plan's state x priority x pool cells do not reproduce this step structure. Not implemented: the plan's definition is run as written."],
        "plan_definition_run_as_written": True}
    R["pool_assignment"] = {
        "rule": __doc__.split("Pool rule (plan):")[1].split("Estimation with pool")[0].strip(),
        "counts_all_prioritised_in_sheet": counts(main_),
        "counts_estimation_sample_pool_determined_and_informative_cells": None,
        "undetermined_districts": und[["id", "state", "group", "pool_reason"]].assign(group=lambda x: x.group).to_dict("records"),
        "n_undetermined": int(len(und)),
        "selectee_non_electric_or_mixed_rows_and_their_pool": [
            {"row_id": int(r.row_id), "state": r.state, "buses": int(r.buses), "fuel_class": r.fuel_class, "electric_min": int(r.electric_buses_min), "electric_max": int(r.electric_buses_max),
             "in_main_sample": bool(r.key in set(main_.id)), "pool": pool.get(r.key)} for r in matched[matched.fuel_class != "electric_only"].itertuples()],
        "losers_pool_by_waitlist_fuel_counts_note": "losers: zero-emission iff n_cng + n_propane == 0"}

    # ----- samples
    sp, ctp, keepp = informative_cells(det, "cell")
    R["pool_assignment"]["counts_estimation_sample_pool_determined_and_informative_cells"] = counts(sp)
    R["pool_assignment"]["cells_state_x_pool_total"] = int(len(ctp)); R["pool_assignment"]["cells_informative"] = int(len(keepp))
    R["pool_assignment"]["cells_dropped_no_within_cell_variation"] = {c: [int(ctp.loc[c, "sum"]), int(ctp.loc[c, "count"])] for c in ctp.index.difference(keepp)}
    R["pool_assignment"]["states_in_estimation_sample"] = int(sp.state.nunique())
    R["pool_assignment"]["sample_sizes"] = {"R54b_informative_states": int(len(samp)), "pool_determined_all_prioritised": int(len(det)), "pool_conditioned_estimation": int(len(sp))}

    # ----- R54b figures (published JSON) beside
    old = json.load(open(R54B_JSON))
    od = old["outcomes"]["differences_state_FE_informative_states"]
    oj = old["balance"]["joint_test"]
    r54b_ref = {"source": "results/revival/r54b_school_bus_itt.json (as published)", "N_balance": old["balance"]["N_complete_cases_informative_states"],
                "balance_joint": {"F": oj["F"], "p_cluster_wald": oj["p_cluster_wald"], "randomisation_p": oj["randomisation_p_wald_chi2_within_state_perm"]},
                "headline": {k: {f: od[k][f] for f in ["winner_minus_loser", "se_state_clustered", "p_cluster", "randomisation_p"]} for k in
                             [f"{HEAD}|share_with_ge1", f"{HEAD}|mean_buses", f"{NOT22}|mean_buses", f"{NOT22}|share_with_ge1"]}}

    # ===== balance and headline: pool-conditioned
    bal_p = balance2(det, "cell")
    R["balance_with_pool"] = bal_p
    R["balance_verdict_with_pool_(5%_clustered_Wald)"] = "REJECTED" if bal_p["joint_test"]["p_cluster_wald"] < 0.05 else "NOT REJECTED"
    dp = diffs(sp, "cell")
    R["headline_with_state_x_pool_FE"] = {"N": int(len(sp)), "winners": int(sp.win.sum()), "losers": int((1 - sp.win).sum()), "differences": dp,
                                          "levels_winners": levels(sp[sp.win == 1]), "levels_losers": levels(sp[sp.win == 0])}
    R["R54b_published"] = r54b_ref
    # diagnostic: R54b specification (state FE) on the pool-determined sample (isolates exclusion of undetermined districts from pool conditioning)
    det2 = det.copy(); det2["cell"] = det2.state
    sp2, _, _ = informative_cells(det2, "cell")
    R["diagnostic_state_FE_on_pool_determined_sample_(not_in_plan)"] = {"N": int(len(sp2)), "winners": int(sp2.win.sum()), "balance_joint": balance2(det2, "cell")["joint_test"], "differences": diffs(sp2, "cell")}

    # ===== within pool, state FE
    wp = {}
    for p in ["zero-emission", "clean"]:
        g = det[det.pool == p].copy(); g["cell"] = g.state
        s, c_, k_ = informative_cells(g, "cell")
        wp[p] = {"N": int(len(s)), "winners": int(s.win.sum()), "losers": int((1 - s.win).sum()), "states": int(s.state.nunique()),
                 "N_before_dropping_states_without_variation": int(len(g)),
                 "differences": diffs(s, "cell") if s.win.sum() > 0 and (1 - s.win).sum() > 0 and s.state.nunique() > 1 else None,
                 "levels_winners": levels(s[s.win == 1]) if s.win.sum() else None, "levels_losers": levels(s[s.win == 0]) if (1 - s.win).sum() else None}
    R["within_pool_state_FE"] = wp

    # ===== step 4: does the headline move by more than its SE
    mv = {}
    for key in [f"{HEAD}|share_with_ge1", f"{HEAD}|mean_buses", f"{NOT22}|mean_buses"]:
        a, b = od[key]["winner_minus_loser"], dp[key]["winner_minus_loser"]
        se_old, se_new = od[key]["se_state_clustered"], dp[key]["se_state_clustered"]
        mv[key] = {"R54b": a, "with_pool": b, "change": rnd(b - a), "abs_change": rnd(abs(b - a)), "SE_R54b": se_old, "SE_with_pool": se_new,
                   "abs_change_over_SE_R54b": rnd(abs(b - a) / se_old), "abs_change_over_SE_with_pool": rnd(abs(b - a) / se_new),
                   "moves_by_more_than_SE_R54b": bool(abs(b - a) > se_old), "moves_by_more_than_SE_with_pool": bool(abs(b - a) > se_new)}
    R["step4_headline_movement"] = mv

    # ===== VERIFICATION
    V = {}
    # (a) pool ignored (FE = state, full R54b sample, no exclusions) reproduces R54b exactly
    main_["cell_state"] = main_.state
    s_ign, _, _ = informative_cells(main_, "cell_state")
    assert len(s_ign) == len(samp) and (s_ign.id.values == samp.id.values).all()
    bal_ign = balance2(main_, "cell_state")
    bal_r54b_direct = r54b.balance(samp)
    d_ign = diffs(s_ign, "cell_state", outs=[HEAD, NOT22])
    mism = []
    for k, v in d_ign.items():
        for f in ["winner_minus_loser", "se_state_clustered", "p_cluster", "randomisation_p", "perm_mean", "perm_sd"]:
            if v[f] != od[k][f]:
                mism.append((k, f, v[f], od[k][f]))
    jt_i, jt_o = bal_ign["joint_test"], oj
    bal_mism = [(f, jt_i[f], jt_o[f]) for f in ["F", "df_num", "df_den", "p_cluster_wald", "G_clusters"] if jt_i[f] != jt_o[f]]
    if jt_i["randomisation_p_wald_chi2_within_cell_perm"] != jt_o["randomisation_p_wald_chi2_within_state_perm"]:
        bal_mism.append(("randomisation_p", jt_i["randomisation_p_wald_chi2_within_cell_perm"], jt_o["randomisation_p_wald_chi2_within_state_perm"]))
    cov_mism = [(c, f) for c in COVS for f in ["winner_minus_loser", "se_state_clustered", "p", "mean_winners", "mean_losers"] if bal_ign["covariate_differences"][c][f] != old["balance"]["covariate_differences_state_FE"][c][f]]
    direct_mism = [(f, bal_r54b_direct["joint_test"][f], jt_i[f]) for f in ["F", "p_cluster_wald"] if bal_r54b_direct["joint_test"][f] != jt_i[f]]
    V["pool_ignored_reproduces_R54b"] = {"N_sample": [int(len(s_ign)), old["sample"]["N_informative_states"]], "winners": [int(s_ign.win.sum()), old["sample"]["winners_informative_states"]],
                                         "balance_N": [bal_ign["N_complete_cases_informative_cells"], old["balance"]["N_complete_cases_informative_states"]],
                                         "balance_F": [jt_i["F"], jt_o["F"]], "balance_p_cluster": [jt_i["p_cluster_wald"], jt_o["p_cluster_wald"]],
                                         "balance_p_randomisation": [jt_i["randomisation_p_wald_chi2_within_cell_perm"], jt_o["randomisation_p_wald_chi2_within_state_perm"]],
                                         "headline_entries_compared": len(d_ign) * 6, "headline_mismatches": mism, "balance_joint_mismatches": bal_mism,
                                         "balance_covariate_mismatches": cov_mism, "balance_vs_r54b_function_direct_mismatches": direct_mism,
                                         "headline_buses_diff_se": [d_ign[f"{HEAD}|mean_buses"]["winner_minus_loser"], d_ign[f"{HEAD}|mean_buses"]["se_state_clustered"]],
                                         "reproduces_exactly": bool(not mism and not bal_mism and not cov_mism and not direct_mism and len(s_ign) == old["sample"]["N_informative_states"]),
                                         "format": "[this script, R54b json]"}
    # (b) permuted status gives about zero (pool conditioned, headline buses)
    cellv = sp.cell.values
    Pc = make_perms(cellv, NDRAW, SEED)
    yv = sp[HEAD].values.astype(float)
    b, bp, p = ri_diff(yv, sp.win.values, cellv, Pc)
    preserved = all((pd.Series(sp.win.values[Pc[d]]).groupby(cellv).sum() == sp.groupby("cell").win.sum()).all() for d in range(20))
    V["permuted_status_with_pool"] = {"observed_diff": rnd(b), "mean_of_1000_permuted_diffs": rnd(bp.mean()), "sd_of_permuted_diffs": rnd(bp.std()), "mean_over_sd": rnd(bp.mean() / bp.std()),
                                      "max_abs_permuted_diff": rnd(np.abs(bp).max()), "winner_count_per_cell_preserved_first_20_draws": bool(preserved)}
    R["verification"] = V

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Pool is assigned from the waitlist's requested buses (losers) and from the selectee file's award price per bus (winners), as the plan states; the documents define pools differently (see pool_definition_check_against_documents).",
        "Selectees with mixed_or_undetermined fuel class: pool 'clean' when the price allows at most (awarded - 1) electric buses, otherwise undetermined and excluded. This operationalises 'any non-electric bus awarded' for a price-derived fuel flag.",
        "'Buses not funded by the 2022 round' reported for delivered or operating (as quoted in R54b); the committed-stage version is not computed here.",
        "Balance test uses complete cases of the six R54b covariates, then keeps state x pool cells with both winners and losers; the R54b number of dropped-for-missing-covariate is not comparable across the two samples.",
        "The same-sample state-FE row (diagnostic_state_FE_on_pool_determined_sample) is an addition for decomposition; it is not part of the plan.",
        "Withdrawn-selectee and excluded-selectee handling is unchanged from R54b (6 excluded selectees not in this check)."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
