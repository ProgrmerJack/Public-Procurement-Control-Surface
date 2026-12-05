"""R64e: the lottery effect by quarter (descriptive display of the R54b estimand).
Executes the section "R64e, specified 2026-12-05 before running" of results/revival/R64_LOTTERY_PAPER_PLAN.md.

Run:  python3 -I scripts/revival/r64e_effect_by_quarter.py
Output: results/revival/r64e_effect_by_quarter.json, results/revival/r64e_effect_by_quarter.csv

Sample construction (waitlist parse, WRI bus/district sheets, covariates-free frame, crosswalk winners, informative states),
arm definitions, bus-stage logic (STAGES), bus-level funding categories and the state-fixed-effects difference with
state-clustered SE are those of scripts/revival/r54b_school_bus_itt.py / r54_school_bus_lottery.py (imported from the files;
their main() is not run). The sample-building block below is a copy of the corresponding lines of r54b main().

Dating rules (as specified): a bus is dated by the dataset's own stage-quarter columns
  3p awarded, 3q ordered, 3r delivered, 3s first operating (format "YYYY Qn").
  series (a) delivered-or-operating: bus status in {Delivered, Operating}; date = earliest recorded quarter among the stage dates
             of the delivered/operating stages the bus has reached (Delivered: 3r; Operating: min of 3r, 3s).
  series (b) any stage: every bus; date = earliest recorded quarter among the stage dates of the stages the bus has reached
             (Awarded: 3p; Ordered: 3p,3q; Delivered: 3p,3q,3r; Operating: all four).
  a bus with no recorded date in its series' stage dates is counted from the last recorded quarter only.
"""
import importlib.util, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r54b", ROOT / "scripts" / "revival" / "r54b_school_bus_itt.py")
r54b = importlib.util.module_from_spec(spec); spec.loader.exec_module(r54b)
r54 = r54b.r54
fe_ols, rnd, informative, add_categories, EPA, CROSSWALK = r54b.fe_ols, r54b.rnd, r54b.informative, r54b.add_categories, r54b.EPA, r54b.CROSSWALK

OUT_JSON = ROOT / "results" / "revival" / "r64e_effect_by_quarter.json"
OUT_CSV = ROOT / "results" / "revival" / "r64e_effect_by_quarter.csv"
Q_FIRST = 2022 * 4 + 3   # 2022 Q4
QCOLS = {"awarded": "3p. Quarter awarded", "ordered": "3q. Quarter ordered", "delivered": "3r. Quarter delivered", "operating": "3s. Quarter first operating"}
REACHED = {"awarded": ["Awarded", "Ordered", "Delivered", "Operating"], "ordered": ["Ordered", "Delivered", "Operating"],
           "delivered": ["Delivered", "Operating"], "operating": ["Operating"]}
CATS4 = ["later_csb", "other_federal", "strict_nonfederal", "unknown"]
CAT_LABEL = {"later_csb": "later_federal_round", "other_federal": "other_federal", "strict_nonfederal": "strictly_nonfederal", "unknown": "unknown"}
qlab = lambda q: f"{int(q) // 4} Q{int(q) % 4 + 1}"


def main():
    # ----- sample (copy of r54b main(): inputs, crosswalk winners, build)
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
    cov, covmeta = r54.load_covariates()
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    matched["prior_cw"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool).values
    assert not matched.key.isin(set(w22.id)).any()
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    allf = allf.set_index("id")
    gm = {i: "loser" for i in w22.id}; prio_of = dict(zip(w22.id, w22.prior))
    for i, p in dict(zip(matched.key, matched.prior_cw)).items():
        assert i not in gm
        gm[i] = "winner"; prio_of[i] = bool(p)
    df = pd.DataFrame({"id": list(gm), "group": list(gm.values())})
    df["prior"] = [prio_of[i] for i in df.id]
    df = df.join(allf[["state", "in_sheet"]], on="id")
    df["win"] = (df.group == "winner").astype(int)
    main_ = df[df.prior & df.in_sheet & df.state.notna()].copy()
    samp, ct, keep = informative(main_)
    nW, nL = int(main_.win.sum()), int((1 - main_.win).sum())
    assert (nW, nL) == (368, 917), (nW, nL)           # all prioritised in-sheet districts (levels)
    nWi, nLi = int(samp.win.sum()), int((1 - samp.win).sum())   # informative-state estimation sample (differences), as in r54b
    assert (nWi, nLi) == (365, 917)
    ids = main_.id.values; sw = main_.win.values
    insamp = main_.id.isin(set(samp.id)).values   # rows of main_ that are in the estimation sample
    samp_ids = samp.id.values
    last = int(buses.max_q.max())

    # ----- step 1: date columns, format, completeness
    bb = buses[buses.key.notna() & buses.key.isin(set(ids))].copy()
    arm = bb.key.map(main_.set_index("id").win)
    bb["arm"] = np.where(arm == 1, "selected", "non_selected")
    for s, c in QCOLS.items():
        bb[f"q_{s}"] = bb[c].map(r54.qidx)
        raw_nonblank = bb[c].notna()
        assert (raw_nonblank == bb[f"q_{s}"].notna()).all(), f"{c}: non-blank values not in 'YYYY Qn' format"
    col_info = {}
    for s, c in QCOLS.items():
        col_info[c] = {"format": "text 'YYYY Qn' (quarter); no month or day-level date columns exist for stages",
                       "non_blank_all_buses": int(buses[c].notna().sum()), "blank_all_buses": int(buses[c].isna().sum()),
                       "min": qlab(bb[f"q_{s}"].min()), "max": qlab(bb[f"q_{s}"].max())}
    miss = {}
    for a in ["selected", "non_selected"]:
        ba = bb[bb.arm == a]
        miss[a] = {"buses_in_sample_districts": int(len(ba)),
                   "by_status": ba.status.value_counts().to_dict(), "stage_columns": {}}
        anym = pd.Series(False, index=ba.index)
        for s in QCOLS:
            reached = ba[ba.status.isin(REACHED[s])]
            m_ = reached[f"q_{s}"].isna()
            miss[a]["stage_columns"][s] = {"buses_that_reached_stage": int(len(reached)), "missing_date": int(m_.sum()),
                                           "share_missing": rnd(m_.mean()) if len(reached) else None}
            anym.loc[reached.index[m_]] = True
        miss[a]["buses_with_any_reached_stage_date_missing"] = int(anym.sum())
        miss[a]["share_with_any_reached_stage_date_missing"] = rnd(anym.mean())

    # ----- bus dates for the two series
    def series_date(b, stages_for_status):
        out = pd.Series(np.nan, index=b.index)
        for st, sts in stages_for_status.items():
            idx = b.status == st
            out[idx] = b.loc[idx, [f"q_{x}" for x in sts]].min(axis=1)
        return out
    bb["in_a"] = bb.status.isin(["Delivered", "Operating"])
    bb["date_a"] = series_date(bb, {"Delivered": ["delivered"], "Operating": ["delivered", "operating"]})
    bb["date_b"] = series_date(bb, {"Awarded": ["awarded"], "Ordered": ["awarded", "ordered"], "Delivered": ["awarded", "ordered", "delivered"],
                                    "Operating": ["awarded", "ordered", "delivered", "operating"]})
    bb.loc[~bb.in_a, "date_a"] = np.nan
    undated = {}
    for a in ["selected", "non_selected"]:
        ba = bb[bb.arm == a]
        na, nb = int((ba.in_a & ba.date_a.isna()).sum()), int(ba.date_b.isna().sum())
        undated[a] = {"series_a_buses": int(ba.in_a.sum()), "series_a_no_date": na, "series_a_share_no_date": rnd(na / ba.in_a.sum()),
                      "series_b_buses": int(len(ba)), "series_b_no_date": nb, "series_b_share_no_date": rnd(nb / len(ba))}
    unusable = any(undated[a][k] > 0.25 for a in undated for k in ["series_a_share_no_date", "series_b_share_no_date"]) or \
        any(miss[a]["share_with_any_reached_stage_date_missing"] > 0.25 for a in miss)
    unusable_detail = {"rule": "series unusable if stage dates are missing for more than a quarter of the buses in either arm",
                       "series_a_or_b_own_date_missing_exceeds_25pct": any(undated[a][k] > 0.25 for a in undated for k in ["series_a_share_no_date", "series_b_share_no_date"]),
                       "any_reached_stage_date_missing_exceeds_25pct": any(miss[a]["share_with_any_reached_stage_date_missing"] > 0.25 for a in miss)}

    # ----- step 2: quarterly shares and differences
    def counts_at(q, flag_col, date_col):
        """buses per sample district with the status flag and date <= q; undated buses counted only at the last quarter"""
        s = bb[bb[flag_col]]
        ok = (s[date_col] <= q) | ((q == last) & s[date_col].isna())
        return s[ok].groupby("key").size().reindex(ids).fillna(0).astype(int).values
    bb["in_b"] = True
    rows = []
    for q in range(Q_FIRST, last + 1):
        row = {"quarter": qlab(q)}
        for tag, flag, dcol in [("a", "in_a", "date_a"), ("b", "in_b", "date_b")]:
            n = counts_at(q, flag, dcol)
            y = (n > 0).astype(float)
            # shares and means: all 368 / 917 prioritised in-sheet districts (as r54b levels); difference: 365 / 917 informative-state sample (as r54b)
            ys = pd.Series(y, index=ids).reindex(samp_ids).values
            m, k, g = fe_ols(ys, samp[["win"]], samp.state.values)
            row[f"{tag}_share_selected"] = rnd(y[sw == 1].mean()); row[f"{tag}_share_non_selected"] = rnd(y[sw == 0].mean())
            row[f"{tag}_diff"] = rnd(m.params[1]); row[f"{tag}_se"] = rnd(m.bse[1])
            if tag == "a":
                row["a_mean_buses_selected"] = rnd(n[sw == 1].mean()); row["a_mean_buses_non_selected"] = rnd(n[sw == 0].mean())
        # step 3: non-selected, any stage by quarter, by r54b funding category (levels only)
        s = bb[bb.arm == "non_selected"]
        ok = (s.date_b <= q) | ((q == last) & s.date_b.isna())
        sq = s[ok]
        for c in ["rebate2022"] + CATS4:
            nm = "pulled_round1" if c == "rebate2022" else CAT_LABEL[c]
            row[f"c_nonsel_any_stage_share_{nm}"] = rnd(sq[sq.cat == c].key.nunique() / nL)
        rows.append(row)
    tab = pd.DataFrame(rows)

    # ----- reproduction check at the last recorded quarter
    lastrow = tab.iloc[-1]
    expect = {"a_share_selected": 0.840, "a_share_non_selected": 0.080, "a_diff": 0.7617, "a_se": 0.0333,
              "b_share_selected": 0.853, "b_share_non_selected": 0.228, "b_diff": 0.6294, "b_se": 0.0340}
    r54b_json = json.load(open(ROOT / "results" / "revival" / "r54b_school_bus_itt.json"))
    dtab_ = r54b_json["outcomes"]["differences_state_FE_informative_states"]
    lvl = r54b_json["outcomes"]["levels_all_in_sheet_prioritised"]
    stored = {"a_diff": dtab_["all_delivered_or_operating|share_with_ge1"]["winner_minus_loser"], "a_se": dtab_["all_delivered_or_operating|share_with_ge1"]["se_state_clustered"],
              "b_diff": dtab_["all_committed|share_with_ge1"]["winner_minus_loser"], "b_se": dtab_["all_committed|share_with_ge1"]["se_state_clustered"],
              "a_share_selected": lvl["winners"]["table"]["all_delivered_or_operating"]["share_with_ge1"], "a_share_non_selected": lvl["losers"]["table"]["all_delivered_or_operating"]["share_with_ge1"],
              "b_share_selected": lvl["winners"]["table"]["all_committed"]["share_with_ge1"], "b_share_non_selected": lvl["losers"]["table"]["all_committed"]["share_with_ge1"]}
    repro = {"sample_selected": nW, "sample_non_selected": nL, "last_recorded_quarter": qlab(last),
             "this_script_at_last_quarter": {k: float(lastrow[k]) for k in expect}, "task_stated_values": expect, "r54b_json_stored_values": stored,
             "matches_r54b_json_exactly": {k: bool(abs(float(lastrow[k]) - stored[k]) < 1e-9) for k in expect},
             "matches_task_stated_values_at_stated_rounding": {k: bool(abs(float(lastrow[k]) - expect[k]) <= (0.0005 if "share" in k else 0.00005) + 1e-12) for k in expect}}
    repro["all_match_r54b_json"] = all(repro["matches_r54b_json_exactly"].values())

    R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md (section R64e)", "run_date": "2026-12-05", "data": "WRI v10 (June 2026) bus-level sheet",
         "sample": {"selected": nW, "non_selected": nL, "estimation_sample_selected": nWi, "estimation_sample_non_selected": nLi, "states_with_both_arms": int(len(keep)), "definition": "shares and mean buses: all prioritised districts in the WRI district sheet (368 / 917, r54b levels_all_in_sheet_prioritised); differences and SEs: r54b informative-state sample (365 / 917; 3 states with no within-state variation dropped)"},
         "last_recorded_quarter": qlab(last), "quarters": [qlab(q) for q in range(Q_FIRST, last + 1)],
         "date_columns": col_info, "missing_dates_by_arm_and_stage": miss,
         "missing_date_buses_counted_from_last_quarter_only": undated, "unusable_series_rule": unusable_detail,
         "series_unusable": bool(unusable), "reproduction_check": repro,
         "dating_rules": __doc__.split("Dating rules")[1].strip(), "table": rows,
         "notes": ["Funding categories are r54b's bus-level exclusive categories (first match wins); 'pulled_round1' = non-selected districts with a bus funded by the 2022 round (the 7 pulled from the waitlist), reported as an extra column because the four requested categories do not partition all buses.",
                   "Category shares are the share of the non-selected districts (N = %d) with at least one bus of that category dated at any stage by the quarter; categories overlap across districts." % nL]}
    json.dump(R, open(OUT_JSON, "w"), indent=1, default=str)
    tab.to_csv(OUT_CSV, index=False)
    print(json.dumps({k: R[k] for k in ["sample", "last_recorded_quarter", "date_columns", "missing_dates_by_arm_and_stage", "missing_date_buses_counted_from_last_quarter_only", "unusable_series_rule", "series_unusable", "reproduction_check"]}, indent=1, default=str))
    print(tab.to_string())


if __name__ == "__main__":
    main()
