"""R38 — Unit-level test inside two instruments: does delivered change track headroom?
Units:
  (A) California ICT: large CA transit agencies (>100 buses; 25% ZEB purchase requirement from 2023) vs comparison
      agencies (>100 buses) in states with no ZEB purchase statute (excl. CA, NJ, MD, CT, MA, IL, NY). NTD 2025 inventory,
      manufacture year as the acquisition year.
  (B) EU Clean Vehicles Directive buses: 27 member states (country ZE minimum = half the clean-bus target, 12-22.5%)
      vs non-EU European countries (no CVD). Eurostat road_eqr_busmot (coaches included).
Per unit: baseline b = required-quantity share in the pre window (ICT: MY2020-22; CVD: 2019-20), post p = first three
years after application (ICT: MY2023-25; CVD: 2022-24), change d = p - b; headroom h = target - b (pp; negative = slack).
Comparison units get the same target as a placebo (ICT 25%; CVD the EU median ZE minimum, 22.5%), so their slope of d
on h measures mean reversion plus common trends at the same headroom.
Estimand: the treated-minus-comparison difference in the slope of d on h (weighted by units bought in the post window),
plus treated-minus-comparison change for slack units (h <= 0) and for binding units (h > 0). Full compliance would
put treated binding units on d = h. HC1 standard errors; units with fewer than 5 acquisitions in either window dropped.
Output: results/revival/r38_unit_headroom.{json,csv}"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; ZD = os.environ["ZD"]
R, units = {}, []
# (A) ICT
b = pd.read_parquet(f"{ZD}/ntd/buses2025.parquet"); b["ze"] = b["Fuel Type"].isin(["Electric Battery", "Hydrogen"]).astype(int)
fleet = b.groupby("k").n.sum(); big = set(fleet[fleet > 100].index); st = b.drop_duplicates("k").set_index("k").state
nm = b.drop_duplicates("k").set_index("k")["Agency Name"]
EXCL = {"CA", "NJ", "MD", "CT", "MA", "IL", "NY"}
def win(z, y0, y1):
    s = z[z.yr.between(y0, y1)]; return s.n.sum(), (100*(s.n*s.ze).sum()/s.n.sum() if s.n.sum() else np.nan)
for k in big:
    if st[k] != "CA" and st[k] in EXCL: continue
    z = b[b.k == k]; n0, s0 = win(z, 2020, 2022); n1, s1 = win(z, 2023, 2025)
    if n0 < 5 or n1 < 5: continue
    units.append({"instrument": "ICT", "unit": nm[k], "treated": int(st[k] == "CA"), "b": s0, "p": s1, "n_post": n1, "target": 25.0})
# (B) CVD
t = pd.read_csv(f"{ZD}/second_case/eu_cvd_buses/road_eqr_busmot.tsv", sep="\t"); c0 = t.columns[0]
t[["freq", "unit", "nrg", "geo"]] = t[c0].str.split(",", expand=True)
t = t.drop(columns=c0).melt(id_vars=["freq", "unit", "nrg", "geo"], var_name="yr", value_name="v")
t["yr"] = t.yr.str.strip().astype(int); t["v"] = pd.to_numeric(t.v.astype(str).str.extract(r"([\d.]+)")[0], errors="coerce")
p = t.pivot_table(index=["geo", "yr"], columns="nrg", values="v").reset_index()
p["zen"] = p.ELC.fillna(0) + p.HYD_FCELL.fillna(0)
tg = pd.read_csv(f"{ZD}/slack/cvd_eafo_slack.csv")
iso = {"HRV": "HR", "CYP": "CY", "EST": "EE", "GRC": "EL", "MLT": "MT", "SVK": "SK", "IRL": "IE", "HUN": "HU", "CZE": "CZ", "ITA": "IT", "AUT": "AT",
       "BEL": "BE", "ESP": "ES", "POL": "PL", "BGR": "BG", "LTU": "LT", "SVN": "SI", "FRA": "FR", "ROU": "RO", "PRT": "PT", "DEU": "DE", "DNK": "DK",
       "LVA": "LV", "FIN": "FI", "SWE": "SE", "LUX": "LU", "NLD": "NL"}
target = dict(zip(tg.country.map(iso), tg.ze_target)); placebo_t = float(np.median(tg.ze_target))
NONEU = ["CH", "NO", "IS", "UK", "TR", "RS", "MK", "AL", "BA", "ME", "MD", "UA", "GE", "XK", "LI"]
R["cvd_comparison_note"] = "UK excluded: 2019-20 ZE registrations recorded as 0 after 1.9% in 2018 (series break)"
for g in list(target) + [x for x in NONEU if x not in ("UK", "LI")]:
    z = p[p.geo == g].set_index("yr")
    def w(yrs):
        s = z.loc[z.index.intersection(yrs)]; n = s.TOTAL.sum(); return n, (100*s.zen.sum()/n if n else np.nan)
    n0, s0 = w([2019, 2020]); n1, s1 = w([2022, 2023, 2024])
    if n0 < 5 or n1 < 5 or np.isnan(s0) or np.isnan(s1): continue
    units.append({"instrument": "CVD", "unit": g, "treated": int(g in target), "b": s0, "p": s1, "n_post": n1, "target": target.get(g, placebo_t)})
u = pd.DataFrame(units); u["d"] = u.p - u.b; u["h"] = u.target - u.b; u["slack"] = (u.h <= 0).astype(int)
u.to_csv(RES/"r38_unit_headroom.csv", index=False)
for ins in ["ICT", "CVD"]:
    s = u[u.instrument == ins].copy(); s["th"] = s.treated*s.h
    f = pf.feols("d ~ h + treated + th", data=s, weights="n_post", vcov="hetero").tidy()
    out = {"n_treated": int(s.treated.sum()), "n_comparison": int((1-s.treated).sum()),
           "n_treated_slack": int(((s.treated == 1) & (s.slack == 1)).sum()), "n_treated_binding": int(((s.treated == 1) & (s.slack == 0)).sum()),
           "slope_comparison": round(float(f.loc["h"].Estimate), 3), "slope_comparison_se": round(float(f.loc["h"]["Std. Error"]), 3),
           "slope_difference_treated_minus_comparison": round(float(f.loc["th"].Estimate), 3), "slope_difference_se": round(float(f.loc["th"]["Std. Error"]), 3)}
    for lab, cond in [("slack", s.h <= 0), ("binding", s.h > 0)]:
        ss = s[cond]
        if ss.treated.sum() >= 2 and (1-ss.treated).sum() >= 2:
            g = pf.feols("d ~ treated + h", data=ss, weights="n_post", vcov="hetero").tidy().loc["treated"]
            out[f"{lab}_treated_minus_comparison_pp"] = round(float(g.Estimate), 2); out[f"{lab}_se"] = round(float(g["Std. Error"]), 2)
        tr = ss[ss.treated == 1]
        if len(tr): out[f"{lab}_treated_mean_change_pp"] = round(float(np.average(tr.d, weights=tr.n_post)), 2); out[f"{lab}_treated_mean_headroom_pp"] = round(float(np.average(tr.h, weights=tr.n_post)), 2)
    R[ins] = out
json.dump(R, open(RES/"r38_unit_headroom.json", "w"), indent=1); print(json.dumps(R, indent=1))
print(u.groupby(["instrument", "treated", "slack"]).size())
