"""R48 - FEASIBILITY GATE: France "loi Labbe" (public bodies' pesticide ban from 2017) -> professional non-agricultural
pesticide sales (BNV-D) and river pesticide concentrations (Hub'Eau). PRE-RULE NOISE ONLY.

Hard guards (enforced in code, not by convention):
  * Class-level sales (any BNV-D quantity split by product class) are read for years <= 2015 only (MAX_SALES_YEAR).
  * Concentration values / quantification remarks (columns `resultat`, `code_remarque`) are requested from Hub'Eau for
    sampling years <= 2015 only (MAX_VALUE_YEAR); for later years only station code, date and the limit of quantification
    are requested, so values for 2016+ are never downloaded or read.
  * Station / analysis COUNTS and limit-of-quantification (LQ) summaries are produced for every year 2008-2024.
  * No outcome is compared across the 2017 rule date. The only contrast is the placebo (2010-12 vs 2013-15).

Stages (python3 -I scripts/revival/r48_fr_pesticide_gate.py <stage> ...):
  download     static files (E-Phy open data, BNV-D 2008-2019 community merge [only <=2015 extracted], BNV-D 2015 product file)
  stations     Hub'Eau station list (coordinates, commune, departement)
  hubeau       paged Hub'Eau analysis download per parameter and year
  sales        step B: classification and class tonnages 2008-2015, top substances
  water        step C: stations/analyses per year, LQ over time, share above LQ (<=2015), SD of station changes
  placebo      step E: urban-vs-rural placebo, 2010-12 vs 2013-15
  all          sales + water + placebo, writes results/revival/r48_fr_pesticide_gate.json
Seed 45 for the permutation (500 draws).
"""
import os, sys, io, json, time, zipfile, warnings, argparse, re
from pathlib import Path
import numpy as np
import pandas as pd
import requests

warnings.filterwarnings("ignore")
ROOT = Path("/home/user/zdata/fr_pesticides")
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "revival" / "r48_fr_pesticide_gate.json"
MAX_SALES_YEAR = 2015
MAX_VALUE_YEAR = 2015
SEED = 45
NPERM = 500

# Sandre parameters (verified against Hub'Eau libelle_parametre and the Sandre PAR referential, 2026-11-23)
PARAMS = {"1506": "Glyphosate", "1907": "AMPA", "1105": "Aminotriazole (amitrole)", "1141": "2,4-D",
          "1752": "Chlorates", "5551": "Chlorate de sodium", "1087": "Thiocyanates", "5672": "Thiocyanate d'ammonium",
          "1288": "Triclopyr"}
YEARS = list(range(2008, 2025))
HUBEAU = "https://hubeau.eaufrance.fr/api/v2/qualite_rivieres/"


# ------------------------------------------------------------------ guards
def guard_sales_year(y):
    if int(y) > MAX_SALES_YEAR:
        raise RuntimeError(f"REFUSED: class-level sales for {y} > {MAX_SALES_YEAR} are out of scope for this gate")


def guard_value_year(y):
    if int(y) > MAX_VALUE_YEAR:
        raise RuntimeError(f"REFUSED: concentration values / quantification remarks for {y} > {MAX_VALUE_YEAR}")


def get(url, params=None, tries=6, timeout=60, stream=False):
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, timeout=timeout, stream=stream)
            if r.status_code in (200, 206):
                return r
            last = f"HTTP {r.status_code}"
            if r.status_code in (403, 404, 429 if False else 404):
                return r
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(4 * (i + 1))
    raise RuntimeError(f"GET failed {url} {params}: {last}")


def download_file(url, dest, tries=5):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    for i in range(tries):
        try:
            with requests.get(url, stream=True, timeout=600) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for ch in r.iter_content(1 << 20):
                        f.write(ch)
            return dest
        except Exception as e:  # noqa
            print("retry", url, e)
            time.sleep(5 * (i + 1))
    raise RuntimeError("download failed " + url)


# ------------------------------------------------------------------ stage: download
EPHY_URL = ("https://static.data.gouv.fr/resources/donnees-ouvertes-du-catalogue-e-phy-des-produits-phytopharmaceutiques-"
            "matieres-fertilisantes-et-supports-de-culture-adjuvants-produits-mixtes-et-melanges/20261124-175200/"
            "decisionamm-intrant-format-csv-20261124-utf8.zip")
FUSION_URL = ("https://static.data.gouv.fr/resources/fusion-des-donnees-de-la-bnv-d-2008-a-2019-et-enrichissement/"
              "20210213-192645/bnv-d-2008-2019.zip")
P2015_URL = ("https://static.data.gouv.fr/resources/ventes-de-pesticides-par-departement/20260422-063909/"
             "bnvd-tracabilite-20251125-vente-dpt-produit-2015.csv.gz")


def stage_download():
    z = download_file(EPHY_URL, ROOT / "ephy" / "decisionamm-intrant-format-csv-20261124-utf8.zip")
    if not (ROOT / "ephy" / "csv" / "produits_utf8.csv").exists():
        zipfile.ZipFile(z).extractall(ROOT / "ephy" / "csv")
    fz = download_file(FUSION_URL, ROOT / "bnvd" / "fusion_2008_2019" / "bnv-d-2008-2019.zip")
    ex = ROOT / "bnvd" / "fusion_2008_2019" / "extracted"
    keep = [f"BNV_D_2020/BNVD_{y}.txt" for y in range(2008, MAX_SALES_YEAR + 1)] + [
        "BNV_D_2020/AMM_usages_2018_data.gouv.txt", "BNV_D_2020/BNV-D_eaufrance-metadonnees-vente-20201215.pdf",
        "BNV_D_2020/Regions_Depts.txt"]  # only <=2015 sales files are ever extracted
    with zipfile.ZipFile(fz) as zz:
        for k in keep:
            if not (ex / k).exists():
                zz.extract(k, ex)
    download_file(P2015_URL, ROOT / "bnvd" / "BNVD_TRACABILITE_20251125_VENTE_DPT_PRODUIT_2015.csv.gz")
    print("download done")


# ------------------------------------------------------------------ stage: stations
def stage_stations():
    dest = ROOT / "hubeau" / "stations_pc.parquet"
    if dest.exists():
        return pd.read_parquet(dest)
    rows = []
    # one request per departement keeps every response under the 20000-row window
    deps = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B", "971", "972", "973", "974", "976"]
    for d in deps:
        r = get(HUBEAU + "station_pc", {"code_departement": d, "size": 5000,
                                       "fields": "code_station,libelle_station,latitude,longitude,code_commune,code_departement,code_region,"
                                                 "code_cours_eau,nom_cours_eau,date_creation,date_arret"})
        js = r.json()
        rows += js.get("data", [])
        print("station dep", d, len(js.get("data", [])), flush=True)
        if js.get("count", 0) > len(js.get("data", [])):
            print("WARNING truncated stations", d, js["count"], len(js["data"]))
        time.sleep(0.4)
    df = pd.DataFrame(rows).drop_duplicates("code_station")
    df.to_parquet(dest)
    print("stations", len(df))
    return df


# ------------------------------------------------------------------ stage: hubeau analyses
def _fetch_window(code, d0, d1, fields):
    p = {"code_parametre": code, "date_debut_prelevement": d0, "date_fin_prelevement": d1, "size": 20000, "fields": fields}
    r = get(HUBEAU + "analyse_pc", p)
    js = r.json()
    n = js.get("count", 0)
    time.sleep(0.4)
    if n > 20000:
        return None, n
    return js.get("data", []), n


def _windows(y):
    """whole year, then months, then half-months if the 20000-row window is exceeded"""
    yield f"{y}-01-01", f"{y}-12-31"


def fetch_param_year(code, y):
    dest = ROOT / "hubeau" / "analyses" / f"p{code}_{y}.parquet"
    if dest.exists():
        return
    fields = "code_station,date_prelevement,code_parametre,limite_quantification"
    if y <= MAX_VALUE_YEAR:
        fields += ",resultat,code_remarque"          # values only for pre-rule sampling years
    rows = []
    data, n = _fetch_window(code, f"{y}-01-01", f"{y}-12-31", fields)
    if data is None:
        for m in range(1, 13):
            last = pd.Period(f"{y}-{m:02d}").days_in_month
            data, n = _fetch_window(code, f"{y}-{m:02d}-01", f"{y}-{m:02d}-{last}", fields)
            if data is None:
                for a, b in ((1, 15), (16, last)):
                    data, n = _fetch_window(code, f"{y}-{m:02d}-{a:02d}", f"{y}-{m:02d}-{b:02d}", fields)
                    if data is None:
                        raise RuntimeError(f"window too large {code} {y}-{m} {a}-{b}: {n}")
                    rows += data
            else:
                rows += data
    else:
        rows = data
    df = pd.DataFrame(rows)
    for c in ["code_station", "date_prelevement", "code_parametre", "limite_quantification", "resultat", "code_remarque"]:
        if c not in df.columns and (c in fields):
            df[c] = np.nan
    dest.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(dest)
    print("fetched", code, y, len(df), flush=True)


def stage_hubeau(codes=None):
    for code in (codes or PARAMS):
        for y in YEARS:
            fetch_param_year(code, y)


# ------------------------------------------------------------------ loaders with guards
def load_water(code, y, values=False):
    f = ROOT / "hubeau" / "analyses" / f"p{code}_{y}.parquet"
    if not f.exists():
        return pd.DataFrame()
    df = pd.read_parquet(f)
    if values:
        guard_value_year(y)
    else:
        df = df.drop(columns=[c for c in ("resultat", "code_remarque") if c in df.columns])
    return df


# ------------------------------------------------------------------ B: sales classification
SYN = {"aminotriazole": "amitrole", "glufosinate_ammonium": "glufosinate"}


def load_ephy():
    E = ROOT / "ephy" / "csv"
    prod = pd.read_csv(E / "produits_utf8.csv", sep=";", dtype=str).rename(columns={"numero AMM": "amm"})
    use = pd.read_csv(E / "produits_usages_utf8.csv", sep=";", dtype=str).rename(columns={"numero AMM": "amm"})
    use["culture"] = use["identifiant usage"].str.split("*").str[0].str.strip()
    return prod, use


def official_eaj_2015():
    """AMMs flagged eaj == 'Oui' (emploi autorise dans les jardins) in the official BNV-D 2015 department-product file."""
    p = pd.read_csv(ROOT / "bnvd" / "BNVD_TRACABILITE_20251125_VENTE_DPT_PRODUIT_2015.csv.gz", sep=";", dtype=str)
    guard_sales_year(p.annee.astype(int).max())
    return set(p[p.eaj == "Oui"].amm.unique())


def classify_products(use_official_eaj=True):
    """Product-level classes from the E-Phy snapshot of 2026-11-24 (usage lists of withdrawn products are as at withdrawal).
    Amateur = EAJ mention in E-Phy OR (optionally) eaj flag in the official BNV-D 2015 file."""
    prod, use = load_ephy()
    NA = {"JEVI"}                                     # Jardins, espaces verts, infrastructures: parks, paths, pavements, cemeteries, tracks
    AMA = {"Jardin d'amateur", "Plantes d'intérieur et balcons"}
    NONAG = NA | AMA | {"Adjuvants"}
    g = use.groupby("amm").culture.agg(lambda s: set(s))
    c = pd.DataFrame(index=prod.amm.unique())
    mention = prod.drop_duplicates("amm").set_index("amm")["mentions autorisees"].fillna("")
    gamme = prod.drop_duplicates("amm").set_index("amm")["gamme usage"].fillna("")
    c["eaj"] = (mention.str.contains("Emploi autorisé dans les jardins") | gamme.str.startswith("Amateur")).reindex(c.index).fillna(False)
    c["has_usage"] = c.index.isin(g.index)
    c["na"] = g.map(lambda s: bool(s & NA)).reindex(c.index).fillna(False).astype(bool)
    c["ag"] = g.map(lambda s: bool(s - NONAG)).reindex(c.index).fillna(False).astype(bool)
    c["ama"] = g.map(lambda s: bool(s & AMA)).reindex(c.index).fillna(False).astype(bool)
    NONCROP = NONAG | {"Traitements généraux", "Gazons de graminées", "Arbres et arbustes", "Rosier", "Cultures ornementales",
                       "Cultures florales et plantes vertes", "Bulbes ornementaux", "Forêt"}
    c["noncrop_broad"] = g.map(lambda s: bool(s - NONCROP) is False and bool(s & (NA | {"Traitements généraux"}))).reindex(c.index).fillna(False).astype(bool)
    if use_official_eaj:
        off = official_eaj_2015()
        c = c.reindex(c.index.union(pd.Index(sorted(off))))
        c["eaj"] = c.eaj.fillna(False).astype(bool) | c.index.isin(off)
        for k in ("has_usage", "na", "ag", "ama", "noncrop_broad"):
            c[k] = c[k].fillna(False).astype(bool)

    def f(r):
        if r.eaj or (r.ama and not r.ag and not r.na):
            return "amateur"
        if not r.has_usage:
            return "no_usage_record"
        if r.na and not r.ag:
            return "pro_nonag_only"
        if r.na and r.ag:
            return "pro_nonag_and_ag"
        if r.ag:
            return "pro_ag_only"
        return "other"
    c["cls"] = c.apply(f, axis=1)
    return c


def load_sales_2008_2015():
    ex = ROOT / "bnvd" / "fusion_2008_2019" / "extracted" / "BNV_D_2020"
    out = []
    for y in range(2008, MAX_SALES_YEAR + 1):
        guard_sales_year(y)
        d = pd.read_csv(ex / f"BNVD_{y}.txt", sep="\t", encoding="latin-1", dtype=str)
        d["kg"] = d["quantite_substance"].str.replace(",", ".").astype(float)
        d["annee"] = d["annee"].astype(int)
        out.append(d)
    d = pd.concat(out, ignore_index=True)
    assert d.annee.max() <= MAX_SALES_YEAR
    d["substance"] = d.substance.replace(SYN)
    return d


def stage_sales():
    c = classify_products()
    S = load_sales_2008_2015()
    S = S.merge(c[["cls", "eaj", "noncrop_broad"]], left_on="amm", right_index=True, how="left")
    S["noncrop_broad"] = S.noncrop_broad.fillna(False).astype(bool)
    S["cls"] = S.cls.fillna("amm_not_in_ephy_and_not_eaj2015")
    tab = (S.pivot_table(index="annee", columns="cls", values="kg", aggfunc="sum") / 1000).fillna(0).round(1)
    tot = (S.groupby("annee").kg.sum() / 1000).round(1)
    res = {"tonnes_active_substance_by_class_2008_2015": {int(y): {k: float(v) for k, v in tab.loc[y].items()} for y in tab.index},
           "tonnes_total": {int(y): float(v) for y, v in tot.items()},
           "n_products_by_class_ephy": {k: int(v) for k, v in c.cls.value_counts().items()}}
    c0 = classify_products(use_official_eaj=False)
    S0 = S.drop(columns=["cls", "eaj"]).merge(c0[["cls"]], left_on="amm", right_index=True, how="left")
    S0["cls"] = S0.cls.fillna("amm_not_in_ephy")
    res["amateur_tonnes_ephy_mention_only"] = {int(y): round(float(S0[(S0.annee == y) & (S0.cls == "amateur")].kg.sum() / 1000), 1) for y in range(2008, 2016)}
    # sensitivity: broader non-agricultural usage list (gazon, arbres et arbustes, rosier, ornamental) among professional-only products
    # top substances (annual mean 2008-2015, tonnes) in non-agricultural professional classes
    for name, cl in (("pro_nonag_only", ["pro_nonag_only"]), ("pro_nonag_only_plus_mixed_upper_bound", ["pro_nonag_only", "pro_nonag_and_ag"])):
        s = S[S.cls.isin(cl)].groupby("substance").kg.sum().sort_values(ascending=False) / 1000 / (MAX_SALES_YEAR - 2008 + 1)
        res["top_substances_" + name] = {k: round(float(v), 1) for k, v in s.head(10).items()}
        s2 = S[S.cls.isin(cl) & S.annee.between(2013, 2015)].groupby("substance").kg.sum().sort_values(ascending=False) / 1000 / 3
        res["top_substances_" + name + "_mean_2013_2015"] = {k: round(float(v), 1) for k, v in s2.head(10).items()}
    # sensitivity: broad "no crop usage" professional class (JEVI or Traitements generaux only, not EAJ) = upper bound for ZNA-type use
    B = S[S.noncrop_broad & (S.cls != "amateur")]
    res["sensitivity_broad_noncrop_pro_class_tonnes"] = {int(y): round(float(B[B.annee == y].kg.sum() / 1000), 1) for y in range(2008, 2016)}
    res["sensitivity_broad_noncrop_top_mean_2013_2015"] = {k: round(float(v), 1) for k, v in (B[B.annee.between(2013, 2015)].groupby("substance").kg.sum().sort_values(ascending=False).head(10) / 3000).items()}
    # share of tonnage whose AMM is missing in E-Phy
    res["share_tonnes_amm_not_in_ephy"] = {int(y): round(float(S[(S.annee == y) & (S.cls == "amm_not_in_ephy_and_not_eaj2015")].kg.sum() / S[S.annee == y].kg.sum()), 4) for y in range(2008, 2016)}
    # glyphosate across classes
    gl = S[S.substance == "glyphosate"].pivot_table(index="annee", columns="cls", values="kg", aggfunc="sum").fillna(0) / 1000
    res["glyphosate_tonnes_by_class"] = {int(y): {k: round(float(v), 1) for k, v in gl.loc[y].items()} for y in gl.index}
    # cross-check E-Phy EAJ against the official eaj flag of the 2015 department-product file
    p = pd.read_csv(ROOT / "bnvd" / "BNVD_TRACABILITE_20251125_VENTE_DPT_PRODUIT_2015.csv.gz", sep=";", dtype=str)
    guard_sales_year(p.annee.astype(int).max())
    off = p.groupby("amm").eaj.agg(lambda s: (s == "Oui").any())
    m = pd.DataFrame({"official": off}).join(c0.eaj.rename("ephy"), how="left")
    res["eaj_crosscheck_2015"] = {"n_amm_in_2015_file": int(len(m)), "official_eaj_yes": int(m.official.sum()),
                                  "ephy_eaj_among_official_yes": float(m[m.official].ephy.fillna(False).mean()),
                                  "ephy_eaj_among_official_no": float(m[~m.official].ephy.fillna(False).mean())}
    res["bnvd_geography"] = {"fusion_file_unit": "departement of the point of sale (100 units)", "n_departments": int(S.departement.nunique()),
                             "n_amm": int(S.amm.nunique()), "n_rows_2008_2015": int(len(S))}
    return res


# ------------------------------------------------------------------ C: water
def water_counts():
    out = {}
    st = stage_stations()
    for code in PARAMS:
        rec = {}
        for y in YEARS:
            df = load_water(code, y, values=False)
            if df.empty:
                rec[y] = {"n_analyses": 0, "n_stations": 0}
                continue
            lq = pd.to_numeric(df.limite_quantification, errors="coerce")
            rec[y] = {"n_analyses": int(len(df)), "n_stations": int(df.code_station.nunique()),
                      "lq_n_missing": int(lq.isna().sum()), "lq_min": None if lq.dropna().empty else float(lq.min()),
                      "lq_p25": None if lq.dropna().empty else float(lq.quantile(.25)),
                      "lq_median": None if lq.dropna().empty else float(lq.median()),
                      "lq_p75": None if lq.dropna().empty else float(lq.quantile(.75)),
                      "lq_max": None if lq.dropna().empty else float(lq.max()),
                      "lq_modal": None if lq.dropna().empty else float(lq.mode().iloc[0])}
        out[code] = {"name": PARAMS[code], "by_year": rec}
    return out


def share_above_lq_pre2016():
    """share of analyses with remark code 1 (result > LQ) per year <= 2015 (values allowed)."""
    out = {}
    for code in PARAMS:
        rec = {}
        for y in range(2008, MAX_VALUE_YEAR + 1):
            df = load_water(code, y, values=True)
            if df.empty:
                continue
            rec[y] = {"n": int(len(df)), "share_quantified": round(float((df.code_remarque.astype(str) == "1").mean()), 4),
                      "remark_codes": {k: int(v) for k, v in df.code_remarque.astype(str).value_counts().items()}}
        out[code] = rec
    return out


# ------------------------------------------------------------------ station-year panel (glyphosate, <=2015 only)
def glyphosate_panel(y0=2010, y1=2015):
    guard_value_year(y1)
    d = pd.concat([load_water("1506", y, values=True).assign(year=y) for y in range(y0, y1 + 1)], ignore_index=True)
    d["lq"] = pd.to_numeric(d.limite_quantification, errors="coerce")
    d["res"] = pd.to_numeric(d.resultat, errors="coerce")
    d["q"] = (d.code_remarque.astype(str) == "1").astype(int)             # remark 1 = result above LQ
    # concentration: quantified result; otherwise LQ/2 (standard substitution for left-censored values)
    d["conc"] = np.where(d.q == 1, d.res, d.lq / 2)
    d = d[d.conc > 0].copy()
    d["lc"] = np.log(d.conc)
    return d


def sd_year_to_year(d, min_n=4):
    g = d.groupby(["code_station", "year"]).agg(n=("q", "size"), fq=("q", "mean"), ml=("lc", "mean")).reset_index()
    g = g[g.n >= min_n]
    out = {"min_analyses_per_station_year": min_n, "pairs": {}}
    allf, alll = [], []
    for y in range(int(g.year.min()) + 1, int(g.year.max()) + 1):
        a = g[g.year == y - 1].set_index("code_station"); b = g[g.year == y].set_index("code_station")
        j = a.join(b, lsuffix="0", rsuffix="1", how="inner")
        if len(j) < 5:
            continue
        df_, dl_ = (j.fq1 - j.fq0), (j.ml1 - j.ml0)
        allf += list(df_); alll += list(dl_)
        out["pairs"][f"{y-1}->{y}"] = {"n_stations": int(len(j)), "sd_change_quantification_freq": round(float(df_.std()), 4),
                                       "sd_change_mean_log_conc": round(float(dl_.std()), 4),
                                       "mean_change_freq": round(float(df_.mean()), 4), "mean_change_log": round(float(dl_.mean()), 4)}
    out["pooled"] = {"n_station_pairs": len(allf), "sd_change_quantification_freq": round(float(np.std(allf, ddof=1)), 4),
                     "sd_change_mean_log_conc": round(float(np.std(alll, ddof=1)), 4)}
    return out


# ------------------------------------------------------------------ E: placebo
def urban_share():
    f = ROOT / "landcover" / "clc_5postes_commune_metropole.csv"
    c = pd.read_csv(f, sep=";", skiprows=[1, 2], dtype=str)
    c.columns = ["com", "annee", "base", "clc1", "clc2", "clc3", "clc4", "clc5"]
    c = c[c.com != "NUM_COM"]
    for k in ["clc1", "clc2", "clc3", "clc4", "clc5"]:
        c[k] = c[k].astype(float)
    c = c[c.annee == "2012"].copy()
    c["urban_share"] = c.clc1 / (c[["clc1", "clc2", "clc3", "clc4", "clc5"]].sum(axis=1))
    return c[["com", "urban_share"]]


def fd_coef(df, ycol, ucol="urban"):
    """OLS of first difference on urban dummy with département-clustered SE (= station FE + period FE two-period model)."""
    import pyfixest as pf
    r = pf.feols(f"{ycol} ~ {ucol}", data=df, vcov={"CRV1": "dep"})
    return float(r.coef()[ucol]), float(r.se()[ucol]), r


def stage_placebo():
    st = stage_stations()
    d = glyphosate_panel(2010, 2015)
    d["per"] = np.where(d.year <= 2012, 0, 1)
    p = d.groupby(["code_station", "per"]).agg(n=("q", "size"), fq=("q", "mean"), ml=("lc", "mean")).unstack("per")
    p.columns = [f"{a}{b}" for a, b in p.columns]
    p = p.dropna()
    p = p[(p.n0 >= 4) & (p.n1 >= 4)].reset_index()
    p["d_fq"] = p.fq1 - p.fq0
    p["d_ml"] = p.ml1 - p.ml0
    p = p.merge(st[["code_station", "code_commune", "code_departement", "code_region"]], on="code_station", how="left")
    u = urban_share()
    p = p.merge(u, left_on="code_commune", right_on="com", how="left")
    res = {"definition": "placebo contrast: (urban top quartile) minus (rural bottom half), change from 2010-12 to 2013-15; station FE (first difference), SE clustered by departement",
           "n_stations_with_both_periods_ge4": int(len(p)), "n_with_urban_share": int(p.urban_share.notna().sum()),
           "share_station_commune_unmatched_clc": round(float(p.urban_share.isna().mean()), 4)}
    p = p.dropna(subset=["urban_share", "code_departement"]).copy()
    q75 = p.urban_share.quantile(.75); q50 = p.urban_share.quantile(.50)
    sel = p[(p.urban_share >= q75) | (p.urban_share <= q50)].copy()
    sel["urban"] = (sel.urban_share >= q75).astype(int)
    sel["dep"] = sel.code_departement
    res.update({"urban_share_q50": round(float(q50), 4), "urban_share_q75": round(float(q75), 4),
                "n_urban": int(sel.urban.sum()), "n_rural": int((1 - sel.urban).sum()), "n_stations": int(len(sel)),
                "n_departements": int(sel.dep.nunique()),
                "mean_urban_share_urban_group": round(float(sel[sel.urban == 1].urban_share.mean()), 4),
                "mean_urban_share_rural_group": round(float(sel[sel.urban == 0].urban_share.mean()), 4)})
    rng = np.random.default_rng(SEED)
    for ycol, name in (("d_fq", "quantification_frequency"), ("d_ml", "mean_log_concentration")):
        b, se, r = fd_coef(sel, ycol)
        ci = r.confint().loc["urban"].tolist()
        # permutation of the urban label across stations (500 draws)
        n1 = int(sel.urban.sum()); idx = np.arange(len(sel)); y = sel[ycol].values
        perm = []
        for _ in range(NPERM):
            lab = np.zeros(len(sel)); lab[rng.permutation(idx)[:n1]] = 1
            perm.append(y[lab == 1].mean() - y[lab == 0].mean())      # identical to the OLS coefficient on the dummy
        perm = np.array(perm)
        res[name] = {"coef": round(b, 4), "se_clustered_dep": round(se, 4), "ci95_clustered": [round(ci[0], 4), round(ci[1], 4)],
                     "permutation_sd": round(float(perm.std(ddof=1)), 4), "permutation_p_two_sided": round(float((np.abs(perm) >= abs(b)).mean()), 3),
                     "permutation_q025_q975": [round(float(np.quantile(perm, .025)), 4), round(float(np.quantile(perm, .975)), 4)],
                     "sd_of_outcome_change_across_stations": round(float(sel[ycol].std()), 4),
                     "mde_80pct_power_clustered": round(float(2.8 * se), 4), "mde_80pct_power_permutation": round(float(2.8 * perm.std(ddof=1)), 4)}
    # mean levels for scale
    res["scale"] = {"mean_quantification_freq_2010_12": round(float(sel.fq0.mean()), 4), "mean_quantification_freq_2013_15": round(float(sel.fq1.mean()), 4),
                    "mean_log_conc_2010_12": round(float(sel.ml0.mean()), 4), "mean_log_conc_2013_15": round(float(sel.ml1.mean()), 4)}
    return res


# ------------------------------------------------------------------ D: exposure data
def stage_exposure():
    st = stage_stations()
    res = {"stations_total": int(len(st)), "stations_with_coordinates": int(st.latitude.notna().sum()),
           "stations_with_commune_code": int(st.code_commune.notna().sum())}
    u = urban_share()
    res["clc2012_communes"] = int(len(u))
    res["stations_matched_to_clc2012_commune"] = int(st.code_commune.isin(set(u.com)).sum())
    # Ile-de-France "Objectif zero pesticide" regional survey snapshots (data.iledefrance.fr); no per-commune adoption year,
    # only the practice level reported at the snapshot (cat_usage 1 = total zero, 2 = zero except constrained spaces, 3 = reduction, 4 = usual, 5 = not stated)
    for yr in (2014, 2015):
        f = ROOT / "communes" / "idf_zero_pesticide" / f"objectif-zero-pesticide-en-ile-de-france-{yr}.csv"
        if not f.exists():
            continue
        z = pd.read_csv(f, sep=";", encoding="utf-8-sig")
        z.columns = [c.lower() for c in z.columns]
        z["nom_usage"] = z.nom_usage.astype(str).str.strip("[]'\" ")
        vc = z.nom_usage.value_counts()
        res[f"idf_zero_pesticide_snapshot_{yr}"] = {"n_communes": int(len(z)), "by_level": {str(k): int(v) for k, v in vc.items()},
                                                    "zero_total_or_zero_except_constraints": int(z.cat_usage.isin([1, 2]).sum())}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage")
    ap.add_argument("--codes", default=None)
    a = ap.parse_args()
    if a.stage == "download":
        stage_download()
    elif a.stage == "stations":
        stage_stations()
    elif a.stage == "hubeau":
        stage_hubeau(a.codes.split(",") if a.codes else None)
    elif a.stage == "sales":
        print(json.dumps(stage_sales(), indent=1, ensure_ascii=False))
    elif a.stage == "water":
        print(json.dumps(water_counts(), indent=1)[:3000])
    elif a.stage == "placebo":
        print(json.dumps(stage_placebo(), indent=1))
    elif a.stage == "exposure":
        print(json.dumps(stage_exposure(), indent=1))
    elif a.stage == "all":
        R = {"gate": "r48 France loi Labbe feasibility; pre-rule data only; no comparison across 2017",
             "guards": {"MAX_SALES_YEAR": MAX_SALES_YEAR, "MAX_VALUE_YEAR": MAX_VALUE_YEAR, "seed": SEED, "n_permutations": NPERM}}
        R["B_sales"] = stage_sales()
        R["C_water_counts_lq"] = water_counts()
        R["C_share_quantified_le2015"] = share_above_lq_pre2016()
        d = glyphosate_panel(2010, 2015)
        R["C_sd_year_to_year_glyphosate_2010_2015"] = {"min_n_4": sd_year_to_year(d, 4), "min_n_1": sd_year_to_year(d, 1),
                                                       "n_analyses": int(len(d)), "n_stations": int(d.code_station.nunique())}
        R["D_exposure"] = stage_exposure()
        R["E_placebo"] = stage_placebo()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        json.dump(R, open(OUT, "w"), indent=1, ensure_ascii=False)
        print("wrote", OUT)
    else:
        sys.exit("unknown stage")


if __name__ == "__main__":
    main()
