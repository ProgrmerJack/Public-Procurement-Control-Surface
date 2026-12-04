"""R41 step 2 — effect of PSDS projects on metered heating emissions of the linked DEC buildings (plan:
results/revival/R41_PSDS_DEC_PLAN.md; links: $ZD/uk_nhs/psds/r41_links.csv from r41_psds_dec_link.py).
Panel: English DEC buildings, UPRN x assessment-end year 2014-2026 (latest certificate per UPRN-year).
Treated: linked buildings (first phase) with >= 2 pre and >= 1 post year (gate definition); Phase 3c links (no post
data) are dropped. Controls: never-linked buildings with >= 4 DEC years. Cohort g = post year (2023, 2024, 2026).
Outcomes: log heating_co2 (primary); log total CO2 = heating + electric (key secondary); log electric_co2 (placebo:
should not fall); indicator main heating fuel not gas (mechanism).
Heavy tails: primary uses within-building winsorised log (deviation from building mean clipped at the 1st/99th
percentiles); raw log reported too.
Estimators: TWFE with UPRN and property-type x year FE (CRV1 by recipient/UPRN), Gardner did2s, event study (leads),
Callaway-Sant'Anna in r41c (moderndid venv).
Output: results/revival/r41_psds_dec_effect.json; panel saved to $ZD/uk_nhs/psds/r41_panel.parquet"""
import os, glob, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
cols = ["uprn", "property_type", "main_heating_fuel", "heating_co2", "electric_co2", "or_assessment_end_date", "country", "lodgement_datetime",
        "annual_thermal_fuel_usage", "annual_electrical_fuel_usage", "total_floor_area"]
D = pd.concat([pd.read_csv(f, usecols=cols, low_memory=False) for f in sorted(glob.glob(f"{ZD}/uk_dec/certificates-20*.csv"))])
D = D[(D.country == "England") & D.uprn.notna()].copy()
D["yr"] = pd.to_datetime(D.or_assessment_end_date, errors="coerce").dt.year
D = D[D.yr.between(2014, 2026)].sort_values("lodgement_datetime").drop_duplicates(["uprn", "yr"], keep="last")
D = D[(D.heating_co2 > 0) & (D.electric_co2 > 0)].copy()
L = pd.read_csv(f"{ZD}/uk_nhs/psds/r41_links.csv").sort_values("post_year").drop_duplicates("uprn")
L = L[(L.n_pre >= 2) & (L.n_post >= 1) & (L.phase != "3c")]
linked_any = set(pd.read_csv(f"{ZD}/uk_nhs/psds/r41_links.csv").uprn)
cnt = D.groupby("uprn").yr.count()
ctrl = set(cnt[cnt >= 4].index) - linked_any
D = D[D.uprn.isin(set(L.uprn) | ctrl)].copy()
D["g"] = D.uprn.map(dict(zip(L.uprn, L.post_year))).fillna(0).astype(int)
D["rec"] = D.uprn.map(dict(zip(L.uprn, L.recipient))).fillna(D.uprn.astype(str))
D["post"] = ((D.g > 0) & (D.yr >= D.g)).astype(int)
D["ly"] = np.log(D.heating_co2); D["lt"] = np.log(D.heating_co2 + D.electric_co2); D["le"] = np.log(D.electric_co2)
D["nogas"] = (D.main_heating_fuel.astype(str) != "Natural Gas").astype(int)
# POST-HOC (added after the first run showed DEC converts electricity at a fixed 0.55 kgCO2/kWh in every year 2016-2026,
# median of electric_co2 / metered electric kWh): metered kWh outcomes and CO2 at DESNZ 2025 factors
# (natural gas gross CV 0.18296; UK electricity 0.177 + T&D 0.01853 kgCO2e/kWh; ghg-conversion-factors-2025-flat-format.xlsx).
D["kwh_th"] = D.annual_thermal_fuel_usage*D.total_floor_area; D["kwh_el"] = D.annual_electrical_fuel_usage*D.total_floor_area
D = D[(D.kwh_th > 0) & (D.kwh_el > 0)].copy()
D["lth"] = np.log(D.kwh_th); D["lel"] = np.log(D.kwh_el); D["len"] = np.log(D.kwh_th + D.kwh_el)
D["co2_25"] = D.heating_co2*(0.18296/0.194) + D.kwh_el*(0.177 + 0.01853)/1000; D["lc"] = np.log(D.co2_25)
for v in ["ly", "lt", "le", "lth", "lel", "len", "lc"]:
    dev = D[v] - D.groupby("uprn")[v].transform("mean"); lo, hi = dev.quantile([0.01, 0.99])
    D[v + "_w"] = D[v] - dev + dev.clip(lo, hi)
D["ptype"] = D.property_type.astype(str); D["pt_yr"] = D.ptype + "_" + D.yr.astype(str)
D.to_parquet(f"{ZD}/uk_nhs/psds/r41_panel.parquet")
R = {"treated_buildings": int(D[D.g > 0].uprn.nunique()), "treated_recipients": int(D[D.g > 0].rec.nunique()),
     "control_buildings": int(D[D.g == 0].uprn.nunique()), "cohorts": D[D.g > 0].drop_duplicates("uprn").g.value_counts().to_dict()}
def tw(y, d=D):
    t = pf.feols(f"{y} ~ post | uprn + pt_yr", data=d, vcov={"CRV1": "rec"}).tidy().loc["post"]
    return {"b": round(float(t.Estimate), 4), "se": round(float(t["Std. Error"]), 4), "pct": round(float(np.expm1(t.Estimate))*100, 1)}
for y in ["ly_w", "ly", "lt_w", "lt", "le_w", "nogas", "lth_w", "lel_w", "len_w", "lc_w", "lc"]: R[f"twfe_{y}"] = tw(y)
# did2s (Gardner)
from pyfixest.did.estimation import did2s
for y in ["ly_w", "lc_w", "lel_w"]:
    try:
        f = did2s(D, yname=y, first_stage="~ 0 | uprn + yr", second_stage="~ post", treatment="post", cluster="rec")
        t = f.tidy().loc["post"]; R[f"did2s_{y}"] = {"b": round(float(t.Estimate), 4), "se": round(float(t["Std. Error"]), 4)}
    except Exception as e: R[f"did2s_{y}"] = str(e)[:120]
# event study (binned): rel = yr - g in [-5..+3], ref -1
E = D.copy(); E["rel"] = np.where(E.g > 0, (E.yr - E.g).clip(-5, 3), -99)
for k in range(-5, 4):
    if k == -1: continue
    E[f"e{k + 5}"] = (E.rel == k).astype(int)
ev = " + ".join(f"e{k + 5}" for k in range(-5, 4) if k != -1)
for y in ["ly_w", "lc_w"]:
    t = pf.feols(f"{y} ~ {ev} | uprn + pt_yr", data=E, vcov={"CRV1": "rec"}).tidy()
    R[f"event_{y}"] = {str(int(k[1:]) - 5): [round(float(r.Estimate), 3), round(float(r["Std. Error"]), 3)] for k, r in t.iterrows()}
# median-regression check: building-level change post-pre, treated vs controls matched on property type (descriptive)
D["cut"] = np.where(D.g > 0, D.g, 2023)
pre = D[D.yr < D.cut].groupby("uprn").ly.median(); pst = D[D.yr >= D.cut].groupby("uprn").ly.median()
m = pd.DataFrame({"pre": pre, "post": pst}).dropna(); m["g"] = m.index.map(D.drop_duplicates("uprn").set_index("uprn").g)
m["d"] = m.post - m.pre
R["median_change_treated"] = round(float(m[m.g > 0].d.median()), 3); R["median_change_control_2023"] = round(float(m[m.g == 0].d.median()), 3)
hos = D[D.ptype.str.contains("Hospital", case=False)]
if hos[hos.g > 0].uprn.nunique() >= 20: R["twfe_ly_w_hospitals"] = tw("ly_w", hos); R["twfe_lc_w_hospitals"] = tw("lc_w", hos); R["hospital_treated"] = int(hos[hos.g > 0].uprn.nunique())
json.dump(R, open(OUT/"r41_psds_dec_effect.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
