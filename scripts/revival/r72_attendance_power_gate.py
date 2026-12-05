"""R72: can the 2022 lottery detect an effect on chronic absenteeism? Power gate only.
Executes "This stage" items 1-6 of results/revival/R72_ATTENDANCE_POWER_GATE_PLAN.md.

Run:  python3 -I scripts/revival/r72_attendance_power_gate.py
Output: results/revival/r72_attendance_power_gate.json

STRICT RULE (enforced by structure): no selected-versus-non-selected difference in any attendance / absenteeism outcome is computed
with the real selection labels.  The real labels are used only (a) to fix the number of selected districts per state (k_by_state) from
which the 2,000 within-state permutations are drawn and (b) to count how many districts of each arm have a value / a fleet size
(arm sizes only).  The outcome frame never contains the real label; every coefficient below is computed on permuted labels.

Sample: copied (not edited) from scripts/revival/r69_main_table.py main(): May-2022 priority list, both arms, states with both arms
(369 selected / 889 non-selected).  Downloaded files are read only.
"""
import importlib.util, json, re, zipfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "results" / "revival" / "r72_attendance_power_gate.json"
ZD = Path("/home/user/zdata/school_bus")
SEED, NDRAW = 20261205, 2000


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "revival" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r68 = load("r68_award_records")
r66, r54 = r68.r66, r68.r54
rnd = r54.rnd
R = {"plan": "results/revival/R72_ATTENDANCE_POWER_GATE_PLAN.md (items 1-6 of 'This stage')", "run_date": "2026-12-05", "seed": SEED, "draws": NDRAW,
     "strict_rule": "no selected-minus-non-selected difference in an attendance or absenteeism outcome is computed or stored with the real labels; "
                    "real labels only fix the number of selected per state (permutation sizes) and arm-size counts of coverage"}
NOTES = []


# ======================================================================================== sample (copied from r69 main(), unchanged logic)
def build_sample():
    EX = r68.load_export()
    E22 = EX[EX.fy == "2022"].copy()
    assert E22.id.is_unique
    D0 = r66.prepare()
    cw0 = D0["cw"].copy()
    cw0["k"] = cw0.district_name_pdf.map(r68.norm)
    ex_name = E22.set_index(["st", "k"])
    overrides = {}
    for _, r in cw0[cw0.nces_id.isna()].iterrows():
        if (r.state, r.k) in ex_name.index:
            eid = ex_name.loc[(r.state, r.k)]["id"]
            if r68.is_fed_id(eid):
                overrides[int(r.row_id)] = eid
    assert overrides == {26: "0620790", 139: "2300069", 205: "2800960", 263: "3904912", 273: "4013530"}, overrides
    D = r68.prepare_ids(overrides)
    df = r66.frame(D)
    m, s, ct, keep = r66.sample_for(df, "list")
    allf = D["allf"]
    N_all = {"selected": int((m.win == 1).sum()), "non_selected": int((m.win == 0).sum())}
    assert N_all == {"selected": 372, "non_selected": 889}, N_all
    s = s.merge(allf[["enrol", "locale"]], left_on="id", right_index=True, how="left")
    assert len(s) == 369 + 889 and int((s.win == 1).sum()) == 369 and int((s.win == 0).sum()) == 889
    assert s.id.is_unique
    return s, N_all


# ======================================================================================== chronic absenteeism (EDFacts, DG814PCT, ALLLEA)
EDE_SPEC = {"2020-21": ("SY2021_Chronic_Absenteeism_EDE_11.12.24.zip", "SY2021_DG814PCT_LEA_110324.csv"),
            "2021-22": ("SY2122_Chronic_Absenteeism_EDE_110724.zip", "SY2122_DG814PCT_LEA_110124.csv"),
            "2022-23": ("SY2223_Chronic_Absenteeism_EDE_110724.zip", "SY2223_DG814PCT_LEA_082724.csv")}


def load_ede():
    out, desc = {}, {}
    for y, (z, f) in EDE_SPEC.items():
        d = pd.read_csv(zipfile.ZipFile(ZD / "outcomes" / "ede" / "raw" / z).open(f), dtype=str)
        assert d.DATA_GROUP_ID.eq("814PCT").all() and d.SUBGROUP.eq("ALLLEA").all()
        d["val"] = pd.to_numeric(d.NUMERIC_VALUE, errors="coerce")
        num = d.val.notna()
        # every numeric row's TEXT_VALUE must be a plain percentage (no ranges / inequalities): checked, not assumed
        txt_num = d.loc[num, "TEXT_VALUE"].astype(str)
        plain = txt_num.str.fullmatch(r"\d+(\.\d+)?%").all()
        d["id"] = [None if x is None else x for x in (_nid(v) for v in d.LEAID)]
        placeholder = int((d.LEAID == "0000000").sum())     # 'Not Applicable' placeholder rows (no district); never matched to a district
        dd = d[d.id.notna() & (d.LEAID != "0000000")]
        dup = int(dd.id.duplicated(keep=False).sum())
        desc[y] = {"file": f"{z}::{f}", "rows": int(len(d)), "numeric": int(num.sum()),
                   "non_numeric_rows_by_TEXT_VALUE": d.loc[~num, "TEXT_VALUE"].value_counts(dropna=False).to_dict(),
                   "all_numeric_rows_have_plain_percent_TEXT_VALUE_(no_ranges)": bool(plain),
                   "placeholder_LEAID_0000000_rows_dropped": placeholder, "rows_with_valid_7digit_LEAID": int(len(dd)), "duplicated_valid_ids": dup,
                   "numeric_min_max": [float(d.val.min()), float(d.val.max())]}
        assert dup == 0
        out[y] = dd.set_index("id").val
    return out, desc


def _nid(v):
    try:
        return r54.norm_id(v)
    except ValueError:
        return None


# ======================================================================================== fleet size
def load_fleet():
    p = ZD / "wri_fleets" / "x_r66" / "dataset_us_school_bus_fleets_v3_may_2024" / "Dataset of U.S. School Bus Fleets_FULL_v3_2024-05-10.xlsx"
    d = pd.read_excel(p, sheet_name="Compiled district-level data")
    d["id"] = d.LEAID.map(_nid)
    d = d[d.id.notna()]
    assert d.id.is_unique
    nat = pd.to_numeric(d["Total number of buses"], errors="coerce")
    nat.index = d.id.values
    dsheet, _ = r54.load_wri()
    dsheet["id"] = r54.id_series(dsheet["1c. LEA ID"], strict=False)[0]
    dsheet = dsheet[dsheet.id.notna()].drop_duplicates("id")
    ad = pd.to_numeric(dsheet["2a. Total number of buses"], errors="coerce")
    ad.index = dsheet.id.values
    return nat, ad


# ======================================================================================== permutation half-width
def label_perms(state, k_by_state, ndraw, seed):
    """ndraw x N 0/1 matrix: within-state random labels with k_by_state[state] ones (real labels enter only through k)."""
    rng = np.random.default_rng(seed)
    state = np.asarray(state)
    groups = [(np.where(state == s)[0], int(k_by_state[s])) for s in pd.unique(state)]
    W = np.zeros((ndraw, len(state)))
    for d in range(ndraw):
        for idx, k in groups:
            W[d, rng.permutation(idx)[:k]] = 1.0
    return W


def halfwidth(Wfull, mask, state, y, lag=None, wt=None):
    """SD (ddof=1) across draws of the (weighted) state-FE coefficient on the permuted label, on the districts in mask.
    y: outcome vector (aligned to the full sample, NaN where absent); lag: optional control (aligned); wt: optional fixed weights (aligned)."""
    idx = np.where(mask)[0]
    W = Wfull[:, idx]
    yv = np.asarray(y, float)[idx]
    om = np.ones(len(idx)) if wt is None else np.asarray(wt, float)[idx]
    st = pd.factorize(np.asarray(state)[idx])[0]
    G = st.max() + 1
    Gm = np.zeros((len(idx), G))
    Om = np.bincount(st, weights=om, minlength=G)
    Gm[np.arange(len(idx)), st] = om / Om[st]

    def dm(X):
        return X - (X @ Gm)[:, st]
    yd = dm(yv[None, :])[0]
    Wd = dm(W)
    if lag is not None:
        ld = dm(np.asarray(lag, float)[idx][None, :])[0]
        den_l = float((om * ld * ld).sum())
        yd = yd - ld * float((om * ld * yd).sum()) / den_l
        Wd = Wd - np.outer((Wd * om) @ ld / den_l, ld)
    den = (Wd * Wd) @ om
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(den > 1e-10, (Wd @ (om * yd)) / den, np.nan)
    ok = np.isfinite(b)
    sd = float(np.std(b[ok], ddof=1))
    ess = float(om.sum() ** 2 / (om ** 2).sum())
    return {"n_districts": int(len(idx)), "n_states": int(G), "draws_used": int(ok.sum()), "sd_of_permuted_coefficients": rnd(sd, 5),
            "halfwidth_1.96sd": rnd(1.96 * sd, 4), "effective_n_(sum_w)^2/sum_w^2": rnd(ess, 1)}



# ======================================================================================== benchmark extraction (item 5)
BENCH = ZD / "outcomes" / "benchmark"
HEI_OFFSET = 20          # PDF page index = printed page + 20 (HEI Research Report 221 front matter has 20 pages)


def _norm(x):
    return re.sub(r"[^0-9a-z]", "", x.lower().replace("–", "").replace("−", "").replace("—", ""))


def benchmark_block():
    import subprocess
    pdf = BENCH / "hei_rr221.pdf"
    pages = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
    pmc = open(BENCH / "PMC10955349.txt").read()
    q = lambda page, text, what: {"what": what, "printed_page": page, "quote": text,
                                  "found_verbatim_on_that_pdf_page": _norm(text) in _norm(pages[page + HEI_OFFSET - 1])}
    hei = [
        q(17, "Nationwide, we found that districts linked to applications selected for the School Bus Rebate funding had suggestively, although not statistically different, higher attendance rates in the year after the lottery compared with districts linked to applications not selected for funding (0.06 pp; 95% CI: -0.01 to 0.13) (Table 2).",
          "Overall attendance effect (Table 2: estimate 0.06 pp, 95% CI -0.01 to 0.13; SE about 0.036 from CI half-width 0.07/1.96)"),
        q(17, "For example, districts replacing a pre-1990 model year bus had the largest improvements in attendance at 0.45 pp (0.26 to 0.65), translating to 45 additional students attending school each day in an average size district of 10,000 students.",
          "Effect by bus age, pre-1990 (Table 2: 0.45 pp, 95% CI 0.26 to 0.65; SE about 0.097)"),
        q(17, "Districts that replaced 1990-1999 model year buses had a 0.10 pp improvement in attendance (-0.03 to 0.23) whereas there was little improvement for districts that replaced model year 2000 and newer buses (-0.03 pp; -0.16 to 0.09).",
          "Effect by bus age, 1990-1999 (0.10 pp, CI -0.03 to 0.23; SE about 0.066) and 2000 and newer (-0.03 pp, CI -0.16 to 0.09; SE about 0.064)"),
        q(17, "with estimates reaching as high as 0.14 pp (-0.05 to 0.32) for the highest estimated ridership group, translating to 14 additional students attending school each day in an average size district of 10,000 students",
          "Effect by share of ridership on buses requested (the report's nearest measure to share of fleet replaced): top quartile 0.14 pp, CI -0.05 to 0.32 (SE about 0.094); other quartiles in Table 2 (p.13): Q1 -0.01 (-0.15, 0.14), Q2 0.05 (-0.05, 0.16), Q3 0.05 (-0.10, 0.19); interaction P = 0.69"),
        q(11, "we estimated this fraction by multiplying the number of buses requested for replacement by 72 (the capacity for a standard school bus) and dividing by the total student enrollment for a district at baseline.",
          "Definition of ridership fraction; quartile thresholds (Table 2 note g, p.13): Q1 0.05-3.8%, Q2 3.8-8.1%, Q3 8.1-16.2%, Q4 16.2-100%. The report gives no fleet-share measure"),
        q(8, "Annual attendance rates reflect the average number of students present at all schools in a district across all days of a school year divided by the number of students serviced by that district.",
          "Outcome definition and units: district annual attendance rate, in percentage points; changes of 5 pp or more between the before and after years were voided (p.9)"),
        q(17, "we were able to evaluate associations using attendance data from 2,816 (93%) of the eligible US EPA applications (Figure 3), of which 383 were selected for funding (Table 4).",
          "Sample: attendance analysis 2,816 applications of 3,153 received (p.8), 383 selected (winners); Table 4 (p.16): attendance cohort n = 2,433 unselected, 383 selected; baseline district attendance rate mean (SD) 94.90 (1.38) unselected, 94.75 (1.39) selected; buses requested mean (SD) 3.6 (2.7) vs 3.7 (3.1)"),
        q(19, "Dependent variable is the difference in the attendance rate in the years before and after the lottery.",
          "Table 6 note b (p.19): change-in-outcome model, overall 0.08 pp (-0.01, 0.17), pre-1990 0.41 (0.17, 0.66), 1990-1999 0.14 (-0.01, 0.28), 2000 and newer -0.02 (-0.17, 0.12), n = 2,816; multiple imputation overall 0.02 (-0.07, 0.12), pre-1990 0.47 (0.05, 0.90), n = 3,010"),
        q(25, "they reported an estimated 0.03-pp increase in attendance for districts with the average level of fleet retrofits (19%).",
          "Share-of-fleet figure in the report: Austin et al. (observational Georgia retrofit study, cited), 0.03 pp at 19% of fleet retrofitted; no CI given in the sentence"),
        q(35, "bus rides longer than 45 minutes were associated with decreased school attendance and higher probability of chronic absenteeism relative to shorter bus rides.",
          "The only sentence in the report body that mentions chronic absenteeism (a New York City study of ride length); it does not relate the attendance rate to the chronic absenteeism rate. 'chronic' otherwise occurs only in reference titles (p.30) and in unrelated health terms"),
        q(36, "District-level absenteeism data were obtained from the state-level departments of education",
          "The Commentary calls the outcome 'absenteeism data'; the outcome is the annual attendance rate defined on p.8"),
    ]
    chronic_pages = [i + 1 - HEI_OFFSET for i, pg in enumerate(pages) if "chronic absenteeism" in re.sub(r"\s+", " ", pg).lower()]
    pm = [{"what": "Test-score article: no attendance estimate; refers to the attendance study as its reference 34 (Pedde et al., Nat Sustain 2023, not on disk)",
           "quote": "Our earlier work documented attendance benefits of the EPA's School Bus Rebate Program, 34 using a randomized controlled trial design, especially when replacing the oldest buses, but data were previously unavailable to assess the educational performance that may have benefited from the program.",
           "section": "Introduction",
           "found_verbatim": _norm("Our earlier work documented attendance benefits of the EPA’s School Bus Rebate Program, 34 using a randomized controlled trial design, especially when replacing the oldest buses, but data were previously unavailable to assess the educational performance that may have benefited from the program.") in _norm(pmc)},
          {"what": "Test-score article, Table 1 total row (2012-2016 lotteries): selected applicants 287, not selected 2,320, funding awarded $19,100,000 (test-score sample, not attendance)",
           "quote": "Total NA NA NA NA NA 287 2320 19 100 000", "section": "Table 1", "found_verbatim": "Total NA NA NA NA NA 287 2320 19 100 000" in pmc},
          {"what": "Fleet share, test scores only (Austin et al.)", "quote": "districts retrofitting 19% of their fleet (the mean in their sample) had mean increases in English language arts and math scores of 0.017 SDs",
           "section": "Discussion", "found_verbatim": _norm("districts retrofitting 19% of their fleet (the mean in their sample) had mean increases in English language arts and math scores of 0.017 SDs") in _norm(pmc)}]
    return {"files": ["hei_rr221.pdf (printed page = PDF page - 20; text also in hei_rr221.txt)", "PMC10955349.txt"],
            "hei_research_report_221_attendance": hei,
            "pages_of_hei_report_where_the_phrase_'chronic absenteeism'_occurs_(printed)": chronic_pages,
            "statement_relating_attendance_rate_to_chronic_absenteeism": "NONE FOUND in hei_rr221 (searched the whole PDF text for 'chronic'); the only sentences are the ride-length sentence above (p.35) and reference titles. "
                                                                         "So no better-founded conversion exists on disk and the plan's 3-7 assumption is used.",
            "standard_errors_note": "The report gives 95% CIs, not standard errors; SE = (upper - lower) / (2 x 1.96).",
            "pmc10955349_test_score_article": pm,
            "nber_w25641_on_disk_but_not_part_of_this_extraction": True}


# ======================================================================================== main
def main():
    s, N_all = build_sample()
    N = len(s)
    state = s.state.values
    arm = s.win.values.copy()                        # arm-size counts and permutation sizes ONLY
    k_by_state = s.groupby("state").win.sum().astype(int).to_dict()
    n_by_state = s.groupby("state").size().to_dict()
    assert all(0 < k_by_state[x] < n_by_state[x] for x in k_by_state) and len(k_by_state) == 47
    R["sample"] = {"selected": int((arm == 1).sum()), "non_selected": int((arm == 0).sum()), "states_with_both_arms": len(k_by_state),
                   "note": "built as r69 main(): May-2022 priority list both arms, states with both arms; asserts 372/889 in sheet before restriction, 369/889 after"}
    # outcome frame: NO label column
    S = s[["id", "state", "enrol", "locale", "requested"]].copy().reset_index(drop=True)
    assert not ({"win", "group", "selected"} & set(S.columns))

    ede, ede_desc = load_ede()
    R["chronic_absenteeism_data"] = {"measure": "DG814PCT, subgroup ALLLEA (percent of students absent 10 percent or more of school days), LEA level, ED Data Express / EDFacts",
                                     "units": "percent of students (percentage points)", "files": ede_desc,
                                     "non_numeric_handling": "NUMERIC_VALUE parsed with errors='coerce'; rows whose NUMERIC_VALUE is blank (TEXT_VALUE 'S' = suppressed, 'MISSING') are treated as missing and the district is "
                                                             "excluded from any statistic using that year; the file's numerator/denominator are NOT used to recover suppressed values; no imputation. "
                                                             "Numeric values (which ED states are privacy-perturbed) are used as published; no value in any file was a range or inequality (checked on TEXT_VALUE)."}
    for y in ede:
        S["ca_" + y] = S.id.map(ede[y]).values
    y20, y21, y22 = (S["ca_" + y].values for y in ("2020-21", "2021-22", "2022-23"))
    h20, h21, h22 = (~np.isnan(v) for v in (y20, y21, y22))

    def arm_n(mask):
        return {"selected": int(((arm == 1) & mask).sum()), "non_selected": int(((arm == 0) & mask).sum()), "all": int(mask.sum())}
    cov = {"2020-21": arm_n(h20), "2021-22": arm_n(h21), "2022-23": arm_n(h22), "2021-22_and_2022-23": arm_n(h21 & h22), "2020-21_and_2021-22": arm_n(h20 & h21),
           "sample": {"selected": 369, "non_selected": 889}}
    R["item2_coverage_by_arm_size"] = cov

    # ---------------------------------------------------------------- fleet size and share replaced
    nat, ad = load_fleet()
    S["fleet_nat"] = S.id.map(nat).values
    S["fleet_ad"] = S.id.map(ad).values
    S.loc[~(S.fleet_nat > 0), "fleet_nat"] = np.nan
    S.loc[~(S.fleet_ad > 0), "fleet_ad"] = np.nan
    S["fleet"] = S.fleet_nat.fillna(S.fleet_ad)
    both = S.fleet_nat.notna() & S.fleet_ad.notna()
    hn, ha, hf = S.fleet_nat.notna().values, S.fleet_ad.notna().values, S.fleet.notna().values
    S["share_raw"] = S.requested / S.fleet
    hs = S.share_raw.notna().values
    S["share_cap1"] = S.share_raw.clip(upper=1.0)
    R["item4b_fleet_and_weights"] = {
        "fleet_size_sources": {"primary": "WRI Dataset of U.S. School Bus Fleets v3 (May 2024), sheet 'Compiled district-level data', 'Total number of buses', keyed on LEAID (0 or missing = unknown)",
                               "fill_in_where_primary_missing": "WRI ESB adoption dataset v10 district sheet, '2a. Total number of buses' (0 or missing = unknown)"},
        "coverage_by_arm_size": {"national_fleet_file": arm_n(hn), "adoption_district_sheet": arm_n(ha), "either_(primary_then_fill_in)": arm_n(hf),
                                 "of_sample": {"selected": 369, "non_selected": 889}},
        "where_both_sources_have_a_value": {"n": int(both.sum()), "equal": int((S.fleet_nat[both] == S.fleet_ad[both]).sum()),
                                            "median_ratio_adoption_over_national": rnd(float((S.fleet_ad[both] / S.fleet_nat[both]).median()))},
        "buses_requested": {"selected": "'buses requested' on the October 2022 selectee list (the list gives buses requested and rebate awarded in dollars; no separate awarded-bus count is on it), as r66 'requested'",
                            "non_selected": "'buses requested' (n_total) on the October 2022 waitlist",
                            "missing_count": int(S.requested.isna().sum())},
        "weight_definition": "weight_i = min(1, buses requested_i / fleet size_i), the same formula for every district (selected: buses on the selectee list; non-selected: buses requested on the waitlist; the "
                             "non-selected weight is therefore buses requested over fleet size, as specified). Fixed per district, so it does not change across permutations. Capping at 1 is mine "
                             "(a share of a fleet cannot exceed 1); the uncapped weight is reported as a sensitivity.",
        "weight_among_covered_both_pre_years_and_fleet_known": None}
    # ---------------------------------------------------------------- pooled SDs
    pair = h21 & h22
    chg = (y22 - y21)
    pooled = {"n": int(pair.sum()), "mean_2022-23": rnd(float(np.nanmean(y22[pair]))), "sd_2022-23": rnd(float(np.std(y22[pair], ddof=1))),
              "mean_2021-22": rnd(float(np.mean(y21[pair]))), "sd_2021-22": rnd(float(np.std(y21[pair], ddof=1))),
              "mean_change_2021-22_to_2022-23": rnd(float(np.mean(chg[pair]))), "sd_change": rnd(float(np.std(chg[pair], ddof=1))),
              "sd_change_within_state_(state-demeaned)": rnd(float((pd.Series(chg[pair]) - pd.Series(chg[pair]).groupby(state[pair]).transform("mean")).std(ddof=1))),
              "corr_2021-22_2022-23": rnd(float(np.corrcoef(y21[pair], y22[pair])[0, 1]))}
    pair0 = h20 & h21
    chg0 = y21 - y20
    pooled_pre = {"n": int(pair0.sum()), "mean_2021-22": rnd(float(np.mean(y21[pair0]))), "sd_2021-22": rnd(float(np.std(y21[pair0], ddof=1))),
                  "mean_change_2020-21_to_2021-22": rnd(float(np.mean(chg0[pair0]))), "sd_change": rnd(float(np.std(chg0[pair0], ddof=1))),
                  "label": "pandemic year pair (2020-21 is a pandemic year)"}
    R["item3_pooled_moments"] = {"pair_2021-22_to_2022-23": pooled, "pair_2020-21_to_2021-22_(pandemic_check)": pooled_pre}

    # ---------------------------------------------------------------- permutations (one set, shared by every specification)
    Wfull = label_perms(state, k_by_state, NDRAW, SEED)
    assert np.allclose(Wfull.sum(1), sum(k_by_state.values())) and sum(k_by_state.values()) == 369
    en = S.enrol.values.astype(float)
    en_ok = np.isfinite(en) & (en > 0)
    cut = float(np.quantile(en[en_ok], 2 / 3))
    small = en_ok & (en <= cut)
    R["item4a_enrolment_cut"] = {"definition": "smallest two thirds by enrolment: enrolment <= the 2/3 quantile of enrolment over the 1,258 sample districts with enrolment on file (cut defined on the sample, not on outcome coverage)",
                                 "cut_enrolment": rnd(cut, 1), "districts_with_enrolment": int(en_ok.sum()), "districts_in_smallest_two_thirds": int(small.sum()),
                                 "arm_sizes_of_smallest_two_thirds": arm_n(small), "districts_without_enrolment_excluded_from_this_version": int((~en_ok).sum())}

    wcap = S.share_cap1.values
    wraw = S.share_raw.values

    def run_pair(ycur, ylag, hcur, hlag, label):
        base = hcur & hlag
        chg_ = ycur - ylag
        res = {}
        specs = {"full": base, "smallest_two_thirds_by_enrolment": base & small, "fleet_known_unweighted_(context)": base & hs}
        for nm, mk in specs.items():
            res[nm] = {"arm_sizes": arm_n(mk),
                       "i_change": halfwidth(Wfull, mk, state, chg_),
                       "ii_level_controlling_for_lag": halfwidth(Wfull, mk, state, ycur, lag=ylag)}
        mk = base & hs
        res["weighted_by_share_of_fleet_replaced_(cap_1)"] = {"arm_sizes": arm_n(mk),
            "i_change": halfwidth(Wfull, mk, state, chg_, wt=wcap), "ii_level_controlling_for_lag": halfwidth(Wfull, mk, state, ycur, lag=ylag, wt=wcap)}
        res["weighted_by_share_of_fleet_replaced_(uncapped,_sensitivity)"] = {"arm_sizes": arm_n(mk),
            "i_change": halfwidth(Wfull, mk, state, chg_, wt=wraw), "ii_level_controlling_for_lag": halfwidth(Wfull, mk, state, ycur, lag=ylag, wt=wraw)}
        res["_label"] = label
        return res

    main_pair = run_pair(y22, y21, h22, h21, "2021-22 -> 2022-23 (the plan's pair)")
    pre_pair = run_pair(y21, y20, h21, h20, "2020-21 -> 2021-22 (pandemic-year check; 2020-21 is a pandemic year)")
    R["item3_4_halfwidths_pp_of_chronic_absenteeism"] = {"definition": f"1.96 x SD (ddof=1) across {NDRAW} within-state permutations of selection (seed {SEED}) of the state-fixed-effects "
                                                                       "coefficient (selected minus non-selected); label permuted within state in the full 1,258 sample with the real number selected per state, "
                                                                       "coefficient computed on the districts with data (and in the sub-sample); weighted versions use WLS with fixed weights, state FE by weighted demeaning",
                                                         "pair_2021-22_to_2022-23": main_pair, "pair_2020-21_to_2021-22_pandemic_check": pre_pair}
    cw = hs & pair
    R["item4b_fleet_and_weights"]["weight_among_covered_both_pre_years_and_fleet_known"] = {
        "n": int(cw.sum()), "arm_sizes": arm_n(cw), "mean_share_cap1": rnd(float(np.mean(wcap[cw]))), "median_share_cap1": rnd(float(np.median(wcap[cw]))),
        "districts_with_share_above_1_(capped)": int((wraw[cw] > 1).sum()), "mean_share_uncapped": rnd(float(np.mean(wraw[cw]))), "max_share_uncapped": rnd(float(np.max(wraw[cw])))}

    # ---------------------------------------------------------------- bar
    cand = {}
    for nm in ["full", "smallest_two_thirds_by_enrolment", "weighted_by_share_of_fleet_replaced_(cap_1)"]:
        for o in ["i_change", "ii_level_controlling_for_lag"]:
            cand[f"{nm}|{o}"] = main_pair[nm][o]["halfwidth_1.96sd"]
    best_k = min(cand, key=cand.get)
    best_pre = {k: v for k, v in cand.items() if "weighted" not in k}
    best_pre_k = min(best_pre, key=best_pre.get)
    hw = cand[best_k]
    branch = "at or below 0.5: proceed to obtain 2023-24 and 2024-25 data" if hw <= 0.5 else ("between 0.5 and 1.0: report the largest effect the design could rule out; a null informative only against the upper end of the benchmark" if hw <= 1.0 else "above 1.0: attendance cannot be decided with this lottery")
    hw_u = best_pre[best_pre_k]
    branch_u = "<=0.5" if hw_u <= 0.5 else ("0.5-1.0" if hw_u <= 1.0 else ">1.0")
    R["item6_bar"] = {"bar": "half-width <= 0.5 pp of chronic absenteeism on the best pre-specified version in items 3 and 4",
                      "all_versions_2021-22_to_2022-23": cand, "best_version": best_k, "best_halfwidth": hw, "branch_that_holds": branch,
                      "best_among_unweighted_versions": best_pre_k, "best_unweighted_halfwidth": hw_u, "branch_for_best_unweighted": branch_u,
                      "caveat": "the weighted versions estimate a share-of-fleet-weighted average effect of selection; their half-width is in the same units (pp of chronic absenteeism) but is for a different weighted population"}
    R["item5_conversion"] = {"assumption": "MINE, fixed in the plan: 1 percentage point of attendance rate = 3 to 7 percentage points of chronic absenteeism across districts. The HEI report has no statement relating attendance rate to chronic "
                                           "absenteeism (see benchmark section), so no better-founded figure is available and 3-7 is used.",
                             "factors": [3, 7], "benchmark_converted": []}
    # benchmark effects (pp of attendance rate, from HEI RR221 Table 2 / Table 6) -> pp of chronic absenteeism
    bm = [("Overall effect of replacement (all selected, Table 2)", 0.06, -0.01, 0.13), ("pre-1990 model-year buses replaced (Table 2)", 0.45, 0.26, 0.65),
          ("1990-1999 model-year buses replaced (Table 2)", 0.10, -0.03, 0.23), ("2000 and newer buses replaced (Table 2)", -0.03, -0.16, 0.09),
          ("Ridership quartile 4 (16.2-100% of enrolment-equivalent ridership), Table 2", 0.14, -0.05, 0.32), ("Overall, change-in-outcome model (Table 6)", 0.08, -0.01, 0.17)]
    for nm, e, lo, hi in bm:
        R["item5_conversion"]["benchmark_converted"].append({
            "effect": nm, "attendance_pp": e, "ci95": [lo, hi], "se_pp_(halfwidth/1.96)": rnd((hi - lo) / 2 / 1.96, 4), "ci_halfwidth_pp": rnd((hi - lo) / 2, 3),
            "chronic_absenteeism_pp_range_(x3_to_x7)": [rnd(e * 3, 3), rnd(e * 7, 3)], "ci_halfwidth_chronic_pp_range": [rnd((hi - lo) / 2 * 3, 3), rnd((hi - lo) / 2 * 7, 3)],
            "best_design_halfwidth_pp": hw, "converted_effect_above_design_halfwidth": [bool(e * 3 > hw), bool(e * 7 > hw)]})
    R["item5_benchmark_extraction"] = benchmark_block()
    json.dump(R, open(OUT_JSON, "w"), indent=1, default=str)
    print(json.dumps({k: R[k] for k in ["item2_coverage_by_arm_size", "item3_pooled_moments", "item6_bar"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
