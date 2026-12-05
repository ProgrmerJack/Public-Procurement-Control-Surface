"""R49b street-lighting estimation (post-2021 outcomes), run exactly as fixed in the "Amendment before estimation" of
results/revival/R49_STREET_LIGHT_PLAN.md, section "Order and outputs, fixed".

Order: (1) first stage; (2) switch-off 2022-07..2023-12; (3) monthly radiance event study; (4) persistence; (5) fake line
(band 20-49 vs 10-19); (6) local version around c* (band, and continuous predicted probability).
Plus a verification block (frame counts, gate reproduction, boundary and wrong-input checks, second-way re-derivations).

The data loading and frame construction are the gate's own: `load_all()` of scripts/revival/r49_street_light_gate.py is imported
and called unchanged (it returns the OFGL/Sirene/BANATIC/DGFiP frame with Cerema fields masked at 2021-12). The full, unmasked
Cerema file (all dates, radiance 2022-01..2025-12) is then loaded here and merged on INSEE code. DGFiP 60612 is extended to
2018 and 2022-2023 with the gate's own convention (principal budget cbudg=1, net debit, joined on SIREN, absent row = 0).

Output: results/revival/r49b_street_light_estimate.json
Run:    python3 scripts/revival/r49b_street_light_estimate.py
"""
import os, re, json, sys, time, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ZDATA = Path(os.environ.get("ZDATA", "/home/user/zdata")) / "fr_lighting"
OUT = ROOT / "results" / "revival" / "r49b_street_light_estimate.json"
GATE_JSON = ROOT / "results" / "revival" / "r49_street_light_gate.json"

_spec = importlib.util.spec_from_file_location("r49_gate", ROOT / "scripts" / "revival" / "r49_street_light_gate.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

SEED = G.SEED          # 45
NDRAW = G.NDRAW        # 1000
T0Y = 2014
NMONTH = 144
ALL_RAD = [f"f{y}_{m:02d}" for y in range(2014, 2026) for m in range(1, 13)]
MONTH_YEAR = np.repeat(np.arange(2014, 2026), 12)


def midx(s):
    y, m = s.split("-")
    return (int(y) - T0Y) * 12 + int(m) - 1


IDX_2022_01 = midx("2022-01")      # 96
IDX_2022_07 = midx("2022-07")      # 102
IDX_2023_12 = midx("2023-12")      # 119
IDX_2024_12 = midx("2024-12")      # 131
IDX_2025_12 = midx("2025-12")      # 143
HALVES = {"2022H2": (midx("2022-07"), midx("2022-12")), "2023H1": (midx("2023-01"), midx("2023-06")),
          "2023H2": (midx("2023-07"), midx("2023-12"))}
POST_START = midx("2022-09")       # 104
POST_END = IDX_2023_12             # 119


# ----------------------------------------------------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------------------------------------------------
def parse_dates_all(v):
    """All month indices in a Cerema date-list string (blank -> empty). Strict 'YYYY-MM', comma separated."""
    if v is None or str(v).strip() == "":
        return ()
    out = []
    for p in re.split(r"[,;]", str(v)):
        p = p.strip()
        if not p:
            continue
        if not re.match(r"^\d{4}-\d{2}$", p):
            raise ValueError(f"bad date token {p!r}")
        i = midx(p)
        if not (0 <= i < NMONTH):
            raise ValueError(f"date outside 2014-01..2025-12: {p}")
        out.append(i)
    return tuple(sorted(out))


def load_cerema_full():
    raw = json.load(open(ZDATA / "cerema" / "cerema_communes_attrs.json"))
    rows = []
    for r in raw:
        rec = {"code_insee_full": r["code_insee"], "cls_full": r["changes_ep"],
               "ext_all": parse_dates_all(r["d_extinct"]), "renov_all": parse_dates_all(r["d_renov"]),
               "aband_all": parse_dates_all(r["d_abandon"]), "extens_all": parse_dates_all(r["d_extens"])}
        for y in range(2022, 2026):
            for m in range(1, 13):
                rec[f"f{y}_{m:02d}"] = r.get(f"f{y}_{m:02d}")
        rows.append(rec)
    del raw
    df = pd.DataFrame(rows)
    assert df.code_insee_full.is_unique
    return df


def load_dgfip_years(base, years=(2018, 2019, 2020, 2021, 2022, 2023)):
    """Same construction as the gate (principal budget cbudg=1, net debit obnetdeb-obnetcre, join on SIREN), for each year.
    Adds p60612_{y} (principal) and has_row_{y}; absent row -> 0 (the gate's convention), has_row records absence."""
    out = base[["siren"]].copy()
    cov = {}
    for y in years:
        d = pd.read_csv(ZDATA / "dgfip_balances" / f"balances_communes_{y}_compte60612.csv", sep=";", dtype=str, encoding="utf-8-sig")
        d = d.dropna(subset=["siren"])
        d["net"] = pd.to_numeric(d.obnetdeb) - pd.to_numeric(d.obnetcre)
        pr = d[d.cbudg == "1"]
        assert pr.siren.is_unique
        m = out.merge(pr[["siren", "net"]].rename(columns={"net": f"p60612_{y}"}), on="siren", how="left", validate="1:1")
        out[f"has_row_{y}"] = m[f"p60612_{y}"].notna().to_numpy()
        out[f"p60612_{y}"] = m[f"p60612_{y}"].fillna(0.0).to_numpy()
        cov[y] = {"rows_file": int(len(d)), "rows_principal": int(len(pr))}
    return out.drop(columns="siren"), cov


# ----------------------------------------------------------------------------------------------------------------------
# estimators
# ----------------------------------------------------------------------------------------------------------------------
def fe_contrast(y, x, dep, binary=True, seed=SEED, ndraw=NDRAW):
    """OLS of y on x with department fixed effects; CR1 SE clustered by department (G/(G-1), as the gate); randomisation
    inference permuting x within department (ndraw draws). Same algebra as the gate's binary_fe_contrast, extended to a
    continuous x. Raises on shape mismatch, non-finite input, or non-0/1 x when binary=True."""
    y = np.asarray(y, float)
    x = np.asarray(x, float)
    dep = np.asarray(dep)
    if y.ndim != 1 or x.shape != y.shape or dep.shape != y.shape:
        raise ValueError("y, x, dep must be 1-d and of equal length")
    if not (np.isfinite(y).all() and np.isfinite(x).all()):
        raise ValueError("non-finite values in y or x")
    if binary and not np.isin(x, (0.0, 1.0)).all():
        raise ValueError("binary=True but x is not 0/1")
    g, Gn = G.group_codes(dep)
    cnt = np.bincount(g, minlength=Gn).astype(float)
    xbar = np.bincount(g, x, minlength=Gn) / cnt
    ybar = np.bincount(g, y, minlength=Gn) / cnt
    xt = x - xbar[g]
    yt = y - ybar[g]
    S = xt @ xt
    if S <= 0:
        raise ValueError("no within-department variation in x")
    beta = float(xt @ yt / S)
    e = yt - beta * xt
    U = np.bincount(g, xt * e, minlength=Gn)
    se = float(np.sqrt(Gn / (Gn - 1) * (U ** 2).sum()) / S)
    perm = G.perm_within_factory(g)
    rng = np.random.default_rng(seed)
    draws = np.empty(ndraw)
    for b in range(ndraw):
        xp = perm(x, rng) - xbar[g]
        draws[b] = (xp @ yt) / (xp @ xp)
    res = {"n": int(len(y)), "n_departments": int(Gn),
           "n_departments_with_variation": int((np.bincount(g, np.abs(xt) > 1e-12, minlength=Gn) > 0).sum()),
           "estimate": beta, "se_cluster_dept": se, "cr1_half_width_1.96se": 1.96 * se}
    if binary:
        res.update({"n_treated": int(x.sum()), "n_control": int((1 - x).sum()),
                    "mean_y_control": float(y[x == 0].mean()), "mean_y_treated": float(y[x == 1].mean())})
    else:
        res.update({"mean_y": float(y.mean()), "mean_x": float(x.mean()), "sd_x": float(x.std()),
                    "x_p10": float(np.percentile(x, 10)), "x_p90": float(np.percentile(x, 90)),
                    "mean_y_x_below_median": float(y[x <= np.median(x)].mean()), "mean_y_x_above_median": float(y[x > np.median(x)].mean())})
    res.update(G.ri_summary(beta, draws))
    return res


def add_pp(r):
    """Add percentage-point copies (x100) for 0/1 outcomes."""
    for k in ("estimate", "se_cluster_dept", "cr1_half_width_1.96se", "ri_p2.5", "ri_p97.5", "ri_half_width", "mean_y_control",
              "mean_y_treated"):
        if k in r:
            r[k + "_pp"] = r[k] * 100
    return r


def twfe_prep(Y, dep):
    """Commune FE + department-by-month FE, closed form for a balanced panel with communes nested in departments."""
    Y = np.asarray(Y, float)
    if Y.ndim != 2 or not np.isfinite(Y).all():
        raise ValueError("Y must be a finite 2-d balanced panel")
    g, Gn = G.group_codes(dep)
    cnt = np.bincount(g, minlength=Gn).astype(float)
    M = np.zeros((Gn, Y.shape[1]))
    np.add.at(M, g, Y)
    M /= cnt[:, None]
    Yt = Y - Y.mean(1, keepdims=True) - M[g] + M.mean(1)[g][:, None]
    return g, Gn, cnt, Yt


def event_study(Y, D, dep, specs, seed=SEED, ndraw=NDRAW):
    """Y n x T. specs: dict name -> (c, labels), c = T x K time regressors interacted with D_i. Commune and department-by-month FE
    (closed form), CR1 clustered by department, RI permuting D within department. Same algebra as the gate's event_study."""
    D = np.asarray(D, float)
    n, T = np.asarray(Y).shape
    if len(D) != n or len(dep) != n:
        raise ValueError("D/dep length differs from Y rows")
    g, Gn, cnt, Yt = twfe_prep(Y, dep)
    Dbar = np.bincount(g, D, minlength=Gn) / cnt
    Dt = D - Dbar[g]
    S = Dt @ Dt
    perm = G.perm_within_factory(g)
    out = {}
    for name, (c, labels) in specs.items():
        c = np.asarray(c, float)
        if c.shape[0] != T or c.shape[1] != len(labels):
            raise ValueError("time regressor matrix does not match T / labels")
        c = c - c.mean(0, keepdims=True)
        K = c.shape[1]
        C = c.T @ c
        Z = Yt @ c
        beta = np.linalg.solve(C, Dt @ Z) / S
        e = Yt - Dt[:, None] * (c @ beta)[None, :]
        u = Dt[:, None] * (e @ c)
        U = np.zeros((Gn, K))
        np.add.at(U, g, u)
        Ainv = np.linalg.inv(S * C)
        N = n * T
        V = Ainv @ (U.T @ U) @ Ainv * Gn / (Gn - 1) * (N - 1) / (N - K)
        se = np.sqrt(np.diag(V))
        rng = np.random.default_rng(seed)
        draws = np.empty((ndraw, K))
        for b in range(ndraw):
            Dpt = perm(D, rng) - Dbar[g]
            draws[b] = np.linalg.solve(C, Dpt @ Z) / (Dpt @ Dpt)
        out[name] = {}
        for k, lab in enumerate(labels):
            r = {"estimate": float(beta[k]), "se_cluster_dept": float(se[k])}
            r.update(G.ri_summary(beta[k], draws[:, k]))
            out[name][lab] = r
    out["n_communes"] = int(n)
    out["n_departments"] = int(Gn)
    out["n_treated"] = int(D.sum())
    out["n_control"] = int((1 - D).sum())
    return out


def yearly_spec(years_axis, ref_year, years):
    ys = [y for y in years if y != ref_year]
    return (np.stack([(years_axis == y).astype(float) for y in ys], 1), [str(y) for y in ys])


def post_spec(T, start, end):
    mo = np.arange(T)
    return (((mo >= start) & (mo <= end)).astype(float)[:, None], [f"post_{start}_{end}"])


def group_year_means(Y, D, years_axis):
    out = {}
    for yr in np.unique(years_axis):
        cols = years_axis == yr
        out[str(int(yr))] = {"control": float(Y[D == 0][:, cols].mean()), "treated": float(Y[D == 1][:, cols].mean())}
    return out


def radiance_panel(d, transform):
    X = d[ALL_RAD].astype(float).to_numpy()
    if transform == "log":
        ok = np.isfinite(X).all(1) & (X > 0).all(1)
        return ok, np.log(np.where(ok[:, None], X, 1.0))
    ok = np.isfinite(X).all(1)
    return ok, np.arcsinh(np.where(ok[:, None], X, 0.0))


def dark_state(ext, aband, t):
    """1 if, counting only events dated <= t, the last extinction/abandon event is an extinction (switched off and not resumed).
    Abandon dated in the same month as, or after, the last extinction counts as resumption."""
    e = [i for i in ext if i <= t]
    if not e:
        return 0
    le = max(e)
    a = [i for i in aband if i <= t and i >= le]
    return 0 if a else 1


# ----------------------------------------------------------------------------------------------------------------------
def main():
    t_start = time.time()
    R = {"script": "scripts/revival/r49b_street_light_estimate.py", "seed": SEED, "n_draws": NDRAW,
         "plan": "results/revival/R49_STREET_LIGHT_PLAN.md (Amendment before estimation, 'Order and outputs, fixed')",
         "conventions": {
             "contrast": "band 10-19 (treated=1) minus band 6-9; OLS with department fixed effects; SE CR1 clustered by department "
                         "(G/(G-1)); randomisation inference permutes the band label within department (1,000 draws, seed 45; "
                         "p = (1 + #{|draw| >= |estimate|}) / 1001, two-sided; half-width = (97.5th - 2.5th percentile)/2 of the draws)",
             "months": "index 0 = 2014-01 ... 143 = 2025-12",
             "windows": "switch-off window 2022-07..2023-12 (idx 102..119); radiance post 2022-09..2023-12 (idx 104..119); "
                        "half-years 2022H2, 2023H1, 2023H2",
             "first_stage_outcome": "(P60612_t - P60612_2021) / population, P60612 = net debit of account 60612, principal budget, "
                                    "EUR; population = OFGL 2021 ptot; absent row = 0 (gate convention)"}}
    # ---------------------------------------------------------------- load
    base, L = G.load_all()
    R["load_log"] = L
    cer = load_cerema_full()
    base = base.merge(cer, left_on="insee", right_on="code_insee_full", how="left", validate="1:1")
    assert base.in_cerema.equals(base.code_insee_full.notna())
    dg, dgcov = load_dgfip_years(base)
    base = pd.concat([base.reset_index(drop=True), dg.reset_index(drop=True)], axis=1)
    R["dgfip_files"] = dgcov
    # consistency of the gate's masked fields with the full ones, and of 60612 with the gate's
    ic = base[base.in_cerema]
    assert (ic.ext_idx == ic.ext_all.map(lambda t: tuple(i for i in t if i < IDX_2022_01))).all()
    for y in (2019, 2020, 2021):
        assert np.allclose(base[f"p60612_{y}"], base[f"e60612_{y}"]), y
    # ---------------------------------------------------------------- frame (the gate's)
    base["rec_le_2m"] = base.receipts <= 2e6
    in_b = base.band.isin(["6-9", "10-19"])
    frame = base[in_b & base.rec_le_2m & base.receipts.notna()].copy()
    samp = frame[frame.in_cerema & (frame.classifiable == True)].copy()  # noqa: E712
    cnt_frame = frame.band.value_counts().to_dict()
    cnt_samp = samp.band.value_counts().to_dict()
    assert cnt_frame == {"10-19": 5624, "6-9": 5153}, cnt_frame
    assert cnt_samp == {"10-19": 4507, "6-9": 3312}, cnt_samp
    assert (samp["pop"] > 0).all()
    print("frame (receipts<=2M):", cnt_frame, " classifiable:", cnt_samp)
    R["frame"] = {"definition": "Sirene band in {6-9,10-19}, OFGL 2021 consolidated operating receipts <= EUR 2,000,000, in Cerema file, "
                                "Cerema class != HT (the gate's frame, unchanged)",
                  "N_frame_by_band": cnt_frame, "N_classifiable_by_band": cnt_samp,
                  "departments_in_sample": int(samp.code_dep.nunique())}

    def first_stage_block(d, treat_band, label):
        """d: classifiable sample of two bands. Returns first-stage contrasts for 2021->2022 and 2021->2023, plus levels."""
        Dv = (d.band == treat_band).astype(float).to_numpy()
        dep = d.code_dep.to_numpy()
        pop = d["pop"].to_numpy(float)
        out = {"sample": label, "treated_band": treat_band}
        lev = {}
        for b in sorted(d.band.unique()):
            s = d[d.band == b]
            lev[b] = {}
            for y in range(2018, 2024):
                v = s[f"p60612_{y}"] / s["pop"]
                has = s[f"has_row_{y}"].astype(bool)
                lev[b][str(y)] = {"N": int(len(s)), "mean_eur_per_inh_absent_as_zero": float(v.mean()),
                                  "median_eur_per_inh_absent_as_zero": float(v.median()),
                                  "share_with_row": float(has.mean()),
                                  "mean_eur_per_inh_rows_present_only": float(v[has].mean()),
                                  "N_rows_present": int(has.sum())}
        out["levels_by_band_year"] = lev
        for hz in (2023, 2022):
            y = (d[f"p60612_{hz}"].to_numpy(float) - d["p60612_2021"].to_numpy(float)) / pop
            r = fe_contrast(y, Dv, dep)
            r["outcome"] = f"change in 60612 EUR per inhabitant, 2021 to {hz}, absent row = 0 (as specified)"
            r["median_y_control"] = float(np.median(y[Dv == 0]))
            r["median_y_treated"] = float(np.median(y[Dv == 1]))
            r["y_min"] = float(y.min())
            r["y_max"] = float(y.max())
            out[f"change_2021_to_{hz}"] = r
            # coverage diagnostic (data-quality, NOT the pre-specified outcome): only communes with a principal-budget row in both years
            both = (d["has_row_2021"].astype(bool) & d[f"has_row_{hz}"].astype(bool)).to_numpy()
            if both.sum() > 20 and len(np.unique(Dv[both])) == 2:
                r2 = fe_contrast(y[both], Dv[both], dep[both])
                r2["outcome"] = (f"DIAGNOSTIC ONLY (not the specified outcome): same change, communes with a 60612 row in both "
                                 f"2021 and {hz}")
                out[f"diagnostic_rows_in_both_2021_{hz}"] = r2
        return out

    def switch_off_block(d, treat_band, label, sample_note):
        """(2): among communes with no extinction date < 2022-01."""
        at = d.ext_all.map(lambda t: not any(i < IDX_2022_01 for i in t)).to_numpy()
        s = d[at]
        Dv = (s.band == treat_band).astype(float).to_numpy()
        dep = s.code_dep.to_numpy()
        out = {"sample": label, "treated_band": treat_band, "sample_rule": sample_note,
               "N_classifiable_in_frame": int(len(d)), "N_with_pre2022_extinction_excluded": int((~at).sum()),
               "N_at_risk_by_band": {b: int((s.band == b).sum()) for b in sorted(s.band.unique())}}
        ext = s.ext_all
        ren = s.renov_all

        def ind(col, lo, hi):
            return col.map(lambda t: any(lo <= i <= hi for i in t)).astype(float).to_numpy()
        out["extinction_2022-07_to_2023-12"] = add_pp(fe_contrast(ind(ext, IDX_2022_07, IDX_2023_12), Dv, dep))
        for h, (lo, hi) in HALVES.items():
            out[f"extinction_{h}"] = add_pp(fe_contrast(ind(ext, lo, hi), Dv, dep))
        out["partial_or_renovation_2022-07_to_2023-12"] = add_pp(fe_contrast(ind(ren, IDX_2022_07, IDX_2023_12), Dv, dep))
        for h, (lo, hi) in HALVES.items():
            out[f"partial_or_renovation_{h}"] = add_pp(fe_contrast(ind(ren, lo, hi), Dv, dep))
        return out, s

    # ================================================================ (1) FIRST STAGE
    t = time.time()
    fs = first_stage_block(samp, "10-19", "classifiable frame")
    R["step1_first_stage"] = fs
    c23 = fs["change_2021_to_2023"]
    fs_pass = bool(c23["estimate"] > 0 and c23["ri_two_sided_p"] < 0.05)
    R["step1_first_stage"]["decision_rule"] = {
        "rule": "2021-to-2023 contrast positive with randomisation p < 0.05",
        "estimate_eur_per_inh": c23["estimate"], "ri_two_sided_p": c23["ri_two_sided_p"], "passes": fs_pass,
        "label_for_steps_2_to_6": "(none)" if fs_pass else "descriptive only"}
    print("(1) first stage 2021->2023: %.4f (SE %.4f) RI p %.4f  PASSES=%s   [%.0fs]" % (
        c23["estimate"], c23["se_cluster_dept"], c23["ri_two_sided_p"], fs_pass, time.time() - t))
    c22 = fs["change_2021_to_2022"]
    print("    2021->2022: %.4f (SE %.4f) RI p %.4f" % (c22["estimate"], c22["se_cluster_dept"], c22["ri_two_sided_p"]))
    label26 = "" if fs_pass else "DESCRIPTIVE ONLY (first stage fails)"

    # ================================================================ (2) SWITCH-OFF
    t = time.time()
    so, samp_at = switch_off_block(samp, "10-19", "classifiable frame", "classifiable frame communes with no extinction date before 2022-01")
    R["step2_switch_off"] = so
    R["step2_switch_off"]["label"] = label26
    r = so["extinction_2022-07_to_2023-12"]
    print("(2) switch-off 2022-07..2023-12: %.3f pp (SE %.3f) RI p %.4f; means %.2f%% / %.2f%%  [%.0fs]" % (
        r["estimate_pp"], r["se_cluster_dept"] * 100, r["ri_two_sided_p"], r["mean_y_control_pp"], r["mean_y_treated_pp"], time.time() - t))

    # ================================================================ (3) RADIANCE EVENT STUDY
    t = time.time()
    ok_log, Ylog = radiance_panel(samp, "log")
    ok_as, Yas = radiance_panel(samp, "asinh")
    R["step3_radiance_event_study"] = {
        "spec": ("monthly radiance 2014-01..2025-12 (144 months), commune FE + department-by-month FE, band 10-19 x calendar-year "
                 "dummies relative to 2021 (2021 = 0 by construction), SE clustered by department, RI permutes band within "
                 "department. Post coefficient = band 10-19 x indicator(2022-09..2023-12) in a separate regression. Reading A "
                 "(literal): all 144 months, months outside the window (incl. 2024-2025) form the comparison. Reading B: months "
                 "restricted to 2014-01..2023-12. Coefficients in log (or arcsinh) points."),
        "label": label26}
    for tag, ok, Y, d_ in (("log_radiance", ok_log, Ylog, samp), ("arcsinh_radiance", ok_as, Yas, samp)):
        dd = d_[ok]
        D = (dd.band == "10-19").astype(float).to_numpy()
        dep = dd.code_dep.to_numpy()
        Yk = Y[ok]
        specs_full = {"yearly_ref_2021": yearly_spec(MONTH_YEAR, 2021, range(2014, 2026)),
                      "post_2022-09_2023-12_readingA_all144months": post_spec(NMONTH, POST_START, POST_END)}
        es = event_study(Yk, D, dep, specs_full)
        specs_trunc = {"post_2022-09_2023-12_readingB_months_to_2023-12": post_spec(120, POST_START, POST_END)}
        esB = event_study(Yk[:, :120], D, dep, specs_trunc)
        es["post_2022-09_2023-12_readingB_months_to_2023-12"] = esB["post_2022-09_2023-12_readingB_months_to_2023-12"]
        es["n_dropped_from_frame_nonpositive_or_missing_month"] = int((~ok).sum())
        es["group_means_by_year_control_6_9_vs_treated_10_19"] = group_year_means(Yk, D, MONTH_YEAR)
        R["step3_radiance_event_study"][tag] = es
    pa = R["step3_radiance_event_study"]["arcsinh_radiance"]["post_2022-09_2023-12_readingA_all144months"]
    print("(3) radiance post (arcsinh, reading A):", {k: round(v["estimate"], 4) for k, v in pa.items()}, "[%.0fs]" % (time.time() - t))

    # ================================================================ (4) PERSISTENCE
    t = time.time()
    per = {"definition": ("dark at month t = counting Cerema events dated <= t, the last extinction/abandon event is an extinction "
                          "(d_extinct) and no abandon date (d_abandon) falls in that month or later up to t. 'Extension' (d_extens) and "
                          "'partial/renovation' (d_renov) dates are not treated as resumption. t = 2024-12 and 2025-12 (state at the "
                          "end of the calendar year; the file's event dates end 2025-07, so 2025-12 = state at the end of the data)."),
           "resumption_detectable": ("Partly. The file has an abandon-of-switch-off date field (d_abandon). It is filled for very few "
                                     "communes (see n_with_any_abandon_date), so most resumptions will not be detected; radiance year "
                                     "coefficients in (3) are the complement."),
           "label": label26}
    ties = int(sum(1 for e, a in zip(samp.ext_all, samp.aband_all) if set(e) & set(a)))
    per["n_communes_with_extinction_and_abandon_in_same_month"] = ties
    per["n_with_any_abandon_date_by_band"] = {b: int((samp[samp.band == b].aband_all.map(len) > 0).sum()) for b in ("6-9", "10-19")}
    Dall = (samp.band == "10-19").astype(float).to_numpy()
    depall = samp.code_dep.to_numpy()
    s_at = samp_at
    D_at = (s_at.band == "10-19").astype(float).to_numpy()
    dep_at = s_at.code_dep.to_numpy()
    out2 = s_at.ext_all.map(lambda t_: any(IDX_2022_07 <= i <= IDX_2023_12 for i in t_)).to_numpy()
    for lab, tt in (("2024-12", IDX_2024_12), ("2025-12", IDX_2025_12)):
        dk = np.array([dark_state(e, a, tt) for e, a in zip(samp.ext_all, samp.aband_all)], float)
        per[f"P1_dark_share_all_classifiable_frame_communes_{lab}"] = add_pp(fe_contrast(dk, Dall, depall))
        dk2 = np.array([dark_state(e, a, tt) for e, a in zip(s_at.ext_all, s_at.aband_all)], float)
        per[f"P2_switched_off_in_window_2022-07_2023-12_and_still_dark_{lab}_(sample_of_step2)"] = add_pp(
            fe_contrast((out2 & (dk2 == 1)).astype(float), D_at, dep_at))
    per["radiance_year_coefficients_from_step3"] = {
        tag: {y: R["step3_radiance_event_study"][tag]["yearly_ref_2021"][y] for y in ("2024", "2025")}
        for tag in ("log_radiance", "arcsinh_radiance")}
    R["step4_persistence"] = per
    print("(4) persistence P1 2024-12: %.3f pp (SE %.3f) RI p %.3f  [%.0fs]" % (
        per["P1_dark_share_all_classifiable_frame_communes_2024-12"]["estimate_pp"],
        per["P1_dark_share_all_classifiable_frame_communes_2024-12"]["se_cluster_dept"] * 100,
        per["P1_dark_share_all_classifiable_frame_communes_2024-12"]["ri_two_sided_p"], time.time() - t))

    # ================================================================ (5) FAKE LINE (20-49 vs 10-19)
    t = time.time()
    fk = base[base.band.isin(["10-19", "20-49"]) & base.rec_le_2m & base.receipts.notna() & base.in_cerema].copy()
    fk = fk[fk.classifiable == True]  # noqa: E712
    R["step5_fake_line"] = {"frame": "band 20-49 (treated) vs band 10-19, receipts <= EUR 2M, classifiable (the gate's fake-line frame)",
                            "N_by_band": fk.band.value_counts().astype(int).to_dict(), "label": label26}
    assert fk.band.value_counts().to_dict() == {"10-19": 4507, "20-49": 3613}
    R["step5_fake_line"]["step1_first_stage"] = first_stage_block(fk, "20-49", "fake-line frame")
    sof, fk_at = switch_off_block(fk, "20-49", "fake-line frame", "no extinction date before 2022-01")
    R["step5_fake_line"]["step2_switch_off"] = sof
    ok_l, Yl = radiance_panel(fk, "log")
    ok_a, Ya = radiance_panel(fk, "asinh")
    fkr = {}
    for tag, ok, Y in (("log_radiance", ok_l, Yl), ("arcsinh_radiance", ok_a, Ya)):
        dd = fk[ok]
        D = (dd.band == "20-49").astype(float).to_numpy()
        Yk = Y[ok]
        es = event_study(Yk, D, dd.code_dep.to_numpy(), {"post_2022-09_2023-12_readingA_all144months": post_spec(NMONTH, POST_START, POST_END)})
        esB = event_study(Yk[:, :120], D, dd.code_dep.to_numpy(), {"post_2022-09_2023-12_readingB_months_to_2023-12": post_spec(120, POST_START, POST_END)})
        es["post_2022-09_2023-12_readingB_months_to_2023-12"] = esB["post_2022-09_2023-12_readingB_months_to_2023-12"]
        es["n_dropped_from_frame_nonpositive_or_missing_month"] = int((~ok).sum())
        fkr[tag] = es
    R["step5_fake_line"]["step3_radiance_post"] = fkr
    r5 = sof["extinction_2022-07_to_2023-12"]
    print("(5) fake line switch-off: %.3f pp (SE %.3f) RI p %.3f  first stage 21->23: %.4f p %.3f  [%.0fs]" % (
        r5["estimate_pp"], r5["se_cluster_dept"] * 100, r5["ri_two_sided_p"],
        R["step5_fake_line"]["step1_first_stage"]["change_2021_to_2023"]["estimate"],
        R["step5_fake_line"]["step1_first_stage"]["change_2021_to_2023"]["ri_two_sided_p"], time.time() - t))

    # ================================================================ (6) LOCAL VERSION
    t = time.time()
    fr = frame[frame.personnel.notna() & (frame.personnel > 0)].copy()
    fr["d1019"] = (fr.band == "10-19").astype(float)
    b0, b1 = G.fit_logit(np.log(fr.personnel.to_numpy()), fr.d1019.to_numpy())
    cstar = float(np.exp(-b0 / b1))
    gj = json.load(open(GATE_JSON))
    gj_c = gj["step5_local_first_stage"]["c_star_eur"]
    assert abs(cstar - gj_c) < 1e-6 * gj_c, (cstar, gj_c)
    fr["ratio"] = fr.personnel / cstar
    fr["phat"] = 1.0 / (1.0 + np.exp(-(b0 + b1 * np.log(fr.personnel))))
    win = fr[(fr.ratio >= 0.7) & (fr.ratio <= 1.3)]
    wc = win[win.in_cerema & (win.classifiable == True)].copy()  # noqa: E712
    assert wc.band.value_counts().to_dict() == {"6-9": 1553, "10-19": 1239}, wc.band.value_counts().to_dict()
    gwin = gj["step5_local_first_stage"]["within_plus_minus_30pct"]
    assert (gwin["N"], gwin["N_classifiable"]) == (len(win), len(wc))
    loc = {"c_star_eur": cstar, "c_star_matches_gate_json": True, "logit_intercept": float(b0), "logit_slope_per_log_point": float(b1),
           "window": "0.7 <= personnel spending 2021 / c* <= 1.3, frame communes with positive spending, classifiable",
           "N_window_all": int(len(win)), "N_window_classifiable": int(len(wc)),
           "N_window_classifiable_by_band": wc.band.value_counts().astype(int).to_dict(),
           "phat_in_window": {"mean": float(wc.phat.mean()), "sd": float(wc.phat.std()), "p10": float(wc.phat.quantile(.1)),
                              "p90": float(wc.phat.quantile(.9))},
           "label": label26}
    # (1) local
    for kind in ("band", "continuous_phat"):
        blk = {}
        Dv = (wc.band == "10-19").astype(float).to_numpy() if kind == "band" else wc.phat.to_numpy()
        dep = wc.code_dep.to_numpy()
        pop = wc["pop"].to_numpy(float)
        for hz in (2023, 2022):
            y = (wc[f"p60612_{hz}"].to_numpy(float) - wc["p60612_2021"].to_numpy(float)) / pop
            r = fe_contrast(y, Dv, dep, binary=(kind == "band"))
            r["outcome"] = f"change in 60612 EUR per inhabitant, 2021 to {hz}, absent row = 0"
            if kind == "continuous_phat":
                r["effect_p10_to_p90_of_phat"] = r["estimate"] * (r["x_p90"] - r["x_p10"])
            blk[f"change_2021_to_{hz}"] = r
        # (2) local
        at = wc.ext_all.map(lambda t_: not any(i < IDX_2022_01 for i in t_)).to_numpy()
        s = wc[at]
        Dv2 = (s.band == "10-19").astype(float).to_numpy() if kind == "band" else s.phat.to_numpy()
        dep2 = s.code_dep.to_numpy()
        blk["N_at_risk_step2_sample"] = int(len(s))

        def ind(col, lo, hi):
            return col.map(lambda t_: any(lo <= i <= hi for i in t_)).astype(float).to_numpy()
        so_loc = {}
        so_loc["extinction_2022-07_to_2023-12"] = add_pp(fe_contrast(ind(s.ext_all, IDX_2022_07, IDX_2023_12), Dv2, dep2, binary=(kind == "band")))
        for h, (lo, hi) in HALVES.items():
            so_loc[f"extinction_{h}"] = add_pp(fe_contrast(ind(s.ext_all, lo, hi), Dv2, dep2, binary=(kind == "band")))
        so_loc["partial_or_renovation_2022-07_to_2023-12"] = add_pp(fe_contrast(ind(s.renov_all, IDX_2022_07, IDX_2023_12), Dv2, dep2, binary=(kind == "band")))
        if kind == "continuous_phat":
            for k, v in so_loc.items():
                v["effect_p10_to_p90_of_phat_pp"] = v["estimate"] * (v["x_p90"] - v["x_p10"]) * 100
        blk["step2_switch_off"] = so_loc
        loc[kind] = blk
    R["step6_local_version"] = loc
    print("(6) local band switch-off: %.3f pp (SE %.3f) RI p %.3f; continuous: %.3f pp per unit phat (SE %.3f) RI p %.3f [%.0fs]" % (
        loc["band"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["estimate_pp"],
        loc["band"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["se_cluster_dept"] * 100,
        loc["band"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["ri_two_sided_p"],
        loc["continuous_phat"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["estimate_pp"],
        loc["continuous_phat"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["se_cluster_dept"] * 100,
        loc["continuous_phat"]["step2_switch_off"]["extinction_2022-07_to_2023-12"]["ri_two_sided_p"], time.time() - t))

    # ================================================================ VERIFICATION
    t = time.time()
    V = {}
    V["frame_counts"] = {"frame_receipts_le_2M": cnt_frame, "classifiable": cnt_samp, "expected_classifiable": {"6-9": 3312, "10-19": 4507},
                         "reproduced": bool(cnt_samp == {"10-19": 4507, "6-9": 3312}),
                         "fake_line_classifiable": R["step5_fake_line"]["N_by_band"], "local_window_classifiable": loc["N_window_classifiable_by_band"],
                         "c_star_equals_gate_json": [cstar, gj_c]}
    # (a) reproduce the gate's own pre-2022 numbers with the functions used here
    first_g, at_g, out_g = G.switch_off_features(samp)  # gate's masked-date features
    sg = samp[at_g.to_numpy()]
    yp = out_g[at_g].astype(float).to_numpy()
    rp = fe_contrast(yp, (sg.band == "10-19").astype(float).to_numpy(), sg.code_dep.to_numpy())
    gp = gj["step4b_placebo_switch_off_2019_09"]["main_classifiable_frame"]
    V["gate_reproduction_placebo_2019_09"] = {
        "this_script": {"n": rp["n"], "estimate_pp": rp["estimate"] * 100, "se_pp": rp["se_cluster_dept"] * 100, "ri_half_width_pp": rp["ri_half_width"] * 100,
                        "ri_p": rp["ri_two_sided_p"]},
        "gate_json": {"n": gp["n"], "estimate_pp": gp["estimate_pp"], "se_pp": gp["se_cluster_dept_pp"], "ri_half_width_pp": gp["ri_half_width_pp"], "ri_p": gp["ri_two_sided_p"]},
        "match": bool(rp["n"] == gp["n"] and abs(rp["estimate"] * 100 - gp["estimate_pp"]) < 1e-9 and abs(rp["se_cluster_dept"] * 100 - gp["se_cluster_dept_pp"]) < 1e-9
                      and abs(rp["ri_half_width"] * 100 - gp["ri_half_width_pp"]) < 1e-9 and abs(rp["ri_two_sided_p"] - gp["ri_two_sided_p"]) < 1e-12)}
    assert V["gate_reproduction_placebo_2019_09"]["match"], V["gate_reproduction_placebo_2019_09"]
    # (b) event-study function on the gate's own window (months 2014-01..2021-12, ref 2018, post>=2019-09) vs the gate JSON
    X96 = samp[ALL_RAD[:96]].astype(float).to_numpy()
    okg = np.isfinite(X96).all(1) & (X96 > 0).all(1)          # the gate's own sample (positive in all of 2014-01..2021-12)
    dd = samp[okg]
    Dg = (dd.band == "10-19").astype(float).to_numpy()
    Y96 = np.log(X96[okg])
    esg = event_study(Y96, Dg, dd.code_dep.to_numpy(), {"yearly": yearly_spec(MONTH_YEAR[:96], 2018, range(2014, 2022)),
                                                          "post": post_spec(96, G.PLACEBO_EVENT_IDX, 95)})
    gy = gj["step4c_event_study_log_radiance"]["main"]
    maxdiff = 0.0
    for k, v in esg["yearly"].items():
        gv = gy["yearly"][k]
        maxdiff = max(maxdiff, abs(v["estimate"] - gv["estimate_log_points"]), abs(v["se_cluster_dept"] - gv["se_cluster_dept"]),
                      abs(v["ri_half_width"] - gv["ri_half_width"]))
    gv = gy["post_2019_09"]["post_2019-09"]
    v = esg["post"]["post_%d_95" % G.PLACEBO_EVENT_IDX]
    maxdiff = max(maxdiff, abs(v["estimate"] - gv["estimate_log_points"]), abs(v["se_cluster_dept"] - gv["se_cluster_dept"]))
    V["gate_reproduction_event_study_log_radiance_2014_2021"] = {"max_abs_difference_over_estimates_se_hw": maxdiff, "match": bool(maxdiff < 1e-9)}
    assert maxdiff < 1e-9, maxdiff
    # (c) boundary: permuted exposure gives ~0; known injected effect is recovered
    y_so = samp_at.ext_all.map(lambda t_: any(IDX_2022_07 <= i <= IDX_2023_12 for i in t_)).astype(float).to_numpy()
    D_so = (samp_at.band == "10-19").astype(float).to_numpy()
    dep_so = samp_at.code_dep.to_numpy()
    gcodes, _ = G.group_codes(dep_so)
    permf = G.perm_within_factory(gcodes)
    rng = np.random.default_rng(777)
    ests = []
    for _ in range(300):
        Dp = permf(D_so, rng)
        ests.append(fe_contrast(y_so, Dp, dep_so, ndraw=2)["estimate"])
    ests = np.array(ests)
    r_true = fe_contrast(y_so, D_so, dep_so, ndraw=200)
    V["boundary_permuted_exposure"] = {"n_permutations": 300, "mean_estimate_pp": float(ests.mean() * 100), "sd_estimate_pp": float(ests.std() * 100),
                                       "mean_over_sd_of_mean": float(ests.mean() / (ests.std() / np.sqrt(300))),
                                       "ri_sd_pp_from_main_run": R["step2_switch_off"]["extinction_2022-07_to_2023-12"]["ri_sd"] * 100,
                                       "real_estimate_pp": float(r_true["estimate"] * 100)}
    r_inj = fe_contrast(y_so + 0.07 * D_so, D_so, dep_so, ndraw=200)
    V["boundary_known_effect_recovered"] = {"injected": 0.07, "estimate_minus_real_estimate": float(r_inj["estimate"] - r_true["estimate"]),
                                            "ok": bool(abs(r_inj["estimate"] - r_true["estimate"] - 0.07) < 1e-10)}
    assert V["boundary_known_effect_recovered"]["ok"]
    # (d) wrong-input checks (each must raise)
    wi = {}

    def must_raise(name, fn, exc):
        try:
            fn()
            wi[name] = "DID NOT RAISE"
        except exc as ex:
            wi[name] = f"raised {type(ex).__name__}: {str(ex)[:80]}"
    must_raise("missing_radiance_column", lambda: samp[["f2025_13"]], KeyError)
    must_raise("missing_date_column_in_frame", lambda: samp["d_extinct"], KeyError)
    must_raise("nan_in_outcome", lambda: fe_contrast(np.array([0, 1, np.nan, 1.0]), np.array([0, 1, 0, 1.0]), np.array(["a", "a", "a", "a"])), ValueError)
    must_raise("nonbinary_exposure_with_binary_flag", lambda: fe_contrast(np.arange(6.0), np.array([0, 1, 2, 0, 1, 2.0]), np.array(list("aaabbb"))), ValueError)
    must_raise("length_mismatch", lambda: fe_contrast(np.arange(6.0), np.array([0, 1, 0, 1.0]), np.array(list("aaabbb"))), ValueError)
    must_raise("no_within_department_variation", lambda: fe_contrast(np.arange(4.0), np.array([1, 1, 0, 0.0]), np.array(list("aabb"))), ValueError)
    must_raise("bad_date_token", lambda: parse_dates_all("2022-13x"), ValueError)
    must_raise("date_outside_range", lambda: parse_dates_all("2026-01"), ValueError)
    must_raise("event_study_time_mismatch", lambda: event_study(np.random.rand(6, 10), np.array([0, 1, 0, 1, 0, 1.0]), np.array(list("aaabbb")),
                                                                 {"x": (np.ones((9, 1)), ["x"])}), ValueError)
    V["wrong_input_checks"] = wi
    assert all(v.startswith("raised") for v in wi.values()), wi
    # (e) second-way re-derivation of two headline numbers
    sec = {}
    # e1 by hand within five departments: per-department difference in shares, weights n1*n0/(n1+n0)
    both = samp_at.assign(y=y_so, D=D_so).groupby("code_dep").filter(lambda x: x.D.nunique() == 2 and len(x) >= 25)
    deps5 = sorted(both.code_dep.unique())[:5]
    sub = samp_at.assign(y=y_so, D=D_so)
    sub = sub[sub.code_dep.isin(deps5)]
    num = den = 0.0
    byd = {}
    for dpt, x in sub.groupby("code_dep"):
        n1 = int((x.D == 1).sum()); n0 = int((x.D == 0).sum())
        s1 = x.y[x.D == 1].sum(); s0 = x.y[x.D == 0].sum()
        diff = s1 / n1 - s0 / n0
        w = n1 * n0 / (n1 + n0)
        num += w * diff; den += w
        byd[dpt] = {"n_band_6_9": n0, "n_band_10_19": n1, "switch_off_share_6_9": s0 / n0, "switch_off_share_10_19": s1 / n1, "diff": diff}
    by_hand = num / den
    reg = fe_contrast(sub.y.to_numpy(), sub.D.to_numpy(), sub.code_dep.to_numpy(), ndraw=10)
    sec["switch_off_by_hand_5_departments"] = {"departments": deps5, "per_department": byd, "weighted_by_hand_pp": by_hand * 100,
                                               "regression_on_same_subset_pp": reg["estimate"] * 100,
                                               "match": bool(abs(by_hand - reg["estimate"]) < 1e-12)}
    assert sec["switch_off_by_hand_5_departments"]["match"]
    sec["raw_unconditional_difference_in_shares_full_sample_pp"] = float((y_so[D_so == 1].mean() - y_so[D_so == 0].mean()) * 100)
    sec["raw_unconditional_difference_note"] = "no department FE; shown only to contrast with the FE estimate"
    # e2 the same headline and the first stage via statsmodels OLS with department dummies and cluster-robust SE
    import statsmodels.api as sm
    for name, yv, Dv, depv in (("switch_off_2022-07_2023-12", y_so, D_so, dep_so),
                               ("first_stage_2021_2023", (samp.p60612_2023.to_numpy() - samp.p60612_2021.to_numpy()) / samp["pop"].to_numpy(),
                                (samp.band == "10-19").astype(float).to_numpy(), samp.code_dep.to_numpy())):
        dums = pd.get_dummies(pd.Series(depv).astype(str), drop_first=True).astype(float)
        X = sm.add_constant(np.column_stack([Dv, dums.to_numpy()]))
        codes, _ = pd.factorize(pd.Series(depv).astype(str))
        m = sm.OLS(yv, X).fit(cov_type="cluster", cov_kwds={"groups": codes})
        mine = fe_contrast(yv, Dv, depv, ndraw=10)
        Nn, K = X.shape
        corr = np.sqrt((Nn - 1) / (Nn - K))
        sec[f"statsmodels_{name}"] = {"sm_estimate": float(m.params[1]), "my_estimate": mine["estimate"],
                                      "sm_cluster_se": float(m.bse[1]), "my_se_times_sqrt((N-1)/(N-K))": mine["se_cluster_dept"] * corr,
                                      "my_se": mine["se_cluster_dept"], "N": Nn, "K": K,
                                      "match": bool(abs(m.params[1] - mine["estimate"]) < 1e-9 and abs(m.bse[1] - mine["se_cluster_dept"] * corr) < 1e-6 * abs(m.bse[1]))}
        assert sec[f"statsmodels_{name}"]["match"], sec[f"statsmodels_{name}"]
    # e3 event-study closed form vs explicit dummy-variable regression (commune FE + department-by-month FE) on a small subset, T=144
    dd2 = samp[ok_log]
    dsz = dd2.groupby("code_dep").size().sort_values()
    pick = [d_ for d_ in dsz.index if dd2[dd2.code_dep == d_].band.nunique() == 2][:3]
    ss = dd2[dd2.code_dep.isin(pick)]
    Ys = Ylog[ok_log][dd2.code_dep.isin(pick).to_numpy()]
    Ds = (ss.band == "10-19").astype(float).to_numpy()
    ns = len(ss)
    cdum = pd.get_dummies(pd.Series(np.repeat(np.arange(ns), NMONTH)), dtype=float).to_numpy()
    depm = pd.Series(np.repeat(ss.code_dep.to_numpy(), NMONTH)).astype(str) + "_" + pd.Series(np.tile(np.arange(NMONTH), ns)).astype(str)
    ddum = pd.get_dummies(depm, dtype=float).to_numpy()
    yrs = [y_ for y_ in range(2014, 2026) if y_ != 2021]
    regs = np.column_stack([np.repeat(Ds, NMONTH) * np.tile((MONTH_YEAR == y_).astype(float), ns) for y_ in yrs])
    postr = (np.repeat(Ds, NMONTH) * np.tile(((np.arange(NMONTH) >= POST_START) & (np.arange(NMONTH) <= POST_END)).astype(float), ns))[:, None]
    ypan = Ys.reshape(-1)
    out_cmp = {}
    for nm, Rg, lab in (("yearly", regs, yrs), ("post", postr, ["post"])):
        Xfull = np.column_stack([Rg, cdum, ddum])
        coef = np.linalg.lstsq(Xfull, ypan, rcond=None)[0][:Rg.shape[1]]
        sp = {"yearly": yearly_spec(MONTH_YEAR, 2021, range(2014, 2026)), "post": post_spec(NMONTH, POST_START, POST_END)}[nm]
        mine = event_study(Ys, Ds, ss.code_dep.to_numpy(), {nm: sp}, ndraw=2)[nm]
        md = max(abs(coef[i] - mine[sp[1][i]]["estimate"]) for i in range(len(lab)))
        out_cmp[nm] = {"n_communes": ns, "departments": pick, "max_abs_diff_coefficient_closed_form_vs_dummy_regression": float(md), "match": bool(md < 1e-8)}
        assert md < 1e-8, (nm, md)
    sec["event_study_closed_form_vs_explicit_dummy_regression"] = out_cmp
    V["second_way_checks"] = sec
    R["verification"] = V
    print("verification done [%.0fs]" % (time.time() - t))

    R["caveats_data"] = [
        "Headcount band is the 2024 Sirene band (gate amendment): intention-to-treat; understates actual exposure effects.",
        "Account 60612 file coverage by year differs strongly by band (share of classifiable frame communes with a principal-budget row, "
        "see step1_first_stage.levels_by_band_year[*][year].share_with_row); absent row = 0 per the gate convention, so changes in coverage "
        "enter the first-stage outcome mechanically. A diagnostic restricted to communes with a row in both years is reported separately and "
        "is not the specified outcome.",
        "60612 includes building electricity, not only street lighting; BANATIC lighting-competence membership is not used in these estimates.",
        "Cerema dates are detected, not observed; event dates in the file end 2025-07.",
        "RI draws are centred near zero by construction (sharp null); the RI p-value and half-width are as defined in the gate."]
    R["runtime_seconds"] = float(time.time() - t_start)
    json.dump(G.clean(R), open(OUT, "w"), indent=1, ensure_ascii=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
