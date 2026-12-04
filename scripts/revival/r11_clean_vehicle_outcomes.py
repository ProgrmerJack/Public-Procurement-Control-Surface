"""R11 analysis — delivered environmental outcome: share of clean / zero-emission vehicles actually procured (Clean Vehicles
Directive reporting fields OPT-155/156 in eForms award notices, 2024-01..2026-11), and price per vehicle, vs competition and
green criteria. Env: CVD_DIR. Output results/revival/r11_clean_vehicle_outcomes.json"""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; CV = os.environ.get("CVD_DIR", "cvd")
rows = []; val = {}
for line in open(f"{CV}/cvd_notices.jsonl"):
    x = json.loads(line)
    v = x.get("BT-720-Tender") or x.get("BT-710-LotResult")
    if v and len(v) == 1:
        try: val[x["publication-number"]] = float(v[0])
        except ValueError: pass
    if not str(x.get("notice-type", "")).startswith("can"): continue
    t = x.get("OPT-155-LotResult") or []; v = x.get("OPT-156-LotResult") or []
    if len(t) != len(v) or not t: continue
    s_ = lambda k: sum(float(b) for a, b in zip(t, v) if a == k)
    res = x.get("BT-13713-LotResult") or []; ty = x.get("BT-760-LotResult") or []; tv = x.get("BT-759-LotResult") or []
    tend = [int(float(b)) for a, b in zip(ty, tv) if a == "tenders"] or [int(float(b)) for a, b in zip(ty, tv) if a == "t-esubm"]
    strat = set(x.get("BT-06-Lot") or []); g = ("env-imp" in strat) or bool(set(x.get("BT-774-Lot") or [])-{"none"}) or bool(set(x.get("BT-805-Lot") or [])-{"none"})
    cpv = (x.get("BT-262-Lot") or x.get("classification-cpv") or [""])[0]
    try: est = float((x.get("BT-27-Lot") or [None])[0])
    except (TypeError, ValueError): est = np.nan
    rows.append(dict(pub=x["publication-number"], date=str(x.get("dispatch-date", ""))[:7], country=(x.get("organisation-country-buyer") or [None])[0],
        buyer=(x.get("buyer-identifier") or [None])[0] or json.dumps(x.get("buyer-name")), ctype=(x.get("BT-735-LotResult") or x.get("BT-735-Lot") or ["na"])[0],
        cpv5=cpv[:5], nres=len(set(res)) if res else 1, tot=s_("vehicles"), clean=s_("vehicles-clean"), zev=s_("vehicles-zero-emission"),
        tenders=min(tend) if tend else np.nan, green=int(g), est=est))
d = pd.DataFrame(rows); d = d[(d.tot > 0) & (d.clean <= d.tot) & (d.zev <= d.tot) & d.tenders.notna()].copy()
d["zsh"] = d.zev/d.tot; d["csh"] = d.clean/d.tot; d["sb"] = (d.tenders == 1).astype(int); d["contested"] = 1-d.sb; d["lnt"] = np.log(d.tenders)
d["yr"] = d.date.str[:4]; d["cc"] = d.country+"_"+d.ctype; d["vb"] = pd.qcut(np.log(d.est.clip(lower=1e3)), 5, labels=False, duplicates="drop").fillna(-1).astype(int)
d["lnveh"] = np.log(d.tot); s = d[d.nres == 1]
def tid(m): return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4)} for i, r in m.tidy().iterrows()} | {"N": int(m._N)}
FE = "cc + cpv5 + yr + vb"
R = {"n_notices": len(d), "n_single_result": len(s), "mean_zev_share_notice": round(s.zsh.mean(), 4), "mean_clean_share_notice": round(s.csh.mean(), 4),
     "raw_by_green_sb": {f"green={a},single_bid={b}": {"n": int(len(e)), "zev_share": round(e.zsh.mean(), 4), "clean_share": round(e.csh.mean(), 4)} for (a, b), e in s.groupby(["green", "sb"])}}
for y in ["zsh", "csh"]:
    R[y] = {"contested": tid(pf.feols(f"{y} ~ contested + lnveh | {FE}", data=s, vcov={"CRV1": "buyer"})),
            "log_tenders": tid(pf.feols(f"{y} ~ lnt + lnveh | {FE}", data=s, vcov={"CRV1": "buyer"})),
            "contested_buyerFE": tid(pf.feols(f"{y} ~ contested + lnveh | {FE} + buyer", data=s, vcov={"CRV1": "buyer"})),
            "green_x_contested": tid(pf.feols(f"{y} ~ green*contested + lnveh | {FE}", data=s, vcov={"CRV1": "buyer"}))}
p = s[(s.ctype == "veh-acq") & s.tot.between(1, 500)].copy(); p["awd"] = p.pub.map(val); p = p[p.awd >= 1e4]; p["upv"] = np.log(p.awd/p.tot)
R["price_per_vehicle"] = {"N": len(p), "median_eur": round(float(np.exp(p.upv.median()))),
                          "sb": tid(pf.feols("upv ~ sb + zsh + lnveh | country + cpv5 + yr + vb", data=p, vcov={"CRV1": "country"}))}
json.dump(R, open(OUT/"r11_clean_vehicle_outcomes.json", "w"), indent=1, default=float); print(json.dumps(R, indent=1, default=float)[:3000])
