"""R64c: diesel displaced, CO2 and federal cost per tonne of CO2 avoided.  ALL OUTPUTS ARE MODELLED, NOT MEASURED.
Executes step 4 / "Cases" of results/revival/R64_LOTTERY_PAPER_PLAN.md as written ("Step 4 parameters, with the case rule fixed here").

Run:  python3 -I scripts/revival/r64c_carbon_cost.py
Outputs: results/revival/r64c_carbon_cost.json, results/revival/r64c_parameters.csv

Inputs: parameters quoted in research_notes/School bus lottery inputs/notes.md Part C (every row of the CSV carries its source and a verbatim
quote, checked here to occur in the notes file); dollars per additional bus and the winner-minus-loser difference from
results/revival/r54b_school_bus_itt.json. No discounting. Tailpipe CO2 (diesel) and grid CO2 (electricity) only. Model: one additional
electric bus in service replaces one diesel bus that would otherwise have run the same annual miles; the 181 t life-cycle figure is quoted only.
"""
import csv, json, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTES_MD = ROOT / "research_notes" / "School bus lottery inputs" / "notes.md"
R54B = ROOT / "results" / "revival" / "r54b_school_bus_itt.json"
OUT_JSON = ROOT / "results" / "revival" / "r64c_carbon_cost.json"
OUT_CSV = ROOT / "results" / "revival" / "r64c_parameters.csv"

LB_TO_KG = 0.45359237      # exact (international avoirdupois pound); a unit constant, not a sourced parameter
KWH_PER_MWH = 1000.0
KG_PER_TONNE = 1000.0

# --------------------------------------------------------------------------- parameter rows (one per sourced value)
# (parameter, value, unit, source_title, publisher, year, page_or_table, url, class, quote, used, role)
EPA4 = "EPA Clean School Bus Program Fourth Report to Congress, Fiscal Year 2024 (EPA-420-R-25-004)"
EPA4U = "https://www.epa.gov/system/files/documents/2026-04/420r25004.pdf"
CHOMA = "Adopting electric school buses in the United States: Health and climate benefits (Choma, Robinson, Nadeau), PNAS 121(22) e2320338121"
CHOMAU = "https://stnonline.com/wp-content/uploads/2024/06/choma-et-al-2024-adopting-electric-school-buses-in-the-united-states-health-and-climate-benefits.pdf"
WRI = "Recommended Total Cost of Ownership Parameters for Electric School Buses: Summary of Methods and Data, Technical Note v2"
WRIU = "https://files.wri.org/d8/s3fs-public/2025-01/recommended-total-cost-ownership-esb-summary-methods-data-v2.pdf"
FHWA = "Highway Statistics, Table VM-1"
FHWAU = "https://www.fhwa.dot.gov/policyinformation/statistics/2024/pdf/vm1.pdf"
VEIC = "Electric School Bus Pilot Project Evaluation (VEIC for MA DOER)"
VEICU = "https://www.mass.gov/doc/mass-doer-electric-school-bus-pilot-project-evaluation/download"
EGRID = "eGRID2023 summary tables, revision 2 (total output emission rates, Table 1)"
EGRIDU = "https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf"
Y, N = "yes", "no"
ROWS = [
    # annual miles per bus
    ("annual_miles_per_bus", 10000, "miles/year", EPA4, "US EPA", 2025, "Appendix Methodology, PDF p.43", EPA4U, "P",
     "School buses are driven an average of 10,000 miles per year.", Y, "central miles; middle of the three sourced values"),
    ("annual_miles_per_bus", 7069, "miles/year", "Massachusetts Zero-Emission School Bus Transition Report (final draft 2024-01-12)", "MassDOT", 2024, "PDF pp.34, 41",
     "https://www.mass.gov/doc/zero-emission-school-bus-report/download", "P",
     "The annual average school bus mileage (7,069) from the RMV mileage data was utilized for these cost estimates.", Y, "low-savings miles (lowest)"),
    ("annual_miles_per_bus", 14084, "miles/year", "Vehicle-Cycle Inventory for Type C School Buses and Intracity Transit Buses (ANL/ESIA-25/17)", "Argonne National Laboratory", 2025, "PDF p.26",
     "https://www.osti.gov/servlets/purl/3012136", "P", "Based on the annual mileage of 14,084 miles (Alternative Fuels Data Center, 2024)", Y, "high-savings miles (highest)"),
    ("annual_miles_per_bus", 14084, "miles/year", CHOMA, "PNAS (peer reviewed)", 2024, "PDF p.2", CHOMAU, "J",
     "we report per-vehicle results, which assume school buses are driven a total of 190,134 miles over the next 13.5 y", Y,
     "same 14,084 as Argonne (190,134 miles / 13.5 years = 14,084.0)"),
    ("annual_miles_per_bus", 14000, "miles/year", WRI, "World Resources Institute", 2025, "Table 4, p.5", WRIU, "S",
     "Where estimates for a specific community are not available, analysts should use 14,000 miles per year.", N, "not in the plan's list of sourced values"),
    ("annual_miles_per_bus", 16494, "miles/year", FHWA, "FHWA", 2024, "VM-1, row 'Average miles traveled per vehicle', column BUSES (2024; 2023 18,295; 2022 19,300)", FHWAU, "P",
     "Average miles traveled per vehicle", N, "all buses, not school-only; not in the plan's list"),
    # diesel fuel economy
    ("diesel_fuel_economy", 6.32, "miles/gallon", WRI, "World Resources Institute", 2025, "Table 9, p.9 (Type D diesel)", WRIU, "S",
     "Type D electric 25.32, diesel 6.32", Y, "lowest fuel economy (high-savings case); in median"),
    ("diesel_fuel_economy", 6.59, "miles/gallon", WRI, "World Resources Institute", 2025, "Table 9, p.9 (Type C diesel)", WRIU, "S",
     "Type C electric 22.10, diesel 6.59", Y, "in median"),
    ("diesel_fuel_economy", 7.36, "miles/gallon", CHOMA, "PNAS (peer reviewed)", 2024, "PDF p.10", CHOMAU, "J",
     "we assume a fleet-average fuel economy of 7.36 miles per gallon", Y, "in median"),
    ("diesel_fuel_economy", 7.4, "miles/gallon", FHWA, "FHWA", 2024, "VM-1, row 'Average miles traveled per gallon of fuel consumed', column BUSES (7.4 for 2022 and 2023; 7.5 for 2024); all buses", FHWAU, "P",
     'Average miles traveled per gallon of fuel consumed", BUSES: 7.4 (2022), 7.4 (2023), 7.5 (2024)', Y, "highest fuel economy (low-savings case); in median"),
    ("diesel_fuel_economy", 10.50, "miles/gallon", WRI, "World Resources Institute", 2025, "Table 9, p.9 (Type A diesel)", WRIU, "S",
     "Type A electric 39.46, diesel 10.50", N, "Type A; not in the plan's list"),
    # CO2 per gallon diesel
    ("diesel_co2_per_gallon", 10.21, "kg CO2/gallon", "Emission Factors for Greenhouse Gas Inventories, 2025 Hub", "US EPA", 2025, "Table 1, p.1; Table 2 Mobile Combustion CO2, p.2",
     "https://www.epa.gov/system/files/documents/2025-01/ghg-emission-factors-hub-2025.pdf", "P", "10.21 [kg CO2/gallon]", Y, "all cases"),
    ("diesel_co2_per_gallon", 10.19, "kg CO2/gallon", "Carbon Dioxide Emissions Coefficients", "US EIA", None, "coefficient table", "https://www.eia.gov/environment/emissions/co2_vol_mass.php", "P",
     "Diesel and Home Heating Fuel (Distillate Fuel Oil) 22.45 [lb] gallon 10.19 [kg] gallon", N, "alternative agency factor; not used"),
    ("diesel_co2_per_gallon", 10.18, "kg CO2/gallon", "Greenhouse Gases Equivalencies Calculator - Calculations and References", "US EPA", 2026, "page last updated Aug 4, 2026",
     "https://www.epa.gov/energy/greenhouse-gases-equivalencies-calculator-calculations-and-references", "P",
     "common conversion factor of 10,180 grams of CO2 emissions per gallon of diesel consumed", N, "alternative agency factor (10,180 g); not used"),
    # electric bus energy use
    ("electric_bus_energy_use", 1.54, "kWh/mile", CHOMA, "PNAS (peer reviewed)", 2024, "PDF p.10 (assumption from earlier sources, not a new measurement)", CHOMAU, "J",
     "We assume electric school buses consume 1.54 kWh per mile driven", Y, "lowest sourced value in the strict set (high-savings case); in median"),
    ("electric_bus_energy_use", 2.2, "kWh/mile", "Electric school bus pilot project report (MPCA)", "Minnesota Pollution Control Agency", 2024, "PDF pp.2, 5", "https://www.pca.state.mn.us/sites/default/files/p-gen4-23.pdf", "P",
     "Average efficiency of the electric vehicle drivetrain was 2.2 kWh per mile.", Y, "in median (metered, in service)"),
    ("electric_bus_energy_use", 2.38, "kWh/mile", VEIC, "VEIC for Massachusetts DOER", 2018, "PDF p.32 (metered at charger)", VEICU, "P",
     "2.38 kWh/mile, after accounting for 'vampire loads' that occur during charging", Y, "highest energy use (low-savings case); in median"),
    ("electric_bus_energy_use", "1.3 to 1.4", "kWh/mile", VEIC, "VEIC for Massachusetts DOER", 2018, "PDF p.33 (state-of-charge method, on-board)", VEICU, "P",
     "The electric school buses consistently operated with an efficiency of 1.3 to 1.4 kWh per mile.", N,
     "a range, not a single sourced value; the plan's list names 1.35 (see FLAG row)"),
    ("electric_bus_energy_use", 1.52, "kWh/mile", "Vehicle-to-Grid Electric School Bus Commercialization Project, DOE final report DE-EE0007995", "Blue Bird Corporation", None, "PDF pp.4, 6 (dynamometer, early prototype)",
     "https://www.osti.gov/servlets/purl/1959341", "P", "An electric school bus baseline energy efficiency of 1.52 kWh/mile was established through dynamometer testing of an early prototype bus", N,
     "dynamometer, not in service; not in the plan's list"),
    ("electric_bus_energy_use", 1.35, "kWh/mile", "(none: the figure 1.35 does not appear in the notes)", "", None, "", "", "",
     "", N, "FLAG: named in the plan's list ('1.35 (on-board)') but not in the notes with a source and quote; the notes give the range 1.3 to 1.4. NOT USED in the primary cases; a clearly labelled variant using 1.35 is computed separately."),
    # grid
    ("grid_co2_us_average", 767.2, "lb CO2/MWh", EGRID, "US EPA", 2025, "Table 1, PDF p.2 (data year 2023; latest edition; no 2024 or 2025 edition exists)", EGRIDU, "P",
     "U.S. 767.2/770.9/0.5", Y, "all three cases; row as rendered in the notes (CO2 / CO2e / annual NOx; first number used)"),
    ("grid_co2_subregion_lowest", 242.1, "lb CO2/MWh", EGRID, "US EPA", 2025, "Table 1, PDF p.2 (NYUP)", EGRIDU, "P",
     "NYUP 242.1/242.8/0.1", Y, "grid sensitivity on the central case (lowest subregion)"),
    ("grid_co2_subregion_highest", 1543.1, "lb CO2/MWh", EGRID, "US EPA", 2025, "Table 1, PDF p.2 (PRMS)", EGRIDU, "P",
     "PRMS 1,543.1/1,548.5/3.9", Y, "grid sensitivity on the central case (highest subregion)"),
    # service length
    ("service_length_programme_requirement", 5, "years", "2022 Clean School Bus Rebates Program Guide (EPA-420-B-22-025)", "US EPA", 2022, "PDF p.7, new bus requirement 6",
     "(not stated in the notes; local copy epa/raw/fy22_program_guide_P1014WNH.pdf)", "P",
     "Serve the school district listed on the application for at least five years from the date of delivery", Y, "short service length"),
    ("service_length_agency_assumed", 15, "years", EPA4, "US EPA", 2025, "Methodology appendix, PDF pp.43-45 (exact page of this sentence not stated in the notes)", EPA4U, "P",
     "Every school bus has a useful operating life of 15 years", Y, "long service length"),
    # life-cycle (quoted, not used)
    ("lifecycle_ghg_reduction_per_bus", 181, "t CO2e per bus", CHOMA, "PNAS (peer reviewed)", 2024, "PDF p.10 (counts diesel tailpipe; electric: generation plus battery production)", CHOMAU, "J",
     "a reduction in GHG emissions of 181 t of CO2-eq. per bus", N, "QUOTED beside the result, not used in it"),
]
HEAD = ["parameter", "value", "unit", "source_title", "publisher", "year", "page_or_table", "url", "source_class", "verbatim_quote", "used_in_cases", "role_or_flag"]


def write_parameters():
    notes = NOTES_MD.read_text(encoding="utf-8")
    missing = [r[0] + ":" + str(r[1]) for r in ROWS if r[9] and r[9] not in notes]
    if missing:
        raise AssertionError("quotes not found verbatim in the notes: " + "; ".join(missing))
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(HEAD)
        for r in ROWS:
            w.writerow(["" if x is None else x for x in r])
    return len([r for r in ROWS if r[9]])


def pvals(parameter, used_only=True):
    return [r[1] for r in ROWS if r[0] == parameter and (r[10] == Y or not used_only) and isinstance(r[1], (int, float))]


# --------------------------------------------------------------------------- unit-checked conversions (wrong units raise)
def _need(unit, ok, what):
    if unit not in ok:
        raise ValueError(f"{what}: unit {unit!r} not accepted (expected one of {ok})")


def _range(v, lo, hi, what):
    if not (lo <= v <= hi):
        raise ValueError(f"{what}: value {v} outside plausible range [{lo}, {hi}]")


def miles_per_year(v, unit):
    _need(unit, ("miles/year",), "annual miles"); _range(v, 1000, 40000, "annual miles"); return float(v)


def mpg(v, unit):
    _need(unit, ("miles/gallon",), "fuel economy"); _range(v, 3, 15, "fuel economy"); return float(v)


def kg_co2_per_gallon(v, unit):
    _need(unit, ("kg CO2/gallon",), "diesel CO2"); _range(v, 9, 11.5, "diesel CO2"); return float(v)


def kwh_per_mile(v, unit):
    _need(unit, ("kWh/mile",), "electric energy use"); _range(v, 0.5, 5, "electric energy use"); return float(v)


def grid_kg_per_kwh(v, unit):
    """lb CO2 per MWh -> kg CO2 per kWh: x * 0.45359237 (lb->kg) / 1000 (MWh->kWh)."""
    _need(unit, ("lb CO2/MWh",), "grid factor"); _range(v, 100, 3000, "grid factor")
    return float(v) * LB_TO_KG / KWH_PER_MWH


# --------------------------------------------------------------------------- the model
def per_bus(miles, mpg_, kwh_mi, grid_lb_mwh, diesel_kg_gal):
    miles = miles_per_year(miles, "miles/year"); mpg_ = mpg(mpg_, "miles/gallon")
    kwhm = kwh_per_mile(kwh_mi, "kWh/mile"); dco2 = kg_co2_per_gallon(diesel_kg_gal, "kg CO2/gallon")
    g = grid_kg_per_kwh(grid_lb_mwh, "lb CO2/MWh")
    gal = miles / mpg_; diesel_t = gal * dco2 / KG_PER_TONNE
    kwh = miles * kwhm; elec_t = kwh * g / KG_PER_TONNE
    return {"annual_miles": miles, "diesel_mpg": mpg_, "electric_kWh_per_mile": kwhm, "grid_lb_per_MWh": grid_lb_mwh, "diesel_kg_co2_per_gallon": dco2,
            "diesel_gallons_per_bus_year": gal, "diesel_tailpipe_t_co2_per_bus_year": diesel_t,
            "electricity_kWh_per_bus_year": kwh, "electricity_grid_t_co2_per_bus_year": elec_t,
            "net_t_co2_avoided_per_bus_year": diesel_t - elec_t}


def rd(x, k=4):
    return round(float(x), k)


def main():
    n_quotes = write_parameters()
    ju = json.load(open(R54B))
    ca = ju["cost_arithmetic"]; w = ca["winners_in_estimation_sample"]
    diff, se, n_win, total_usd = w["difference_buses_per_district"], w["se"], w["N"], w["total_award_usd"]
    dollars = total_usd / (diff * n_win)
    d_lo_diff = total_usd / ((diff - 1.96 * se) * n_win)     # smaller difference -> more dollars per bus (upper dollars bound)
    d_hi_diff = total_usd / ((diff + 1.96 * se) * n_win)
    assert abs(dollars - w["dollars_per_additional_bus"]) < 1 and abs(d_lo_diff - w["at_difference_minus_1.96se"]) < 1 and abs(d_hi_diff - w["at_difference_plus_1.96se"]) < 1, "does not reproduce r54b"
    assert ju["outcomes"]["differences_state_FE_informative_states"]["all_delivered_or_operating|mean_buses"]["winner_minus_loser"] == diff
    prog_buses = diff * n_win
    prog_buses_lo, prog_buses_hi = (diff - 1.96 * se) * n_win, (diff + 1.96 * se) * n_win

    miles = pvals("annual_miles_per_bus"); mpgs = pvals("diesel_fuel_economy"); kwhs = pvals("electric_bus_energy_use")
    assert sorted(set(miles)) == [7069, 10000, 14084] and sorted(mpgs) == [6.32, 6.59, 7.36, 7.4] and sorted(kwhs) == [1.54, 2.2, 2.38]
    dco2 = pvals("diesel_co2_per_gallon")[0]; grid_us = pvals("grid_co2_us_average")[0]
    grid_lo = pvals("grid_co2_subregion_lowest")[0]; grid_hi = pvals("grid_co2_subregion_highest")[0]
    svc = {"5_years": pvals("service_length_programme_requirement")[0], "15_years": pvals("service_length_agency_assumed")[0]}
    assert svc == {"5_years": 5, "15_years": 15}

    def cases(kwh_list, tag):
        med_mpg, med_kwh = st.median(mpgs), st.median(kwh_list)
        spec = {"central": (10000, med_mpg, med_kwh, grid_us), "low_savings": (min(miles), max(mpgs), max(kwh_list), grid_us),
                "high_savings": (max(miles), min(mpgs), min(kwh_list), grid_us)}
        out = {}
        for nm, (m, f, e, gr) in spec.items():
            out[nm] = per_bus(m, f, e, gr, dco2)
        sens = {"central_grid_lowest_subregion_NYUP_242.1": per_bus(10000, med_mpg, med_kwh, grid_lo, dco2),
                "central_grid_highest_subregion_PRMS_1543.1": per_bus(10000, med_mpg, med_kwh, grid_hi, dco2)}
        res = {}
        for nm, p in list(out.items()) + list(sens.items()):
            r = dict(p)
            for sl, yrs in svc.items():
                t = p["net_t_co2_avoided_per_bus_year"] * yrs
                r[f"net_t_co2_avoided_per_bus_over_{sl}"] = t
                r[f"federal_usd_per_t_co2_avoided_{sl}"] = {"point": dollars / t if t > 0 else None, "interval_low_dollars": d_hi_diff / t if t > 0 else None,
                                                             "interval_high_dollars": d_lo_diff / t if t > 0 else None}
            r["programme_t_co2_per_year"] = {"point": prog_buses * p["net_t_co2_avoided_per_bus_year"], "low": prog_buses_lo * p["net_t_co2_avoided_per_bus_year"],
                                             "high": prog_buses_hi * p["net_t_co2_avoided_per_bus_year"]}
            res[nm] = r
        return {"rule": tag, "median_diesel_mpg": med_mpg, "median_kwh_per_mile": med_kwh,
                "energy_use_values_in_set": sorted(kwh_list), "cases": {k: res[k] for k in out}, "grid_sensitivity_on_central_case": {k: res[k] for k in sens}}

    primary = cases(kwhs, "PRIMARY: only values in the notes with a source and quote (energy use set 1.54, 2.2, 2.38 kWh/mile)")
    variant = cases(sorted(kwhs + [1.35]), "VARIANT, not primary: the plan's literal list including 1.35 kWh/mile (value not in the notes with a quote; flagged)")

    # ---------------- hand recomputation of the central case, independent of per_bus(): different expressions, no shared helpers
    c = primary["cases"]["central"]
    med_f = (6.59 + 7.36) / 2                         # median of 6.32, 6.59, 7.36, 7.4
    gal_h = 10000 / med_f                              # gallons
    diesel_h = gal_h * 10.21 / 1000                    # t
    kwh_h = 10000 * 2.2                                # kWh (median of 1.54, 2.2, 2.38 = 2.2)
    grid_kg_per_kwh_h = 767.2 * 0.45359237 / 1000      # lb/MWh -> kg/kWh
    elec_h = kwh_h * grid_kg_per_kwh_h / 1000          # t
    net_h = diesel_h - elec_h
    hand = {"median_mpg": med_f, "gallons": gal_h, "diesel_t": diesel_h, "kWh": kwh_h, "grid_kg_per_kWh": grid_kg_per_kwh_h, "electric_t": elec_h, "net_t_per_year": net_h,
            "net_t_5y": net_h * 5, "net_t_15y": net_h * 15, "usd_per_t_5y": 462369.0 / (net_h * 5), "usd_per_t_15y": 462369.0 / (net_h * 15)}
    lines = [
        "median mpg = (6.59 + 7.36) / 2 = %.3f" % med_f,
        "diesel gallons = 10,000 / %.3f = %.2f" % (med_f, gal_h),
        "diesel CO2 = %.2f gal x 10.21 kg/gal = %.1f kg = %.3f t" % (gal_h, gal_h * 10.21, diesel_h),
        "electricity = 10,000 miles x 2.2 kWh/mile = 22,000 kWh",
        "grid factor = 767.2 lb/MWh x 0.45359237 kg/lb / 1,000 kWh/MWh = %.5f kg/kWh" % grid_kg_per_kwh_h,
        "electric CO2 = 22,000 kWh x %.5f = %.1f kg = %.3f t" % (grid_kg_per_kwh_h, 22000 * grid_kg_per_kwh_h, elec_h),
        "net = %.3f - %.3f = %.3f t per bus-year; x5 = %.2f t; x15 = %.2f t" % (diesel_h, elec_h, net_h, net_h * 5, net_h * 15),
        "dollars per tonne = 462,369 / %.2f = %.0f (5 y); 462,369 / %.2f = %.0f (15 y)" % (net_h * 5, hand["usd_per_t_5y"], net_h * 15, hand["usd_per_t_15y"])]
    chk = {k: abs(a - b) < 1e-9 for k, a, b in [("gallons", gal_h, c["diesel_gallons_per_bus_year"]), ("diesel_t", diesel_h, c["diesel_tailpipe_t_co2_per_bus_year"]),
                                                  ("kWh", kwh_h, c["electricity_kWh_per_bus_year"]), ("electric_t", elec_h, c["electricity_grid_t_co2_per_bus_year"]),
                                                  ("net", net_h, c["net_t_co2_avoided_per_bus_year"])]}
    assert all(chk.values()) and abs(hand["usd_per_t_5y"] - c["federal_usd_per_t_co2_avoided_5_years"]["point"]) < 0.5 and abs(hand["usd_per_t_15y"] - c["federal_usd_per_t_co2_avoided_15_years"]["point"]) < 0.5
    # unit cross-checks
    unit_checks = {"lb_to_kg_1_lb_equals": LB_TO_KG, "100_lb_in_kg": 100 * LB_TO_KG, "767.2_lb_per_MWh_in_kg_per_kWh": grid_kg_per_kwh(767.2, "lb CO2/MWh"),
                   "equals_0.348_kg_per_kWh_to_3dp": abs(grid_kg_per_kwh(767.2, "lb CO2/MWh") - 0.348) < 5e-4,
                   "1_MWh_equals_kWh": KWH_PER_MWH, "diesel_10.21_kg_per_gal_cross_check_10180_g_per_gal_within_0.3pct": abs(10.21 - 10.18) / 10.18 < 0.003}
    assert unit_checks["equals_0.348_kg_per_kWh_to_3dp"]
    raises = {}
    for label, fn in [("grid factor labelled 'lb CO2/kWh' (MWh/kWh mix-up)", lambda: grid_kg_per_kwh(767.2, "lb CO2/kWh")),
                      ("grid factor labelled 'kg CO2/MWh' (pound/kilogram mix-up)", lambda: grid_kg_per_kwh(767.2, "kg CO2/MWh")),
                      ("grid factor in kg/MWh magnitude passed as lb/MWh outside plausible range (0.3480)", lambda: grid_kg_per_kwh(0.348, "lb CO2/MWh")),
                      ("energy use labelled 'MWh/mile'", lambda: kwh_per_mile(2.2, "MWh/mile")),
                      ("diesel CO2 labelled 'lb CO2/gallon'", lambda: kg_co2_per_gallon(10.21, "lb CO2/gallon")),
                      ("diesel CO2 22.45 lb passed as kg/gallon (out of range)", lambda: kg_co2_per_gallon(22.45, "kg CO2/gallon"))]:
        try:
            fn(); raises[label] = "DID NOT RAISE"
        except ValueError as e:
            raises[label] = "raised ValueError: " + str(e)
    assert all(v.startswith("raised") for v in raises.values())

    R = {"plan": "results/revival/R64_LOTTERY_PAPER_PLAN.md (step 4, 'Cases'; R64c)", "run_date": "2026-12-05",
         "LABEL": "MODELLED, NOT MEASURED. Every number below follows from the cited published parameters and the r54b randomised difference; none is an observed emission or an observed fuel saving.",
         "model": ["One additional electric bus in service replaces one diesel bus that would otherwise have run the same annual miles (no scrappage, resale or non-replacement scenarios).",
                   "Diesel tailpipe CO2 = miles / mpg x kg CO2 per gallon. Electricity CO2 = miles x kWh/mile x grid kg CO2/kWh; no transmission or charging loss added (the energy-use values are used as sourced).",
                   "No discounting. Tailpipe and grid CO2 only; no battery, fuel-supply or other upstream terms; no non-CO2 pollutants (no sourced factors in the notes).",
                   "Grid: US average (eGRID2023 rev 2, data year 2023; no 2024 or 2025 edition exists) in all three cases; subregion extremes as a separate sensitivity on the central case.",
                   "Service length: 5 years (programme requirement) and 15 years (agency's assumed life), both reported; net tonnes over the length = annual net x years."],
         "parameters_file": "results/revival/r64c_parameters.csv", "parameter_rows": len(ROWS), "quotes_checked_verbatim_in_notes": n_quotes,
         "flag": "Plan list names 1.35 kWh/mile (on-board) but the notes contain only the range 1.3 to 1.4 with no 1.35 value; 1.35 is not used in the primary cases. A variant that adds 1.35 to the energy-use set is reported separately and labelled.",
         "case_rule_as_applied": {"central": "10,000 miles; median of sourced diesel mpg (6.32, 6.59, 7.36, 7.4); median of sourced energy use; US-average grid",
                                  "low_savings": "7,069 miles (lowest); 7.4 mpg (highest fuel economy); highest energy use (2.38); US-average grid",
                                  "high_savings": "14,084 miles (highest); 6.32 mpg (lowest fuel economy); lowest energy use (1.54 primary; 1.35 variant); US-average grid"},
         "federal_dollars_per_additional_bus": {"source": "results/revival/r54b_school_bus_itt.json, cost_arithmetic (outcome all sources delivered or operating, mean buses; state-FE winner-minus-loser difference, state-clustered SE)",
                                                "winners_in_estimation_sample": n_win, "total_award_usd": total_usd, "difference_buses_per_district": diff, "se": se,
                                                "point_usd": rd(dollars, 0), "interval_basis": "difference -/+ 1.96 SE, as reported by r54b (SE of the difference only; the award total is held fixed)",
                                                "interval_usd_low_(difference_plus_1.96se)": rd(d_hi_diff, 0), "interval_usd_high_(difference_minus_1.96se)": rd(d_lo_diff, 0),
                                                "reproduces_r54b_values": [w["dollars_per_additional_bus"], w["at_difference_minus_1.96se"], w["at_difference_plus_1.96se"]]},
         "programme_level": {"additional_buses_in_service_attributable_to_2022_round_among_prioritised_applicants": {"point": rd(prog_buses, 1), "low_(difference_minus_1.96se)": rd(prog_buses_lo, 1), "high_(difference_plus_1.96se)": rd(prog_buses_hi, 1),
                                                                                                                      "definition": f"winner-minus-loser difference ({diff}) x selected prioritised districts in the estimation sample ({n_win}); delivered or operating by 2025 Q4 in WRI v10"},
                             "tonnes_per_year_by_case_see_each_case_field": "programme_t_co2_per_year"},
         "results_primary": primary, "results_variant_with_1.35": variant,
         "published_lifecycle_figure_quoted_not_used": {"value": "181 t CO2e less per bus (electric vs average diesel bus)", "quote": "a reduction in GHG emissions of 181 t of CO2-eq. per bus",
                                                         "source": "Choma, Robinson, Nadeau, PNAS 121(22), 2024, PDF p.10; includes battery production, 13.5-year life, 492 lb/MWh projected grid; not comparable with the tailpipe-and-grid figures here"},
         "verification": {"central_case_by_hand": lines, "hand_values": {k: rd(v_, 6) for k, v_ in hand.items()}, "hand_matches_function_output": chk,
                          "unit_checks": unit_checks, "deliberately_wrong_unit_inputs": raises}}
    json.dump(R, open(OUT_JSON, "w"), indent=1, default=str)
    print("written", OUT_JSON, OUT_CSV)


if __name__ == "__main__":
    main()
