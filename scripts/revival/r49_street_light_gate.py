"""R49 street-lighting gate (pre-2022 outcome data only).

Executes the "Gate" section of results/revival/R49_STREET_LIGHT_PLAN.md.

HARD RULE (enforced in code): every radiance column and every switch-off date from 2022-01 onward is dropped/masked at load
time (load_cerema_masked). The only post-2021 information that survives is one boolean per commune,
`classifiable` (Cerema class != "HT", i.e. not "too dim"), used to count and select classifiable communes. The full Cerema
class letters (E, R, D, A combinations) are NOT kept, because they encode post-2021 events; per-band class counts are
therefore reported only as HT vs classifiable.

Inputs (all under $ZDATA/fr_lighting, default /home/user/zdata/fr_lighting):
  cerema/cerema_communes_attrs.json            Cerema commune file (outcome)
  ofgl/*recettes_fonct*.csv, *frais_personnel* OFGL receipts / personnel spending (2021)
  dgfip_balances/*_compte60612.csv             DGFiP account 60612 (electricity), 2019-2021
  banatic/banatic_members_selected.csv         BANATIC members and competences
  sirene_bands/raw_sirene_7210_siege_ods_export.csv  Sirene legal-unit headcount band (reference year 2024, see SOURCES.md)
Output: results/revival/r49_street_light_gate.json
Run: python3 scripts/revival/r49_street_light_gate.py
"""
import os, re, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ZDATA = Path(os.environ.get("ZDATA", "/home/user/zdata")) / "fr_lighting"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "revival" / "r49_street_light_gate.json"
SEED = 45
NDRAW = 1000
CUT = "2022-01"          # first masked month
T0Y = 2014               # month index 0 = 2014-01
LAST_IDX = 95            # 2021-12
PLACEBO_EVENT_IDX = (2019 - T0Y) * 12 + 8     # 2019-09
WIN_START_IDX = (2019 - T0Y) * 12 + 6         # 2019-07 (2019Q3)
WIN_END_IDX = (2020 - T0Y) * 12 + 11          # 2020-12 (2020Q4)

BAND_LABEL = {-1: "non-employer", 0: "0", 1: "1-2", 2: "3-5", 3: "6-9", 11: "10-19", 12: "20-49", 21: "50-99",
              22: "100-199", 31: "200-249", 32: "250-499", 41: "500-999", 42: "1000-1999", 51: "2000-4999",
              52: "5000-9999", 53: "10000+"}


# ----------------------------------------------------------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------------------------------------------------------
def month_idx(s):
    y, m = s.split("-")
    return (int(y) - T0Y) * 12 + int(m) - 1


def parse_pre2022_dates(v):
    """Return sorted month indices of dates strictly before 2022-01. Later dates are discarded here."""
    if v is None or str(v).strip() == "":
        return ()
    out = []
    for p in re.split(r"[,;]", str(v)):
        p = p.strip()
        if not p:
            continue
        assert re.match(r"^\d{4}-\d{2}$", p), p
        if p < CUT:
            out.append(month_idx(p))
    return tuple(sorted(out))


RAD_COLS = [f"f{y}_{m:02d}" for y in range(2014, 2022) for m in range(1, 13)]


def load_cerema_masked():
    raw = json.load(open(ZDATA / "cerema" / "cerema_communes_attrs.json"))
    rows = []
    n_ht = 0
    for r in raw:
        cls = r.get("changes_ep")
        assert cls is not None and str(cls).strip() != ""
        rec = {"code_insee": r["code_insee"], "code_dep": r["code_dep"], "population_cerema": r["population"],
               "classifiable": cls != "HT",                       # the only post-2021-derived quantity kept
               "ext_idx": parse_pre2022_dates(r["d_extinct"])}    # extinction dates < 2022-01 only
        for c in RAD_COLS:                                         # radiance months <= 2021-12 only
            rec[c] = r.get(c)
        rows.append(rec)
        n_ht += cls == "HT"
    del raw
    df = pd.DataFrame(rows)
    # --- masking checks (fail loudly) ---
    assert not [c for c in df.columns if re.match(r"^f20(2[2-9]|[3-9]\d)_", c)], "post-2021 radiance column present"
    assert not [c for c in df.columns if c.startswith("d_") or c == "changes_ep"], "raw date/class column present"
    assert df.ext_idx.map(lambda t: all(i <= LAST_IDX for i in t)).all(), "post-2021 switch-off date present"
    assert df.code_insee.notna().all() and df.code_insee.is_unique
    return df


def read_ofgl(name_glob, year=2021):
    f = next((ZDATA / "ofgl").glob(name_glob))
    d = pd.read_csv(f, sep=";", dtype=str, encoding="utf-8-sig")
    d = d[d.exer == str(year)].copy()
    for c in ("montant", "montant_bp", "ptot"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


def load_all():
    L = {}
    cer = load_cerema_masked()
    L["cerema_n"] = len(cer)
    # OFGL receipts 2021 = base population of communes with an accounting record
    rec = read_ofgl("*recettes_fonct*.csv")
    rec = rec[rec.categ.isin(["Commune", "PARIS"])]
    L["ofgl_rows_2021"] = len(rec)
    assert rec.siren.notna().all() and rec.siren.is_unique and rec.insee.notna().all() and rec.insee.is_unique
    base = rec[["siren", "insee", "dep_code", "com_name", "montant", "montant_bp", "ptot", "presence_budget"]].rename(
        columns={"montant": "receipts", "montant_bp": "receipts_bp", "ptot": "pop"})
    # personnel spending 2021
    per = read_ofgl("*frais_personnel*.csv")
    per = per[per.categ.isin(["Commune", "PARIS"])]
    assert per.siren.notna().all() and per.siren.is_unique
    base = base.merge(per[["siren", "montant"]].rename(columns={"montant": "personnel"}), on="siren", how="left", validate="1:1")
    # Sirene legal-unit band
    sir = pd.read_csv(ZDATA / "sirene_bands" / "raw_sirene_7210_siege_ods_export.csv", sep=";", dtype=str, encoding="utf-8-sig")
    sir = sir.dropna(subset=["siren"])
    assert sir.siren.is_unique
    sir["band_code"] = pd.to_numeric(sir.trancheeffectifsunitelegaletriable, errors="coerce")
    sir["band"] = sir.band_code.map(BAND_LABEL)
    sir.loc[sir.band_code.isna(), "band"] = np.nan
    L["sirene_rows"] = len(sir)
    L["sirene_band_year_counts"] = sir.anneeeffectifsunitelegale.value_counts(dropna=False).astype(int).to_dict()
    base = base.merge(sir[["siren", "band", "band_code", "anneeeffectifsunitelegale", "etatadministratifunitelegale"]],
                      on="siren", how="left", validate="1:1")
    # Cerema by INSEE code (OFGL 2021 insee vs Cerema code_insee)
    base = base.merge(cer.drop(columns=["population_cerema"]), left_on="insee", right_on="code_insee", how="left", validate="1:1",
                      indicator="cerema_merge")
    base["in_cerema"] = base.cerema_merge == "both"
    base = base.drop(columns="cerema_merge")
    # DGFiP account 60612 (net debit), principal budget and all budgets, by SIREN
    for y in (2019, 2020, 2021):
        d = pd.read_csv(ZDATA / "dgfip_balances" / f"balances_communes_{y}_compte60612.csv", sep=";", dtype=str, encoding="utf-8-sig")
        d = d.dropna(subset=["siren"])
        d["net"] = pd.to_numeric(d.obnetdeb) - pd.to_numeric(d.obnetcre)
        pr = d[d.cbudg == "1"]
        assert pr.siren.is_unique
        base = base.merge(pr[["siren", "net"]].rename(columns={"net": f"e60612_{y}"}), on="siren", how="left", validate="1:1")
        al = d.groupby("siren", as_index=False).net.sum().rename(columns={"net": f"e60612all_{y}"})
        base = base.merge(al, on="siren", how="left", validate="1:1")
        L[f"dgfip_{y}_rows"] = len(d)
        L[f"dgfip_{y}_principal_rows"] = len(pr)
    # absent from the 60612 file = no balance on 60612 = zero own spending on that account
    ecols = [c for c in base.columns if c.startswith("e60612")]
    base[ecols] = base[ecols].fillna(0.0)
    # BANATIC
    b = pd.read_csv(ZDATA / "banatic" / "banatic_members_selected.csv", dtype=str)
    b = b[(b.cat_membre == "commune") & b.siren_membre.notna()]
    b["l_strict"] = b.comp_1030_eclairage_public == "OUI"
    b["l_broad"] = b.comp_1030_eclairage_public.isin(["OUI", "délégué", "avec intérêt communautaire"])
    b["synd"] = b.nature_jur.isin(["SMF", "SMO", "SIVU", "SIVOM"])
    g = b.groupby("siren_membre").apply(lambda x: pd.Series({
        "banatic_member": True,
        "light_strict": x.l_strict.any(),
        "light_broad": x.l_broad.any(),
        "light_syndicate": (x.l_strict & x.synd).any(),
        "light_epci": (x.l_strict & ~x.synd).any()}), include_groups=False).reset_index()
    L["banatic_commune_members"] = int(len(g))
    base = base.merge(g, left_on="siren", right_on="siren_membre", how="left", validate="1:1").drop(columns="siren_membre")
    for c in ("banatic_member", "light_strict", "light_broad", "light_syndicate", "light_epci"):
        base[c] = base[c].fillna(False).astype(bool)
    return base, L


# ----------------------------------------------------------------------------------------------------------------------
# estimators
# ----------------------------------------------------------------------------------------------------------------------
def perm_within_factory(g):
    p0 = np.lexsort((np.arange(len(g)), g))

    def perm(D, rng):
        r = rng.random(len(D))
        p = np.lexsort((r, g))
        out = np.empty_like(D)
        out[p] = D[p0]
        return out
    return perm


def group_codes(dep):
    codes, uniq = pd.factorize(pd.Series(dep).astype(str))
    return codes.astype(int), len(uniq)


def ri_summary(beta, draws):
    q = np.percentile(draws, [2.5, 97.5])
    return {"ri_p2.5": float(q[0]), "ri_p97.5": float(q[1]), "ri_half_width": float((q[1] - q[0]) / 2),
            "ri_two_sided_p": float((1 + np.sum(np.abs(draws) >= abs(beta))) / (1 + len(draws))),
            "ri_draws": int(len(draws)), "ri_sd": float(np.std(draws))}


def binary_fe_contrast(y, D, dep, seed=SEED, ndraw=NDRAW):
    """OLS of y on D with department fixed effects; CR1 SE clustered by department; randomisation inference permuting D within
    department. y, D 1-d float arrays."""
    y = np.asarray(y, float); D = np.asarray(D, float)
    g, G = group_codes(dep)
    cnt = np.bincount(g, minlength=G).astype(float)
    Dbar = np.bincount(g, D, minlength=G) / cnt
    ybar = np.bincount(g, y, minlength=G) / cnt
    Dt = D - Dbar[g]; yt = y - ybar[g]
    S = Dt @ Dt
    beta = float(Dt @ yt / S)
    e = yt - beta * Dt
    U = np.bincount(g, Dt * e, minlength=G)
    n_used_g = int((np.bincount(g, np.abs(Dt) > 1e-12, minlength=G) > 0).sum())
    se = float(np.sqrt(G / (G - 1) * (U ** 2).sum()) / S)
    perm = perm_within_factory(g)
    rng = np.random.default_rng(seed)
    draws = np.empty(ndraw)
    for b in range(ndraw):
        Dp = perm(D, rng)
        Dpt = Dp - Dbar[g]
        draws[b] = (Dpt @ yt) / (Dpt @ Dpt)
    res = {"n": int(len(y)), "n_treated": int(D.sum()), "n_control": int((1 - D).sum()), "n_departments": int(G),
           "n_departments_with_both_groups": n_used_g,
           "mean_y_control": float(y[D == 0].mean()), "mean_y_treated": float(y[D == 1].mean()),
           "estimate": beta, "se_cluster_dept": se, "cr1_half_width_1.96se": 1.96 * se}
    res.update(ri_summary(beta, draws))
    return res


def event_study(Y, D, dep, years_ref=2018, seed=SEED, ndraw=NDRAW):
    """Y: n x 96 (months 2014-01..2021-12, balanced). Commune FE + department-by-month FE (closed form: balanced panel, communes
    nested in departments), regressors D_i x year dummies (reference 2018) and, separately, D_i x Post(>=2019-09). Cluster by
    department. RI permutes D within department."""
    n, T = Y.shape
    assert T == 96
    g, G = group_codes(dep)
    cnt = np.bincount(g, minlength=G).astype(float)
    M = np.zeros((G, T)); np.add.at(M, g, Y); M /= cnt[:, None]
    Yt = Y - Y.mean(1, keepdims=True) - M[g] + M.mean(1)[g][:, None]
    D = np.asarray(D, float)
    Dbar = np.bincount(g, D, minlength=G) / cnt
    Dt = D - Dbar[g]
    S = Dt @ Dt
    yr = np.repeat(np.arange(2014, 2022), 12)
    mo = np.arange(T)
    specs = {}
    years = [y for y in range(2014, 2022) if y != years_ref]
    specs["yearly"] = (np.stack([(yr == y).astype(float) for y in years], 1), [str(y) for y in years])
    specs["post_2019_09"] = ((mo >= PLACEBO_EVENT_IDX).astype(float)[:, None], ["post_2019-09"])
    perm = perm_within_factory(g)
    out = {}
    for name, (c, labels) in specs.items():
        c = c - c.mean(0, keepdims=True)
        K = c.shape[1]
        C = c.T @ c
        Z = Yt @ c
        beta = np.linalg.solve(C, Dt @ Z) / S
        e = Yt - Dt[:, None] * (c @ beta)[None, :]
        u = Dt[:, None] * (e @ c)
        U = np.zeros((G, K)); np.add.at(U, g, u)
        Ainv = np.linalg.inv(S * C)
        N = n * T
        V = Ainv @ (U.T @ U) @ Ainv * G / (G - 1) * (N - 1) / (N - K)
        se = np.sqrt(np.diag(V))
        rng = np.random.default_rng(seed)
        draws = np.empty((ndraw, K))
        for b in range(ndraw):
            Dpt = perm(D, rng) - Dbar[g]
            draws[b] = np.linalg.solve(C, Dpt @ Z) / (Dpt @ Dpt)
        out[name] = {}
        for k, lab in enumerate(labels):
            r = {"estimate_log_points": float(beta[k]), "se_cluster_dept": float(se[k])}
            r.update(ri_summary(beta[k], draws[:, k]))
            out[name][lab] = r
    out["n_communes"] = int(n); out["n_departments"] = int(G); out["n_treated"] = int(D.sum()); out["n_control"] = int((1 - D).sum())
    return out


# ----------------------------------------------------------------------------------------------------------------------
# helpers for the steps
# ----------------------------------------------------------------------------------------------------------------------
def pct(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else float(x)


def med(s):
    return pct(s.median()) if len(s) else None


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if np.isnan(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def switch_off_features(d):
    """d has ext_idx (tuple of pre-2022 extinction month indices). Placebo outcome and shares."""
    first = d.ext_idx.map(lambda t: t[0] if len(t) else np.nan)
    at_risk = d.ext_idx.map(lambda t: not any(i < WIN_START_IDX for i in t))
    outcome = d.ext_idx.map(lambda t: any(WIN_START_IDX <= i <= WIN_END_IDX for i in t))
    return first, at_risk, outcome


def radiance_matrix(d, transform="log"):
    X = d[RAD_COLS].astype(float).to_numpy()
    if transform == "log":
        ok = np.isfinite(X).all(1) & (X > 0).all(1)
        return ok, np.log(np.where(ok[:, None], X, 1.0))
    ok = np.isfinite(X).all(1)
    return ok, np.arcsinh(np.where(ok[:, None], X, 0.0))


def fit_logit(x, y, iters=50):
    X = np.column_stack([np.ones_like(x), x]); b = np.zeros(2)
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
        step = np.linalg.solve(X.T @ (X * W[:, None]) + 1e-12 * np.eye(2), X.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    return b


# ----------------------------------------------------------------------------------------------------------------------
def main():
    R = {"script": "scripts/revival/r49_street_light_gate.py", "seed": SEED, "n_draws": NDRAW,
         "masking": ("All radiance months and switch-off dates from 2022-01 onward are discarded at load. Only the boolean "
                     "`classifiable` (Cerema class != HT) derived from the full series is retained; full class letters are not."),
         "dates": {"today": "2026-12-05", "placebo_event": "2019-09", "placebo_window": "2019-07..2020-12 (2019Q3-2020Q4)",
                   "at_risk": "no extinction date before 2019-07"}}
    base, L = load_all()
    R["load_log"] = L
    # ---------------------------------------------------------------- step 1
    sir_all = base.band.value_counts(dropna=False)
    R["step1_headcount_source"] = {
        "source": ("Insee Sirene legal-unit file (legal category 7210 = commune; siege rows), read through the public OpenDataSoft "
                   "mirror public.opendatasoft.com dataset economicref-france-sirene-v3 (no key, no login); NOT through "
                   "recherche-entreprises.api.gouv.fr, which closed the connection (curl 35, 'Connection reset by peer', "
                   "ws_closed_mid_exchange at the egress proxy) on two attempts. api.insee.fr needs registration and was not used."),
        "field": "trancheEffectifsUniteLegale (legal-unit band), with anneeEffectifsUniteLegale",
        "reference_year_of_band": "2024 for every band that is filled (sirene file column anneeeffectifsunitelegale); it is the "
                                  "latest year, NOT 2021 (the year the administration judged). Data processed 2025-12 per the file.",
        "reference_year_counts_in_file": L["sirene_band_year_counts"],
        "historical_field": ("None usable: the file has only the current band and `nombreperiodesunitelegale` (number of history "
                             "periods); no earlier band values. The recherche-entreprises route that might expose history was "
                             "unreachable."),
        "base_communes_ofgl_2021": int(len(base)),
        "base_with_sirene_record": int(base.etatadministratifunitelegale.notna().sum()),
        "base_with_band_filled": int(base.band_code.notna().sum()),
        "base_band_missing": int(base.band_code.isna().sum()),
        "base_band_missing_because_no_sirene_row": int(base.etatadministratifunitelegale.isna().sum()),
        "base_siren_ceased_in_sirene": int((base.etatadministratifunitelegale == "Cessée").sum()),
        "band_counts_all_base_communes": {str(k): int(v) for k, v in sir_all.items()},
        "headcount_proxy_used": False}
    # ---------------------------------------------------------------- step 2 frame
    base["rec_le_2m"] = base.receipts <= 2e6
    base["band_s"] = base.band.fillna("missing")
    in_b = base.band.isin(["6-9", "10-19"])
    frame = base[in_b & base.rec_le_2m & base.receipts.notna()].copy()
    R["step2_frame"] = {"definition": "Sirene band in {6-9, 10-19} and OFGL 2021 consolidated operating receipts <= EUR 2,000,000",
                        "receipts_measure": "OFGL 'Recettes de fonctionnement', montant (principal + annex - flows), 2021"}
    fb = {}
    for bnd in ("6-9", "10-19"):
        a = base[base.band == bnd]
        f = frame[frame.band == bnd]
        fb[bnd] = {"N_band_all_receipts": int(len(a)), "N_receipts_le_2M": int(len(f)),
                   "N_receipts_gt_2M": int((a.receipts > 2e6).sum()),
                   "share_receipts_gt_2M": pct((a.receipts > 2e6).mean()),
                   "N_receipts_missing": int(a.receipts.isna().sum()),
                   "median_population": med(f["pop"]), "median_receipts_2021_eur": med(f.receipts),
                   "median_receipts_bp_2021_eur": med(f.receipts_bp),
                   "N_receipts_bp_le_2M_sensitivity": int(((a.receipts_bp <= 2e6)).sum()),
                   "N_in_cerema_file": int(f.in_cerema.sum()), "N_not_in_cerema_file": int((~f.in_cerema).sum()),
                   "N_too_dim_HT": int((f.in_cerema & (f.classifiable == False)).sum()),   # noqa: E712
                   "N_classifiable": int((f.in_cerema & (f.classifiable == True)).sum())}  # noqa: E712
        fb[bnd]["share_too_dim_among_in_cerema"] = pct(fb[bnd]["N_too_dim_HT"] / max(fb[bnd]["N_in_cerema_file"], 1))
        fb[bnd]["gate_bar_ge_1500_classifiable"] = bool(fb[bnd]["N_classifiable"] >= 1500)
    R["step2_frame"]["by_band"] = fb
    R["step2_frame"]["class_reporting_note"] = ("Class distribution collapsed to HT (too dim) vs classifiable. The remaining class "
                                                 "letters encode post-2021 events and a per-band tabulation of them would be a "
                                                 "post-2021 outcome comparison across exposure groups, so it is not produced.")
    # which condition binds: headcount x receipts, all communes with a filled band
    bb = base[base.band_code.notna() & base.receipts.notna()].copy()
    bb["hc_lt10"] = bb.band_code <= 3
    t = pd.crosstab(bb.hc_lt10.map({True: "headcount<10", False: "headcount>=10"}), bb.rec_le_2m.map({True: "receipts<=2M", False: "receipts>2M"}))
    R["step2_binding_condition"] = {
        "cross_tab_all_communes_with_band": {str(i): {str(j): int(t.loc[i, j]) for j in t.columns} for i in t.index},
        "note": ("communes with headcount<10 and receipts>2M lose the regulated tariff through receipts only; communes with "
                 "headcount>=10 and receipts<=2M lose it through headcount only"),
        "n_lose_by_receipts_only": int(t.loc["headcount<10", "receipts>2M"]),
        "n_lose_by_headcount_only": int(t.loc["headcount>=10", "receipts<=2M"]),
        "n_lose_by_both": int(t.loc["headcount>=10", "receipts>2M"]),
        "n_keep_eligibility_on_both_tests": int(t.loc["headcount<10", "receipts<=2M"]),
        "band_10_19": {"N": fb["10-19"]["N_band_all_receipts"], "receipts_gt_2M": fb["10-19"]["N_receipts_gt_2M"],
                       "share_receipts_gt_2M": fb["10-19"]["share_receipts_gt_2M"]},
        "band_6_9": {"N": fb["6-9"]["N_band_all_receipts"], "receipts_gt_2M": fb["6-9"]["N_receipts_gt_2M"],
                     "share_receipts_gt_2M": fb["6-9"]["share_receipts_gt_2M"]}}
    near = bb[(bb.receipts >= 1.5e6) & (bb.receipts <= 2.5e6)]
    R["step2_binding_condition"]["receipts_1.5_to_2.5M"] = {
        "N_communes_with_band": int(len(near)), "share_headcount_ge10": pct((near.band_code >= 11).mean()),
        "share_headcount_lt10": pct((near.band_code <= 3).mean()),
        "share_band_6_9": pct((near.band_code == 3).mean()), "share_band_10_19": pct((near.band_code == 11).mean())}
    # ---------------------------------------------------------------- step 5 (needed by step 3 near-line subset)
    fr = frame[frame.personnel.notna() & (frame.personnel > 0)].copy()
    fr["d1019"] = (fr.band == "10-19").astype(float)
    b0, b1 = fit_logit(np.log(fr.personnel.to_numpy()), fr.d1019.to_numpy())
    cstar = float(np.exp(-b0 / b1))
    fr["ratio"] = fr.personnel / cstar
    edges = [0.0, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.7, 2.0, 2.5, 1e9]
    fr["bin"] = pd.cut(fr.ratio, edges, right=False)
    rows = []
    for k, x in fr.groupby("bin", observed=True):
        rows.append({"ratio_to_c_star": f"[{k.left},{k.right})", "N_band_6_9": int((x.band == "6-9").sum()),
                     "N_band_10_19": int((x.band == "10-19").sum()), "share_band_10_19": pct(x.d1019.mean()),
                     "N_classifiable": int((x.in_cerema & (x.classifiable == True)).sum())})  # noqa: E712
    win = fr[(fr.ratio >= 0.7) & (fr.ratio <= 1.3)]
    lo = fr[(fr.ratio >= 0.7) & (fr.ratio < 1.0)]; hi = fr[(fr.ratio >= 1.0) & (fr.ratio <= 1.3)]
    q = lambda p: float(np.exp((np.log(p / (1 - p)) - b0) / b1) / cstar)
    R["step5_local_first_stage"] = {
        "running_variable": "OFGL 'Frais de personnel' 2021 (montant, consolidated), communes of the frame with spending > 0",
        "n_frame_with_positive_personnel": int(len(fr)),
        "conversion": ("c* = personnel spending at which a logistic fit of P(band 10-19 | band in {6-9,10-19}) on log spending equals "
                       "0.5. It is an empirical conversion from the 2024 band, NOT a legal or payroll definition of ten employees."),
        "logit_intercept": float(b0), "logit_slope_per_log_point": float(b1), "c_star_eur": cstar,
        "median_personnel_band_6_9_eur": med(fr[fr.band == "6-9"].personnel), "median_personnel_band_10_19_eur": med(fr[fr.band == "10-19"].personnel),
        "spending_ratio_at_P25": q(0.25), "spending_ratio_at_P75": q(0.75), "spending_ratio_at_P10": q(0.10), "spending_ratio_at_P90": q(0.90),
        "share_band_10_19_ratio_0.7_to_1.0": pct(lo.d1019.mean()), "share_band_10_19_ratio_1.0_to_1.3": pct(hi.d1019.mean()),
        "share_of_band_6_9_above_c_star": pct((fr[fr.band == "6-9"].ratio > 1).mean()),
        "share_of_band_10_19_below_c_star": pct((fr[fr.band == "10-19"].ratio < 1).mean()),
        "bins": rows,
        "within_plus_minus_30pct": {"N": int(len(win)), "N_band_6_9": int((win.band == "6-9").sum()), "N_band_10_19": int((win.band == "10-19").sum()),
                                    "N_in_cerema": int(win.in_cerema.sum()),
                                    "N_classifiable": int((win.in_cerema & (win.classifiable == True)).sum()),  # noqa: E712
                                    "N_classifiable_band_6_9": int((win.in_cerema & (win.classifiable == True) & (win.band == "6-9")).sum()),  # noqa: E712
                                    "N_classifiable_band_10_19": int((win.in_cerema & (win.classifiable == True) & (win.band == "10-19")).sum())},  # noqa: E712
        "reading_aid": "A sharp first stage would show share_band_10_19 jumping from near 0 to near 1 within a narrow ratio range."}
    base["near_line"] = base.siren.isin(win.siren)
    # ---------------------------------------------------------------- step 3 who pays
    def who(sub):
        n = len(sub)
        e = sub[["e60612_2019", "e60612_2020", "e60612_2021"]]
        ea = sub[["e60612all_2019", "e60612all_2020", "e60612all_2021"]]
        pos = e > 0
        pop = sub["pop"].replace(0, np.nan)
        mean_ps = (e.mean(axis=1) / pop)
        mean_ps_pos = mean_ps[(pos.any(axis=1))]
        out = {"N": int(n),
               "share_positive_all_three_years_2019_2021_principal_budget": pct(pos.all(axis=1).mean()),
               "share_positive_any_year_2019_2021_principal_budget": pct(pos.any(axis=1).mean()),
               "share_positive_2021_principal_budget": pct(pos["e60612_2021"].mean()),
               "share_positive_2019": pct(pos["e60612_2019"].mean()), "share_positive_2020": pct(pos["e60612_2020"].mean()),
               "share_positive_any_year_all_budgets": pct((ea > 0).any(axis=1).mean()),
               "share_positive_all_three_years_all_budgets": pct((ea > 0).all(axis=1).mean()),
               "median_eur_per_inhabitant_mean_2019_2021_among_positive_any_year": med(mean_ps_pos),
               "median_eur_per_inhabitant_2021_among_positive_2021": med((sub.e60612_2021 / pop)[pos["e60612_2021"]]),
               "median_eur_2021_among_positive_2021": med(sub.e60612_2021[pos["e60612_2021"]]),
               "share_in_grouping_with_lighting_competence_strict_OUI": pct(sub.light_strict.mean()),
               "share_in_grouping_with_lighting_competence_broad_incl_delegue_interet_communautaire": pct(sub.light_broad.mean()),
               "share_in_syndicate_type_grouping_with_lighting_competence": pct(sub.light_syndicate.mean()),
               "share_in_epci_type_grouping_with_lighting_competence": pct(sub.light_epci.mean()),
               "share_member_of_any_banatic_grouping": pct(sub.banatic_member.mean()),
               "share_positive_all3_and_not_in_lighting_grouping_strict": pct((pos.all(axis=1) & ~sub.light_strict).mean()),
               "share_positive_any_and_not_in_lighting_grouping_strict": pct((pos.any(axis=1) & ~sub.light_strict).mean()),
               "share_no_60612_row_in_any_of_3_years": pct((~pos.any(axis=1)).mean())}
        return out
    R["step3_who_pays"] = {
        "note": ("60612 covers buildings as well as lighting. 'Positive own spending' = net debit on account 60612 in the commune's "
                 "PRINCIPAL budget (cbudg=1) joined on SIREN; a commune with no row that year is counted as zero (the extract holds "
                 "only 60612 rows, so 'no row' = no balance on that account OR no filing; not separable). BANATIC membership is "
                 "the 2026 export, not 2021. Primary reading of the bar = positive in all three years 2019-2021; any-year and "
                 "2021-only are reported as alternatives."),
        "gate_bar": "at least half of communes near the line book electricity spending of their own"}
    for bnd in ("6-9", "10-19"):
        R["step3_who_pays"][f"band_{bnd}_frame"] = who(frame[frame.band == bnd])
        R["step3_who_pays"][f"band_{bnd}_frame_classifiable"] = who(frame[(frame.band == bnd) & frame.in_cerema & (frame.classifiable == True)])  # noqa: E712
        R["step3_who_pays"][f"band_{bnd}_within_30pct_of_c_star"] = who(win[win.band == bnd])
    R["step3_who_pays"]["frame_both_bands"] = who(frame)
    R["step3_who_pays"]["within_30pct_of_c_star_both_bands"] = who(win)
    R["step3_who_pays"]["within_30pct_of_c_star_both_bands_classifiable"] = who(win[win.in_cerema & (win.classifiable == True)])  # noqa: E712
    # ---------------------------------------------------------------- step 4
    samp = frame[frame.in_cerema & (frame.classifiable == True)].copy()  # noqa: E712
    first, at_risk, outc = switch_off_features(samp)
    samp["first_ext"] = first; samp["at_risk"] = at_risk; samp["y_placebo"] = outc.astype(float)
    # 4a
    a = {"denominator": "classifiable communes of the frame, matched to Cerema; events = extinction dates <= 2021-12 only"}
    for bnd in ("6-9", "10-19"):
        s = samp[samp.band == bnd]
        n = len(s)
        cum = {}; ann = {}; haz = {}
        for yv in range(2015, 2022):
            end = (yv - T0Y) * 12 + 11; start = (yv - T0Y) * 12
            cum[yv] = pct((s.first_ext <= end).sum() / n)
            ann[yv] = pct(((s.first_ext >= start) & (s.first_ext <= end)).sum() / n)
            atr = ((s.first_ext.isna()) | (s.first_ext >= start))
            haz[yv] = pct(((s.first_ext >= start) & (s.first_ext <= end)).sum() / max(atr.sum(), 1))
        a[f"band_{bnd}"] = {"N": int(n), "share_any_switch_off_before_2022": pct(s.first_ext.notna().mean()),
                            "cumulative_share_first_switch_off_by_end_of_year": cum,
                            "share_of_all_first_switch_off_in_year": ann,
                            "first_switch_off_rate_among_not_yet_switched_off": haz,
                            "share_with_events_before_2015_(first_ext_in_2014)": pct((s.first_ext <= 11).mean())}
    allf = frame[frame.in_cerema]
    a["sensitivity_all_frame_communes_incl_HT_share_any_before_2022"] = {
        bnd: pct(allf[allf.band == bnd].ext_idx.map(lambda t: len(t) > 0).mean()) for bnd in ("6-9", "10-19")}
    R["step4a_pre2022_switch_off_shares"] = a
    # 4b placebo
    def contrast(d, treat_band, ctrl_band):
        d = d[d.band.isin([treat_band, ctrl_band])]
        _, ar, oc = switch_off_features(d)
        d = d[ar.to_numpy()]
        y = oc[ar].astype(float).to_numpy()
        D = (d.band == treat_band).astype(float).to_numpy()
        r = binary_fe_contrast(y, D, d.code_dep.to_numpy())
        for k in ("estimate", "se_cluster_dept", "cr1_half_width_1.96se", "ri_p2.5", "ri_p97.5", "ri_half_width", "ri_sd"):
            r[k + "_pp"] = r[k] * 100
        r["gate_bar_ri_half_width_le_2.5pp"] = bool(r["ri_half_width_pp"] <= 2.5)
        return r
    R["step4b_placebo_switch_off_2019_09"] = {
        "outcome": "any extinction dated 2019-07..2020-12, among communes with no extinction before 2019-07",
        "contrast": "band 10-19 minus band 6-9, department fixed effects, SE clustered by department, RI = permute band within department",
        "main_classifiable_frame": contrast(samp, "10-19", "6-9"),
        "sensitivity_all_frame_incl_HT": contrast(allf, "10-19", "6-9")}
    # 4c event study
    ok, Y = radiance_matrix(samp, "log")
    s_es = samp[ok]
    es = event_study(Y[ok], (s_es.band == "10-19").astype(float).to_numpy(), s_es.code_dep.to_numpy())
    es["n_dropped_nonpositive_or_missing_radiance_month"] = int((~ok).sum())
    ok2, Y2 = radiance_matrix(samp, "asinh")
    es2 = event_study(Y2[ok2], (samp[ok2].band == "10-19").astype(float).to_numpy(), samp[ok2].code_dep.to_numpy())
    R["step4c_event_study_log_radiance"] = {
        "spec": ("monthly log radiance 2014-01..2021-12, commune FE + department-by-month FE, band 10-19 x year dummies relative to "
                 "2018; separate DiD post coefficient with Post = months >= 2019-09; SE clustered by department; RI permutes band "
                 "within department. Coefficients in log points (x100 = approx. percent)."),
        "main": es, "sensitivity_asinh_radiance_keeps_nonpositive_months": es2}
    # 4d fake line
    fk = base[base.band.isin(["10-19", "20-49"]) & base.rec_le_2m & base.receipts.notna() & base.in_cerema].copy()
    fk_c = fk[fk.classifiable == True]  # noqa: E712
    fk_nr = base[base.band.isin(["10-19", "20-49"]) & base.receipts.notna() & base.in_cerema]
    fk_nr_c = fk_nr[fk_nr.classifiable == True]  # noqa: E712
    R["step4d_fake_line_20_49_vs_10_19"] = {
        "N_by_band_classifiable_receipts_le_2M": fk_c.band.value_counts().astype(int).to_dict(),
        "N_by_band_classifiable_any_receipts": fk_nr_c.band.value_counts().astype(int).to_dict(),
        "placebo_switch_off_2019_09_receipts_le_2M": contrast(fk_c, "20-49", "10-19"),
        "placebo_switch_off_2019_09_any_receipts_sensitivity": contrast(fk_nr_c, "20-49", "10-19")}
    ok3, Y3 = radiance_matrix(fk_c, "log")
    f3 = fk_c[ok3]
    R["step4d_fake_line_20_49_vs_10_19"]["event_study_log_radiance_receipts_le_2M"] = event_study(
        Y3[ok3], (f3.band == "20-49").astype(float).to_numpy(), f3.code_dep.to_numpy())
    # ---------------------------------------------------------------- gate summary (numbers against bars; no verdict)
    mainc = R["step4b_placebo_switch_off_2019_09"]["main_classifiable_frame"]
    w3 = R["step3_who_pays"]
    R["gate_summary"] = {
        "note": "Numbers against the pre-specified bars. No recommendation is made here.",
        "classifiable_N_per_band": {b: {"N": fb[b]["N_classifiable"], "bar": 1500, "above_bar": fb[b]["gate_bar_ge_1500_classifiable"]} for b in fb},
        "placebo_2019_09_ri_half_width_pp": {"value": mainc["ri_half_width_pp"], "bar": 2.5, "at_or_below_bar": mainc["gate_bar_ri_half_width_le_2.5pp"],
                                             "estimate_pp": mainc["estimate_pp"]},
        "own_electricity_spending_share_primary_all_three_years": {
            "frame_6_9": w3["band_6-9_frame"]["share_positive_all_three_years_2019_2021_principal_budget"],
            "frame_10_19": w3["band_10-19_frame"]["share_positive_all_three_years_2019_2021_principal_budget"],
            "within_30pct_both_bands": w3["within_30pct_of_c_star_both_bands"]["share_positive_all_three_years_2019_2021_principal_budget"],
            "bar": 0.5},
        "share_in_grouping_with_lighting_competence_strict": {
            "frame_6_9": w3["band_6-9_frame"]["share_in_grouping_with_lighting_competence_strict_OUI"],
            "frame_10_19": w3["band_10-19_frame"]["share_in_grouping_with_lighting_competence_strict_OUI"],
            "within_30pct_both_bands": w3["within_30pct_of_c_star_both_bands"]["share_in_grouping_with_lighting_competence_strict_OUI"]},
        "pretrend_log_radiance_yearly_vs_2018": {k: {"est": v["estimate_log_points"], "se": v["se_cluster_dept"], "ri_hw": v["ri_half_width"]}
                                                  for k, v in es["yearly"].items()},
        "placebo_post_log_radiance": {"est": es["post_2019_09"]["post_2019-09"]["estimate_log_points"], "se": es["post_2019_09"]["post_2019-09"]["se_cluster_dept"],
                                      "ri_half_width": es["post_2019_09"]["post_2019-09"]["ri_half_width"]}}
    R["step1_headcount_source"]["frame_siren_ceased_in_sirene"] = int((frame.etatadministratifunitelegale == "Cessée").sum())
    R["step1_headcount_source"]["frame_siren_ceased_by_band"] = {b: int(((frame.band == b) & (frame.etatadministratifunitelegale == "Cessée")).sum()) for b in ("6-9", "10-19")}
    # ---------------------------------------------------------------- caveats
    R["caveats"] = [
        "Headcount band is the 2024 legal-unit band from Sirene (via an OpenDataSoft mirror), not the 2021/2022 band the administration used; communes can have changed band. Only the current band is available.",
        "recherche-entreprises.api.gouv.fr was unreachable from this machine (connection reset); not bypassed.",
        "Communes whose SIREN changed or ceased (mergers into communes nouvelles) have no band and are excluded; no INSEE-code fallback was used because it would attach the merged entity's band to an old commune.",
        "Receipts = OFGL consolidated 'Recettes de fonctionnement' 2021; the legal test (recettes reelles de fonctionnement, which entity) is not verified.",
        "'Classifiable' (Cerema class != HT) is computed by Cerema from the full 2014-2025 series; using it as a sample filter imports a post-2021-derived selection. A sensitivity on all frame communes is given for the switch-off placebo only.",
        "Cerema switch-off events are detected dates, not observed schedule changes; satellite passes after midnight; dates before 2015 are sparse and may reflect algorithm start-up.",
        "The 2019-09 placebo window mirrors the 2022Q3-2023Q4 window of the plan; 'not switched off before' = no extinction dated before 2019-07.",
        "RI permutes the band label within department keeping band counts per department fixed; the sharp null it tests is no association of band with the outcome, so its draws are centred near zero by construction. The CR1 half-width is shown only for comparison.",
        "SE: CR1 clustered by department with G/(G-1) correction; commune and department-by-month fixed effects are nested in departments (no extra dof penalty).",
        "60612 covers building electricity as well as lighting; absent rows treated as zero; BANATIC is the 2026 export; the grouping paying the lighting bill is inferred from competence, not observed.",
        "The conversion from personnel spending to ten employees is an empirical logistic crossing against the 2024 band, not a payroll rule; personnel spending includes part-time and contractual staff and annex budgets.",
        "Per-band tabulation of Cerema class letters other than HT is deliberately not produced (would reveal post-2021 outcomes by exposure group)."]
    json.dump(clean(R), open(OUT, "w"), indent=1, ensure_ascii=False)
    # concise console summary (pre-2022 quantities and frame counts only)
    print("frame:", {b: (v["N_receipts_le_2M"], v["N_classifiable"]) for b, v in fb.items()})
    print("4b main:", {k: R["step4b_placebo_switch_off_2019_09"]["main_classifiable_frame"][k] for k in
                       ("n", "estimate_pp", "se_cluster_dept_pp", "ri_half_width_pp", "ri_two_sided_p")})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
