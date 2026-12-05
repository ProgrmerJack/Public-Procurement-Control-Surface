"""R52b wastewater gate, phase 1 COUNTS from NON-EEA hosts (the EEA hosts returned HTTP 503 on 2026-12-05).

Run:  python3 -I scripts/revival/r52b_wastewater_counts_alt.py <stage>
  stages:  fetch_fr_plants | fetch_hubeau [codes] [asc|desc] | assemble_hubeau | reduce_grqa | counts
  (HydroWASTE, England ODS files and GRQA zips were fetched with curl, URLs and checksums in each SOURCES.md; `counts` is the only stage that
   writes the JSON, takes about 1 minute, and needs all of the above on disk)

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
from scipy.spatial import cKDTree

REPO = "/home/user/Public-Procurement-Control-Surface"
ROOT = "/home/user/zdata/wastewater"
OUT = f"{REPO}/results/revival/r52b_wastewater_counts_alt.json"
SANDRE = "https://services.sandre.eaufrance.fr/geo/odp"
HUBEAU = "https://hubeau.eaufrance.fr/api/v2/qualite_rivieres/"
# Sandre parameter codes (labels checked against Hub'Eau libelle_parametre, see fetch_hubeau)
HB_PARAMS = {"1335": "ammonium", "1313": "BOD5", "1433": "orthophosphates", "1350": "total_phosphorus", "1340": "nitrates"}
HB_YEARS = list(range(2000, 2025))


def get(url, params=None, tries=6, timeout=45):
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
        print("station dep", d, len(js.get("data", [])), flush=True)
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


def fetch_hubeau(codes=None, order="asc"):
    """one small parquet per (parameter, year) in hubeau/presence/y/; several workers can run with different order (asc/desc)."""
    hb_stations()
    os.makedirs(f"{ROOT}/hubeau/presence/y", exist_ok=True)
    years = HB_YEARS if order == "asc" else HB_YEARS[::-1]
    for code, name in HB_PARAMS.items():
        if (codes and code not in codes) or code == "1340":
            continue
        for y in years:
            f = f"{ROOT}/hubeau/presence/y/{code}_{y}.parquet"
            if os.path.exists(f):
                continue
            rows = _hb_window(code, f"{y}-01-01", f"{y}-12-31")
            df = pd.DataFrame(rows, columns=["code_station", "date"])
            g = df.groupby("code_station").size().reset_index(name="n_analyses")
            g["year"] = y
            g["code_parametre"] = code
            g.to_parquet(f)
            print(code, name, y, len(rows), flush=True)


def assemble_hubeau():
    for code, name in HB_PARAMS.items():
        fs = sorted(glob.glob(f"{ROOT}/hubeau/presence/y/{code}_*.parquet"))
        if not fs:
            continue
        pd.concat([pd.read_parquet(f) for f in fs]).to_parquet(f"{ROOT}/hubeau/presence/{code}_{name}_station_year.parquet")
        print("assembled", code, len(fs), "years")


# --------------------------------------------------------------------------------------------- reduce: GRQA
GRQA_PARAMS = ["NH4N", "TAN", "BOD5", "BOD", "DIP", "TP", "NO3N"]
GRQA_COLS = ["site_id", "lat_wgs84", "lon_wgs84", "obs_date", "site_country", "source"]   # the value columns are never loaded


def reduce_grqa():
    """GRQA parameter file -> (site, year, source) presence table; value / flag columns are not read."""
    src = f"{ROOT}/grqa/extracted/GRQA_data"
    out = f"{ROOT}/grqa/presence"
    os.makedirs(out, exist_ok=True)
    for prm in GRQA_PARAMS:
        dest = f"{out}/{prm}_site_year.parquet"
        if os.path.exists(dest):
            continue
        parts = []
        for ch in pd.read_csv(f"{src}/{prm}_GRQA.csv", sep=";", usecols=GRQA_COLS, chunksize=1_000_000, dtype=str):
            ch["year"] = pd.to_numeric(ch["obs_date"].str[:4], errors="coerce")
            ch = ch.dropna(subset=["year"])
            ch["year"] = ch["year"].astype(int)
            g = ch.groupby(["site_id", "site_country", "source", "year"], as_index=False).agg(
                lat=("lat_wgs84", "first"), lon=("lon_wgs84", "first"), n_obs=("obs_date", "size"))
            parts.append(g)
            print(prm, len(g), flush=True)
        df = pd.concat(parts).groupby(["site_id", "site_country", "source", "year"], as_index=False).agg(
            lat=("lat", "first"), lon=("lon", "first"), n_obs=("n_obs", "sum"))
        df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
        df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
        df.to_parquet(dest)
        print("wrote", dest, len(df), flush=True)


# ============================================================================================= COUNTS
FR_ROUNDS = {y: f"SysTraitementEauxUsees_{y}" for y in range(2016, 2024)}
FR_ROUNDS[2024] = "SysTraitementEauxUsees"          # current layer, titled "2024" in the WFS capabilities
SCOPE_EH = 2000                                       # UWWTD scope threshold (population equivalents)
CAP_RATIO, CAP_ABS = 1.25, 500                        # capacity-extension proxy (NOT a treatment-level increase)
PERIODS = {"2016-2018": (2016, 2018), "2019-2021": (2019, 2021), "2022-2024": (2022, 2024)}
RADII = [5, 10, 20]
MIN_Y = 3
ISO = {"Austria": "AT", "Belgium": "BE", "Bulgaria": "BG", "Croatia": "HR", "Cyprus": "CY", "Czechia": "CZ", "Denmark": "DK",
       "Estonia": "EE", "Finland": "FI", "France": "FR", "Germany": "DE", "Greece": "GR", "EL": "GR", "Hungary": "HU",
       "Ireland": "IE", "Italy": "IT", "Latvia": "LV", "Lithuania": "LT", "Luxembourg": "LU", "Malta": "MT",
       "Netherlands (the)": "NL", "Netherlands": "NL", "Poland": "PL", "Portugal": "PT", "Romania": "RO", "Slovakia": "SK",
       "Slovenia": "SI", "Spain": "ES", "Sweden": "SE", "SWEDEN": "SE", "Norway": "NO", "Switzerland": "CH", "Iceland": "IS",
       "Serbia": "RS", "Macedonia (the former Yugoslav Republic of)": "MK", "United Kingdom": "GB", "UK": "GB"}
EU27 = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
        "PL", "PT", "RO", "SK", "SI", "ES", "SE"}


def iso2(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    x = str(x).strip()
    return ISO.get(x, x if len(x) == 2 else None)


def xyz(lat, lon):
    lat, lon = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]


def chord(km):
    return 2 * np.sin(km / (2 * 6371.0088))


def hav_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(a))


# --------------------------------------------------------------------------------------------- A. plants
def a_hydrowaste():
    d = pd.read_csv(f"{ROOT}/hydrowaste/extracted/HydroWASTE_v10.csv", encoding="latin-1")
    eu = d[d["SOURCE"] == 1]
    res = {"status": "FILE", "n_plants_world": int(len(d)), "n_plants_europe_source": int(len(eu)),
           "reference_year_europe": "2017 (EEA Waterbase-UWWTD; OPENED in Ehalt Macedo et al. 2022, ESSD 14:559)",
           "snapshot_only": True,
           "level_europe": eu["LEVEL"].value_counts().to_dict(),
           "level_reported_vs_estimated_europe": eu["QUAL_LEVEL"].value_counts().to_dict(),
           "plants_by_country_europe": eu["CNTRY_ISO"].value_counts().to_dict(),
           "fields": "WASTE_ID, ORG_ID (national id), LAT/LON_WWTP, LAT/LON_OUT (estimated outfall), STATUS, POP_SERVED, WASTE_DIS, DESIGN_CAP, LEVEL(Primary/Secondary/Advanced), QUAL_*, HYRIV_ID",
           "year_of_commissioning_or_upgrade": "not in file"}
    return res, eu


def read_ods(path):
    """minimal ODS reader (zip + content.xml); returns {sheet: rows}. Downloaded files are treated as data only."""
    import xml.etree.ElementTree as ET
    T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
    O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
    X = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
    root = ET.fromstring(zipfile.ZipFile(path).read("content.xml"))
    sheets = {}
    for tb in root.iter(T + "table"):
        rows = []
        for tr in tb.iter(T + "table-row"):
            rr = int(tr.get(T + "number-rows-repeated", "1"))
            cells = []
            for c in tr:
                if c.tag not in (T + "table-cell", T + "covered-table-cell"):
                    continue
                rep = int(c.get(T + "number-columns-repeated", "1"))
                vt = c.get(O + "value-type")
                if vt in ("float", "percentage", "currency"):
                    v = c.get(O + "value")
                elif vt == "date":
                    v = c.get(O + "date-value")
                else:
                    ps = c.findall(X + "p")
                    v = " ".join("".join(q.itertext()) for q in ps) if ps else None
                    v = v or None
                cells += [v] * min(rep, 200)
            while cells and cells[-1] is None:
                cells.pop()
            if rr > 1000 and not cells:
                continue
            rows += [cells] * min(rr, 5)
        while rows and not rows[-1]:
            rows.pop()
        sheets[tb.get(T + "name")] = rows
    return sheets


def eng_level(d):
    f = lambda c: (d[c].astype(str).str.strip() == "-1")
    lev = np.where(f("uwwSecondaryTreatment"), 1, np.where(f("uwwPrimaryTreatment"), 0, -1))
    lev = lev + np.where((lev >= 1) & (f("uwwNRemoval") | f("uwwPRemoval")), 1, 0) + np.where((lev >= 1) & f("uwwNRemoval") & f("uwwPRemoval"), 1, 0)
    return pd.Series(lev, index=d.index)


def a_england():
    def tp(f):
        r = read_ods(f"{ROOT}/england_uwwtd/{f}")["T_UWWTPS"]
        d = pd.DataFrame([x + [None] * (len(r[0]) - len(x)) for x in r[1:]], columns=r[0])
        d["lat"] = pd.to_numeric(d["uwwLatitude"], errors="coerce")
        d["lon"] = pd.to_numeric(d["uwwLongitude"], errors="coerce")
        d["cap"] = pd.to_numeric(d["uwwCapacity"], errors="coerce")
        d["level"] = eng_level(d)
        return d.drop_duplicates("uwwCode").set_index("uwwCode")
    a, b = tp("Article15_13Dec2022.ods"), tp("UWWTR_Art15_24thOct2024.ods")
    com = a.index.intersection(b.index)
    la, lb = a.loc[com, "level"], b.loc[com, "level"]
    up, dn = (lb > la), (lb < la)
    kind = lambda x, y: int(((la == x) & (lb == y)).sum())
    ev = b.loc[com[up]].copy()
    ev["event_year"] = 2022
    res = {"rounds": {"2020 (data as at 2020-12-31, file updated 2022-12-13)": int(len(a)),
                      "2022 (data as at 2022-12-31, file updated 2024-10-24)": int(len(b))},
           "id_persistence": {"codes_in_both_rounds": int(len(com)), "only_2020": int(len(a.index.difference(b.index))),
                              "only_2022": int(len(b.index.difference(a.index)))},
           "level_definition": "0 primary only; 1 secondary; 2 secondary + (N or P removal); 3 secondary + N + P (flags -1 = yes)",
           "level_distribution": {"2020": a["level"].value_counts().sort_index().to_dict(), "2022": b["level"].value_counts().sort_index().to_dict()},
           "upgrade_events_2020_to_2022": {"total_increases": int(up.sum()), "1_to_2": kind(1, 2), "2_to_3": kind(2, 3), "1_to_3": kind(1, 3),
                                          "decreases_(reporting-change_indicator)": int(dn.sum()),
                                          "share_of_plants_with_any_level_change": round(float((up | dn).mean()), 4),
                                          "new_codes_2022": int(len(b.index.difference(a.index))), "closed_codes": int(len(a.index.difference(b.index)))},
           "period": "one transition only (2020 -> 2022); events cannot have 3 years after in any station series that ends 2023-2024",
           "coordinates": "plant lat/lon and discharge points (T_DischargePoints dcpLatitude/dcpLongitude) in file; capacity uwwCapacity; no commissioning date (uwwBeginLife empty)"}
    return res, ev


def fr_load():
    out = {}
    for yr, ly in FR_ROUNDS.items():
        d = pd.read_csv(f"{ROOT}/fr_sandre_odp/{ly}.csv", dtype=str)
        d = d.drop_duplicates("CdOuvrageDepollution")
        g = lambda c: d[c] if c in d.columns else pd.Series([None] * len(d), index=d.index)
        o = pd.DataFrame({"code": d["CdOuvrageDepollution"], "name": g("NomOuvrageDepollution"),
                          "nature": g("CdNatureSystTraitementEauxUsees"),
                          "lat": pd.to_numeric(g("LatWGS84OuvrageDepollution"), errors="coerce"),
                          "lon": pd.to_numeric(g("LongWGS84OuvrageDepollution"), errors="coerce"),
                          "rej_lat": pd.to_numeric(g("LatWGS84OuvrageRejet"), errors="coerce"),
                          "rej_lon": pd.to_numeric(g("LonWGS84OuvrageRejet"), errors="coerce"),
                          "cap": pd.to_numeric(g("CapaciteNom"), errors="coerce"),
                          "agglo": g("CdAgglomerationAssainissement"), "dep": g("CdDepartement"),
                          "com": g("CdCommunePrincipale") if "CdCommunePrincipale" in d else g("CdCommune"),
                          "comname": g("LbCommunePrincipale") if "LbCommunePrincipale" in d else g("LbCommune")})
        o["ms"] = pd.to_datetime(g("DateMiseServiceOuvrageDepollution").astype(str).str.replace("/", "-"), errors="coerce")
        o["ms_year"] = o["ms"].dt.year.where(o["ms"].dt.year > 1900)
        o["round"] = yr
        out[yr] = o.set_index("code")
    return out


def a_france():
    P = fr_load()
    rounds = sorted(P)
    per_round = {}
    for y in rounds:
        d = P[y]
        per_round[y] = {"plants": int(len(d)), "urban_nature_1": int((d.nature == "1").sum()),
                        "capacity_ge_2000_EH": int((d.cap >= SCOPE_EH).sum()),
                        "urban_and_ge_2000_EH": int(((d.nature == "1") & (d.cap >= SCOPE_EH)).sum()),
                        "with_plant_coordinates": int(d.lat.notna().sum()), "with_discharge_coordinates": int(d.rej_lat.notna().sum()),
                        "with_commissioning_date_after_1900": int(d.ms_year.notna().sum())}
    ev_rows, trans = [], {}
    for i in range(1, len(rounds)):
        t0, t1 = rounds[i - 1], rounds[i]
        a, b = P[t0], P[t1]
        new = b.index.difference(a.index)
        closed = a.index.difference(b.index)
        both = a.index.intersection(b.index)
        # spatial predecessor search (closed plants <= 2 km)
        cl = a.loc[closed].dropna(subset=["lat", "lon"])
        tree = cKDTree(xyz(cl.lat, cl.lon)) if len(cl) else None
        closed_by_agglo = a.loc[closed].groupby("agglo").size().to_dict()
        n_new_genuine = 0
        for c in new:
            r = b.loc[c]
            yrc = r.ms_year
            genuine = (not np.isnan(yrc)) and (yrc >= t1 - 1)
            pred_agglo = isinstance(r.agglo, str) and r.agglo in closed_by_agglo
            pred_sp = False
            if tree is not None and not np.isnan(r.lat):
                pred_sp = len(tree.query_ball_point(xyz([r.lat], [r.lon])[0], chord(2.0))) > 0
            typ = ("replacement" if (pred_agglo or pred_sp) else "new_no_predecessor") if genuine else "late_registered"
            ev_rows.append({"code": c, "round_from": t0, "round_to": t1, "type": typ, "genuine_date": bool(genuine),
                            "pred_agglo": bool(pred_agglo), "pred_spatial": bool(pred_sp),
                            "event_year": int(yrc) if genuine else t1, "nature": r.nature, "cap": r.cap,
                            "lat": r.lat, "lon": r.lon, "agglo": r.agglo, "dep": r.dep, "com": r.com, "comname": r.comname,
                            "scope": bool(r.nature == "1" and r.cap >= SCOPE_EH)})
        # capacity extension proxy among persisting codes
        ca, cb = a.loc[both, "cap"], b.loc[both, "cap"]
        ext_mask = (cb >= CAP_RATIO * ca) & ((cb - ca) >= CAP_ABS)
        for c in both[ext_mask.values]:
            r = b.loc[c]
            ev_rows.append({"code": c, "round_from": t0, "round_to": t1, "type": "capacity_extension_proxy", "genuine_date": True,
                            "pred_agglo": False, "pred_spatial": False, "event_year": t1, "nature": r.nature, "cap": r.cap,
                            "lat": r.lat, "lon": r.lon, "agglo": r.agglo, "dep": r.dep, "com": r.com, "comname": r.comname,
                            "scope": bool(r.nature == "1" and r.cap >= SCOPE_EH)})
        trans[f"{t0}->{t1}"] = {"new_codes": int(len(new)), "closed_codes": int(len(closed)), "persisting_codes": int(len(both)),
                                "share_of_persisting_codes_with_changed_capacity": round(float((ca != cb).mean()), 4),
                                "share_of_persisting_codes_with_changed_agglomeration_code": round(float((a.loc[both, "agglo"] != b.loc[both, "agglo"]).mean()), 4)}
    ev = pd.DataFrame(ev_rows)
    # discharge coordinates: take from the 2020/2021 layers when present (later layers dropped the fields)
    rej = pd.concat([P[2020][["rej_lat", "rej_lon"]], P[2021][["rej_lat", "rej_lon"]]]).dropna()
    rej = rej[~rej.index.duplicated()]
    ev = ev.merge(rej, how="left", left_on="code", right_index=True)
    ev["ev_lat"] = ev["rej_lat"].fillna(ev["lat"])
    ev["ev_lon"] = ev["rej_lon"].fillna(ev["lon"])
    ev["coord_source"] = np.where(ev["rej_lat"].notna(), "discharge_point", "plant")
    # summaries
    def per_period(sub):
        o = {}
        for pn, (y0, y1) in PERIODS.items():
            m = sub[(sub.round_to >= y0) & (sub.round_to <= y1)]
            o[pn] = int(len(m))
        return o
    types = {}
    for typ in ["replacement", "new_no_predecessor", "late_registered", "capacity_extension_proxy"]:
        for scope in (False, True):
            sub = ev[(ev.type == typ) & (ev.scope if scope else True)]
            types[f"{typ}{'_scope_urban_ge2000EH' if scope else '_all'}"] = {"total": int(len(sub)), "by_period": per_period(sub),
                                                                           "by_transition": sub.groupby("round_to").size().to_dict()}
    new_all = ev[ev.type.isin(["replacement", "new_no_predecessor", "late_registered"])]
    res = {"source": "Sandre WFS layers SysTraitementEauxUsees_<year> (2016-2023) and current layer (2024)", "rounds": rounds,
           "plants_per_round": per_round, "transitions": trans,
           "event_definition": ("replacement = a plant code absent in the previous yearly layer and present in this one, with a commissioning date in the "
                                "round year or the year before, and a plant of the SAME agglomeration code (previous layer, absent now) or within 2 km that "
                                "disappeared in the same transition; new_no_predecessor = same but no predecessor (new/extra plant); late_registered = new code "
                                "whose commissioning date is older than round-1 (register/reporting change, not a build); capacity_extension_proxy = persisting "
                                "code with capacity up by >=25% and >=500 EH. The layers carry NO treatment-level field, so treatment-level increases cannot be "
                                "counted for France."),
           "events": types,
           "share_new_codes_late_registered": round(float((new_all.type == "late_registered").mean()), 4) if len(new_all) else None,
           "largest_single_transition_share_of_all_new_codes": round(float(new_all.groupby("round_to").size().max() / len(new_all)), 4) if len(new_all) else None,
           "largest_single_department_share_of_replacement_events": (lambda s: round(float(s.max() / s.sum()), 4) if len(s) else None)(ev[ev.type == "replacement"].groupby("dep").size()),
           }
    return res, ev, P


# --------------------------------------------------------------------------------------------- B. stations
def load_presence_hubeau(code):
    f = glob.glob(f"{ROOT}/hubeau/presence/{code}_*_station_year.parquet")
    if not f:
        return None
    d = pd.read_parquet(f[0])
    st = pd.read_parquet(f"{ROOT}/hubeau/stations_pc.parquet")[["code_station", "latitude", "longitude", "code_departement"]]
    d = d.merge(st, on="code_station", how="left")
    return d.rename(columns={"code_station": "site", "latitude": "lat", "longitude": "lon"})[["site", "year", "n_analyses", "lat", "lon", "code_departement"]]


def load_presence_grqa(prm, waterbase_only=False, europe=True):
    d = pd.read_parquet(f"{ROOT}/grqa/presence/{prm}_site_year.parquet")
    d["cc"] = d["site_country"].map(iso2)
    if waterbase_only:
        d = d[d.source == "WATERBASE"]
    if europe:
        d = d[d.cc.isin(EU27 | {"NO", "CH", "IS", "RS", "MK", "GB", "ME", "XK", "AL", "BA"}) | (d.lat.between(34, 72) & d.lon.between(-25, 45))]
    return d.rename(columns={"site_id": "site"})


def year_matrix(d, y0=1950, y1=2025):
    d = d.dropna(subset=["lat", "lon"])
    d = d[d.year.between(y0, y1 - 1)]
    sites = d.drop_duplicates("site")[["site", "lat", "lon"] + [c for c in ["cc", "code_departement", "source"] if c in d.columns]].reset_index(drop=True)
    idx = pd.Series(np.arange(len(sites)), index=sites.site)
    M = np.zeros((len(sites), y1 - y0), bool)
    M[idx.loc[d.site].values, (d.year - y0).values] = True
    return sites, M, y0


def station_counts(sites, M, y0, by=None, window=None):
    Mw = M if window is None else M[:, (window[0] - y0):(window[1] - y0 + 1)]
    n = Mw.sum(1)
    out = {"stations_any": int((n > 0).sum()), "stations_ge6_years": int((n >= 6).sum()), "stations_ge10_years": int((n >= 10).sum())}
    if by is not None and by in sites.columns:
        g = pd.DataFrame({by: sites[by], "ge6": n >= 6})
        out["ge6_by_" + by] = g[g.ge6].groupby(by).size().sort_values(ascending=False).to_dict()
    return out


def pair_events(ev, sites, M, y0, want_ids=False):
    """events: ev_lat, ev_lon, event_year. A station qualifies if >=3 presence years <= Y-1 and >=3 presence years >= Y+1."""
    cs = M.cumsum(1)
    tot = cs[:, -1]
    tree = cKDTree(xyz(sites.lat, sites.lon))
    res = {r: np.zeros(len(ev), bool) for r in RADII}
    ids = {r: [None] * len(ev) for r in RADII}
    P = xyz(ev.ev_lat.fillna(ev.lat), ev.ev_lon.fillna(ev.lon))
    for k, (Y, p) in enumerate(zip(ev.event_year.values, P)):
        before = cs[:, int(Y - 1 - y0)]
        after = tot - cs[:, int(Y - y0)]
        ok = (before >= MIN_Y) & (after >= MIN_Y)
        for r in RADII:
            j = tree.query_ball_point(p, chord(r))
            j = [x for x in j if ok[x]]
            res[r][k] = len(j) > 0
            if want_ids:
                ids[r][k] = j
    return res, ids


def pairing_summary(ev, sites, M, y0, label):
    ev = ev.reset_index(drop=True)
    if len(ev) == 0:
        return {"events": 0}
    res, ids = pair_events(ev, sites, M, y0, want_ids=True)
    out = {"events": int(len(ev))}
    for r in RADII:
        out[f"events_with_>=1_station_{r}km"] = int(res[r].sum())
    out["by_period_events_with_station_20km"] = {pn: [int(((ev.round_to >= y0_) & (ev.round_to <= y1_)).sum()), int((res[20] & (ev.round_to >= y0_) & (ev.round_to <= y1_)).sum())]
                                                 for pn, (y0_, y1_) in PERIODS.items()}
    out["by_period_note"] = "[n_events, n_events_with_station_20km]"
    out["events_by_dep_with_station_20km_top10"] = ev[res[20]].groupby("dep").size().sort_values(ascending=False).head(10).to_dict() if "dep" in ev else None
    out["events_by_coordinate_source"] = ev.groupby("coord_source").size().to_dict() if "coord_source" in ev else None
    return out, ev, res, ids

# --------------------------------------------------------------------------------------------- HydroRIVERS (minimal shapefile reader; no third-party library available)
def read_hydrorivers():
    import struct
    z = zipfile.ZipFile(f"{ROOT}/rivers/hydrorivers_eu/HydroRIVERS_v10_eu_shp.zip")
    names = {n.split("/")[-1]: n for n in z.namelist()}
    shp = z.read(names["HydroRIVERS_v10_eu.shp"])
    dbf = z.read(names["HydroRIVERS_v10_eu.dbf"])
    # DBF
    nrec, hlen, rlen = struct.unpack("<IHH", dbf[4:12])
    fields, off = [], 32
    while dbf[off] != 0x0D:
        nm = dbf[off:off + 11].split(b"\0")[0].decode(); ln = dbf[off + 16]
        fields.append((nm, ln)); off += 32
    cols = {nm: [] for nm, _ in fields}
    pos = hlen
    want = {"HYRIV_ID", "NEXT_DOWN", "LENGTH_KM", "DIST_DN_KM", "ORD_STRA"}
    offs, o = {}, 1
    for nm, ln in fields:
        offs[nm] = (o, ln); o += ln
    arr = {k: np.empty(nrec) for k in want}
    for i in range(nrec):
        rec = dbf[pos + i * rlen: pos + (i + 1) * rlen]
        for k in want:
            a, ln = offs[k]
            arr[k][i] = float(rec[a:a + ln])
    # SHP polylines -> vertices with reach index and along-reach cumulative distance to the reach END (downstream end = last vertex)
    n = len(shp); p = 100
    VX, VY, VR, VD = [], [], [], []
    ri = 0
    while p < n and ri < nrec:
        clen = struct.unpack(">i", shp[p + 4:p + 8])[0] * 2
        st = struct.unpack("<i", shp[p + 8:p + 12])[0]
        if st == 3:
            npart, npts = struct.unpack("<ii", shp[p + 44:p + 52])
            pts = np.frombuffer(shp, dtype="<f8", count=2 * npts, offset=p + 52 + 4 * npart).reshape(-1, 2)
            seg = hav_km(pts[:-1, 1], pts[:-1, 0], pts[1:, 1], pts[1:, 0])
            to_end = np.r_[np.cumsum(seg[::-1])[::-1], 0.0]     # km from each vertex to the reach end
            VX.append(pts[:, 0]); VY.append(pts[:, 1]); VD.append(to_end); VR.append(np.full(len(pts), ri, np.int32))
        ri += 1
        p += 8 + clen
    VX, VY, VD, VR = map(np.concatenate, (VX, VY, VD, VR))
    return arr, VX, VY, VR, VD



def hydro_classify(ev, ids, sites, arr, VX, VY, VR, VD, tol_km=1.5, radii=RADII):
    """for each event and radius: of the qualifying stations (ids[r][k]) how many lie downstream / upstream on the HydroRIVERS network."""
    tree = cKDTree(xyz(VY, VX))
    idmap = pd.Series(np.arange(len(arr["HYRIV_ID"])), index=arr["HYRIV_ID"].astype(np.int64))
    nxt = arr["NEXT_DOWN"].astype(np.int64)
    dn = arr["DIST_DN_KM"]

    def snap(lat, lon):
        d, j = tree.query(xyz(lat, lon))
        d = d * 6371.0088
        ok = d <= tol_km
        r = np.where(ok, VR[j], -1)
        return r, np.where(ok, dn[VR[j]] + VD[j], np.nan)

    er, ed = snap(ev.ev_lat.values, ev.ev_lon.values)
    sr, sd = snap(sites.lat.values, sites.lon.values)

    def downstream_chain(r0, maxsteps=400):
        seen, r = {r0: 0}, r0
        for k in range(1, maxsteps):
            nd = int(nxt[r])
            if nd == 0 or nd not in idmap.index:
                break
            r = int(idmap.loc[nd]); seen[r] = k
        return seen

    out = {}
    for rad in radii:
        n_snapped_event = n_down = n_both = n_any = 0
        n_pairs = n_pairs_down = n_pairs_up = n_pairs_other = n_pairs_unsnapped = 0
        for k in range(len(ev)):
            lst = ids[rad][k] or []
            if not lst:
                continue
            n_any += 1
            if er[k] < 0:
                n_pairs += len(lst)
                continue
            n_snapped_event += 1
            chain_e = downstream_chain(int(er[k]))
            d_, u_ = 0, 0
            for j in lst:
                n_pairs += 1
                if sr[j] < 0:
                    continue
                rs = int(sr[j])
                if rs == int(er[k]):
                    down = sd[j] < ed[k] - 0.05; up = sd[j] > ed[k] + 0.05
                elif rs in chain_e:
                    down, up = True, False
                else:
                    up = int(er[k]) in downstream_chain(rs)
                    down = False
                if down: d_ += 1
                elif up: u_ += 1
                else: n_pairs_other += 1
            n_pairs_down += d_; n_pairs_up += u_
            n_down += d_ > 0
            n_both += (d_ > 0 and u_ > 0)
        out[f"{rad}km"] = {"events_with_qualifying_station": n_any, "of_which_event_point_snapped_to_river": n_snapped_event,
                           "events_with_>=1_qualifying_station_DOWNSTREAM": int(n_down),
                           "events_with_>=1_downstream_AND_>=1_upstream_qualifying_station": int(n_both),
                           "qualifying_pairs": n_pairs, "pairs_downstream": n_pairs_down, "pairs_upstream": n_pairs_up,
                           "pairs_other_branch_or_unsnapped": n_pairs - n_pairs_down - n_pairs_up}
    out["snapping"] = {"tolerance_km": tol_km,
                       "events_snapped_share": round(float((er >= 0).mean()), 4),
                       "stations_snapped_share": round(float((sr >= 0).mean()), 4)}
    return out


# --------------------------------------------------------------------------------------------- D. TED link
def norm_town(s):
    import unicodedata
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\bcedex\b.*$", "", s)
    s = re.sub(r"[0-9]+", " ", s)
    s = re.sub(r"[-'`_.,/]", " ", s)
    s = re.sub(r"\bsaint(e?)\b", lambda m: "st" + m.group(1), s)
    return re.sub(r"\s+", " ", s).strip()


def d_ted_link(ev, P):
    CP = ["45252100", "45252127", "45252200", "45232420", "45232421"]
    t = pd.read_parquet("/home/user/zdata/tedcsv/ted_awards_2012_2023.parquet", columns=["nid", "year", "country", "cpv8", "buyer", "nature"])
    t = t[(t.country == "FR") & t.cpv8.astype(str).isin(CP) & (t.nature == "W")].copy()
    t["town"] = t.buyer.astype(str).str.split("|").str[-1].map(norm_town)
    # commune name -> departement (names that occur in one departement only), INSEE COG 2025 communes already in the data root
    cog = pd.read_csv("/home/user/zdata/fr_accidents/insee_cog/v_commune_2025.csv", dtype=str)
    cog = cog[cog.TYPECOM == "COM"]
    cm = pd.concat([pd.DataFrame({"n": cog.LIBELLE.map(norm_town), "dep": cog.DEP}), pd.DataFrame({"n": cog.NCCENR.map(norm_town), "dep": cog.DEP})]).drop_duplicates()
    amb = cm.groupby("n").dep.nunique()
    n2dep = cm[cm.n.map(amb) == 1].drop_duplicates("n").set_index("n").dep.to_dict()
    t["dep"] = t.town.map(n2dep)
    out = {"awards_france_works_5_cpv_2012_2023": int(len(t)), "awards_with_buyer_town_resolved_to_one_departement": int(t.dep.notna().sum()),
           "share_resolved": round(float(t.dep.notna().mean()), 4),
           "note": "TED legacy CSV has buyer name and town only (no NUTS/postcode). Commune match = normalised buyer town equals plant main commune name; departement match = buyer town maps to the plant's departement (commune names unique to one departement in the INSEE COG 2025 list)."}
    e = ev[ev.type.isin(["replacement", "new_no_predecessor", "capacity_extension_proxy"]) & ev.event_year.between(2016, 2023)].copy()
    e["town"] = e.comname.map(norm_town)
    tt = t[["year", "town", "dep"]].copy()
    byc = tt.groupby("town").year.apply(lambda x: np.sort(x.values)).to_dict()
    byd = tt.dropna(subset=["dep"]).groupby("dep").year.apply(lambda x: np.sort(x.values)).to_dict()
    def has(arr, y0, y1):
        return arr is not None and bool(((arr >= y0) & (arr <= y1)).any())
    for lab, (lo, hi) in {"window_before_Y-4..Y-1": (-4, -1), "placebo_after_Y+1..Y+4": (1, 4)}.items():
        e[f"c_{lab}"] = [has(byc.get(tw), Y + lo, Y + hi) if tw else False for tw, Y in zip(e.town, e.event_year)]
        e[f"d_{lab}"] = [has(byd.get(d), Y + lo, Y + hi) for d, Y in zip(e.dep, e.event_year)]
    res = {}
    for name, m in {"replacement": e.type == "replacement", "replacement_scope_urban_ge2000EH": (e.type == "replacement") & e.scope,
                    "new_no_predecessor": e.type == "new_no_predecessor", "capacity_extension_proxy": e.type == "capacity_extension_proxy",
                    "replacement_or_new_genuine": e.type.isin(["replacement", "new_no_predecessor"])}.items():
        x = e[m]
        res[name] = {"events_2016_2023": int(len(x)),
                     "commune_match_award_in_4y_before": int(x["c_window_before_Y-4..Y-1"].sum()),
                     "departement_match_award_in_4y_before": int(x["d_window_before_Y-4..Y-1"].sum()),
                     "placebo_commune_match_award_in_4y_AFTER": int(x["c_placebo_after_Y+1..Y+4"].sum()),
                     "placebo_departement_match_award_in_4y_AFTER": int(x["d_placebo_after_Y+1..Y+4"].sum())}
    out["events"] = res
    out["roughness"] = ("Upper bound only: buyer town equals plant commune does not mean the award was for this plant; departement matches are near-certain in "
                        "populous departements (compare with the placebo window AFTER the event). TED has no award for most small plants (works below thresholds are not published). "
                        "Awards for years 2012-2015 are needed for events 2016-2019 and are in the data, but the French register only shows events from 2017 (first transition 2016->2017).")
    return out

def counts():
    out = {"run": "2026-12-05", "script": "scripts/revival/r52b_wastewater_counts_alt.py",
           "no_concentration_statistics": True,
           "eea_hosts_status": "HTTP 503 'Temporary disruption' on 2026-12-05 12:2x UTC (one plain retry of sdi.eea.europa.eu, discodata.eea.europa.eu, cmshare.eea.europa.eu, dd.eionet.europa.eu); not retried again"}
    # ---- A
    hw, hw_eu = a_hydrowaste()
    eng, eng_ev = a_england()
    fr, fr_ev, P = a_france()
    out["A_plants"] = {"HydroWASTE": hw, "England_UWWTD_Article15": eng, "France_Sandre": fr}
    # ---- B stations
    B = {}
    hb, hb_m = {}, {}
    for code, nm in HB_PARAMS.items():
        d = load_presence_hubeau(code)
        if d is None:
            B[f"France_HubEau_{nm}"] = {"status": "not_downloaded"}
            continue
        sites, M, y0 = year_matrix(d)
        hb_m[nm] = (sites, M, y0)
        B[f"France_HubEau_{nm}"] = {"all_years": station_counts(sites, M, y0), "years_2008_2024": station_counts(sites, M, y0, window=(2008, 2024)),
                                     "years_2000_2024": station_counts(sites, M, y0, window=(2000, 2024)),
                                     "note": "stations = Hub'Eau 'qualite des cours d'eau' stations with >=1 analysis; year present if >=1 analysis in the year (not an annual-aggregate value)"}
    gq = {}
    for prm, lab in [("NH4N", "ammonium_N"), ("BOD5", "BOD5"), ("TP", "total_phosphorus"), ("DIP", "dissolved_inorganic_P"), ("NO3N", "nitrate_N")]:
        for wb in (True, False):
            d = load_presence_grqa(prm, waterbase_only=wb)
            if len(d) == 0:
                continue
            sites, M, y0 = year_matrix(d)
            key = f"GRQA_{lab}_{'Waterbase_part_only' if wb else 'all_sources'}"
            c = station_counts(sites, M, y0, by="cc")
            c2 = station_counts(sites, M, y0, by="cc", window=(2000, 2023))
            c["sources_in_europe_box"] = d.drop_duplicates("site").source.value_counts().to_dict()
            c["sites_with_observations_in_year"] = {int(yy): int(M[:, yy - y0].sum()) for yy in (1990, 2000, 2005, 2010, 2015, 2018, 2020, 2022, 2023)}
            c["ge6_years_2000_2023_total"] = c2["stations_ge6_years"]
            c["ge6_years_2000_2023_by_cc"] = c2.get("ge6_by_cc")
            c["eu27_ge6_years_total"] = int(sum(v for k, v in c.get("ge6_by_cc", {}).items() if k in EU27))
            gq[key] = c
    B["GRQA_v1.4_Europe"] = gq
    B["England_EA_Water_Quality_Archive"] = {"status": "OPENED (API documented, no key); NOT downloaded: river ammonia alone is ~40-100k observations/year (250 rows per request) i.e. several thousand requests; England has only two plant rounds (2020, 2022) so pairing cannot reach 3 years after."}
    out["B_stations"] = B
    # ---- C pairing, France events (replacement / replacement+new / capacity proxy) vs stations
    C = {}
    scope_ev = fr_ev[fr_ev.type.isin(["replacement", "new_no_predecessor", "capacity_extension_proxy"]) & fr_ev.ev_lat.notna() & fr_ev.event_year.between(2017, 2024)]
    ev_sets = {"replacement_all": scope_ev[scope_ev.type == "replacement"],
               "replacement_urban_ge2000EH": scope_ev[(scope_ev.type == "replacement") & scope_ev.scope],
               "new_or_replacement_genuine_all": scope_ev[scope_ev.type.isin(["replacement", "new_no_predecessor"])],
               "new_or_replacement_genuine_urban_ge2000EH": scope_ev[scope_ev.type.isin(["replacement", "new_no_predecessor"]) & scope_ev.scope],
               "capacity_extension_proxy_urban_ge2000EH": scope_ev[(scope_ev.type == "capacity_extension_proxy") & scope_ev.scope]}
    hydro = {}
    for srcname, getm in [("HubEau_ammonium", lambda: hb_m.get("ammonium")), ("HubEau_BOD5", lambda: hb_m.get("BOD5")),
                          ("HubEau_total_phosphorus", lambda: hb_m.get("total_phosphorus")),
                          ("GRQA_Waterbase_ammonium_France", lambda: (lambda d: year_matrix(d[d.cc == "FR"]))(load_presence_grqa("NH4N", waterbase_only=True))),
                          ("GRQA_Waterbase_BOD5_France", lambda: (lambda d: year_matrix(d[d.cc == "FR"]))(load_presence_grqa("BOD5", waterbase_only=True))),
                          ("GRQA_Waterbase_TP_France", lambda: (lambda d: year_matrix(d[d.cc == "FR"]))(load_presence_grqa("TP", waterbase_only=True)))]:
        m = getm()
        if m is None:
            C[srcname] = {"status": "not_available"}
            continue
        sites, M, y0 = m
        # metropolitan France only
        keep = sites.lat.between(41, 52).values & sites.lon.between(-6, 10).values
        sites2, M2 = sites[keep].reset_index(drop=True), M[keep]
        C[srcname] = {"stations_used_metropolitan": int(len(sites2)), "min_years_each_side": MIN_Y,
                      "year_rule": "before = presence years <= Y-1, after = presence years >= Y+1 (event year Y itself excluded)"}
        for en, e in ev_sets.items():
            r = pairing_summary(e, sites2, M2, y0, f"{srcname}/{en}")
            if isinstance(r, tuple):
                summ, ev_, res_, ids_ = r
                C[srcname][en] = summ
                if srcname == "HubEau_ammonium" and en in ("replacement_all", "new_or_replacement_genuine_urban_ge2000EH"):
                    hydro[en] = (ev_, ids_, sites2)
            else:
                C[srcname][en] = r
    out["C_pairing_France"] = C
    # HydroRIVERS upstream/downstream for the ammonium Hub'Eau pairing
    try:
        arr, VX, VY, VR, VD = read_hydrorivers()
        out["C_hydrorivers_direction_France_HubEau_ammonium"] = {en: hydro_classify(ev_, ids_, sites2_, arr, VX, VY, VR, VD) for en, (ev_, ids_, sites2_) in (hydro or {}).items()}
    except Exception as e:  # noqa
        out["C_hydrorivers_direction_France_HubEau_ammonium"] = {"status": f"not computed: {e!r}"}
    # England pairing: events 2022 need 3 presence years >= 2023; no England station series exists in the downloaded sources
    out["C_pairing_England"] = {"events": int(len(eng_ev)), "result": "0 by construction: event year 2022 needs >=3 station-years from 2023; GRQA has no England stations (country code GB absent) and EA archive was not downloaded"}
    # ---- D TED
    out["D_ted_link_France"] = d_ted_link(fr_ev, P)
    out["D_ted_link_EU_other_than_France"] = {"status": "not computable", "reason": "the only other country with plant events (England, 2020->2022) is outside TED 2012-2023 coverage after 2020 and TED legacy CSV has no NUTS code or postcode to match the plant NUTS3 (uwwNUTS); no other multi-round plant register was obtained"}
    # ---- EU-wide combination summary (plants: FR yearly + England 2 rounds + HydroWASTE snapshot; stations: Hub'Eau (FR) + GRQA (EU))
    fre = fr["events"]
    out["EU_wide_combination"] = {
        "plant_inputs": "France yearly layers 2016-2024 (no treatment level); England Article 15 rounds 2020 and 2022 (with N/P flags); HydroWASTE single snapshot (reference year 2017, 24,971 European plants, no events); NO multi-round register for any other country was obtained (EEA outage)",
        "events_by_country": {"FR_replacement_all": fre["replacement_all"]["total"], "FR_replacement_urban_ge2000EH": fre["replacement_scope_urban_ge2000EH"]["total"],
                              "FR_new_no_predecessor_urban_ge2000EH": fre["new_no_predecessor_scope_urban_ge2000EH"]["total"],
                              "FR_capacity_extension_proxy_urban_ge2000EH": fre["capacity_extension_proxy_scope_urban_ge2000EH"]["total"],
                              "GB_England_treatment_level_increases_2020_2022": eng["upgrade_events_2020_to_2022"]["total_increases"],
                              "all_other_countries": 0},
        "stations_ge6_years_ammonium": {"France_HubEau": B.get("France_HubEau_ammonium", {}).get("all_years", {}).get("stations_ge6_years"),
                                         "GRQA_all_sources_EU27": gq.get("GRQA_ammonium_N_all_sources", {}).get("eu27_ge6_years_total"),
                                         "GRQA_Waterbase_part_EU27": gq.get("GRQA_ammonium_N_Waterbase_part_only", {}).get("eu27_ge6_years_total")},
        "events_with_>=1_qualifying_ammonium_station_20km": {k: C.get(k, {}).get(en, {}).get("events_with_>=1_station_20km") for k, en in
                                                              [("HubEau_ammonium", "replacement_urban_ge2000EH"), ("HubEau_ammonium", "new_or_replacement_genuine_urban_ge2000EH"),
                                                               ("GRQA_Waterbase_ammonium_France", "new_or_replacement_genuine_urban_ge2000EH")]} if C else None,
        "events_in_other_countries_with_station": 0}
    json.dump(out, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("wrote", OUT)

if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else ""
    if st == "fetch_fr_plants":
        fetch_fr_plants()
    elif st == "fetch_hubeau":
        fetch_hubeau(sys.argv[2].split(",") if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else "asc")
    elif st == "assemble_hubeau":
        assemble_hubeau()
    elif st == "reduce_grqa":
        reduce_grqa()
    elif st == "counts":
        counts()
    else:
        print(__doc__)
