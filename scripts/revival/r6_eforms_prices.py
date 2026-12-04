"""R6 — eForms 2024-25: lowest tender relative to the buyer's estimate, by competition and green criteria (within buyer).
Env: EFORMS_DIR (jsonl + eforms_can.parquet). Output: results/revival/r6_eforms_prices.json"""
import os, json, glob, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; EF = os.environ.get("EFORMS_DIR", "eforms_api")
d = pd.read_parquet(f"{EF}/eforms_can.parquet"); lo = {}
for fn in sorted(glob.glob(f"{EF}/*.jsonl")):
    for line in open(fn):
        x = json.loads(line); v = x.get("BT-710-LotResult")
        if v and len(v) == 1:
            try: lo[x["publication-number"]] = float(v[0])
            except ValueError: pass
d["lowest"] = d.pub.map(lo)
d = d[(~d.multi) & d.n_tenders_min.between(1, 200) & (d.est_value >= 1e4) & (d.lowest >= 1e3)].copy()
d["r"] = np.log(d.lowest/d.est_value); d = d[(d.r.abs() < np.log(5)) & (d.lowest != d.est_value)]
d["sb"] = (d.n_tenders_min == 1).astype(int); d["g"] = d.green.astype(int)
d["buyer"] = d.buyer_id.fillna(d.buyer_name); d["ccp"] = d.country+"_"+d.cpv2.astype(str)+"_"+d.proc.fillna("na")
d["vb"] = pd.qcut(np.log(d.est_value), 20, labels=False, duplicates="drop"); d["nb"] = d.n_tenders_min.clip(upper=10).astype(str)
def tid(m): return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4)} for i, r in m.tidy().iterrows()} | {"N": int(m._N)}
FE = "ccp + date + vb + buyer"
R = {"N": len(d), "median_lowest_to_estimate": round(float(np.exp(d.r.median())), 4),
     "sb": tid(pf.feols(f"r ~ sb | {FE}", data=d, vcov={"CRV1": "buyer"})),
     "green": tid(pf.feols(f"r ~ g | {FE}", data=d, vcov={"CRV1": "buyer"})),
     "green_and_sb": tid(pf.feols(f"r ~ g + sb | {FE}", data=d, vcov={"CRV1": "buyer"})),
     "bidder_count_profile": tid(pf.feols(f"r ~ C(nb) | {FE}", data=d, vcov={"CRV1": "buyer"}))}
json.dump(R, open(OUT/"r6_eforms_prices.json", "w"), indent=1); print(json.dumps(R, indent=1)[:2500])
