"""R35 — Delivery measures for atlas cells, one outcome definition (R35_VALVE_RULE.md, amendment A1):
delivered change in the REQUIRED quantity (percentage points) beyond a counterfactual, and the share of headroom closed
(headroom = target - pre-rule level, pp). Counterfactual type is recorded per cell: 'comparison' (difference-in-
differences against units not covered), 'trend' (pre-rule linear trend), or 'before-after' (no counterfactual; flagged).
Computed here:
  (A) US transit ZEB laws, NTD 2025 Revenue Vehicle Inventory (survivors; manufacture year = acquisition-year proxy):
      ZEB (battery-electric + hydrogen) share of buses acquired, by agency x year 2014-2025, weighted by buses acquired.
      Comparison: agencies with >100 buses in states with no ZEB purchase statute (excl. CA, NJ, MD, CT, MA, IL, NY).
      Cells: CA ICT large agencies (>100 buses; from MY2023, target 25%), NJ Transit (from MY2025, target 10%),
      CT DOT CTtransit divisions (non-diesel required from MY2024, target 100% non-diesel; outcome = non-diesel share),
      Maryland MTA (ZEB-only from FY2023 = MY2023, deferred in 2024; target 100%).
      Inference: CRV1 by agency and a placebo distribution (treatment reassigned to random comparison agencies, 2,000x).
  (B) California state fleet LD ZEV purchase share (DGS, data/revival/ca_state_fleet_zev.csv): enforced slack years
      FY17/18-18/19 vs linear pre-rule trend (FY14/15-16/17). Later years are not used (FY19/20-20/21 not enforced and
      COVID purchase freeze; FY21/22+ after a 2-year break).
  (C) EU Clean Vehicles Directive buses (Eurostat road_eqr_busmot, ZE = ELC + HYD_FCELL share of new M2/M3
      registrations, coaches included): EU27 change 2019-20 -> 2022-24 minus Switzerland's change (only non-EU
      comparison with clean series and no CVD); and within-EU slope of country change on headroom (ZE target - 2019-20).
  (D) Japan Green Purchasing Act designated items: market share of compliant goods FY2000 -> FY2017, digitised from
      MOE figure 1-3 (zdata/slack/eu_asia/jp_fig13-11.png); before-after (17 years, market-wide).
Carried from earlier results (no new computation): Norway ferries battery share of energy, ITT (R30 MarU
decomposition); US federal ZEV share (R28b); EGalim (atlas, ministry declarations); Norway 30% rule (DFO).
Output: results/revival/r35_delivery_measures.csv and .json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; ZD = os.environ["ZD"]
rng = np.random.default_rng(20261205)
rows, R = [], {}
def add(cell, measure, delta, se, cf, base, target, note):
    head = None if target is None or base is None else target - base
    rows.append({"cell_id": cell, "measure": measure, "delta_pp": round(delta, 2), "se_pp": None if se is None else round(se, 2),
                 "counterfactual": cf, "baseline_pp": base, "target_pp": target, "headroom_pp": None if head is None else round(head, 2),
                 "headroom_closed": None if not head or head <= 0 else round(delta/head, 3), "note": note})
# ---------- (A) NTD buses
b = pd.read_parquet(f"{ZD}/ntd/buses2025.parquet"); b = b[b.yr.between(2014, 2025)].copy()
b["ze"] = b["Fuel Type"].isin(["Electric Battery", "Hydrogen"]).astype(int)
b["nondiesel"] = (~b["Fuel Type"].isin(["Diesel Fuel"])).astype(int)
fleet = pd.read_parquet(f"{ZD}/ntd/buses2025.parquet").groupby("k").n.sum()
big = set(fleet[fleet > 100].index)
EXCL = {"CA", "NJ", "MD", "CT", "MA", "IL", "NY"}
st = b.drop_duplicates("k").set_index("k").state; name = b.drop_duplicates("k").set_index("k")["Agency Name"]
comp = sorted(k for k in big if st[k] not in EXCL)
CELLS = {3: ("CA ICT large agencies", sorted(k for k in big if st[k] == "CA"), 2023, 25.0, "ze"),
         35: ("NJ Transit", [k for k in name.index if name[k] == "New Jersey Transit Corporation"], 2025, 10.0, "ze"),
         37: ("CT DOT CTtransit", [k for k in name.index if str(name[k]).startswith("Connecticut Department of Transportation")], 2024, 100.0, "nondiesel"),
         36: ("Maryland MTA", [k for k in name.index if name[k] == "Maryland Transit Administration"], 2023, 100.0, "ze")}
def panel(keys, var):
    s = b[b.k.isin(keys)].groupby(["k", "yr"]).apply(lambda z: pd.Series({"n": z.n.sum(), "y": 100*(z.n*z[var]).sum()/z.n.sum()}), include_groups=False)
    return s.reset_index()
for cell, (lab, tr, start, target, var) in CELLS.items():
    d = panel(tr + comp, var); d["treat"] = d.k.isin(tr).astype(int); d["post"] = ((d.yr >= start) & (d.treat == 1)).astype(int)
    f = pf.feols("y ~ post | k + yr", data=d, weights="n", vcov={"CRV1": "k"}); t = f.tidy().loc["post"]
    beta, se = float(t.Estimate), float(t["Std. Error"])
    plac = []
    for _ in range(2000):
        fake = list(rng.choice(comp, size=len(tr), replace=False)); dd = d[~d.treat.astype(bool)].copy()
        dd["post"] = (dd.k.isin(fake) & (dd.yr >= start)).astype(int)
        try: plac.append(float(pf.feols("y ~ post | k + yr", data=dd, weights="n").tidy().loc["post"].Estimate))
        except Exception: pass
    plac = np.array(plac)
    pre = d[(d.treat == 1) & d.yr.between(start-3, start-1)]; post = d[(d.treat == 1) & (d.yr >= start)]
    base = float((pre.y*pre.n).sum()/pre.n.sum())
    R[f"ntd_{cell}"] = {"label": lab, "treated_agencies": len(tr), "comparison_agencies": len(comp), "start_MY": start,
                        "beta_pp": round(beta, 2), "se_crv1": round(se, 2), "placebo_p_two_sided": round(float((1+np.sum(np.abs(plac) >= abs(beta)))/(1+len(plac))), 4),
                        "treated_pre3_pp": round(base, 1), "treated_post_pp": round(float((post.y*post.n).sum()/post.n.sum()), 1),
                        "post_buses": int(post.n.sum()), "outcome": var}
    if post.n.sum() < 30:   # rule fixed with the table: fewer than 30 post-rule units -> not yet measurable
        R[f"ntd_{cell}"]["status"] = "not yet measurable (<30 post-rule buses)"; continue
    add(cell, f"{var} share of buses acquired (NTD), DiD vs {len(comp)} agencies", beta, se, "comparison", round(base, 1),
        target if target > base else None, f"{lab}; MY>={start}; placebo p={R[f'ntd_{cell}']['placebo_p_two_sided']}")
# anticipation checks for laws not yet applied (MA 2030, IL 2026): treated from enactment year, reported only
for cell, lab, keys, enact in [(38, "MBTA (law 2022, applies 2030)", [k for k in name.index if name[k] == "Massachusetts Bay Transportation Authority"], 2023),
                               (39, "CTA + Pace (law 2023, applies 2026)", [k for k in name.index if name[k] in ("Chicago Transit Authority", "Pace, the Suburban Bus Division of the Regional Transportation Authority")], 2024)]:
    d = panel(keys + comp, "ze"); d["post"] = (d.k.isin(keys) & (d.yr >= enact)).astype(int)
    t = pf.feols("y ~ post | k + yr", data=d, weights="n", vcov={"CRV1": "k"}).tidy().loc["post"]
    R[f"ntd_anticipation_{cell}"] = {"label": lab, "beta_pp": round(float(t.Estimate), 2), "se": round(float(t["Std. Error"]), 2)}
# ---------- (B) California state fleet
c = pd.read_csv(ROOT/"data"/"revival"/"ca_state_fleet_zev.csv")
pre = c[c.fy_start.between(2014, 2016)]; slope, icpt = np.polyfit(pre.fy_start, pre.actual_pct, 1)
en = c[c.fy_start.isin([2017, 2018])]; gap = en.actual_pct - (icpt + slope*en.fy_start)
R["ca_fleet"] = {"pre_trend_slope_pp_per_year": round(float(slope), 2), "forecast": [round(float(icpt + slope*y), 1) for y in en.fy_start],
                 "actual": en.actual_pct.tolist(), "required": en.required_pct.tolist(), "mean_gap_pp": round(float(gap.mean()), 2)}
add(40, "LD ZEV share of state-fleet purchases (DGS) vs pre-rule trend", float(gap.mean()), None, "trend", 23.0,
    None, "requirement 15-20% vs actual 30-34% (slack): no headroom")
# ---------- (C) CVD buses
t = pd.read_csv(f"{ZD}/second_case/eu_cvd_buses/road_eqr_busmot.tsv", sep="\t"); c0 = t.columns[0]
t[["freq", "unit", "nrg", "geo"]] = t[c0].str.split(",", expand=True)
t = t.drop(columns=c0).melt(id_vars=["freq", "unit", "nrg", "geo"], var_name="yr", value_name="v")
t["yr"] = t.yr.str.strip().astype(int); t["v"] = pd.to_numeric(t.v.astype(str).str.extract(r"([\d.]+)")[0], errors="coerce")
p = t.pivot_table(index=["geo", "yr"], columns="nrg", values="v").reset_index()
p["ze"] = 100*(p.ELC.fillna(0) + p.HYD_FCELL.fillna(0))/p.TOTAL
w = p.pivot(index="geo", columns="yr", values="ze")
chg = lambda g: float(w.loc[g, [2022, 2023, 2024]].mean() - w.loc[g, [2019, 2020]].mean())
eu, ch = chg("EU27_2020"), chg("CH")
tg = pd.read_csv(f"{ZD}/slack/cvd_eafo_slack.csv")
iso = {"HRV": "HR", "CYP": "CY", "EST": "EE", "GRC": "EL", "MLT": "MT", "SVK": "SK", "IRL": "IE", "HUN": "HU", "CZE": "CZ", "ITA": "IT", "AUT": "AT",
       "BEL": "BE", "ESP": "ES", "POL": "PL", "BGR": "BG", "LTU": "LT", "SVN": "SI", "FRA": "FR", "ROU": "RO", "PRT": "PT", "DEU": "DE", "DNK": "DK",
       "LVA": "LV", "FIN": "FI", "SWE": "SE", "LUX": "LU", "NLD": "NL"}
tg["geo"] = tg.country.map(iso); tg["base"] = [float(w.loc[g, [2019, 2020]].mean()) for g in tg.geo]; tg["chg"] = [chg(g) for g in tg.geo]
tg["head"] = tg.ze_target - tg.base
sl = pf.feols("chg ~ head", data=tg, vcov="hetero").tidy().loc["head"]
R["cvd"] = {"eu27_change_pp": round(eu, 2), "ch_change_pp": round(ch, 2), "did_pp": round(eu - ch, 2),
            "eu27_base_2019_20_pp": round(float(w.loc["EU27_2020", [2019, 2020]].mean()), 1),
            "within_eu_slope_change_on_headroom": round(float(sl.Estimate), 3), "slope_se": round(float(sl["Std. Error"]), 3), "countries": int(len(tg))}
add(6, "ZE share of new bus+coach registrations (Eurostat), EU27 vs Switzerland", eu - ch, None, "comparison",
    R["cvd"]["eu27_base_2019_20_pp"], float(tg.ze_target.mean()), "one comparison country; coaches included")
# ---------- (D) Japan items (digitised; x = FY2000, y = FY2017 market share, %)
JP = {"stapler": (15.6, 88.0), "plastic binder": (57.8, 81.3), "fluorescent lamp": (37.0, 72.4), "Hf fixture": (22.4, 58.3),
      "plastic file": (29.0, 51.6), "pencil lead": (4.5, 43.5), "ballpoint pen": (13.0, 25.5), "mechanical pencil": (15.6, 24.0),
      "marking pen": (16.5, 22.9), "ruler": (2.1, 18.0)}
jp = pd.DataFrame(JP, index=["fy2000", "fy2017"]).T; jp["delta"] = jp.fy2017 - jp.fy2000; jp["closed"] = jp.delta/(100 - jp.fy2000)
R["japan_items"] = jp.round(3).to_dict("index"); R["japan_median"] = {"delta_pp": round(float(jp.delta.median()), 1), "closed": round(float(jp.closed.median()), 3)}
add(21, "market share of compliant goods FY2000->FY2017 (MOE fig. 1-3), median of 10 items", float(jp.delta.median()), None, "before-after",
    round(float(jp.fy2000.median()), 1), 100.0, "market-wide, 17 years, no counterfactual; headroom_closed = median of item ratios")
rows[-1]["headroom_closed"] = round(float(jp.closed.median()), 3)
# ---------- carried results
r30 = json.load(open(RES/"r30_ferry_hardening.json"))["maru_decomposition"]["itt"]
add(7, "battery share of car-ferry energy (MarU), ITT staggered DiD", r30["bshare"]["beta"], r30["bshare"]["se"], "comparison",
    r30["pre_mean_battery_share_treated"], 100.0, "municipality ITT; also -24% modelled CO2e")
add(10, "ZEV share of federal acquisitions (GSA FFR), FY2021 -> FY2023-24", 14.1, None, "before-after", 0.3, 100.0,
    "on/off: falls to 2.4% after revocation (R28b)")
add(4, "share of canteens meeting the organic target (EGalim declarations)", 6.0, None, "before-after", 31.0, 100.0, "unbalanced declarant set")
add(5, "share of canteens meeting both targets", 12.0, None, "before-after", 12.0, 100.0, "unbalanced declarant set")
add(11, "share of procurements meeting the 30% rule (DFO)", 19.0, None, "before-after", 56.0, 100.0, "2023 -> 2025; partly anticipatory")
out = pd.DataFrame(rows); out.to_csv(RES/"r35_delivery_measures.csv", index=False)
json.dump(R, open(RES/"r35_delivery_measures.json", "w"), indent=1); print(out.drop(columns=["measure"]).to_string()); print(json.dumps({k: v for k, v in R.items() if k != "japan_items"}, indent=1))
