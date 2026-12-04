"""R30 — Hardening the Norwegian ferry result (after methods research, 2026-12-04).
Same panel and treatment definitions as R25/R27 (corrected inputs).
(1) Randomisation inference with B = 9,999 reassignments of real municipality event patterns (ITT and electrified;
    primary outcome log Miljødirektoratet passenger CO2e), studentised (t-statistic) and unstudentised.
(2) Mechanism decomposition on the MarU car-ferry segment (Passasjer, 400-4,999 GT, non-transit) — MarU assigns an
    assumed electrification factor (20-95%, 95% for vessels registered electric) to a manually compiled battery-vessel
    list, so emissions are partly modelled. Outcomes: log total energy demand (sum_kwh, AIS propeller-law energy, does not
    depend on the electrification assumption), battery share of energy (sum_kwh_battery / sum_kwh), log CO2e.
    If the emissions effect is delivered through electrification, energy demand should not fall and the battery share
    should rise.
(3) Electrification-factor sensitivity: emission reduction from electrified vessels is proportional to the assumed
    factor; implied ITT on the car-ferry segment rescaled to factors 0.70 and 1.00 relative to 0.95.
(4) Heterogeneity by support regime (Enova infrastructure support closed 1 Oct 2021): cohorts with contract start
    <= 2021 vs >= 2022 (labelled heterogeneity, not a causal decomposition; estimand = requirement plus available
    support).
Also writes the primary panel to $NOF_DIR/r30_panel_mdir.parquet for the Callaway-Sant'Anna run (r30b, moderndid).
Output: results/revival/r30_ferry_hardening.json"""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
D = os.environ["NOF_DIR"]; MARU = os.environ["MARU_DIR"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
rng = np.random.default_rng(20261204)
p = pd.read_parquet(f"{D}/passenger_muni.parquet"); p["m"] = p.m.astype(int); p = p[p.yr.between(2016, 2024)]
g = p.groupby("m").y; keep = (g.min() > 10) & (g.count() == p.yr.nunique())
prim = p[p.m.isin(keep[keep].index)].assign(ly=lambda d: np.log(d.y))
cm = pd.read_csv(f"{D}/conn_muni.csv"); cm["m"] = cm.m.astype(int); cm["sy"] = pd.to_datetime(cm.start).dt.year
v = pd.read_csv(f"{D}/conn_vessels_2024.csv"); v["electric"] = (v.energy1.eq("Elektrisitet") | v.battery.eq("Ja")).astype(int)
elec = v.groupby("samband").electric.max()
cm = cm[cm.samband.isin(elec.index) & cm.sy.between(2017, 2024)].assign(electrified=lambda d: d.samband.map(elec))
EV = {"itt": cm.groupby("m").sy.min(), "electrified": cm[cm.electrified == 1].groupby("m").sy.min()}
def assign(y, ev, perm=None):
    munis = sorted(y.m.unique()); src = perm or {m: m for m in munis}
    e = {m: ev.get(src[m], np.nan) for m in munis}
    return y.assign(post=[int(not np.isnan(e[m]) and t >= e[m]) for m, t in zip(y.m, y.yr)])
def fit(d, yv="ly"):
    f = pf.feols(f"{yv} ~ post | m + yr", data=d, vcov={"CRV1": "m"}); t = f.tidy().loc["post"]
    return float(t.Estimate), float(t["Std. Error"])
R = {}
# (1) randomisation inference, B = 9,999
for lab, ev in EV.items():
    d = assign(prim, ev); b, se = fit(d); munis = sorted(prim.m.unique()); bs, ts = [], []
    for _ in range(9999):
        bb, ss = fit(assign(prim, ev, dict(zip(munis, rng.permutation(munis))))); bs.append(bb); ts.append(bb/ss)
    bs, ts = np.array(bs), np.array(ts)
    R[f"ri_{lab}"] = {"beta": round(b, 4), "se_crv1": round(se, 4), "B": 9999,
                      "p_unstudentised": round(float((1+np.sum(np.abs(bs) >= abs(b)))/10000), 5),
                      "p_studentised": round(float((1+np.sum(np.abs(ts) >= abs(b/se)))/10000), 5)}
d = assign(prim, EV["itt"]); d["g"] = d.m.map(EV["itt"]).fillna(0).astype(int); d.to_parquet(f"{D}/r30_panel_mdir.parquet")
# (2) MarU mechanism decomposition
mu = pd.read_parquet(f"{MARU}/maru_muni_year.parquet")
mu = mu[(mu.vessel_type == "Passasjer") & (mu.municipality_voyage_type != "Transit") & mu.gt_group.isin(["gt2, 400-999", "gt3, 1000-2999", "gt4, 3000-4999"])]
mu = mu.groupby(["municipality_name", "year"])[["sum_kwh", "sum_kwh_battery", "sum_co2e_tonnes"]].sum().reset_index()
mu["m"] = pd.to_numeric(mu.municipality_name.str.extract(r"\((\d{4})\)")[0], errors="coerce")
mu = mu.dropna(subset=["m"]).astype({"m": int}).rename(columns={"year": "yr"})
gg = mu.groupby("m"); ok = (gg.sum_co2e_tonnes.min() > 10) & (gg.yr.count() == mu.yr.nunique())
mu = mu[mu.m.isin(ok[ok].index)].copy()
mu["lkwh"] = np.log(mu.sum_kwh); mu["bshare"] = mu.sum_kwh_battery/mu.sum_kwh*100; mu["lco2"] = np.log(mu.sum_co2e_tonnes)
dec = {}
for lab, ev in EV.items():
    dm = assign(mu, ev); dec[lab] = {}
    for yv in ["lkwh", "bshare", "lco2"]:
        b, se = fit(dm, yv); dec[lab][yv] = {"beta": round(b, 4), "se": round(se, 4)}
    dec[lab]["pre_mean_battery_share_treated"] = round(float(dm[(dm.post == 0) & dm.m.isin(ev.index)].bshare.mean()), 2)
R["maru_decomposition"] = dec; R["maru_decomposition"]["units"] = "lkwh, lco2: log points; bshare: percentage points"
# (3) electrification-factor sensitivity (car-ferry segment ITT)
b95 = dec["itt"]["lco2"]["beta"]; pct95 = np.expm1(b95)
R["factor_sensitivity_itt_car_ferry"] = {f"factor_{f:.2f}": round(float(pct95*f/0.95)*100, 1) for f in [0.70, 0.80, 0.95, 1.00]}
R["factor_sensitivity_itt_car_ferry"]["note"] = "percent change in car-ferry-segment CO2e, linear rescaling of the electrified share's abatement"
# (4) support-regime heterogeneity
het = {}
for lab, cond in [("cohorts_le_2021", lambda s: s <= 2021), ("cohorts_ge_2022", lambda s: s >= 2022)]:
    ev = EV["itt"][cond(EV["itt"])]; other = EV["itt"][~cond(EV["itt"])]
    dd = assign(prim[~prim.m.isin(other.index)], ev)   # drop the other cohorts from the comparison
    b, se = fit(dd); het[lab] = {"treated": int(len(ev)), "beta": round(b, 4), "se": round(se, 4)}
R["support_regime_heterogeneity_itt"] = het
json.dump(R, open(OUT/"r30_ferry_hardening.json", "w"), indent=1); print(json.dumps(R, indent=1))
