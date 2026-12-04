"""R18 — DECIDABILITY GATE (not an analysis): Swedish municipal delivered outcomes (Kolada) x competition in the municipality's
own TED tenders. Noise from Kolada series; honest half-width by placebo simulation that assigns REAL TED single-bid treatment
patterns (municipal org nr 212000xxxx; treat_t = any single-bid award in t-3..t-1) to RANDOM municipalities (no real
outcome-treatment link is used). Ratio = required effect / (1.96 x SD of placebo estimates). Seed 20261204; 300 draws.
Env: TEDCSV_DIR, KOLADA_DIR (U07514.json, U00502.json, U07488.json from https://api.kolada.se/v3/data/kpi/{kpi}/year/2008,...,2026).
Output: results/revival/r18_sweden_gate.json"""
import os, json, platform, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
TED = os.environ["TEDCSV_DIR"]+"/ted_awards_2012_2023.parquet"; KD = os.environ["KOLADA_DIR"]
rng = np.random.default_rng(20261204); R = {"status": "decidability gate only; no outcome-treatment link estimated", "noise": {}, "gate": {}}
def load(k):
    rows = [(r["municipality"], r["period"], v["value"]) for r in json.load(open(f"{KD}/{k}.json")) for v in r["values"]
            if v.get("gender") == "T" and v.get("value") is not None]
    d = pd.DataFrame(rows, columns=["m", "yr", "y"]).drop_duplicates(["m", "yr"])
    return d[d.m.str.match(r"^\d{4}$") & ~d.m.str.endswith("00")]
CAT = {"food": ("(cpv8 like '15%' or cpv8 like '553%' or cpv8 like '555%')", "U07514", 3.0, (2015, 2024)),
       "vehicles": ("cpv8 like '341%'", "U00502", 5.0, (2020, 2024)),
       "waste": ("(cpv8 like '90511%' or cpv8 like '90512%' or cpv8 like '90513%' or cpv8 like '9050%')", "U07488", 5.0, (2015, 2024))}
for nm, (cond, kpi, eff, (y0, y1)) in CAT.items():
    d = load(kpi); d["dy"] = d.sort_values("yr").groupby("m").y.diff()
    R["noise"][kpi] = {"years": f"{d.yr.min()}-{d.yr.max()}", "n_munis": int(d.m.nunique()), "mean": round(d.y.mean(), 2), "sd_cross": round(d.y.std(), 2),
                       "sd_yoy": round(d.dy.std(), 2), "sd_resid_FE": round(float(np.std(pf.feols("y ~ 1 | m + yr", data=d).resid())), 2)}
    t = duckdb.sql(f"""select regexp_replace(coalesce(buyer,''),'[^0-9]','','g') org, "year" yr, max((n_offers=1)::int) sb from '{TED}'
        where country='SE' and n_offers between 1 and 200 and {cond}
        and regexp_matches(regexp_replace(coalesce(buyer,''),'[^0-9]','','g'),'^212000[0-9]{{4}}$') group by 1,2""").df()
    sby = t[t.sb == 1].groupby("org").yr.apply(set).to_dict(); orgs = sorted(t.org.unique())
    y = d[d.yr.between(y0, y1)].copy(); munis = sorted(y.m.unique())
    pats = [{yy for yy in range(y0, y1+1) if any((yy-k) in sby.get(o, set()) for k in (1, 2, 3))} for o in orgs]
    bs, rej = [], 0
    for _ in range(300):
        mp = dict(zip(rng.choice(munis, len(pats), replace=False), pats))
        dd = y.assign(tr=[int(yy in mp.get(m, set())) for m, yy in zip(y.m, y.yr)])
        r = pf.feols("y ~ tr | m + yr", data=dd, vcov={"CRV1": "m"}).tidy().loc["tr"]; bs.append(r.Estimate); rej += abs(r.Estimate/r["Std. Error"]) > 1.96
    hw = 1.96*np.std(bs)
    R["gate"][nm] = {"kpi": kpi, "outcome_years": f"{y0}-{y1}", "municipal_orgs_in_TED": len(orgs), "ever_treated": sum(1 for p in pats if p),
                     "switchers": sum(1 for p in pats if 0 < len(p) < (y1-y0+1)), "effect_required": eff, "placebo_half_width": round(float(hw), 3),
                     "ratio": round(eff/hw, 2), "crv1_false_rejection": round(rej/300, 3)}
R["versions"] = {"python": platform.python_version(), "pandas": pd.__version__, "pyfixest": pf.__version__, "duckdb": duckdb.__version__}
json.dump(R, open(OUT/"r18_sweden_gate.json", "w"), indent=1); print(json.dumps(R["gate"], indent=1))
