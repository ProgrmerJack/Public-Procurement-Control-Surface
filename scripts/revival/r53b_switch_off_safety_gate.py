"""R53b gate: redesigned placebo gate for the street-lighting switch-off / night-time injury accident question.

Executes the section "R53b: redesigned gate" of results/revival/R53_SWITCH_OFF_ROAD_SAFETY_PLAN.md exactly as written there
(and the brief that accompanied the run). The plan and the first gate's script / JSON are not edited. This script imports
the data-loading and code-mapping helpers of scripts/revival/r53_switch_off_safety_gate.py (load_groups, Cog, prep, read_raw).

HARD RULE (enforced in code): accident-level records are produced only by load_year_filtered_b(), which keeps a record only
if its date is strictly before its commune's own cutoff, BEFORE any aggregation, and asserts this:
  * treated (detected total switch-off 2022-01..2023-12) and never-switched communes: cutoff 2020-01-01 (window 2014-2019,
    before every 2022-2023 switch-off);
  * pre-2022 switchers (only used in the information-only variant): cutoff = first day of the quarter that contains the
    commune's own true detected month, and never later than 2020-01-01, so the window ends the quarter before the true date;
  * every other commune (2024-2025 detected, unclassifiable) is not in the frame; years 2020-2024 are never read.
No accident count dated on or after a commune's own switch-off date is ever tabulated, modelled or printed.
Radiance columns are never loaded (load_groups reads only code, departement, class, d_extinct).

Population: OFGL consolidated municipal accounts, exercice 2021, field ptot (merge on `insee`; 4 never-switched communes have none).

Model (per specification, Poisson pseudo-likelihood):
  y[commune, band, quarter] ~ exp( a[commune,band] + b[band,quarter,tercile] + c[band,quarter,departement] + delta * X )
  X = share of the quarter's three months on/after the placebo date, in the treated band, for treated communes.
  bands: 0-5 h, evening 18-22 h, day 6-18 h (shoulder 22-24 h and 5-6 h excluded), built-up area only, 24 quarters 2014Q1-2019Q4.
  Estimation: own solver (block coordinate ascent, commune-by-band effects profiled out exactly by collapsing identical
  (tercile, departement, date, window) classes; checked against pyfixest fepois to 1e-5); clustered SE: pyfixest CRV1 by departement.
Randomisation: within each departement x population-tercile cell, treated status is re-drawn among the cell's communes
(same number of treated), the cell's treated placebo dates are re-assigned at random to the new treated communes; 1,000 draws, seed 45.

Run: python3 -I scripts/revival/r53b_switch_off_safety_gate.py [--nperm 1000]
Output: results/revival/r53b_switch_off_safety_gate.json
"""
import os, sys, json, time, importlib.util, multiprocessing as mp
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.sparse as sp

ROOT = Path("/home/user/Public-Procurement-Control-Surface")
ZDATA = Path(os.environ.get("ZDATA", "/home/user/zdata"))
OUT = ROOT / "results" / "revival" / "r53b_switch_off_safety_gate.json"
OFGL = ZDATA / "fr_lighting" / "ofgl" / "ofgl_communes_consolidee_recettes_fonct_2018_2025.csv"
NPERM = int(sys.argv[sys.argv.index("--nperm") + 1]) if "--nperm" in sys.argv else 1000
SEED = 45
YEARS = list(range(2014, 2020))
NQ = 24
T0 = 2014
WIN_END = pd.Timestamp("2020-01-01")
SHIFT = 48                                        # placebo = own detected month minus 48 months
UNTREATED = 10000                                 # sentinel month index: never exposed

# ---- reuse of the first gate's helpers (import only; the file is not modified)
_spec = importlib.util.spec_from_file_location("r53_first", ROOT / "scripts" / "revival" / "r53_switch_off_safety_gate.py")
r53 = importlib.util.module_from_spec(_spec)
_argv = sys.argv
sys.argv = [sys.argv[0]]
_spec.loader.exec_module(r53)
sys.argv = _argv
BAND_ID = {"night": 0, "evening": 1, "day": 2}
BAND_DESC = {"night": "0:00-4:59", "evening": "18:00-21:59", "day": "6:00-17:59"}


# ----------------------------------------------------------------------------------------------------------------------
# frame
# ----------------------------------------------------------------------------------------------------------------------
def qstart(month_idx):
    """timestamp of the first day of the quarter containing month index (months since 2014-01)"""
    q = month_idx // 3
    return pd.Timestamp(year=T0 + q // 4, month=3 * (q % 4) + 1, day=1)


def build_frame():
    grp = r53.load_groups()
    pop = pd.read_csv(OFGL, sep=";", dtype=str, encoding="utf-8-sig")
    pop = pop[pop.exer == "2021"][["insee", "ptot"]]
    assert pop.insee.is_unique
    pop["pop21"] = pop.ptot.astype(float)
    g = grp.merge(pop[["insee", "pop21"]], left_on="code", right_on="insee", how="left", validate="1:1").drop(columns="insee")
    T = g[(g.group == "g2022_23")].copy()
    n_T_nopop = int(T.pop21.isna().sum())
    T = T[T.pop21.notna()]
    lo, hi = np.percentile(T.pop21, [5, 95])
    N = g[(g.group == "never")].copy()
    n_N_nopop = int(N.pop21.isna().sum())
    C = N[N.pop21.notna() & (N.pop21 >= lo) & (N.pop21 <= hi)].copy()
    P = g[(g.group == "pre2022") & g.pop21.notna() & (g.pop21 >= lo) & (g.pop21 <= hi)].copy()
    n_P_all = int((g.group == "pre2022").sum())
    pooled = np.concatenate([T.pop21.values, C.pop21.values])
    c1, c2 = np.percentile(pooled, [100 / 3, 200 / 3])
    info = {"pop_range_5_95_of_treated": [float(lo), float(hi)], "tercile_cutpoints_pooled_T_and_C": [float(c1), float(c2)],
            "treated_without_population": n_T_nopop, "never_without_population": n_N_nopop,
            "never_classifiable_all": int((g.group == "never").sum()),
            "pre2022_classifiable_all": n_P_all}
    S = pd.concat([T.assign(role="T"), C.assign(role="C"), P.assign(role="P")], ignore_index=True)
    S["terc"] = (S.pop21 > c1).astype(int) + (S.pop21 > c2).astype(int)
    # fake (placebo) month index: own detected month minus 48 for T and P; none for C
    S["fake"] = np.where(S.role.isin(["T", "P"]), S.fmonth - SHIFT, UNTREATED).astype(int)
    # window (number of usable quarters) and cutoff
    S["win"] = NQ
    S["cutoff"] = WIN_END
    pm = S.role == "P"
    S.loc[pm, "win"] = np.minimum(NQ, (S.loc[pm, "fmonth"] // 3).astype(int))
    S.loc[pm, "cutoff"] = [min(qstart(int(m)), WIN_END) if m >= 0 else pd.Timestamp("2000-01-01") for m in S.loc[pm, "fmonth"]]
    S.loc[pm & (S.win < 0), "win"] = 0
    S["win"] = S["win"].clip(lower=0)
    info["pre2022_in_pop_range"] = int(pm.sum())
    info["pre2022_with_usable_window"] = int((pm & (S.win > 0)).sum())
    assert S.code.is_unique
    # sanity on the treated set
    t = S[S.role == "T"]
    assert t.fake.min() == 48 and t.fake.max() == 71, (t.fake.min(), t.fake.max())
    assert S[S.role == "C"].fmonth.isna().all()
    return S.reset_index(drop=True), info


# ----------------------------------------------------------------------------------------------------------------------
# the only producer of accident-level records
# ----------------------------------------------------------------------------------------------------------------------
def load_year_filtered_b(year, S, cog):
    assert year in YEARS
    d = r53.prep(r53.read_raw(year), year, cog)
    d = d[d.date.notna() & d.hour_ok & d.code.notna()]
    fr = S[S.win > 0][["code", "role", "cutoff", "fmonth"]]
    d = d.merge(fr, on="code", how="inner", validate="m:1")
    d = d[d.date < d.cutoff].copy()                                 # <- the filter, before any aggregation
    assert (d.date < d.cutoff).all() and (d.date < WIN_END).all() and (d.date.dt.year == year).all()
    p = d[d.role == "P"]
    own = pd.to_datetime(p.fmonth.map(lambda m: f"{T0 + int(m) // 12}-{int(m) % 12 + 1:02d}-01"))
    assert (p.date < own).all(), "accident on/after own detected switch-off month"
    return d[["num_acc", "date", "hour", "band", "code", "role", "builtup", "n_kh", "cutoff"]]


def build_cubes(F, S):
    f = F[F.builtup & F.band.isin(list(BAND_ID))].copy()
    cidx = {c: i for i, c in enumerate(S.code)}
    ci = f.code.map(cidx).values.astype(int)
    bi = f.band.map(BAND_ID).values.astype(int)
    q = ((f.date.dt.year - T0) * 4 + (f.date.dt.month - 1) // 3).values.astype(int)
    assert q.min() >= 0 and q.max() < NQ
    acc = np.zeros((len(S), 3, NQ)); kh = np.zeros((len(S), 3, NQ))
    np.add.at(acc, (ci, bi, q), 1.0)
    np.add.at(kh, (ci, bi, q), f.n_kh.values.astype(float))
    win = S.win.values
    qq = np.arange(NQ)[None, None, :]
    assert (acc[(qq >= win[:, None, None]).repeat(3, 1)] == 0).all(), "record outside a commune's window"
    return acc, kh


# ----------------------------------------------------------------------------------------------------------------------
# Poisson solver on collapsed classes
# ----------------------------------------------------------------------------------------------------------------------
def make_rows(cube, S_arrays, used=(0, 1, 2)):
    sel = []
    for b in used:
        ci = np.where(cube[:, b, :].sum(1) > 0)[0]
        sel.append(np.column_stack([ci, np.full(len(ci), b)]))
    sel = np.vstack(sel)
    return {"ci": sel[:, 0], "b": sel[:, 1], "Y": cube[sel[:, 0], sel[:, 1], :]}


def frac_exposed(fm):
    qm = 3 * np.arange(NQ)
    return np.clip(qm[None, :] + 3 - np.asarray(fm, float)[:, None], 0, 3) / 3.0


def collapse(R, fm_c, terc_c, dep_c, win_c, tb, ndep):
    """classes = identical (band x tercile, band x departement, treated-date, window). The commune-by-band effect enters the
    likelihood only through its class sum, so the class-level fit equals the row-level fit exactly."""
    ci, b = R["ci"], R["b"]
    k1 = b * 3 + terc_c[ci]
    k2 = b * ndep + dep_c[ci]
    fm = np.where(b == tb, fm_c[ci], UNTREATED)
    w = win_c[ci]
    key = ((k1.astype(np.int64) * (3 * ndep + 1) + k2) * 10600 + (np.clip(fm, -300, UNTREATED) + 300)) * 25 + w
    u, first, inv = np.unique(key, return_index=True, return_inverse=True)
    C = len(u)
    M = sp.csr_matrix((np.ones(len(inv)), (inv, np.arange(len(inv)))), shape=(C, len(inv)))
    Yc = M @ R["Y"]
    cl = {"k1": k1[first], "k2": k2[first], "Yc": Yc, "Yt": Yc.sum(1),
          "X": frac_exposed(fm[first]), "W": (np.arange(NQ)[None, :] < w[first][:, None]).astype(float)}
    cl["X"] = cl["X"] * cl["W"]
    n1, n2 = 3 * 3, 3 * ndep
    cl["G1"] = sp.csr_matrix((np.ones(C), (cl["k1"], np.arange(C))), shape=(n1, C))
    cl["G2"] = sp.csr_matrix((np.ones(C), (cl["k2"], np.arange(C))), shape=(n2, C))
    cl["n_classes"] = C
    return cl


def _sdiv(a, b):
    out = np.zeros_like(a)
    np.divide(a, b, out=out, where=b > 0)
    return out


def solve(cl, warm=None, tol=1e-10, maxit=20000):
    k1, k2, X, W, Yc, Yt, G1, G2 = (cl[k] for k in ("k1", "k2", "X", "W", "Yc", "Yt", "G1", "G2"))
    GY1 = G1 @ Yc; GY2 = G2 @ Yc
    if warm is None:
        U = np.ones((G1.shape[0], NQ)); V = np.ones((G2.shape[0], NQ)); delta = 0.0
    else:
        U, V, delta = warm["U"].copy(), warm["V"].copy(), warm["delta"]
    small = 0
    for it in range(maxit):
        eD = np.exp(delta * X) * W
        S = Yt / (U[k1] * V[k2] * eD).sum(1)
        U = _sdiv(GY1, G1 @ (S[:, None] * V[k2] * eD))
        V = _sdiv(GY2, G2 @ (S[:, None] * U[k1] * eD))
        S = Yt / (U[k1] * V[k2] * eD).sum(1)
        mu = S[:, None] * U[k1] * V[k2] * eD
        g = (X * (Yc - mu)).sum(); H = (X * X * mu).sum()
        step = float(np.clip(g / H, -1.0, 1.0)) if H > 0 else 0.0
        delta += step
        if abs(step) < tol:
            small += 1
            if small >= 3:
                break
        else:
            small = 0
    return {"delta": float(delta), "U": U, "V": V, "iters": it + 1}


# ----------------------------------------------------------------------------------------------------------------------
# pyfixest reference fit with clustered SE (row-level, uncollapsed)
# ----------------------------------------------------------------------------------------------------------------------
def fepois_cluster(R, fm_c, terc_c, dep_c, win_c, tb, depcode_c):
    import pyfixest as pf
    ci, b, Y = R["ci"], R["b"], R["Y"]
    K = len(ci)
    X = np.zeros_like(Y)
    tr = np.where(b == tb)[0]
    X[tr] = frac_exposed(fm_c[ci[tr]])
    valid = np.arange(NQ)[None, :] < win_c[ci][:, None]
    qq = np.tile(np.arange(NQ), (K, 1))
    df = pd.DataFrame({"y": Y[valid], "x": X[valid],
                       "cb": np.repeat(np.arange(K), NQ).reshape(K, NQ)[valid],
                       "bqt": ((b[:, None] * 3 + terc_c[ci][:, None]) * NQ + qq)[valid],
                       "bqd": ((b[:, None] * 200 + dep_c[ci][:, None]) * NQ + qq)[valid],
                       "dep": depcode_c[ci][:, None].repeat(NQ, 1)[valid]})
    m = pf.fepois("y ~ x | cb + bqt + bqd", data=df, vcov={"CRV1": "dep"})
    return float(m.coef()["x"]), float(m.se()["x"]), int(df.dep.nunique()), len(df)


# ----------------------------------------------------------------------------------------------------------------------
# randomisation draws
# ----------------------------------------------------------------------------------------------------------------------
def make_draws(S, include_P, nperm, seed):
    """-> int array (nperm, nS) of placebo month indices (UNTREATED for communes not drawn as treated)."""
    rng = np.random.default_rng(seed)
    role = S.role.values
    inc = np.isin(role, ["T", "C", "P"]) if include_P else np.isin(role, ["T", "C"])
    treated = np.isin(role, ["T", "P"]) if include_P else (role == "T")
    cells = {}
    for i in np.where(inc)[0]:
        cells.setdefault((S.dep.iat[i], int(S.terc.iat[i])), []).append(i)
    plan = []
    for key, mem in cells.items():
        mem = np.array(mem)
        tmem = mem[treated[mem]]
        if len(tmem) == 0:
            continue
        plan.append((mem, S.fake.values[tmem].copy()))
    draws = np.full((nperm, len(S)), UNTREATED, dtype=np.int32)
    for r in range(nperm):
        for mem, dates in plan:
            chosen = rng.choice(mem, size=len(dates), replace=False)
            draws[r, chosen] = rng.permutation(dates)
    info = {"n_cells_with_treated": len(plan), "n_cells_total": len(cells),
            "treated_per_cell": {"min": int(min(len(d) for _, d in plan)), "median": float(np.median([len(d) for _, d in plan])),
                                 "max": int(max(len(d) for _, d in plan))},
            "cell_size": {"min": int(min(len(m) for m, _ in plan)), "median": float(np.median([len(m) for m, _ in plan])),
                          "max": int(max(len(m) for m, _ in plan))},
            "cells_where_all_communes_treated": int(sum(len(m) == len(d) for m, d in plan))}
    return draws, info


_G = {}


def _worker(args):
    spec, idxs = args
    D = _G["specs"][spec]
    base = _G["base"][spec]
    out = []
    for i in idxs:
        cl = collapse(D["R"], _G["draws"][D["sample"]][i], D["terc"], D["dep"], D["win"], D["tb"], _G["ndep"])
        out.append((i, solve(cl, warm=base, tol=1e-9)["delta"]))
    return out


def summarize(draws, est):
    p25, p975 = np.percentile(draws, [2.5, 97.5])
    return {"n_draws": int(len(draws)), "p2.5": float(p25), "p97.5": float(p975), "centre_midpoint_of_interval": float((p25 + p975) / 2),
            "mean": float(draws.mean()), "median": float(np.median(draws)), "sd": float(draws.std(ddof=1)),
            "half_width": float((p975 - p25) / 2), "placebo_estimate_inside_interval": bool(p25 <= est <= p975),
            "two_sided_rand_p_about_mean": float((np.sum(np.abs(draws - draws.mean()) >= abs(est - draws.mean())) + 1) / (len(draws) + 1))}


def popdist(s):
    v = s.pop21.values
    q = np.percentile(v, [0, 5, 25, 50, 75, 95, 100])
    return {"n": int(len(v)), "min": float(q[0]), "p5": float(q[1]), "p25": float(q[2]), "median": float(q[3]), "p75": float(q[4]),
            "p95": float(q[5]), "max": float(q[6]), "mean": float(v.mean()), "total": float(v.sum()),
            "n_by_tercile": {int(k): int(n) for k, n in s.terc.value_counts().sort_index().items()}}


# ----------------------------------------------------------------------------------------------------------------------
def main():
    t0 = time.time()
    res = {"script": "scripts/revival/r53b_switch_off_safety_gate.py", "seed": SEED, "n_permutations": NPERM,
           "labels": "all numbers are FILE (computed from files on disk in this run)", "bands": BAND_DESC,
           "window": "2014Q1-2019Q4 (24 quarters)", "placebo_date": "own detected month minus 48 months (2018-01..2019-12 for treated)"}
    cog = r53.Cog()
    S, info = build_frame()
    res["frame_info"] = info
    print("frame", info, flush=True)

    # ---- accident records (filtered at load)
    F = pd.concat([load_year_filtered_b(y, S, cog) for y in YEARS], ignore_index=True)
    assert (F.date < F.cutoff).all() and (F.date < WIN_END).all()
    assert set(F.role.unique()) <= {"T", "C", "P"}
    print("loaded", len(F), f"{time.time()-t0:.0f}s", flush=True)
    acc, kh = build_cubes(F, S)

    dep_codes = sorted(S.dep.unique())
    depmap = {d: i for i, d in enumerate(dep_codes)}
    dep_c = S.dep.map(depmap).values.astype(int)
    ndep = len(dep_codes)
    assert ndep < 200
    terc_c = S.terc.values
    win_c = S.win.values
    isT = (S.role == "T").values; isC = (S.role == "C").values; isP = (S.role == "P").values

    # ---- descriptive tables (main sets T and C only)
    desc = {}
    for nm, m in (("treated", isT), ("comparison", isC)):
        s = S[m]
        desc[nm] = {"n_communes": int(m.sum()), "n_departements": int(s.dep.nunique()), "population_2021": popdist(s),
                    "builtup_injury_accidents_2014_2019": {b: int(acc[m, BAND_ID[b], :].sum()) for b in BAND_ID},
                    "builtup_killed_or_hospitalised_victims_2014_2019": {b: int(kh[m, BAND_ID[b], :].sum()) for b in BAND_ID},
                    "n_communes_with_any_accident_in_three_bands": int((acc[m].sum((1, 2)) > 0).sum()),
                    "n_communes_with_night_accident": int((acc[m, 0, :].sum(1) > 0).sum()),
                    "n_communes_with_evening_accident": int((acc[m, 1, :].sum(1) > 0).sum()),
                    "n_communes_with_day_accident": int((acc[m, 2, :].sum(1) > 0).sum())}
    desc["comparison_by_class"] = S[isC].cls.value_counts().to_dict()
    desc["treated_by_class"] = S[isT].cls.value_counts().to_dict()
    desc["treated_placebo_month_distribution"] = {f"{T0 + int(m) // 12}-{int(m) % 12 + 1:02d}": int(n)
                                                   for m, n in S[isT].fake.value_counts().sort_index().items()}
    # arithmetic for the later estimate (treated communes, no post-period data)
    nT = int(isT.sum()); tot_night = float(acc[isT, 0, :].sum())
    desc["arithmetic_for_later_estimate"] = {
        "n_treated_communes": nT, "n_treated_with_ge1_night_accident_2014_2019": int((acc[isT, 0, :].sum(1) > 0).sum()),
        "night_accidents_2014_2019_treated": tot_night, "mean_night_accidents_per_treated_commune_year": tot_night / (nT * 6),
        "mean_night_accidents_per_treated_commune_year_among_communes_with_ge1": tot_night / (max(1, int((acc[isT, 0, :].sum(1) > 0).sum())) * 6),
        "mean_night_kh_victims_per_treated_commune_year": float(kh[isT, 0, :].sum()) / (nT * 6)}
    # pre-2022 switchers added in the variant (only accidents before own window end)
    desc["variant_added_pre2022_switchers"] = {
        "n_communes_in_pop_range": int(isP.sum()), "n_with_usable_window": int((isP & (win_c > 0)).sum()),
        "n_with_window_shorter_than_24_quarters": int((isP & (win_c > 0) & (win_c < NQ)).sum()),
        "n_with_both_unexposed_and_exposed_quarters_in_window": int((isP & (S.fake.values >= 0) & (S.fake.values < 3 * win_c)).sum()),
        "builtup_accidents_in_own_window": {b: int(acc[isP, BAND_ID[b], :].sum()) for b in BAND_ID},
        "population_2021": popdist(S[isP]) if isP.sum() else None}
    res["samples"] = desc
    print(json.dumps(desc["treated"]), json.dumps(desc["comparison"]), flush=True)

    # ---- specifications
    samples = {"main": isT | isC, "variant": isT | isC | isP}
    draws_main, dinfo_main = make_draws(S, False, NPERM, SEED)
    draws_var, dinfo_var = make_draws(S, True, NPERM, SEED)
    res["randomisation_cells"] = {"main": dinfo_main, "variant_with_pre2022": dinfo_var,
                                  "method": "within departement x tercile cell: same number of treated; treated placebo dates of the cell re-assigned at random "
                                            "to the newly drawn treated communes; communes keep their own data windows"}
    spec_defs = {
        "night_accidents": ("main", acc, 0),
        "evening_accidents_pseudo_treated": ("main", acc, 1),
        "info_night_killed_or_hospitalised": ("main", kh, 0),
        "info_evening_killed_or_hospitalised_pseudo_treated": ("main", kh, 1),
        "info_variant_night_accidents": ("variant", acc, 0),
        "info_variant_evening_accidents_pseudo_treated": ("variant", acc, 1),
        "info_variant_night_killed_or_hospitalised": ("variant", kh, 0),
    }
    fake_main = np.where(isT, S.fake.values, UNTREATED)
    fake_var = np.where(isT | isP, S.fake.values, UNTREATED)
    specs = {}; base = {}; out = {}
    for name, (smp, cube, tb) in spec_defs.items():
        m = samples[smp]
        cube_s = np.where(m[:, None, None], cube, 0.0)
        R = make_rows(cube_s, None)
        fm = fake_main if smp == "main" else fake_var
        specs[name] = {"R": R, "terc": terc_c, "dep": dep_c, "win": win_c, "tb": tb, "sample": smp}
        cl = collapse(R, fm, terc_c, dep_c, win_c, tb, ndep)
        fit = solve(cl, tol=1e-12)
        base[name] = fit
        t1 = time.time()
        coef, se, ncl, nobs = fepois_cluster(R, fm, terc_c, dep_c, win_c, tb, dep_c)
        print(name, "own", fit["delta"], "pyfixest", coef, se, f"iters {fit['iters']} classes {cl['n_classes']} rows {len(R['ci'])} {time.time()-t1:.0f}s", flush=True)
        assert abs(coef - fit["delta"]) < 1e-5, (name, coef, fit["delta"])
        used_sample = S[m]
        out[name] = {"sample": smp, "treated_band": ["night", "evening", "day"][tb],
                     "outcome": "killed_or_hospitalised_victims" if cube is kh else "injury_accidents",
                     "n_communes": int(m.sum()), "n_treated": int(((fm != UNTREATED) & m).sum()),
                     "n_rows_commune_band": int(len(R["ci"])), "n_obs_pyfixest": nobs, "n_classes_collapsed": int(cl["n_classes"]),
                     "outcome_total_in_estimation_rows": float(R["Y"].sum()),
                     "outcome_total_in_treated_band_treated_communes": float(cube_s[(fm != UNTREATED), tb, :].sum()),
                     "coef_log_points": coef, "own_solver_coef": fit["delta"], "se_clustered_departement": se, "n_clusters": ncl,
                     "ci95_clustered_normal": [coef - 1.96 * se, coef + 1.96 * se], "pct_change_equivalent": float(np.expm1(coef) * 100),
                     "solver_iterations": fit["iters"]}
    _G["specs"] = specs; _G["base"] = base; _G["draws"] = {"main": draws_main, "variant": draws_var}; _G["ndep"] = ndep

    # ---- randomisation
    ncpu = min(4, os.cpu_count() or 1)
    for name in spec_defs:
        t1 = time.time()
        chunks = [(name, list(range(i, NPERM, ncpu))) for i in range(ncpu)]
        with mp.get_context("fork").Pool(ncpu) as pool:
            outs = pool.map(_worker, chunks)
        d = np.full(NPERM, np.nan)
        for o in outs:
            for i, v in o:
                d[i] = v
        assert np.isfinite(d).all()
        out[name]["randomisation"] = summarize(d, out[name]["coef_log_points"])
        out[name]["randomisation_draws_first_20"] = [float(x) for x in d[:20]]
        print(name, out[name]["randomisation"], f"{time.time()-t1:.0f}s", flush=True)
    res["specs"] = out

    # ---- gate
    n = out["night_accidents"]; e = out["evening_accidents_pseudo_treated"]
    rn, re_ = n["randomisation"], e["randomisation"]
    res["gate"] = {
        "bar_i_randomisation_interval_centred_within_0.03_of_zero": {
            "judged_on": {"centre_midpoint": rn["centre_midpoint_of_interval"], "mean": rn["mean"], "median": rn["median"]},
            "result": "PASS" if abs(rn["centre_midpoint_of_interval"]) <= 0.03 else "FAIL"},
        "bar_ii_placebo_estimate_inside_interval_night": {
            "judged_on": {"estimate": n["coef_log_points"], "p2.5": rn["p2.5"], "p97.5": rn["p97.5"]},
            "result": "PASS" if rn["placebo_estimate_inside_interval"] else "FAIL"},
        "bar_iii_half_width_le_0.10_night_accidents": {"judged_on": rn["half_width"], "result": "PASS" if rn["half_width"] <= 0.10 else "FAIL"},
        "bar_iv_evening_pseudo_treated_inside_own_interval": {
            "judged_on": {"estimate": e["coef_log_points"], "p2.5": re_["p2.5"], "p97.5": re_["p97.5"]},
            "result": "PASS" if re_["placebo_estimate_inside_interval"] else "FAIL"}}
    res["gate"]["all_four_pass"] = all(v["result"] == "PASS" for v in res["gate"].values() if isinstance(v, dict))
    res["runtime_seconds"] = time.time() - t0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT, json.dumps(res["gate"], indent=1), f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
