"""R64b: who converts an award into buses (2022 Clean School Bus rebate lottery).
Executes step 3 of results/revival/R64_LOTTERY_PAPER_PLAN.md as specified in the executor brief of 2026-12-05.

Run:  python3 -I scripts/revival/r64b_school_bus_conversion.py
Output: results/revival/r64b_school_bus_conversion.json

Reuses scripts/revival/r54c_school_bus_pool.py (and through it r54b and r54) for loaders, helpers, constants and the output
definitions. r54c builds its sample frame inside main(), so the lines that build it (sample of prioritised applicants, exact
winner IDs, covariates, application-type "pool", state x application-type cells) are copied here unchanged. Earlier scripts and
outputs are not edited.

Groups (fixed before computing; defined on the full prioritised applicant sample, winners and losers pooled = r54c's `main_`):
  enrolment terciles (CCD 2021-22 enrolment), locale in four classes (NCES EDGE 2021-22 locale code // 10: 1 city, 2 suburb,
  3 town, 4 rural), child-poverty terciles (SAIPE 2020, as in R54). Tercile cut points are the 1/3 and 2/3 sample quantiles
  (linear interpolation) of the non-missing values; low = value <= q1, middle = q1 < value <= q2, high = value > q2. Districts
  with a missing group variable form a "missing" group that is reported but left out of the equality test.
Part 1 (randomised): winner-minus-loser difference in (i) share of districts with >=1 electric bus delivered or operating (any
  source) and (ii) buses per district delivered or operating (any source), within each group, estimation sample = r54c's
  (prioritised, pool-determined, state x application-type cells with both winners and losers), FE = state x application type,
  SE clustered by state. Within a group only cells that still contain both winners and losers carry information (identical to
  dropping them). Equality across groups: permutation of winner status within state x application type cell over the whole
  estimation sample (1,000 draws, seed 45); statistic = variance (ddof = 1) of the group-specific differences (missing group
  excluded); p = (1 + #{perm stat >= observed}) / 1001. Not an F statistic.
Part 2 (descriptive, winners only): prioritised selectees in the WRI district sheet whose award is not entirely non-electric
  (fuel_class electric_only or mixed_or_undetermined), as in r54b's conversion table; by the same groups.
Part 3: sentences quoted from saved agency / inspector-general reports; each quote is checked by machine against the PDF page.
"""
import importlib.util, json, math, re, subprocess
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r54c", ROOT / "scripts" / "revival" / "r54c_school_bus_pool.py")
r54c = importlib.util.module_from_spec(spec); spec.loader.exec_module(r54c)
r54b = r54c.r54b
r54 = r54c.r54
make_perms, ri_diff, demean, rnd = r54.make_perms, r54.ri_diff, r54.demean, r54.rnd
fe_ols2, informative_cells = r54c.fe_ols2, r54c.informative_cells
EPA, CROSSWALK, SEED, NDRAW, HEAD = r54c.EPA, r54c.CROSSWALK, r54c.SEED, r54c.NDRAW, r54c.HEAD
Q_SELECTION = r54b.Q_SELECTION
OUT = ROOT / "results" / "revival" / "r64b_school_bus_conversion.json"
R54C_JSON = ROOT / "results" / "revival" / "r54c_school_bus_pool.json"
R54B_JSON = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
REPORTS = Path("/home/user/zdata/school_bus/epa/reports")
R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md (step 3, R64b)", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW}
NOTES = []


# --------------------------------------------------------------------------- groups
def make_groups(main_):
    """Return (group-assigning function, cut-point info). Cut points come from the pooled sample `main_` only."""
    spec_ = {}
    for name, col in [("enrolment", "enrol"), ("child_poverty", "pov_rate")]:
        v = main_[col].dropna().astype(float)
        q1, q2 = float(v.quantile(1 / 3)), float(v.quantile(2 / 3))
        spec_[name] = {"var": col, "q1": q1, "q2": q2, "min": float(v.min()), "max": float(v.max()), "n_nonmissing": int(len(v)),
                       "source": {"enrolment": "CCD 2021-22 enrolment", "child_poverty": "SAIPE 2020 child-poverty rate (district)"}[name]}

    def assign(df):
        out = {}
        for name in ["enrolment", "child_poverty"]:
            s = spec_[name]; v = df[s["var"]].astype(float)
            g = np.where(v.isna(), "missing", np.where(v <= s["q1"], "low", np.where(v <= s["q2"], "middle", "high")))
            out[name] = pd.Series(g, index=df.index)
        lb = df.locale.map(lambda x: np.nan if pd.isna(x) else int(x) // 10)
        out["locale"] = lb.map({1: "city", 2: "suburb", 3: "town", 4: "rural"}).fillna("missing")
        return out
    order = {"enrolment": ["low", "middle", "high", "missing"], "child_poverty": ["low", "middle", "high", "missing"],
             "locale": ["city", "suburb", "town", "rural", "missing"]}
    cuts = {"enrolment": {"cut_points_t1_t2": [rnd(spec_["enrolment"]["q1"]), rnd(spec_["enrolment"]["q2"])], "range": [spec_["enrolment"]["min"], spec_["enrolment"]["max"]],
                          "n_nonmissing": spec_["enrolment"]["n_nonmissing"], "source": spec_["enrolment"]["source"]},
            "child_poverty": {"cut_points_t1_t2": [rnd(spec_["child_poverty"]["q1"]), rnd(spec_["child_poverty"]["q2"])], "range": [rnd(spec_["child_poverty"]["min"]), rnd(spec_["child_poverty"]["max"])],
                              "n_nonmissing": spec_["child_poverty"]["n_nonmissing"], "source": spec_["child_poverty"]["source"]},
            "locale": {"definition": "NCES EDGE 2021-22 locale code // 10: 1 city, 2 suburb, 3 town, 4 rural (all sub-codes pooled)"},
            "tercile_rule": "low: value <= 1/3 quantile; middle: between; high: value > 2/3 quantile; quantiles of the non-missing values in the pooled prioritised applicant sample (winners and losers)"}
    return assign, order, cuts


# --------------------------------------------------------------------------- estimation
def group_fe_diff(g, y):
    """FE regression (state x application-type cells, informative within the group), state-clustered SE. Returns dict or None."""
    g = g.copy(); g["_y"] = y
    gi, ct, keep = informative_cells(g, "cell")
    if len(gi) == 0 or gi.win.sum() == 0 or (1 - gi.win).sum() == 0:
        return None
    try:
        m, k, cl = fe_ols2(gi._y.values.astype(float), gi[["win"]], gi.cell.values, gi.state.values)
    except ZeroDivisionError:      # as many regressors (cell dummies) as observations: no residual degrees of freedom
        return {"winner_minus_loser": None, "se_state_clustered": None, "p_cluster": None, "N_used": int(len(gi)), "winners_used": int(gi.win.sum()),
                "losers_used": int((1 - gi.win).sum()), "cells_used": int(len(keep)), "states_used": int(gi.state.nunique()), "_raw": float("nan"),
                "note": "no residual degrees of freedom (cells >= observations); difference not estimable with FE"}
    return {"winner_minus_loser": rnd(m.params[1]), "se_state_clustered": rnd(m.bse[1]), "p_cluster": rnd(m.pvalues[1]),
            "N_used": int(len(gi)), "winners_used": int(gi.win.sum()), "losers_used": int((1 - gi.win).sum()),
            "cells_used": int(len(keep)), "states_used": int(gi.state.nunique()), "_raw": float(m.params[1])}


def fwl_beta(y, w, lab):
    yd = demean(y, lab); wd = demean(w, lab)
    return float((wd @ yd) / (wd @ wd)) if (wd @ wd) > 0 else float("nan")


def perm_betas(y, Wp, lab):
    """Betas for each permuted status row Wp (ndraw x n), FE = lab (cell labels)."""
    Wd = Wp - pd.DataFrame(Wp.T).groupby(np.asarray(lab)).transform("mean").values.T
    yd = demean(y, lab)
    den = (Wd * Wd).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Wd @ yd) / den, np.nan)


def lv(sd, o):
    return {"share_with_ge1": rnd((sd[o] > 0).mean()), "mean_buses": rnd(sd[o].mean())} if len(sd) else None


def main():
    global R
    # ======================= inputs and sample frame (r54c main(), copied unchanged except where marked)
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

    # pool (= application type) assignment, r54c rule
    wl_i = w22.set_index("id"); mi = matched.set_index("key")
    pool = {}
    for i in main_.id:
        if i in wl_i.index:
            r = wl_i.loc[i]
            if r.n_total <= 0 or r.n_cng + r.n_propane + r.n_electric != r.n_total: pool[i] = "undetermined"
            elif r.n_cng + r.n_propane == 0: pool[i] = "zero-emission"
            else: pool[i] = "clean"
        else:
            r = mi.loc[i]
            if r.fuel_class == "electric_only": pool[i] = "zero-emission"
            elif r.fuel_class == "non_electric": pool[i] = "clean"
            elif r.fuel_class == "mixed_or_undetermined": pool[i] = "clean" if r.electric_buses_max < r.buses else "undetermined"
            else: pool[i] = "undetermined"
    main_["pool"] = main_.id.map(pool)
    main_["cell"] = main_.state + "|" + main_.pool
    det = main_[main_.pool != "undetermined"].copy()
    sp, ctp, keepp = informative_cells(det, "cell")         # r54c estimation sample
    assert len(sp) == 1248 and int(sp.win.sum()) == 357, (len(sp), int(sp.win.sum()))

    # ======================= groups on the pooled prioritised sample
    assign, order, cuts = make_groups(main_)
    gm_main = assign(main_)
    for s_ in order: main_["g_" + s_] = gm_main[s_]
    sp = sp.merge(main_[["id"] + ["g_" + s_ for s_ in order]], on="id", how="left")
    assert len(sp) == 1248 and sp["g_enrolment"].notna().all()
    R["sample_definitions"] = {
        "groups_defined_on": "r54c main_: prioritised applicants (selectees matched exactly + waitlisted), in the WRI district sheet, with a state; winners and losers pooled",
        "N_pooled_sample": int(len(main_)), "winners": int(main_.win.sum()), "losers": int((1 - main_.win).sum()),
        "part1_estimation_sample": "r54c: pool-determined prioritised applicants in state x application-type cells holding both winners and losers",
        "part1_N": int(len(sp)), "part1_winners": int(sp.win.sum()), "part1_losers": int((1 - sp.win).sum()),
        "cut_points": cuts}

    # ======================= group sizes
    sizes = {}
    for s_, labs in order.items():
        rows = {}
        for lab in labs:
            gmn = main_[main_["g_" + s_] == lab]; gsp = sp[sp["g_" + s_] == lab]
            rows[lab] = {"pooled_sample": {"winners": int(gmn.win.sum()), "losers": int((1 - gmn.win).sum()), "total": int(len(gmn))},
                         "part1_estimation_sample": {"winners": int(gsp.win.sum()), "losers": int((1 - gsp.win).sum()), "total": int(len(gsp))}}
        sizes[s_] = rows
    R["group_sizes"] = sizes

    # ======================= PART 1
    P = make_perms(sp.cell.values, NDRAW, SEED)          # same permutations as r54c's diffs()
    sp["y_share"] = (sp[HEAD] > 0).astype(float); sp["y_buses"] = sp[HEAD].astype(float)
    sp["any_committed"] = (sp["all_committed"] > 0).astype(float)
    outs = {"share_with_ge1_electric_bus_delivered_or_operating": "y_share", "buses_per_district_delivered_or_operating": "y_buses"}
    part1 = {}
    for s_, labs in order.items():
        res = {"groups": {}, "equality_test": {}}
        idx = {lab: np.where(sp["g_" + s_].values == lab)[0] for lab in labs}
        used = []
        for lab in labs:
            g = sp.iloc[idx[lab]]
            row = {"N_part1": int(len(g)), "winners": int(g.win.sum()), "losers": int((1 - g.win).sum())}
            for oname, ycol in outs.items():
                d = group_fe_diff(g, g[ycol].values)
                row[oname] = None if d is None else {k: v for k, v in d.items() if k != "_raw"}
                if d is not None:
                    gi, _, _ = informative_cells(g, "cell")
                    chk = fwl_beta(gi[ycol].values.astype(float), gi.win.values.astype(float), gi.cell.values)
                    row[oname]["fwl_equals_ols"] = bool(abs(chk - d["_raw"]) < 1e-8)
                    row[oname]["_beta"] = chk
            lo = g[g.win == 0]; wi = g[g.win == 1]
            row["losers_levels"] = {"share_with_ge1_bus_delivered_or_operating_any_source": rnd((lo[HEAD] > 0).mean()) if len(lo) else None,
                                    "share_with_ge1_bus_committed_any_source": rnd((lo["all_committed"] > 0).mean()) if len(lo) else None,
                                    "mean_buses_delivered_or_operating": rnd(lo[HEAD].mean()) if len(lo) else None, "N": int(len(lo))}
            row["winners_levels"] = {"share_with_ge1_bus_delivered_or_operating_any_source": rnd((wi[HEAD] > 0).mean()) if len(wi) else None,
                                     "mean_buses_delivered_or_operating": rnd(wi[HEAD].mean()) if len(wi) else None, "N": int(len(wi))}
            res["groups"][lab] = row
        tested = [lab for lab in labs if lab != "missing" and all(res["groups"][lab][o] is not None for o in outs)]
        res["equality_test"]["groups_in_test"] = tested
        res["equality_test"]["statistic"] = "variance (ddof=1) of the group-specific winner-minus-loser differences; one-sided permutation p = (1 + #{perm >= observed}) / (draws + 1)"
        res["equality_test"]["permutation"] = f"winner status permuted within state x application-type cell over the whole part-1 estimation sample; {NDRAW} draws, seed {SEED}; same permutation matrix as r54c"
        Wp = sp.win.values.astype(float)[P]
        for oname, ycol in outs.items():
            obs = np.array([res["groups"][lab][oname]["_beta"] for lab in tested])
            perm = np.column_stack([perm_betas(sp[ycol].values[idx[lab]].astype(float), Wp[:, idx[lab]], sp.cell.values[idx[lab]]) for lab in tested])
            nanrows = int(np.isnan(perm).any(axis=1).sum())
            stat_obs = float(np.var(obs, ddof=1)); stat_p = np.nanvar(perm, axis=1, ddof=1)
            ok = ~np.isnan(perm).any(axis=1)
            pval = (1 + np.sum(stat_p[ok] >= stat_obs - 1e-12)) / (ok.sum() + 1)
            res["equality_test"][oname] = {"observed_variance_of_group_differences": rnd(stat_obs, 6), "perm_mean_variance": rnd(stat_p[ok].mean(), 6),
                                           "randomisation_p": rnd(pval, 4), "draws_used": int(ok.sum()), "draws_with_undefined_group_difference": nanrows}
            for j, lab in enumerate(tested):
                pg = perm[ok, j]; b0 = obs[j]
                res["groups"][lab][oname]["randomisation_p_group_difference_zero"] = rnd((1 + np.sum(np.abs(pg) >= abs(b0) - 1e-12)) / (len(pg) + 1), 4)
        for lab in labs:
            for oname in outs:
                if res["groups"][lab][oname] is not None: res["groups"][lab][oname].pop("_beta", None)
        part1[s_] = res
    R["part1_randomised"] = {"outcome_source": "WRI v10, electric buses delivered or operating (statuses Delivered + Operating), any funding source, per district",
                             "fixed_effects": "state x application type (r54c 'pool'); SE clustered by state", "by_split": part1}

    # ======================= PART 2 (descriptive, winners only)
    ew_keys = set(matched[matched.fuel_class != "non_electric"].key)
    win_all = main_[main_.win == 1]
    ew = win_all[win_all.id.isin(ew_keys)].copy()
    ew["no_round_bus"] = (ew["rebate2022_delivered_or_operating"] == 0)
    ew["no_bus_any_stage"] = (ew["rebate2022_committed"] == 0)
    ew["awarded_buses"] = ew.id.map(mi.buses).astype(float)
    b1 = buses[buses.f_rebate2022 & buses.key.isin(set(ew.id))].copy()
    b1["dq"] = b1["3r. Quarter delivered"].map(r54.qidx)
    fd = b1.groupby("key").dq.min().dropna()
    ew["months"] = ew.id.map(3 * (fd - Q_SELECTION))
    for s_ in order: ew["g_" + s_] = ew.id.map(main_.set_index("id")["g_" + s_])

    def share(x):
        n = int(len(x)); k = int(x.sum())
        if n == 0: return {"n": 0, "k": 0, "share": None, "se_binomial": None}
        p = k / n
        return {"n": n, "k": k, "share": rnd(p), "se_binomial": rnd(math.sqrt(p * (1 - p) / n))}

    def p2_row(g):
        m = g.months.dropna()
        return {"N_winners_electric_or_mixed_awards": int(len(g)),
                "no_bus_from_2022_round_delivered_or_operating": share(g.no_round_bus),
                "no_bus_from_2022_round_at_any_stage_(withdrawn_or_never_ordered)": share(g.no_bus_any_stage),
                "months_selection_to_first_delivery": {"districts_with_delivery_date": int(len(m)), "median": rnd(m.median()) if len(m) else None,
                                                       "q25": rnd(m.quantile(.25)) if len(m) else None, "q75": rnd(m.quantile(.75)) if len(m) else None},
                "awarded_buses_per_district": {"mean": rnd(g.awarded_buses.mean()) if len(g) else None, "median": rnd(g.awarded_buses.median()) if len(g) else None,
                                               "q25": rnd(g.awarded_buses.quantile(.25)) if len(g) else None, "q75": rnd(g.awarded_buses.quantile(.75)) if len(g) else None}}
    part2 = {"overall": p2_row(ew), "by_split": {}}
    for s_, labs in order.items():
        part2["by_split"][s_] = {lab: p2_row(ew[ew["g_" + s_] == lab]) for lab in labs}
        assert sum(part2["by_split"][s_][lab]["N_winners_electric_or_mixed_awards"] for lab in labs) == len(ew)
    R["part2_descriptive_winners_only"] = {
        "sample": "prioritised selectees (exact crosswalk match) in the WRI district sheet whose award is electric_only or mixed_or_undetermined (as r54b conversion table); all winners in the pooled sample, not restricted to part-1 estimation sample",
        "definitions": {"no_bus_from_2022_round_delivered_or_operating": "no WRI bus funded by CSB Rebate Round 1 with status Delivered or Operating",
                        "no_bus_at_any_stage": "no WRI bus funded by CSB Rebate Round 1 with status Awarded, Ordered, Delivered or Operating (WRI has no 'withdrawn' status: such districts have no row)",
                        "months": "per district, 3 x (quarter of earliest recorded '3r. Quarter delivered' among its 2022-round buses minus 2022 Q4, quarter of the 2022-10-26 selection); quarter resolution; districts without a recorded delivery quarter are not in the median/quartiles",
                        "awarded_buses": "selectee file (crosswalk 'buses') at selection, as awarded (withdrawals counted)"},
        "inference": "counts and shares with binomial SE sqrt(p(1-p)/n) only", **part2}

    # ======================= PART 3 (quotes from saved documents, machine-checked against the PDF page)
    def page_text(pdf, page):
        t = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(REPORTS / pdf), "-"], capture_output=True, text=True, check=True).stdout
        return re.sub(r"\s+", " ", t)
    quotes = [
        ("P1019JFZ.pdf", "EPA Clean School Bus Program Third Report to Congress (FY2023, EPA-420-R-24-001, Feb 2024), agency report", 18,
         "The most frequently cited reasons for withdrawal were school boards voting against projects for various reasons, including challenges coordinating with electric utilities, sometimes lengthy and costly electric infrastructure upgrades required to install EVSE, or concerns around the maintenance and range of electric buses."),
        ("P1019JFZ.pdf", "EPA Clean School Bus Program Third Report to Congress (FY2023, EPA-420-R-24-001, Feb 2024), agency report", 18,
         "In other cases, school boards voted against projects because bus and infrastructure prices greatly exceeded rebate funds and the selectee was not able to cover remaining bus and infrastructure costs."),
        ("P1019JFZ.pdf", "EPA Clean School Bus Program Third Report to Congress (FY2023, EPA-420-R-24-001, Feb 2024), agency report", 17,
         "Reasons for extension requests included review needed from a school board or other entity to proceed with the rebate award, manufacturer or supplier issues and delays, utility-related issues and delays, a change in point of contact, and a change in buses to be replaced"),
        ("420r25004.pdf", "EPA Clean School Bus Program Fourth Report to Congress (FY2024, EPA-420-R-25-004, Jan 2025), agency report", 13,
         "The majority of withdrawn applications (76 percent or 41 applicants) cited school boards had declined or schools had voted against CSB projects."),
        ("full_report_-_25-p-0007.pdf", "EPA Office of Inspector General, Report 25-P-0007 (4 Dec 2024), restating its Report 24-P-0012", 12,
         "In EPA OIG Report No. 24-P-0012, The EPA Clean School Bus Program Could Be Impacted by Utility Delays, issued on December 27, 2023, we found that there were no significant supply chain issues or production delays that impacted the EPA's efforts to disburse funds through the first round of the CSB Program's funding, pursuant to section 71101 of the IIJA.")]
    q_out = []
    for pdf, doc, pg, txt in quotes:
        found = re.sub(r"\s+", " ", txt) in page_text(pdf, pg).replace("’", "'")
        q_out.append({"document": doc, "file": f"/home/user/zdata/school_bus/epa/reports/{pdf}", "pdf_page": pg, "text": txt, "verified_verbatim_on_pdf_page_by_pdftotext": bool(found)})
        assert found, (pdf, pg)
    R["part3_context_quotes"] = {
        "quotes": q_out,
        "limits": ["The quote from 25-P-0007 states that no supply or production delays were found (a finding about supply), not a reason for a withdrawal.",
                   "The extension-request sentence in the Third Report has no final full stop in the PDF text; none added.",
                   "No sentence on matching funds as such or on agency staff capacity as a reason for district withdrawals or delays was found by keyword search (withdr, interconnect, utilit, supply chain, matching, staff, capacity, delay, extension) in the saved reports; the price-exceeds-rebate sentence is the nearest on district co-funding.",
                   "Saved under /home/user/zdata/school_bus/epa/reports/ and searched: Second, Third, Fourth Reports to Congress; OIG 24-E-0050 (selection controls) and 25-P-0007. OIG 24-P-0012, 24-N-0013 and GAO-25-106887 are not saved there and were not read; no web access used.",
                   "Page numbers are PDF page indices (pdftotext -f/-l), not necessarily the printed folios."]}

    # ======================= VERIFICATION
    V = {}
    old = json.load(open(R54C_JSON))["headline_with_state_x_pool_FE"]
    one = {}
    mism = []
    P_one = P
    for kind, ycol in [("share_with_ge1", "y_share"), ("mean_buses", "y_buses")]:
        key = f"{HEAD}|{kind}"
        d = group_fe_diff(sp, sp[ycol].values)
        b, bp, p = ri_diff(sp[ycol].values.astype(float), sp.win.values, sp.cell.values, P_one)
        one[key] = {"this_script_single_group": {"winner_minus_loser": d["winner_minus_loser"], "se_state_clustered": d["se_state_clustered"], "p_cluster": d["p_cluster"], "randomisation_p": rnd(p, 4)},
                    "r54c_json": {f: old["differences"][key][f] for f in ["winner_minus_loser", "se_state_clustered", "p_cluster", "randomisation_p"]}}
        for f in ["winner_minus_loser", "se_state_clustered", "p_cluster", "randomisation_p"]:
            if one[key]["this_script_single_group"][f] != one[key]["r54c_json"][f]: mism.append((key, f))
    V["single_group_reproduces_r54c_headline"] = {"N": [int(len(sp)), old["N"]], "winners": [int(sp.win.sum()), old["winners"]], "comparisons": one, "mismatches": mism, "reproduces_exactly": bool(not mism and len(sp) == old["N"])}
    assert not mism
    sums = {}
    for s_, labs in order.items():
        a = sum(sizes[s_][lab]["pooled_sample"]["total"] for lab in labs); b_ = sum(sizes[s_][lab]["part1_estimation_sample"]["total"] for lab in labs)
        wa = sum(sizes[s_][lab]["pooled_sample"]["winners"] for lab in labs); wb = sum(sizes[s_][lab]["part1_estimation_sample"]["winners"] for lab in labs)
        sums[s_] = {"pooled_sum_vs_sample": [a, int(len(main_))], "pooled_winners_sum_vs_sample": [wa, int(main_.win.sum())],
                    "part1_sum_vs_sample": [b_, int(len(sp))], "part1_winners_sum_vs_sample": [wb, int(sp.win.sum())]}
        assert a == len(main_) and b_ == len(sp) and wa == int(main_.win.sum()) and wb == int(sp.win.sum())
    V["group_sizes_sum_to_sample"] = sums
    # hand-computed raw difference, largest locale group (plain loops over rows, no fixed effects)
    big = max([l for l in order["locale"] if l != "missing"], key=lambda l: sizes["locale"][l]["part1_estimation_sample"]["total"])
    g = sp[sp.g_locale == big]
    sw = sl = nw = nl = 0.0; kw = kl = 0
    for w_, v_ in zip(g.win.tolist(), g[HEAD].tolist()):
        if w_ == 1: sw += v_; nw += 1; kw += (v_ > 0)
        else: sl += v_; nl += 1; kl += (v_ > 0)
    hand_b, hand_s = sw / nw - sl / nl, kw / nw - kl / nl
    V["hand_computed_group_difference_raw"] = {
        "split_group": f"locale = {big}", "winners": int(nw), "losers": int(nl), "sum_buses_winners": sw, "sum_buses_losers": sl, "winners_with_bus": int(kw), "losers_with_bus": int(kl),
        "raw_difference_buses_per_district": rnd(hand_b), "raw_difference_share_with_bus": rnd(hand_s),
        "fixed_effects_difference_buses_per_district": part1["locale"]["groups"][big]["buses_per_district_delivered_or_operating"]["winner_minus_loser"],
        "fixed_effects_difference_share_with_bus": part1["locale"]["groups"][big]["share_with_ge1_electric_bus_delivered_or_operating"]["winner_minus_loser"],
        "note": "raw = mean(winners) - mean(losers) over all part-1 districts of the group, ignoring state x application-type cells; the FE figure compares within cells (cells without both winners and losers dropped)"}
    # part 2 pooled totals vs r54b conversion table
    ob = json.load(open(R54B_JSON))["conversion_table"]
    o2 = part2["overall"]
    V["part2_pooled_vs_r54b_conversion_table"] = {
        "N": [o2["N_winners_electric_or_mixed_awards"], ob["N"]], "N_none": [o2["no_bus_from_2022_round_delivered_or_operating"]["k"], ob["N_none"]],
        "share_none": [o2["no_bus_from_2022_round_delivered_or_operating"]["share"], ob["share_none"]],
        "districts_with_delivery_date": [o2["months_selection_to_first_delivery"]["districts_with_delivery_date"], ob["months_to_first_delivery"]["districts_with_recorded_delivery_quarter"]],
        "median_q25_q75_months": [[o2["months_selection_to_first_delivery"][k] for k in ("median", "q25", "q75")], [ob["months_to_first_delivery"][k] for k in ("median_months", "q25_months", "q75_months")]],
        "format": "[this script, R54b json]"}
    assert o2["N_winners_electric_or_mixed_awards"] == ob["N"] and o2["no_bus_from_2022_round_delivered_or_operating"]["k"] == ob["N_none"]
    R["verification"] = V

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Part 1 estimation sample is r54c's (pool-determined, state x application-type cells with both winners and losers; 357 winners, 891 losers), so the single-group result equals r54c; groups are defined on the wider pooled prioritised sample (r54c main_), as the brief requires, so group sizes in the two samples differ.",
        "Within each group, only state x application-type cells that still hold both winners and losers inform the difference; the group-level numbers of states and cells used are reported.",
        "Equality test: permutation of winner status over the whole estimation sample, group differences recomputed in every draw; statistic is the (unweighted) variance of the group-specific differences, not the F statistic of an interaction. One test per outcome per split (6 tests); no correction for multiplicity.",
        "'Missing' groups (district with no enrolment, locale or poverty value) are reported but not in the equality tests.",
        "Part 2 uses all prioritised winners in the WRI sheet with electric or mixed awards (354), not only those in the part-1 estimation sample; its terciles use the pooled-sample cut points, so they differ from r54b's winner-only terciles.",
        "Poverty: SAIPE 2020; locale: NCES EDGE 2021-22; enrolment: CCD 2021-22 (as in R54).",
        "Part 3: no GAO or OIG 24-P-0012 text is saved locally; quotes come from the saved reports only."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
