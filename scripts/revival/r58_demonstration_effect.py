"""R58: did 2022 lottery winners pull their neighbours along? Executes results/revival/R58_DEMONSTRATION_EFFECT_PLAN.md as written.

Run:  python3 -I scripts/revival/r58_demonstration_effect.py
Output: results/revival/r58_demonstration_effect.json

Order: (1) district table, (2) exposure, (3) 2,000 re-draws, (4) GATE (balance, variation, precision), (5) estimate ONLY if the gate
passes, (6) verification. Step 5 code is never reached when the gate fails: no outcome is regressed on the actual exposure before
the gate has passed. (Gate bar 3 uses outcome (a) regressed on RE-DRAWN exposure only.)

Reuses loaders from scripts/revival/r54_school_bus_lottery.py and r54b_school_bus_itt.py (imported; their main() is not run).
All joins on federal district (NCES LEA) ID, never names.
"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[2]


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / fn)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


r54 = _load("r54", "r54_school_bus_lottery.py")
r54b = _load("r54b", "r54b_school_bus_itt.py")
fe_ols, rnd = r54.fe_ols, r54.rnd

OUT = ROOT / "results" / "revival" / "r58_demonstration_effect.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
EDGE_XLSX = ZD / "nces" / "raw" / "xedge" / "EDGE_GEOCODE_PUBLICLEA_2122" / "EDGE_GEOCODE_PUBLICLEA_2122.xlsx"
SEED, NDRAW = 45, 2000
RADII = [50, 25, 100]
EARTH_KM = 6371.0088
R = {"plan": "results/revival/R58_DEMONSTRATION_EFFECT_PLAN.md", "run_date": "2026-12-05", "seed": SEED, "redraws": NDRAW, "radii_km": RADII}
NOTES = []
COVS = ["log_enrol", "loc_suburb", "loc_town", "loc_rural", "pov_rate", "pre_oct22"]
OUTCOMES = {"a": ("not2022_committed", "any electric bus committed (any stage: awarded, ordered, delivered, operating) not funded by the 2022 round"),
            "b": ("not2022_delivered_or_operating", "any bus delivered or operating not funded by the 2022 round"),
            "c": ("cat_strict_nonfederal_committed", "any strictly non-federal bus (bus-level category strict_nonfederal, R54b definition), committed stage")}


# --------------------------------------------------------------------------- helpers
def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance (km); lat1/lon1 column vector (n,1), lat2/lon2 row vector (1,m), degrees."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = p2 - p1; dl = np.radians(lon2) - np.radians(lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


class Demeaner:
    """Within-group demeaning for a fixed state coding."""
    def __init__(self, codes):
        self.codes = np.asarray(codes); n = len(self.codes); G = self.codes.max() + 1
        self.S = sp.csr_matrix((np.ones(n), (np.arange(n), self.codes)), shape=(n, G))
        self.cnt = np.asarray(self.S.sum(axis=0)).ravel()
        self.G = int((self.cnt > 0).sum())

    def __call__(self, X):
        X = np.asarray(X, float)
        if X.ndim == 1:
            return X - (self.S @ ((self.S.T @ X) / self.cnt))
        return X - self.S @ ((self.S.T @ X) / self.cnt[:, None])


def dist_summary(v):
    v = np.asarray(v, float)
    q = np.percentile(v, [1, 5, 25, 50, 75, 95, 99])
    return {"N": int(len(v)), "mean": rnd(v.mean()), "sd": rnd(v.std(ddof=1)), "min": rnd(v.min()), "p1": rnd(q[0]), "p5": rnd(q[1]), "p25": rnd(q[2]), "median": rnd(q[3]),
            "p75": rnd(q[4]), "p95": rnd(q[5]), "p99": rnd(q[6]), "max": rnd(v.max())}


def coefs(dm, y, e, X):
    """Coefficient on each column of X (N x D) in y ~ X_d + e + state FE (+ const), via Frisch-Waugh. Returns (b, n_degenerate)."""
    yt, et, Xt = dm(y), dm(e), dm(X)
    see = et @ et
    if see < 1e-12:
        return np.full(Xt.shape[1] if Xt.ndim == 2 else 1, np.nan), 1
    Xt = Xt.reshape(len(yt), -1)
    sxx = (Xt * Xt).sum(0); sxe = et @ Xt; sxy = yt @ Xt; sey = et @ yt
    den = sxx * see - sxe ** 2
    ok = den > 1e-9 * np.maximum(sxx * see, 1e-12)
    b = np.where(ok, (see * sxy - sxe * sey) / np.where(ok, den, 1), np.nan)
    return b, int((~ok).sum())


def joint_wald(dm, Z, e, X, k_extra):
    """Cluster-robust (CRV1, statsmodels-style correction) joint Wald chi2 that all coefficients on the columns of Z are zero in
    x_d ~ Z + e + state FE, for each column x_d of X (N x D). Clusters = states. Returns chi2 (D,)."""
    N, q = Z.shape
    et = dm(e); see = et @ et
    Zt = dm(Z); Zt = Zt - np.outer(et, (et @ Zt) / see)
    Xt = dm(X); Xt = Xt - np.outer(et, (et @ Xt) / see)
    Ai = np.linalg.inv(Zt.T @ Zt)
    B = Ai @ (Zt.T @ Xt)                      # q x D
    E = Xt - Zt @ B                           # N x D
    codes = dm.codes; D = Xt.shape[1]
    meat = np.zeros((D, q, q))
    for c in np.unique(codes):
        ix = np.where(codes == c)[0]
        S = Zt[ix].T @ E[ix]                  # q x D
        meat += np.einsum("id,jd->dij", S, S)
    G = dm.G
    corr = (G / (G - 1)) * ((N - 1) / (N - k_extra))
    V = np.einsum("ij,djk,kl->dil", Ai, meat, Ai) * corr
    chi2 = np.einsum("id,di->d", B, np.linalg.solve(V, B.T[:, :, None])[:, :, 0])
    return chi2


# =========================================================================== main
def main():
    global R
    # ------------------------------------------------------------------ inputs (R54 / R54b loaders)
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
    latest = int(buses.max_q.max()); latest_q = f"{latest // 4} Q{latest % 4 + 1}"
    R["wri"] = {"version": "WRI v10 (June 2026)", "latest_stage_quarter_recorded": latest_q, "district_sheet_rows_with_id": int(len(sheet_ids))}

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

    # ------------------------------------------------------------------ EDGE coordinates (NCES EDGE public LEA geocodes 2021-22)
    edge = pd.read_excel(EDGE_XLSX, dtype={"LEAID": str})
    assert {"LAT", "LON", "STATE", "LEAID"} <= set(edge.columns) and edge.LEAID.is_unique and edge.LEAID.str.fullmatch(r"\d{7}").all()
    edge = edge.set_index("LEAID")
    assert edge.LAT.notna().all() and edge.LON.notna().all() and edge.LAT.between(-20, 72).all()
    R["edge"] = {"file": "NCES EDGE public LEA geocodes 2021-22 (EDGE_GEOCODE_PUBLICLEA_2122.xlsx), columns LAT/LON", "rows": int(len(edge)), "rows_with_coordinates": int(edge.LAT.notna().sum()),
                 "what_the_point_is": "EDGE LEA geocode = location of the LEA (administrative office address), NOT a polygon centroid of the district boundary; boundary shapefiles were removed from disk. The plan says 'centroid'; this point is used instead.",
                 "no_geocoding_by_name": True}

    # ------------------------------------------------------------------ (1) district table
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
    # same precedence as R54b (WRI sheet state, waitlist PDF state, crosswalk state, CCD state); EDGE state before CCD for non-applicants
    T["state"] = T.wri_state.fillna(T.pdf_state).fillna(T.cw_state).fillna(T.edge_state).fillna(T.ccd_state)
    R["state_checks"] = {"ids_without_state": int(T.state.isna().sum()),
                         "edge_state_vs_used_state_mismatch": int(((T.edge_state.notna()) & (T.edge_state != T.state)).sum())}
    T["status"] = "not_applied"
    T.loc[T.index.isin(set(w22.id)), "status"] = "waitlisted"
    T.loc[T.index.isin(set(matched.key)), "status"] = "selectee"
    T["prior_list"] = pd.Series(pmap).reindex(T.index).fillna(False).astype(bool)         # agency's May-2022 prioritised list
    wprior = w22.set_index("id").prior; cprior = matched.set_index("key").prior
    T["prior_group"] = np.where(T.status == "waitlisted", wprior.reindex(T.index), np.where(T.status == "selectee", cprior.reindex(T.index), np.nan))   # applicants only
    T["prior_group"] = T.prior_group.astype(float)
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

    # applicants and samples
    app = T[T.status.isin(["selectee", "waitlisted"])]
    R["applicants"] = {"selectees_matched": int((app.status == "selectee").sum()), "waitlisted": int((app.status == "waitlisted").sum()),
                       "applicants_without_coordinates": int((~app.has_coords).sum()),
                       "applicants_without_coordinates_by_status": app[~app.has_coords].status.value_counts().to_dict(),
                       "selectees_without_coordinates": int(((app.status == "selectee") & ~app.has_coords).sum()),
                       "applicants_without_state": int(app.state.isna().sum()),
                       "excluded_selectees_ambiguous_or_no_id_not_in_exposure": 6}
    base = T[T.has_coords & T.state.notna()]
    prim = base[(base.status == "waitlisted") & (base.prior_group == 1) & base.in_sheet]
    seco = base[(base.status == "waitlisted") & base.in_sheet]
    na = base[(base.status == "not_applied") & base.in_sheet & ~base.has_2022_round_bus & ~base.ambiguous_candidate]
    R["samples_definition"] = {
        "primary": "prioritised (waitlist flag) 2022 losers = waitlisted districts, in WRI district sheet, with coordinates and state (the 7 later pulled from the waitlist stay losers, as in R54b)",
        "secondary": "all 2022 losers (waitlisted, any priority flag), same filters",
        "tertiary": "districts (every NCES LEA in EDGE, any LEA type) that are in the WRI district sheet, have coordinates, did not apply (not selectee, not waitlisted), and are not (i) holders of a 2022-round bus in WRI (they must have applied) nor (ii) a candidate ID of the 6 unmatched/ambiguous selectees (applicant status unknown). Exclusions counted below.",
        "outcome_stage": OUTCOMES}
    R["sample_sizes"] = {
        "primary": {"N": int(len(prim)), "states": int(prim.state.nunique()), "dropped_no_coords_or_sheet": int(((T.status == "waitlisted") & (T.prior_group == 1)).sum() - len(prim))},
        "secondary": {"N": int(len(seco)), "states": int(seco.state.nunique()), "dropped_no_coords_or_sheet": int((T.status == "waitlisted").sum() - len(seco))},
        "tertiary": {"N": int(len(na)), "states": int(na.state.nunique()),
                     "edge_districts_in_sheet_with_coords_not_applied": int(((base.status == "not_applied") & base.in_sheet).sum()),
                     "excluded_as_2022_round_bus_holders_not_on_either_list": int(((base.status == "not_applied") & base.in_sheet & base.has_2022_round_bus).sum()),
                     "excluded_as_ambiguous_candidates": int(((base.status == "not_applied") & base.in_sheet & base.ambiguous_candidate).sum()),
                     "lea_type_counts": na.lea_type.value_counts().to_dict(),
                     "districts_with_coordinates_not_in_wri_sheet_(outcome_missing_excluded)": int(((base.status == "not_applied") & ~base.in_sheet).sum())},
        "district_table_rows": int(len(T)), "district_table_rows_with_coordinates": int(T.has_coords.sum()),
        "district_table_status": T.status.value_counts().to_dict()}

    # ------------------------------------------------------------------ (2) exposure: applicants' coordinates and sparse neighbour matrices
    appl = T[T.status.isin(["selectee", "waitlisted"])].copy()
    A_ids = list(appl.index); A_pos = {i: n for n, i in enumerate(A_ids)}
    A_lat = appl.lat.values.astype(float); A_lon = appl.lon.values.astype(float)
    A_ok = ~(np.isnan(A_lat) | np.isnan(A_lon))
    units = base[base.index.isin(set(prim.index) | set(seco.index) | set(na.index))].index
    U = T.loc[units]
    uid = list(U.index); U_ok = np.ones(len(U), bool)
    nbr = {r: [] for r in RADII}; rows, cols, dists = [], [], []
    ulat = U.lat.values[:, None]; ulon = U.lon.values[:, None]
    aidx = np.where(A_ok)[0]
    for s in range(0, len(U), 2000):
        d = haversine_km(ulat[s:s + 2000], ulon[s:s + 2000], A_lat[aidx][None, :], A_lon[aidx][None, :])
        r_, c_ = np.where(d <= max(RADII))
        rows.append(r_ + s); cols.append(aidx[c_]); dists.append(d[r_, c_])
    rows = np.concatenate(rows); cols = np.concatenate(cols); dists = np.concatenate(dists)
    selfmask = np.array([uid[r] == A_ids[c] for r, c in zip(rows, cols)])    # self is never a neighbour
    rows, cols, dists = rows[~selfmask], cols[~selfmask], dists[~selfmask]
    Amat = {r: sp.csr_matrix((np.ones((dists <= r).sum(), dtype=np.float64), (rows[dists <= r], cols[dists <= r])), shape=(len(U), len(A_ids))) for r in RADII}
    W_act = (appl.status == "selectee").astype(float).values
    X_act = {r: Amat[r] @ W_act for r in RADII}

    # ------------------------------------------------------------------ (3) re-draws: within state x priority group, same number of selectees
    rng = np.random.default_rng(SEED)
    grp = appl.state.astype(str) + "|" + appl.prior_group.map({1.0: "P", 0.0: "N"}).fillna("?")
    assert not grp.str.endswith("?").any()
    Wd = np.zeros((NDRAW, len(A_ids)), dtype=np.float64)
    gstats = {}
    for gname, ix in sorted(grp.groupby(grp).indices.items()):
        n = len(ix); k = int(W_act[ix].sum())
        if k > 0 and k < n:
            rk = np.argsort(rng.random((NDRAW, n)), axis=1)[:, :k]
            sub = np.zeros((NDRAW, n)); np.put_along_axis(sub, rk, 1.0, axis=1); Wd[:, ix] = sub
        elif k == n:
            Wd[:, ix] = 1.0
        gstats[gname] = (n, k)
    # sanity: per-group winner count in every draw equals the actual number
    ok_counts = all(np.all(Wd[:, ix].sum(1) == W_act[ix].sum()) for ix in grp.groupby(grp).indices.values())
    R["redraw_design"] = {"groups_state_x_priority": len(gstats), "pool_total": int(len(A_ids)), "winners_per_draw_total": int(W_act.sum()),
                          "every_draw_reproduces_winners_per_group": bool(ok_counts),
                          "groups_with_variation_k_between_0_and_n": int(sum(1 for n, k in gstats.values() if 0 < k < n)),
                          "pool": "all matched selectees (385) + all waitlisted applicants (1,546); group = state x agency-prioritised flag (waitlist flag for waitlisted, crosswalk/May-2022-list flag for selectees)",
                          "unit_sets_fixed_note": "Units keep their ACTUAL status (primary = actual prioritised losers). In a re-draw a losing unit may be drawn as a winner; this is ignored for the unit itself: exposure of unit i = re-drawn winners among OTHER applicants within the radius (self excluded)."}
    assert ok_counts

    Xd = {r: (Amat[r] @ Wd.T) for r in RADII}                       # units x draws
    E = {r: Xd[r].mean(axis=1) for r in RADII}                      # expected exposure = mean over re-draws
    RC = {r: X_act[r] - E[r] for r in RADII}                        # recentred
    pos = {i: n for n, i in enumerate(uid)}
    S_idx = {"primary": np.array([pos[i] for i in prim.index]), "secondary": np.array([pos[i] for i in seco.index]), "tertiary": np.array([pos[i] for i in na.index])}
    SAMP = {"primary": prim, "secondary": seco, "tertiary": na}

    expo = {}
    for nm, ix in S_idx.items():
        expo[nm] = {f"{r}km": {"actual": dist_summary(X_act[r][ix]), "expected": dist_summary(E[r][ix]), "recentred": dist_summary(RC[r][ix])} for r in RADII}
    R["exposure_distribution"] = expo

    dms = {nm: Demeaner(pd.factorize(SAMP[nm].state)[0]) for nm in SAMP}

    # ------------------------------------------------------------------ (4) GATE
    GATE = {}
    # --- (1) balance in the primary sample (covariates only; no outcome touched)
    pc = prim.dropna(subset=COVS)
    ixp = np.array([pos[i] for i in pc.index])
    dmb = Demeaner(pd.factorize(pc.state)[0])
    Zc = pc[COVS].values.astype(float)
    x_a, e_a = X_act[50][ixp], E[50][ixp]
    Xd_b = Xd[50][ixp, :]
    n_states_b = pc.state.nunique()
    k_full = len(COVS) + 1 + 1 + (n_states_b - 1)          # covariates + e + const + state dummies
    chi_act = joint_wald(dmb, Zc, e_a, x_a[:, None], k_full)[0]
    chi_d = joint_wald(dmb, Zc, e_a, Xd_b, k_full)
    p_joint_rand = (1 + np.sum(chi_d >= chi_act - 1e-9)) / (NDRAW + 1)
    # statsmodels twin of the actual joint statistic
    m, kk, g = fe_ols(x_a, pd.DataFrame(np.column_stack([Zc, e_a]), columns=COVS + ["e"]), pc.state.values)
    Rm = np.zeros((len(COVS), len(m.params))); Rm[:, 1:1 + len(COVS)] = np.eye(len(COVS))
    wt = m.wald_test(Rm, use_f=True, scalar=True)
    twin_ok = bool(abs(chi_act / len(COVS) - float(wt.statistic)) < 1e-6)
    per_var = {}
    for c in COVS:
        yv = pc[c].values.astype(float)
        m1, _, _ = fe_ols(yv, pd.DataFrame({"x": x_a, "e": e_a}), pc.state.values)
        bd, nd = coefs(dmb, yv, e_a, Xd_b)
        b_fwl, _ = coefs(dmb, yv, e_a, x_a[:, None])
        per_var[c] = {"coef_on_actual_exposure": rnd(m1.params[1], 5), "se_state_clustered": rnd(m1.bse[1], 5), "p_cluster": rnd(m1.pvalues[1]),
                      "randomisation_p": rnd(np.mean(np.abs(bd) >= abs(b_fwl[0]) - 1e-12)), "fwl_equals_ols": bool(abs(b_fwl[0] - m1.params[1]) < 1e-8)}
    GATE["balance"] = {
        "bar": "joint randomisation p > 0.10", "sample": "primary", "radius_km": 50, "N_complete_cases": int(len(pc)), "dropped_for_missing_covariate": int(len(prim) - len(pc)), "states": int(n_states_b),
        "joint_statistic": "state-clustered Wald chi2 that the six pre-lottery variables jointly predict ACTUAL exposure in: exposure ~ log enrolment + suburb + town + rural (city omitted) + child poverty + buses committed before Oct 2022 + expected exposure + state FE; the same statistic recomputed on each re-drawn exposure",
        "chi2_actual": rnd(chi_act), "F_actual": rnd(chi_act / len(COVS)), "statsmodels_F_matches": twin_ok,
        "p_cluster_wald_F": rnd(float(wt.pvalue)),
        "redraw_chi2_mean": rnd(chi_d.mean()), "redraw_chi2_p95": rnd(np.percentile(chi_d, 95)),
        "randomisation_p": rnd(p_joint_rand, 4), "randomisation_p_plain_share": rnd(np.mean(chi_d >= chi_act - 1e-9), 4),
        "per_variable_regression_of_covariate_on_actual_exposure_controlling_expected_exposure_and_state_FE": per_var,
        "holds": bool(p_joint_rand > 0.10)}
    # --- (2) variation
    sd_rc = float(RC[50][S_idx["primary"]].std(ddof=1))
    GATE["variation"] = {"bar": "SD of recentred exposure in the primary sample >= 0.5 winners (50 km)", "sd": rnd(sd_rc), "sd_population_ddof0": rnd(RC[50][S_idx["primary"]].std(ddof=0)), "holds": bool(sd_rc >= 0.5)}
    # --- (3) precision: outcome (a), re-drawn exposure, 50 km, primary and secondary
    prec = {}
    for nm in ["primary", "secondary"]:
        ix = S_idx[nm]; dm = dms[nm]
        y = SAMP[nm].y_a.values
        bd, nd = coefs(dm, y, E[50][ix], Xd[50][ix, :])
        pp = 100 * bd[np.isfinite(bd)]
        lo, hi = np.percentile(pp, [2.5, 97.5])
        prec[nm] = {"N": int(len(ix)), "outcome_a_mean": rnd(y.mean()), "redraw_coef_pp_per_winner": {"mean": rnd(pp.mean()), "sd": rnd(pp.std(ddof=1)), "p2.5": rnd(lo), "p97.5": rnd(hi)},
                    "half_width_pp": rnd((hi - lo) / 2), "degenerate_draws": int(nd), "holds": bool((hi - lo) / 2 <= 3.0)}
    GATE["precision"] = {"bar": "2.5-97.5 percentile half-width of the re-draw coefficient for outcome (a) <= 3 percentage points per additional nearby winner in the primary OR the secondary sample (50 km)",
                         **prec, "holds": bool(prec["primary"]["holds"] or prec["secondary"]["holds"])}
    failed = [n for n, key in [(1, "balance"), (2, "variation"), (3, "precision")] if not GATE[key]["holds"]]
    verdict = "GATE PASSES" if not failed else "GATE FAILS (" + ", ".join(f"bar {n}" for n in failed) + ")"
    GATE["verdict"] = verdict
    R = {"gate_verdict": verdict, **{k: v for k, v in R.items()}}
    R["gate"] = GATE

    # ------------------------------------------------------------------ (5) ESTIMATE only if the gate passes
    if not failed:
        EST = {}
        for r in RADII:
            for nm in ["primary", "secondary", "tertiary"]:
                ix = S_idx[nm]; dm = dms[nm]; S = SAMP[nm]
                for k in OUTCOMES:
                    y = S[f"y_{k}"].values
                    b, _ = coefs(dm, y, E[r][ix], X_act[r][ix][:, None])
                    bd, nd = coefs(dm, y, E[r][ix], Xd[r][ix, :])
                    bdv = 100 * bd[np.isfinite(bd)]; b100 = 100 * b[0]
                    lo, hi = np.percentile(bdv, [2.5, 97.5])
                    EST[f"{nm}|{k}|{r}km"] = {"N": int(len(ix)), "outcome_mean": rnd(y.mean()), "estimate_pp_per_additional_nearby_winner": rnd(b100, 4),
                                              "randomisation_p": rnd(np.mean(np.abs(bdv) >= abs(b100) - 1e-9), 4),
                                              "redraw_interval_p2.5_p97.5_pp": [rnd(lo, 4), rnd(hi, 4)], "redraw_sd_pp": rnd(bdv.std(ddof=1), 4), "degenerate_draws": int(nd)}
        R["estimate"] = {"label": "primary sample, 50 km, is the plan's headline; 25 and 100 km are secondary", "units": "percentage points per additional nearby 2022 selectee (outcomes are 0/1)", "table": EST}

    # ------------------------------------------------------------------ (6) verification
    V = {}
    # (a) exposure hand-check for three primary-sample districts: independent scalar haversine over every selectee
    rs = np.random.default_rng(SEED)
    sel_all = T[T.status == "selectee"]
    elig = [i for i in prim.index if X_act[50][pos[i]] >= 1]
    chosen = list(rs.choice(elig, size=2, replace=False)) + [prim.index[int(np.argmax(X_act[50][S_idx["primary"]]))]]
    hand = []
    for i in chosen:
        la, lo_ = float(T.loc[i, "lat"]), float(T.loc[i, "lon"])
        nb = []
        for j, r_ in sel_all.iterrows():
            if j == i or not (r_.has_coords):
                continue
            p1, p2 = math.radians(la), math.radians(r_.lat)
            a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(r_.lon - lo_) / 2) ** 2
            d = 2 * 6371.0088 * math.asin(math.sqrt(a))
            if d <= 100:
                nb.append((j, rnd(d, 2)))
        nb.sort(key=lambda t: t[1])
        hand.append({"district": i, "state": T.loc[i, "state"], "lat_lon": [rnd(la, 5), rnd(lo_, 5)],
                     "selectees_within_25km": [t for t in nb if t[1] <= 25], "selectees_within_50km": [t for t in nb if t[1] <= 50], "n_within_100km": len(nb),
                     "hand_count_25_50_100": [sum(t[1] <= 25 for t in nb), sum(t[1] <= 50 for t in nb), len(nb)],
                     "script_count_25_50_100": [int(X_act[25][pos[i]]), int(X_act[50][pos[i]]), int(X_act[100][pos[i]])],
                     "match": [sum(t[1] <= 25 for t in nb), sum(t[1] <= 50 for t in nb), len(nb)] == [int(X_act[25][pos[i]]), int(X_act[50][pos[i]]), int(X_act[100][pos[i]])]})
    V["exposure_hand_check_three_districts"] = hand
    assert all(h["match"] for h in hand)
    # exposure-wide independent check on 300 random units, all radii
    smp = rs.choice(len(uid), size=300, replace=False)
    sel_ix = np.where(W_act == 1)[0]
    bad_n = 0
    for u in smp:
        for r in RADII:
            d = haversine_km(U.lat.values[u:u + 1, None], U.lon.values[u:u + 1, None], A_lat[sel_ix][None, :], A_lon[sel_ix][None, :])[0]
            ok = A_ok[sel_ix] & ~np.array([A_ids[j] == uid[u] for j in sel_ix])
            if int(((d <= r) & ok).sum()) != int(X_act[r][u]):
                bad_n += 1
    V["exposure_dense_recomputation_300_random_units_x_3_radii_mismatches"] = bad_n
    # (b) re-draws reproduce winners per state x priority group
    V["redraw_winners_per_group"] = {"all_2000_draws_all_groups_match_actual": bool(ok_counts), "total_winners_per_draw_min_max": [int(Wd.sum(1).min()), int(Wd.sum(1).max())], "actual_total": int(W_act.sum()),
                                     "example_groups_(state|P=prioritised,N=not)_[pool,selected]": {g: list(v) for g, v in list(sorted(gstats.items(), key=lambda t: -t[1][0]))[:5]},
                                     "mean_over_draws_of_expected_total_equals_actual": rnd(Wd.sum(1).mean())}
    # (c) noise outcome: coefficient on actual exposure about zero
    noise = {}
    for nm in ["primary", "secondary", "tertiary"]:
        ix = S_idx[nm]; dm = dms[nm]; n_ = len(ix)
        Y = np.random.default_rng(SEED + 1).standard_normal((n_, 500))
        yt = dm(Y); et = dm(E[50][ix]); xt = dm(X_act[50][ix]); see, sxx, sxe = et @ et, xt @ xt, et @ xt
        sxy = xt @ yt; sey = et @ yt
        bn = (see * sxy - sxe * sey) / (sxx * see - sxe ** 2)
        m2, _, _ = fe_ols(Y[:, 0], pd.DataFrame({"x": X_act[50][ix], "e": E[50][ix]}), SAMP[nm].state.values)
        noise[nm] = {"n_noise_vectors": 500, "mean_coef": rnd(bn.mean(), 5), "sd_coef_across_noise_vectors": rnd(bn.std(ddof=1), 5), "mean_over_sd_x_sqrt_500": rnd(bn.mean() / (bn.std(ddof=1) / math.sqrt(500)), 3),
                     "share_noise_vectors_|coef|_>_1.96_sd": rnd(np.mean(np.abs(bn) > 1.96 * bn.std(ddof=1)), 3), "fwl_equals_statsmodels_first_vector": bool(abs(bn[0] - m2.params[1]) < 1e-8)}
    V["noise_outcome_coefficient_on_actual_exposure_50km"] = noise
    R["verification"] = V
    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Location = NCES EDGE LEA geocode (administrative office point), not a boundary centroid; BIE-ID applicants have no EDGE coordinates and are dropped from samples and exposure (counted in 'applicants').",
        "Exposure counts the 385 selectees matched to a district ID (all, withdrawn or not); the 6 ambiguous/unmatched selectees are in neither exposure nor the draws; 2022-round bus holders in WRI that are on neither list are not counted as selectees in exposure.",
        "Outcome (c) stage not specified in the plan; committed stage used (any bus, any status Awarded/Ordered/Delivered/Operating), same stage as (a).",
        "Re-draw approximates the agency's stepwise procedure (stated in the plan); unit sets fixed at actual status; self never counted as neighbour.",
        "Re-draw 'expected exposure' is the mean over the same 2,000 re-draws used for inference. Randomisation p = share of re-draw coefficients with |b| >= |actual|; balance randomisation p uses (1 + #>=)/(N + 1), the plain share is also stored.",
        "Balance joint statistic is my choice of a single joint statistic (clustered Wald of exposure on the six pre-lottery variables); the plan does not name one.",
        "Primary/secondary samples include all states (state FE absorb states without variation); no 'informative state' filter."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print(verdict)
    print("written", OUT)


if __name__ == "__main__":
    main()
