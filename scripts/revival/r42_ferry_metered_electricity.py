"""R42 (Lead B) — measured check of the Norwegian ferry result: does metered municipal electricity rise when an
electrified ferry contract starts? Pre-specified 2026-12-04 before the outcome was opened (gate: ratio ~2.2-3.6 for
electrified municipalities, ~1.1-1.8 ITT; research_notes/Lead B measured ferry outcome/notes.md).
Data: SSB table 10314, net electricity consumption (GWh) by municipality and consumer group, 2010-2023 (all code
vintages), downloaded to $NOE/t10314.csv. SSB KLASS classification 131 code changes 2010-2025 ($NOE/klass_changes.json).
Units: municipality codes linked by any change are merged into one stable unit (connected components of the change
graph), so splits and mergers do not create breaks; values are summed per unit and year.
Treatment (same as R30): electrified connections (vessel in Sjøfartsdirektoratet register with electricity as energy or
battery = yes, 2024 AIS snapshot) with contract start 2017-2023; unit treated from the first start year. ITT: any
re-tendered connection start. Sample: units containing at least one of the 357 municipalities with passenger traffic
in the R25 panel (ferry and coastal municipalities). Outcomes:
  primary   log services electricity (group 60-70, "Tjenesteyting mv.");
  secondary log total electricity (00), log industry (10-50, where a grid company's charger may be metered).
Estimators: TWFE (unit + year FE, CRV1 by unit), Callaway-Sant'Anna in the venv (r42 second block), event study
with leads (binned -6..+5). Expected if the ferry effect is real: +0.05 to +0.15 log in services or total for
electrified units, flat leads; a null with half-width < 0.05 says the AIS-modelled effect has no metered counterpart.
Threats: aquaculture shore power (same coastal units, trend), meter-holder classification (services vs industry),
data-centre or industry shocks (heavy tails: winsorised log changes at 1/99 percent).
Output: results/revival/r42_ferry_metered_electricity.json; panel $NOE/r42_panel.parquet"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
NOE = os.environ["NOE"]; NOF = os.environ["NOF_DIR"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
t = pd.read_csv(f"{NOE}/t10314.csv", dtype={"Region": str, "Forbrukargruppe": str}); t["yr"] = t.Tid.astype(int)
ch = json.load(open(f"{NOE}/klass_changes.json"))["codeChanges"]
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for c in ch: union(c["oldCode"], c["newCode"])
t["unit"] = t.Region.map(find)
P = t.pivot_table(index=["unit", "yr"], columns="Forbrukargruppe", values="v", aggfunc="sum").reset_index()
P.columns = ["unit", "yr", "tot", "ind", "svc"]
pm = pd.read_parquet(f"{NOF}/passenger_muni.parquet"); munis = set(pm.m.astype(int).astype(str).str.zfill(4))
units = {find(m) for m in munis}; P = P[P.unit.isin(units)].copy()
# complete 2010-2023 series with positive services and total
ok = P.groupby("unit").apply(lambda z: (z.yr.nunique() == 14) & (z.svc > 0).all() & (z.tot > 0).all(), include_groups=False)
P = P[P.unit.isin(ok[ok].index)].copy()
cm = pd.read_csv(f"{NOF}/conn_muni.csv"); cm["sy"] = pd.to_datetime(cm.start).dt.year; cm["unit"] = cm.m.astype(int).astype(str).str.zfill(4).map(find)
v = pd.read_csv(f"{NOF}/conn_vessels_2024.csv"); v["el"] = (v.energy1.eq("Elektrisitet") | v.battery.eq("Ja")).astype(int)
el = v.groupby("samband").el.max(); cm = cm[cm.samband.isin(el.index) & cm.sy.between(2017, 2023)]
G = {"electrified": cm[cm.samband.map(el) == 1].groupby("unit").sy.min(), "itt": cm.groupby("unit").sy.min()}
for v_ in ["svc", "tot", "ind"]:
    P["l" + v_] = np.log(P[v_].clip(lower=0.01))
    dev = P["l" + v_] - P.groupby("unit")["l" + v_].transform("mean"); lo, hi = dev.quantile([0.01, 0.99])
    P["l" + v_ + "_w"] = P["l" + v_] - dev + dev.clip(lo, hi)
R = {"units": int(P.unit.nunique()), "treated_electrified": int(P.unit.isin(G["electrified"].index).sum()/14),
     "treated_itt": int(P.unit.isin(G["itt"].index).sum()/14)}
for lab, g in G.items():
    d = P.copy(); d["g"] = d.unit.map(g).fillna(0).astype(int); d["post"] = ((d.g > 0) & (d.yr >= d.g)).astype(int)
    if lab == "electrified": d.to_parquet(f"{NOE}/r42_panel.parquet")
    for y in ["lsvc_w", "ltot_w", "lind_w", "lsvc"]:
        tt = pf.feols(f"{y} ~ post | unit + yr", data=d, vcov={"CRV1": "unit"}).tidy().loc["post"]
        R[f"{lab}_{y}"] = {"b": round(float(tt.Estimate), 4), "se": round(float(tt["Std. Error"]), 4)}
    d["rel"] = np.where(d.g > 0, (d.yr - d.g).clip(-6, 5), -99)
    for k in range(-6, 6):
        if k != -1: d[f"e{k + 6}"] = (d.rel == k).astype(int)
    ev = " + ".join(f"e{k + 6}" for k in range(-6, 6) if k != -1)
    for y in ["lsvc_w", "ltot_w"]:
        tt = pf.feols(f"{y} ~ {ev} | unit + yr", data=d, vcov={"CRV1": "unit"}).tidy()
        R[f"event_{lab}_{y}"] = {str(int(k[1:]) - 6): [round(float(r.Estimate), 3), round(float(r["Std. Error"]), 3)] for k, r in tt.iterrows()}
json.dump(R, open(OUT/"r42_ferry_metered_electricity.json", "w"), indent=1); print(json.dumps(R, indent=1))

# ---- Checks (added 2026-12-04 after the first run; labelled as checks, not new outcomes) ----
# (1) placebo: units re-tendered only with NON-electrified connections (should show no rise);
# (2) magnitude in GWh (levels, services) vs ~5 GWh per electric connection (Fjord1 2024 report: 124 GWh / 24 connections);
# (3) randomisation inference: real event dates permuted across units, B = 2,000.
rng = np.random.default_rng(20261205)
d = P.copy(); g_el = G["electrified"]; g_itt = G["itt"]
nonel = g_itt[~g_itt.index.isin(g_el.index)]
dp = d[~d.unit.isin(g_el.index)].copy(); dp["g"] = dp.unit.map(nonel).fillna(0).astype(int); dp["post"] = ((dp.g > 0) & (dp.yr >= dp.g)).astype(int)
for y in ["lsvc_w", "ltot_w"]:
    tt = pf.feols(f"{y} ~ post | unit + yr", data=dp, vcov={"CRV1": "unit"}).tidy().loc["post"]
    R[f"placebo_nonelectrified_{y}"] = {"b": round(float(tt.Estimate), 4), "se": round(float(tt["Std. Error"]), 4), "treated": int(nonel.size)}
d["g"] = d.unit.map(g_el).fillna(0).astype(int); d["post"] = ((d.g > 0) & (d.yr >= d.g)).astype(int)
tt = pf.feols("svc ~ post | unit + yr", data=d, vcov={"CRV1": "unit"}).tidy().loc["post"]
R["level_svc_GWh"] = {"b": round(float(tt.Estimate), 2), "se": round(float(tt["Std. Error"]), 2)}
nconn = cm[cm.samband.map(el) == 1].groupby("unit").samband.nunique()
R["electric_connections_per_treated_unit_mean"] = round(float(nconn.mean()), 2)
units_ = sorted(d.unit.unique()); b0 = R["electrified_lsvc_w"]["b"]; bs = []
for _ in range(2000):
    perm = dict(zip(units_, rng.permutation(units_))); gp = {u: g_el.get(perm[u], 0) for u in units_}
    dd = d.assign(g=d.unit.map(gp)); dd["post"] = ((dd.g > 0) & (dd.yr >= dd.g)).astype(int)
    bs.append(float(pf.feols("lsvc_w ~ post | unit + yr", data=dd).tidy().loc["post"].Estimate))
R["ri_electrified_lsvc_w"] = {"beta": b0, "B": 2000, "p_two_sided": round(float((1 + np.sum(np.abs(bs) >= abs(b0)))/2001), 4)}
json.dump(R, open(OUT/"r42_ferry_metered_electricity.json", "w"), indent=1)
print({k: R[k] for k in R if k.startswith(("placebo", "level", "electric_conn", "ri_"))})
