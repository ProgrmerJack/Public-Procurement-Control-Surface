"""R17 — GATE-VALIDATION runs (run at the user's explicit request on 2026-12-04 although both designs failed the
decidability gate; see FAILURES.md). Purpose: check whether the realised half-widths match the gate's predictions. These
are NOT confirmatory tests and NOT registered; point estimates are reported but not interpreted as findings.

PRE-SPECIFICATION (fixed before running; any change after running must be labelled post-hoc in the output):

A. France — canteen organic share (ma cantine) x buyer procurement (TED / DECP)
   Outcome   : teledeclaration_ratio_bio (0-1, x100 = pp); one row per canteen_id x year (highest `version`); years 2021-2024;
               drop rows with ratio outside [0,1].
   Link      : canteen SIREN = first 9 digits of canteen_siret == buyer SIREN (first 9 digits of a 9/14-digit buyer id).
   TED treat.: FR awards with CPV 15*, 553*, 555*, 2017-2023, 1 <= n_offers <= 200.
               green_any = buyer has >=1 such award with green award-criteria text; sb_share = share of single-bid awards.
   A1 (cross-section): pp ~ green_any | department x year FE; SE clustered by buyer SIREN.   Gate predicted half-width ~2.6 pp.
   A2 (slope)        : pp ~ sb_share  | department x year FE; clustered by buyer.             Gate predicted half-width ~4.8 pp.
   A3 (panel timing) : treat_t = buyer had a green-criteria FR food/catering TED award dated in years t-3..t-1;
                       pp ~ treat_t | canteen FE + year FE; clustered by buyer.                Gate predicted half-width ~2.0 pp.
   A4 (DECP proxy for the gated ANCOVA; timing imperfect, labelled): canteens with a 2023 and a 2024 declaration;
                       pp_2024 ~ green_share_DECP_2024 + pp_2023 | department FE; green_share = share of the buyer's DECP
                       food/catering contracts notified in 2024 with an environmental clause or criterion; clustered by buyer.
                       Gate projected half-width ~0.9 pp for the 2025 version.
   Effect the gate required: 3 pp.

B. UK — measured building CO2 per m2 (Display Energy Certificates) x council energy-related procurement (TED UK)
   Outcome   : LA x year mean of log((electric_co2 + heating_co2) * 1000 / total_floor_area) over certificates lodged in
               that year; 2012-2021; certificates with 1 <= operational rating <= 1000 and floor area > 0.
   Treatment : UK TED awards 2012-2020 with CPV prefixes 71314, 50720, 45331, 45321, 0931, 45261, 45315, 31527, 45316, 09332,
               42511, matched to an LA by council name; treat_t = LA had such an award with green criteria (B1) / single bid
               (B2) / any such award (B3, secondary) dated t-2..t-1.
   Model     : y ~ treat_t | LA FE + year FE, weights = certificates in the cell, SE clustered by LA.
               Gate predicted half-width ~0.066 (6.6% of CO2/m2) for B1/B2; effect the gate required: 0.05.

Env: TEDCSV_DIR, FR_CANTEEN_DIR, FR_DECP (decp_food_catering.parquet), UK_DEC_DIR. Output: results/revival/r17_gate_validation.json
Versions printed at the end (reproducibility metadata).
"""
import os, re, sys, glob, json, warnings, platform
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
TED = os.environ["TEDCSV_DIR"]+"/ted_awards_2012_2023.parquet"; CAN = os.environ["FR_CANTEEN_DIR"]; DECP = os.environ["FR_DECP"]; DEC = os.environ["UK_DEC_DIR"]
R = {"status": "gate-validation runs requested by user; not confirmatory; not registered", "date_run": pd.Timestamp.utcnow().isoformat(),
     "post_hoc_fixes_after_review": [
       "A4: build 2023/2024 wide table by canteen_id only (pivot dropped NaN-department / changed-SIRET canteens); SIREN and department from the 2024 row",
       "A4: green = any clause/criterion in env list (was startswith('Pas') exclusion)",
       "B: identical normalisation on both sides (non-letters -> space, collapse spaces); council patterns add 'metropolitan borough/district council', 'county borough council'; aliases durham->county durham, newcastle->newcastle upon tyne, bristol city council->bristol city of, hull city council->kingston upon hull city of, herefordshire council->herefordshire county of",
       "B: buyers naming more than one council are excluded (were assigned to the longest name)",
       "B3: any such award regardless of n_offers (was n_offers.notna())",
       "B1/B2/B3, A3: add placebo (randomisation) inference: 500 draws reassigning treated units' treatment-year patterns to random untreated units; honest half-width = 1.96*SD(placebo b); report placebo rejection rate of |b/se|>1.96",
       "Original pre-fix output kept at results/revival/r17_gate_validation_run1_prefix.json"]}

def est(m, k, required, predicted_hw):
    t = m.tidy().loc[k]; hw = 1.96*t["Std. Error"]
    return {"b": round(float(t.Estimate), 5), "se": round(float(t["Std. Error"]), 5), "p": round(float(t["Pr(>|t|)"]), 4), "N": int(m._N),
            "realised_half_width": round(float(hw), 5), "predicted_half_width": predicted_hw,
            "required_effect": required, "realised_ratio": round(required/float(hw), 2)}

rng = np.random.default_rng(20261204)
def placebo(df, unit, timecol, v, fml_rhs, fe, w=None, draws=500):
    """Reassign each treated unit's treatment-year pattern to a distinct random never-treated unit; refit."""
    pat = df[df[v] == 1].groupby(unit)[timecol].apply(set).to_dict(); never = sorted(set(df[unit]) - set(pat))
    bs, rej = [], 0
    for _ in range(draws):
        tgt = rng.choice(never, len(pat), replace=False); mp = dict(zip(tgt, pat.values()))
        dd = df.assign(**{v: [int(t in mp.get(u, ())) for u, t in zip(df[unit], df[timecol])]})
        m = pf.feols(f"{fml_rhs} | {fe}", data=dd, weights=w, vcov={"CRV1": unit}); t = m.tidy().loc[v]
        bs.append(t.Estimate); rej += abs(t.Estimate/t["Std. Error"]) > 1.96
    bs = np.array(bs); return {"placebo_sd": round(float(bs.std()), 5), "honest_half_width": round(float(1.96*bs.std()), 5),
                               "placebo_rejection_rate_nominal5": round(rej/draws, 3), "treated_units": len(pat)}

# ---------------- A. France ----------------
c = pd.concat([pd.read_csv(f, sep=None, engine="python", dtype=str) for f in sorted(glob.glob(f"{CAN}/campagne_td_*.csv"))])
for col in ["year", "version"]: c[col] = pd.to_numeric(c[col], errors="coerce")
c["pp"] = 100*pd.to_numeric(c.teledeclaration_ratio_bio, errors="coerce")
n0 = len(c); c = c[c.pp.between(0, 100) & c.year.between(2021, 2024) & c.canteen_id.notna()]
c = c.sort_values("version").drop_duplicates(["canteen_id", "year"], keep="last")
c["siren"] = c.canteen_siret.fillna("").str.replace(r"\D", "", regex=True).str[:9]
c["dy"] = c.canteen_department.fillna("na")+"_"+c.year.astype(int).astype(str)
R["A_rows"] = {"raw": n0, "kept_canteen_years": len(c), "canteens": int(c.canteen_id.nunique())}
t = duckdb.sql(f"""select buyer, "year" yr, n_offers, green_crit from '{TED}' where country='FR'
   and (cpv8 like '15%' or cpv8 like '553%' or cpv8 like '555%') and "year" between 2017 and 2023 and n_offers between 1 and 200""").df()
t["dig"] = t.buyer.fillna("").str.replace(r"\D", "", regex=True); t = t[t.dig.str.match(r"^\d{9}(\d{5})?$")]; t["siren"] = t.dig.str[:9]
b = t.groupby("siren").agg(green_any=("green_crit", "max"), sb_share=("n_offers", lambda s: float((s == 1).mean())))
b["green_any"] = b.green_any.astype(int)
a = c.merge(b, left_on="siren", right_index=True)
R["A_link"] = {"ted_buyers": int(t.siren.nunique()), "matched_canteen_years": len(a), "matched_canteens": int(a.canteen_id.nunique()),
               "matched_buyers": int(a.siren.nunique()), "green_buyers": int(a.groupby("siren").green_any.first().sum())}
R["A1_green_any"] = est(pf.feols("pp ~ green_any | dy", data=a, vcov={"CRV1": "siren"}), "green_any", 3.0, 2.6)
R["A2_sb_share"] = est(pf.feols("pp ~ sb_share | dy", data=a, vcov={"CRV1": "siren"}), "sb_share", 3.0, 4.8)
gy = t[t.green_crit].groupby("siren").yr.apply(set).to_dict()
a["treat"] = [int(any((y-k) in gy.get(s, set()) for k in (1, 2, 3))) for s, y in zip(a.siren, a.year.astype(int))]
R["A3_panel"] = est(pf.feols("pp ~ treat | canteen_id + year", data=a, vcov={"CRV1": "siren"}), "treat", 3.0, 2.0)
R["A3_panel"]["treat_switchers_buyers"] = int(a.groupby("siren").treat.nunique().gt(1).sum())
R["A3_panel"]["placebo"] = placebo(a, "siren", "year", "treat", "pp ~ treat", "canteen_id + year")
R["A3_panel"]["honest_ratio"] = round(3.0/R["A3_panel"]["placebo"]["honest_half_width"], 2)
R["A3_panel"]["linkability_note"] = "TED FR buyer-ID linkability rises 25% (2017) -> 52% (2023); switches may partly reflect coverage, not procurement"
d = pd.read_parquet(DECP); d["siren"] = d.buyer.str.replace(r"\D", "", regex=True).str[:9]
d = d[d.date.str[:4] == "2024"]; d["green"] = d.env.fillna("").str.contains("Critère|Clause", regex=True).astype(float)
g = d.groupby("siren").green.mean().rename("green_share")
c23 = c[c.year == 2023][["canteen_id", "pp"]].rename(columns={"pp": "pp23"})
c24 = c[c.year == 2024][["canteen_id", "pp", "siren", "canteen_department"]].rename(columns={"pp": "pp24"})
w = c24.merge(c23, on="canteen_id").merge(g, left_on="siren", right_index=True)
w["canteen_department"] = w.canteen_department.fillna("na")
R["A4_decp_proxy"] = est(pf.feols("pp24 ~ green_share + pp23 | canteen_department", data=w, vcov={"CRV1": "siren"}), "green_share", 3.0, 0.9)
R["A4_decp_proxy"]["note"] = "timing imperfect: contracts notified in 2024 vs 2024 purchases; proxy for gated 2025 ANCOVA"
R["A4_decp_proxy"]["buyers"] = int(w.siren.nunique())

# ---------------- B. UK ----------------
cols = ["uprn", "local_authority_label", "current_operational_rating", "electric_co2", "heating_co2", "total_floor_area", "lodgement_date"]
u = pd.concat([pd.read_csv(f, usecols=cols, low_memory=False) for f in sorted(glob.glob(f"{DEC}/certificates-*.csv"))])
u["yr"] = pd.to_datetime(u.lodgement_date, errors="coerce").dt.year
u = u[u.current_operational_rating.between(1, 1000) & (u.total_floor_area > 0) & u.yr.between(2012, 2021)]
u["co2m2"] = (u.electric_co2.fillna(0)+u.heating_co2.fillna(0))*1000/u.total_floor_area; u = u[u.co2m2 > 0]
u["y"] = np.log(u.co2m2)
la = u.groupby(["local_authority_label", "yr"]).agg(y=("y", "mean"), n=("y", "size")).reset_index()
norm = lambda x: re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", str(x).lower())).strip()
la["key"] = la.local_authority_label.map(norm)
names = sorted(set(la.key), key=len, reverse=True)
CPV = ("71314", "50720", "45331", "45321", "0931", "45261", "45315", "31527", "45316", "09332", "42511")
tu = duckdb.sql(f"""select lower(buyer) b, "year" yr, n_offers, green_crit, cpv8 from '{TED}' where country='UK' and "year" between 2012 and 2020""").df()
tu = tu[tu.cpv8.fillna("").str.startswith(CPV)]
ALIAS = {"durham county council": "county durham", "newcastle city council": "newcastle upon tyne", "bristol city council": "bristol city of",
         "hull city council": "kingston upon hull city of", "herefordshire council": "herefordshire county of"}
SUFF = (" city council", " borough council", " county council", " district council", " metropolitan borough council",
        " metropolitan district council", " county borough council", " council")
def la_of(x):
    x = norm(str(x).split("|")[0]); hits = set()
    for a, n in ALIAS.items():
        if a in x and n in names: hits.add(n)
    for n in names:
        if n and (any((n+suf) in x for suf in SUFF) or ("council of "+n) in x or ("council of the "+n) in x): hits.add(n)
    hits = {h for h in hits if not any(h != o and h in o for o in hits)}   # drop names nested in a longer hit
    return hits.pop() if len(hits) == 1 else None
tu["key"] = tu.b.map(la_of); tu = tu[tu.key.notna()]
R["B_link"] = {"uk_energy_awards": int(len(tu)), "las_matched": int(tu.key.nunique()), "green": int(tu.green_crit.sum()), "single_bid": int((tu.n_offers == 1).sum())}
def mk(mask):
    s = tu[mask].groupby("key").yr.apply(set).to_dict()
    return [int(any((y-k) in s.get(kk, set()) for k in (1, 2))) for kk, y in zip(la.key, la.yr)]
la["tg"] = mk(tu.green_crit.astype(bool)); la["ts"] = mk(tu.n_offers == 1); la["ta"] = mk(pd.Series(True, index=tu.index))
for nm, v in [("B1_green", "tg"), ("B2_single_bid", "ts"), ("B3_any_energy_award", "ta")]:
    R[nm] = est(pf.feols(f"y ~ {v} | local_authority_label + yr", data=la, weights="n", vcov={"CRV1": "local_authority_label"}), v, 0.05, 0.066)
    R[nm]["treated_cells"] = int(la[v].sum())
    R[nm]["placebo"] = placebo(la, "local_authority_label", "yr", v, f"y ~ {v}", "local_authority_label + yr", w="n")
    R[nm]["honest_ratio"] = round(0.05/R[nm]["placebo"]["honest_half_width"], 2)
R["versions"] = {"python": platform.python_version(), "pandas": pd.__version__, "duckdb": duckdb.__version__, "pyfixest": pf.__version__, "numpy": np.__version__}
json.dump(R, open(OUT/"r17_gate_validation.json", "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
