"""R66b: items 6 and 7 of section "R66, specified 2026-12-05 before running" of results/revival/R64_LOTTERY_PAPER_PLAN.md.
  Item 6: vintage of the diesel buses eligible for replacement, from the bus-level national fleet file (WRI "Dataset of U.S. School Bus
          Fleets" v3, May 2024), for the 368 selected and 917 non-selected prioritised districts; coverage rule; benefit per additional
          bus with the model-year mix if the rule is met.
  Item 7: outcome data against state records, by arm, counts only (New York format of scripts/revival/r64d_ny_check.py), for the state
          folders on disk that name districts.
Counts and arithmetic only; no inference.

Run:  python3 -I scripts/revival/r66b_vintage_and_state_records.py
Output: results/revival/r66b_vintage_and_state_records.json

Untrusted inputs are read, never executed: the fleet workbook is read from the archive extracted into the new folder
/home/user/zdata/school_bus/wri_fleets/x_r66/ (extracted from raw/fleets_v3_may2024.zip with a path-traversal check); the FLDOE
PDF is read with pdftotext. Repository scripts r54, r54b, r65 are imported (not edited, main() not run).
Sample (368 selected / 917 non-selected prioritised districts in the adoption dataset's district sheet): r65.build_sample(), which is a
copy of r54b main()'s construction; counts asserted below.
"""
import importlib.util, json, re, subprocess, unicodedata, zipfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


r54 = _load("r54", "scripts/revival/r54_school_bus_lottery.py")
r54b = _load("r54b", "scripts/revival/r54b_school_bus_itt.py")
r65 = _load("r65", "scripts/revival/r65_published_benefit.py")

OUT = ROOT / "results" / "revival" / "r66b_vintage_and_state_records.json"
ZD = Path("/home/user/zdata/school_bus")
FLEET_XLSX = ZD / "wri_fleets" / "x_r66" / "dataset_us_school_bus_fleets_v3_may_2024" / "Dataset of U.S. School Bus Fleets_FULL_v3_2024-05-10.xlsx"
PARAMS = ROOT / "results" / "revival" / "r65_parameters.csv"
R65_JSON = ROOT / "results" / "revival" / "r65_published_benefit.json"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
CCD_ZIP = ZD / "nces" / "raw" / "ccd_lea_029_2122_w_1a_071722.zip"
FL_PDF = ZD / "fl_fldoe" / "raw" / "SchDistTrans2324.pdf"
CLIMATE = 40400
MIN_CLASS_N = 10
R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md, section R66 items 6 and 7", "run_date": "2026-12-05", "label": "counts and arithmetic only; no inference"}
NOTES = []


def rnd(x, k=4):
    return None if x is None or (isinstance(x, float) and x != x) else round(float(x), k)


def nid(v):
    try:
        return r54.norm_id(v)
    except ValueError:
        return None


# =================================================================================================== the fleet file
def read_fleet():
    b = pd.read_excel(FLEET_XLSX, sheet_name="Compiled bus-level data")
    d = pd.read_excel(FLEET_XLSX, sheet_name="Compiled district-level data")
    src = pd.read_excel(FLEET_XLSX, sheet_name="Data cleaning and sources", header=None)
    return b, d, src


def table5(src):
    """Table 5 of the 'Data cleaning and sources' sheet: data availability, source and date per state."""
    hit = np.where(src.eq("State or Territory").values)
    r0, c0 = int(hit[0][0]), int(hit[1][0])
    rows = []
    for i in range(r0 + 1, len(src)):
        st = src.iat[i, c0]
        if pd.isna(st):
            break
        rows.append({"state": str(st), "included": None if pd.isna(src.iat[i, c0 + 1]) else str(src.iat[i, c0 + 1]),
                     "method": None if pd.isna(src.iat[i, c0 + 2]) else str(src.iat[i, c0 + 2]),
                     "source": None if pd.isna(src.iat[i, c0 + 3]) else str(src.iat[i, c0 + 3]),
                     "date_source_collected_or_updated": None if pd.isna(src.iat[i, c0 + 4]) else str(src.iat[i, c0 + 4])})
    return rows


def table3(src):
    """Table 3: variable used for bus year in the 'District Summary' sheet, per state abbreviation."""
    hit = np.where(src.eq("Year Variable").values)
    r0, c0 = int(hit[0][0]), int(hit[1][0])
    rows = {}
    for i in range(r0 + 1, len(src)):
        st = src.iat[i, c0 - 1]
        if pd.isna(st):
            break
        rows[str(st)] = None if pd.isna(src.iat[i, c0]) else str(src.iat[i, c0])
    return rows


def prep_fleet(b):
    b = b.copy()
    b["key"] = b["LEAID"].map(nid)                                   # federal district ID: 7-digit NCES LEAID (6-digit zero-padded); anything else None
    def my_exact(v):
        if isinstance(v, str):
            m = re.fullmatch(r"((?:19|20)\d\d)(?:\s*\(ran VIN.*\))?", v.strip())   # a single year; '2022 (ran VIN)' (31 buses) is read as 2022
            return float(m.group(1)) if m else np.nan
        return float(v) if v == v else np.nan
    b["my"] = b["Model year"].map(my_exact)                           # primary: field 'Model year', single four-digit year only
    b["my_range_string"] = b["Model year"].map(lambda v: isinstance(v, str)) & b["my"].isna()
    b["ys"] = pd.to_numeric(b["Year for summary sheets"], errors="coerce")   # alternative: WRI's combined year variable
    f = b["Fuel type"].astype("string").str.strip().str.lower()
    b["fuel"] = f
    b["diesel"] = f.eq("diesel").fillna(False).astype(bool)
    dt = b["Date updated or last inspected"]
    b["upd_year"] = dt.map(lambda v: v.year if hasattr(v, "year") and v.year >= 2010 else np.nan)
    return b


def describe_fleet(b, d, src):
    out = {"file": "dataset_us_school_bus_fleets_v3_may_2024/Dataset of U.S. School Bus Fleets_FULL_v3_2024-05-10.xlsx, sheet 'Compiled bus-level data' (from raw/fleets_v3_may2024.zip, extracted to wri_fleets/x_r66/)",
           "publisher_version": "WRI, Dataset of U.S. School Bus Fleets v3, May 2024; built from state agency records requested Mar-Nov 2022"}
    out["unit_of_observation"] = "one row per bus (WRI Bus ID unique: %s)" % bool(b["WRI Bus ID"].is_unique)
    out["fields"] = {"district_or_operator_identity": ["LEAID (federal district ID)", "WRI Entity ID", "State District ID", "Name of school district or primary user", "Public school district (with LEAID) or other?"],
                     "state": "State", "fuel_type": "Fuel type", "model_year": "Model year (also Chassis year, Build date, Bus age, VIN)",
                     "year_variable_used_by_WRI_for_summary_sheets": "Year for summary sheets",
                     "data_year": ["Date updated or last inspected (per-bus record date)", "Table 5 of the 'Data cleaning and sources' sheet: date the source collected or updated the data, per state"]}
    out["buses"] = int(len(b)); out["states_in_bus_level_sheet"] = int(b["State"].nunique())
    out["buses_with_valid_federal_district_id"] = int(b.key.notna().sum())
    out["buses_with_nonblank_non_federal_LEAID_string"] = int((b["LEAID"].map(lambda v: isinstance(v, str)) & b.key.isna()).sum())
    out["buses_without_LEAID"] = int(b["LEAID"].isna().sum())
    out["distinct_federal_district_ids"] = int(b.key.nunique())
    out["distinct_WRI_entity_ids"] = int(b["WRI Entity ID"].nunique())
    out["buses_public_school_district_flag"] = b["Public school district (with LEAID) or other?"].value_counts(dropna=False).to_dict()
    out["fuel_type_values_raw"] = b["Fuel type"].value_counts(dropna=False).to_dict()
    out["buses_diesel_case_insensitive_exact"] = int(b.diesel.sum()); out["buses_fuel_blank"] = int(b["Fuel type"].isna().sum())
    out["model_year_field"] = {"buses_with_single_year": int(b.my.notna().sum()), "buses_with_range_or_bin_string_not_usable": int(b.my_range_string.sum()),
                               "buses_blank": int(b["Model year"].isna().sum()), "min": float(b.my.min()), "max": float(b.my.max()),
                               "range_string_values_examples": b.loc[b.my_range_string, "Model year"].value_counts().head(8).to_dict()}
    out["year_for_summary_sheets_field"] = {"buses_populated": int(b.ys.notna().sum()), "buses_populated_where_model_year_blank": int((b.ys.notna() & b.my.isna()).sum()),
                                           "agrees_with_model_year_where_both": [int(((b.ys == b.my) & b.my.notna() & b.ys.notna()).sum()), int((b.my.notna() & b.ys.notna()).sum())],
                                           "year_variable_by_state_table3": table3(src)}
    out["data_year_field_date_updated_or_last_inspected"] = {"buses_with_a_date_2010_or_later": int(b.upd_year.notna().sum()), "year_counts": {int(k): int(v) for k, v in b.upd_year.value_counts().sort_index().items()}}
    g = b.groupby("State")
    st = pd.DataFrame({"buses": g.size(), "buses_with_model_year_field": g.my.agg(lambda s: int(s.notna().sum())), "buses_with_year_for_summary_sheets": g.ys.agg(lambda s: int(s.notna().sum())),
                       "buses_with_fuel_type": g["Fuel type"].agg(lambda s: int(s.notna().sum())), "buses_with_valid_federal_id": g.key.agg(lambda s: int(s.notna().sum())),
                       "districts_with_federal_id": g.key.nunique(), "most_common_update_year": g.upd_year.agg(lambda s: None if s.dropna().empty else int(s.dropna().mode().iloc[0]))})
    out["by_state"] = {k: {kk: (None if pd.isna(vv) else int(vv)) for kk, vv in v.items()} for k, v in st.iterrows()}
    out["states_with_model_year_field_populated_for_all_buses"] = sorted(st.index[st.buses_with_model_year_field == st.buses])
    out["states_with_model_year_field_populated_for_some_not_all"] = sorted(st.index[(st.buses_with_model_year_field > 0) & (st.buses_with_model_year_field < st.buses)])
    out["states_with_model_year_field_blank"] = sorted(st.index[st.buses_with_model_year_field == 0])
    out["states_without_fuel_type"] = sorted(st.index[st.buses_with_fuel_type == 0])
    out["table5_data_availability_source_and_date_by_state"] = table5(src)
    out["district_level_sheet"] = {"rows": int(len(d)), "states": sorted(d["State"].dropna().unique().tolist()),
                                   "note": "'Compiled district-level data': the states whose agency file was district-level (no bus rows); model year only in age bins (e.g. 2005-2009), which cannot separate 2006 from 2007; not used for the vintage shares."}
    return out, st


# =================================================================================================== item 6
def sample_with_awards():
    main_, samp, matched = r65.build_sample()
    assert int((main_.win == 1).sum()) == 368 and int((main_.win == 0).sum()) == 917, "sample not reproduced"
    aw = matched.set_index("key")["buses"].astype(int)
    main_ = main_.copy()
    main_["award_buses"] = main_.id.map(aw)
    assert main_.loc[main_.win == 1, "award_buses"].notna().all() and main_.loc[main_.win == 0, "award_buses"].isna().all()
    return main_, samp, matched


def vintage_block(b, main_, ycol):
    """Vintage of diesel buses with year <= 2010 for sample districts. ycol = 'my' (primary) or 'ys' (alternative)."""
    bb = b[b.key.notna()]
    yb = bb[bb[ycol].notna()]
    linked_ids = set(bb.key); with_year = set(yb.key)
    with_year_fuel = set(yb[yb.fuel.notna()].key)
    d10 = yb[yb.diesel & (yb[ycol] <= 2010)].copy()
    d10["cls"] = np.where(d10[ycol] <= 2000, "le2000", np.where(d10[ycol] <= 2006, "y2001_2006", "y2007_2010"))
    cnt = d10.groupby(["key", "cls"]).size().unstack(fill_value=0).reindex(columns=["le2000", "y2001_2006", "y2007_2010"], fill_value=0)
    cnt["tot"] = cnt.sum(axis=1); cnt["le2006"] = cnt.le2000 + cnt.y2001_2006
    nbus_all = bb.groupby("key").size(); nbus_year = yb.groupby("key").size()
    res = {}
    dist_rows = {}
    for lab, w in (("selected", 1), ("non_selected", 0)):
        g = main_[main_.win == w]
        ids = set(g.id)
        linked = ids & linked_ids; wy = ids & with_year; wyf = ids & with_year_fuel; contrib = ids & set(cnt.index)
        c = cnt.loc[sorted(contrib)] if contrib else cnt.iloc[0:0]
        r = {"districts_in_sample": int(len(g)), "linked_by_federal_id": int(len(linked)), "linked_with_model_year_for_at_least_one_bus": int(len(wy)),
             "linked_with_model_year_and_fuel_type_for_at_least_one_bus": int(len(wyf)),
             "linked_with_year_for_every_bus": int(sum(nbus_year.get(i, 0) == nbus_all.get(i, -1) for i in wy)),
             "contributing_districts_with_at_least_one_diesel_bus_year_le_2010": int(len(contrib)),
             "diesel_buses_year_le_2010": int(c.tot.sum()), "of_which_year_le_2006": int(c.le2006.sum()),
             "share_year_le_2006_unweighted_bus": rnd(c.le2006.sum() / c.tot.sum()) if len(c) else None,
             "distribution_unweighted_bus": {k: {"buses": int(c[k].sum()), "share": rnd(c[k].sum() / c.tot.sum())} for k in ["le2000", "y2001_2006", "y2007_2010"]} if len(c) else None}
        if w == 1:
            awd = g.set_index("id").award_buses.reindex(c.index).astype(float)
            W = awd.sum()
            r["award_buses_of_contributing_districts"] = int(W)
            r["award_buses_all_selected_districts_in_sample"] = int(g.award_buses.sum())
            r["share_year_le_2006_award_weighted"] = rnd(float((awd * c.le2006 / c.tot).sum() / W)) if len(c) else None
            r["distribution_award_weighted"] = {k: {"share": rnd(float((awd * c[k] / c.tot).sum() / W))} for k in ["le2000", "y2001_2006", "y2007_2010"]} if len(c) else None
            r["note_award_weighted"] = "each contributing selected district counts in proportion to its buses awarded (crosswalk 'buses'); its share = its diesel buses of year <= 2006 / its diesel buses of year <= 2010 (shares by vintage class likewise)"
        else:
            r["share_year_le_2006_award_weighted"] = None
            r["note_award_weighted"] = "not applicable: non-selected districts were awarded no buses"
        res[lab] = r
    # coverage by state (sample districts)
    bystate = {}
    for st_, gg in main_.groupby("state"):
        row = {}
        for lab, w in (("selected", 1), ("non_selected", 0)):
            ids = set(gg[gg.win == w].id)
            row[lab] = {"n": len(ids), "linked": len(ids & linked_ids), "with_model_year": len(ids & with_year), "contributing": len(ids & set(cnt.index))}
        bystate[st_] = row
    cov_sel = res["selected"]["linked_with_model_year_for_at_least_one_bus"] / 368
    cov = {"definition": "selected sample districts linked by federal ID with a usable year for at least one bus, over the 368 selected districts",
           "year_field": {"my": "'Model year' (single four-digit year; range or bin strings are not usable)", "ys": "'Year for summary sheets' (WRI's combined year variable: model year or the state's equivalent, Table 3)"}[ycol],
           "selected_with_year": res["selected"]["linked_with_model_year_for_at_least_one_bus"], "of": 368, "share": rnd(cov_sel), "rule": "at least half of selected districts",
           "rule_met": bool(cov_sel >= 0.5),
           "stricter_counts": {"selected_with_year_and_fuel": res["selected"]["linked_with_model_year_and_fuel_type_for_at_least_one_bus"], "selected_contributing_to_the_shares": res["selected"]["contributing_districts_with_at_least_one_diesel_bus_year_le_2010"]}}
    return {"year_field": cov["year_field"], "arms": res, "coverage_rule": cov, "coverage_by_state_sample_districts": bystate}, (cnt, with_year)


def health_values():
    p = pd.read_csv(PARAMS)
    h = p[(p.case == "health, base") & (p.unit == "2022 USD per bus") & (p.model_year.astype(str).isin(["2005", "2010"]))]
    out = {}
    for r in h.itertuples():
        out[(str(r.model_year), r.county_class)] = float(r.value)
    return out


def benefit_block(main_, cnt_wy, matched):
    """Published benefit per additional bus with the model-year mix; county classes and additional-bus weights exactly as r65."""
    cnt, with_year = cnt_wy
    m = r65.attach_county_class(main_.copy())
    s = m[m.has_class].copy(); s["class_code"] = s.class_code.astype(int)
    cls = {c: r65.cell_stats(s[s.class_code == c]) for c in r65.CLASSES}
    adds = {c: cls[c]["additional_buses_raw"] for c in r65.CLASSES}
    H = health_values()
    stored = json.load(open(R65_JSON))["benefits"]["results"]["base"]
    def stored_val(case, grp):
        return stored[case]["groups"][grp]["total"]["benefit_usd_per_additional_bus"]
    sel = m[m.win == 1]
    out = {}
    for lab, basis in [("bus_pooled_share", "contributing"), ("award_weighted_share", "contributing"),
                       ("bus_pooled_share|threshold_counts_linked_selected_districts_with_a_year", "with_year"),
                       ("award_weighted_share|threshold_counts_linked_selected_districts_with_a_year", "with_year")]:
        lab0 = lab.split("|")[0]
        # class and overall shares among linked selected districts that contribute (>= 1 diesel bus year <= 2010)
        def share(ids):
            ids = [i for i in ids if i in cnt.index]
            c = cnt.loc[ids]
            if c.tot.sum() == 0:
                return None, 0
            if lab0 == "bus_pooled_share":
                return float(c.le2006.sum() / c.tot.sum()), len(c)
            w = sel.set_index("id").award_buses.reindex(c.index).astype(float)
            return float((w * c.le2006 / c.tot).sum() / w.sum()), len(c)
        s_all, n_all = share(sel.id.tolist())
        rows = {}; tot = {}
        for c in r65.CLASSES:
            nm = r65.class_name(c)
            ids = sel[sel.class_code == c].id.tolist()
            s_c, n_c = share(ids)
            n_thr = n_c if basis == "contributing" else int(sum(i in with_year for i in ids))
            used_overall = (n_thr < MIN_CLASS_N) or s_c is None
            sh = s_all if used_overall else s_c
            h = sh * H[("2005", nm)] + (1 - sh) * H[("2010", nm)]
            tot[c] = h + CLIMATE
            rows[nm] = {"selected_districts_in_class": int(len(ids)), "linked_selected_districts_contributing_to_share": n_c, "linked_selected_districts_with_a_year": int(sum(i in with_year for i in ids)),
                        "class_share_year_le_2006": rnd(s_c), "overall_share_used_because_fewer_than_10": bool(used_overall), "share_used": rnd(sh),
                        "health_2005_value": H[("2005", nm)], "health_2010_value": H[("2010", nm)], "health_mix": rnd(h, 2), "total_with_climate_40400": rnd(tot[c], 2),
                        "stored_2010_bracket_total": rnd(stored_val("MY2010", nm), 2), "stored_2005_bracket_total": rnd(stored_val("MY2005", nm), 2),
                        "additional_buses_raw_weight": rnd(adds[c], 4)}
        overall = sum(adds[c] * tot[c] for c in r65.CLASSES) / sum(adds[c] for c in r65.CLASSES)
        out[lab] = {"overall_share_year_le_2006_among_contributing_linked_selected": rnd(s_all), "contributing_linked_selected_districts": n_all,
                    "overall_benefit_usd_per_additional_bus": rnd(overall, 2),
                    "stored_2010_bracket_overall": rnd(stored_val("MY2010", "Overall (weighted by additional buses)"), 2),
                    "stored_2005_bracket_overall": rnd(stored_val("MY2005", "Overall (weighted by additional buses)"), 2), "by_class": rows}
    # checks: this code reproduces the stored brackets when the share is set to 0 and 1
    for case, sh in (("MY2010", 0.0), ("MY2005", 1.0)):
        tt = {c: sh * H[("2005", r65.class_name(c))] + (1 - sh) * H[("2010", r65.class_name(c))] + CLIMATE for c in r65.CLASSES}
        ov = sum(adds[c] * tt[c] for c in r65.CLASSES) / sum(adds[c] for c in r65.CLASSES)
        assert abs(ov - stored_val(case, "Overall (weighted by additional buses)")) < 0.01, (case, ov)   # csv values are rounded to 2 decimals
        for c in r65.CLASSES:
            assert abs(tt[c] - stored_val(case, r65.class_name(c))) < 0.01
    out["threshold_basis_note"] = "the plan says 'fewer than 10 linked selected districts'; default basis counts the districts that contribute to the class share (at least one diesel bus of year <= 2010); the variants with '|threshold_counts_linked_selected_districts_with_a_year' count every linked selected district in the class with a usable year"
    out["check"] = "formula with share 0 and 1 reproduces stored r65 overall and class totals for model year 2010 and 2005 to within 0.01 USD (the csv values are rounded to 2 decimals; asserted)"
    out["definitions"] = ("per-bus health value of a county class = share x (model-year-2005 value) + (1 - share) x (model-year-2010 value), values from results/revival/r65_parameters.csv "
                          "('health, base', derived per-mile x 156,214); climate 40,400 in every class; overall = classes weighted by r65's raw additional buses; "
                          "share = diesel buses of year <= 2006 over diesel buses of year <= 2010 among linked selected districts of the class (bus-pooled), or the award-weighted mean of district shares; "
                          "a class with fewer than 10 contributing linked selected districts uses the overall share (all counties)")
    return out


# =================================================================================================== item 7
FL_RULES = [
    "1. Unicode NFKD, drop non-ASCII, lower case.",
    "2. '&' -> 'and'; delete '.' and apostrophes without leaving a space; every other non-alphanumeric character (hyphen, slash, comma) -> one space; collapse whitespace.",
    "3. Compare strings for exact equality. No other stripping, no fuzzy or containment matching. FLDOE names are county names ('Miami-Dade', 'St. Johns'); the name universe is the CCD 2021-22 Florida LEA directory (LEA_NAME).",
    "4. A FLDOE name matching more than one CCD LEA, or none, is listed and not assigned."]


def norm_fl(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    s = re.sub(r"[.'`]", "", s)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def parse_fldoe():
    txt = subprocess.run(["pdftotext", "-layout", str(FL_PDF), "-"], capture_output=True, text=True, check=True).stdout.splitlines()
    blocks, cur = [], None
    for ln in txt:
        m = re.match(r"^(\S.*?)\s+\((\d+)\)\s+Fiscal Year 2023-24\s*$", ln)
        if m:
            cur = {"name": m.group(1), "num": int(m.group(2)), "total": None, "electric": None}; blocks.append(cur); continue
        if cur:
            m = re.match(r"^\s*Total Buses\s+([\d,]+)", ln)
            if m and cur["total"] is None:
                cur["total"] = int(m.group(1).replace(",", ""))
            m = re.match(r"^Electric\s+([\d,]+)", ln.strip())
            if m and cur["electric"] is None:
                cur["electric"] = int(m.group(1).replace(",", ""))
    # state totals from the state page
    st_tot = st_el = None
    for i, ln in enumerate(txt):
        if "State School Bus Inventory Statistics" in ln:
            for l2 in txt[i:i + 8]:
                m = re.match(r"^\s*Total Buses\s+([\d,]+)", l2)
                if m: st_tot = int(m.group(1).replace(",", ""))
            for l2 in txt[i:i + 20]:
                m = re.match(r"^Electric\s+([\d,]+)", l2.strip())
                if m: st_el = int(m.group(1)); break
            break
    return pd.DataFrame(blocks), st_tot, st_el


def item7(buses_adopt):
    out = {}
    # ---- the five state folders
    out["state_records_reviewed"] = {
        "ma_massdot": {"record": "MassDOT Zero-Emission School Bus Transition Report (final draft 2024-01-12), raw/zesb_report.pdf. Registry of Motor Vehicles registrations as of 2023-04-05, use type school bus: 9,446 buses, 18 electric. Statewide count only; the report states the RMV data 'does not allow MassDOT to identify which school buses serve which districts'.",
                       "names_districts": "no for the registration count. Tables 20 and 21 of the report name districts but are (a) a copy of EPA's 2022 Clean School Bus rebate award list (the programme under study: number of electric buses awarded, dollars) and (b) MassCEC ACT School Bus fleet-deployment awards in dollars with no bus count. Neither counts delivered, registered or funded buses independently of the lottery.",
                       "comparison_supported": False, "table": None},
        "fl_fldoe": {"record": "FLDOE Florida School District Transportation Profiles 2023-24 (Vol. 31, March 2025): School Bus Inventory System data, June 2024; per district total buses and buses by fuel incl. Electric (inventory of all school buses of the district, all funding sources). Does not distinguish delivered from approved.",
                     "names_districts": "yes (67 county districts, with district number)", "comparison_supported": True},
        "ca_hvip": {"record": "CARB/CALSTART HVIP voucher dataset (Excel, vouchers since 2010, category PSB, purchaser entity, county, redemption status). Only the legend PDF and the site's HTML are on disk; the data file was not retrieved.",
                    "names_districts": "the dataset would; no data file on disk", "comparison_supported": False, "table": None},
        "ca_cec": {"record": "CEC School Bus Replacement Program (SB 110) dashboard, 'Data as of March 31, 2025', recipients Projected/Delivered. Only the two page HTML files are on disk (embedded Tableau view); no recipient data retrieved.",
                   "names_districts": "the dashboard would; no data on disk", "comparison_supported": False, "table": None},
        "ca_carb": {"record": "CARB FY2025-26 SB 1403 report (Appendix E), 2024 CHP inspection data: about 22,300 school buses, 'hybrid and battery electric about 7%'. Statewide totals only; no district table (searched the text for district names and tables).",
                    "names_districts": "no", "comparison_supported": False, "table": None}}
    for k in ("ma_massdot", "ca_hvip", "ca_cec", "ca_carb"):
        out["state_records_reviewed"][k]["no_table_reason"] = "record cannot support the district-level comparison (no district-level electric-bus counts on disk)"
    out["state_records_reviewed"]["new_york_reference"] = "existing check: scripts/revival/r64d_ny_check.py, results/revival/r64d_ny_check.json (not rerun)"

    # ---- Florida
    fl, st_tot, st_el = parse_fldoe()
    assert len(fl) == 67 and fl.total.notna().all() and fl.electric.notna().all()
    out_fl = {"record_description": out["state_records_reviewed"]["fl_fldoe"]["record"],
              "parsed_districts": int(len(fl)), "total_buses_sum": int(fl.total.sum()), "electric_sum": int(fl.electric.sum()),
              "state_page_total_buses_and_electric": [st_tot, st_el], "sums_equal_state_page": bool(int(fl.total.sum()) == st_tot and int(fl.electric.sum()) == st_el),
              "districts_with_electric": fl[fl.electric > 0][["num", "name", "electric", "total"]].to_dict("records"),
              "name_normalisation_rules": FL_RULES}
    dz = zipfile.ZipFile(CCD_ZIP)
    ccd = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str, usecols=["LEAID", "ST", "LEA_NAME", "LEA_TYPE_TEXT"], encoding="latin-1")
    ccd = ccd[ccd.ST == "FL"].copy(); ccd["nn"] = ccd.LEA_NAME.map(norm_fl)
    by_name = ccd.groupby("nn").LEAID.apply(sorted).to_dict()
    fl["nn"] = fl.name.map(norm_fl); fl["cands"] = fl.nn.map(lambda k: by_name.get(k, []))
    amb = fl[fl.cands.map(len) > 1]; unm = fl[fl.cands.map(len) == 0]
    ok = fl[fl.cands.map(len) == 1].copy(); ok["leaid"] = ok.cands.str[0]
    out_fl["name_matching"] = {"fldoe_names": 67, "matched_to_exactly_one_CCD_FL_LEA": int(len(ok)),
                               "ambiguous_NOT_ASSIGNED": amb[["name", "cands"]].to_dict("records"), "unmatched_NOT_ASSIGNED": unm[["name"]].to_dict("records"),
                               "names_where_matched_leaid_differs_from_12_plus_30_x_FLDOE_district_number_(diagnostic_only;_matching_is_by_name)": [r.name for r in ok.itertuples() if r.leaid != "12" + str(int(r.num) * 30).zfill(5)]}
    assert ok.leaid.is_unique
    el = ok.set_index("leaid").electric; in_record = set(ok.leaid); el_ids = set(el[el > 0].index)

    # applicants
    wl, _, bad = r54.parse_waitlist_2022(r54.EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and not bad
    wl["prior"] = wl.prioritized == "Yes"
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str}); assert len(cw) == 391
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy(); assert len(matched) == 385
    matched["prior"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool)
    excl = cw[(cw.match_quality != "exact_normalised") & (cw.state == "FL")]
    fl_wl = wl[wl.state == "FL"]; fl_sel = matched[matched.state == "FL"]
    arm = {}
    for i, p in zip(fl_wl.id, fl_wl.prior):
        arm[i] = ("not_selected", bool(p))
    for i, p in zip(fl_sel.key, fl_sel.prior):
        assert i not in arm
        arm[i] = ("selected", bool(p))
    out_fl["applicants_florida"] = {"waitlisted_not_selected": int(len(fl_wl)), "selected_matched_exact": int(len(fl_sel)), "selected_rows_not_assigned_to_an_id": int(len(excl)),
                                    "selected_rows_not_assigned_detail": excl[["row_id", "applicant_org", "district_name_pdf", "buses", "match_quality", "candidate_ids"]].to_dict("records"),
                                    "note": "Waitlisted districts later pulled from the waitlist stay 'not selected' (lottery-time status, as in r54b)."}
    ccd_t = ccd.set_index("LEAID")
    ids = set(arm)
    out_fl["applicants_by_ccd_agency_type"] = {"in_FLDOE_67_name_matched_districts": int(len(ids & in_record)),
                                               "not_among_the_67": [{"leaid": i, "ccd_name": ccd_t.LEA_NAME.get(i), "ccd_type": ccd_t.LEA_TYPE_TEXT.get(i), "arm": "%s%s" % (arm[i][0], ", prioritised" if arm[i][1] else ", not prioritised")} for i in sorted(ids - in_record)]}

    # adoption dataset
    bb = buses_adopt[buses_adopt.key.notna()]
    any_bus = set(bb.key); deliv = set(bb[bb.status.isin(["Delivered", "Operating"])].key); nonfed = set(bb[bb.cat == "strict_nonfederal"].key)
    out_fl["adoption_dataset"] = {"version": "WRI Electric School Bus Adoption Dataset v10 (June 2026)", "join": "federal district ID of the bus row",
                                  "any_bus_any_stage": "at least one bus row for the ID (status Awarded, Ordered, Delivered or Operating)",
                                  "delivered_or_operating": "at least one bus row with status Delivered or Operating (any date up to the dataset's latest quarter)",
                                  "strictly_non_federal": "at least one bus row of r54b category strict_nonfederal, any stage (as in r64d)"}
    def cnt(s):
        return {"any_bus_any_stage": len(s & any_bus), "delivered_or_operating": len(s & deliv), "strictly_non_federal_any_stage": len(s & nonfed)}
    order = [("selected", True), ("selected", False), ("not_selected", True), ("not_selected", False)]
    table = {}
    for a, p in order + [("selected", None), ("not_selected", None), (None, None)]:
        s = {i for i, (aa, pp) in arm.items() if (a is None or aa == a) and (p is None or pp == p)}
        key = f"{a or 'all_applicants'}|{'all' if p is None else ('prioritised' if p else 'not_prioritised')}"
        rec = s & in_record; shown = s & el_ids
        rev = s & deliv - shown
        table[key] = {"applicant_districts": len(s), "among_the_67_FLDOE_districts": len(rec),
                      "state_record_shows_at_least_one_electric_bus": {"districts": len(shown), "adoption_of_which": cnt(shown)},
                      "reverse_adoption_delivered_or_operating_but_state_record_shows_none": {
                          "districts": len(rev), "of_which_FLDOE_district_with_zero_electric": len(rev & in_record), "of_which_not_among_the_67_FLDOE_districts": len(rev - in_record)}}
    out_fl["table_by_arm"] = table
    s_all = set(arm)
    out_fl["context_not_applicants"] = {"FLDOE_districts_with_electric_not_2022_applicants": [{"name": r.name, "electric": int(r.electric)} for r in ok.itertuples() if r.electric > 0 and r.leaid not in s_all],
                                        "adoption_delivered_or_operating_among_all_67_FLDOE_districts_with_zero_electric_count": int(len((in_record - el_ids) & deliv)),
                                        "adoption_delivered_or_operating_among_the_5_FLDOE_electric_districts": int(len(el_ids & deliv))}
    assert sum(table[f"{a}|{'prioritised' if p else 'not_prioritised'}"]["applicant_districts"] for a, p in order) == len(s_all)
    out["florida"] = out_fl
    return out


# =================================================================================================== main
def main():
    # ---- adoption data (shared by items 6 and 7)
    _, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    buses = r54b.add_categories(buses)

    # ---- item 6
    raw_b, raw_d, src = read_fleet()
    b = prep_fleet(raw_b)
    desc, st = describe_fleet(b, raw_d, src)
    R["item6_fleet_file"] = desc
    main_, samp, matched = sample_with_awards()
    R["item6_sample"] = {"selected": 368, "non_selected": 917, "construction": "scripts/revival/r65_published_benefit.py build_sample() (copy of r54b main()); both counts asserted", "award_buses_selected_total": int(main_.award_buses.sum())}
    prim, cnt_p = vintage_block(b, main_, "my")
    alt, cnt_a = vintage_block(b, main_, "ys")
    prim["role"] = "PRIMARY: model year taken from the file's 'Model year' field"
    alt["role"] = "ALTERNATIVE, not in the plan text: WRI's 'Year for summary sheets', which equals Model year where that is populated and elsewhere is the state's equivalent year (chassis year, build date, VIN-decoded year, age-derived year; Table 3)"
    R["item6_vintage_primary_model_year_field"] = prim
    R["item6_vintage_alternative_year_for_summary_sheets"] = alt
    R["item6_benefit"] = {}
    for nm, blk, cnt in (("primary", prim, cnt_p), ("alternative", alt, cnt_a)):
        if blk["coverage_rule"]["rule_met"]:
            R["item6_benefit"][nm] = benefit_block(main_, cnt, matched)
        else:
            R["item6_benefit"][nm] = {"computed": False, "reason": "coverage rule not met (selected districts with a year: %d of 368, %.1f%%; rule: at least half); coverage only, the 2005/2010 bracket stays" % (blk["coverage_rule"]["selected_with_year"], 100 * blk["coverage_rule"]["selected_with_year"] / 368)}
    NOTES.append("Which year field counts as 'model year' decides whether the coverage rule is met; the plan text does not say. Primary = the field named 'Model year'; the alternative (WRI 'Year for summary sheets') is reported alongside and labelled as not in the plan.")
    NOTES.append("Diesel = Fuel type equal to 'diesel' ignoring case; hybrids and buses with blank fuel are not diesel. Seven states (IL, IN, OR, SC, WI, WY, OK; see states_without_fuel_type) have no fuel type, so their districts have no identifiable diesel buses and do not contribute to the shares, although they count as linked with a model year.")
    NOTES.append("The fleet records are dated 2019-2022 (state agency extracts, see Table 5 and the update-year counts), before or around the 2022 selection; buses with no year are left out of the shares.")
    # ---- item 7
    R["item7"] = item7(buses)
    R["not_computed_as_specified_or_caveats"] = NOTES + [
        "Item 7 Florida: the FLDOE record is a June 2024 inventory of buses held; the adoption dataset's 'delivered or operating' includes buses delivered after June 2024 up to its latest quarter; no date alignment was done (not in the specification).",
        "Item 7: Massachusetts, California (HVIP, CEC, CARB) give no table: see state_records_reviewed.",
        "Name matching for Florida is by exact equality of normalised names; unmatched or ambiguous names (none expected) are listed in name_matching."]
    json.dump(R, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT)


if __name__ == "__main__":
    main()
