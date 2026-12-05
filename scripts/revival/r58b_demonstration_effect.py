"""R58b: redesign of R58 (pooled non-selected districts). Executes the 'R58b' section at the end of
results/revival/R58_DEMONSTRATION_EFFECT_PLAN.md as written.

Run:  python3 -I scripts/revival/r58b_demonstration_effect.py
Output: results/revival/r58b_demonstration_effect.json

Order: (1) district table (same construction as r58_demonstration_effect.py main(), which cannot be called as a function; the
construction is repeated here and checked against the first run's JSON), (2) exposure and the same 2,000 re-draws (seed 45),
(3) sample and K, (4) GATE (balance, variation, precision x K), (5) estimate ONLY if the gate passes, (6) verification.
If the gate fails, no coefficient on ACTUAL exposure (outcome or noise) is computed: the code in steps 5 and the noise check is not reached.
Helpers (haversine_km, Demeaner, coefs, joint_wald, dist_summary, constants, loaders) are imported from r58_demonstration_effect.py.
"""
import importlib.util, json, math
from pathlib import Path
import numpy as np, pandas as pd
import scipy.sparse as sp
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / fn)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


r58 = _load("r58", "r58_demonstration_effect.py")
r54, r54b = r58.r54, r58.r54b
haversine_km, Demeaner, coefs, joint_wald, dist_summary = r58.haversine_km, r58.Demeaner, r58.coefs, r58.joint_wald, r58.dist_summary
rnd, COVS, OUTCOMES, RADII, SEED, NDRAW = r58.rnd, r58.COVS, r58.OUTCOMES, r58.RADII, r58.SEED, r58.NDRAW
EPA, EDGE_XLSX, CROSSWALK = r58.EPA, r58.EDGE_XLSX, r58.CROSSWALK
OUT = ROOT / "results" / "revival" / "r58b_demonstration_effect.json"
OLD_JSON = ROOT / "results" / "revival" / "r58_demonstration_effect.json"
REGULAR = ["Regular public school district that is not a component of a supervisory union",
           "Regular public school district that is a component of a supervisory union"]
R = {"plan": "results/revival/R58_DEMONSTRATION_EFFECT_PLAN.md (section R58b)", "run_date": "2026-12-05", "seed": SEED, "redraws": NDRAW, "radii_km": RADII}


class DM:
    """Demeaner on fixed-effect cells that also carries cluster codes (states) for joint_wald."""
    def __init__(self, fe_labels, cluster_labels):
        self.fe = Demeaner(pd.factorize(pd.Series(np.asarray(fe_labels)).astype(str))[0])
        cc = pd.factorize(pd.Series(np.asarray(cluster_labels)).astype(str))[0]
        self.codes = cc; self.G = int(len(np.unique(cc))); self.n_fe = int((self.fe.cnt > 0).sum())
    def __call__(self, X): return self.fe(X)


def ols_cluster(y, X, fe_labels, cluster_codes):
    """statsmodels OLS y ~ const + X + FE-cell dummies, clustered by state (CRV1). Used as an independent twin of the FWL code."""
    D = pd.get_dummies(pd.Series(np.asarray(fe_labels)).astype(str), drop_first=True, dtype=float)
    Z = pd.concat([X.reset_index(drop=True).astype(float), D], axis=1); Z.insert(0, "const", 1.0)
    return sm.OLS(np.asarray(y, float), Z.values).fit(cov_type="cluster", cov_kwds={"groups": cluster_codes})


def balance_test(pcov, e, x_act, Xd, fe_labels, cluster_labels, label):
    """pcov: DataFrame (complete cases of COVS). e, x_act: vectors; Xd: N x draws. Joint randomisation p as in R58."""
    dmb = DM(fe_labels, cluster_labels)
    Zc = pcov[COVS].values.astype(float)
    k_full = len(COVS) + 1 + 1 + (dmb.n_fe - 1)
    chi_act = joint_wald(dmb, Zc, e, x_act[:, None], k_full)[0]
    chi_d = joint_wald(dmb, Zc, e, Xd, k_full)
    p_joint = (1 + np.sum(chi_d >= chi_act - 1e-9)) / (NDRAW + 1)
    m = ols_cluster(x_act, pd.DataFrame(np.column_stack([Zc, e]), columns=COVS + ["e"]), fe_labels, dmb.codes)
    Rm = np.zeros((len(COVS), len(m.params))); Rm[:, 1:1 + len(COVS)] = np.eye(len(COVS))
    wt = m.wald_test(Rm, use_f=True, scalar=True)
    twin_ok = bool(abs(chi_act / len(COVS) - float(wt.statistic)) < 1e-6)
    per_var = {}
    for c in COVS:
        yv = pcov[c].values.astype(float)
        m1 = ols_cluster(yv, pd.DataFrame({"x": x_act, "e": e}), fe_labels, dmb.codes)
        bd, _ = coefs(dmb, yv, e, Xd)
        b_fwl, _ = coefs(dmb, yv, e, x_act[:, None])
        per_var[c] = {"coef_on_actual_exposure": rnd(b_fwl[0], 5), "p_cluster": rnd(m1.pvalues[1]),
                      "randomisation_p": rnd(np.mean(np.abs(bd) >= abs(b_fwl[0]) - 1e-12)), "fwl_equals_ols": bool(abs(b_fwl[0] - m1.params[1]) < 1e-8)}
    return {"sample": label, "N_complete_cases": int(len(pcov)), "fe_cells": dmb.n_fe, "clusters_states": dmb.G,
            "chi2_actual": rnd(chi_act), "F_actual": rnd(chi_act / len(COVS)), "statsmodels_F_matches": twin_ok, "p_cluster_wald_F": rnd(float(wt.pvalue)),
            "redraw_chi2_mean": rnd(chi_d.mean()), "redraw_chi2_p95": rnd(np.percentile(chi_d, 95)),
            "randomisation_p": rnd(p_joint, 4), "randomisation_p_plain_share": rnd(np.mean(chi_d >= chi_act - 1e-9), 4),
            "per_variable_p": per_var}


def redraw_half_width(dm, y, e, Xd):
    bd, nd = coefs(dm, y, e, Xd)
    b = bd[np.isfinite(bd)]
    lo, hi = np.percentile(b, [2.5, 97.5])
    return {"redraw_coef_mean": rnd(b.mean(), 5), "redraw_coef_sd": rnd(b.std(ddof=1), 5), "p2.5": rnd(lo, 5), "p97.5": rnd(hi, 5),
            "h_half_width_proportion": rnd((hi - lo) / 2, 5), "degenerate_draws": int(nd)}, (hi - lo) / 2


def main():
    global R
    old = json.load(open(OLD_JSON))
    # ------------------------------------------------------------------ inputs (identical construction to r58_demonstration_effect.py)
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    w22 = wl[["state", "id", "prioritized"]].copy(); w22["prior"] = (w22.prioritized == "Yes")
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    buses = r54b.add_categories(buses)
    dk, _ = r54.id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()
    assert dsheet.key.dropna().is_unique
    sheet_ids = set(dsheet.key.dropna())
    dtab = r54.district_table(buses).join(r54b.category_table(buses), how="outer").fillna(0).astype(int)
    prio_xlsx = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    prio_xlsx["key"] = r54.id_series(prio_xlsx["District ID"], strict=False)[0]
    ycols = [c for c in prio_xlsx.columns if c.startswith(("Is the district", "Does the district"))]
    prio_xlsx["prior"] = prio_xlsx[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = prio_xlsx[prio_xlsx.key.notna()].drop_duplicates("key").set_index("key").prior
    cov, covmeta = r54.load_covariates()
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    excluded = cw[cw.match_quality != "exact_normalised"].copy()
    assert len(excluded) == 6
    matched["prior"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool)
    assert not matched.key.isin(set(w22.id)).any()
    cand_ids = {c for s in excluded.candidate_ids.dropna() for c in s.split(";")}
    r1_ids = set(buses[buses.f_rebate2022 & buses.key.notna()].key)
    edge = pd.read_excel(EDGE_XLSX, dtype={"LEAID": str}).set_index("LEAID")
    assert edge.LAT.notna().all() and edge.LON.notna().all()

    ids = sorted(set(edge.index) | set(w22.id) | set(matched.key) | cand_ids | r1_ids)
    T = pd.DataFrame({"id": ids}).set_index("id")
    T["lat"] = edge.LAT.reindex(T.index); T["lon"] = edge.LON.reindex(T.index)
    T["has_coords"] = T.lat.notna() & T.lon.notna()
    T["in_sheet"] = T.index.isin(sheet_ids)
    sh = dsheet[dsheet.key.notna()].set_index("key")
    T["wri_state"] = sh["1g. State"].reindex(T.index)
    T["lea_type"] = sh["1l. LEA type (name)"].reindex(T.index)
    T["pdf_state"] = w22.set_index("id").state.reindex(T.index)
    T["cw_state"] = matched.set_index("key").state.reindex(T.index)
    T["edge_state"] = edge.STATE.reindex(T.index)
    T["ccd_state"] = cov.ccd_state.reindex(T.index)
    T["state"] = T.wri_state.fillna(T.pdf_state).fillna(T.cw_state).fillna(T.edge_state).fillna(T.ccd_state)
    T["status"] = "not_applied"
    T.loc[T.index.isin(set(w22.id)), "status"] = "waitlisted"
    T.loc[T.index.isin(set(matched.key)), "status"] = "selectee"
    wprior = w22.set_index("id").prior; cprior = matched.set_index("key").prior
    T["prior_group"] = np.where(T.status == "waitlisted", wprior.reindex(T.index), np.where(T.status == "selectee", cprior.reindex(T.index), np.nan)).astype(float)
    T = T.join(cov[["enrol", "locale", "pov_rate"]])
    T["log_enrol"] = np.log(T.enrol.where(T.enrol > 0))
    T["loc_broad"] = (T.locale // 10)
    for k, nm in [(2, "suburb"), (3, "town"), (4, "rural")]:
        T[f"loc_{nm}"] = np.where(T.locale.notna(), (T.loc_broad == k).astype(float), np.nan)
    for c in ["pre_oct2022_committed", "not2022_committed", "not2022_delivered_or_operating", "cat_strict_nonfederal_committed"]:
        T[c] = pd.Series(dtab[c]).reindex(T.index).fillna(0).where(T.in_sheet)
    T["pre_oct22"] = T.pre_oct2022_committed
    for k, (col, _) in OUTCOMES.items():
        T[f"y_{k}"] = (T[col] > 0).astype(float).where(T.in_sheet)
    T["has_2022_round_bus"] = T.index.isin(r1_ids)
    T["ambiguous_candidate"] = T.index.isin(cand_ids)

    base = T[T.has_coords & T.state.notna()]
    prim = base[(base.status == "waitlisted") & (base.prior_group == 1) & base.in_sheet]
    seco = base[(base.status == "waitlisted") & base.in_sheet]
    na = base[(base.status == "not_applied") & base.in_sheet & ~base.has_2022_round_bus & ~base.ambiguous_candidate]
    assert len(prim) == 917 and len(seco) == 1534 and len(na) == 17408   # same as first run

    # ------------------------------------------------------------------ R58b sample
    new = pd.concat([seco, na]).copy()
    new["astatus"] = np.where(new.status == "not_applied", "non_applicant", np.where(new.prior_group == 1, "prioritised_loser", "non_prioritised_loser"))
    new["fe"] = new.state.astype(str) + "|" + new.astatus
    assert new.index.is_unique and not (new.status == "selectee").any() and new.in_sheet.all() and new.has_coords.all() and new.state.notna().all()
    wl_cand_overlap = int((base.status.eq("waitlisted") & base.in_sheet & base.ambiguous_candidate).sum())
    R["sample"] = {
        "definition": "districts not selected in 2022, in WRI adoption sheet, with EDGE coordinates and a state: all waitlisted (2022 losers, prioritised or not) + non-applicants; non-applicants exclude holders of a 2022-round bus on neither list and candidate IDs of the 6 unmatched selectees (as first run); fixed effects state x applicant status",
        "N": int(len(new)), "N_by_status": new.astatus.value_counts().to_dict(), "states": int(new.state.nunique()), "state_x_status_cells": int(new.fe.nunique()),
        "non_applicants_excluded_2022_round_bus_holders": 17, "non_applicants_excluded_ambiguous_candidates": 8,
        "waitlisted_in_sample_that_are_also_candidate_ids_of_unmatched_selectees_(kept,_as_first_run)": wl_cand_overlap,
        "base_rate_outcomes": {k: {"overall": rnd(new[f"y_{k}"].mean()), **{s: rnd(g[f"y_{k}"].mean()) for s, g in new.groupby("astatus")}} for k in OUTCOMES},
        "lea_type_counts": new.lea_type.value_counts().to_dict(),
        "regular_districts_N": int(new.lea_type.isin(REGULAR).sum()), "regular_defined_as": REGULAR,
        "regular_N_by_status": new[new.lea_type.isin(REGULAR)].astatus.value_counts().to_dict()}

    # ------------------------------------------------------------------ exposure (identical to the first run) and re-draws
    appl = T[T.status.isin(["selectee", "waitlisted"])].copy()
    A_ids = list(appl.index)
    A_lat = appl.lat.values.astype(float); A_lon = appl.lon.values.astype(float)
    A_ok = ~(np.isnan(A_lat) | np.isnan(A_lon))
    units = base[base.index.isin(set(prim.index) | set(seco.index) | set(na.index))].index
    U = T.loc[units]; uid = list(U.index)
    rows, cols, dists = [], [], []
    ulat = U.lat.values[:, None]; ulon = U.lon.values[:, None]
    aidx = np.where(A_ok)[0]
    for s in range(0, len(U), 2000):
        d = haversine_km(ulat[s:s + 2000], ulon[s:s + 2000], A_lat[aidx][None, :], A_lon[aidx][None, :])
        r_, c_ = np.where(d <= max(RADII))
        rows.append(r_ + s); cols.append(aidx[c_]); dists.append(d[r_, c_])
    rows = np.concatenate(rows); cols = np.concatenate(cols); dists = np.concatenate(dists)
    selfmask = np.array([uid[r] == A_ids[c] for r, c in zip(rows, cols)])
    rows, cols, dists = rows[~selfmask], cols[~selfmask], dists[~selfmask]
    Amat = {r: sp.csr_matrix((np.ones((dists <= r).sum()), (rows[dists <= r], cols[dists <= r])), shape=(len(U), len(A_ids))) for r in RADII}
    W_act = (appl.status == "selectee").astype(float).values
    X_act = {r: Amat[r] @ W_act for r in RADII}
    rng = np.random.default_rng(SEED)
    grp = appl.state.astype(str) + "|" + appl.prior_group.map({1.0: "P", 0.0: "N"}).fillna("?")
    assert not grp.str.endswith("?").any()
    Wd = np.zeros((NDRAW, len(A_ids)))
    for gname, ix in sorted(grp.groupby(grp).indices.items()):
        n = len(ix); k = int(W_act[ix].sum())
        if 0 < k < n:
            rk = np.argsort(rng.random((NDRAW, n)), axis=1)[:, :k]
            sub = np.zeros((NDRAW, n)); np.put_along_axis(sub, rk, 1.0, axis=1); Wd[:, ix] = sub
        elif k == n:
            Wd[:, ix] = 1.0
    assert all(np.all(Wd[:, ix].sum(1) == W_act[ix].sum()) for ix in grp.groupby(grp).indices.values())
    Xd = {r: (Amat[r] @ Wd.T) for r in RADII}
    E = {r: Xd[r].mean(axis=1) for r in RADII}
    RC = {r: X_act[r] - E[r] for r in RADII}
    pos = {i: n for n, i in enumerate(uid)}
    ixn = np.array([pos[i] for i in new.index])
    ixp = np.array([pos[i] for i in prim.index]); ixs = np.array([pos[i] for i in seco.index])
    # the exposure reproduces the first run
    o = old["exposure_distribution"]["primary"]["50km"]
    assert abs(RC[50][ixp].std(ddof=1) - o["recentred"]["sd"]) < 1e-4 and abs(E[50][ixp].mean() - o["expected"]["mean"]) < 1e-4
    assert old["redraw_design"]["winners_per_draw_total"] == int(W_act.sum())

    # ------------------------------------------------------------------ K
    sel_cols = np.where((appl.status == "selectee").values & A_ok)[0]
    n_sel_all = int((appl.status == "selectee").sum())

    def K_stats(ix_sample, r):
        """number of sample districts within r km of each matched selectee with coordinates"""
        cnt = np.asarray(Amat[r][ix_sample][:, sel_cols].sum(axis=0)).ravel()
        return cnt

    Kd = {}
    for r in RADII:
        c = K_stats(ixn, r)
        Kd[f"{r}km"] = {"selectees_with_coords": int(len(c)), "mean_K": rnd(c.mean()), "median": rnd(float(np.median(c))), "p5": rnd(np.percentile(c, 5)), "p95": rnd(np.percentile(c, 95)),
                        "min": int(c.min()), "max": int(c.max()), "mean_if_all_385_matched_selectees_in_denominator_(no_coords_count_zero)": rnd(c.sum() / n_sel_all)}
    reg_mask = new.lea_type.isin(REGULAR).values
    for r in RADII:
        c = K_stats(ixn[reg_mask], r)
        Kd[f"{r}km_regular_only"] = {"mean_K": rnd(c.mean()), "median": rnd(float(np.median(c))), "p5": rnd(np.percentile(c, 5)), "p95": rnd(np.percentile(c, 95))}
    R["K"] = {"definition": "mean over matched 2022 selectees with coordinates of the number of sample districts within the radius", **Kd}
    K = {r: Kd[f"{r}km"]["mean_K"] for r in RADII}
    K_reg = {r: Kd[f"{r}km_regular_only"]["mean_K"] for r in RADII}
    K50 = float(np.mean(K_stats(ixn, 50)))

    # ------------------------------------------------------------------ GATE
    GATE = {}
    pc = new.dropna(subset=COVS); ixb = np.array([pos[i] for i in pc.index])
    bal = balance_test(pc, E[50][ixb], X_act[50][ixb], Xd[50][ixb, :], pc.fe.values, pc.state.values, "R58b pooled sample, FE state x status, 50 km")
    bal["dropped_for_missing_covariate"] = int(len(new) - len(pc)); bal["bar"] = "joint randomisation p > 0.10"; bal["holds"] = bool(bal["randomisation_p"] > 0.10)
    bal["cluster"] = "states"
    GATE["balance"] = bal
    sd_rc = float(RC[50][ixn].std(ddof=1))
    GATE["variation"] = {"bar": "SD of recentred exposure >= 0.5 (50 km)", "sd": rnd(sd_rc), "holds": bool(sd_rc >= 0.5)}
    dm_new = DM(new.fe.values, new.state.values)
    hw, h = redraw_half_width(dm_new, new.y_a.values, E[50][ixn], Xd[50][ixn, :])
    GATE["precision"] = {"bar": "h x K <= 0.19, h = 2.5-97.5 half-width of re-draw coefficient for outcome (a), 50 km, as a proportion", **hw, "K_50km": rnd(K50, 5),
                         "h_times_K": rnd(h * K50, 5), "holds": bool(h * K50 <= 0.19)}
    failed = [n for n, k in [("balance", "balance"), ("variation", "variation"), ("precision (h x K)", "precision")] if not GATE[k]["holds"]]
    verdict = "GATE PASSES" if not failed else "GATE FAILS (" + ", ".join(failed) + ")"
    GATE["verdict"] = verdict
    R = {"gate_verdict": verdict, **R}; R["gate"] = GATE
    print(verdict)

    # ------------------------------------------------------------------ verification that does not touch actual exposure vs outcomes
    V = {}
    # (i) old primary-sample gate numbers reproduce with old sample + state FE
    pco = prim.dropna(subset=COVS); ixo = np.array([pos[i] for i in pco.index])
    bo = balance_test(pco, E[50][ixo], X_act[50][ixo], Xd[50][ixo, :], pco.state.values, pco.state.values, "old primary sample, state FE")
    dm_p = DM(prim.state.values, prim.state.values); dm_s = DM(seco.state.values, seco.state.values)
    hp, _ = redraw_half_width(dm_p, prim.y_a.values, E[50][ixp], Xd[50][ixp, :]); hs, _ = redraw_half_width(dm_s, seco.y_a.values, E[50][ixs], Xd[50][ixs, :])
    og = old["gate"]
    V["old_gate_reproduction"] = {
        "balance_randomisation_p": {"new_code": bo["randomisation_p"], "first_run": og["balance"]["randomisation_p"]},
        "balance_chi2_actual": {"new_code": bo["chi2_actual"], "first_run": og["balance"]["chi2_actual"]},
        "balance_per_variable_randomisation_p": {c: {"new_code": bo["per_variable_p"][c]["randomisation_p"], "first_run": og["balance"]["per_variable_regression_of_covariate_on_actual_exposure_controlling_expected_exposure_and_state_FE"][c]["randomisation_p"]} for c in COVS},
        "variation_sd_primary": {"new_code": rnd(RC[50][ixp].std(ddof=1)), "first_run": og["variation"]["sd"]},
        "precision_half_width_pp_primary": {"new_code": rnd(100 * hp["h_half_width_proportion"], 4), "first_run": og["precision"]["primary"]["half_width_pp"]},
        "precision_half_width_pp_secondary": {"new_code": rnd(100 * hs["h_half_width_proportion"], 4), "first_run": og["precision"]["secondary"]["half_width_pp"]}}
    V["old_gate_reproduction"]["all_match_(tolerance_5e-4)"] = bool(
        abs(bo["randomisation_p"] - og["balance"]["randomisation_p"]) < 5e-4 and abs(bo["chi2_actual"] - og["balance"]["chi2_actual"]) < 5e-4 and abs(RC[50][ixp].std(ddof=1) - og["variation"]["sd"]) < 5e-4
        and abs(100 * hp["h_half_width_proportion"] - og["precision"]["primary"]["half_width_pp"]) < 5e-3 and abs(100 * hs["h_half_width_proportion"] - og["precision"]["secondary"]["half_width_pp"]) < 5e-3
        and all(abs(bo["per_variable_p"][c]["randomisation_p"] - og["balance"]["per_variable_regression_of_covariate_on_actual_exposure_controlling_expected_exposure_and_state_FE"][c]["randomisation_p"]) < 5e-4 for c in COVS))
    # (ii) K hand check for three selectees: scalar haversine against every sample district
    rs = np.random.default_rng(SEED)
    sel_ids = [A_ids[j] for j in sel_cols]
    chosen = list(rs.choice(len(sel_ids), size=2, replace=False)) + [int(np.argmax(K_stats(ixn, 50)))]
    hand = []
    for cidx in chosen:
        sid = sel_ids[cidx]; la, lo_ = float(T.loc[sid, "lat"]), float(T.loc[sid, "lon"])
        cnt = {25: 0, 50: 0, 100: 0}
        for j, r_ in new.iterrows():
            p1, p2 = math.radians(la), math.radians(r_.lat)
            a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(r_.lon - lo_) / 2) ** 2
            d = 2 * 6371.0088 * math.asin(math.sqrt(a))
            for r in cnt:
                cnt[r] += d <= r
        script = {r: int(K_stats(ixn, r)[cidx]) for r in RADII}
        hand.append({"selectee": sid, "state": T.loc[sid, "state"], "hand_count_by_radius": {str(r): int(v) for r, v in cnt.items()}, "script_count_by_radius": {str(r): v for r, v in script.items()},
                     "match": all(int(cnt[r]) == script[r] for r in cnt)})
    V["K_hand_check_three_selectees"] = hand
    V["K_hand_check_all_match"] = all(h_["match"] for h_ in hand)
    R["verification"] = V

    # ------------------------------------------------------------------ ESTIMATE only if the gate passes
    if not failed:
        EST = {}
        specs = [("all", r, np.ones(len(new), bool)) for r in RADII] + [("regular_only", r, reg_mask) for r in RADII]
        for samp, r, msk in specs:
            S = new[msk]; ix = ixn[msk]; dm = DM(S.fe.values, S.state.values); Kr = (K if samp == "all" else K_reg)[r]
            Kr_exact = float(np.mean(K_stats(ix, r)))
            for k in OUTCOMES:
                y = S[f"y_{k}"].values
                b, _ = coefs(dm, y, E[r][ix], X_act[r][ix][:, None]); b = float(b[0])
                bd, nd = coefs(dm, y, E[r][ix], Xd[r][ix, :]); bdv = bd[np.isfinite(bd)]
                lo, hi = np.percentile(bdv, [2.5, 97.5])
                EST[f"{samp}|{k}|{r}km"] = {"N": int(len(ix)), "outcome_mean": rnd(y.mean()), "estimate_per_nearby_selectee_proportion": rnd(b, 5), "estimate_pp": rnd(100 * b, 4),
                                            "randomisation_p": rnd(np.mean(np.abs(bdv) >= abs(b) - 1e-12), 4), "redraw_interval_2.5_97.5_proportion": [rnd(lo, 5), rnd(hi, 5)],
                                            "K": rnd(Kr_exact, 4), "implied_total_spread_per_selectee": rnd(b * Kr_exact, 4),
                                            "implied_total_interval_scaled_by_K": [rnd(lo * Kr_exact, 4), rnd(hi * Kr_exact, 4)], "degenerate_draws": int(nd)}
        R["estimate"] = {"units": "districts per selectee: coefficient (proportion per additional selectee within radius) x K (mean sample districts within radius per selectee); K recomputed for each radius and sample", "table": EST}
        # noise outcome in the new sample (500 vectors; actual 50 km exposure)
        Y = np.random.default_rng(SEED + 1).standard_normal((len(new), 500))
        yt = dm_new(Y); et = dm_new(E[50][ixn]); xt = dm_new(X_act[50][ixn]); see, sxx, sxe = et @ et, xt @ xt, et @ xt
        bn = (see * (xt @ yt) - sxe * (et @ yt)) / (sxx * see - sxe ** 2)
        R["verification"]["noise_outcome_new_sample_50km"] = {"n_vectors": 500, "mean_coef": rnd(bn.mean(), 5), "sd_coef": rnd(bn.std(ddof=1), 5), "mean_over_se_of_mean": rnd(bn.mean() / (bn.std(ddof=1) / math.sqrt(500)), 3)}
    else:
        R["verification"]["noise_outcome_new_sample_50km"] = "not run: gate failed, and by the stop rule no coefficient on actual exposure is computed (noise included)"
        R["estimate"] = "not computed: gate failed"
    R["choices_not_fixed_by_plan"] = [
        "Location = NCES EDGE LEA geocode point, as first run. Exposure, 2,000 re-draws (seed 45, state x priority group, same pool) and recentring identical to first run (asserted).",
        "Applicant status: prioritised loser = waitlisted with waitlist prioritised flag Yes; non-prioritised loser = waitlisted flag No; non-applicant = neither list. Exclusions applied to non-applicants only, as in the first run.",
        "K = mean over the matched selectees WITH coordinates (the ones that generate exposure) of the number of sample districts within 50 km; the mean over all 385 is also stored. K for 25/100 km and for regular-only is recomputed for that radius/sample.",
        "Balance: same joint statistic as first run (state-clustered Wald of actual exposure on log enrolment, suburb/town/rural, child poverty, pre-Oct-2022 committed buses, controlling expected exposure and state-x-status FE); clustering by state, not by FE cell.",
        "Regular districts = the two 'Regular public school district' LEA types in the WRI sheet; all other types (charter, service agency, specialised, supervisory union, etc.) excluded in the secondary sample.",
        "Randomisation p for the estimates = share of re-draw coefficients with |b| >= |actual|; implied total spread scales the coefficient (proportion) by K."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print(json.dumps({"N": R["sample"]["N"], "N_by_status": R["sample"]["N_by_status"], "base_rates": R["sample"]["base_rate_outcomes"], "K_50": R["K"]["50km"]}, indent=1))
    print(json.dumps(GATE, indent=1))
    print(json.dumps(V, indent=1))
    if not failed:
        print(json.dumps(R["estimate"], indent=1))
    print("written", OUT)


if __name__ == "__main__":
    main()
