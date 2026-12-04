"""R19 — Sweden: municipal delivered outcomes x competition in the municipality's own food tenders.
Implements results/revival/R19_SWEDEN_PLAN.md exactly. REFUSES TO RUN unless that plan carries a LOCKED status line.
Inputs (env):
  TEDCSV_DIR  -> ted_awards_2012_2023.parquet (TED legacy CSV rebuild; columns buyer, year, country, cpv8, n_offers)
  EFORMS_DIR  -> eForms API jsonl (2024-*.jsonl), used only for the pre-specified 2025-outcome robustness arm
  KOLADA_DIR  -> U07514/U00502/N15013/N00090/N01951 parquet (m, yr, y) fetched from https://api.kolada.se/v3/data/kpi/{kpi}/year/{t}
Mapping: results/revival/orgnr_kommun_map.csv (org nr 212000xxxx -> kommunkod; joint bodies excluded).
Output: results/revival/r19_sweden_delivered.json
Seed 20261205; 1,000 placebo reassignment draws (real municipality-level treatment patterns permuted across municipalities).
"""
import os, re, json, glob, platform, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "results" / "revival"
PLAN = (OUT / "R19_SWEDEN_PLAN.md").read_text()
if not re.search(r"^\*\*STATUS: LOCKED", PLAN, re.M):
    raise SystemExit("R19 plan is not LOCKED; refusing to link outcomes to treatment.")
TED = os.environ["TEDCSV_DIR"] + "/ted_awards_2012_2023.parquet"; KD = os.environ["KOLADA_DIR"]; EF = os.environ.get("EFORMS_DIR")
NDRAW = 1000; rng = np.random.default_rng(20261205)
FOOD = "(cpv8 like '15%' or cpv8 like '553%' or cpv8 like '555%')"; VEH = "cpv8 like '341%'"
MANUAL = {"1480", "0180", "0980", "1461"}  # municipalities whose org nr mapping was fixed by hand

mp = pd.read_csv(OUT / "orgnr_kommun_map.csv", dtype=str).dropna(subset=["kod"])
org2k = dict(zip(mp.org, mp.kod)); multi_org = set(mp.kod.value_counts().loc[lambda s: s > 1].index)

def kolada(k):
    d = pd.read_parquet(f"{KD}/{k}.parquet"); d["m"] = d.m.astype(str)
    return d[d.m.str.match(r"^\d{4}$") & ~d.m.str.startswith("00") & ~d.m.str.endswith("00")].drop_duplicates(["m", "yr"])

def ted_awards(cond):
    t = duckdb.sql(f"""select regexp_replace(coalesce(buyer,''),'[^0-9]','','g') org, "year"::int yr, (n_offers=1)::int sb
        from '{TED}' where country='SE' and n_offers between 1 and 200 and {cond}""").df()
    t["m"] = t.org.map(org2k); return t.dropna(subset=["m"])[["m", "yr", "sb"]]

def eforms_food_2024():
    rows = []
    for fn in sorted(glob.glob(f"{EF}/2024-*.jsonl")):
        for line in open(fn):
            x = json.loads(line)
            if not (x.get("dispatch-date", "")[:4] == "2024" and "BT-759-LotResult" in x): continue
            cpv = (x.get("classification-cpv") or [""])[0]
            if not (cpv.startswith("15") or cpv.startswith("553") or cpv.startswith("555")): continue
            orgs = [re.sub(r"[^0-9]", "", str(b)) for b in x.get("buyer-identifier") or []]
            m = next((org2k[o] for o in orgs if o in org2k), None)
            types, vals = x.get("BT-760-LotResult") or [], x.get("BT-759-LotResult") or []
            tv = [int(float(v)) for t, v in zip(types, vals) if t == "tenders"] if len(types) == len(vals) else []
            tv = [v for v in tv if 1 <= v <= 200]
            if m and tv: rows.append((m, 2024, int(min(tv) == 1)))
    return pd.DataFrame(rows, columns=["m", "yr", "sb"])

def patterns(aw, years):
    """treat_t = any single-bid award in t-3..t-1; lead_t = first single-bid award in t+1..t+3; share_t among award-holders."""
    sby = aw[aw.sb == 1].groupby("m").yr.apply(set).to_dict(); first = {m: min(s) for m, s in sby.items()}
    ay = aw.groupby(["m", "yr"]).agg(n=("sb", "size"), s=("sb", "sum")).reset_index()
    P = {}
    for m in set(aw.m):
        P[m] = {}
        for t in years:
            w = ay[(ay.m == m) & ay.yr.between(t - 3, t - 1)]
            P[m][t] = (int(any((t - k) in sby.get(m, ()) for k in (1, 2, 3))),
                       int(m in first and t + 1 <= first[m] <= t + 3),
                       (w.s.sum() / w.n.sum()) if w.n.sum() > 0 else np.nan)
    return P

def attach(y, P, assign=None):
    """assign: dict target_muni -> source_muni (placebo); None = real."""
    src = assign if assign is not None else {m: m for m in P}
    g = lambda m, t, i: P[src[m]][t][i] if m in src and src[m] in P else (0 if i < 2 else np.nan)
    return y.assign(tr=[g(m, t, 0) for m, t in zip(y.m, y.yr)], lead=[g(m, t, 1) for m, t in zip(y.m, y.yr)],
                    share=[g(m, t, 2) for m, t in zip(y.m, y.yr)])

def fit(d, fml, var):
    if d[var].nunique() < 2: return np.nan, np.nan
    r = pf.feols(fml, data=d, vcov={"CRV1": "m"}).tidy().loc[var]; return float(r.Estimate), float(r["Std. Error"])

def run(y, P, fml, var, sub=None):
    d = attach(y, P); d = d if sub is None else sub(d)
    b, se = fit(d, fml, var); munis = sorted(y.m.unique()); srcs = [m for m in munis if m in P] + [None] * 0
    pl = []
    for _ in range(NDRAW):
        # permute municipality-level patterns (including all-zero patterns of municipalities without awards)
        perm = rng.permutation(munis); assign = dict(zip(munis, perm))
        dd = attach(y, P, assign); dd = dd if sub is None else sub(dd)
        pl.append(fit(dd, fml, var)[0])
    pl = np.array([p for p in pl if np.isfinite(p)])
    sw = d.groupby("m")[var].agg(lambda s: s.nunique() > 1).sum() if var in ("tr", "lead") else None
    return {"beta": round(b, 4), "se_crv1": round(se, 4), "ci95_crv1": [round(b - 1.96 * se, 3), round(b + 1.96 * se, 3)],
            "p_placebo": round(float(np.mean(np.abs(pl) >= abs(b))), 4), "placebo_half_width": round(float(1.96 * pl.std()), 4),
            "draws": int(len(pl)), "n_obs": int(len(d)), "n_munis": int(d.m.nunique()),
            "treated_munis": int(d.loc[d[var] > 0, "m"].nunique()) if var in ("tr", "lead") else None,
            "switchers": int(sw) if sw is not None else None}

R = {"plan": "results/revival/R19_SWEDEN_PLAN.md (LOCKED)", "seed": 20261205, "draws": NDRAW,
     "notes": ["lead uses TED legacy awards observed through 2023, so leads for outcome years 2021-2024 are right-censored",
               "Kolada series restricted to municipality codes (4 digits, not 00xx regions, not xx00 county aggregates)"]}
food = ted_awards(FOOD); veh = ted_awards(VEH)
U = kolada("U07514"); Y = U[U.yr.between(2015, 2024)]; Pf = patterns(food, range(2015, 2025))
R["primary_U07514"] = run(Y, Pf, "y ~ tr | m + yr", "tr")
R["pretrend_lead"] = run(Y, Pf, "y ~ tr + lead | m + yr", "lead")
# secondary
V = kolada("U00502"); R["S1_U00502_vehicles"] = run(V[V.yr.between(2020, 2024)], patterns(veh, range(2020, 2025)), "y ~ tr | m + yr", "tr")
C = kolada("N15013"); C = C[C.yr.between(2015, 2024) & (C.y > 0)].assign(y=lambda d: np.log(d.y))
R["S2_N15013_log_meal_cost"] = run(C, Pf, "y ~ tr | m + yr", "tr")
S = kolada("N00090"); R["placebo_outcome_N00090_sick_leave"] = run(S[S.yr.between(2015, 2024)], Pf, "y ~ tr | m + yr", "tr")
# robustness
R["rob_share_treatment"] = run(Y, Pf, "y ~ share | m + yr", "share", sub=lambda d: d.dropna(subset=["share"]))
if EF:
    food25 = pd.concat([food, eforms_food_2024()]); U25 = U[U.yr.between(2015, 2025)]
    R["rob_add_2025"] = run(U25, patterns(food25, range(2015, 2026)), "y ~ tr | m + yr", "tr")
    R["rob_add_2025"]["eforms_2024_awards_mapped"] = int((food25.yr == 2024).sum())
pop = kolada("N01951"); big = set(pop[pop.yr == 2024].nlargest(10, "y").m)
R["rob_excl_10_largest"] = run(Y[~Y.m.isin(big)], Pf, "y ~ tr | m + yr", "tr"); R["rob_excl_10_largest"]["excluded"] = sorted(big)
R["mapping_check_excl_manual_and_multiorg"] = run(Y[~Y.m.isin(MANUAL | multi_org)], Pf, "y ~ tr | m + yr", "tr")
# decision rules from the plan
p = R["primary_U07514"]; hw = p["placebo_half_width"]
R["design_validity"] = {"lead_significant(p_placebo<0.05)": R["pretrend_lead"]["p_placebo"] < 0.05,
                        "placebo_outcome_responds(p_placebo<0.05)": R["placebo_outcome_N00090_sick_leave"]["p_placebo"] < 0.05,
                        "mapping_check_sign_flip": np.sign(R["mapping_check_excl_manual_and_multiorg"]["beta"]) != np.sign(p["beta"]),
                        "switchers_lt_50": (p["switchers"] or 0) < 50}
R["sentence_rule"] = {"effect_ge_3pp_and_p_placebo_lt_0.05": abs(p["beta"]) >= 3 and p["p_placebo"] < 0.05,
                      "bounded_null_half_width_le_1pp": hw <= 1.0 and p["p_placebo"] >= 0.05}
R["versions"] = {"python": platform.python_version(), "pandas": pd.__version__, "pyfixest": pf.__version__, "duckdb": duckdb.__version__}
json.dump(R, open(OUT / "r19_sweden_delivered.json", "w"), indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else str(o))
print(json.dumps(R, indent=1, default=str))
