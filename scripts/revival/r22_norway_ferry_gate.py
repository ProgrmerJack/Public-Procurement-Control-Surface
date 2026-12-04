"""R22 — DECIDABILITY GATE (no real outcome-treatment link): Norwegian ferry re-tendering under the post-2015 low/zero-emission
regime -> municipal passenger-ship emissions (Miljødirektoratet municipal accounts, 'Passasjer', AIS-based, 2016-2024).
Treatment pattern per municipality: first year >= 2017 in which a ferry connection touching the municipality started its
current contract (Statens vegvesen market overview per 1 Jan 2026). Placebo: real event patterns permuted across municipalities
with passenger emissions (no real link). Ratio = |required effect| / (1.96 x SD of placebo estimates). Seed 20261204; 300 draws.
Inputs: $NOF_DIR/passenger_muni.parquet (m, name, yr, y), $NOF_DIR/conn_muni.csv (samband, start, m).
Output: results/revival/r22_norway_ferry_gate.json"""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
D = os.environ["NOF_DIR"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
p = pd.read_parquet(f"{D}/passenger_muni.parquet"); p["m"] = p.m.astype(int)
p = p[p.yr.between(2016, 2024)]
keep = p.groupby("m").y.min() > 10                      # municipalities with passenger traffic every year
y = p[p.m.isin(keep[keep].index)].assign(ly=lambda d: np.log(d.y))
c = pd.read_csv(f"{D}/conn_muni.csv"); c["m"] = c.m.astype(int); c["sy"] = pd.to_datetime(c.start).dt.year
ev = c[c.sy.between(2017, 2024)].groupby("m").sy.min()
ferry_only = os.environ.get("FERRY_ONLY") == "1"   # variant: panel restricted to municipalities served by any ferry connection
if ferry_only: y = y[y.m.isin(set(c.m))]
munis = sorted(y.m.unique()); pat = {m: ev.get(m, None) for m in munis}
treated = sum(v is not None for v in pat.values())
rng = np.random.default_rng(20261204); bs = []
for _ in range(300):
    a = dict(zip(munis, rng.permutation(munis)))
    dd = y.assign(tr=[int(pat[a[m]] is not None and t >= pat[a[m]]) for m, t in zip(y.m, y.yr)])
    bs.append(pf.feols("ly ~ tr | m + yr", data=dd).coef()["tr"])
hw = 1.96*np.std(bs)
R = {"status": "gate only; no real link", "panel": "ferry municipalities only" if ferry_only else "all municipalities with passenger traffic", "munis_in_panel": len(munis), "treated_munis": treated,
     "event_years": {int(k): int(v) for k, v in pd.Series([v for v in pat.values() if v]).value_counts().sort_index().items()},
     "resid_sd_log": round(float(np.std(pf.feols("ly ~ 1 | m + yr", data=y).resid())), 3),
     "placebo_half_width_log": round(float(hw), 3),
     "ratio_at_-15pct": round(abs(np.log(0.85))/hw, 2), "ratio_at_-30pct": round(abs(np.log(0.70))/hw, 2)}
json.dump(R, open(OUT/("r22_norway_ferry_gate" + ("_ferryonly" if ferry_only else "") + ".json"), "w"), indent=1); print(json.dumps(R, indent=1))
