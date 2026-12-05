"""R52b wastewater gate, phase 1 COUNTS from NON-EEA hosts (the EEA hosts returned HTTP 503 on 2026-12-05).

Run:  python3 -I scripts/revival/r52b_wastewater_counts_alt.py <stage>
  stages:  fetch_fr_plants | fetch_hubeau | fetch_small | counts | all_counts

Output of `counts`: results/revival/r52b_wastewater_counts_alt.json

NO effect is estimated, no water-quality value is compared before/after any upgrade, and no concentration statistic is
printed or stored. River data are reduced to PRESENCE of at least one analysis per (station, parameter, year): the
Hub'Eau request asks only for `code_station,date_prelevement` (no `resultat` field); GRQA is read for the columns
site id, parameter, date/year only (the value column is never loaded).

Sources (all downloaded into /home/user/zdata/wastewater/<source>/, see SOURCES.md in each folder)
  fr_sandre_odp/   French plant register, yearly layers 2016-2023 + current (Sandre WFS, services.sandre.eaufrance.fr/geo/odp)
  hubeau/          French river stations + years-with-analysis for ammonium(1335) BOD5(1313) PO4(1433) total P(1350) nitrate(1340)
  england_uwwtd/   England UWWTD Article 15 returns (Defra/EA on s3 data.defra.gov.uk), data as at 2020-12-31 and 2022-12-31
  hydrowaste/      HydroWASTE v1.0 (global plants, single snapshot, Dec 2021)
  grqa/            GRQA v1.4 (Zenodo 15335450), includes EEA Waterbase-derived records
  rivers/hydrorivers_eu/  HydroRIVERS (already present from phase 1)
"""
import os, sys, time, json, io, math, zipfile, re, glob
import numpy as np
import pandas as pd
import requests

REPO = "/home/user/Public-Procurement-Control-Surface"
ROOT = "/home/user/zdata/wastewater"
OUT = f"{REPO}/results/revival/r52b_wastewater_counts_alt.json"
SANDRE = "https://services.sandre.eaufrance.fr/geo/odp"
HUBEAU = "https://hubeau.eaufrance.fr/api/v2/qualite_rivieres/"
# Sandre parameter codes (labels checked against Hub'Eau libelle_parametre, see fetch_hubeau)
HB_PARAMS = {"1335": "ammonium", "1313": "BOD5", "1433": "orthophosphates", "1350": "total_phosphorus", "1340": "nitrates"}
HB_YEARS = list(range(1960, 2025))


def get(url, params=None, tries=6, timeout=120):
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code in (200, 206):
                return r
            last = f"HTTP {r.status_code}"
            if r.status_code in (400, 403, 404):
                break
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"GET failed {url} {params}: {last}")


# --------------------------------------------------------------------------------------------- fetch: France plants
def fetch_fr_plants():
    out = f"{ROOT}/fr_sandre_odp"
    os.makedirs(out, exist_ok=True)
    layers = [f"SysTraitementEauxUsees_{y}" for y in range(2016, 2024)] + ["SysTraitementEauxUsees"]
    for ly in layers:
        f = f"{out}/{ly}.csv"
        if os.path.exists(f):
            continue
        parts, start, page = [], 0, 5000
        while True:
            r = get(SANDRE, {"REQUEST": "GetFeature", "service": "WFS", "VERSION": "2.0.0", "TYPENAMES": "sa:" + ly,
                             "outputFormat": "text/csv", "COUNT": page, "STARTINDEX": start, "SRSNAME": "EPSG:4326"}, timeout=180)
            txt = r.content.decode("utf-8", errors="replace")
            df = pd.read_csv(io.StringIO(txt), dtype=str)
            print(ly, start, len(df), flush=True)
            if len(df) == 0:
                break
            parts.append(df)
            if len(df) < page:
                break
            start += page
            time.sleep(2)
        pd.concat(parts).to_csv(f, index=False)
        time.sleep(3)


# --------------------------------------------------------------------------------------------- fetch: Hub'Eau
def hb_stations():
    dest = f"{ROOT}/hubeau/stations_pc.parquet"
    if os.path.exists(dest):
        return pd.read_parquet(dest)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    rows = []
    deps = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B", "971", "972", "973", "974", "976"]
    for d in deps:
        js = get(HUBEAU + "station_pc", {"code_departement": d, "size": 5000,
                                       "fields": "code_station,libelle_station,latitude,longitude,code_commune,code_departement,code_cours_eau,"
                                                 "nom_cours_eau,date_creation,date_arret"}).json()
        rows += js.get("data", [])
        if js.get("count", 0) > len(js.get("data", [])):
            print("WARNING truncated stations", d, js["count"], len(js["data"]))
        time.sleep(0.4)
    df = pd.DataFrame(rows).drop_duplicates("code_station")
    df.to_parquet(dest)
    print("stations", len(df))
    return df


def _hb_window(code, d0, d1):
    """returns list of (station, date) for the window, splitting the window if more than 20000 rows"""
    p = {"code_parametre": code, "date_debut_prelevement": d0, "date_fin_prelevement": d1, "size": 20000,
         "fields": "code_station,date_prelevement"}          # NO result field is requested
    js = get(HUBEAU + "analyse_pc", p).json()
    n = js.get("count", 0)
    time.sleep(0.3)
    if n <= 20000:
        return [(x["code_station"], x["date_prelevement"][:10]) for x in js.get("data", [])]
    a, b = pd.Timestamp(d0), pd.Timestamp(d1)
    if (b - a).days < 1:
        raise RuntimeError(f"single day exceeds window {code} {d0} {n}")
    mid = a + (b - a) / 2
    left = _hb_window(code, str(a.date()), str(mid.date()))
    right = _hb_window(code, str((mid + pd.Timedelta(days=1)).date()), str(b.date()))
    return left + right


def fetch_hubeau():
    hb_stations()
    os.makedirs(f"{ROOT}/hubeau/presence", exist_ok=True)
    for code, name in HB_PARAMS.items():
        dest = f"{ROOT}/hubeau/presence/{code}_{name}_station_year.parquet"
        if os.path.exists(dest):
            continue
        recs = []
        for y in HB_YEARS:
            rows = _hb_window(code, f"{y}-01-01", f"{y}-12-31")
            if rows:
                df = pd.DataFrame(rows, columns=["code_station", "date"])
                g = df.groupby("code_station").size().reset_index(name="n_analyses")
                g["year"] = y
                g["code_parametre"] = code
                recs.append(g)
            print(code, name, y, len(rows), flush=True)
        pd.concat(recs).to_parquet(dest)


if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else ""
    if st == "fetch_fr_plants":
        fetch_fr_plants()
    elif st == "fetch_hubeau":
        fetch_hubeau()
    else:
        print(__doc__)
