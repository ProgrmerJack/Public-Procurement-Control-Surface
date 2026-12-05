"""R57 gate: new treatment plants and river quality in France (pre-event data only).

Plan: results/revival/R57_WASTEWATER_FRANCE_GATE.md     Notes: research_notes/Wastewater France gate/notes.md

Run   python3 -I scripts/revival/r57_wastewater_france_gate.py <stage>
  stages (each caches to /home/user/zdata/wastewater/hubeau_values/derived or hubeau_values/<param>/):
    events        plant layers -> event table, counts by commissioning year x size class, date flags
    network       HydroRIVERS snapping -> event-station pairs (down/up, along-river km <= 20)
    presence      bar 1 (presence files only; NO value is read)
    fetch [param] Hub'Eau analyses for paired stations, ONLY dates before each station's cutoff year (see below)
    analyse       bars 2-3 and the information-only runs; writes results/revival/r57_wastewater_france_gate.json
    all           events, network, presence, analyse   (fetch is run separately, it needs the network)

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


def stage_fetch(param_codes=None, chunk=40, samples=("primary",), tag="primary"):
    cut = station_cutoffs(samples)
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
    elif st == "fetch":
        stage_fetch(param_codes=sys.argv[2].split(",") if len(sys.argv) > 2 else None)
