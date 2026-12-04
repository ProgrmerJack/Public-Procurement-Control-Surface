"""R25 — Did a binding green procurement requirement (Norway's post-2015 low/zero-emission ferry tenders) reduce measured
emissions? Municipality x year panel, 2016-2024.

Specification (fixed 2026-12-04 before the AIS snapshot finished and before any real outcome-treatment link):
* Connection electrified at re-tender: in the 2024-25 AIS snapshot (R24) at least one vessel seen serving the connection
  is electric in the vegvesen register (primary energy carrier 'Elektrisitet' or battery = 'Ja'), and the connection's
  current contract started 2017-2024 (Statens vegvesen market overview, 1 Jan 2026).
  Event year = contract start year.
  Placebo treatment: connections re-tendered 2017-2024 that are NOT electrified in the snapshot.
* Municipality treatment: first event year over connections with an endpoint in the municipality
  (endpoint -> kommune via Kartverket place names).
* Outcome: log CO2e from 'Passasjer' shipping in the Miljødirektoratet municipal accounts (Kystverket AIS model), years
  2016-2024; municipalities with passenger emissions > 10 t in every year.
* Estimator: two-way FE y = b*post + a_m + g_t; event study with leads -3..-1 and lags 0..+4 (reference -1).
  Inference: 1,000 placebo reassignments of real municipality event patterns across municipalities; CRV1 alongside.
* Gate first (MODE=gate): half-width from 300 random reassignments; ratio at -20% and -40%.
* What would show the design is wrong: significant leads; the placebo treatment (non-electrified re-tenders) showing an
  effect similar to the electrified one.
* Added 2026-12-04 before any real link (MarU option, OUTCOME=maru): outcome = log CO2e of MarU 'Passasjer' vessels in
  GT bands 400-4,999 (car-ferry size), voyage types Local / Departure-or-destination / Berthed (Transit excluded), from
  $MARU_DIR/maru_muni_year.parquet; vessel-type placebo outcomes in the same municipalities: 'Fiskefartøy' and
  'Stykkgods' (all non-transit). MarU municipality names carry the municipality number, e.g. 'Alta (5601)'.
  Known limitation: MarU assigns current register power systems; retrofitted ferries may appear electric before
  conversion, biasing effects toward zero.
* Post-hoc fixes after the fresh-context review (2026-12-04, labelled): IMO join no longer matches missing IMOs (r24);
  endpoint municipalities from coordinates (r22b); event study bins relative time <= -4 and >= +5; MarU units must
  be present in every year; ITT of all 2017-24 re-tenders saved (MODE=run).
Inputs: $NOF_DIR/{passenger_muni.parquet, conn_vessels_2024.csv, conn_muni.csv}; vegvesen workbook for contract dates.
Output: results/revival/r25_norway_ferry_{gate,emissions}.json"""
import os, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
D = os.environ["NOF_DIR"]; MODE = os.environ.get("MODE", "gate"); OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
p = pd.read_parquet(f"{D}/passenger_muni.parquet"); p["m"] = p.m.astype(int); p = p[p.yr.between(2016, 2024)]
OUTCOME = os.environ.get("OUTCOME", "mdir"); VTYPE = os.environ.get("VTYPE", "Passasjer")
if OUTCOME == "maru":
    names = p.drop_duplicates("m").set_index("name").m
    mu = pd.read_parquet(os.environ["MARU_DIR"] + "/maru_muni_year.parquet")
    mu = mu[(mu.vessel_type == VTYPE) & (mu.municipality_voyage_type != "Transit")]
    if VTYPE == "Passasjer": mu = mu[mu.gt_group.isin(["gt2, 400-999", "gt3, 1000-2999", "gt4, 3000-4999"])]
    mu = mu.groupby(["municipality_name", "year"]).sum_co2e_tonnes.sum().reset_index()
    mu["m"] = pd.to_numeric(mu.municipality_name.str.extract(r"\((\d{4})\)")[0], errors="coerce")  # MarU names carry the number
    p = mu.dropna(subset=["m"]).rename(columns={"year": "yr", "sum_co2e_tonnes": "y"}).astype({"m": int})[["m", "yr", "y"]]
nyr = p.yr.nunique(); g = p.groupby("m").y
keep = (g.min() > 10) & (g.count() == nyr); y = p[p.m.isin(keep[keep].index)].assign(ly=lambda d: np.log(d.y))
cm = pd.read_csv(f"{D}/conn_muni.csv"); cm["m"] = cm.m.astype(int); cm["sy"] = pd.to_datetime(cm.start).dt.year
v = pd.read_csv(f"{D}/conn_vessels_2024.csv")
v["electric"] = (v.energy1.eq("Elektrisitet") | v.battery.eq("Ja")).astype(int)
elec = v.groupby("samband").electric.max()
cm["electrified"] = cm.samband.map(elec).fillna(0).astype(int); cm["observed"] = cm.samband.isin(elec.index)
cm = cm[cm.observed & cm.sy.between(2017, 2024)]
def events(sub): return sub.groupby("m").sy.min()
ev_e, ev_n = events(cm[cm.electrified == 1]), events(cm[cm.electrified == 0])
munis = sorted(y.m.unique()); R = {"mode": MODE, "munis": len(munis),
     "electrified_connections": int(cm[cm.electrified == 1].samband.nunique()), "non_electrified_retenders": int(cm[cm.electrified == 0].samband.nunique()),
     "treated_munis_electrified": int(sum(m in ev_e.index for m in munis)), "treated_munis_placebo": int(sum(m in ev_n.index for m in munis))}
def panel(ev, assign=None):
    src = assign or {m: m for m in munis}
    e = {m: ev.get(src[m], np.nan) for m in munis}
    return y.assign(post=[int(not np.isnan(e[m]) and t >= e[m]) for m, t in zip(y.m, y.yr)])
def beta(d): return float(pf.feols("ly ~ post | m + yr", data=d).coef()["post"])
rng = np.random.default_rng(20261204)
if MODE == "gate":
    bs = [beta(panel(ev_e, dict(zip(munis, rng.permutation(munis))))) for _ in range(300)]
    hw = 1.96*np.std(bs); R.update(placebo_half_width_log=round(float(hw), 3), ratio_at_minus20=round(abs(np.log(.8))/hw, 2), ratio_at_minus40=round(abs(np.log(.6))/hw, 2))
    json.dump(R, open(OUT/f"r25_norway_ferry_gate_{OUTCOME}_{VTYPE}.json", "w"), indent=1)
else:
    for lab, ev in [("electrified", ev_e), ("placebo_non_electrified", ev_n)]:
        d = panel(ev); f = pf.feols("ly ~ post | m + yr", data=d, vcov={"CRV1": "m"}); t = f.tidy().loc["post"]; b = float(t.Estimate)
        pl = [beta(panel(ev, dict(zip(munis, rng.permutation(munis))))) for _ in range(1000)]
        R[lab] = {"beta_log": round(b, 4), "pct": round(float(np.expm1(b))*100, 1), "se_crv1": round(float(t["Std. Error"]), 4),
                  "p_placebo": round(float((1+np.sum(np.abs(pl) >= abs(b)))/(1+len(pl))), 4), "placebo_half_width": round(float(1.96*np.std(pl)), 3)}
        e = {m: ev.get(m, np.nan) for m in munis}; d["rel"] = [t - e[m] if not np.isnan(e[m]) else -99 for m, t in zip(d.m, d.yr)]
        tr = d.rel != -99
        d["kL"] = (tr & (d.rel <= -4)).astype(int); d["kH"] = (tr & (d.rel >= 5)).astype(int)   # binned endpoints
        for k in range(-3, 5):
            if k != -1: d[f"k{k+3}"] = (tr & (d.rel == k)).astype(int)
        terms = ["kL"] + [f"k{k+3}" for k in range(-3, 5) if k != -1] + ["kH"]
        es = pf.feols("ly ~ " + " + ".join(terms) + " | m + yr", data=d, vcov={"CRV1": "m"}).tidy()
        lab_of = lambda i: "<=-4" if i == "kL" else (">=+5" if i == "kH" else str(int(i[1:])-3))
        R[lab]["event_study"] = {lab_of(i): [round(float(r.Estimate), 3), round(float(r["Std. Error"]), 3)] for i, r in es.iterrows()}
    ev_all = events(cm)  # ITT: all 2017-24 re-tenders observed in the snapshot, electrified or not
    d = panel(ev_all); f = pf.feols("ly ~ post | m + yr", data=d, vcov={"CRV1": "m"}); t = f.tidy().loc["post"]; b = float(t.Estimate)
    pl = [beta(panel(ev_all, dict(zip(munis, rng.permutation(munis))))) for _ in range(1000)]
    R["itt_all_retenders"] = {"treated_munis": int(sum(m in ev_all.index for m in munis)), "beta_log": round(b, 4), "pct": round(float(np.expm1(b))*100, 1),
                              "se_crv1": round(float(t["Std. Error"]), 4), "p_placebo": round(float((1+np.sum(np.abs(pl) >= abs(b)))/(1+len(pl))), 4)}
    json.dump(R, open(OUT/f"r25_norway_ferry_emissions_{OUTCOME}_{VTYPE}.json", "w"), indent=1)
print(json.dumps(R, indent=1))
