"""R65: published health-and-climate benefit per additional electric school bus, by county class (MODELLED).

Executes "Step 6 (R65)" and "R65 amendment, 2026-12-05" of results/revival/R64_LOTTERY_PAPER_PLAN.md.
Published values: research_notes/School bus lottery inputs/benefit_values.md (sections 1a, 1d, 1e, 2, 5), Choma, Robinson and Nadeau,
PNAS 121(22) e2320338121 (2024). Nothing here is an estimate of health effects of this programme: it is one study's valuation applied to
lottery quantities.

Run:  python3 -I scripts/revival/r65_published_benefit.py
Output: results/revival/r65_published_benefit.json, results/revival/r65_parameters.csv

Sample, arms and bus counts: copied from scripts/revival/r54b_school_bus_itt.py main() (prioritised districts in the WRI district sheet:
368 selected, 917 non-selected; informative states 365 selected). R54b itself is not edited or run.
"""
import csv, importlib.util, json, statistics
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r54", ROOT / "scripts" / "revival" / "r54_school_bus_lottery.py")
r54 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r54)

OUT_JSON = ROOT / "results" / "revival" / "r65_published_benefit.json"
OUT_CSV = ROOT / "results" / "revival" / "r65_parameters.csv"
R54B_JSON = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
ZD = Path("/home/user/zdata/school_bus")
EPA = ZD / "epa" / "raw"
CROSSWALK = ZD / "epa" / "selectee_id_crosswalk.csv"
NCHS = ZD / "county_class" / "raw" / "NCHSURCodes2013.xlsx"
EDGE = ZD / "nces" / "raw" / "xedge" / "EDGE_GEOCODE_PUBLICLEA_2122" / "EDGE_GEOCODE_PUBLICLEA_2122.xlsx"

DELIV = "all_delivered_or_operating"   # headline outcome: buses delivered or operating, any funding source
ANY = "all_committed"                  # any stage: awarded, ordered, delivered or operating
CLASS_NAMES = {1: "Large central metro", 2: "Large fringe metro", 3: "Medium metro", 4: "Small metro", 5: "Micropolitan", 6: "Non-core"}
POOLS = {"Large metro (1+2)": [1, 2], "Medium and small metro (3+4)": [3, 4], "Micropolitan (5)": [5], "Non-core (6)": [6]}
CLASSES = list(CLASS_NAMES)
NOTES = []


def class_name(code):
    """Class label for an NCHS 2013 code; any code outside 1..6 raises."""
    if code not in CLASS_NAMES:
        raise ValueError(f"invalid NCHS urban-rural class code: {code!r}")
    return CLASS_NAMES[code]


def informative(sm_):
    ct = sm_.groupby("state").win.agg(["sum", "count"])
    keep = ct[(ct["sum"] > 0) & (ct["sum"] < ct["count"])].index
    return sm_[sm_.state.isin(keep)].copy().reset_index(drop=True), ct, keep


# =============================================================================================== sample (copy of R54b main())
def build_sample():
    wl, n_dollar, bad = r54.parse_waitlist_2022(EPA / "2022-csb-applicant-waitlist_1.pdf")
    wl["id"] = r54.id_series(wl.nces_raw, strict=True)[0]
    assert len(wl) == 1546 and int((wl.prioritized == "Yes").sum()) == 928 and wl.id.nunique() == 1546 and not bad
    w22 = wl[["state", "id", "prioritized", "n_total"]].copy(); w22["prior"] = (w22.prioritized == "Yes")
    dsheet, bsheet = r54.load_wri()
    buses, _ = r54.prep_buses(bsheet)
    dk, _ = r54.id_series(dsheet["1c. LEA ID"], strict=False)
    dsheet["key"] = dk
    dsheet = dsheet[dsheet["0a. Has Committed ESBs?"].notna()].copy()
    assert dsheet.key.dropna().is_unique
    sheet_ids = set(dsheet.key.dropna())
    dtab = r54.district_table(buses).fillna(0).astype(int)
    cov, _ = r54.load_covariates()
    cw = pd.read_csv(CROSSWALK, dtype={"nces_id": str, "candidate_ids": str})
    assert len(cw) == 391 and cw.row_id.is_unique
    cw["key"] = r54.id_series(cw.nces_id, strict=False)[0]
    matched = cw[cw.match_quality == "exact_normalised"].copy()
    assert len(matched) == 385 and matched.key.notna().all() and matched.key.is_unique
    matched["prior_cw"] = matched.prioritised_per_2022_list.map({True: True, "True": True}).fillna(False).astype(bool).values
    allids = sorted(set(w22.id) | set(matched.key) | set(r54.id_series(pd.Series(sorted(set(buses[buses.f_rebate2022 & buses.key.notna()].key))), strict=True)[0]))
    allf = pd.DataFrame({"id": allids}); allf["in_sheet"] = allf.id.isin(sheet_ids)
    allf = allf.join(cov, on="id")
    allf["wri_state"] = allf.id.map(dsheet[dsheet.key.notna()].set_index("key")["1g. State"])
    allf["pdf_state"] = allf.id.map(w22.set_index("id").state)
    allf["cw_state"] = allf.id.map(matched.set_index("key").state)
    allf["state"] = allf.wri_state.fillna(allf.pdf_state).fillna(allf.cw_state).fillna(allf.ccd_state)
    allf = allf.set_index("id")
    gm = {i: "loser" for i in w22.id}
    prio_of = dict(zip(w22.id, w22.prior))
    for i, p in dict(zip(matched.key, matched.prior_cw)).items():
        assert i not in gm
        gm[i] = "winner"; prio_of[i] = bool(p)
    df = pd.DataFrame({"id": list(gm), "group": list(gm.values())})
    df["prior"] = [prio_of[i] for i in df.id]
    df = df.join(allf[["state", "in_sheet"]], on="id")
    df["win"] = (df.group == "winner").astype(int)
    for c in [DELIV, ANY]:
        df[c] = df.id.map(dtab[c]).fillna(0).where(df.in_sheet)
    main_ = df[df.prior & df.in_sheet & df.state.notna()].copy().reset_index(drop=True)
    samp, ct, keep = informative(main_)
    return main_, samp, matched


# =============================================================================================== county and class
def attach_county_class(main_):
    edge = pd.read_excel(EDGE, dtype=str)
    cnty = edge.drop_duplicates("LEAID").set_index("LEAID")["CNTY"]
    assert edge.LEAID.is_unique
    main_["county_fips"] = main_.id.map(cnty)
    nchs = pd.read_excel(NCHS, sheet_name=0, dtype=str)
    nchs["fips5"] = nchs["FIPS code"].str.strip().str.zfill(5)
    assert nchs.fips5.is_unique
    code = nchs.set_index("fips5")["2013 code"].astype(int)
    main_["has_county"] = main_.county_fips.notna() & (main_.county_fips.str.fullmatch(r"\d{5}").fillna(False))
    main_["class_code"] = main_.county_fips.map(code)       # NaN when the county is not in the NCHS file
    main_["has_class"] = main_.class_code.notna()
    for c in main_.class_code.dropna().unique():
        class_name(int(c))                                  # every code found must be a valid class
    return main_


def cell_stats(g):
    ns, nn = int((g.win == 1).sum()), int((g.win == 0).sum())
    ms = float(g.loc[g.win == 1, DELIV].mean()) if ns else None
    mn = float(g.loc[g.win == 0, DELIV].mean()) if nn else None
    d = (ms - mn) if (ns and nn) else None
    a_s = float(g.loc[g.win == 1, ANY].mean()) if ns else None
    a_n = float(g.loc[g.win == 0, ANY].mean()) if nn else None
    return {"n_selected": ns, "n_non_selected": nn, "mean_selected": ms, "mean_non_selected": mn, "raw_difference": d,
            "additional_buses_raw": (d * ns) if d is not None else None,
            "non_selected_total_buses": float(g.loc[g.win == 0, DELIV].sum()),
            "any_stage_mean_selected": a_s, "any_stage_mean_non_selected": a_n, "any_stage_raw_difference": (a_s - a_n) if (ns and nn) else None}


# =============================================================================================== published values
# (section, value) copied from benefit_values.md; order of classes is CLASSES, last entry is the U.S. average
PER_BUS_2017 = [85800, 43200, 39600, 26400, 20400, 16800, 43800]                                   # 1a, Fig. 1A, 2022 USD per bus
PER_MILE_BASE = {"fleet2017": [0.55, 0.28, 0.25, 0.17, 0.13, 0.11, 0.28],                           # 1d, Fig. 3A
                 "MY2005": [1.32, 0.63, 0.45, 0.30, 0.22, 0.18, 0.60],
                 "MY2010": [0.18, 0.088, 0.067, 0.045, 0.035, 0.028, 0.084]}
PER_MILE_TOX = {"fleet2017": [1.73, 0.75, 0.60, 0.34, 0.23, 0.17, 0.75],                            # 1e, Fig. 4A
                "MY2005": [4.52, 1.90, 1.17, 0.66, 0.43, 0.34, 1.81],
                "MY2010": [0.44, 0.19, 0.13, 0.075, 0.052, 0.040, 0.18]}
PER_BUS_MY2005_LARGE_CENTRAL = 207200                                                                # 1b, p.3 text
CLIMATE_PER_BUS = 40400                                                                              # 1a, p.1
INCR_COST = 156000                                                                                   # 5, p.2 and p.4
PAPER_MILES_YEAR, PROGRAMME_MILES_YEAR = 14084, 10000                                                # 2 (authors' code); plan amendment item 6
CASES = ["MY2010", "MY2005", "fleet2017"]
CASE_LABEL = {"MY2010": "model year 2010 diesel bus replaced", "MY2005": "model year 2005 diesel bus replaced", "fleet2017": "average 2017 diesel fleet replaced"}


def ratios():
    """Eight per-bus / per-mile ratios: seven for the 2017 fleet (six classes plus U.S. average), one for MY 2005 large central."""
    r = [{"label": f"2017 fleet, {n}", "per_bus": b, "per_mile": m, "ratio": b / m}
         for n, b, m in zip(list(CLASS_NAMES.values()) + ["U.S. average"], PER_BUS_2017, PER_MILE_BASE["fleet2017"])]
    r.append({"label": "MY 2005, Large central metro", "per_bus": PER_BUS_MY2005_LARGE_CENTRAL, "per_mile": PER_MILE_BASE["MY2005"][0],
              "ratio": PER_BUS_MY2005_LARGE_CENTRAL / PER_MILE_BASE["MY2005"][0]})
    return r


def health_tables(miles):
    """Health benefit per bus by class (index 0..5), per case and variant. 2017 fleet base = published per-bus value; the others =
    published per-mile value x miles (derived)."""
    base = {"fleet2017": PER_BUS_2017[:6]}
    for k in ("MY2010", "MY2005"):
        base[k] = [m * miles for m in PER_MILE_BASE[k][:6]]
    tox = {k: [m * miles for m in PER_MILE_TOX[k][:6]] for k in CASES}
    return base, tox


# =============================================================================================== parameters file
def write_parameters(rat, miles):
    rows = []
    P = "published"; D = "derived from published values"
    def add(case, my, cls, val, unit, page, quote, status):
        rows.append({"case": case, "model_year": my, "county_class": cls, "value": val, "unit": unit, "page_or_figure": page, "quote_or_figure_label": quote, "status": status})
    names = list(CLASS_NAMES.values()) + ["U.S. average"]
    q1 = ('Text p.3: "health benefits of replacing the average bus in each area\'s fleet in 2017 vary from $85,800 in large central '
          'metropolitan counties to $16,800 in noncore ("rural") counties"; Fig. 1A label, axis "2022 USD per bus"')
    for n, v in zip(names, PER_BUS_2017):
        qq = q1 if n in ("Large central metro", "Non-core") else f'Fig. 1A bar label ${v:,} ({n}); axis "2022 USD per bus"'
        if n == "U.S. average":
            qq = 'Abstract p.1: "health benefits amount to $43,800/bus"'
        add("health, base", "2017 fleet average", n, v, "2022 USD per bus", "Fig. 1A, p.3" + ("; abstract p.1" if n == "U.S. average" else ""), qq, P)
    add("climate", "all", "all classes", CLIMATE_PER_BUS, "2022 USD per bus", "Abstract p.1; Fig. 1",
        'Abstract p.1: "Climate benefits amount to $40,400/bus" (single national value, not by class)', P)
    add("health, base, MY2005 large central metro", "2005", "Large central metro", PER_BUS_MY2005_LARGE_CENTRAL, "2022 USD per bus", "p.3 text; abstract p.1",
        'p.3: "An electric bus that entirely replaced MY 2005 diesel miles driven in central large metropolitan areas would achieve $207,200 in health benefits (SI Appendix, Fig. S10)."', P)
    for k, lab in (("fleet2017", "2017 fleet average"), ("MY2005", "2005"), ("MY2010", "2010")):
        for n, v in zip(names, PER_MILE_BASE[k]):
            if k != "fleet2017" and n == "U.S. average":
                continue
            add("health, base", lab, n, v, "2022 USD per mile", "Fig. 3A, p.5", f'Fig. 3A bar label {v} ({n}, replaced bus: {lab}); axis "2022 USD per mile"', P)
    for k, lab in (("fleet2017", "2017 fleet average"), ("MY2005", "2005"), ("MY2010", "2010")):
        for n, v in zip(names[:6], PER_MILE_TOX[k][:6]):
            add("health, higher-toxicity sensitivity (carbonaceous particles 5 times more toxic by mass)", lab, n, v, "2022 USD per mile", "Fig. 4A, p.6",
                f'Fig. 4A bar label {v} ({n}, replaced bus: {lab}); axis "2022 USD per mile"', P)
    add("cost", "all", "all classes", INCR_COST, "2022 USD per bus (present value, lifetime)", "p.2 and p.4",
        'p.4: "An electric school bus costs $156,000 more, on average, than a new diesel school bus in terms of lifetime costs, after accounting for fuel and maintenance savings of electric buses"', P)
    add("miles", "all", "all classes", PAPER_MILES_YEAR, "miles per bus per year", "Authors' replication code Results_With_Emissions.R lines 86-91 (p.2 gives 190,134 miles over 13.5 y)",
        'code: `Year.VMT <- 14084`; p.2: "school buses are driven a total of 190,134 miles over the next 13.5 y"', P)
    add("miles", "programme", "all classes", PROGRAMME_MILES_YEAR, "miles per bus per year", "plan amendment item 6",
        "the programme's own figure as stated in the plan amendment (not a published value of the paper)", D)
    add("mileage sensitivity factor", "all", "all classes", PROGRAMME_MILES_YEAR / PAPER_MILES_YEAR, "ratio", "plan amendment item 6", "10,000 / 14,084", D)
    add("dollar year", "all", "all classes", 2022, "year", "p.9", 'p.9: "We report all monetized values in 2022 USD and income levels."', P)
    add("discount rate, health", "all", "all classes", 0.03, "per year", "p.9", 'p.9: "we discount all health economic benefits applying the commonly used discount rate of 3% per year (111)"', P)
    add("discount rate, climate", "all", "all classes", 0.02, "per year", "p.10", 'p.10: "Consistent with EPA\'s recommendations, we discount the value of future emissions by 2% per year (97)."', P)
    for r in rat:
        add("per-bus / per-mile ratio", r["label"], "see label", round(r["ratio"], 4), "miles per bus", "derived from the rows above",
            f"{r['per_bus']:,} per bus / {r['per_mile']} per mile", D)
    add("per-bus / per-mile ratio, median of the eight", "all", "all", statistics.median(r["ratio"] for r in rat), "miles per bus", "derived from the eight ratios", "median", D)
    base, tox = health_tables(miles)
    for k in ("MY2010", "MY2005"):
        for n, v in zip(names[:6], base[k]):
            add("health, base", k.replace("MY", ""), n, round(v, 2), "2022 USD per bus", "derived: Fig. 3A per-mile value x " + f"{miles:,}", f"Fig. 3A per-mile value x {miles:,} miles", D)
    for k in CASES:
        for n, v in zip(names[:6], tox[k]):
            add("health, higher-toxicity sensitivity", {"fleet2017": "2017 fleet average"}.get(k, k.replace("MY", "")), n, round(v, 2), "2022 USD per bus",
                "derived: Fig. 4A per-mile value x " + f"{miles:,}", f"Fig. 4A per-mile value x {miles:,} miles", D)
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    return len(rows)


# =============================================================================================== main
def main():
    R = {"label": "MODELLED: published valuation (Choma, Robinson and Nadeau, PNAS 2024) applied to R54b lottery quantities; not an estimate of health effects of this programme",
         "plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md, Step 6 (R65) and R65 amendment 2026-12-05", "run_date": "2026-12-05", "notes": NOTES}
    r54b = json.load(open(R54B_JSON))
    cost = r54b["cost_arithmetic"]["winners_in_estimation_sample"]

    # ---------- sample and checks against R54b
    main_, samp, matched = build_sample()
    assert int((main_.win == 1).sum()) == 368 and int((main_.win == 0).sum()) == 917
    assert int(samp.win.sum()) == 365 and int((1 - samp.win).sum()) == 917
    m, _, _ = r54.fe_ols(samp[DELIV].values.astype(float), samp[["win"]], samp.state.values)
    assert abs(round(m.params[1], 4) - 4.8157) < 1e-9 and abs(round(m.bse[1], 4) - 0.5177) < 1e-9
    d_any_json = r54b["outcomes"]["differences_state_FE_informative_states"]["all_committed|mean_buses"]["winner_minus_loser"]
    m2, _, _ = r54.fe_ols(samp[ANY].values.astype(float), samp[["win"]], samp.state.values)
    assert abs(round(m2.params[1], 4) - d_any_json) < 1e-9
    wsamp = matched[matched.prior_cw & matched.key.isin(samp[samp.win == 1].id)]
    assert len(wsamp) == 365 and int(wsamp.amount_usd.sum()) == 812720000
    D_SA, D_ANY = 4.8157, d_any_json
    TOTAL_ADD = D_SA * 365
    FED = {"main_462369": cost["dollars_per_additional_bus"], "low_381901": cost["at_difference_plus_1.96se"], "high_585800": cost["at_difference_minus_1.96se"],
           "any_stage": round(812720000 / (365 * D_ANY), 0)}
    assert FED["main_462369"] == 462369.0 and FED["low_381901"] == 381901.0 and FED["high_585800"] == 585800.0
    R["lottery_inputs"] = {"selected_prioritised": 368, "non_selected_prioritised": 917, "selected_in_states_with_both_arms": 365,
                           "state_adjusted_difference_buses_delivered_or_operating": D_SA, "se": 0.5177, "state_adjusted_difference_any_stage": D_ANY,
                           "total_award_usd_365": 812720000, "total_additional_buses_state_adjusted_4.8157x365": TOTAL_ADD,
                           "federal_usd_per_additional_bus": FED,
                           "source": "scripts/revival/r54b_school_bus_itt.py sample logic (copied); results/revival/r54b_school_bus_itt.json cost_arithmetic; recomputed and asserted equal"}

    # ---------- county and class join
    main_ = attach_county_class(main_)
    join = {}
    for lab, g in (("selected", main_[main_.win == 1]), ("non_selected", main_[main_.win == 0])):
        join[lab] = {"districts": int(len(g)), "with_county_fips_in_federal_directory": int(g.has_county.sum()), "with_nchs_class": int(g.has_class.sum()),
                     "left_out_no_county": int((~g.has_county).sum()), "left_out_county_not_in_nchs_file": int((g.has_county & ~g.has_class).sum())}
    R["county_join"] = {"county_source": "NCES EDGE public LEA geocodes 2021-22, field CNTY (5-digit county FIPS), joined on LEAID", "class_source": "NCHSURCodes2013.xlsx column '2013 code'",
                        "by_arm": join, "left_out_ids": sorted(main_.loc[~main_.has_class, "id"].tolist()),
                        "left_out_detail": main_.loc[~main_.has_class, ["id", "state", "win", "county_fips"]].to_dict("records")}
    s = main_[main_.has_class].copy(); s["class_code"] = s.class_code.astype(int)

    # ---------- class table
    cls = {}
    for c in CLASSES:
        cls[c] = cell_stats(s[s.class_code == c]); cls[c]["name"] = class_name(c)
    n_sel_tot = sum(v["n_selected"] for v in cls.values()); n_non_tot = sum(v["n_non_selected"] for v in cls.values())
    assert n_sel_tot == int((s.win == 1).sum()) and n_non_tot == int((s.win == 0).sum()) and n_sel_tot + n_non_tot == len(s)
    assert n_sel_tot + n_non_tot + int((~main_.has_class).sum()) == 368 + 917        # counted plus left out = the sample
    raw_sum = sum(v["additional_buses_raw"] for v in cls.values() if v["additional_buses_raw"] is not None)
    k_resc = TOTAL_ADD / raw_sum
    non_tot_buses = sum(v["non_selected_total_buses"] for v in cls.values())
    for c, v in cls.items():
        v["additional_buses_rescaled"] = v["additional_buses_raw"] * k_resc if v["additional_buses_raw"] is not None else None
        v["share_of_additional_buses"] = v["additional_buses_raw"] / raw_sum if v["additional_buses_raw"] is not None else None
        v["share_of_non_selected_buses"] = v["non_selected_total_buses"] / non_tot_buses
    assert abs(sum(v["share_of_additional_buses"] for v in cls.values()) - 1) < 1e-12
    assert abs(sum(v["share_of_non_selected_buses"] for v in cls.values()) - 1) < 1e-12
    assert abs(sum(v["additional_buses_rescaled"] for v in cls.values()) - TOTAL_ADD) < 1e-9
    pools = {}
    for pn, codes in POOLS.items():
        g = s[s.class_code.isin(codes)]
        pools[pn] = cell_stats(g); pools[pn]["classes"] = codes
        pools[pn]["share_of_non_selected_buses"] = pools[pn]["non_selected_total_buses"] / non_tot_buses
        pools[pn]["additional_buses_rescaled_sum_of_classes"] = sum(cls[c]["additional_buses_rescaled"] for c in codes)
        pools[pn]["share_of_additional_buses_sum_of_classes"] = sum(cls[c]["share_of_additional_buses"] for c in codes)
    assert abs(sum(v["share_of_additional_buses_sum_of_classes"] for v in pools.values()) - 1) < 1e-12
    R["class_table"] = {"sample": "districts with a county class (selected and non-selected prioritised districts in the WRI district sheet); raw means, not state-adjusted",
                        "outcome": "buses delivered or operating, any funding source (R54b headline)", "classes": {class_name(c): v for c, v in cls.items()},
                        "pooled_groups": pools,
                        "totals": {"n_selected": n_sel_tot, "n_non_selected": n_non_tot, "sum_additional_buses_raw": raw_sum, "target_total_state_adjusted": TOTAL_ADD,
                                   "rescale_factor": k_resc, "raw_overall_difference_in_joined_sample": float(s.loc[s.win == 1, DELIV].mean() - s.loc[s.win == 0, DELIV].mean()),
                                   "non_selected_total_buses": non_tot_buses}}
    if any(v["additional_buses_raw"] is not None and v["additional_buses_raw"] < 0 for v in cls.values()):
        NOTES.append("A class has a negative raw additional-bus figure; it enters the bus-weighted averages with its negative weight.")

    # ---------- parameters, ratios
    rat = ratios()
    med = statistics.median(r["ratio"] for r in rat)
    miles = int(round(med))
    assert miles == 156214, miles
    R["ratios_per_bus_over_per_mile"] = {"ratios": rat, "median_unrounded": med, "median_used_rounded_to_integer": miles, "expected": 156214, "min": min(r["ratio"] for r in rat), "max": max(r["ratio"] for r in rat), "n": len(rat)}
    R["parameters_csv_rows"] = write_parameters(rat, miles)

    # ---------- benefits
    base_h, tox_h = health_tables(miles)
    SCALE = PROGRAMME_MILES_YEAR / PAPER_MILES_YEAR
    adds = {c: cls[c]["additional_buses_raw"] for c in CLASSES}
    def group_values(hlist, climate, scale=1.0):
        """component dict per group: six classes, four pools (bus-weighted by constituent classes), overall (weighted by additional buses)."""
        out = {}
        hv = {c: hlist[i] * scale for i, c in enumerate(CLASSES)}; cv = {c: climate * scale for c in CLASSES}
        def wavg(codes, vals):
            den = sum(adds[c] for c in codes)
            return sum(adds[c] * vals[c] for c in codes) / den
        for c in CLASSES:
            out[class_name(c)] = {"health": hv[c], "climate": cv[c], "total": hv[c] + cv[c]}
        for pn, codes in POOLS.items():
            out[pn] = {"health": wavg(codes, hv), "climate": wavg(codes, cv), "total": wavg(codes, {c: hv[c] + cv[c] for c in CLASSES})}
        out["Overall (weighted by additional buses)"] = {"health": wavg(CLASSES, hv), "climate": wavg(CLASSES, cv), "total": wavg(CLASSES, {c: hv[c] + cv[c] for c in CLASSES})}
        return out
    def compare(v):
        return {"benefit_usd_per_additional_bus": v,
                "per_federal_dollar": {"at_462369": v / FED["main_462369"], "interval_low_at_585800": v / FED["high_585800"], "interval_high_at_381901": v / FED["low_381901"],
                                       "any_stage_at_526000": v / FED["any_stage"]},
                "against_published_incremental_cost_156000": {"benefit_minus_cost": v - INCR_COST, "benefit_over_cost": v / INCR_COST}}
    variants = {"base": {k: group_values(base_h[k], CLIMATE_PER_BUS) for k in CASES},
                "higher_toxicity_sensitivity": {k: group_values(tox_h[k], CLIMATE_PER_BUS) for k in CASES},
                "mileage_10000_over_14084_sensitivity": {k: group_values(base_h[k], CLIMATE_PER_BUS, SCALE) for k in CASES}}
    ben = {}
    for vn, cases in variants.items():
        ben[vn] = {}
        for k, grp in cases.items():
            ben[vn][k] = {"case": CASE_LABEL[k], "groups": {g: {comp: compare(val) for comp, val in comps.items()} for g, comps in grp.items()}}
    R["benefits"] = {"label": "MODELLED. 2022 USD per additional bus. Health = ambient PM2.5 only; climate = 40,400 in every class; federal dollars per additional bus are the same for every class (class-specific cost not computed).",
                     "federal_dollars_per_additional_bus": FED, "incremental_cost_published": INCR_COST,
                     "weights": "additional buses by class (raw); rescaling to 4.8157 x 365 multiplies every class by one factor, so the weighted values are identical",
                     "mileage_sensitivity_scale": SCALE, "mileage_sensitivity_applies_to": "base case, health and climate both scaled (both lifetime per-bus values rest on 14,084 miles a year)",
                     "results": ben}

    # ---------- verification
    # (1) independent hand recomputation of one class (Large central metro, MY2010) and the overall (MY2010, total)
    h_lc = 0.18 * 156214; tot_lc = h_lc + 40400
    num = 0.0; den = 0.0; terms = []
    for c in CLASSES:
        h = PER_MILE_BASE["MY2010"][CLASSES.index(c)] * 156214
        a = cls[c]["additional_buses_raw"]
        num += a * (h + 40400); den += a
        terms.append({"class": class_name(c), "additional_buses_raw": a, "health_per_bus": h, "total_per_bus": h + 40400, "product": a * (h + 40400)})
    hand_overall = num / den
    assert abs(hand_overall - ben["base"]["MY2010"]["groups"]["Overall (weighted by additional buses)"]["total"]["benefit_usd_per_additional_bus"]) < 1e-6
    assert abs(tot_lc - ben["base"]["MY2010"]["groups"]["Large central metro"]["total"]["benefit_usd_per_additional_bus"]) < 1e-6
    lc = cls[1]
    R["hand_check"] = {"class": "Large central metro, model year 2010, health + climate",
                       "class_value": {"health": f"0.18 x 156,214 = {h_lc:,.2f}", "total": f"{h_lc:,.2f} + 40,400 = {tot_lc:,.2f}",
                                       "per_federal_dollar_at_462369": tot_lc / 462369, "minus_156000": tot_lc - 156000},
                       "overall_value": {"definition": "sum over classes of (additional buses x total benefit per bus) / sum of additional buses", "terms": terms,
                                         "numerator": num, "denominator": den, "result": hand_overall},
                       "large_central_additional_buses": f"({lc['mean_selected']:.6f} - {lc['mean_non_selected']:.6f}) x {lc['n_selected']} = {lc['additional_buses_raw']:.4f}"}
    # (2) wrong class code must raise
    raised = False
    try:
        class_name(7)
    except ValueError:
        raised = True
    raised_nan = False
    try:
        class_name(float("nan"))
    except ValueError:
        raised_nan = True
    assert raised and raised_nan
    R["verification"] = {"class_counts_sum_to_sample": {"selected": [n_sel_tot, 368 - int((main_[main_.win == 1].has_class == False).sum())],
                                                        "non_selected": [n_non_tot, 917 - int((main_[main_.win == 0].has_class == False).sum())],
                                                        "with_left_out_equal_1285": n_sel_tot + n_non_tot + int((~main_.has_class).sum())},
                         "share_of_additional_buses_sums_to": sum(v["share_of_additional_buses"] for v in cls.values()),
                         "share_of_non_selected_buses_sums_to": sum(v["share_of_non_selected_buses"] for v in cls.values()),
                         "rescaled_additional_buses_sum": sum(v["additional_buses_rescaled"] for v in cls.values()),
                         "wrong_class_code_7_raises": raised, "nan_class_code_raises": raised_nan,
                         "hand_overall_equals_script_overall": True, "r54b_inputs_recomputed_and_equal": True}
    # ---------- any-stage levels by class
    R["any_stage_by_class_levels_only"] = {class_name(c): {"mean_selected": cls[c]["any_stage_mean_selected"], "mean_non_selected": cls[c]["any_stage_mean_non_selected"],
                                                           "raw_difference": cls[c]["any_stage_raw_difference"]} for c in CLASSES}
    g = s
    R["any_stage_by_class_levels_only"]["All joined districts"] = {"mean_selected": float(g.loc[g.win == 1, ANY].mean()), "mean_non_selected": float(g.loc[g.win == 0, ANY].mean()),
                                                                   "raw_difference": float(g.loc[g.win == 1, ANY].mean() - g.loc[g.win == 0, ANY].mean())}
    NOTES.extend([
        "Sample for the class table is the 368 selected and 917 non-selected prioritised districts (raw means, not state-adjusted); three districts (ids in county_join.left_out_ids) (AK non-selected, AS selected, PR selected) have a county in the federal directory that is not in the NCHS 2013 file and are left out. The 4.8157 x 365 total uses the 365 selected districts in states with both arms; the 3 selected districts in states with no within-state contrast (AS, DC, PR) are not in that 365, but DC is in the class cells (AS and PR are left out).",
        "Federal dollars per additional bus is the same number for every class; class-specific federal dollars are not computed.",
        "2017-fleet per-bus health values are published (Fig. 1A); model-year 2005 and 2010 per-bus values are per-mile values x 156,214 (derived), including MY 2005 large central metro (derived 206,202 against the published 207,200). The higher-toxicity 2017-fleet per-bus values are likewise derived.",
        "Benefit per additional bus does not use time value beyond the paper's own discounting; the paper's 3% discounting of future miles sits in the per-bus lifetime values and is not changed.",
        "The per-bus values describe a bus replacing the diesel bus of the stated vintage over 13.5 years; the programme's replaced buses are not observed here, which is why a bracket of model years 2005 and 2010 and the 2017 fleet are shown."])
    json.dump(R, open(OUT_JSON, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT_JSON, OUT_CSV)


if __name__ == "__main__":
    main()
