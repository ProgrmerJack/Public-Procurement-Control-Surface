"""R64d: one targeted check of the outcome data -- New York 2022 lottery applicants against the state voucher list.
Executes section "R64d" of results/revival/R64_LOTTERY_PAPER_PLAN.md as written. Counts only; no outcome comparison, no inference.

Run:  python3 -I scripts/revival/r64d_ny_check.py
Output: results/revival/r64d_ny_check.json

Inputs (all read-only):
  * NYSBIP School Bus Projects (NYSERDA, data.ny.gov 7nqt-yksu), one row per new bus, district NAME only:
    /home/user/zdata/school_bus/ny_open/raw/nysbip_7nqt-yksu.csv
  * 2022 applicants: waitlist parse (not selected; R54 parser, as in r54b) and selectee crosswalk (selected;
    /home/user/zdata/school_bus/epa/selectee_id_crosswalk.csv, exact_normalised rows), both with federal district IDs.
  * WRI Electric School Bus Adoption Dataset v10 (bus-level sheet), joined on federal district ID (never on names).
  * NCES CCD 2021-22 LEA directory (names of all New York LEAs), used only as the name universe for the voucher names.
Arms: selected / not selected (lottery-time status, as in r54b), crossed with prioritised (agency's May-2022 prioritised list
for selectees; waitlist 'Prioritized' flag for the waitlisted).
"""
import importlib.util, json, re, unicodedata, zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r54 = _load("r54", "scripts/revival/r54_school_bus_lottery.py")
r54b = _load("r54b", "scripts/revival/r54b_school_bus_itt.py")

OUT = ROOT / "results" / "revival" / "r64d_ny_check.json"
ZD = Path("/home/user/zdata/school_bus")
VOUCHER = ZD / "ny_open" / "raw" / "nysbip_7nqt-yksu.csv"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
CCD_DIR = ZD / "nces" / "raw" / "ccd_lea_029_2122_w_1a_071722.zip"
CUTOFF = pd.Timestamp("2025-12-31")

# --------------------------------------------------------------------------- name normalisation (applied identically to both sides)
GENERIC = [   # token sequences removed from the END of a name (repeatedly, longest first), and from the START when followed by 'of'
    "union free school district", "central school district", "city school district", "free school district",
    "school district", "public schools", "central school", "union free", "enlarged", "schools", "school", "district",
    "central", "city", "csd", "ufsd", "cusd", "cs", "sd",
]
GENERIC = sorted(GENERIC, key=lambda g: -len(g.split()))
RULES = [
    "1. Unicode NFKD, drop non-ASCII marks, lower case.",
    "2. '&' -> 'and'; delete '.' and apostrophes without leaving a space; every other non-alphanumeric character (hyphen, comma, slash, parentheses) -> one space; collapse whitespace.",
    "3. Repeatedly delete from the END of the name any of these word sequences (longest first): " + "; ".join(GENERIC) + ". Stop when none applies or only one word would remain.",
    "4. Delete from the START the same sequences when immediately followed by 'of' (e.g. 'csd of X', 'enlarged csd of X'), and a leading 'enlarged' or 'town of'.",
    "5. Compare the resulting strings for exact equality. No fuzzy matching, no abbreviation expansion (e.g. 'S.GLENS FALLS' stays 'sglens falls'), no containment matching.",
]


def norm_name(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = s.replace("&", " and ")
    s = re.sub(r"[.'`]", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    toks = s.split()
    changed = True
    while changed and len(toks) > 1:
        changed = False
        for g in GENERIC:
            gt = g.split()
            if len(toks) > len(gt) and toks[-len(gt):] == gt:
                toks = toks[:-len(gt)]; changed = True; break
    # leading 'X of' (csd of Middletown) and 'enlarged', 'town of'
    changed = True
    while changed and len(toks) > 1:
        changed = False
        for g in GENERIC + ["town"]:
            gt = g.split()
            if len(toks) > len(gt) + 1 and toks[:len(gt)] == gt and toks[len(gt)] == "of":
                toks = toks[len(gt) + 1:]; changed = True; break
        if not changed and len(toks) > 1 and toks[0] == "enlarged":
            toks = toks[1:]; changed = True
    return " ".join(toks)


def main():
    R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md (section R64d)", "run_date": "2026-12-05",
         "label": "counts only; bounds the outcome-data undercount for one state; no estimate or test",
         "name_normalisation_rules": RULES}
    NOTES = []

    # ----- 2022 applicants, New York
    wl, n_dollar, bad = r54.parse_waitlist_2022(r54.EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    wl["prior"] = wl.prioritized == "Yes"
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    matched["prior"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool)
    assert not matched.key.isin(set(wl.id)).any()
    excl = cw[cw.match_quality != "exact_normalised"]
    ny_wl = wl[wl.state == "NY"]
    ny_sel = matched[matched.state == "NY"]
    ny_excl = excl[excl.state == "NY"]
    arm = {}
    for i, p in zip(ny_wl.id, ny_wl.prior):
        arm[i] = ("not_selected", bool(p))
    for i, p in zip(ny_sel.key, ny_sel.prior):
        assert i not in arm
        arm[i] = ("selected", bool(p))
    R["applicants_new_york"] = {
        "waitlisted_not_selected": int(len(ny_wl)), "selected_matched_exact": int(len(ny_sel)),
        "selected_rows_not_assigned_to_an_id": int(len(ny_excl)),
        "selected_rows_not_assigned_detail": ny_excl[["row_id", "applicant_org", "district_name_pdf", "buses", "match_quality", "candidate_ids"]].to_dict("records"),
        "note": "Selectees with an ambiguous or missing ID (6 nationally) are not placed in an arm; New York rows among them are listed. Waitlisted districts later pulled from the waitlist stay 'not selected' (lottery-time status, as in r54b)."}
    ny_ids = set(arm)

    # ----- NY name universe: every New York LEA in the CCD 2021-22 directory
    dz = zipfile.ZipFile(CCD_DIR)
    ccd = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str, usecols=["LEAID", "ST", "LEA_NAME"], encoding="latin-1")
    ccd = ccd[ccd.ST == "NY"].copy()
    ccd["nn"] = ccd.LEA_NAME.map(norm_name)
    missing = sorted(ny_ids - set(ccd.LEAID))
    R["ccd_name_universe"] = {"ny_lea_rows": int(len(ccd)), "applicant_ids_not_in_ccd_ny_directory": missing}
    by_name = ccd.groupby("nn").LEAID.apply(sorted).to_dict()

    # ----- voucher list
    v = pd.read_csv(VOUCHER, dtype=str)
    v["approved"] = pd.to_datetime(v["Date Project Approved"], format="%m/%d/%Y")
    v["closed"] = pd.to_datetime(v["Date Closed"], format="%m/%d/%Y")
    v["name"] = v["School District Name"].str.strip()
    v["appr_by"] = v.approved <= CUTOFF
    v["comp_by"] = (v.Status == "Closed") & (v.closed <= CUTOFF)
    assert (v.Status.isin(["Approved", "Closed"])).all() and v.approved.notna().all()
    assert v.loc[v.Status == "Approved", "closed"].isna().all()
    n_closed_nodate = int(((v.Status == "Closed") & v.closed.isna()).sum())   # Closed with no closing date: cannot be dated, not counted as completed by the cut-off
    NOTES.append(f"{n_closed_nodate} voucher rows have Status = Closed but no Date Closed; they cannot be dated and are not counted as completed by 2025-12-31 (they are counted as approved if their approval date is on or before the cut-off).")
    names = v.groupby("name").agg(buses_all=("name", "size"), buses_approved_by_cutoff=("appr_by", "sum"), buses_completed_by_cutoff=("comp_by", "sum")).reset_index()
    names["nn"] = names.name.map(norm_name)
    names["cands"] = names.nn.map(lambda k: by_name.get(k, []))
    names["n_cand"] = names.cands.map(len)
    R["voucher_list"] = {
        "file": "NYSBIP School Bus Projects: Beginning 2023 (NYSERDA, data.ny.gov 7nqt-yksu); reporting period " + v["Reporting Period"].iloc[0],
        "rows_buses": int(len(v)), "closed_rows_without_closing_date": n_closed_nodate, "distinct_names": int(len(names)),
        "approved_by_2025-12-31_definition": "bus row with Date Project Approved <= 2025-12-31 (status Approved or Closed)",
        "completed_by_2025-12-31_definition": "bus row with Status = Closed and Date Closed <= 2025-12-31",
        "buses_approved_by_cutoff": int(v.appr_by.sum()), "names_approved_by_cutoff": int(names[names.buses_approved_by_cutoff > 0].shape[0]),
        "buses_completed_by_cutoff": int(v.comp_by.sum()), "names_completed_by_cutoff": int(names[names.buses_completed_by_cutoff > 0].shape[0]),
        "check_against_notes_(409 buses/67 names approved; 45 buses/18 names completed)": [int(v.appr_by.sum()), int(names[names.buses_approved_by_cutoff > 0].shape[0]),
                                                                                          int(v.comp_by.sum()), int(names[names.buses_completed_by_cutoff > 0].shape[0])]}

    uniq = names[names.n_cand == 1].copy(); uniq["leaid"] = uniq.cands.str[0]
    amb = names[names.n_cand > 1]; unm = names[names.n_cand == 0]
    uniq["applicant"] = uniq.leaid.isin(ny_ids)
    R["name_matching"] = {
        "voucher_names_total": int(len(names)), "matched_to_exactly_one_ny_lea": int(len(uniq)),
        "matched_and_2022_applicant": int(uniq.applicant.sum()), "matched_but_not_a_2022_applicant": int((~uniq.applicant).sum()),
        "ambiguous_more_than_one_ny_lea": int(len(amb)), "unmatched_no_ny_lea_with_same_normalised_name": int(len(unm)),
        "ambiguous_names_NOT_ASSIGNED": [{"voucher_name": r.name, "normalised": r.nn, "candidate_leaids": r.cands, "candidate_names": [ccd.set_index("LEAID").LEA_NAME[c] for c in r.cands],
                                          "buses_approved_by_cutoff": int(r.buses_approved_by_cutoff), "buses_completed_by_cutoff": int(r.buses_completed_by_cutoff)} for r in amb.itertuples()],
        "unmatched_names_NOT_ASSIGNED": [{"voucher_name": r.name, "normalised": r.nn, "buses_all_dates": int(r.buses_all),
                                          "buses_approved_by_cutoff": int(r.buses_approved_by_cutoff), "buses_completed_by_cutoff": int(r.buses_completed_by_cutoff)} for r in unm.itertuples()],
        "unmatched_or_ambiguous_names_count": int(len(amb) + len(unm)),
        "unmatched_or_ambiguous_names_with_approved_bus_by_cutoff": int((amb.buses_approved_by_cutoff > 0).sum() + (unm.buses_approved_by_cutoff > 0).sum()),
        "unmatched_or_ambiguous_names_with_completed_bus_by_cutoff": int((amb.buses_completed_by_cutoff > 0).sum() + (unm.buses_completed_by_cutoff > 0).sum()),
        "matched_not_applicant_names": [{"voucher_name": r.name, "leaid": r.leaid, "ccd_name": ccd.set_index("LEAID").LEA_NAME[r.leaid],
                                         "buses_approved_by_cutoff": int(r.buses_approved_by_cutoff), "buses_completed_by_cutoff": int(r.buses_completed_by_cutoff)}
                                        for r in uniq[~uniq.applicant].itertuples()],
        "matched_applicant_names": [{"voucher_name": r.name, "leaid": r.leaid, "ccd_name": ccd.set_index("LEAID").LEA_NAME[r.leaid], "arm": "%s%s" % (arm[r.leaid][0], ", prioritised" if arm[r.leaid][1] else ", not prioritised"),
                                     "buses_approved_by_cutoff": int(r.buses_approved_by_cutoff), "buses_completed_by_cutoff": int(r.buses_completed_by_cutoff)}
                                    for r in uniq[uniq.applicant].itertuples()]}
    # two voucher names mapping to one LEA are one district
    dup = uniq.groupby("leaid").name.apply(list); dup = dup[dup.map(len) > 1]
    R["name_matching"]["leaids_reached_by_more_than_one_voucher_name_(counted_once)"] = {k: v_ for k, v_ in dup.items()}

    # per-LEA voucher status (district level)
    lea = uniq.groupby("leaid").agg(appr=("buses_approved_by_cutoff", "sum"), comp=("buses_completed_by_cutoff", "sum"))
    appr_ids = set(lea[lea.appr > 0].index); comp_ids = set(lea[lea.comp > 0].index)

    # ----- adoption dataset (bus level, joined on federal ID)
    _, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    buses = r54b.add_categories(buses)
    bb = buses[buses.key.notna()]
    any_bus = set(bb.key)
    nonfed = set(bb[bb.cat == "strict_nonfederal"].key)
    R["adoption_dataset"] = {
        "version": "WRI Electric School Bus Adoption Dataset v10 (June 2026)", "join": "federal district ID (LEA ID) of the bus row; rows with an invalid ID cannot be joined",
        "any_bus_at_any_stage": "at least one bus row for the district ID, status Awarded, Ordered, Delivered or Operating",
        "non_federal_bus_at_any_stage": "at least one bus row whose category is strict_nonfederal (r54b definition: no Clean School Bus programme source, no source matching R54's federal pattern [Clean Heavy-Duty, DERA/Diesel Emissions Reduction, American Rescue/ARP, CMAQ], and at least one non-blank funding source)",
        "bus_rows_total": int(len(buses)), "bus_rows_without_valid_district_id": int(buses.key.isna().sum()), "status_values": buses.status.value_counts().to_dict()}

    # ----- the table
    order = [("selected", True), ("selected", False), ("not_selected", True), ("not_selected", False)]
    table = {}
    def cnt(ids):
        return {"districts": len(ids), "adoption_non_federal_bus_any_stage": len(ids & nonfed), "adoption_any_bus_any_stage": len(ids & any_bus)}
    for a, p in order + [("selected", None), ("not_selected", None), (None, None)]:
        ids = {i for i, (aa, pp) in arm.items() if (a is None or aa == a) and (p is None or pp == p)}
        key = f"{a or 'all_applicants'}|{'all' if p is None else ('prioritised' if p else 'not_prioritised')}"
        table[key] = {"districts": len(ids),
                      "on_voucher_list_approved_by_2025-12-31": {"districts": len(ids & appr_ids), "of_which": {k: v_ for k, v_ in cnt(ids & appr_ids).items() if k != "districts"}},
                      "on_voucher_list_completed_by_2025-12-31": {"districts": len(ids & comp_ids), "of_which": {k: v_ for k, v_ in cnt(ids & comp_ids).items() if k != "districts"}}}
    R["table_by_arm"] = table
    R["voucher_districts_matched_to_a_ny_lea"] = {"approved_by_cutoff": len(appr_ids), "completed_by_cutoff": len(comp_ids),
                                                 "of_which_applicants_approved": len(appr_ids & ny_ids), "of_which_applicants_completed": len(comp_ids & ny_ids),
                                                 "adoption_non_federal_bus_any_stage_among_non_applicant_voucher_districts_approved": len((appr_ids - ny_ids) & nonfed),
                                                 "adoption_any_bus_any_stage_among_non_applicant_voucher_districts_approved": len((appr_ids - ny_ids) & any_bus),
                                                 "note": "context for the unmatched list: voucher districts that are not 2022 applicants are outside the arms"}
    # internal consistency
    s = sum(table[f"{a}|{'prioritised' if p else 'not_prioritised'}"]["districts"] for a, p in order)
    assert s == table["all_applicants|all"]["districts"] == len(ny_ids)
    assert len(appr_ids & ny_ids) == table["all_applicants|all"]["on_voucher_list_approved_by_2025-12-31"]["districts"]
    R["checks"] = {"arm_cells_sum_to_ny_applicants": True, "ny_applicants_total": len(ny_ids)}

    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Voucher-list names are matched only by exact equality after the normalisation rules above; state-style abbreviations and truncations (e.g. 'S.GLENS FALLS', 'GEORGETOWN-S.OTSELIC', 'NYC') do not match and are listed, not assigned. Counts are therefore lower bounds on districts present on the voucher list.",
        "The voucher list holds only buses funded by the NY School Bus Incentive Program; it is not a count of all New York electric school buses.",
        "'Non-federal bus' = r54b's strict_nonfederal category; buses whose funding fields are all blank (category unknown) are counted in 'any bus' only.",
        "'Any bus at any stage' includes the 2022-round buses of selected districts by construction.",
        "No rates, comparisons between arms, or interpretation are given."]
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
