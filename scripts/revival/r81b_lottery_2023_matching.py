"""R81b: re-run of the district-name matching for the 533 announced rows under the rules of
results/revival/R81_LOTTERY_2023_AS_DRAWN_PLAN.md, section "R81b, specified now before re-running". Identity only.

Strict rule: no bus outcome and no project status is tabulated by arm. The award table export is read for state, name, NCES ID and Prioritization only.
Inputs (no new downloads): results/revival/r81_announced_2023.csv (the 533 rows parsed from the saved releases by the R81 script, unchanged),
award table export, waitlist, 2023 priority list, CCD LEA directory 2021-22 (same files as R81).
Reuse (imported, not edited): scripts/revival/r81_lottery_2023_as_drawn.py (norm, relax, EXPAND, build_indexes, match_row).

Rule layering, applied per row in this order:
  R81      the R81 assignment is carried over unchanged (strict and relaxed stages, award table then directory).
  1a       codes removed from both sides (see strip_codes), R81 abbreviation tokens expanded, exact equality, unique ID among all names of the state (directory and award table).
  1b       as 1a, then the legal-form words THE, SCHOOL, SCHOOLS, DISTRICT, PUBLIC, UNIFIED, INDEPENDENT, CONSOLIDATED, COMMUNITY, COUNTY, CITY, TOWNSHIP, BOROUGH, PARISH, REGIONAL
           removed from both sides, accepted only if the reduced name belongs to exactly one district ID in the state.
  2        candidate names are the name as printed and the second name printed after 'for the'/'in the' (contractor or charter organisation with the district); each is reduced; the row
           is matched if the candidates together point to one ID.
  3        more than one ID at a step: the row stays unmatched and is listed; no later step is tried.
  4        no hand correction of misprints; unmatched rows show the nearest directory name (difflib ratio on strict-normalised names in the state), unassigned.
  5        rows still without a candidate in the release state: search all other states with form 1a only (not 1b), accepted if exactly one ID results; flagged cross_state.
Run:  python3 -I scripts/revival/r81b_lottery_2023_matching.py
"""
import csv, difflib, hashlib, importlib.util, json, re, zipfile
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path("/home/user/Public-Procurement-Control-Surface")
ZD = Path("/home/user/zdata/school_bus")
OUT = ROOT / "results" / "revival"
spec = importlib.util.spec_from_file_location("r81", ROOT / "scripts" / "revival" / "r81_lottery_2023_as_drawn.py")
r81 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r81)
norm, EXPAND, clean_cand = r81.norm, r81.EXPAND, r81.clean_cand

LEGAL = {"THE", "SCHOOL", "SCHOOLS", "DISTRICT", "PUBLIC", "UNIFIED", "INDEPENDENT", "CONSOLIDATED", "COMMUNITY", "COUNTY", "CITY", "TOWNSHIP", "BOROUGH", "PARISH", "REGIONAL"}


def strip_codes(name):
    s = str(name)
    s = re.sub(r"\([^)]*\d[^)]*\)", " ", s)                                              # number in brackets
    s = re.sub(r"#\s*[\w-]+", " ", s)                                                    # '#307'
    s = re.sub(r"\bNo\.?\s+[A-Za-z]{0,3}-?\d+[A-Za-z]*\b", " ", s, flags=re.I)           # 'No. 1', 'No. RE1'
    s = re.sub(r"\b(?:C?USD|ISD|RSD|HSD|SD)\b\.?\s*(?=[\w-]*\d)[\w-]+", " ", s, flags=re.I)  # marker followed by a code containing a digit
    s = re.sub(r"\b[RC]\s*-\s*(?:\d+|[IVXL]+)\b", " ", s, flags=re.I)                    # R-1, R-II, C-1
    s = re.sub(r"\b[A-Za-z]{1,3}-?\d+[A-Za-z]*\b", " ", s)                               # RE-1, RE1, 4J
    s = re.sub(r"\b\w*\d\w*(?:-\w+)?\b", " ", s)                                         # any remaining token with a digit (05, 33-5, 145)
    toks = []
    for tk in norm(s).split():
        toks.extend(EXPAND.get(tk, tk).split())
    return toks


def form_a(name):
    return " ".join(strip_codes(name))


def form_b(name):
    return " ".join(t for t in strip_codes(name) if t not in LEGAL)


def main():
    base = pd.read_csv(OUT / "r81_announced_2023.csv", dtype=str, keep_default_na=False)
    assert len(base) == 533
    ex = pd.read_excel(next((ZD / "epa_awards_export_user" / "raw").glob("*.xlsx")), dtype=str, usecols=["Funding Year", "School District State", "School District Name", "NCES District ID", "Prioritization"])
    ex.columns = ["fy", "st", "name", "id", "prio"]
    award = ex[ex.fy.str.strip() == "2023"].copy().reset_index(drop=True)
    dz = zipfile.ZipFile(ZD / "nces" / "raw" / "ccd_lea_029_2122_w_1a_071722.zip")
    directory = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str, usecols=["LEAID", "ST", "LEA_NAME"], encoding="latin-1")
    dir_state = dict(zip(directory.LEAID, directory.ST))
    award["st"] = [dir_state.get(i, s) if s == "-" else s for s, i in zip(award.st, award.id)]
    wl = pd.read_csv(ZD / "epa" / "derived" / "waitlist_2023_parsed_from_pdf.csv", dtype=str)
    pr_ids = set(pd.read_excel(ZD / "epa" / "raw" / "fy23-csb-rebates-prioritized-detailed-list-2023-09.xlsx", sheet_name="Prioritized Districts", header=3, dtype=str)["NCES ID"].str.strip())
    wl_ids = set(wl.nces_id.str.strip())
    award_ids = set(award.id)

    # universe: every (state, id, name) in directory and award table
    uni = [(s, i, n) for s, i, n in zip(directory.ST, directory.LEAID, directory.LEA_NAME)] + [(s, i, n) for s, i, n in zip(award.st, award.id, award.name)]
    id_state = {i: s for s, i, n in uni}
    id_name = dict(zip(award.id, award.name)); id_name.update(dict(zip(directory.LEAID, directory.LEA_NAME)))     # directory name preferred
    tbl_name = dict(zip(award.id, award.name))
    IA, IB = defaultdict(set), defaultdict(set)
    names_by_state = defaultdict(set)
    for s, i, n in uni:
        a, b = form_a(n), form_b(n)
        if a:
            IA[(s, a)].add(i)
        if b:
            IB[(s, b)].add(i)
        names_by_state[s].add((i, n))
    ia_by_key = defaultdict(set)                                   # key -> {(state, id)} for the cross-state step
    for (s, a), ids in IA.items():
        for i in ids:
            ia_by_key[a].add((s, i))

    def lookup(state, cands):
        """Return (status, ids, rule, name_used, used_second) for steps 1a then 1b within state."""
        for rule, f, idx in (("1a_codes_removed", form_a, IA), ("1b_legal_words_removed_unique", form_b, IB)):
            found = []
            for k, c in enumerate(cands):
                key = f(c)
                if key and (state, key) in idx:
                    found.append((c, k, idx[(state, key)]))
            if not found:
                continue
            allids = set().union(*[x[2] for x in found])
            if len(allids) == 1:
                return "matched", allids, rule, found[0][0], any(x[1] == 1 for x in found) and not any(x[1] == 0 for x in found)
            return "multiple", allids, rule, found[0][0], False
        return "none", set(), "", "", False

    res = []
    for _, r in base.iterrows():
        st = r.state
        cands = [c for c in (clean_cand(r.district_name_as_printed), clean_cand(r.second_name_as_printed)) if c]
        rec = {"r81_status": r.match_status, "r81_id": r.district_id}
        status, ids, rule, used, sec = lookup(st, cands)          # fresh pass of rules 1a/1b on every row (used for the 'changed' check)
        rec.update({"fresh_status": status, "fresh_ids": ids, "fresh_rule": rule})
        if r.match_status == "matched":
            rec.update({"id": r.district_id, "rule": "R81:" + r.match_stage, "used_second": r.match_name_used == clean_cand(r.second_name_as_printed) and r.second_name_as_printed != "", "cross_state": "", "reason": ""})
        elif status == "matched":
            rec.update({"id": next(iter(ids)), "rule": rule, "used_second": sec, "cross_state": "", "reason": ""})
        elif status == "multiple":
            rec.update({"id": "", "rule": "", "used_second": False, "cross_state": "", "reason": f"rule 1 gave {len(ids)} candidate IDs ({rule})", "multi_ids": ";".join(sorted(ids))})
        else:
            # rule 5: other states, form 1a only
            hits = set()
            for c in cands:
                k = form_a(c)
                if k:
                    hits |= {(s, i) for (s, i) in ia_by_key.get(k, set()) if s != st}
            if len({i for _, i in hits}) == 1:
                s2, i2 = next(iter(hits))
                rec.update({"id": i2, "rule": "5_other_state_1a", "used_second": False, "cross_state": f"release state {st}; district state {s2}", "reason": ""})
            elif len(hits) > 1:
                rec.update({"id": "", "rule": "", "used_second": False, "cross_state": "", "reason": f"no candidate in release state; {len({i for _, i in hits})} candidate IDs in other states", "multi_ids": ";".join(sorted(i for _, i in hits))})
            else:
                rec.update({"id": "", "rule": "", "used_second": False, "cross_state": "", "reason": "no district in the state (directory or award table) reduces to the same name"})
        # nearest directory name for unmatched rows (unassigned)
        if not rec["id"] and rec.get("multi_ids") and rec["reason"].startswith("rule 1"):
            rec.update({"nearest_name": " | ".join(id_name.get(i, "") for i in rec["multi_ids"].split(";")), "nearest_id_unassigned": "", "nearest_ratio": ""})
        elif not rec["id"]:
            q = norm(cands[0]) if cands else ""
            best = (0.0, "", "")
            for i, n in names_by_state.get(st, set()):
                rt = difflib.SequenceMatcher(None, q, norm(n)).ratio()
                if rt > best[0]:
                    best = (rt, n, i)
            rec.update({"nearest_name": best[1], "nearest_id_unassigned": best[2], "nearest_ratio": round(best[0], 3)})
        res.append(rec)

    rows = []
    for (_, r), rec in zip(base.iterrows(), res):
        i = rec["id"]
        rows.append({"row": len(rows) + 1, "state": r.state, "district_name_as_printed": r.district_name_as_printed, "second_name_as_printed": r.second_name_as_printed, "tier": r.tier, "dollars": r.dollars, "buses": r.buses,
                     "release_file": r.release_file, "r81_district_id": r.district_id, "r81b_district_id": i, "r81b_rule": rec["rule"], "used_second_name": "yes" if rec["used_second"] else "",
                     "district_state": id_state.get(i, "") if i else "", "cross_state_flag": rec["cross_state"], "matched_record_name": id_name.get(i, "") if i else "", "award_table_name_for_id": tbl_name.get(i, "") if i else "",
                     "unmatched_reason": rec["reason"], "candidate_ids_if_multiple": rec.get("multi_ids", ""), "nearest_directory_name_unassigned": rec.get("nearest_name", ""),
                     "nearest_name_ratio": rec.get("nearest_ratio", ""), "id_in_award_table_2023": ("yes" if i in award_ids else "no") if i else "",
                     "id_on_waitlist_2023": ("yes" if i in wl_ids else "no") if i else "", "id_on_2023_priority_list": ("yes" if i in pr_ids else "no") if i else ""})
    csvp = OUT / "r81b_announced_2023_matched.csv"
    with open(csvp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    sha = hashlib.sha256(csvp.read_bytes()).hexdigest()
    (OUT / "r81b_announced_2023_matched.sha256").write_text(f"{sha}  r81b_announced_2023_matched.csv\n")
    df = pd.DataFrame(rows)
    M = df[df.r81b_district_id != ""]
    n, nm = len(df), len(M)
    R = {"plan_section": "R81b, specified now before re-running", "run_date": "2026-12-06", "scope": "identity only; no outcome or status by arm", "csv_sha256": sha}
    R["G2"] = {"matched": nm, "rows": n, "share": nm / n, "threshold": 0.95, "met": bool(nm / n >= 0.95), "r81_matched": int((df.r81_district_id != "").sum()), "r81_share": float((df.r81_district_id != "").mean()),
               "by_rule": df[df.r81b_district_id != ""].r81b_rule.str.replace(r"^R81:.*", "R81 (carried over)", regex=True).value_counts().to_dict(),
               "rule2_rows_matched_on_second_name_among_new_matches": int(((df.used_second_name == "yes") & ~df.r81b_rule.str.startswith("R81") & (df.r81b_district_id != "")).sum()),
               "rule5_cross_state": df[df.r81b_rule == "5_other_state_1a"][["state", "district_name_as_printed", "district_state", "matched_record_name", "r81b_district_id"]].to_dict("records")}
    mult = df[df.candidate_ids_if_multiple != ""]
    R["rule1_multiple_candidates"] = {"n_unmatched_rows_with_more_than_one_candidate": int((df.unmatched_reason.str.startswith("rule 1")).sum()),
                                      "rows": [{"state": r.state, "name": r.district_name_as_printed, "reason": r.unmatched_reason, "candidate_ids": r.candidate_ids_if_multiple,
                                                "candidate_names": [id_name.get(i, "") for i in r.candidate_ids_if_multiple.split(";")]} for r in mult.itertuples()]}
    # R81 matches changed? fresh pass of rules 1a/1b alone on rows R81 had matched
    chk = {"same_id": 0, "no_hit_by_rules_1ab": 0, "multiple_candidates_by_rules_1ab": 0, "different_unique_id": []}
    for (_, r), rec in zip(base.iterrows(), res):
        if r.match_status != "matched":
            continue
        if rec["fresh_status"] == "matched":
            if r.district_id in rec["fresh_ids"]:
                chk["same_id"] += 1
            else:
                chk["different_unique_id"].append({"state": r.state, "name": r.district_name_as_printed, "r81_id": r.district_id, "r81_record": id_name.get(r.district_id, ""), "fresh_id": next(iter(rec["fresh_ids"])),
                                                   "fresh_record": id_name.get(next(iter(rec["fresh_ids"])), "")})
        elif rec["fresh_status"] == "multiple":
            chk["multiple_candidates_by_rules_1ab"] += 1
        else:
            chk["no_hit_by_rules_1ab"] += 1
    changed = int(((df.r81_district_id != "") & (df.r81_district_id != df.r81b_district_id)).sum())
    R["r81_matches_changed"] = {"assigned_ids_changed_vs_R81": changed, "R81_assignments_carried_over": True, "independent_check_of_R81_matches_under_rules_1a_1b": chk}
    # G3
    tbl = award.drop_duplicates("id")
    nwl = tbl[~tbl.id.isin(wl_ids)]
    found_ids = set(M.r81b_district_id)
    inrel = nwl[nwl.id.isin(found_ids)]
    nf = nwl[~nwl.id.isin(found_ids)]
    R["G3"] = {"table_distinct_ids": len(tbl), "on_waitlist": int(tbl.id.isin(wl_ids).sum()), "not_on_waitlist": len(nwl), "found_in_a_release": len(inrel), "share": len(inrel) / len(nwl), "threshold": 0.95,
               "met": bool(len(inrel) / len(nwl) >= 0.95), "unfound_n": len(nf), "unfound_by_state": {s: g[["name", "id", "prio"]].rename(columns={"name": "award_table_name", "id": "nces_id", "prio": "prioritization"}).to_dict("records") for s, g in nf.groupby("st")}}
    # tiers on the matched set, G4
    R["tier_counts_matched_set"] = M.tier.value_counts().to_dict()
    pt, nt = M[M.tier == "priority_electric_345000"], M[M.tier == "nonpriority_electric_200000"]
    wy, wn = wl[wl.prioritized == "Yes"], wl[wl.prioritized == "No"]
    pst, nst = sorted(set(pt.district_state) & set(wy.state)), sorted(set(nt.district_state) & set(wn.state))
    R["G4_matched_set"] = {"state_used": "the district's own state (directory or award table)",
                           "priority_tier": {"announced_matched": len(pt), "waitlisted_priority_yes": len(wy), "states_with_both": len(pst), "met": bool(len(pt) >= 150 and len(wy) >= 100 and len(pst) >= 20)},
                           "nonpriority_tier": {"announced_matched": len(nt), "waitlisted_priority_no": len(wn), "states_with_both": len(nst), "met": bool(len(nt) >= 150 and len(wn) >= 100 and len(nst) >= 20)}}
    R["G4_matched_set"]["met_in_at_least_one_tier"] = bool(R["G4_matched_set"]["priority_tier"]["met"] or R["G4_matched_set"]["nonpriority_tier"]["met"])
    R["matched_announced_absent_from_award_table_2023_total"] = int((M.id_in_award_table_2023 == "no").sum())
    R["matched_announced_also_on_waitlist"] = int((M.id_on_waitlist_2023 == "yes").sum())
    R["distinct_ids_among_matched"] = int(M.r81b_district_id.nunique())
    dup = M.r81b_district_id.value_counts()
    R["ids_assigned_to_more_than_one_row"] = {k: [(r.state, r.district_name_as_printed) for r in M[M.r81b_district_id == k].itertuples()] for k in dup[dup > 1].index}
    un = df[df.r81b_district_id == ""]
    R["unmatched"] = {"n": len(un), "rows": un[["state", "district_name_as_printed", "second_name_as_printed", "unmatched_reason", "nearest_directory_name_unassigned", "nearest_name_ratio"]].to_dict("records")}
    # 30-row check: every k-th matched row in file order
    k = nm // 30
    pick = M.iloc[[k * j - 1 for j in range(1, 31)]]
    R["check_30_matches"] = {"rule": f"matched rows in CSV order; every k-th with k = floor({nm}/30) = {k}, positions k, 2k, ..., 30k", "rows": [
        {"csv_row": r.row, "release_state": r.state, "release_name": r.district_name_as_printed, "second_name": r.second_name_as_printed, "rule": r.r81b_rule, "directory_name": r.matched_record_name, "award_table_name_for_id": r.award_table_name_for_id,
         "district_state": r.district_state, "id": r.r81b_district_id} for r in pick.itertuples()]}
    (OUT / "r81b_lottery_2023_matching.json").write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({"matched": nm, "share": nm / n, "by_rule": R["G2"]["by_rule"], "G3": {k: R["G3"][k] for k in ("found_in_a_release", "not_on_waitlist", "share", "unfound_n")}, "changed": changed}, indent=1))


if __name__ == "__main__":
    main()
