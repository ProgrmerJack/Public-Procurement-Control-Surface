"""R51 design phase (outcome masked): realised electricity price = account 60612 spending / metered MWh, French communes.

Plan: results/revival/R51_REALISED_PRICE_DESIGN_PHASE.md.  Run: python3 -I scripts/revival/r51_design_phase.py
Output: results/revival/r51_design_phase.json

OUTCOME MASK.  The only item taken from the Cerema file (cerema/cerema_communes_attrs.json) is one boolean per commune,
`classifiable` = (changes_ep != "HT"), the same rule as scripts/revival/r49_street_light_gate.py. This script does NOT call
r49's loader, because that loader keeps radiance months 2014-2021 and pre-2022 switch-off dates in memory; here only the
fields `code_insee` and `changes_ep` are read from each record and everything else is dropped at once (json.load parses the
file, so all fields exist transiently in the interpreter, but none is read, kept, printed or saved).  No night-light value, no
switch-off date and no class letter is stored.  results/revival/r49b_street_light_estimate.json is never opened.

Inputs (all under $ZDATA/fr_lighting):
  metered/ore_raw/COM_conso_2011_ajd.csv        Agence ORE commune file (all distributors, electricity + gas); bulk download
  metered/enedis_raw/enedis_YYYY.csv            Enedis open-data export per year (cross-check; Enedis network only)
  dgfip_balances/balances_communes_YYYY_compte60612.csv   account 60612, principal (cbudg 1) and annex budgets (cbudg 3)
  ofgl/*recettes_fonct*, *frais_personnel*      OFGL receipts, personnel spending, population (ptot) per year
  sirene_bands/raw_sirene_7210_siege_ods_export.csv   headcount band (reference year 2024)
Absent 60612 rows are NEVER treated as zero here (unlike r49): a price exists only where a spending row and a metered row
both exist and both are positive.
"""
import os, json, re
from pathlib import Path
import numpy as np
import pandas as pd

ZDATA = Path(os.environ.get("ZDATA", "/home/user/zdata")) / "fr_lighting"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "revival" / "r51_design_phase.json"
MET = ZDATA / "metered"
YEARS_PRICE = [2019, 2020, 2021, 2022, 2023]
BANDS = ["0-5", "6-9", "10-19", "20-49", "50+"]
PLO, PHI = 50.0, 600.0           # plausible price range, EUR/MWh (plan)
PCTS = [1, 5, 10, 25, 50, 75, 90, 95, 99]


# ----------------------------------------------------------------------------------------------------------------------
def band_of(code):
    if pd.isna(code):
        return "missing"
    c = int(code)
    if c <= 2:
        return "0-5"        # includes non-employer (-1), 0, 1-2, 3-5 employees
    if c == 3:
        return "6-9"
    if c == 11:
        return "10-19"
    if c == 12:
        return "20-49"
    return "50+"


def q(a, ps=PCTS):
    a = np.asarray(a, float)
    return {f"p{p}": float(np.percentile(a, p)) for p in ps} if len(a) else {}


def desc(a):
    a = np.asarray(a, float)
    if len(a) == 0:
        return {"n": 0}
    return {"n": int(len(a)), "mean": float(a.mean()), "sd": float(a.std(ddof=1)) if len(a) > 1 else None, **q(a)}


def corr(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3 or a[m].std() == 0 or b[m].std() == 0:
        return None
    return float(np.corrcoef(a[m], b[m])[0, 1])


# ----------------------------------------------------------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------------------------------------------------------
def load_classifiable():
    """One boolean per commune: Cerema class != 'HT' (too dim to classify). Nothing else is retained."""
    raw = json.load(open(ZDATA / "cerema" / "cerema_communes_attrs.json"))
    out = {}
    n_ht = 0
    for r in raw:
        cls = r["changes_ep"]
        assert cls is not None and str(cls).strip() != ""
        out[r["code_insee"]] = bool(cls != "HT")
        n_ht += cls == "HT"
    del raw
    s = pd.Series(out, name="classifiable")
    assert s.index.is_unique
    return s, int(n_ht)


def read_ofgl(glob, year):
    f = next((ZDATA / "ofgl").glob(glob))
    d = pd.read_csv(f, sep=";", dtype=str, encoding="utf-8-sig")
    d = d[(d.exer == str(year)) & d.categ.isin(["Commune", "PARIS"])].copy()
    for c in ("montant", "montant_bp", "ptot"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


def load_base():
    rec21 = read_ofgl("*recettes_fonct*.csv", 2021)
    assert rec21.siren.is_unique and rec21.insee.is_unique
    base = rec21[["siren", "insee", "dep_code", "com_name", "montant", "ptot"]].rename(
        columns={"montant": "receipts21", "ptot": "pop21"})
    per = read_ofgl("*frais_personnel*.csv", 2021)
    base = base.merge(per[["siren", "montant"]].rename(columns={"montant": "personnel21"}), on="siren", how="left", validate="1:1")
    for y in range(2018, 2024):
        r = read_ofgl("*recettes_fonct*.csv", y)
        r = r.drop_duplicates("siren")
        base = base.merge(r[["siren", "ptot"]].rename(columns={"ptot": f"pop{y}"}), on="siren", how="left", validate="1:1")
    sir = pd.read_csv(ZDATA / "sirene_bands" / "raw_sirene_7210_siege_ods_export.csv", sep=";", dtype=str, encoding="utf-8-sig")
    sir = sir.dropna(subset=["siren"])
    sir["band_code"] = pd.to_numeric(sir.trancheeffectifsunitelegaletriable, errors="coerce")
    sir["band"] = sir.band_code.map(band_of)
    base = base.merge(sir[["siren", "band"]], on="siren", how="left", validate="1:1")
    base["band"] = base.band.fillna("missing")
    cl, n_ht = load_classifiable()
    base["in_cerema"] = base.insee.isin(cl.index)
    base["classifiable"] = base.insee.map(cl).fillna(False).astype(bool)
    return base, {"ofgl_communes_2021": int(len(base)), "cerema_rows": int(len(cl)), "cerema_ht": n_ht,
                  "base_in_cerema": int(base.in_cerema.sum()), "base_classifiable": int(base.classifiable.sum())}


def load_spending(base):
    """Account 60612 net debit by SIREN and year. Principal budget (cbudg 1) = S; annex (cbudg 3) kept apart. NaN = no row."""
    for y in YEARS_PRICE:
        d = pd.read_csv(ZDATA / "dgfip_balances" / f"balances_communes_{y}_compte60612.csv", sep=";", dtype=str, encoding="utf-8-sig")
        d = d.dropna(subset=["siren"])
        d["net"] = pd.to_numeric(d.obnetdeb) - pd.to_numeric(d.obnetcre)
        pr = d[d.cbudg == "1"]
        assert pr.siren.is_unique
        base = base.merge(pr[["siren", "net"]].rename(columns={"net": f"S{y}"}), on="siren", how="left", validate="1:1")
        an = d[d.cbudg != "1"].groupby("siren", as_index=False).net.sum().rename(columns={"net": f"A{y}"})
        base = base.merge(an, on="siren", how="left", validate="1:1")
    return base


def load_ore():
    pq = MET / "ore_elec_all.parquet"
    if pq.exists():
        return pd.read_parquet(pq)
    cols = ['OPERATEUR', 'FILIERE', 'annee', 'Code Commune', 'Code Département', 'CODE CATEGORIE CONSOMMATION', 'CODE GRAND SECTEUR',
            'CODE SECTEUR NAF2', 'Nb sites', 'Conso totale (MWh)', 'Conso moyenne (MWh)', 'nombre_de_mailles_secretisees']
    d = pd.read_csv(MET / "ore_raw" / "COM_conso_2011_ajd.csv", usecols=cols,
                    dtype={'Code Commune': str, 'Code Département': str, 'CODE SECTEUR NAF2': str}, low_memory=False)
    d = d[d.FILIERE.str.startswith("Elec")]
    d.columns = ['operateur', 'filiere', 'annee', 'code_commune', 'dep', 'cat', 'gs', 'naf2', 'nb_sites', 'conso', 'conso_moy', 'nmaille']
    d.to_parquet(pq)
    return d


def load_enedis():
    pq = MET / "enedis_all.parquet"
    if pq.exists():
        return pd.read_parquet(pq)
    fs = sorted((MET / "enedis_raw").glob("enedis_*.csv"))
    d = pd.concat([pd.read_csv(f, sep=";", dtype={"code_commune": str, "code_departement": str, "code_secteur_naf2": str, "code_epci": str},
                               encoding="utf-8-sig") for f in fs], ignore_index=True)
    d.to_parquet(pq)
    return d


# ----------------------------------------------------------------------------------------------------------------------
# metered aggregates: per (commune INSEE, year) -> MWh, status
# ----------------------------------------------------------------------------------------------------------------------
def aggregate(ore, kind):
    """kind 'naf84' = every row with NAF2 = 84 (in the data: category ENT, plus 17 PRO rows in 2025);
    kind 'tertiaire' = every row of grand secteur TERTIAIRE (ENT all NAF + PRO + ENT_PRO).
    Returns DataFrame indexed by (code_commune, annee): mwh (sum over operators), n_rows, n_masked (conso NaN or 0), status."""
    if kind == "naf84":
        x = ore[ore.naf2 == "84"]
    elif kind == "tertiaire":
        x = ore[ore.gs == "TERTIAIRE"]
    else:
        raise ValueError(kind)
    x = x.assign(masked=(x.conso.isna() | (x.conso <= 0)))
    g = x.groupby(["code_commune", "annee"]).agg(mwh=("conso", lambda s: s.sum(min_count=1)), n_rows=("conso", "size"),
                                                  n_masked=("masked", "sum"), sites=("nb_sites", "sum"))
    # usable value: every row of the cell is non-masked and the sum is positive
    g["usable"] = (g.n_masked == 0) & (g.mwh > 0)
    return g


def attach(base, agg):
    """Return base with Q{y} (MWh, NaN unless usable), Qrow{y} (row exists), for y in 2018..2023."""
    b = base.copy()
    for y in range(2018, 2024):
        a = agg.xs(y, level="annee") if y in agg.index.get_level_values("annee") else None
        b[f"Qrow{y}"] = b.insee.map(a.n_rows) if a is not None else np.nan
        b[f"Qmask{y}"] = b.insee.map(a.n_masked) if a is not None else np.nan
        qv = b.insee.map(a.mwh.where(a.usable)) if a is not None else np.nan
        b[f"Q{y}"] = qv
    return b


# ----------------------------------------------------------------------------------------------------------------------
# task 1
# ----------------------------------------------------------------------------------------------------------------------
def task1(b, label):
    out = {"label": label, "n_communes_ofgl_2021": int(len(b)),
           "band_sizes": b.band.value_counts().reindex(BANDS + ["missing"]).fillna(0).astype(int).to_dict()}
    per_year = {}
    for y in range(2018, 2024):
        row = b[f"Qrow{y}"].notna()
        usable = b[f"Q{y}"].notna()
        per_year[str(y)] = {"communes_with_row": int(row.sum()), "communes_row_but_masked_or_zero": int((row & ~usable).sum()),
                            "communes_non_masked_positive": int(usable.sum()), "communes_no_row": int((~row).sum())}
    out["by_year"] = per_year
    share, med = {}, {}
    for y in (2019, 2020, 2021):
        share[str(y)], med[str(y)] = {}, {}
        for bd in BANDS + ["missing", "all"]:
            m = (b.band == bd) if bd != "all" else pd.Series(True, index=b.index)
            n = int(m.sum()); u = b[f"Q{y}"].notna() & m
            row = b[f"Qrow{y}"].notna() & m
            share[str(y)][bd] = {"communes": n, "with_row": int(row.sum()), "non_masked": int(u.sum()),
                                 "share_non_masked": float(u.sum() / n) if n else None}
            kwh = b.loc[u, f"Q{y}"] * 1000.0 / b.loc[u, f"pop{y}"]
            kwh = kwh[np.isfinite(kwh) & (b.loc[u, f"pop{y}"] > 0)]
            med[str(y)][bd] = {"n": int(len(kwh)), "median_kwh_per_inhabitant": float(kwh.median()) if len(kwh) else None,
                               "p25": float(kwh.quantile(.25)) if len(kwh) else None, "p75": float(kwh.quantile(.75)) if len(kwh) else None}
    out["share_non_masked_by_band"] = share
    out["median_kwh_per_inhabitant_by_band"] = med
    return out


# ----------------------------------------------------------------------------------------------------------------------
# tasks 2-4 and stop rules, for one metered aggregate
# ----------------------------------------------------------------------------------------------------------------------
def price_frame(b):
    d = b[["siren", "insee", "dep_code", "band", "classifiable", "pop21", "receipts21", "personnel21"]].copy()
    for y in YEARS_PRICE:
        d[f"S{y}"] = b[f"S{y}"]
        d[f"A{y}"] = b[f"A{y}"]
        d[f"Q{y}"] = b[f"Q{y}"] if f"Q{y}" in b else np.nan
        ok = (d[f"S{y}"] > 0) & (d[f"Q{y}"] > 0)
        d[f"P{y}"] = np.where(ok, d[f"S{y}"] / d[f"Q{y}"], np.nan)
    return d


def task2(d):
    out = {}
    for y in YEARS_PRICE:
        p = d[f"P{y}"].dropna()
        s = d[f"S{y}"]; qy = d[f"Q{y}"]
        inr = p[(p >= PLO) & (p <= PHI)]
        out[str(y)] = {
            "communes_with_spending_row": int(s.notna().sum()), "communes_spending_positive": int((s > 0).sum()),
            "communes_metered_usable": int(qy.notna().sum()), "N_price_both_positive": int(len(p)),
            "median": float(p.median()) if len(p) else None, "q1": float(p.quantile(.25)) if len(p) else None,
            "q3": float(p.quantile(.75)) if len(p) else None,
            "iqr_over_median": float((p.quantile(.75) - p.quantile(.25)) / p.median()) if len(p) else None,
            "share_in_50_600": float(len(inr) / len(p)) if len(p) else None, "N_in_50_600": int(len(inr)),
            "in_range_median": float(inr.median()) if len(inr) else None, "in_range_q1": float(inr.quantile(.25)) if len(inr) else None,
            "in_range_q3": float(inr.quantile(.75)) if len(inr) else None,
            "N_in_50_600_classifiable": int(((d[f"P{y}"] >= PLO) & (d[f"P{y}"] <= PHI) & d.classifiable).sum()),
            "annex_60612_positive_all_communes": int((d[f"A{y}"] > 0).sum()),
            "annex_60612_row_exists_all_communes": int(d[f"A{y}"].notna().sum()),
            "annex_60612_positive_among_price_communes": int(((d[f"A{y}"] > 0) & d[f"P{y}"].notna()).sum()),
            "by_band": {bd: {"N": int((d.band == bd).__and__(d[f'P{y}'].notna()).sum()),
                             "median": (float(d.loc[(d.band == bd) & d[f'P{y}'].notna(), f'P{y}'].median())
                                        if ((d.band == bd) & d[f'P{y}'].notna()).any() else None)} for bd in BANDS},
        }
        # spending-row coverage by band (absent rows are not zero)
        out[str(y)]["spending_row_coverage_by_band"] = {bd: float(s[d.band == bd].notna().mean()) for bd in BANDS}
        out[str(y)]["price_N_per_band_share_of_band"] = {bd: float(d.loc[d.band == bd, f"P{y}"].notna().mean()) for bd in BANDS}
    return out


def between_share(y, g):
    y = np.asarray(y, float); g = pd.Series(g).astype(str).values
    n = len(y)
    cod, uniq = pd.factorize(g)
    G = len(uniq)
    cnt = np.bincount(cod, minlength=G)
    mu = np.bincount(cod, y, minlength=G) / cnt
    sst = float(((y - y.mean()) ** 2).sum())
    ssb = float((cnt * (mu - y.mean()) ** 2).sum())
    ssw = sst - ssb
    return {"groups": int(G), "n": int(n), "ss_total": sst, "ss_between": ssb, "eta2": ssb / sst if sst > 0 else None,
            "eta2_adjusted": (1 - (ssw / (n - G)) / (sst / (n - 1))) if (n > G and sst > 0) else None}


def within_cell_corr(df, ycol, xcol_log):
    """Correlation of y with x after removing band-by-departement cell means (cells with >= 2 communes)."""
    x = df[[ycol, xcol_log, "band", "dep_code"]].dropna()
    x = x[x.band != "missing"]
    key = x.band + "|" + x.dep_code.astype(str)
    n = key.map(key.value_counts())
    x = x[n >= 2]
    key = key[n >= 2]
    ry = x[ycol] - x.groupby(key)[ycol].transform("mean")
    rx = x[xcol_log] - x.groupby(key)[xcol_log].transform("mean")
    return {"r": corr(ry, rx), "n_communes": int(len(x)), "n_cells": int(key.nunique())}


def task34(d, label):
    out = {"label": label, "exposures": {}}
    P21 = d.P2021
    for y2 in (2022, 2023):
        Py = d[f"P{y2}"]
        use = (P21.between(PLO, PHI)) & (Py.between(PLO, PHI))
        e = d[use].copy()
        e["dlogP"] = np.log(e[f"P{y2}"] / e.P2021)
        e["dlogQ"] = np.log(e[f"Q{y2}"] / e.Q2021)
        e["dlogS"] = np.log(e[f"S{y2}"] / e.S2021)
        e["lpop"] = np.log(e.pop21.where(e.pop21 > 0))
        e["lrec"] = np.log(e.receipts21.where(e.receipts21 > 0))
        e["lper"] = np.log(e.personnel21.where(e.personnel21 > 0))
        r = {"y2": y2, "N": int(len(e)), "N_classifiable": int(e.classifiable.sum()), "dlogP": desc(e.dlogP)}
        # departements
        vc = e.dep_code.value_counts()
        r["n_departements_with_any"] = int(len(vc))
        r["n_departements_ge30"] = int((vc >= 30).sum())
        r["n_departements_ge30_classifiable"] = int((e[e.classifiable].dep_code.value_counts() >= 30).sum())
        r["between_departement"] = between_share(e.dlogP, e.dep_code)
        r["between_departement_classifiable"] = between_share(e.dlogP[e.classifiable], e.dep_code[e.classifiable]) if e.classifiable.sum() > 3 else None
        r["sd_dlogP_classifiable"] = float(e.dlogP[e.classifiable].std(ddof=1)) if e.classifiable.sum() > 2 else None
        r["mean_dlogP_by_band"] = {bd: desc(e.loc[e.band == bd, "dlogP"]) for bd in BANDS + ["missing"]}
        r["within_band_departement_cell_corr"] = {k: within_cell_corr(e, "dlogP", c) for k, c in
                                                   (("log_pop2021", "lpop"), ("log_receipts2021", "lrec"), ("log_personnel2021", "lper"))}
        # --- division bias (task 4)
        db = {"corr_dlogP_dlogQ": corr(e.dlogP, e.dlogQ), "corr_dlogP_dlogS": corr(e.dlogP, e.dlogS),
              "sd_dlogQ": float(e.dlogQ.std(ddof=1)), "sd_dlogS": float(e.dlogS.std(ddof=1)), "N": int(len(e))}
        qb = d[["Q2019", "Q2020", "Q2021"]].mean(axis=1, skipna=False)      # needs all three years usable
        e["Qbar"] = qb.loc[e.index]
        f = e[e.Qbar > 0].copy()
        f["alt_log"] = np.log((f[f"S{y2}"] / f.Qbar) / (f.S2021 / f.Qbar))    # = dlog spending, scaled by the fixed quantity
        f["alt_level"] = (f[f"S{y2}"] - f.S2021) / f.Qbar                   # EUR/MWh change at fixed quantity
        f["main_level"] = f[f"P{y2}"] - f.P2021
        db["fixed_quantity"] = {"N_with_2019_2021_quantities": int(len(f)),
                                "corr_alt_log_with_main_dlogP": corr(f.alt_log, f.dlogP),
                                "corr_alt_level_with_main_level": corr(f.alt_level, f.main_level),
                                "corr_alt_level_with_main_dlogP": corr(f.alt_level, f.dlogP),
                                "alt_log_desc": desc(f.alt_log), "main_dlogP_on_same_sample_desc": desc(f.dlogP),
                                "N_classifiable": int(f.classifiable.sum()),
                                "corr_alt_log_with_main_dlogP_classifiable": corr(f.alt_log[f.classifiable], f.dlogP[f.classifiable])}
        r["division_bias"] = db
        out["exposures"][f"2021_to_{y2}"] = r
    return out


def stop_rules(d, t2, t34):
    res = {}
    # rule 1
    ok4 = d[[f"P{y}" for y in (2019, 2020, 2021, 2023)]].apply(lambda s: s.between(PLO, PHI)).all(axis=1)
    per = {str(y): int((d[f"P{y}"].between(PLO, PHI) & d.classifiable).sum()) for y in (2019, 2020, 2021, 2023)}
    allfour = int((ok4 & d.classifiable).sum())
    res["rule1"] = {"text": ">= 5,000 classifiable communes with price in EUR 50-600/MWh in each of 2019-2021 and 2023",
                    "n_classifiable_per_year": per, "n_classifiable_in_all_four_years": allfour,
                    "n_all_communes_in_all_four_years": int(ok4.sum()),
                    "pass_reading_per_year": bool(min(per.values()) >= 5000), "pass_reading_all_four_years_same_communes": bool(allfour >= 5000)}
    res["rule1"]["verdict"] = "PASS" if (res["rule1"]["pass_reading_per_year"] and res["rule1"]["pass_reading_all_four_years_same_communes"]) else "FAIL"
    # rule 2
    m = t2["2021"]
    med, iqr = m["median"], (m["q3"] - m["q1"]) if m["median"] is not None else None
    p2 = d.P2021.dropna(); cl = p2[d.loc[p2.index, "classifiable"]]
    res["rule2"] = {"text": "2021 median between EUR 100 and 250/MWh and IQR <= half the median (all communes with both positive, untrimmed)",
                    "N": m["N_price_both_positive"], "median": med, "iqr": iqr, "iqr_over_median": m["iqr_over_median"],
                    "in_range_median": m["in_range_median"],
                    "in_range_iqr_over_median": ((m["in_range_q3"] - m["in_range_q1"]) / m["in_range_median"]) if m["in_range_median"] else None,
                    "classifiable_median": float(cl.median()) if len(cl) else None,
                    "classifiable_iqr_over_median": float((cl.quantile(.75) - cl.quantile(.25)) / cl.median()) if len(cl) else None}
    c_med = med is not None and 100 <= med <= 250
    c_iqr = med is not None and iqr <= 0.5 * med
    res["rule2"]["median_condition"] = bool(c_med); res["rule2"]["iqr_condition"] = bool(c_iqr)
    res["rule2"]["verdict"] = "PASS" if (c_med and c_iqr) else "FAIL"
    # rule 3 (exposure 2021 -> 2023)
    e = t34["exposures"]["2021_to_2023"]
    sd = e["dlogP"].get("sd")
    res["rule3"] = {"text": "SD of dlogP 2021->2023 >= 0.25 and >= 60 departements with >= 30 usable communes",
                    "N": e["N"], "sd": sd, "n_departements_ge30": e["n_departements_ge30"],
                    "sd_classifiable": e["sd_dlogP_classifiable"], "n_departements_ge30_classifiable": e["n_departements_ge30_classifiable"],
                    "sd_condition": bool(sd is not None and sd >= 0.25), "dep_condition": bool(e["n_departements_ge30"] >= 60)}
    res["rule3"]["verdict"] = "PASS" if (res["rule3"]["sd_condition"] and res["rule3"]["dep_condition"]) else "FAIL"
    # rule 4
    cc = e["within_band_departement_cell_corr"]
    rs = {k: v["r"] for k, v in cc.items()}
    fq = e["division_bias"]["fixed_quantity"]["corr_alt_log_with_main_dlogP"]
    cond_c = all(r is not None and abs(r) <= 0.2 for r in rs.values())
    cond_f = fq is not None and fq >= 0.6
    res["rule4"] = {"text": "within band x departement |corr(dlogP 2021->2023, log pop / receipts / personnel 2021)| <= 0.2 each, and corr(fixed-quantity exposure, main exposure) >= 0.6",
                    "within_cell_r": rs, "fixed_quantity_corr_log": fq,
                    "same_for_2021_to_2022": {k: v["r"] for k, v in t34["exposures"]["2021_to_2022"]["within_band_departement_cell_corr"].items()},
                    "fixed_quantity_corr_log_2021_to_2022": t34["exposures"]["2021_to_2022"]["division_bias"]["fixed_quantity"]["corr_alt_log_with_main_dlogP"],
                    "size_condition": bool(cond_c), "fixed_quantity_condition": bool(cond_f)}
    res["rule4"]["verdict"] = "PASS" if (cond_c and cond_f) else "FAIL"
    return res


def run_aggregate(b, kind, label, ore):
    agg = aggregate(ore, kind)
    bq = attach(b, agg)
    t1 = task1(bq, label)
    d = price_frame(bq)
    t2 = task2(d)
    t34 = task34(d, label)
    sr = stop_rules(d, t2, t34)
    return {"label": label, "task1": t1, "task2": t2, "task3_task4": t34, "stop_rules": sr}


# ----------------------------------------------------------------------------------------------------------------------
def crosscheck_enedis(ore, ened):
    """ORE rows with operateur Enedis vs the Enedis open-data export, NAF 84, by year (same commune x category)."""
    res = {"years_in_enedis_files": sorted(int(y) for y in ened.annee.unique())}
    e84 = ened[ened.code_secteur_naf2 == "84"]
    o84 = ore[(ore.naf2 == "84") & (ore.operateur == "Enedis")]
    rows = {}
    for y in sorted(set(e84.annee.unique()) & set(o84.annee.unique())):
        a = e84[e84.annee == y].groupby("code_commune").conso_totale_mwh.sum(min_count=1)
        o = o84[o84.annee == y].groupby("code_commune").conso.sum(min_count=1)
        j = pd.concat([a.rename("enedis"), o.rename("ore")], axis=1)
        both = j.dropna()
        rows[str(int(y))] = {"enedis_rows": int((e84.annee == y).sum()), "ore_enedis_rows": int((o84.annee == y).sum()),
                             "enedis_communes_with_value": int(a.notna().sum()), "ore_enedis_communes_with_value": int(o.notna().sum()),
                             "in_both": int(len(both)), "max_abs_diff_mwh": float((both.enedis - both.ore).abs().max()) if len(both) else None,
                             "n_diff_gt_0.01_mwh": int(((both.enedis - both.ore).abs() > 0.01).sum()),
                             "enedis_total_mwh": float(a.sum()), "ore_enedis_total_mwh": float(o.sum())}
    res["naf84_by_year"] = rows
    # Enedis blank (secret) handling in NAF 84
    res["enedis_naf84_rows_blank_consumption"] = {str(int(y)): int(g.conso_totale_mwh.isna().sum()) for y, g in e84.groupby("annee")}
    cats = ened[ened.annee == 2021].groupby(["code_categorie_consommation", "code_grand_secteur"], dropna=False).agg(
        rows=("conso_totale_mwh", "size"), blank=("conso_totale_mwh", lambda s: int(s.isna().sum())))
    res["enedis_2021_rows_by_category_sector"] = {f"{k[0]}|{k[1]}": {"rows": int(v.rows), "blank_consumption": int(v.blank)} for k, v in cats.iterrows()}
    res["enedis_naf2_present_in_categories_2021"] = ened[(ened.annee == 2021) & ened.code_secteur_naf2.notna()].code_categorie_consommation.value_counts().to_dict()
    return res


def ore_documentation_facts(ore):
    x = ore[(ore.naf2 == "84")]
    f = {"naf84_categories": x.groupby("cat").size().to_dict(), "naf84_grand_secteur": x.groupby("gs").size().to_dict(),
         "naf2_present_by_category_2021": ore[(ore.annee == 2021) & ore.naf2.notna()].groupby("cat").size().to_dict(),
         "naf84_rows_by_year": x.groupby("annee").size().astype(int).to_dict(),
         "naf84_rows_conso_na_or_zero_by_year": x.assign(m=(x.conso.isna() | (x.conso <= 0))).groupby("annee").m.sum().astype(int).to_dict(),
         "naf84_nb_sites_quantiles_2021": {k: float(v) for k, v in x[x.annee == 2021].nb_sites.quantile([0, .25, .5, .75, .9, 1]).items()},
         "naf84_share_rows_lt10_sites_2021": float((x[x.annee == 2021].nb_sites < 10).mean()),
         "naf84_share_mwh_non_enedis_2021": float(x[(x.annee == 2021) & (x.operateur != "Enedis")].conso.sum() / x[x.annee == 2021].conso.sum()),
         "naf84_non_enedis_operators_2021": x[(x.annee == 2021) & (x.operateur != "Enedis")].operateur.nunique(),
         "naf2_year_range_with_values": [int(ore[ore.naf2.notna()].annee.min()), int(ore[ore.naf2.notna()].annee.max())],
         "all_years_in_file": sorted(int(y) for y in ore.annee.unique()),
         "operators_total": int(ore.operateur.nunique()),
         "rows_2021_by_category_sector": {f"{k[0]}|{k[1]}": {"rows": int(v.rows), "conso_na": int(v.na)} for k, v in
                                           ore[ore.annee == 2021].groupby(["cat", "gs"]).agg(rows=("conso", "size"), na=("conso", lambda s: s.isna().sum())).iterrows()},
         "duplicate_keys_naf84": int(x.duplicated(["operateur", "code_commune", "annee", "cat", "gs", "naf2"]).sum())}
    return f


def main():
    base, info = load_base()
    base = load_spending(base)
    ore = load_ore()
    ened = load_enedis()
    res = {"labels": "FILE = computed by this script from files on disk. Documentation quotes are in the notes file (OPENED).",
           "inputs": info}
    res["ore_file_facts"] = ore_documentation_facts(ore)
    res["enedis_crosscheck"] = crosscheck_enedis(ore, ened)
    # coverage of the 60612 spending rows by band and year (absent rows are NOT zero)
    cov = {}
    for y in YEARS_PRICE:
        cov[str(y)] = {"communes_ofgl_2021": int(len(base)), "principal_row": int(base[f"S{y}"].notna().sum()),
                       "principal_row_positive": int((base[f"S{y}"] > 0).sum()),
                       "by_band_share_with_principal_row": {bd: float(base.loc[base.band == bd, f"S{y}"].notna().mean()) for bd in BANDS},
                       "by_band_share_with_annex_row": {bd: float(base.loc[base.band == bd, f"A{y}"].notna().mean()) for bd in BANDS}}
    res["spending_coverage"] = cov
    res["naf84"] = run_aggregate(base, "naf84", "PRIMARY: metered NAF2 = 84 (public administration), all distributors in the ORE file", ore)
    res["alt_tertiaire"] = run_aggregate(base, "tertiaire", "ALTERNATIVE: all metered grand secteur TERTIAIRE (PRO + ENT, every NAF2), all distributors", ore)
    # Enedis-only NAF 84 price check is not run; see enedis_crosscheck for equality of the Enedis rows.
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", OUT)


if __name__ == "__main__":
    main()
