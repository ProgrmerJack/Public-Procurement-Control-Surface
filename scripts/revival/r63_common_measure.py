"""R63 -- one measure for the zero-emission fleet cases (plan: results/revival/R63_COMMON_MEASURE_PLAN.md).

No new estimate. Every number in the table is read from a stored result file; nothing is typed in. The only numbers
computed here are arithmetic on stored numbers (headroom = required - without; share closed = delivered / headroom;
95% interval = estimate +/- 1.96 x stored SE, as in the R39 figure) and the US federal acquisitions series, which has no
stored result file (see below).

Definitions (unchanged from R35-R39 where a case was already there):
  headroom = required or intended share - share without the instrument
  delivered = share with the instrument - share without it, from the case's own design
  share closed = delivered / headroom (undefined where headroom <= 0)
School bus (R54b, added by the R63 plan): required 100% of selected districts with at least one bus delivered or
operating; without = non-selected prioritised districts; with = selected; difference and SE from r54b_school_bus_itt.json.
US federal fleet: no stored result file holds the acquisitions series; it is rebuilt from the stored GSA panel
($ZD/us_ffr_panel/ffr_agency_year.parquet, written by scripts/revival/us/r28_federal_fleet_panel.py), table 5-4, as
(battery electric or 'electric' + gasoline/diesel plug-in hybrid + hydrogen fuel cell) / grand total, all agencies except
the Postal Service. This definition reproduces the memo's FY2022-FY2025 values (3.3, 14.4, 13.1, 2.4); it does not
reproduce the memo's FY2021 value (0.3), nor the baseline (0.3) and delivered change (14.1) hard-coded in
r35_delivery_measures.py (cell 10). Those are therefore left out of the scatter.

Reproduction record: set R63_REGEN to a directory laid out like the repo (results/revival/...) holding outputs of the old
scripts re-run in a mirror; the script compares the numbers used here with the stored ones and writes the result into
the JSON. If the directory is absent every 'reproduced' field is null.

Inputs: results/revival/{r54b_school_bus_itt,r35_delivery_measures,r30_ferry_hardening,r27_ferry_robust,
r31_ferry_cost_per_tonne,r28_federal_zev_delivery}.json, r35_delivery_measures.csv, slack_atlas_adjudicated.csv,
r30b_cs.json (reproduction check only), $ZD/us_ffr_panel/ffr_agency_year.parquet.
Outputs: results/revival/r63_common_measure.json, results/revival/figures/fig_headroom_delivery.{png,svg}
"""
import json, math, os
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT/"results"/"revival"; FIG = RES/"figures"
ZD = Path(os.environ.get("ZD", "/home/user/zdata"))
REGEN = Path(os.environ.get("R63_REGEN", "/tmp/claude-0/s/850753382021/scratchpad/mirror/repo/results/revival"))
Z = 1.96
J = lambda n: json.load(open(RES/n))
r54 = J("r54b_school_bus_itt.json"); r35 = J("r35_delivery_measures.json"); r30 = J("r30_ferry_hardening.json")
r27 = J("r27_ferry_robust.json"); r31 = J("r31_ferry_cost_per_tonne.json"); r28 = J("r28_federal_zev_delivery.json")
d35 = pd.read_csv(RES/"r35_delivery_measures.csv").set_index("cell_id")
atlas = pd.read_csv(RES/"slack_atlas_adjudicated.csv").set_index("cell_id")
rnd = lambda x, k=2: None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), k)

# ---------------------------------------------------------------- reproduction record
def regen_compare(fname, getter, label):
    """compare one stored number with the same number in the re-run output (REGEN dir)."""
    p = REGEN/fname
    if not p.exists(): return {"number": label, "file": fname, "stored": None, "regenerated": None, "status": "not checked"}
    try:
        if fname.endswith(".json"):
            s, g = getter(J(fname)), getter(json.load(open(p)))
        else:
            s, g = getter(pd.read_csv(RES/fname)), getter(pd.read_csv(p))
    except Exception as e:
        return {"number": label, "file": fname, "status": f"not checked ({type(e).__name__})"}
    if s == g: st = "exact"
    elif isinstance(s, (int, float)) and isinstance(g, (int, float)) and abs(s-g) <= 5e-5*max(1, abs(s)): st = "within rounding"
    else: st = "differs"
    return {"number": label, "file": fname, "stored": s, "regenerated": g, "status": st}
c35 = lambda cell, col: (lambda df: float(df.set_index("cell_id").loc[cell, col]))
bs = lambda d: d["outcomes"]["differences_state_FE_informative_states"]["all_delivered_or_operating|share_with_ge1"]
REPRO = {
 "school_bus": [
  regen_compare("r54b_school_bus_itt.json", lambda d: d["outcomes"]["levels_all_in_sheet_prioritised"]["winners"]["table"]["all_delivered_or_operating"]["share_with_ge1"], "with = selected, share with >=1 bus delivered or operating"),
  regen_compare("r54b_school_bus_itt.json", lambda d: d["outcomes"]["levels_all_in_sheet_prioritised"]["losers"]["table"]["all_delivered_or_operating"]["share_with_ge1"], "without = non-selected prioritised"),
  regen_compare("r54b_school_bus_itt.json", lambda d: bs(d)["winner_minus_loser"], "difference, state-FE informative states"),
  regen_compare("r54b_school_bus_itt.json", lambda d: bs(d)["se_state_clustered"], "state-clustered SE of the difference")],
 "norway_ferries": [
  regen_compare("r30_ferry_hardening.json", lambda d: d["maru_decomposition"]["itt"]["bshare"]["beta"], "battery share of car-ferry energy, ITT (pp)"),
  regen_compare("r30_ferry_hardening.json", lambda d: d["maru_decomposition"]["itt"]["bshare"]["se"], "its SE"),
  regen_compare("r30_ferry_hardening.json", lambda d: d["maru_decomposition"]["itt"]["pre_mean_battery_share_treated"], "pre-rule battery share, treated"),
  regen_compare("r35_delivery_measures.csv", c35(7, "delta_pp"), "R35 cell 7 delta"),
  regen_compare("r27_ferry_robust.json", lambda d: d["mdir_itt"]["twfe"]["b"], "R27 ITT TWFE log passenger CO2e"),
  regen_compare("r27_ferry_robust.json", lambda d: d["mdir_itt"]["did2s_gardner"]["b"], "R27 ITT imputation"),
  regen_compare("r27_ferry_robust.json", lambda d: d["mdir_itt"]["stacked_clean_controls"]["b"], "R27 ITT stacked"),
  regen_compare("r31_ferry_cost_per_tonne.json", lambda d: d["tonnes_avoided_kt_per_year"], "R31 tonnes avoided kt/yr (3 estimators)"),
  regen_compare("r30b_cs.json", lambda d: d["nevertreated"]["simple"], "R30b Callaway-Sant'Anna never-treated (text block)")],
 "us_federal_fleet": [
  regen_compare("r28_federal_zev_delivery.json", lambda d: d["federal_totals"], "R28b federal fleet totals FY2011-FY2025 (incl. ZEV share of fleet)"),
  regen_compare("r28_federal_zev_delivery.json", lambda d: d["dose_response_ln_petro_per_vehicle"], "R28b dose-response"),
  regen_compare("r35_delivery_measures.csv", c35(10, "delta_pp"), "R35 cell 10 delta (14.1) -- hard-coded in the script, not computed")],
 "eu_cvd_buses": [
  regen_compare("r35_delivery_measures.csv", c35(6, "delta_pp"), "R35 cell 6 delta (EU27 vs Switzerland)"),
  regen_compare("r35_delivery_measures.csv", c35(6, "baseline_pp"), "R35 cell 6 baseline"),
  regen_compare("r35_delivery_measures.csv", c35(6, "headroom_pp"), "R35 cell 6 headroom"),
  regen_compare("r38_unit_headroom.json", lambda d: d["CVD"], "R38 CVD unit-level summary")],
 "california_state_fleet": [
  regen_compare("r35_delivery_measures.json", lambda d: d["ca_fleet"], "R35 CA state fleet (trend, actual, required)"),
  regen_compare("r35_delivery_measures.csv", c35(40, "delta_pp"), "R35 cell 40 delta")],
 "connecticut": [regen_compare("r35_delivery_measures.csv", c35(37, "delta_pp"), "R35 cell 37 delta"),
                 regen_compare("r35_delivery_measures.csv", c35(37, "se_pp"), "R35 cell 37 SE"),
                 regen_compare("r35_delivery_measures.csv", c35(37, "headroom_pp"), "R35 cell 37 headroom")],
 "maryland": [regen_compare("r35_delivery_measures.csv", c35(36, "delta_pp"), "R35 cell 36 delta"),
              regen_compare("r35_delivery_measures.csv", c35(36, "se_pp"), "R35 cell 36 SE"),
              regen_compare("r35_delivery_measures.csv", c35(36, "headroom_pp"), "R35 cell 36 headroom")],
}
def repro_flag(key):
    st = [x["status"] for x in REPRO[key]]
    if all(s == "not checked" or s.startswith("not checked") for s in st): return None
    return all(s in ("exact", "within rounding") for s in st)

def interval(est, se, head=None):
    if se is None: return None
    lo, hi = est-Z*se, est+Z*se
    out = {"delivered_pp": [rnd(lo), rnd(hi)]}
    if head and head > 0: out["share_closed"] = [rnd(lo/head, 3), rnd(hi/head, 3)]
    return out

rows = []
# ---------------------------------------------------------------- 1 school bus (R54b)
lv = r54["outcomes"]["levels_all_in_sheet_prioritised"]
w, l = lv["winners"]["table"]["all_delivered_or_operating"], lv["losers"]["table"]["all_delivered_or_operating"]
df = bs(r54); dsb, sesb = 100*df["winner_minus_loser"], 100*df["se_state_clustered"]
wsb, lsb = 100*w["share_with_ge1"], 100*l["share_with_ge1"]
hsb = 100.0-lsb
rows.append({
 "id": "school_bus_2022", "case": "US electric school buses 2022 (R54b)", "instrument": "federal rebate awarded by lottery (Clean School Bus, 2022 round)",
 "outcome": "share of prioritised school districts with at least one electric-bus-era bus delivered or operating by end-2025 (all funding sources), percent of districts",
 "required_or_intended_share_pct": 100.0, "required_basis": "100% of selected districts with at least one bus delivered or operating",
 "share_without_pct": rnd(lsb, 1), "without_basis": f"non-selected prioritised districts (N={l['N']}); levels, all prioritised districts in the sheet",
 "share_with_pct": rnd(wsb, 1), "with_basis": f"selected districts (N={w['N']}); same outcome",
 "headroom_pp": rnd(hsb, 1), "delivered_pp": rnd(dsb, 2), "delivered_basis": "winner minus loser, state fixed effects, informative states (N=1,282)",
 "share_closed": rnd(dsb/hsb, 3), "delivered_se_pp": rnd(sesb, 2),
 "interval_95": interval(dsb, sesb, hsb), "interval_basis": "estimate +/- 1.96 x state-clustered SE from r54b (headroom treated as fixed)",
 "diff_levels_pp": rnd(wsb-lsb, 1),
 "design": "randomised (lottery); intention to treat", "grade": "A", "grade_note": "balance borderline (cluster-Wald p 0.09; randomisation p 0.52)",
 "tonnes_effect": None, "tonnes_label": None, "tonnes_note": "no tonnes stored for the bus case (plan: none)",
 "source": "results/revival/r54b_school_bus_itt.json", "source_keys": ["outcomes.levels_all_in_sheet_prioritised", "outcomes.differences_state_FE_informative_states[all_delivered_or_operating|share_with_ge1]"],
 "script": "scripts/revival/r54b_school_bus_itt.py", "reproduced": repro_flag("school_bus"), "reproduction": REPRO["school_bus"], "plotted": True})

# ---------------------------------------------------------------- 2 ferries (R25-R31; cell 7 of R35)
m = r30["maru_decomposition"]["itt"]; c7 = d35.loc[7]
hf = float(c7.headroom_pp); df_, sef = float(c7.delta_pp), float(c7.se_pp)
tw = r27["mdir_itt"]
pct = {k: 100*math.expm1(tw[k]["b"]) for k in ["twfe", "did2s_gardner", "stacked_clean_controls"]}; pct["lpdid_pooled_att"] = 100*math.expm1(tw["lpdid_pooled_att"]["b"])
rows.append({
 "id": "norway_ferries", "case": "Norwegian ferries (R25-R31)", "instrument": "low/zero-emission requirement in ferry tenders (post-2015)",
 "outcome": "battery share of car-ferry energy (MarU car-ferry segment 400-4,999 GT, non-transit), percent of energy; municipality ITT",
 "required_or_intended_share_pct": float(c7.target_pp), "required_basis": "R35 stored target (100% of energy)",
 "share_without_pct": float(c7.baseline_pp), "without_basis": "pre-requirement level of the treated municipalities (stored); the counterfactual change comes from not-yet and never-treated municipalities",
 "share_with_pct": None, "with_basis": "post-period level not stored; delivered = staggered DiD difference",
 "headroom_pp": hf, "delivered_pp": df_, "delivered_basis": "staggered DiD (R30 MarU decomposition, ITT), pp of energy",
 "share_closed": float(c7.headroom_closed), "delivered_se_pp": sef,
 "interval_95": interval(df_, sef, hf), "interval_basis": "estimate +/- 1.96 x municipality-clustered SE stored in r30 (headroom treated as fixed)",
 "design": "staggered contract dates; six heterogeneity-robust estimators agree on the CO2e outcome (-0.27 to -0.31 log)", "grade": "B", "grade_note": "outcome for tonnes is modelled (AIS-based)",
 "tonnes_effect": {"passenger_ship_CO2e_ITT_pct": {"twfe": rnd(pct["twfe"], 1), "imputation": rnd(pct["did2s_gardner"], 1), "stacked": rnd(pct["stacked_clean_controls"], 1), "lpdid": rnd(pct["lpdid_pooled_att"], 1)},
                   "tonnes_avoided_kt_per_year": {k: v for k, v in r31["tonnes_avoided_kt_per_year"].items()}},
 "tonnes_label": "modelled", "tonnes_note": "municipal passenger-ship CO2e from the AIS-based Miljodirektoratet/MarU model; kt/yr = ITT estimate x pre-treatment CO2e of the 79 treated municipalities (R31)",
 "source": "results/revival/r35_delivery_measures.csv (cell 7), r30_ferry_hardening.json, r27_ferry_robust.json, r31_ferry_cost_per_tonne.json",
 "source_keys": ["r35 cell 7", "r30.maru_decomposition.itt.bshare", "r30.maru_decomposition.itt.pre_mean_battery_share_treated", "r27.mdir_itt", "r31.tonnes_avoided_kt_per_year"],
 "script": "scripts/revival/r30_ferry_hardening.py; r27_ferry_robust_estimators.py; r31_ferry_cost_per_tonne.py; r35_delivery_measures.py", "reproduced": repro_flag("norway_ferries"), "reproduction": REPRO["norway_ferries"], "plotted": True})

# ---------------------------------------------------------------- 3 US federal fleet (R28)
p = pd.read_parquet(ZD/"us_ffr_panel"/"ffr_agency_year.parquet"); a = p[p.table == "acquisitions"].copy()
a["col"] = a.column.str.replace(r"\s+", " ", regex=True).str.replace(r"\(see note\)", "", regex=True).str.strip().str.lower()
acq = {}
for fy in range(2019, 2026):
    g = a[a.fy == fy].pivot_table(index="agency", columns="col", values="value", aggfunc="sum").fillna(0)
    zev = g.get("battery electric", 0)+g.get("electric", 0)+g.get("gasoline plug-in hybrid", 0)+g.get("diesel plug-in hybrid", 0)+g.get("hydrogen fuel cell", 0)+g.get("hydrogen", 0)
    keep = ~g.index.str.contains("Postal")
    acq[fy] = {"zev_acquisitions": float(zev[keep].sum()), "all_acquisitions": float(g["grand total"][keep].sum()),
               "share_pct": rnd(100*zev[keep].sum()/g["grand total"][keep].sum(), 2), "all_agency_total_acquisitions": float(g["grand total"].sum())}
MEMO = {2021: 0.3, 2022: 3.3, 2023: 14.4, 2024: 13.1, 2025: 2.4}   # ANALYSIS_MEMO.md R28 entry (percent, excluding USPS), for the comparison only
for fy, v in acq.items():
    v["memo_value_pct"] = MEMO.get(fy); v["matches_memo_to_1dp"] = None if fy not in MEMO else bool(round(v["share_pct"], 1) == MEMO[fy])
c10 = d35.loc[10]
fleet = r28["federal_totals"]
rows.append({
 "id": "us_federal_fleet", "case": "US federal fleet (R28), EO 14057 imposed Dec 2021, revoked Jan 2025", "instrument": "executive order requiring zero-emission light-duty acquisitions",
 "outcome": "zero-emission share (battery electric + plug-in hybrid + fuel cell) of federal vehicle acquisitions, excluding the Postal Service, percent of acquisitions per fiscal year",
 "required_or_intended_share_pct": 100.0, "required_basis": "100% of light-duty acquisitions zero-emission; memo R28: 'a 100% light-duty acquisition target'; order of Dec 2021 (memo). The target year (FY2027) is recorded in results/revival/slack_atlas.csv, not in the memo",
 "share_without_pct": None, "without_basis": "no comparison group; the series is shown before, during and after the order",
 "share_with_pct": None, "with_basis": None, "headroom_pp": None, "delivered_pp": None, "share_closed": None, "delivered_se_pp": None, "interval_95": None, "interval_basis": None,
 "left_out": {"reason": "the stored baseline and delivered change do not reproduce: r35 cell 10 hard-codes baseline 0.3% (FY2021) and delivered +14.1 pp; rebuilding the series from the stored panel gives FY2021 = "
                        f"{acq[2021]['share_pct']}% and FY2023 = {acq[2023]['share_pct']}% (FY2022-FY2025 match the memo to one decimal, FY2021 does not); the script that produced 0.3 and 14.1 is not in the repository, so the discrepancy cannot be traced",
              "stored_not_reproduced": {"baseline_pp": float(c10.baseline_pp), "delivered_pp": float(c10.delta_pp), "headroom_pp": float(c10.headroom_pp), "share_closed": float(c10.headroom_closed)}},
 "acquisitions_share_excl_usps_by_fy": acq, "acquisitions_series_note": "rebuilt from the stored GSA panel (table 5-4); no stored result file holds this series; all-agency FY2023 total 57,915 equals the official total cited in the memo",
 "fleet_zev_share_pct": {"FY2021": rnd(100*fleet["2021"]["zev_share"], 2), "FY2025": rnd(100*fleet["2025"]["zev_share"], 2)}, "fleet_note": "stock share of the fleet, r28_federal_zev_delivery.json (BEV+PHEV+FCEV incl. low-speed EVs)",
 "us_market_share_alongside": None, "market_share_note": "no US zero-emission market share is stored in the repository; not looked up",
 "design": "before, during, after; no comparison group", "grade": "C", "grade_note": "no comparison group; Postal Service excluded because it bought with its own funding (memo)",
 "tonnes_effect": None, "tonnes_label": None, "tonnes_note": "no tonnes stored; the memo claims vehicles and electricity, not tonnes",
 "source": "results/revival/r28_federal_zev_delivery.json; $ZD/us_ffr_panel/ffr_agency_year.parquet (acquisitions); ANALYSIS_MEMO.md R28; r35_delivery_measures.csv cell 10",
 "source_keys": ["r28.federal_totals", "panel table=acquisitions"], "script": "scripts/revival/us/r28b_federal_zev_delivery.py; r28_federal_fleet_panel.py",
 "reproduced": False, "reproduced_note": "fleet totals reproduce exactly; the acquisitions shares reproduce for FY2022-FY2025 only; the baseline and delivered change used in r35 do not (see left_out)",
 "reproduction": REPRO["us_federal_fleet"], "plotted": False})

# ---------------------------------------------------------------- 4 EU CVD buses (R35 cell 6; R38)
c6 = d35.loc[6]; cv = r35["cvd"]
rows.append({
 "id": "eu_cvd_buses", "case": "EU Clean Vehicles Directive, buses (R35 cell 6, R38)", "instrument": "national minimum shares of zero-emission buses in public purchases",
 "outcome": "zero-emission share of new bus and coach registrations (Eurostat; coaches included), percent of registrations",
 "required_or_intended_share_pct": rnd(c6.target_pp, 2), "required_basis": "R35 stored target: mean of the 27 countries' zero-emission minimum (half the clean-bus target)",
 "share_without_pct": float(c6.baseline_pp), "without_basis": "EU27 level 2019-20 (pre-rule); counterfactual change taken from Switzerland (one comparison country, all registrations)",
 "share_with_pct": rnd(cv["eu27_base_2019_20_pp"]+cv["eu27_change_pp"], 2), "with_basis": "EU27 level 2022-24 (stored base + stored change)",
 "headroom_pp": rnd(c6.headroom_pp, 2), "delivered_pp": float(c6.delta_pp), "delivered_basis": "EU27 change minus Switzerland's change (R35 definition)",
 "share_closed": float(c6.headroom_closed), "delivered_se_pp": None, "interval_95": None,
 "interval_basis": "none: R35 stores no SE (one comparison country). The range -15.5 to -0.9 pp drawn in R39 comes from an R38 sensitivity over comparison sets that has no stored output and could not be re-derived; left out",
 "interval_left_out": {"stored_range_pp": [-15.5, -0.9], "where_recorded": "ANALYSIS_MEMO.md R38 entry and hard-coded in scripts/revival/r39_headroom_figure.py", "reason": "no stored result file or script computes it"},
 "design": "EU27 against non-EU countries; the sign depends on the comparison set (R38)", "grade": "slack case (plan grade)", "grade_note": f"stored class: {atlas.loc[6,'class_final']}; R38: no differential delivery against comparison at the same headroom",
 "tonnes_effect": None, "tonnes_label": None, "tonnes_note": "no tonnes stored",
 "source": "results/revival/r35_delivery_measures.csv (cell 6), r35_delivery_measures.json (cvd), r38_unit_headroom.json", "source_keys": ["r35 cell 6", "r35.cvd"],
 "script": "scripts/revival/r35_delivery_measures.py; r38_unit_headroom.py", "reproduced": repro_flag("eu_cvd_buses"), "reproduction": REPRO["eu_cvd_buses"], "plotted": True})

# ---------------------------------------------------------------- 5 California state fleet (R35 cell 40; headroom as in R39)
cf = r35["ca_fleet"]; req, fc, act = np.mean(cf["required"]), np.mean(cf["forecast"]), np.mean(cf["actual"])
c40 = d35.loc[40]
rows.append({
 "id": "california_state_fleet", "case": "California state fleet (R35 cell 40)", "instrument": "state purchase requirement for zero-emission light-duty vehicles (escalator)",
 "outcome": "zero-emission share of light-duty state-fleet purchases, percent of purchases, enforced years FY17/18-FY18/19",
 "required_or_intended_share_pct": rnd(req, 1), "required_basis": "mean required share, FY17/18 and FY18/19 (R35 'required')",
 "share_without_pct": rnd(fc, 1), "without_basis": "linear pre-rule trend (FY14/15-FY16/17) forecast, mean of the two enforced years",
 "share_with_pct": rnd(act, 1), "with_basis": "actual share, mean of the two enforced years",
 "headroom_pp": rnd(req-fc, 1), "headroom_basis": "R39 definition: mean required minus trend forecast (R35 stores none)",
 "delivered_pp": float(c40.delta_pp), "delivered_basis": "actual minus trend forecast (R35 mean gap)", "share_closed": None, "share_closed_note": "undefined: headroom <= 0 (slack)",
 "delivered_se_pp": None, "interval_95": None, "interval_basis": "none stored (3 pre-years; R40: residual SD 0.8 pp)",
 "design": "against the pre-rule trend", "grade": "slack case", "grade_note": f"stored class: {atlas.loc[40,'class_final']}; requirement below practice",
 "tonnes_effect": None, "tonnes_label": None, "tonnes_note": "no tonnes stored",
 "source": "results/revival/r35_delivery_measures.csv (cell 40), r35_delivery_measures.json (ca_fleet)", "source_keys": ["r35 cell 40", "r35.ca_fleet"],
 "script": "scripts/revival/r35_delivery_measures.py", "reproduced": repro_flag("california_state_fleet"), "reproduction": REPRO["california_state_fleet"], "plotted": True})

# ---------------------------------------------------------------- 6-7 Connecticut, Maryland (R35 cells 37, 36)
for cid, key, nm, instr, outc, dsn, note in [
    (37, "connecticut", "Connecticut transit buses (R35 cell 37)", "state purchase rule: no diesel transit bus purchases from 2024 (repealed 2026, memo R35-R37)",
     "non-diesel share of buses acquired (NTD; manufacture year as acquisition year), percent of buses, CTtransit divisions", "difference-in-differences against 76 agencies in states without a purchase statute, model years from 2024", "stored class: intermediate; rule later repealed (V4 valve)"),
    (36, "maryland", "Maryland MTA (R35 cell 36)", "state purchase rule: zero-emission-only bus contracts from FY2023 (replaced 2024, memo R35-R37)",
     "zero-emission share of buses acquired (NTD; manufacture year as acquisition year), percent of buses", "difference-in-differences against 76 agencies in states without a purchase statute, model years from 2023", "stored class: binding; rule later replaced (V4 valve)")]:
    c = d35.loc[cid]; nk = r35[f"ntd_{cid}"]; head = float(c.headroom_pp)
    rows.append({
     "id": key, "case": nm, "instrument": instr, "outcome": outc,
     "required_or_intended_share_pct": float(c.target_pp), "required_basis": "R35 stored target",
     "share_without_pct": float(c.baseline_pp), "without_basis": "treated agencies' pre-rule level (3 model years before); counterfactual change from the comparison agencies",
     "share_with_pct": nk["treated_post_pp"], "with_basis": f"treated agencies' post-rule level ({nk['post_buses']} buses), stored",
     "headroom_pp": head, "delivered_pp": float(c.delta_pp), "delivered_basis": "DiD coefficient (R35)", "share_closed": float(c.headroom_closed), "delivered_se_pp": float(c.se_pp),
     "interval_95": interval(float(c.delta_pp), float(c.se_pp), head), "interval_basis": "estimate +/- 1.96 x agency-clustered SE stored in R35 (headroom treated as fixed); placebo p " + str(nk["placebo_p_two_sided"]),
     "design": dsn, "grade": "as stored", "grade_note": note + f"; treated agencies {nk['treated_agencies']}",
     "tonnes_effect": None, "tonnes_label": None, "tonnes_note": "no tonnes stored",
     "source": f"results/revival/r35_delivery_measures.csv (cell {cid}), r35_delivery_measures.json (ntd_{cid})", "source_keys": [f"r35 cell {cid}", f"r35.ntd_{cid}"],
     "script": "scripts/revival/r35_delivery_measures.py", "reproduced": repro_flag(key), "reproduction": REPRO[key], "plotted": True})

OUTJ = {"plan": "results/revival/R63_COMMON_MEASURE_PLAN.md", "run_date": "2026-12-05",
        "definitions": {"headroom": "required or intended share minus share without the instrument (pp)", "delivered": "share with minus share without, from the case's own design (pp)",
                        "share_closed": "delivered / headroom; undefined where headroom <= 0", "interval_95": "estimate +/- 1.96 x stored SE; divided by headroom for share closed"},
        "not_claimed": "no pooled effect across cases; tonnes only where stored, labelled measured or modelled",
        "regen_dir_used": str(REGEN) if REGEN.exists() else None, "rows": rows}
json.dump(OUTJ, open(RES/"r63_common_measure.json", "w"), indent=1, default=lambda o: None if o is None else float(o))

# ---------------------------------------------------------------- figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
INK, INK2, GRID, SURF = "#191919", "#666666", "#e7e7e7", "#ffffff"
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8c8c8c"
STYLE = {"school_bus_2022": (BLUE, "o"), "norway_ferries": (ORANGE, "s"), "connecticut": (AQUA, "D"), "maryland": (AQUA, "D"),
         "eu_cvd_buses": (GREY, "^"), "california_state_fleet": (GREY, "^")}
LABEL = {"school_bus_2022": "US school buses 2022\n(lottery)", "norway_ferries": "Norwegian ferries",
         "connecticut": "Connecticut buses\n(rule later repealed)", "maryland": "Maryland MTA\n(rule later replaced)",
         "eu_cvd_buses": "EU CVD buses", "california_state_fleet": "California state fleet"}
OFFS = {"school_bus_2022": (-3, -22, "right"), "norway_ferries": (-6, -18, "right"), "connecticut": (-9, 0, "right"), "maryland": (-6, -12, "right"),
        "eu_cvd_buses": (8, -16, "left"), "california_state_fleet": (8, 14, "left")}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "svg.fonttype": "none", "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})
W = 180/25.4
fig = plt.figure(figsize=(W, 4.4), dpi=150, facecolor=SURF)
gs = fig.add_gridspec(1, 2, width_ratios=[1.85, 1], wspace=0.32, left=0.085, right=0.985, bottom=0.27, top=0.93)
ax = fig.add_subplot(gs[0]); bx = fig.add_subplot(gs[1])
lo, hi = -25, 108
ax.plot([lo, hi], [lo, hi], color="#bbbbbb", lw=1.0, ls=(0, (4, 3)), zorder=1)
ax.text(-23, 99, "dashed line: full compliance\n(all headroom closed)", fontsize=6.5, color=INK2, ha="left", va="top")
ax.axhline(0, color="#c2c2c2", lw=0.8, zorder=0); ax.axvline(0, color="#c2c2c2", lw=0.8, zorder=0)
for r in rows:
    if not r["plotted"]: continue
    col, mk = STYLE[r["id"]]; x, y = r["headroom_pp"], r["delivered_pp"]
    iv = r["interval_95"]
    if iv: ax.plot([x, x], iv["delivered_pp"], color=col, lw=1.4, alpha=0.7, zorder=2, solid_capstyle="round")
    ax.scatter([x], [y], s=46, marker=mk, facecolor=col, edgecolor=SURF, linewidth=1.2, zorder=3)
    dx, dy, ha = OFFS[r["id"]]
    ax.annotate(LABEL[r["id"]], (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=6.8, color=INK, ha=ha, va="center",
                arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.5, shrinkA=0, shrinkB=4))
ax.set_xlim(lo, hi); ax.set_ylim(-30, 100)
ax.set_xlabel("Headroom: required share minus share without (pp)")
ax.set_ylabel("Delivered change: with minus without (pp)")
ax.grid(False)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
ax.set_title("a  Delivered change against headroom", loc="left", fontsize=8, color=INK)
h = [Line2D([], [], marker="o", ls="", color=BLUE, markeredgecolor=SURF, markersize=7, label="Randomised (A)"),
     Line2D([], [], marker="s", ls="", color=ORANGE, markeredgecolor=SURF, markersize=7, label="Staggered contract dates (B)"),
     Line2D([], [], marker="D", ls="", color=AQUA, markeredgecolor=SURF, markersize=6, label="Against comparison agencies (as stored)"),
     Line2D([], [], marker="^", ls="", color=GREY, markeredgecolor=SURF, markersize=7, label="Slack cases (plan grade)"),
     Line2D([], [], color=INK2, lw=1.4, alpha=0.7, label="95% interval (1.96 x stored SE)")]
ax.legend(handles=h, loc="upper left", frameon=False, fontsize=6.5, bbox_to_anchor=(-0.12, -0.17), ncol=2, handletextpad=0.4, labelspacing=0.4, columnspacing=1.2)
ax.text(-24, -28.5, "hollow marker = before-after only: none plotted", fontsize=6.2, color=INK2, ha="left", va="bottom")
# panel b: US federal fleet
yrs = sorted(acq); vals = [acq[y]["share_pct"] for y in yrs]
bx.plot(yrs, vals, color=INK, lw=2, solid_capstyle="round", zorder=3)
bx.scatter(yrs, vals, s=34, color=INK, edgecolor=SURF, linewidth=1.2, zorder=4)
bx.axvline(2021.5, color="#c2c2c2", lw=0.9, zorder=1); bx.axvline(2024.5, color="#c2c2c2", lw=0.9, zorder=1)
bx.axvspan(2021.5, 2024.5, color="#f1f1f1", zorder=0)
bx.text(2022.95, 17.3, "order in force\n(signed Dec 2021)", fontsize=5.8, color=INK2, ha="center", va="top")
bx.text(2024.68, 17.3, "revoked\nJan 2025", fontsize=5.8, color=INK2, ha="left", va="top")
for y, (ox, oy, ha_) in {2019: (0, 7, "center"), 2023: (-6, 7, "right"), 2024: (7, 6, "left"), 2025: (6, -2, "left")}.items():
    bx.annotate(f"{acq[y]['share_pct']:.1f}", (y, acq[y]["share_pct"]), xytext=(ox, oy), textcoords="offset points", fontsize=6.5, color=INK, ha=ha_)
bx.set_xlim(2018.6, 2026.0); bx.set_ylim(0, 18); bx.set_xticks(yrs); bx.set_xticklabels([str(y)[2:] for y in yrs], fontsize=6.5); bx.set_xlabel("Fiscal year (20xx)")
bx.set_ylabel("Zero-emission share of acquisitions,\nexcluding Postal Service (%)")
bx.grid(axis="y", color=GRID, lw=0.7); bx.set_axisbelow(True)
for sp in ["top", "right"]: bx.spines[sp].set_visible(False)
bx.set_title("b  US federal fleet by fiscal year", loc="left", fontsize=8, color=INK)
bx.text(0.0, -0.17, "Required: 100% of light-duty\nacquisitions (off scale). No comparison\ngroup (grade C). Not in panel a: the stored\nbaseline (0.3%) and change (+14.1 pp)\ndid not reproduce.",
        transform=bx.transAxes, fontsize=6.0, color=INK2, ha="left", va="top")
FIG.mkdir(exist_ok=True)
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig_headroom_delivery.{ext}", dpi=300 if ext == "png" else None, facecolor=SURF)
print(json.dumps({r["id"]: {k: r.get(k) for k in ["headroom_pp", "delivered_pp", "share_closed", "interval_95", "reproduced"]} for r in rows}, indent=1))
print({y: acq[y]["share_pct"] for y in yrs})
