"""R8 (EXPLORATORY, not pre-registered) — do green award criteria select greener (SBTi-validated) winners, and only
where there is competition? eForms 2024-25 single-lot awards; winner names matched to the SBTi target registry
(Data/external/sbti_companies.csv) with the repo's name normaliser. Env: EFORMS_DIR. Output results/revival/r8_*.json"""
import os, sys, json, glob, warnings, importlib.util
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; EF = os.environ.get("EFORMS_DIR", "eforms_api")
spec = importlib.util.spec_from_file_location("g2", ROOT/"scripts"/"eforms_competition"/"g2_match_greenness.py"); g2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g2)
sb = pd.read_csv(ROOT/"Data"/"external"/"sbti_companies.csv")
keys = {g2.norm(v) for v in sb.company_name.dropna().unique() if len(g2.norm(v)) >= 4}
win = {}
for fn in sorted(glob.glob(f"{EF}/*.jsonl")):
    for line in open(fn):
        x = json.loads(line); wn = x.get("winner-name")
        if wn: win[x["publication-number"]] = [n for v in wn.values() for n in v] if isinstance(wn, dict) else wn
d = pd.read_parquet(f"{EF}/eforms_can.parquet"); d = d[(~d.multi) & d.n_tenders_min.between(1, 200)].copy()
d["wn"] = d.pub.map(win); d = d[d.wn.notna()]
d["y"] = d.wn.map(lambda L: int(any(g2.norm(n) in keys for n in L)))
d["sb"] = (d.n_tenders_min == 1).astype(int); d["g"] = d.green.astype(int); d["high"] = (d.ci > 0.4).astype(int)
d["buyer"] = d.buyer_id.fillna(d.buyer_name); d["ccp"] = d.country+"_"+d.cpv2.astype(str)+"_"+d.proc.fillna("na")
d["vb"] = pd.qcut(np.log(d.est_value.clip(lower=1e3)), 10, labels=False, duplicates="drop").fillna(-1).astype(int)
FE = "ccp + date + vb + buyer"
def tid(m): return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4)} for i, r in m.tidy().iterrows()} | {"N": int(m._N)}
R = {"status": "exploratory (not pre-registered)", "N": len(d), "sbti_registry_names": len(keys), "base_rate": round(d.y.mean(), 5),
     "raw": d.groupby(["g", "sb"]).y.mean().round(5).rename(lambda t: str(t)).to_dict() if False else {f"green={a},single_bid={b}": round(v, 5) for (a, b), v in d.groupby(["g", "sb"]).y.mean().items()},
     "green": tid(pf.feols(f"y ~ g | {FE}", data=d, vcov={"CRV1": "buyer"})),
     "green_x_single_bid": tid(pf.feols(f"y ~ g + sb + g:sb | {FE}", data=d, vcov={"CRV1": "buyer"})),
     "green_contested_only": tid(pf.feols(f"y ~ g | {FE}", data=d[d.sb == 0], vcov={"CRV1": "buyer"})),
     "green_single_bid_only": tid(pf.feols(f"y ~ g | {FE}", data=d[d.sb == 1], vcov={"CRV1": "buyer"})),
     "green_x_high_carbon": tid(pf.feols(f"y ~ g + g:high | {FE}", data=d, vcov={"CRV1": "buyer"}))}
R["loco_contested_only"] = {c: tid(pf.feols(f"y ~ g | {FE}", data=d[(d.sb == 0) & (d.country != c)], vcov={"CRV1": "buyer"}))["g"]
                            for c in d.country.value_counts().head(6).index}
rng = np.random.default_rng(5); b0 = R["green_x_single_bid"]["g:sb"]["b"]; perm = []
for _ in range(200):
    dd = d.assign(g=d.groupby("ccp").g.transform(lambda s: rng.permutation(s.values)))
    perm.append(pf.feols(f"y ~ g + sb + g:sb | {FE}", data=dd).coef()["g:sb"])
perm = np.array(perm); R["placebo_interaction"] = {"null_sd": round(float(perm.std()), 5), "p_two_sided": round(float(np.mean(np.abs(perm) >= abs(b0))), 4)}
R["fe_ladder"] = {}
for nm, sub in [("contested", d[d.sb == 0]), ("single_bid", d[d.sb == 1])]:
    R["fe_ladder"][nm] = {k: tid(pf.feols(f, data=sub, vcov={"CRV1": "buyer"}))["g"] for k, f in
        [("raw", "y ~ g"), ("country", "y ~ g | country"), ("market", "y ~ g | ccp + date"), ("market+value", "y ~ g | ccp + date + vb"), ("buyer", f"y ~ g | {FE}")]}
json.dump(R, open(OUT/"r8_green_criteria_select_greener.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str)[:5000])
