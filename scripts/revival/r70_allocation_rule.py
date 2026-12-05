"""R70: what the allocation rule cost (MODELLED). Executes results/revival/R70_ALLOCATION_RULE_PLAN.md.

Accounting on published values (results/revival/r65_parameters.csv) and the applicant lists; nothing here is an estimate of health effects.
Reuse (imported, not edited): scripts/revival/r54_school_bus_lottery.py (waitlist parser, ID handling),
scripts/revival/r65_published_benefit.py (build_sample, attach_county_class, class names), bootstrap design of r66_lottery_repairs.py item 5.

Run:  python3 -I scripts/revival/r70_allocation_rule.py
Output: results/revival/r70_allocation_rule.json
"""
import importlib.util, json, re, subprocess
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r54 = load("r54_school_bus_lottery")
r65 = load("r65_published_benefit")

OUT = ROOT / "results" / "revival" / "r70_allocation_rule.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
EXPORT = next((ZD / "epa_awards_export_user" / "raw").glob("*.xlsx"))
GUIDE = EPA / "fy22_program_guide_P1014WNH.pdf"
PARAMS = ROOT / "results" / "revival" / "r65_parameters.csv"
R65_JSON = ROOT / "results" / "revival" / "r65_published_benefit.json"
R66_JSON = ROOT / "results" / "revival" / "r66_lottery_repairs.json"
R68_JSON = ROOT / "results" / "revival" / "r68_award_records.json"
BOOT_SEED, BOOT_DRAWS = 20261205, 2000
DELIV = "all_delivered_or_operating"
CLASSES = r65.CLASSES                       # 1..6, 1 = large central metro
CN = [r65.class_name(c) for c in CLASSES]
NOTES = []
R = {"label": "MODELLED: accounting on published per-bus values (Choma, Robinson and Nadeau, PNAS 2024; results/revival/r65_parameters.csv) and the 2022 applicant lists; "
              "not an estimate of health effects of the programme",
     "plan": "results/revival/R70_ALLOCATION_RULE_PLAN.md", "run_date": "2026-12-05"}


# ================================================================================================ applicants
def applicants():
    # --- waitlist (as r54b / r66)
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and wl.id.nunique() == 1546 and not bad
    # --- May 2022 priority list (as r66)
    px = pd.read_excel(EPA / "2022-clean-school-bus-prioritized-applicant-list-2022-05.xlsx", sheet_name="List of Prioritized Districts", header=3, dtype=str)
    px["key"] = r54.id_series(px["District ID"], strict=False)[0]
    ycols = [c for c in px.columns if c.startswith(("Is the district", "Does the district"))]
    px["prior"] = px[ycols].apply(lambda r: (r == "Yes").any(), axis=1)
    pmap = px[px.key.notna()].drop_duplicates("key").set_index("key").prior
    # --- selectees: crosswalk plus the five IDs from the agency award table
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    ex = pd.read_excel(EXPORT, dtype=str); ex.columns = [c.strip() for c in ex.columns]
    ex22 = ex[ex["Funding Year"] == "2022"].copy()
    assert len(ex22) == 366
    ex22["key"] = r54.id_series(ex22["NCES District ID"], strict=False)[0]
    used = set(cw.key.dropna())
    fills = {}
    for _, r in cw[cw.match_quality == "ambiguous"].iterrows():
        cand = r.candidate_ids.split(";")
        hit = ex22[(ex22["School District State"] == r.state) & ex22.key.isin(cand) & ~ex22.key.isin(used)]
        assert len(hit) == 1, (r.row_id, len(hit))
        fills[int(r.row_id)] = hit.key.iloc[0]
    r68 = json.load(open(R68_JSON))
    assert {str(k): v for k, v in fills.items()} == r68["A1_ids"]["rerun_with_export_ids"]["overrides_applied_(crosswalk_row_id: export_ID)"]
    for rid, k in fills.items():
        cw.loc[cw.row_id == rid, "key"] = k
    assert cw.key.dropna().is_unique and not (set(cw.key.dropna()) & set(wl.id))
    cw["electric_awarded"] = np.select([cw.fuel_class == "electric_only", cw.fuel_class == "non_electric"], [cw.buses, 0], default=cw.electric_buses_max).astype(int)
    cw["electric_awarded_min"] = np.select([cw.fuel_class == "electric_only", cw.fuel_class == "non_electric"], [cw.buses, 0], default=cw.electric_buses_min).astype(int)
    cw["prior"] = cw.key.map(pmap).fillna(False).astype(bool)
    chk = cw[cw.match_quality == "exact_normalised"]
    assert ((chk.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool)) == chk.prior).all()
    sel = pd.DataFrame({"id": cw.key, "arm": "selected", "prior": cw.prior, "state": cw.state, "total_requested": cw.buses.astype(int),
                        "electric_requested": cw.electric_awarded, "electric_awarded": cw.electric_awarded, "electric_awarded_min": cw.electric_awarded_min,
                        "row_id": cw.row_id, "fuel_class": cw.fuel_class})
    wld = pd.DataFrame({"id": wl.id, "arm": "waitlist", "prior": wl.id.map(pmap).fillna(False).astype(bool), "state": wl.state, "total_requested": wl.n_total.astype(int),
                        "electric_requested": wl.n_electric.astype(int), "electric_awarded": 0, "electric_awarded_min": 0, "row_id": np.nan, "fuel_class": ""})
    ap = pd.concat([sel, wld], ignore_index=True)
    ap["id_valid"] = ap.id.notna()
    # county class (r65 helper, unchanged)
    tmp = ap[["id"]].copy(); tmp["id"] = tmp.id.where(tmp.id.notna(), "NOID")
    tmp = r65.attach_county_class(tmp)
    ap["county_fips"] = tmp.county_fips.values; ap["class_code"] = tmp.class_code.values; ap["has_class"] = tmp.has_class.values
    ap.loc[~ap.id_valid, "has_class"] = False
    return ap, pmap, fills, cw


# ================================================================================================ values
def load_values():
    p = pd.read_csv(PARAMS, dtype={"model_year": str})
    pb = p[p.unit == "2022 USD per bus"]
    V = {}
    for var, case in (("base", "health, base"), ("higher_toxicity", "health, higher-toxicity sensitivity")):
        for vint, my in (("2017_average", "2017 fleet average"), ("2010", "2010"), ("2005", "2005")):
            sub = pb[(pb.case == case) & (pb.model_year == my) & pb.county_class.isin(CN)]
            assert len(sub) == 6, (var, vint, len(sub))
            V[(var, vint)] = np.array([float(sub[sub.county_class == n].value.iloc[0]) for n in CN])
    clim = p[(p.case == "climate")]
    assert len(clim) == 1
    return V, float(clim.value.iloc[0])


def main():
    ap, pmap, fills, cw = applicants()
    V, CLIM = load_values()
    R["values_source"] = "results/revival/r65_parameters.csv rows with unit '2022 USD per bus' (base 2017 average = published Fig. 1A; 2010 and 2005 and all higher-toxicity rows = derived per-mile x 156,214 in R65); climate 40,400 per bus"
    R["selectee_id_fills_from_agency_award_table"] = {str(k): v for k, v in fills.items()}

    # ---------- unclassed
    un = ap[~ap.has_class]
    R["unclassed"] = {"applications": int(len(un)), "of_which_selectees": int((un.arm == "selected").sum()), "of_which_waitlist": int((un.arm == "waitlist").sum()),
                      "total_buses_requested": int(un.total_requested.sum()), "electric_buses_requested": int(un.electric_requested.sum()),
                      "electric_buses_awarded": int(un.electric_awarded.sum()),
                      "rows": json.loads(un[["arm", "id", "state", "county_fips", "total_requested", "electric_requested", "prior"]].to_json(orient="records")),
                      "total_applications": int(len(ap)), "total_electric_requested_all": int(ap.electric_requested.sum()), "total_electric_awarded_all": int(ap.electric_awarded.sum()),
                      "left_out_of_every_rule": True}
    a = ap[ap.has_class].copy(); a["class_code"] = a.class_code.astype(int)

    # ---------- context table
    ctx = {}
    for pr, lab in ((True, "priority"), (False, "non_priority"), (None, "all")):
        g_ = a if pr is None else a[a.prior == pr]
        ctx[lab] = {}
        for c in CLASSES + [0]:
            g = g_ if c == 0 else g_[g_.class_code == c]
            s_ = g[g.arm == "selected"]
            ctx["%s" % lab][CN[c - 1] if c else "All classes"] = {
                "applications": int(len(g)), "electric_buses_requested": int(g.electric_requested.sum()),
                "selectees": int(len(s_)), "electric_buses_awarded": int(s_.electric_awarded.sum()),
                "selection_rate_by_application": float(len(s_) / len(g)) if len(g) else None,
                "selection_rate_by_bus": float(s_.electric_awarded.sum() / g.electric_requested.sum()) if g.electric_requested.sum() else None}
    R["context_table"] = {"note": "descriptive; classed applications only; selection rate by bus = electric buses awarded / electric buses requested; electric buses for selectees: electric_only -> all buses requested, non_electric -> 0, "
                                  "mixed_or_undetermined -> electric_buses_max of the crosswalk (the price-implied upper bound; same rule as r55)", "by_priority_status": ctx}

    # ---------- cap
    txt = subprocess.run(["pdftotext", "-f", "8", "-l", "8", "-layout", str(GUIDE), "-"], capture_output=True, text=True, check=True).stdout
    line = next(l.strip() for l in txt.split("\n") if "Each application may include up to 25 buses" in l)
    foot = re.findall(r"Page \d+ of \d+", txt)
    R["cap"] = {"quote": line, "pdf_page": 8, "printed_footer": foot[-1] if foot else None, "file": "fy22_program_guide_P1014WNH.pdf",
                "continuation_line": "may only submit one application to replace up to 25 buses. (same page)",
                "cap_applies_to": "total buses per application (all fuels)", "cap": 25}
    capd = {}
    for c in CLASSES + [0]:
        g = a if c == 0 else a[a.class_code == c]
        capd[CN[c - 1] if c else "All classes"] = {"applications": int(len(g)), "at_cap_total_buses_eq_25": int((g.total_requested == 25).sum()),
                                                   "above_cap_total_gt_25": int((g.total_requested > 25).sum()), "electric_requested_eq_25": int((g.electric_requested == 25).sum()),
                                                   "at_cap_selectees": int(((g.total_requested == 25) & (g.arm == "selected")).sum()),
                                                   "at_cap_waitlist": int(((g.total_requested == 25) & (g.arm == "waitlist")).sum())}
    R["cap"]["applications_at_cap_by_class"] = capd

    # ---------- class vectors
    def vec(df, col):
        return np.array([df.loc[df.class_code == c, col].sum() for c in CLASSES], dtype=float)
    req_all = vec(a, "electric_requested"); req_pri = vec(a[a.prior], "electric_requested")
    awd = vec(a, "electric_awarded"); awd_pri = vec(a[a.prior], "electric_awarded")
    N = float(awd.sum())
    n_districts_rule1 = int(((a.arm == "selected") & (a.electric_awarded > 0)).sum())
    H = {"2017_average": V[("base", "2017_average")]}
    order = np.argsort(-V[("base", "2017_average")], kind="stable")
    for k, v in V.items():                                              # order identical for every value set
        assert list(np.argsort(-v, kind="stable")) == list(order) and np.all(np.diff(v[order]) < 0), k

    def fill(req, total):
        out = np.zeros(len(CLASSES)); left = total; marginal = None
        for j in order:
            if left <= 0:
                break
            take = min(req[j], left)
            if take < req[j] - 1e-12:
                marginal = int(j)
            out[j] = take; left -= take
        assert left <= 1e-9, "requests too few to reach N"
        return out, marginal
    b1 = awd.copy()
    b2 = N * req_all / req_all.sum()
    b3, m3 = fill(req_all, N)
    b4, m4 = fill(req_pri, N)
    b5 = N * req_pri / req_pri.sum()
    B = np.vstack([b1, b2, b3, b4, b5])
    rules = ["1_as_run", "2_plain_lottery", "3_benefit_ranked", "4_priority_kept_ranked_within", "5_priority_only_proportional"]
    pri_share_req = np.divide(req_pri, req_all, out=np.zeros(6), where=req_all > 0)
    prio_buses = [float(awd_pri.sum()), float((b2 * pri_share_req).sum()), float((b3 * pri_share_req).sum()), float(b4.sum()), float(b5.sum())]
    for k in range(5):
        assert abs(B[k].sum() - N) < 1e-9
    R["inputs_summary"] = {"classed_applications": int(len(a)), "N_electric_buses_awarded_to_classed_selectees": int(N),
                           "selectees_classed": int((a.arm == "selected").sum()), "classed_selectees_with_electric_awarded_gt_0_(districts_served_rule1)": n_districts_rule1,
                           "electric_buses_requested_all_classed": int(req_all.sum()), "electric_buses_requested_priority_classed": int(req_pri.sum()),
                           "rule3_fill_order_by_2017_average_health": [CN[j] for j in order],
                           "rule3_marginal_class": CN[m3] if m3 is not None else None, "rule4_marginal_class": CN[m4] if m4 is not None else None,
                           "requests_by_class_all": dict(zip(CN, req_all.tolist())), "requests_by_class_priority": dict(zip(CN, req_pri.tolist())),
                           "electric_awarded_by_class": dict(zip(CN, awd.tolist())),
                           "electric_awarded_sensitivity_mixed_at_min_total": int(a.electric_awarded_min.sum())}

    # ---------- lottery additionality ratios (R65 sample; R66 bootstrap design)
    main_, samp, matched = r65.build_sample()
    assert int((main_.win == 1).sum()) == 368 and int((main_.win == 0).sum()) == 917
    main_ = r65.attach_county_class(main_)
    awmap = ap[ap.arm == "selected"].set_index("id").electric_awarded
    main_["awarded"] = main_.id.map(awmap).where(main_.win == 1, 0).fillna(0).astype(float)
    assert (main_.loc[main_.win == 1, "id"].isin(awmap.index)).all()
    has = main_.has_class.values; win = main_.win.values; dv = main_[DELIV].values.astype(float); cl = main_.class_code.values; aw = main_.awarded.values

    def stats(w, v, c, awd_):
        add = np.zeros(6); den = np.zeros(6); undef = 0
        for j, k in enumerate(CLASSES):
            s_ = (c == k) & (w == 1); n_ = (c == k) & (w == 0)
            if s_.sum() == 0 or n_.sum() == 0:
                undef += 1; continue
            add[j] = (v[s_].mean() - v[n_].mean()) * s_.sum(); den[j] = awd_[s_].sum()
        return add, den, undef
    add0, den0, u0 = stats(win[has], dv[has], cl[has].astype(int), aw[has])
    assert u0 == 0
    r65j = json.load(open(R65_JSON))
    assert np.allclose(add0, [r65j["class_table"]["classes"][n]["additional_buses_raw"] for n in CN], rtol=0, atol=1e-9)
    ratio0 = add0 / den0
    rng = np.random.default_rng(BOOT_SEED)
    groups = [np.asarray(v) for v in main_.groupby([main_.state, main_.win]).indices.values()]
    ratio_b = np.zeros((BOOT_DRAWS, 6)); add_b = np.zeros((BOOT_DRAWS, 6)); undef_draws = 0; zero_den = 0
    for d in range(BOOT_DRAWS):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        w_, v_, c_, h_, a_ = win[idx], dv[idx], cl[idx], has[idx], aw[idx]
        add, den, u = stats(w_[h_], v_[h_], c_[h_].astype(int), a_[h_])
        undef_draws += int(u > 0); zero_den += int((den == 0).any())
        add_b[d] = add
        ratio_b[d] = np.divide(add, den, out=np.zeros(6), where=den > 0)
    r66j = json.load(open(R66_JSON))["item5_bootstrap"]["per_class"]
    for j, n in enumerate(CN):          # bootstrap draws reproduce R66's additional-bus intervals (same seed and design)
        assert abs(round(float(np.percentile(add_b[:, j], 2.5)), 4) - r66j[n]["additional_buses_raw"]["p2.5"]) < 1e-9, n
        assert abs(round(float(np.percentile(add_b[:, j], 97.5)), 4) - r66j[n]["additional_buses_raw"]["p97.5"]) < 1e-9, n
    lo, hi = np.percentile(ratio_b, 2.5, axis=0), np.percentile(ratio_b, 97.5, axis=0)
    flagA = (hi - lo) > 1.0                                  # primary reading: interval wider than the 0.5 to 1.5 range
    flagB = (lo < 0.5) | (hi > 1.5)                          # alternative: reaches outside 0.5 to 1.5
    flagC = (lo < 0.5) & (hi > 1.5)                          # alternative: covers all of 0.5 to 1.5
    R["additionality"] = {
        "definition": "class-level raw difference in mean delivered-or-operating buses (selected minus non-selected prioritised districts, R65 sample 368 selected / 917 non-selected, classed) x selected districts in the class, "
                      "divided by electric buses awarded to those selected districts (crosswalk basis, same as above); bootstrap 2,000 draws, districts resampled within state x arm, seed 20261205, percentile 2.5 and 97.5",
        "reproduces_R66_additional_bus_intervals_and_R65_point_values": True, "draws_with_a_class_lacking_either_arm": undef_draws, "draws_with_any_class_zero_denominator": zero_den,
        "flag_rule_primary": "flagged not informative if (p97.5 - p2.5) > 1.0, i.e. the interval is wider than the range 0.5 to 1.5; alternatives reported: reaches outside [0.5, 1.5]; covers all of [0.5, 1.5]",
        "by_class": {n: {"additional_buses_raw": float(add0[j]), "electric_awarded_to_selected_in_class": float(den0[j]), "ratio": float(ratio0[j]), "p2.5": float(lo[j]), "p97.5": float(hi[j]),
                         "bootstrap_median": float(np.median(ratio_b[:, j])), "flag_primary_width_gt_1": bool(flagA[j]), "flag_alt_outside_0.5_1.5": bool(flagB[j]), "flag_alt_covers_0.5_1.5": bool(flagC[j])}
                     for j, n in enumerate(CN)},
        "awarded_in_lottery_sample_total": float(den0.sum()), "sample_note": "R65/R66 sample (368 selected, 917 non-selected); the five IDs filled from the agency table enter the applicant lists above but not this sample (R68 re-ran with a 372/889 sample; not used here)"}

    # ---------- per-rule outputs
    adj_flag_primary = flagA
    results = {}
    for k, rn in enumerate(rules):
        results[rn] = {"buses_by_class": dict(zip(CN, B[k].tolist())), "share_by_class": dict(zip(CN, (B[k] / N).tolist())), "total": float(B[k].sum()),
                       "share_to_priority_districts": prio_buses[k] / N, "priority_buses": prio_buses[k],
                       "districts_served": n_districts_rule1 if k == 0 else "not determined by the rule (expected values only; not computed)",
                       "share_large_central_metro": float(B[k][0] / N), "share_non_core": float(B[k][5] / N)}
    comp = {}
    for var in ("base", "higher_toxicity"):
        for vint in ("2017_average", "2010", "2005"):
            h = V[(var, vint)]
            for part, add in (("health", 0.0), ("health_plus_climate", CLIM)):
                val = h + add
                key = f"{var}|{vint}|{part}"
                per = (B @ val) / N
                # additionality adjusted: total additional benefit per awarded bus
                Tpt = B @ (val * ratio0); Tb = ratio_b @ (B * val).T            # draws x rules
                adj = Tpt / N; adj_b = Tb / N
                ratio_pt = Tpt / Tpt[0]
                with np.errstate(divide="ignore", invalid="ignore"):
                    rb = Tb / Tb[:, [0]]
                ok = Tb[:, 0] > 0
                comp[key] = {"per_awarded_bus": per.tolist(), "ratio_to_rule1": (per / per[0]).tolist(),
                             "adjusted_per_awarded_bus": adj.tolist(), "adjusted_ratio_to_rule1": ratio_pt.tolist(),
                             "adjusted_ratio_p2.5": [float(np.percentile(rb[ok, k_], 2.5)) for k_ in range(5)],
                             "adjusted_ratio_p97.5": [float(np.percentile(rb[ok, k_], 97.5)) for k_ in range(5)],
                             "adjusted_per_awarded_bus_p2.5": [float(np.percentile(adj_b[:, k_], 2.5)) for k_ in range(5)],
                             "adjusted_per_awarded_bus_p97.5": [float(np.percentile(adj_b[:, k_], 97.5)) for k_ in range(5)],
                             "draws_with_rule1_adjusted_total_nonpositive": int((~ok).sum())}
    # flags for adjusted figures: rules shifting buses into a flagged class
    shift = {}
    for k, rn in enumerate(rules):
        into = [CN[j] for j in range(6) if B[k][j] > B[0][j] + 1e-9]
        shift[rn] = {"classes_receiving_more_buses_than_rule1": into,
                     "flagged_not_informative_primary": bool(k > 0 and any(flagA[CN.index(c)] for c in into)),
                     "flagged_alt_outside": bool(k > 0 and any(flagB[CN.index(c)] for c in into)),
                     "flagged_alt_covers": bool(k > 0 and any(flagC[CN.index(c)] for c in into))}
    for k, rn in enumerate(rules):
        results[rn]["adjusted_flag"] = shift[rn]
    R["rules"] = results
    R["benefit_comparison"] = {"rule_order": rules, "label": "MODELLED; 2022 USD per electric bus awarded; adjusted = sum over classes of (buses x additional delivered per bus awarded x value) / N; "
                               "intervals: bootstrap over the additionality ratios with allocations held fixed (percentiles 2.5, 97.5 of the ratio to rule 1 draw by draw)", "cases": comp}
    inc1 = {key: bool(v["adjusted_ratio_p2.5"][2] <= 1 <= v["adjusted_ratio_p97.5"][2]) for key, v in comp.items()}
    R["plan_change_of_mind_check"] = {"adjusted_ratio_rule3_to_rule1_interval_includes_1": inc1}

    # ---------- verification
    ver = {"totals_equal_N_under_every_rule": [float(B[k].sum()) for k in range(5)], "N": N,
           "shares_sum_to_one": [float((B[k] / N).sum()) for k in range(5)],
           "rule3_fill_order_descending_values": [{"class": CN[j], "published_2017_health_per_bus": float(V[("base", "2017_average")][j]), "requests": float(req_all[j]), "buses_rule3": float(b3[j])} for j in order],
           "rule3_order_strictly_descending_and_identical_for_all_value_sets": True,
           "rule3_filled_classes_equal_requests_except_marginal": all(abs(b3[j] - req_all[j]) < 1e-9 or j == m3 or b3[j] == 0 for j in range(6)),
           "rule4_filled_classes_equal_priority_requests_except_marginal": all(abs(b4[j] - req_pri[j]) < 1e-9 or j == m4 or b4[j] == 0 for j in range(6))}
    h17 = V[("base", "2017_average")]
    t1 = [{"class": CN[j], "buses": float(b1[j]), "value": float(h17[j]), "product": float(b1[j] * h17[j])} for j in range(6)]
    t3 = [{"class": CN[j], "buses": float(b3[j]), "value": float(h17[j]), "product": float(b3[j] * h17[j])} for j in range(6)]
    s1 = sum(t["product"] for t in t1); s3 = sum(t["product"] for t in t3)
    ver["hand_check_2017_average_health"] = {"rule1_terms": t1, "rule1_sum": s1, "rule1_per_bus": s1 / N, "rule3_terms": t3, "rule3_sum": s3, "rule3_per_bus": s3 / N, "ratio": s3 / s1,
                                              "equals_script_values": bool(abs(s1 / N - comp["base|2017_average|health"]["per_awarded_bus"][0]) < 1e-9 and abs(s3 / N - comp["base|2017_average|health"]["per_awarded_bus"][2]) < 1e-9)}
    assert ver["hand_check_2017_average_health"]["equals_script_values"]
    R["verification"] = ver
    R["not_computed_or_choices"] = [
        "Electric buses awarded to selectees: electric_only rows = all buses; non_electric = 0; mixed_or_undetermined (12 rows) = electric_buses_max from the crosswalk (the price-implied upper bound, as in r55). The sensitivity total with the minimum is in inputs_summary. The selectee list does not give the electric count for mixed rows; the choice is mine.",
        "Priority status for waitlisted and selected applicants = May 2022 priority list by district ID (waitlist applicants not on the list count as non-priority), as in r66; not the waitlist flag.",
        "Rule 3 and 4: the marginal class gets the remaining buses, spread in proportion to requests within the class; classes before it are filled to their requests. Share to priority under rule 3 = buses x priority share of requests, class by class (expected value).",
        "Districts served is determined only under rule 1; for rules 2 to 5 no expected district counts were computed.",
        "Adjusted figure = sum(buses x additionality ratio x value)/N per awarded bus; the ratio to rule 1 is the adjusted total over rule 1's adjusted total. Interval = bootstrap of the additionality ratios only (allocations fixed).",
        "Flag rule: 'spans more than 0.5 to 1.5' read as interval width > 1.0 (primary); two alternative readings are in the JSON.",
        "Additionality sample is the R65/R66 sample (368 selected, 917 non-selected), not the R68 re-run sample (372 / 889).",
        "Selectee Morongo (no federal district ID) cannot be classed and is left out; selectees are 391 applications, waitlist 1,546."]
    json.dump(R, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT)


if __name__ == "__main__":
    main()
