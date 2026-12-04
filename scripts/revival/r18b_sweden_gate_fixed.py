"""R18b — DECIDABILITY GATE re-run after review found pre-2017 TED buyers are names, not org nrs (R18 lost most 2012-16
treatment). Treatment from se_treatment.py (org nrs incl. multi-buyer notices + name matching). Placebo: real municipality-level
treatment patterns permuted across all municipalities in the outcome panel (as R19 will do); no real outcome-treatment link.
Ratio = required effect / (1.96 x SD of placebo estimates). Seed 20261204b -> 20261206; 300 draws.
Env: TEDCSV_DIR, KOLADA_DIR. Output: results/revival/r18b_sweden_gate_fixed.json"""
import os, sys, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
sys.path.insert(0, str(Path(__file__).parent)); from se_treatment import kolada_names, ted_awards, coverage
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
TED = os.environ["TEDCSV_DIR"]+"/ted_awards_2012_2023.parquet"; KD = os.environ["KOLADA_DIR"]
mp = pd.read_csv(OUT/"orgnr_kommun_map.csv", dtype=str).dropna(subset=["kod"]); o2k = dict(zip(mp.org, mp.kod)); names = kolada_names(KD)
rng = np.random.default_rng(20261206); R = {"status": "decidability gate only; no outcome-treatment link estimated"}
CAT = {"food": ("(cpv8 like '15%' or cpv8 like '553%' or cpv8 like '555%')", "U07514", 3.0, (2015, 2024)),
       "vehicles": ("cpv8 like '341%'", "U00502", 5.0, (2020, 2024))}
for nm, (cond, kpi, eff, (y0, y1)) in CAT.items():
    y = pd.read_parquet(f"{KD}/{kpi}.parquet"); y = y[y.m.str.match(r"^\d{4}$") & ~y.m.str.startswith("00") & ~y.m.str.endswith("00") & y.yr.between(y0, y1)]
    aw = ted_awards(TED, cond, o2k, names); sby = aw[aw.sb == 1].groupby("m").yr.apply(set).to_dict()
    munis = sorted(y.m.unique()); pat = {m: {t for t in range(y0, y1+1) if any((t-k) in sby.get(m, ()) for k in (1, 2, 3))} for m in munis}
    bs = []
    for _ in range(300):
        a = dict(zip(munis, rng.permutation(munis)))
        dd = y.assign(tr=[int(t in pat[a[m]]) for m, t in zip(y.m, y.yr)]); bs.append(pf.feols("y ~ tr | m + yr", data=dd).coef()["tr"])
    hw = 1.96*np.std(bs); tr_by_year = {t: sum(t in p for p in pat.values()) for t in range(y0, y1+1)}
    R[nm] = {"kpi": kpi, "years": f"{y0}-{y1}", "ever_treated_in_panel": sum(1 for p in pat.values() if p), "treated_by_year": tr_by_year,
             "effect_required": eff, "placebo_half_width": round(float(hw), 3), "ratio": round(eff/hw, 2), "coverage": coverage(aw)}
json.dump(R, open(OUT/"r18b_sweden_gate_fixed.json", "w"), indent=1)
print(json.dumps({k: {kk: v[kk] for kk in v if kk != "coverage"} for k, v in R.items() if k != "status"}, indent=1))
