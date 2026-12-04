"""R12 — pre-registered held-out replication on 2026 eForms (plan: results/revival/R12_REPLICATION_PLAN_2026.md, committed
before the 2026 fetch). H1 green -> single bid; H2 green x competition -> greener (SBTi) winner; H3 single-bid price premium.
Secondary (pre-specified): any-registry winner (SBTi u EMAS u Ecolabel u EU ETS). Exploratory (added after plan, flagged):
green-only registries (SBTi u EMAS u Ecolabel) - EU ETS marks emitters, not green firms.
Env: EFORMS_DIR (2026 jsonl + eforms_can.parquet from r2_parse_eforms.py), REGISTRY (green_suppliers.csv). Output r12_replication_2026.json"""
import os, re, json, glob, warnings, importlib.util
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
from scipy import stats
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; EF = os.environ.get("EFORMS_DIR"); REG = os.environ.get("REGISTRY")
spec = importlib.util.spec_from_file_location("g2", ROOT/"scripts"/"eforms_competition"/"g2_match_greenness.py"); g2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g2)
EEA = {"AUT","BEL","BGR","HRV","CYP","CZE","DNK","EST","FIN","FRA","DEU","GRC","HUN","IRL","ITA","LVA","LTU","LUX","MLT","NLD","POL","PRT","ROU","SVK","SVN","ESP","SWE","NOR","ISL","LIE"}
d = pd.read_parquet(f"{EF}/eforms_can.parquet"); d = d[(~d.multi) & d.n_tenders_min.between(1, 200) & d.country.isin(EEA)].copy()
win, low = {}, {}
for fn in sorted(glob.glob(f"{EF}/*.jsonl")):
    for line in open(fn):
        x = json.loads(line); wn = x.get("winner-name"); v = x.get("BT-710-LotResult")
        if wn: win[x["publication-number"]] = [n for vv in wn.values() for n in vv] if isinstance(wn, dict) else wn
        if v and len(v) == 1:
            try: low[x["publication-number"]] = float(v[0])
            except ValueError: pass
d["sb"] = (d.n_tenders_min == 1).astype(int); d["g"] = d.green.astype(int)
d["buyer"] = d.buyer_id.fillna(d.buyer_name).fillna("na"); d["ccp"] = d.country+"_"+d.cpv2.astype(str)+"_"+d.proc.fillna("na")
d["vb"] = pd.qcut(np.log(d.est_value.clip(lower=1e3)), 10, labels=False, duplicates="drop").fillna(-1).astype(int)
FE = "ccp + date + vb + buyer"
def tid(m): return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4), "ci": [round(r["2.5%"], 5), round(r["97.5%"], 5)]} for i, r in m.tidy().iterrows()} | {"N": int(m._N)}
R = {"N_single_lot_EEA": len(d), "months": sorted(d.date.unique().tolist())}
h1 = tid(pf.feols(f"sb ~ g | {FE}", data=d, vcov={"CRV1": "buyer"}))
R["H1"] = {"est": h1, "confirmed": bool(h1["g"]["ci"][1] < 0.01)}
sbk = {g2.norm(v) for v in pd.read_csv(ROOT/"Data"/"external"/"sbti_companies.csv").company_name.dropna().unique() if len(g2.norm(v)) >= 4}
reg = pd.read_csv(REG, usecols=["signal", "name_norm"])
anyk = set(reg.name_norm.dropna()) | sbk; greenk = set(reg[reg.signal.isin(["SBTi", "EMAS", "EU_Ecolabel"])].name_norm.dropna()) | sbk
d["wn"] = d.pub.map(win); d = d[d.wn.notna()].copy()
for col, keys in [("y_sbti", sbk), ("y_any", anyk), ("y_greenonly", greenk)]:
    d[col] = d.wn.map(lambda L: int(any(g2.norm(n) in keys for n in L)))
def h2(y):
    m = pf.feols(f"{y} ~ g + sb + g:sb | {FE}", data=d, vcov={"CRV1": "buyer"}); t = m.tidy()
    b, se = t.loc["g", "Estimate"], t.loc["g", "Std. Error"]; bi, sei = t.loc["g:sb", "Estimate"], t.loc["g:sb", "Std. Error"]
    return {"est": tid(m), "base_rate": round(float(d[y].mean()), 5), "p_one_sided_green_contested": round(float(1-stats.norm.cdf(b/se)), 4),
            "p_one_sided_interaction_negative": round(float(stats.norm.cdf(bi/sei)), 4),
            "contested_only": tid(pf.feols(f"{y} ~ g | {FE}", data=d[d.sb == 0], vcov={"CRV1": "buyer"}))["g"],
            "single_bid_only": tid(pf.feols(f"{y} ~ g | {FE}", data=d[d.sb == 1], vcov={"CRV1": "buyer"}))["g"]}
R["H2_primary_SBTi"] = h2("y_sbti"); R["H2_primary_SBTi"]["confirmed"] = bool(R["H2_primary_SBTi"]["p_one_sided_green_contested"] < 0.05 and R["H2_primary_SBTi"]["p_one_sided_interaction_negative"] < 0.10)
R["H2_secondary_any_registry"] = h2("y_any")
R["H2_exploratory_green_only_registries"] = h2("y_greenonly")
p = pd.read_parquet(f"{EF}/eforms_can.parquet"); p = p[(~p.multi) & p.n_tenders_min.between(1, 200) & p.country.isin(EEA)].copy()
p["lowest"] = p.pub.map(low); p = p[(p.est_value >= 1e4) & (p.lowest >= 1e3) & (p.lowest != p.est_value)].copy()
p["r"] = np.log(p.lowest/p.est_value); p = p[p.r.abs() < np.log(5)]; p["sb"] = (p.n_tenders_min == 1).astype(int)
p["buyer"] = p.buyer_id.fillna(p.buyer_name).fillna("na"); p["ccp"] = p.country+"_"+p.cpv2.astype(str)+"_"+p.proc.fillna("na")
p["vb"] = pd.qcut(np.log(p.est_value), 20, labels=False, duplicates="drop")
h3 = tid(pf.feols("r ~ sb | ccp + date + vb + buyer", data=p, vcov={"CRV1": "buyer"}))
R["H3"] = {"est": h3, "confirmed": bool(h3["sb"]["b"] > 0.05 and h3["sb"]["p"] < 0.05)}
json.dump(R, open(OUT/"r12_replication_2026.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str)[:6000])
