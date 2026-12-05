"""R57 gate: new treatment plants and river quality in France (pre-event data only).

Plan: results/revival/R57_WASTEWATER_FRANCE_GATE.md     Notes: research_notes/Wastewater France gate/notes.md

Run   python3 -I scripts/revival/r57_wastewater_france_gate.py <stage>
  stages (each caches to /home/user/zdata/wastewater/hubeau_values/derived or hubeau_values/<param>/):
    events        plant layers -> event table, counts by commissioning year x size class, date flags
    network       HydroRIVERS snapping -> event-station pairs (down/up, along-river km <= 20)
    presence      bar 1 (presence files only; NO value is read)
    fetch [param] Hub'Eau analyses for paired stations, ONLY dates before each station's cutoff year (see below)
    fetch_u2000   same for ammonium, stations paired only with plants under 2,000 PE (information run)
    analyse [codes]  bars 2-3 and the information-only runs; writes results/revival/r57_wastewater_france_gate.json
    gate          adds the gate table, prior-work list and fetch inventory to the JSON
  Order actually run on 2026-12-05: events, network, presence, fetch (4 parameters), fetch_u2000 1335, analyse, gate.

ABSOLUTE RULE (implemented in three places)
  No water-quality value dated in or after the true commissioning year of an event the station is paired with is
  ever requested, loaded or used.  cutoff(station) = min true commissioning year over the primary-sample events the
  station is paired with (downstream or upstream, <= 20 km along the river).
   1. fetch: the Hub'Eau request carries date_fin_prelevement = (cutoff - 1)-12-31, so later values never leave the service;
   2. load_values(): every station-year with year >= cutoff is dropped at load time, BEFORE any statistic, and an
      assertion checks that none is left;
   3. sensitivity runs use a stricter cutoff (min over ALL dated plants within 20 km), applied the same way.
  Bar 1 uses only the presence files (station, year, number of analyses; produced earlier without any value field).
"""
import os, sys, io, json, time, glob, math, zipfile, struct, re
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

REPO = "/home/user/Public-Procurement-Control-Surface"
ROOT = "/home/user/zdata/wastewater"
VALS = f"{ROOT}/hubeau_values"
DER = f"{VALS}/derived"
OUT = f"{REPO}/results/revival/r57_wastewater_france_gate.json"
HUBEAU = "https://hubeau.eaufrance.fr/api/v2/qualite_rivieres/"
PARAMS = {"1335": "ammonium", "1313": "bod5", "1433": "orthophosphate", "1350": "total_phosphorus"}
LAYERS = {y: f"SysTraitementEauxUsees_{y}" for y in range(2016, 2024)}
LAYERS[2024] = "SysTraitementEauxUsees"
PRIMARY_EH, PRIMARY_Y0, PRIMARY_Y1 = 2000, 2005, 2021
RADIUS_KM = 20.0
SNAP_TOL_KM = 1.5
SAME_POINT_KM = 0.05
SEED = 45
NDRAW = 1000
TODAY_YEAR = 2026


# ----------------------------------------------------------------------------------------------- geometry
def xyz(lat, lon):
    lat, lon = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]


def hav_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(a))


# ----------------------------------------------------------------------------------------------- 1. plants and events
def size_class(cap):
    return np.where(cap >= 10000, "10000+", np.where(cap >= 2000, "2000-9999", np.where(cap >= 0, "<2000", "na")))


def load_plants():
    """One row per plant code: record from the most recent layer in which the code appears (earlier layers for plants since closed)."""
    rows = []
    for yr, ly in LAYERS.items():
        d = pd.read_csv(f"{ROOT}/fr_sandre_odp/{ly}.csv", dtype=str).drop_duplicates("CdOuvrageDepollution")
        g = lambda c: d[c] if c in d.columns else pd.Series([None] * len(d), index=d.index)
        ms = pd.to_datetime(g("DateMiseServiceOuvrageDepollution").astype(str).str.replace("/", "-"), errors="coerce")
        rows.append(pd.DataFrame({
            "code": d["CdOuvrageDepollution"], "layer": yr, "name": g("NomOuvrageDepollution"),
            "nature": g("CdNatureSystTraitementEauxUsees"),
            "lat": pd.to_numeric(g("LatWGS84OuvrageDepollution"), errors="coerce"),
            "lon": pd.to_numeric(g("LongWGS84OuvrageDepollution"), errors="coerce"),
            "rej_lat": pd.to_numeric(g("LatWGS84OuvrageRejet"), errors="coerce"),
            "rej_lon": pd.to_numeric(g("LonWGS84OuvrageRejet"), errors="coerce"),
            "cap": pd.to_numeric(g("CapaciteNom"), errors="coerce"), "dep": g("CdDepartement"),
            "basin": pd.to_numeric(g("NumCircAdminBassin"), errors="coerce"), "basin_name": g("NomCircAdminBassin"),
            "ms": ms, "ms_raw": g("DateMiseServiceOuvrageDepollution")}))
    A = pd.concat(rows, ignore_index=True)
    A["ms_year"] = A.ms.dt.year
    A = A.sort_values(["code", "layer"])
    last = A.groupby("code").tail(1).set_index("code")
    first = A.groupby("code").head(1).set_index("code")
    last["first_layer"], last["last_layer"] = first.layer, last.layer
    last["n_layers"] = A.groupby("code").size()
    # distinct commissioning years across layers (placeholders excluded)
    ok = A[A.ms_year > 1900]
    last["year_min_layers"] = ok.groupby("code").ms_year.min()
    last["year_max_layers"] = ok.groupby("code").ms_year.max()
    # discharge point from any layer that has it (2020, 2021 only), the later layer wins
    rej = A.dropna(subset=["rej_lat", "rej_lon"]).groupby("code").tail(1).set_index("code")[["rej_lat", "rej_lon"]]
    last = last.drop(columns=["rej_lat", "rej_lon"]).join(rej)
    # basin from any layer where present
    bas = A.dropna(subset=["basin"]).groupby("code").tail(1).set_index("code")[["basin", "basin_name"]]
    last = last.drop(columns=["basin", "basin_name"]).join(bas)
    last["in_latest_layer"] = last.last_layer == 2024
    return last


def build_events(P):
    """True commissioning year = year of DateMiseService in the record from the latest layer containing the plant."""
    e = P.copy()
    e["year"] = e.ms_year.where(e.ms_year > 1900)
    e["size"] = size_class(e.cap.fillna(-1).values)
    jan1 = (e.ms.dt.month == 1) & (e.ms.dt.day == 1)
    e["flag_placeholder"] = e.ms_year.isna() | (e.ms_year <= 1900)
    e["flag_after_first_layer"] = e.year > e.first_layer            # present in a layer dated before its commissioning year
    e["flag_future"] = e.year > TODAY_YEAR
    e["flag_jan1"] = jan1
    e["flag_jan1_2006"] = jan1 & (e.year == 2006)
    e["flag_date_unstable"] = (e.year_max_layers - e.year_min_layers) >= 1
    e["flag_cap_missing"] = e.cap.isna() | (e.cap <= 0)
    e["flag_hard"] = e.flag_placeholder | e.flag_after_first_layer | e.flag_future      # clearly inconsistent with the register itself
    e["flag_soft"] = e.flag_jan1_2006 | e.flag_date_unstable                              # suspected default / revised dates
    e["has_discharge"] = e.rej_lat.notna()
    e["ev_lat"] = e.rej_lat.fillna(e.lat)
    e["ev_lon"] = e.rej_lon.fillna(e.lon)
    e["coord_source"] = np.where(e.has_discharge, "discharge_point", np.where(e.lat.notna(), "plant", "none"))
    e["primary"] = (e.cap >= PRIMARY_EH) & e.year.between(PRIMARY_Y0, PRIMARY_Y1)
    e["under2000"] = (e.cap < PRIMARY_EH) & (e.cap > 0) & e.year.between(PRIMARY_Y0, PRIMARY_Y1)
    return e


def events_summary(e):
    out = {}
    out["plants_total_union_of_layers"] = int(len(e))
    out["plants_in_latest_layer"] = int(e.in_latest_layer.sum())
    out["plants_closed_not_in_latest_layer"] = int((~e.in_latest_layer).sum())
    out["placeholder_or_missing_date"] = int(e.flag_placeholder.sum())
    dated = e[~e.flag_placeholder]
    out["with_commissioning_date"] = int(len(dated))
    yy = dated[dated.year.between(2000, 2023)]
    tab = pd.crosstab(yy.year.astype(int), yy["size"]).reindex(columns=["<2000", "2000-9999", "10000+", "na"], fill_value=0)
    tab["total"] = tab.sum(axis=1)
    out["plants_by_commissioning_year_and_size_2000_2023"] = {int(k): {c: int(v) for c, v in r.items()} for k, r in tab.iterrows()}
    out["totals_2000_2023_by_size"] = {c: int(tab[c].sum()) for c in tab.columns}
    prim = e[e.primary]
    out["primary_sample_n"] = int(len(prim))
    out["primary_by_year"] = {int(k): int(v) for k, v in prim.groupby("year").size().items()}
    out["primary_by_size"] = prim["size"].value_counts().to_dict()
    out["primary_by_nature"] = prim.nature.value_counts(dropna=False).to_dict()
    out["primary_coordinates"] = {"with_discharge_point_coordinate": int(prim.has_discharge.sum()),
                                  "plant_coordinate_only": int((prim.coord_source == "plant").sum()),
                                  "no_coordinate": int((prim.coord_source == "none").sum())}
    out["primary_in_latest_layer"] = int(prim.in_latest_layer.sum())
    out["primary_flags"] = {k: int(prim[k].sum()) for k in ["flag_after_first_layer", "flag_future", "flag_jan1", "flag_jan1_2006", "flag_date_unstable", "flag_hard", "flag_soft"]}
    out["primary_flag_free_n"] = int((~prim.flag_hard & ~prim.flag_soft).sum())
    out["primary_not_hard_flagged_n"] = int((~prim.flag_hard).sum())
    out["flags_all_dated_plants_2000_2023"] = {k: int(yy[k].sum()) for k in ["flag_after_first_layer", "flag_future", "flag_jan1", "flag_jan1_2006", "flag_date_unstable"]}
    out["jan1_by_year_2000_2023_[n_jan1, n_all]"] = {int(y): [int(g.flag_jan1.sum()), int(len(g))] for y, g in yy.groupby("year")}
    out["under2000_2005_2021_n"] = int(e.under2000.sum())
    out["under2000_coordinates"] = {"discharge": int((e.under2000 & e.has_discharge).sum()), "plant_only": int((e.under2000 & (e.coord_source == "plant")).sum())}
    return out


# ----------------------------------------------------------------------------------------------- 2. river network
def read_hydrorivers():
    """minimal shapefile reader (no GIS library installed); returns reach arrays and vertex arrays; cached in DER."""
    cache = f"{DER}/hydrorivers_eu_arrays.npz"
    if os.path.exists(cache):
        z = np.load(cache)
        return {k: z[k] for k in ["HYRIV_ID", "NEXT_DOWN", "LENGTH_KM", "DIST_DN_KM", "MAIN_RIV"]}, z["VX"], z["VY"], z["VR"], z["VD"]
    z = zipfile.ZipFile(f"{ROOT}/rivers/hydrorivers_eu/HydroRIVERS_v10_eu_shp.zip")
    names = {n.split("/")[-1]: n for n in z.namelist()}
    shp = z.read(names["HydroRIVERS_v10_eu.shp"])
    dbf = z.read(names["HydroRIVERS_v10_eu.dbf"])
    nrec, hlen, rlen = struct.unpack("<IHH", dbf[4:12])
    fields, off = [], 32
    while dbf[off] != 0x0D:
        nm = dbf[off:off + 11].split(b"\0")[0].decode(); ln = dbf[off + 16]
        fields.append((nm, ln)); off += 32
    offs, o = {}, 1
    for nm, ln in fields:
        offs[nm] = (o, ln); o += ln
    want = ["HYRIV_ID", "NEXT_DOWN", "LENGTH_KM", "DIST_DN_KM", "MAIN_RIV"]
    arr = {k: np.empty(nrec) for k in want}
    for i in range(nrec):
        rec = dbf[hlen + i * rlen: hlen + (i + 1) * rlen]
        for k in want:
            a, ln = offs[k]
            arr[k][i] = float(rec[a:a + ln])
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
            to_end = np.r_[np.cumsum(seg[::-1])[::-1], 0.0]      # km from each vertex to the downstream end of its reach
            VX.append(pts[:, 0]); VY.append(pts[:, 1]); VD.append(to_end); VR.append(np.full(len(pts), ri, np.int32))
        ri += 1
        p += 8 + clen
    VX, VY, VD, VR = map(np.concatenate, (VX, VY, VD, VR))
    os.makedirs(DER, exist_ok=True)
    np.savez(cache, VX=VX, VY=VY, VR=VR, VD=VD, **arr)
    return arr, VX, VY, VR, VD


def load_stations():
    st = pd.read_parquet(f"{ROOT}/hubeau/stations_pc.parquet")
    st = st.dropna(subset=["latitude", "longitude"]).drop_duplicates("code_station")
    st = st[st.latitude.between(41, 52) & st.longitude.between(-6, 10)].reset_index(drop=True)   # metropolitan France
    return st.rename(columns={"code_station": "site", "latitude": "lat", "longitude": "lon"})[["site", "lat", "lon", "code_departement", "code_cours_eau", "nom_cours_eau"]]


class Network:
    def __init__(self):
        self.arr, self.VX, self.VY, self.VR, self.VD = read_hydrorivers()
        self.tree = cKDTree(xyz(self.VY, self.VX))
        ids = self.arr["HYRIV_ID"].astype(np.int64)
        self.idmap = pd.Series(np.arange(len(ids)), index=ids)
        nd = self.arr["NEXT_DOWN"].astype(np.int64)
        self.nxt = np.where(nd == 0, -1, self.idmap.reindex(nd).fillna(-1).astype(np.int64).values)
        self.dn = self.arr["DIST_DN_KM"]                       # km from the DOWNSTREAM end of the reach to the outlet (checked: dn[r] - dn[next] = LENGTH_KM[next])
        self.upend = self.dn + self.arr["LENGTH_KM"]            # km from the upstream end of the reach to the outlet
        self.main = self.arr["MAIN_RIV"]

    def snap(self, lat, lon):
        d, j = self.tree.query(xyz(lat, lon))
        d = d * 6371.0088
        ok = d <= SNAP_TOL_KM
        return np.where(ok, self.VR[j], -1), np.where(ok, self.dn[self.VR[j]] + self.VD[j], np.nan), d


def pair_events(ev, st, net, key="code"):
    """for every event and station: along-river distance and direction. Station on the downstream path of the event point -> 'down';
    event on the downstream path of the station -> 'up' (station is upstream). Same reach: by position. Both within RADIUS_KM along the river."""
    er, ed, _ = net.snap(ev.ev_lat.values, ev.ev_lon.values)
    sr, sd, _ = net.snap(st.lat.values, st.lon.values)
    by_reach = {}
    for j, r in enumerate(sr):
        if r >= 0:
            by_reach.setdefault(int(r), []).append(j)
    rows = []
    # ---- downstream stations: walk down from the event reach
    for k in range(len(ev)):
        if er[k] < 0:
            continue
        r0 = int(er[k])
        # same reach
        for j in by_reach.get(r0, []):
            dd = ed[k] - sd[j]
            if dd > SAME_POINT_KM and dd <= RADIUS_KM:
                rows.append((k, j, "down", dd))
            elif dd < -SAME_POINT_KM and -dd <= RADIUS_KM:
                rows.append((k, j, "up", -dd))
        # downstream reaches
        r = r0
        while True:
            r = int(net.nxt[r])
            if r < 0:
                break
            # station on reach r: distance along river = ed - sd (both measured to the same outlet along the same path)
            if ed[k] - net.upend[r] > RADIUS_KM:
                break
            for j in by_reach.get(r, []):
                dd = ed[k] - sd[j]
                if 0 < dd <= RADIUS_KM:
                    rows.append((k, j, "down", dd))
    # ---- upstream stations: walk down from each station reach and look for the event reach
    ev_by_reach = {}
    for k in range(len(ev)):
        if er[k] >= 0:
            ev_by_reach.setdefault(int(er[k]), []).append(k)
    for j in range(len(st)):
        if sr[j] < 0:
            continue
        r = int(sr[j])
        steps = 0
        while True:
            r = int(net.nxt[r])
            if r < 0:
                break
            if sd[j] - net.upend[r] > RADIUS_KM:
                break
            for k in ev_by_reach.get(r, []):
                dd = sd[j] - ed[k]
                if 0 < dd <= RADIUS_KM:
                    rows.append((k, j, "up", dd))
            steps += 1
            if steps > 600:
                break
    pr = pd.DataFrame(rows, columns=["k", "j", "dir", "km"])
    pr["code"] = ev[key].values[pr.k.values]
    pr["site"] = st.site.values[pr.j.values]
    pr = pr.drop_duplicates(["code", "site", "dir"])
    snapped = {"event_snapped_share": float((er >= 0).mean()), "n_events": int(len(ev)),
               "stations_snapped_share": float((sr >= 0).mean()), "n_stations": int(len(st))}
    return pr[["code", "site", "dir", "km"]], snapped


# ----------------------------------------------------------------------------------------------- 3. presence, cutoffs
def load_presence(code):
    """station-year presence files (made earlier from requests that carried no value field); returns bool matrix 2000..2024"""
    f = glob.glob(f"{ROOT}/hubeau/presence/{code}_*_station_year.parquet")[0]
    d = pd.read_parquet(f).reset_index(drop=True)
    d = d[d.n_analyses > 0]
    M = pd.crosstab(d.code_station, d.year).reindex(columns=np.arange(2000, 2025), fill_value=0) > 0
    return M


def get_events_pairs(sample):
    """sample: 'primary' | 'under2000' | 'all_dated'. returns events (index code, year) and pairs restricted to them."""
    e = pd.read_parquet(f"{DER}/events_all.parquet")
    pr = pd.read_parquet(f"{DER}/pairs_all_dated_plants.parquet")
    if sample == "primary":
        m = e.primary
    elif sample == "under2000":
        m = e.under2000
    elif sample == "all_dated":
        m = e.year.between(2000, TODAY_YEAR)
    else:
        raise ValueError(sample)
    ev = e[m]
    pr = pr[pr.code.isin(ev.index)].copy()
    pr["year"] = ev.year.reindex(pr.code).astype(int).values
    return ev, pr


def station_cutoffs(samples):
    """cutoff year of a station = minimum true commissioning year over all events of the given samples that it is paired with (either direction)"""
    parts = [get_events_pairs(s)[1] for s in samples]
    return pd.concat(parts).groupby("site").year.min()


# ----------------------------------------------------------------------------------------------- 4. fetch (pre-cutoff only)
FIELDS = ("code_station,date_prelevement,resultat,code_remarque,limite_quantification,limite_detection,code_unite,symbole_unite,"
          "code_support,code_fraction,code_parametre")


def hb_get(params, tries=6, timeout=120):
    import requests
    last = None
    for i in range(tries):
        try:
            r = requests.get(HUBEAU + "analyse_pc", params=params, timeout=timeout)
            if r.status_code in (200, 206):
                return r.json()
            last = f"HTTP {r.status_code}"
            if r.status_code in (400, 403, 404):
                break
        except Exception as ex:  # noqa
            last = repr(ex)[:120]
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"GET failed {params}: {last}")


def hb_window(code, stations, d0, d1, cutoff):
    """rows for the stations in [d0, d1]; refuses any window that reaches the cutoff year; splits by year if > 20000 rows"""
    assert int(d1[:4]) < cutoff, (d1, cutoff)
    p = {"code_parametre": code, "code_station": ",".join(stations), "date_debut_prelevement": d0, "date_fin_prelevement": d1,
         "size": 20000, "fields": FIELDS}
    js = hb_get(p)
    time.sleep(0.6)
    if js.get("count", 0) <= 20000:
        return js.get("data", [])
    y0, y1 = int(d0[:4]), int(d1[:4])
    if y0 == y1:
        raise RuntimeError(f"one year exceeds 20000 rows {code} {stations[:2]} {d0}")
    rows = []
    for y in range(y0, y1 + 1):
        rows += hb_window(code, stations, f"{y}-01-01", f"{y}-12-31", cutoff)
    return rows


def stage_fetch(param_codes=None, chunk=40, samples=("primary",), tag="primary", exclude_primary_stations=False):
    cut = station_cutoffs(samples)
    if exclude_primary_stations:                      # stations already fetched under the primary tag keep their (pre-cutoff) files
        cut = cut[~cut.index.isin(station_cutoffs(("primary",)).index)]
    for code, name in PARAMS.items():
        if param_codes and code not in param_codes:
            continue
        M = load_presence(code)
        outd = f"{VALS}/{name}"
        os.makedirs(outd, exist_ok=True)
        # stations with at least one presence year BEFORE their cutoff (presence files carry no values)
        sel = []
        for s, c in cut.items():
            if s in M.index and M.loc[s, [y for y in M.columns if y < c]].any():
                sel.append((int(c), s))
        sel = pd.DataFrame(sel, columns=["cutoff", "site"]).sort_values(["cutoff", "site"])
        n_req = 0
        for c, g in sel.groupby("cutoff"):
            sts = g.site.tolist()
            for i in range(0, len(sts), chunk):
                f = f"{outd}/{tag}_cut{c}_{i // chunk:03d}.parquet"
                if os.path.exists(f):
                    continue
                part = sts[i:i + chunk]
                rows = hb_window(code, part, "2000-01-01", f"{c - 1}-12-31", c)
                df = pd.DataFrame(rows)
                if len(df) == 0:
                    df = pd.DataFrame(columns=FIELDS.split(","))
                df["cutoff"] = c
                df["requested_stations"] = len(part)
                assert (pd.to_datetime(df.date_prelevement).dt.year < c).all()
                df.to_parquet(f)
                n_req += 1
                print(name, "cutoff", c, "chunk", i // chunk, "rows", len(df), flush=True)
        print(name, "stations selected", len(sel), "requests (chunks) this run", n_req, flush=True)
        json.dump({"param": code, "name": name, "stations": int(len(sel)), "chunk": chunk, "samples": list(samples), "tag": tag,
                   "request": "analyse_pc, code_parametre, code_station list, date_debut 2000-01-01, date_fin = (cutoff-1)-12-31, fields=" + FIELDS},
                  open(f"{outd}/manifest_{tag}.json", "w"))


# ----------------------------------------------------------------------------------------------- 5. bar 1: presence only
def stage_presence():
    """Bar 1 from the station-presence files ONLY (station, year, number of analyses); no value is read here."""
    ev, pr = get_events_pairs("primary")
    out = {}
    for code, name in PARAMS.items():
        M = load_presence(code)
        A = M.values
        cs = np.c_[np.zeros(len(M), int), A.cumsum(1)]
        idx = pd.Series(np.arange(len(M)), index=M.index)

        def cnt(si, lo, hi):
            lo, hi = max(lo, 2000), min(hi, 2024)
            return cs[si, hi - 2000 + 1] - cs[si, lo - 2000]
        p = pr[pr.site.isin(M.index)].copy()
        si = idx.loc[p.site].values
        p["before5"] = [cnt(s_, y - 5, y - 1) for s_, y in zip(si, p.year)]      # years Y-5..Y-1 with >= 1 analysis (commissioning year excluded)
        p["after5"] = [cnt(s_, y + 1, y + 5) for s_, y in zip(si, p.year)]       # years Y+1..Y+5 (presence only; capped by 2024)
        p["ok"] = (p.before5 >= 3) & (p.after5 >= 3)
        res = {}
        for km in (5, 10, 20):
            q = p[p.km <= km]
            d = set(q[(q.dir == "down") & q.ok].code)
            u = set(q[(q.dir == "up") & q.ok].code)
            res[f"{km}km"] = {"events_with_usable_downstream_station": len(d), "of_which_also_usable_upstream_station": len(d & u),
                              "events_with_usable_upstream_station": len(u)}
        d20 = set(p[(p.dir == "down") & p.ok].code)
        u20 = set(p[(p.dir == "up") & p.ok].code)
        both = d20 & u20
        evf = ev.assign(has_down=ev.index.isin(d20), has_both=ev.index.isin(both))
        res["20km_by_event_year"] = {int(y): [int(len(g)), int(g.has_down.sum()), int(g.has_both.sum())] for y, g in evf.groupby("year")}
        res["20km_by_event_year_note"] = "[primary events, with usable downstream station, with usable downstream and upstream]"
        flagfree = ev[~ev.flag_hard & ~ev.flag_soft].index
        res["20km_flag_free_events"] = {"n_events": int(len(flagfree)), "with_usable_downstream": len(d20 & set(flagfree)), "with_both": len(both & set(flagfree))}
        nj = ev[~ev.flag_jan1].index
        res["20km_excluding_all_jan1_dates"] = {"n_events": int(len(nj)), "with_usable_downstream": len(d20 & set(nj)), "with_both": len(both & set(nj))}
        res["20km_by_size"] = {sz: {"events": int((ev["size"] == sz).sum()), "with_usable_downstream": len(d20 & set(ev[ev["size"] == sz].index)),
                                    "with_both": len(both & set(ev[ev["size"] == sz].index))} for sz in ["2000-9999", "10000+"]}
        res["20km_by_coordinate_source"] = {cs_: {"events": int((ev.coord_source == cs_).sum()), "with_usable_downstream": len(d20 & set(ev[ev.coord_source == cs_].index))}
                                            for cs_ in ["discharge_point", "plant"]}
        res["events_with_any_station_with_presence_downstream"] = int(p[p.dir == "down"].code.nunique())
        out[name] = res
    # network coverage of the primary events
    es = pd.read_parquet(f"{DER}/event_snap.parquet").set_index("code")
    out["primary_events_snapped_to_river_network"] = {"n": int(len(ev)), "snapped": int(es.snapped.reindex(ev.index).sum()),
                                                      "snap_tolerance_km": SNAP_TOL_KM}
    out["gate_bar_1_definition"] = ("ammonium; station-years with >=1 analysis (presence files); >=3 in Y-5..Y-1 and >=3 in Y+1..Y+5 (Y excluded), "
                                    "downstream station within 20 km along HydroRIVERS; after-years never read as values")
    json.dump(out, open(f"{DER}/bar1_presence.json", "w"), indent=1)
    return out


# ----------------------------------------------------------------------------------------------- 6. values: load with the cutoff drop
OK_UNITS = {"1335": {"169", "162"}, "1313": {"175"}, "1433": {"176", "162"}, "1350": {"177"}}


def load_values(code, samples=("primary",), strict=False, tags=("primary",)):
    """annual station table. EVERY station-year at or after the station's cutoff year is dropped here, before any statistic, and asserted gone.
    cutoff = min true commissioning year over the events (of `samples`) the station is paired with; strict=True uses all dated plants."""
    name = PARAMS[code]
    fs = sorted(f for tg in tags for f in glob.glob(f"{VALS}/{name}/{tg}_cut*_*.parquet"))
    d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    d = d[d.code_station.notna()].copy()
    cut = station_cutoffs(("all_dated",) if strict else samples)
    if strict:
        cut = pd.concat([cut, station_cutoffs(samples)], axis=1).min(axis=1)
    for c_ in ["resultat", "limite_quantification", "limite_detection"]:
        d[c_] = pd.to_numeric(d[c_], errors="coerce")
    d["year"] = pd.to_datetime(d.date_prelevement).dt.year
    d["cutoff"] = d.code_station.map(cut)
    n0 = len(d)
    d = d[d.cutoff.notna()]
    n_nocut = n0 - len(d)
    late = d.year >= d.cutoff
    n_late = int(late.sum())
    d = d[~late]                                                               # <-- the drop
    assert (d.year < d.cutoff).all(), "a value dated at or after a station's cutoff year survived"      # <-- the assertion
    assert d.year.max() < cut.reindex(d.code_station).max() if len(d) else True
    stats = {"rows_loaded": int(n0), "rows_without_cutoff": int(n_nocut), "rows_dropped_at_or_after_cutoff": n_late}
    # keep water analyses: support unknown(0)/water(3); fraction raw(23)/aqueous phase(3); expected units; a result present
    keep = d.code_support.isin(["0", "3"]) & d.code_fraction.isin(["23", "3"]) & d.code_unite.isin(OK_UNITS[code]) & d.resultat.notna() & (d.code_remarque != "0")
    stats["rows_dropped_support_fraction_unit_or_missing"] = int((~keep).sum())
    d = d[keep].copy()
    lq = d.limite_quantification
    rem_below = d.code_remarque.isin(["10", "2"])
    # remark 10 with a value above the recorded quantification limit is an inconsistent flag: treated as quantified
    inconsistent = rem_below & lq.notna() & (d.resultat > lq)
    below = rem_below & ~inconsistent
    d["below"] = below
    d["limit"] = np.where(below, np.where(lq.notna(), lq, d.resultat), np.nan)
    d["val"] = np.where(below, 0.5 * d.limit, d.resultat)
    bad = ~(d.val > 0)
    stats["rows_nonpositive_dropped"] = int(bad.sum())
    stats["rows_remark_below_but_value_above_recorded_LQ_treated_as_quantified"] = int(inconsistent.sum())
    d = d[~bad].copy()
    d["lv"] = np.log(d.val)
    g = d.groupby(["code_station", "year"]).agg(ly=("lv", "mean"), n=("lv", "size"), n_below=("below", "sum"),
                                                 lim_med=("limit", "median"), lim_min=("limit", "min"), lim_max=("limit", "max")).reset_index()
    g = g.rename(columns={"code_station": "site"})
    g["share_below"] = g.n_below / g.n
    g["cutoff"] = g.site.map(cut)
    assert (g.year < g.cutoff).all()
    stats["station_years"] = int(len(g)); stats["stations"] = int(g.site.nunique()); stats["analyses"] = int(len(d))
    stats["analyses_below_limit_share"] = float(d.below.mean())
    stats["limit_used_quantiles_mg_per_L_(0,10,50,90,100)"] = [float(x) for x in np.nanpercentile(d.limit, [0, 10, 50, 90, 100])] if d.below.any() else None
    return g, stats


# ----------------------------------------------------------------------------------------------- 7. design: stacks, FWL regression, randomisation
def station_basin(pr, ev):
    """basin (circonscription administrative de bassin of the Sandre plant layer) of a station = basin of its nearest paired primary event"""
    x = pr.sort_values("km").drop_duplicates("site")
    return pd.Series(ev.basin.reindex(x.code).values, index=x.site.values)


def build_stacks(ev, pr, sy, spec):
    """Placebo stacks from pre-event station-years only. For event e with true year Y: fake year F = Y - 4, window F-5..F+3 truncated at Y-1
    (and, per station, at its cutoff-1 because later station-years do not exist in `sy`). t = year - F; t = 0 dropped unless spec['keep_t0'].
    Returns rows for design 'a' (upstream controls) and design 'b' (downstream stations of events >= 5 years later)."""
    NPRE, NPOST = spec.get("min_pre", 3), spec.get("min_post", 2)
    basin = station_basin(pr, ev)
    sy = sy[sy.site.isin(pr.site.unique())]
    by_site = {s: g.set_index("year").ly for s, g in sy.groupby("site")}
    down = pr[pr.dir == "down"]
    up = pr[pr.dir == "up"]
    dmin = down.groupby("site").year.min()                 # earliest event year for which the station is downstream
    sites_by_dmin = dmin.sort_values()
    rows_a, rows_b = [], []
    stats = {"events_considered": int(len(ev))}

    def window_rows(site, Y, F):
        ser = by_site.get(site)
        if ser is None:
            return None
        yrs = [y for y in ser.index if F - 5 <= y <= Y - 1 and (y != F or spec.get("keep_t0", False))]
        pre = [y for y in yrs if y < F]
        post = [y for y in yrs if y > F or (y == F and spec.get("keep_t0", False))]
        if len(pre) < NPRE or len(post) < NPOST:
            return None
        return [(y, ser.loc[y]) for y in yrs]

    n_ev_a = n_ev_b = 0
    down_by = {c: g.site.unique() for c, g in down.groupby("code")}
    up_by = {c: g.site.unique() for c, g in up.groupby("code")}
    ctrl_cache = {}

    def controls_for(Y, F):
        """all eligible stations whose earliest downstream event year is >= Y+5 (cached per Y)"""
        if Y not in ctrl_cache:
            d = {}
            for s_ in sites_by_dmin[sites_by_dmin >= Y + 5].index:
                if s_ in basin.index:
                    r_ = window_rows(s_, Y, F)
                    if r_ is not None:
                        d[s_] = r_
            ctrl_cache[Y] = d
        return ctrl_cache[Y]

    for code, e in ev.iterrows():
        Y = int(e.year); F = Y - 4
        D = down_by.get(code, [])
        if len(D) == 0:
            continue
        U = up_by.get(code, [])
        Dr = {s: window_rows(s, Y, F) for s in D}
        Dr = {s: r for s, r in Dr.items() if r is not None and s in basin.index}
        if not Dr:
            continue
        Ur = {s: window_rows(s, Y, F) for s in U if s not in Dr}
        Ur = {s: r for s, r in Ur.items() if r is not None and s in basin.index}
        post_ = lambda y_: int(y_ - F > 0 or (y_ == F))
        if Ur:
            n_ev_a += 1
            for s, r in Dr.items():
                for y, v in r:
                    rows_a.append((code, s, y - F, y, v, 1, basin[s], post_(y)))
            for s, r in Ur.items():
                for y, v in r:
                    rows_a.append((code, s, y - F, y, v, 0, basin[s], post_(y)))
        # design b: stations whose earliest downstream event is >= Y + 5 years later, not paired with this event
        paired_here = set(D) | set(U)
        Cr = {s: r for s, r in controls_for(Y, F).items() if s not in paired_here}
        if Cr:
            n_ev_b += 1
            for s, r in Dr.items():
                for y, v in r:
                    rows_b.append((code, s, y - F, y, v, 1, basin[s], post_(y)))
            for s, r in Cr.items():
                for y, v in r:
                    rows_b.append((code, s, y - F, y, v, 0, basin[s], post_(y)))
    cols = ["stack", "site", "t", "year", "y", "treat", "basin", "post"]
    A = pd.DataFrame(rows_a, columns=cols)
    B = pd.DataFrame(rows_b, columns=cols)
    stats["events_in_design_a"] = n_ev_a
    stats["events_in_design_b"] = n_ev_b
    return A, B, stats


class FE:
    """alternating-projection absorber for station x stack and basin x year x stack effects"""
    def __init__(self, df):
        self.stack = pd.factorize(df["stack"])[0]
        g1 = pd.factorize(df["stack"].astype(str) + "|" + df.site.astype(str))[0]
        g2 = pd.factorize(df["stack"].astype(str) + "|" + df.basin.astype(str) + "|" + df.year.astype(str))[0]
        self.groups = [(g1, np.bincount(g1)), (g2, np.bincount(g2))]
        self.G = int(self.stack.max() + 1) if len(df) else 0
        self.iters = []

    def demean(self, v, tol=1e-11, maxit=3000):
        r = v.astype(float).copy()
        for it in range(maxit):
            old = r.copy()
            for ids, cnt in self.groups:
                r -= (np.bincount(ids, weights=r, minlength=len(cnt)) / cnt)[ids]
            if np.max(np.abs(r - old)) < tol:
                break
        self.iters.append(it)
        return r


def estimate(fe, ytil, x, want_se=True):
    xt = fe.demean(x)
    den = float(xt @ xt)
    if den < 1e-12:
        return np.nan, np.nan, 0
    b = float(xt @ ytil) / den
    if not want_se:
        return b, np.nan, 0
    e = ytil - b * xt
    sc = np.bincount(fe.stack, weights=xt * e, minlength=fe.G)
    act = np.bincount(fe.stack, weights=np.abs(xt), minlength=fe.G) > 1e-12
    G = int(act.sum())
    var = float((sc ** 2).sum()) / den ** 2 * (G / (G - 1) if G > 1 else np.nan)
    return b, math.sqrt(var) if var == var else np.nan, G


def permute_labels(df, mode, rng):
    """mode 'a': permute downstream/upstream labels among the stations of each event (stack).
       mode 'b': permute treated status among the stations of each stack within each basin. Counts are preserved. Station-level labels (all years of a station move together)."""
    st = df.drop_duplicates(["stack", "site"])[["stack", "site", "basin", "treat"]].reset_index(drop=True)
    keys = ["stack"] if mode == "a" else ["stack", "basin"]
    new = st.treat.values.copy()
    grp = st.groupby(keys).indices
    for _, idx in grp.items():
        if len(idx) > 1:
            new[idx] = rng.permutation(st.treat.values[idx])
    st["treat_p"] = new
    m = df[["stack", "site"]].merge(st[["stack", "site", "treat_p"]], on=["stack", "site"], how="left")
    return m.treat_p.values.astype(float)


def run_design(df, mode, label, ndraw=NDRAW, seed=SEED):
    if len(df) == 0:
        return {"label": label, "n_rows": 0}
    fe = FE(df)
    ytil = fe.demean(df.y.values)
    post = df.post.values.astype(float)
    b, se, G = estimate(fe, ytil, df.treat.values.astype(float) * post)
    rng = np.random.default_rng(seed)
    draws = []
    for i in range(ndraw):
        xp = permute_labels(df, mode, rng)
        bb, _, _ = estimate(fe, ytil, xp * post, want_se=False)
        draws.append(bb)
    draws = np.array(draws)
    ok = draws[~np.isnan(draws)]
    lo, hi = np.percentile(ok, [2.5, 97.5])
    nst = df.drop_duplicates(["stack", "site"])
    return {"label": label, "n_rows": int(len(df)), "n_stacks_events": int(df["stack"].nunique()),
            "n_station_stack_pairs": int(len(nst)), "n_distinct_stations": int(df.site.nunique()),
            "n_treated_station_stack_pairs": int(nst.treat.sum()), "n_control_station_stack_pairs": int((nst.treat == 0).sum()),
            "clusters_with_variation": G, "estimate": b, "se_cluster_plant": se, "ci95_normal": [b - 1.96 * se, b + 1.96 * se] if se == se else None,
            "rand_draws_valid": int(len(ok)), "rand_p2.5": float(lo), "rand_p97.5": float(hi), "rand_centre": float((lo + hi) / 2),
            "rand_half_width": float((hi - lo) / 2), "rand_mean": float(ok.mean()), "rand_sd": float(ok.std(ddof=1)),
            "estimate_inside_interval": bool(lo <= b <= hi), "fe_iterations_max": int(max(fe.iters)) if fe.iters else None}


def bar3(sy, pr_down_sites):
    d = sy[sy.site.isin(pr_down_sites)]
    return {"downstream_station_years_before_events": int(len(d)), "stations": int(d.site.nunique()),
            "station_years_more_than_half_below_limit": int((d.share_below > 0.5).sum()),
            "share_station_years_more_than_half_below_limit": float((d.share_below > 0.5).mean()),
            "share_of_all_analyses_below_limit_(info)": float((d.n_below.sum() / d.n.sum())),
            "station_years_all_analyses_below_limit_(info)": float((d.share_below == 1).mean()),
            "limit_median_mg_per_L_(station_years_with_any_below)": float(d[d.n_below > 0].lim_med.median()) if (d.n_below > 0).any() else None}


def stage_analyse(do_info=True, only=None):
    ev, pr = get_events_pairs("primary")
    res = {"run_date": "2026-12-05", "seed": SEED, "n_draws": NDRAW}
    res["events"] = json.load(open(f"{DER}/events_summary.json"))
    res["bar1_presence"] = json.load(open(f"{DER}/bar1_presence.json"))
    down_sites = set(pr[pr.dir == "down"].site)
    allr = {}
    for code, name in PARAMS.items():
        if not glob.glob(f"{VALS}/{name}/primary_cut*_*.parquet"):
            allr[name] = {"status": "not fetched"}
            continue
        if (name != "ammonium" and not do_info) or (only and code not in only):
            continue
        sy, ls = load_values(code)
        r = {"load": ls}
        r["bar3_primary_downstream_station_years"] = bar3(sy, down_sites) if name == "ammonium" else None
        if name == "ammonium":
            # bar 3 also on the placebo-eligible downstream station-years
            r["limit_by_year_median_of_below_rows"] = None
        specs = {"main": {}, "t0_included_as_post": {"keep_t0": True}}
        r["placebo"] = {}
        for sk, spec in specs.items():
            if sk != "main" and name != "ammonium":
                continue
            A, B, bs = build_stacks(ev, pr, sy, spec)
            r["placebo"][sk] = {"stack_build": bs,
                                "a_upstream_controls": run_design(A, "a", f"{name}/{sk}/a"),
                                "b_later_downstream_controls": run_design(B, "b", f"{name}/{sk}/b")}
        if name == "ammonium":
            # sensitivities: strict cutoff (all dated plants), flag-free events
            sy2, ls2 = load_values(code, strict=True)
            A, B, bs = build_stacks(ev, pr, sy2, {})
            r["placebo"]["strict_cutoff_all_dated_plants"] = {"load": ls2, "stack_build": bs, "bar3": bar3(sy2, down_sites),
                                                              "a_upstream_controls": run_design(A, "a", "strict/a"),
                                                              "b_later_downstream_controls": run_design(B, "b", "strict/b")}
            sy.to_parquet(f"{DER}/ammonium_station_year_primary_preevent.parquet")
            ff = ev[~ev.flag_hard & ~ev.flag_soft]
            prf = pr[pr.code.isin(ff.index)]
            A, B, bs = build_stacks(ff, prf, sy, {})
            r["placebo"]["flag_free_events"] = {"stack_build": bs, "a_upstream_controls": run_design(A, "a", "flagfree/a"),
                                                "b_later_downstream_controls": run_design(B, "b", "flagfree/b")}
            # information only: plants under 2,000 PE (2005-2021); cutoff = min over primary AND under-2000 events the station is paired with
            if glob.glob(f"{VALS}/{name}/u2000_cut*_*.parquet"):
                evu, pru = get_events_pairs("under2000")
                syu, lsu = load_values(code, samples=("primary", "under2000"), tags=("primary", "u2000"))
                A, B, bs = build_stacks(evu, pru, syu, {})
                r["placebo"]["info_plants_under_2000_PE"] = {"load": lsu, "stack_build": bs,
                                                             "bar3_downstream_of_under2000_events": bar3(syu, set(pru[pru.dir == "down"].site)),
                                                             "a_upstream_controls": run_design(A, "a", "u2000/a"),
                                                             "b_later_downstream_controls": run_design(B, "b", "u2000/b")}
        allr[name] = r
    res["network"] = json.load(open(f"{DER}/network_summary.json"))
    res["water_quality"] = allr
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    return res


# ----------------------------------------------------------------------------------------------- 8. gate table
PRIOR_WORK = {
    "searches_run": ["effect of wastewater treatment plant upgrade on river water quality difference-in-differences upstream downstream France",
                     "Europe wastewater treatment plant commissioning river ammonium phosphorus downstream before after upstream control study Urban Waste Water Treatment Directive effectiveness",
                     "effet de la mise en service d'une station d'epuration sur la qualite de la riviere en aval ammonium phosphore etude avant-apres amont-aval France",
                     "Hub'Eau Naiades station d'epuration nouvelle impact evolution concentrations cours d'eau causal evaluation directive eaux residuaires urbaines"],
    "opened": [
        {"ref": "Favre M., Demoor L. (2024), Impact environnemental de l'action des agences de l'eau: une evaluation econometrique sur le bassin Rhin-Meuse, CGDD document de travail 66 (March 2024)",
         "url": "https://www.ecologie.gouv.fr/sites/default/files/publications/document_travail_66_impact_environnemental_agences_eau_mars2024_1.pdf",
         "read": "PDF text extracted (abstract, introduction, literature review, objectives)",
         "content": ("difference-in-differences on 617 river water bodies of the Rhin-Meuse basin; water bodies receiving a new wastewater treatment works financed by the water agency "
                     "2010-2015 versus non-beneficiary water bodies; abstract reports -26% mean ammonium and -11% maximum total phosphorus in the medium term. Water-body level, "
                     "aid-funded operations, not plant-level downstream/upstream pairing. A French working paper with a comparison design on this question.")},
        {"ref": "Chabe-Ferret S., Mermet E., Missirian A., Reynaud A., Bouteloup A. (2026), Evaluation de l'impact des actions de police de l'eau sur la qualite des eaux de surface en France, TSE research report for the Cour des comptes",
         "url": "https://www.actu-environnement.com/media/pdf/news-47982-Etude-TSE-efficacite-contrele-police-eau-mai-2026.pdf",
         "read": "PDF text extracted; title page and table of contents only (first pages)",
         "content": "about water-police enforcement actions, not plant commissioning; not a match for the question; findings not read"},
        {"ref": "Flynn P., Marcus M. (2021), A Watershed Moment: The Clean Water Act and Infant Health, NBER WP 29152",
         "url": "https://www.nber.org/system/files/working_papers/w29152/revisions/w29152.rev0.pdf",
         "read": "PDF text extracted; abstract only",
         "content": "United States; upstream versus downstream of treatment facilities before and after grant receipt (difference-in-differences, triple difference); outcome infant birth weight; states pollution fell downstream only at facilities required to upgrade. Not France or Europe."}],
    "not_opened_search_summary_only": "no other study is listed here; one Springer page (Wensum catchment, UK) redirected to a login handler and was not opened",
    "second_hand_in_Favre_Demoor_intro": "Keiser and Shapiro (2019, US Clean Water Act grants, upstream/downstream triple difference); Chabe-Ferret et al. (2021, nitrates directive, France). Read only as described there.",
}


def stage_gate():
    r = json.load(open(OUT))
    b1 = r["bar1_presence"]["ammonium"]["20km"]
    am = r["water_quality"]["ammonium"]
    pa, pb = am["placebo"]["main"]["a_upstream_controls"], am["placebo"]["main"]["b_later_downstream_controls"]

    def bar2(x):
        return {"centre": x["rand_centre"], "centre_within_0.03": abs(x["rand_centre"]) <= 0.03, "estimate": x["estimate"],
                "interval": [x["rand_p2.5"], x["rand_p97.5"]], "estimate_inside_interval": x["estimate_inside_interval"],
                "half_width": x["rand_half_width"], "half_width_at_most_0.15": x["rand_half_width"] <= 0.15}
    ga, gb = bar2(pa), bar2(pb)
    ok = lambda g: g["centre_within_0.03"] and g["estimate_inside_interval"] and g["half_width_at_most_0.15"]
    share = am["bar3_primary_downstream_station_years"]["share_station_years_more_than_half_below_limit"]
    r["gate_table"] = {
        "bar1_counts": {"bar": ">= 300 primary-sample events with a usable downstream station", "events_primary": r["events"]["primary_sample_n"],
                        "events_with_usable_downstream_station": b1["events_with_usable_downstream_station"],
                        "of_which_also_usable_upstream": b1["of_which_also_usable_upstream_station"],
                        "result": "PASS" if b1["events_with_usable_downstream_station"] >= 300 else "FAIL"},
        "bar2_placebo": {"bar": "randomisation interval centre within +-0.03, placebo estimate inside the interval, half-width <= 0.15 (ammonium)",
                         "a_upstream_controls": {**ga, "result": "PASS" if ok(ga) else "FAIL"},
                         "b_later_downstream_controls": {**gb, "result": "PASS" if ok(gb) else "FAIL"},
                         "result": "PASS" if ok(ga) and ok(gb) else "FAIL (at least one of the two comparisons fails)"},
        "bar3_quantification_limit": {"bar": "< 40% of downstream station-years with more than half of the ammonium analyses below the limit",
                                      "share": share, "result": "PASS" if share < 0.40 else "FAIL"},
        "bar4_prior_work": {"bar": "no published French or European study with this design found",
                            "found": "Favre and Demoor 2024 (CGDD working paper, Rhin-Meuse, difference-in-differences, new treatment works, ammonium -26%)",
                            "result": "FAIL (a French comparison-design study of the same question was found; its unit is the water body, not plant-level downstream/upstream)"}}
    r["prior_work"] = PRIOR_WORK
    f = {}
    for code, name in PARAMS.items():
        for tg in ("primary", "u2000"):
            fs = glob.glob(f"{VALS}/{name}/{tg}_cut*_*.parquet")
            if fs:
                f[f"{name}/{tg}"] = {"files": len(fs), "rows_fetched": int(sum(len(pd.read_parquet(x, columns=["code_station"])) for x in fs))}
                mf = f"{VALS}/{name}/manifest_{tg}.json"
                if os.path.exists(mf):
                    f[f"{name}/{tg}"].update({k: v for k, v in json.load(open(mf)).items() if k in ("stations", "chunk", "request")})
    r["fetched"] = f
    json.dump(r, open(OUT, "w"), indent=1, default=str)
    return r["gate_table"]


# ----------------------------------------------------------------------------------------------- main
def stage_network():
    e = pd.read_parquet(f"{DER}/events_all.parquet")
    ev = e[e.year.between(2000, TODAY_YEAR) & e.ev_lat.notna()].reset_index()          # all dated plants 2000-: needed for the strict cutoff
    st = load_stations()
    net = Network()
    t = time.time()
    pr, snapped = pair_events(ev, st, net)
    print("pairs", len(pr), "in", round(time.time() - t), "s", snapped, flush=True)
    pr.to_parquet(f"{DER}/pairs_all_dated_plants.parquet")
    st.to_parquet(f"{DER}/stations_metropolitan.parquet")
    # which events were snapped to the network (needed to say how many primary events have a usable snapped point)
    er, _, dist = net.snap(ev.ev_lat.values, ev.ev_lon.values)
    pd.DataFrame({"code": ev.code, "snapped": er >= 0, "snap_km": dist}).to_parquet(f"{DER}/event_snap.parquet")
    sr, _, sdist = net.snap(st.lat.values, st.lon.values)
    pd.DataFrame({"site": st.site, "snapped": sr >= 0, "snap_km": sdist, "main_riv": np.where(sr >= 0, net.main[np.maximum(sr, 0)], -1)}).to_parquet(f"{DER}/station_snap.parquet")
    json.dump(snapped, open(f"{DER}/network_summary.json", "w"))
    return pr


def stage_events():
    os.makedirs(DER, exist_ok=True)
    P = load_plants()
    e = build_events(P)
    e.to_parquet(f"{DER}/events_all.parquet")
    s = events_summary(e)
    json.dump(s, open(f"{DER}/events_summary.json", "w"), indent=1, default=str)
    return e, s


if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "events"
    if st == "events":
        e, s = stage_events()
        print(json.dumps(s, indent=1, default=str))
    elif st == "network":
        stage_network()
    elif st == "gate":
        print(json.dumps(stage_gate(), indent=1))
    elif st == "presence":
        print(json.dumps(stage_presence(), indent=1)[:6000])
    elif st == "analyse":
        stage_analyse(only=sys.argv[2].split(",") if len(sys.argv) > 2 else None)
    elif st == "fetch":
        stage_fetch(param_codes=sys.argv[2].split(",") if len(sys.argv) > 2 else None)
    elif st == "fetch_u2000":
        stage_fetch(param_codes=sys.argv[2].split(",") if len(sys.argv) > 2 else None, samples=("primary", "under2000"), tag="u2000",
                    exclude_primary_stations=True)
