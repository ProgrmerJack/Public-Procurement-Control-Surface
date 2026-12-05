"""R60 Poland: treatment-plant investments and river quality -- THE GATE of results/revival/R60_POLAND_WASTEWATER_PLAN.md (version 2).

Run:  python3 -I scripts/revival/r60_poland_wastewater_gate.py            (about 30-40 minutes; caches go to /tmp/r60_cache)
Outputs: results/revival/r60_poland_wastewater_gate.json   (notes: research_notes/Poland wastewater gate/notes.md)

ABSOLUTE RULE (plan, Gate heading): no water-quality value dated at or after a station's cut-off year is read into any statistic.
Implementation: the cut-off of every station is computed from the plant and station files BEFORE any result file is opened. The result
loader (load_results) then (i) records, for rows at or after the station's cut-off, only the presence of a row (station, parameter, year:
the plan allows presence for the sample bar) and never parses their value, flag or limit; (ii) keeps value, flag and limit only for rows
before the cut-off; (iii) asserts that no kept row is dated at or after its station's cut-off. Stations that no analysis can use (no
coordinate, coordinate shift above 1 km, not on the river network) get cut-off 0, i.e. no value is read at all. Stations that are exposed
to no event plant have no cut-off in the plan; for them the loader uses a ceiling of 2024 (the latest first year of any gate event, so
no placebo statistic can ever need a later year). If the gate passes, the estimate is NOT run (the lead launches it separately).

Everything read is untrusted data: python3 -I, readers only, nothing executed from the files.
"""
import os, re, sys, csv, json, glob, math, zipfile, struct, unicodedata, collections, datetime, pickle, time
import numpy as np
import pandas as pd

REPO = "/home/user/Public-Procurement-Control-Surface"
W = "/home/user/zdata/wastewater"
PROG = f"{W}/pl_gios_programme"
KP = f"{W}/pl_kposk/raw"
U = f"{W}/pl_gios_user"
OUT = f"{REPO}/results/revival/r60_poland_wastewater_gate.json"
CACHE = "/tmp/r60_cache"
os.makedirs(CACHE, exist_ok=True)
R_EARTH = 6371.0088
SEED = 45
NPERM = 1000
EXPO_KM = 20.0           # exposure along the river
POOL_KM = 50.0           # comparison pool: not downstream within 50 km of any plant with works
SNAP_KM = 1.5
SHIFT_M = 1000.0
CEIL = 2024              # loading ceiling for stations that have no cut-off (see docstring)
YEARS = list(range(2016, 2026))
RES = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ----------------------------------------------------------------------------------------------------------- utilities
def hav_m(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * R_EARTH * 1000 * np.arcsin(np.sqrt(a))


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def chord(km):
    return 2 * math.sin(km / (2 * R_EARTH))


def num(x):
    """number from a cell: float, or string with decimal comma / nbsp / blanks; None if not numeric."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("\xa0", " ").strip().replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def okll(lat, lon):
    return lat is not None and lon is not None and 48.9 <= lat <= 55.0 and 14.0 <= lon <= 24.3


def clean(h):
    return re.sub(r"\s+", " ", str(h).replace("\n", " ")).strip() if h is not None else None


# ====================================================================================================== PART 1: EVENTS
def clsinv(s):
    """investment-type code of a free-text/coded cell of the 2018-2022 KPOSK reports (same rules as r59)"""
    s = str(s or "").strip().lower()
    s = re.sub(r"^[a-f] ", "", s)
    if not s or s in ("n.d.", "nie dotyczy", "-", "brak"):
        return None
    if "kilka" in s:
        return "several"
    if s == "bn" or "budowa nowej" in s:
        return "BN"
    if s == "mo" or "gospodarki osadowej" in s:
        return "MO"
    if s == "rm" or "rozbudowa i" in s:
        return "RM"
    if s == "m" or s.startswith("modernizacja"):
        return "M"
    if s == "r" or s.startswith("rozbudowa"):
        return "R"
    if s == "l" or "likwidac" in s:
        return "L"
    return "other"


def read_kposk():
    import openpyxl, xlrd
    old = {2018: dict(first=6, pid=55, pname=56, inv=93, pl=(59, 58), dp=(61, 60)),
           2019: dict(first=6, pid=65, pname=66, inv=103, pl=(142, 143), dp=(144, 145)),
           2020: dict(first=5, pid=58, pname=59, inv=96, pl=(135, 136), dp=(137, 138)),
           2021: dict(first=6, pid=58, pname=59, inv=96, pl=(135, 136), dp=(137, 138))}
    out = []
    for y, c in old.items():
        sh = xlrd.open_workbook(f"{KP}/SPR{y}.xls").sheet_by_name(f"Sprawozdanie {y}")
        for r in range(c["first"], sh.nrows):
            row = sh.row_values(r)
            pid = str(row[c["pid"]]).strip()
            if not pid.startswith("PL"):
                continue
            t = clsinv(row[c["inv"]])
            out.append(dict(report_year=y, plant_id=pid, plant_name=str(row[c["pname"]]).strip(), inv_raw=str(row[c["inv"]]).strip(), inv_type=t or "",
                            inv_date="", inv_year=y if t else "", plant_lat=num(row[c["pl"][0]]), plant_lon=num(row[c["pl"][1]]),
                            dp_lat=num(row[c["dp"][0]]), dp_lon=num(row[c["dp"][1]])))
    new = {2022: dict(pid=3, pname=4, inv=60, pl=(79, 80), dp=(81, 82)),
           2023: dict(pid=4, pname=5, dates=range(62, 68), pl=(88, 89), dp=(90, 91)),
           2024: dict(pid=4, pname=5, dates=range(62, 68), pl=(88, 89), dp=(90, 91))}
    fn = {2022: "SPR2022.xlsx", 2023: "SPR2023_tab.xlsx", 2024: "SPR2024_tab.xlsx"}
    hdr_checks = {}
    for y, c in new.items():
        wb = openpyxl.load_workbook(f"{KP}/{fn[y]}", read_only=True, data_only=True)
        sn = {n.strip().lower(): n for n in wb.sheetnames}
        pn = next(v for k, v in sn.items() if k.startswith("oczyszczalnie"))
        for ri, row in enumerate(wb[pn].iter_rows(values_only=True)):
            if y >= 2023 and ri in (4, 5) and len(row) > 67:     # header rows carrying the type codes over the six date columns
                if any(str(row[j]).strip() in ("BN", "M", "MO", "R", "RM", "L") for j in c["dates"]):
                    hdr_checks[y] = [str(row[j]).strip() for j in c["dates"]]
            if len(row) <= c["pl"][1]:
                continue
            pid = str(row[c["pid"]] or "").strip()
            if not pid.startswith("PL") or len(pid) < 7 or pid.startswith("PL "):
                continue
            base = dict(report_year=y, plant_id=pid, plant_name=str(row[c["pname"]] or "").strip(), plant_lat=num(row[c["pl"][0]]),
                        plant_lon=num(row[c["pl"][1]]), dp_lat=num(row[c["dp"][0]]), dp_lon=num(row[c["dp"][1]]))
            if y == 2022:
                t = clsinv(row[c["inv"]])
                out.append(dict(base, inv_raw=str(row[c["inv"]]).strip(), inv_type=t or "", inv_date="", inv_year=y if t else ""))
            else:
                got = {k: row[j] for k, j in zip(["BN", "M", "MO", "R", "RM", "L"], c["dates"]) if isinstance(row[j], (datetime.datetime, datetime.date))}
                if not got:
                    out.append(dict(base, inv_raw="", inv_type="", inv_date="", inv_year=""))
                for k, v in got.items():
                    out.append(dict(base, inv_raw=k, inv_type=k, inv_date=v.strftime("%Y-%m-%d"), inv_year=v.year))
    return pd.DataFrame(out), hdr_checks


WORK_TYPES = ("BN", "M", "R", "RM", "several")          # plan: new build, modernisation, extension, extension+modernisation, several
ANY_TYPES = ("BN", "M", "MO", "R", "RM", "L", "several")  # any recorded works (comparison-pool exclusion)


def build_events():
    cp = f"{CACHE}/kposk_records.pkl"
    if os.path.exists(cp):
        rec, hdr_checks = pickle.load(open(cp, "rb"))
    else:
        rec, hdr_checks = read_kposk()
        pickle.dump((rec, hdr_checks), open(cp, "wb"))
    rec = rec.copy()
    rec["inv_year_i"] = rec.inv_year.map(lambda v: int(v) if str(v).isdigit() else None)
    typed = rec[rec.inv_type.isin(ANY_TYPES) & rec.inv_year_i.notna()].copy()
    info = dict(header_codes_over_the_six_date_columns_2023_2024=hdr_checks,
                mapping=dict(
                    rule="2018-2022: one cell per plant and year holds the investment type completed in the report year; text mapped by clsinv: "
                         "'BN' or 'budowa nowej' -> BN new build; 'M' or text starting 'modernizacja' (also with a leading letter c/d/e/f) -> M modernisation; "
                         "'R' or text starting 'rozbudowa' -> R extension; 'RM' or text containing 'rozbudowa i' -> RM extension with modernisation; "
                         "'MO' or 'gospodarki osadowej' -> MO sludge part only (ignored as an event, kept for the pool exclusion); 'L' or 'likwidac' -> L liquidation "
                         "(ignored as event, kept for the pool exclusion); text containing 'kilka' -> several (type unstated; counts as works); 'n.d.', 'nie dotyczy', '-', blank -> no record; "
                         "anything else -> other (no works: 2018 'dane posiada Urząd Gminy'; 2022 'Montaż kotłowni gazowej'). The one text 'Modernizacja stacji transformatorowej "
                         "Oczyszczalni Ścieków w Mokrej Prawej' (2022) starts with 'modernizacja' and is therefore coded M, as in the earlier counts (r59).  "
                         "2023 and 2024: six date columns headed BN, M, MO, R, RM, L (technical-acceptance date of the completed investment); a date present = a record of that type; "
                         "the year of the record is the year of the date. There is no 'several' category in 2023-2024.",
                    sludge_only="2018-2022: code MO; 2023-2024: only the MO date column filled (a plant with MO and another type that year has works through the other type)",
                    liquidation="code L in all years"),
                records_by_year_and_type={f"{k[0]}|{k[1] or 'none'}": int(v) for k, v in rec.groupby(["report_year", "inv_type"]).size().items()},
                n_records=int(len(rec)), n_plants_in_any_file=int(rec.plant_id.nunique()))
    typed = typed[(typed.inv_year_i >= 2018) & (typed.inv_year_i <= 2024)]
    info["typed_records_outside_2018_2024_dropped"] = int(((rec.inv_type.isin(ANY_TYPES)) & rec.inv_year_i.notna()).sum() - len(typed))
    info["duplicate_plant_year_type_records_collapsed"] = int(typed.duplicated(["plant_id", "inv_year_i", "inv_type"]).sum())
    typed = typed.drop_duplicates(["plant_id", "inv_year_i", "inv_type"])
    rows, plant_any = [], {}
    for pid, g in typed.groupby("plant_id"):
        plant_any[pid] = g
        w = g[g.inv_type.isin(WORK_TYPES)]
        if len(w) == 0:
            continue
        yrs = sorted(set(w.inv_year_i.astype(int)))
        first = yrs[0]
        last = first
        while last + 1 in yrs:
            last += 1
        later = [y for y in yrs if y > last + 1 or (y > last)]
        # coordinates: discharge point from the first works year's record(s) (earliest report year first), else that record's plant coordinates
        gw = w[w.inv_year_i == first].sort_values("report_year")
        lat = lon = None
        src = "none"
        for r in gw.itertuples():
            if okll(r.dp_lat, r.dp_lon):
                lat, lon, src = r.dp_lat, r.dp_lon, "discharge point"
                break
        if src == "none":
            for r in gw.itertuples():
                if okll(r.plant_lat, r.plant_lon):
                    lat, lon, src = r.plant_lat, r.plant_lon, "plant"
                    break
        rows.append(dict(plant_id=pid, plant_name=gw.plant_name.iloc[0], first_year=first, last_year=last, works_years=yrs, later_run=bool(later),
                         later_years=later, types_first_year=",".join(sorted(set(gw.inv_type))), lat=lat, lon=lon, coord_src=src))
    ev = pd.DataFrame(rows).sort_values("plant_id").reset_index(drop=True)
    # all plants with any recorded works 2018-2024 (pool exclusion): coordinates as above
    ap = []
    for pid, g in plant_any.items():
        g = g.sort_values(["inv_year_i", "report_year"])
        lat = lon = None
        for r in g.itertuples():
            if okll(r.dp_lat, r.dp_lon):
                lat, lon = r.dp_lat, r.dp_lon
                break
        if lat is None:
            for r in g.itertuples():
                if okll(r.plant_lat, r.plant_lon):
                    lat, lon = r.plant_lat, r.plant_lon
                    break
        ap.append(dict(plant_id=pid, lat=lat, lon=lon, types=",".join(sorted(set(g.inv_type))), is_event=pid in set(ev.plant_id)))
    anyp = pd.DataFrame(ap)
    info["N_events_plants_with_works_type_BN_M_R_RM_several"] = int(len(ev))
    info["events_by_first_year"] = {str(y): int((ev.first_year == y).sum()) for y in range(2018, 2025)}
    info["events_by_first_year_and_types_that_year"] = {str(y): dict(collections.Counter(",".join(sorted(set(t.split(",")))) for t in ev[ev.first_year == y].types_first_year)) for y in range(2018, 2025)}
    info["events_with_multi_year_run(last_year>first_year)"] = int((ev.last_year > ev.first_year).sum())
    info["run_length_distribution"] = {str(k): int(v) for k, v in (ev.last_year - ev.first_year + 1).value_counts().sort_index().items()}
    info["plants_flagged_later_separate_run"] = int(ev.later_run.sum())
    info["flagged_later_run_by_first_year"] = {str(y): int(ev[ev.first_year == y].later_run.sum()) for y in range(2018, 2025)}
    info["events_with_coordinates"] = int(ev.lat.notna().sum())
    info["events_coordinate_source"] = dict(ev.coord_src.value_counts())
    info["plants_with_any_recorded_works_2018_2024"] = int(len(anyp))
    info["plants_with_any_recorded_works_not_event(sludge_only_or_liquidation_only)"] = int((~anyp.is_event).sum())
    info["plants_with_any_recorded_works_without_coordinates"] = int(anyp.lat.isna().sum())
    info["gate_events_first_year_2021_2024"] = int(((ev.first_year >= 2021) & (ev.first_year <= 2024)).sum())
    return ev, anyp, info


# ====================================================================================================== PART 2: STATIONS
def parse_programme(key, path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    hi = 0
    while not any(isinstance(c, str) and c.strip() == "Kod ppk" for c in rows[hi]):
        hi += 1
    hdr = [clean(c) for c in rows[hi]]
    col = {}
    for i, c in enumerate(hdr):
        if c and c not in col:
            col[c] = i

    def find(prefix):
        for i, c in enumerate(hdr):
            if c and c.startswith(prefix):
                return i
    ix = dict(year=col.get("Rok"), ppk=col["Kod ppk"], lon=find("Długość geograficzna"), lat=find("Szerokość geograficzna"), voiv=col.get("Województwo"),
              cat=col.get("Kategoria jcwp"))
    recs = []
    for r in rows[hi + 1:]:
        if len(r) <= ix["ppk"] or r[ix["ppk"]] in (None, ""):
            continue
        g = lambda k: (r[ix[k]] if ix[k] is not None and ix[k] < len(r) else None)
        recs.append(dict(file=key, year=int(g("year")) if ix["year"] is not None else int(key), ppk=str(g("ppk")).strip(), lon=num(g("lon")), lat=num(g("lat")),
                         voiv=(clean(g("voiv")) or "").lower().replace("pokarpackie", "podkarpackie"), cat=clean(g("cat"))))
    return recs


def build_stations():
    cp = f"{CACHE}/programme_recs.pkl"
    if os.path.exists(cp):
        allr = pickle.load(open(cp, "rb"))
    else:
        allr = []
        for p in glob.glob(f"{PROG}/extracted/*.xlsx"):
            m = re.search(r"(2022-2027|\d{4})\.xlsx$", p)
            r = parse_programme(m.group(1), p)
            log("programme", m.group(1), len(r))
            allr += r
        pickle.dump(allr, open(cp, "wb"))
    df = pd.DataFrame(allr)
    info = dict(programme_rows=int(len(df)), programme_files=sorted(df.file.unique().tolist()), programme_years=sorted(df.year.unique().tolist()),
                distinct_ppk_codes_in_programme=int(df.ppk.nunique()), rows_without_numeric_coordinates=int(df.lon.isna().sum() + 0) if False else int((df.lon.isna() | df.lat.isna()).sum()))
    st = []
    for ppk, g in df.groupby("ppk"):
        v = g[g.lon.notna() & g.lat.notna()]
        voiv = g.voiv[g.voiv != ""].mode()
        voiv = voiv.iloc[0] if len(voiv) else ""
        if len(v) == 0:
            st.append(dict(ppk=ppk, lon=None, lat=None, loc_year=None, diam_m=None, from_first_m=None, voiv=voiv, cat=g.cat.dropna().iloc[0] if g.cat.notna().any() else None))
            continue
        v = v.assign(plan=(v.file == "2022-2027").astype(int)).sort_values(["year", "plan"])
        first = v.iloc[0]       # earliest programme year; an annual programme file before the plan file when both hold that year
        pts = sorted({(round(a, 6), round(b, 6)) for a, b in zip(v.lon, v.lat)})
        diam = 0.0
        if len(pts) > 1:
            P = np.array(pts)
            for i in range(len(P)):
                diam = max(diam, float(hav_m(P[i, 1], P[i, 0], P[:, 1], P[:, 0]).max()))
        ff = float(hav_m(first.lat, first.lon, v.lat.values, v.lon.values).max())
        st.append(dict(ppk=ppk, lon=float(first.lon), lat=float(first.lat), loc_year=int(first.year), diam_m=diam, from_first_m=ff, voiv=voiv,
                       cat=g.cat.dropna().iloc[0] if g.cat.notna().any() else None))
    st = pd.DataFrame(st)
    info["stations_in_programme_files"] = int(len(st))
    info["with_numeric_coordinate"] = int(st.lon.notna().sum())
    info["without_any_numeric_coordinate"] = int(st.lon.isna().sum())
    info["coordinate_shift_gt_1km_max_pairwise(dropped)"] = int((st.diam_m > SHIFT_M).sum())
    info["coordinate_shift_gt_1km_measured_from_earliest_year(for_comparison)"] = int((st.from_first_m > SHIFT_M).sum())
    info["stations_with_more_than_one_coordinate_pair"] = int((st.diam_m > 1).sum())
    info["earliest_programme_year_distribution"] = {str(k): int(v) for k, v in st.loc_year.value_counts().sort_index().items()}
    info["voivodeship_missing"] = int((st.voiv == "").sum())
    st["shift_drop"] = st.diam_m > SHIFT_M
    return st, info


# ====================================================================================================== PART 3: RIVER NETWORK
def read_hydrorivers():
    cp = f"{CACHE}/hydrorivers_pl.pkl"
    if os.path.exists(cp):
        return pickle.load(open(cp, "rb"))
    z = zipfile.ZipFile(f"{W}/rivers/hydrorivers_eu/HydroRIVERS_v10_eu_shp.zip")
    names = {n.split("/")[-1]: n for n in z.namelist()}
    shp = z.read(names["HydroRIVERS_v10_eu.shp"])
    dbf = z.read(names["HydroRIVERS_v10_eu.dbf"])
    nrec, hlen, rlen = struct.unpack("<IHH", dbf[4:12])
    fields, off = [], 32
    while dbf[off] != 0x0D:
        fields.append((dbf[off:off + 11].split(b"\0")[0].decode(), dbf[off + 16]))
        off += 32
    offs, o = {}, 1
    for nm, ln in fields:
        offs[nm] = (o, ln)
        o += ln
    want = ["HYRIV_ID", "NEXT_DOWN", "DIST_DN_KM", "MAIN_RIV"]
    arr = {k: np.empty(nrec) for k in want}
    for i in range(nrec):
        rec = dbf[hlen + i * rlen: hlen + (i + 1) * rlen]
        for k in want:
            a, ln = offs[k]
            arr[k][i] = float(rec[a:a + ln])
    VX, VY, VR, VD = [], [], [], []
    n, p, ri = len(shp), 100, 0
    while p < n and ri < nrec:
        clen = struct.unpack(">i", shp[p + 4:p + 8])[0] * 2
        if struct.unpack("<i", shp[p + 8:p + 12])[0] == 3:
            xmin, ymin, xmax, ymax = struct.unpack("<4d", shp[p + 12:p + 44])
            if xmax >= 13.5 and xmin <= 24.8 and ymax >= 48.5 and ymin <= 55.5:
                npart, npts = struct.unpack("<ii", shp[p + 44:p + 52])
                pts = np.frombuffer(shp, dtype="<f8", count=2 * npts, offset=p + 52 + 4 * npart).reshape(-1, 2)
                seg = hav_m(pts[:-1, 1], pts[:-1, 0], pts[1:, 1], pts[1:, 0]) / 1000
                VX.append(pts[:, 0]); VY.append(pts[:, 1]); VD.append(np.r_[np.cumsum(seg[::-1])[::-1], 0.0]); VR.append(np.full(len(pts), ri, np.int32))
        ri += 1
        p += 8 + clen
    out = (arr, *map(np.concatenate, (VX, VY, VR, VD)))
    pickle.dump(out, open(cp, "wb"))
    return out




from scipy.spatial import cKDTree  # noqa: E402


class River:
    """HydroRIVERS v1.0 Europe. A point is snapped to the nearest reach vertex (within SNAP_KM); its position along the river is the distance
    to the river mouth: DIST_DN_KM of the reach (from the reach's downstream end) plus the remaining length of the reach from the vertex."""

    def __init__(self):
        arr, VX, VY, VR, VD = read_hydrorivers()
        self.VR, self.VD = VR, VD
        self.tree = cKDTree(xyz(VY, VX))
        ids = arr["HYRIV_ID"].astype(np.int64)
        idmap = {int(v): k for k, v in enumerate(ids)}
        nd = arr["NEXT_DOWN"].astype(np.int64)
        self.nxt = np.array([idmap.get(int(v), -1) if v != 0 else -1 for v in nd])
        self.dn = arr["DIST_DN_KM"]
        self.up = collections.defaultdict(list)
        for r, d in enumerate(self.nxt):
            if d >= 0:
                self.up[int(d)].append(r)

    def snap(self, lat, lon):
        d, j = self.tree.query(xyz(lat, lon))
        d = d * R_EARTH
        ok = d <= SNAP_KM
        reach = np.where(ok, self.VR[j], -1)
        pos = np.where(ok, self.dn[self.VR[j]] + self.VD[j], np.nan)
        return reach, pos, d

    def around(self, a, pa, st_by_reach, st_pos, maxkm, sides=("down", "up")):
        """stations within maxkm ALONG THE RIVER of a point at (reach a, position pa). Returns {station index: (side, distance km)}; side is 'down'
        (station below the point), 'up' (above) or 'same' (|distance| <= 0.1 km on the same path: neither side)."""
        out = {}
        if "down" in sides:
            r = a
            for _ in range(5000):
                for j in st_by_reach.get(r, ()):
                    d = pa - st_pos[j]               # positive: station is downstream of the point
                    if r == a and d < 0:
                        continue                     # upstream part of the plant's own reach (handled in the upstream pass)
                    if abs(d) <= 0.1:
                        out[j] = ("same", abs(d))
                    elif 0 < d <= maxkm:
                        out[j] = ("down", d)
                if pa - self.dn[r] > maxkm:
                    break
                r = int(self.nxt[r])
                if r < 0:
                    break
        if "up" in sides:
            stack, seen = [a], {a}
            while stack:
                r = stack.pop()
                for j in st_by_reach.get(r, ()):
                    d = st_pos[j] - pa               # positive: station is upstream of the point
                    if r == a and d < 0:
                        continue
                    if abs(d) <= 0.1:
                        out[j] = ("same", abs(d))
                    elif 0 < d <= maxkm:
                        out[j] = ("up", d)
                for u in self.up.get(r, ()):
                    if u not in seen and self.dn[u] - pa <= maxkm:
                        seen.add(u)
                        stack.append(u)
        return out


# ====================================================================================================== PART 4: GEOGRAPHY
def build_geography():
    ev, anyp, evinfo = build_events()
    st, stinfo = build_stations()
    river = River()
    G = dict(events=evinfo, stations=stinfo)
    # --- plants: snap -------------------------------------------------------------------------------------------------------------------------
    for d in (ev, anyp):
        d["has_xy"] = d.lat.notna()
        r, p, dist = river.snap(d.lat.fillna(0).values, d.lon.fillna(0).values)
        d["reach"] = np.where(d.has_xy, r, -1)
        d["pos"] = np.where(d.has_xy, p, np.nan)
        d["snapped"] = d.reach >= 0
    G["events"]["events_snapped_to_network_1.5km"] = int(ev.snapped.sum())
    G["events"]["events_not_placeable_on_network(no_coordinates_or_not_snapped)"] = int((~ev.snapped).sum())
    G["events"]["events_without_coordinates"] = int((~ev.has_xy).sum())
    G["events"]["gate_events_2021_2024_snapped"] = int(((ev.first_year >= 2021) & ev.snapped).sum())
    G["events"]["works_plants_snapped(any_recorded_works)"] = int(anyp.snapped.sum())
    # --- stations: steps -----------------------------------------------------------------------------------------------------------------------
    steps = collections.OrderedDict()
    steps["1 stations in the programme files (any programme year 2016-2027)"] = int(len(st))
    st["has_xy"] = st.lon.notna()
    steps["2 with a coordinate"] = int(st.has_xy.sum())
    st["keep_loc"] = st.has_xy & ~st.shift_drop
    steps["3 coordinates stable (max pairwise shift <= 1 km); dropped: %d" % int((st.has_xy & st.shift_drop).sum())] = int(st.keep_loc.sum())
    r, p, dist = river.snap(st.lat.fillna(0).values, st.lon.fillna(0).values)
    st["reach"] = np.where(st.keep_loc, r, -1)
    st["pos"] = np.where(st.keep_loc, p, np.nan)
    st["snapped"] = st.reach >= 0
    steps["4 snapped to HydroRIVERS within 1.5 km"] = int(st.snapped.sum())
    st_by_reach = collections.defaultdict(list)
    for j in np.flatnonzero(st.snapped.values):
        st_by_reach[int(st.reach.iloc[j])].append(j)
    st_pos = st.pos.values
    # --- exposure to event plants (20 km along the river) -----------------------------------------------------------------------------------------
    expo = collections.defaultdict(list)            # station index -> [(plant_id, side, km, first_year)]
    plant_side = {}
    for i, e in ev[ev.snapped].iterrows():
        a = river.around(int(e.reach), float(e.pos), st_by_reach, st_pos, EXPO_KM)
        plant_side[e.plant_id] = a
        for j, (side, d) in a.items():
            expo[j].append((e.plant_id, side, d, int(e.first_year)))
    st["n_expo"] = [len([x for x in expo.get(j, []) if x[1] in ("down", "up")]) for j in range(len(st))]
    st["exposed_down"] = [any(x[1] == "down" for x in expo.get(j, [])) for j in range(len(st))]
    st["exposed_up"] = [any(x[1] == "up" for x in expo.get(j, [])) for j in range(len(st))]
    st["exposed"] = st.exposed_down | st.exposed_up
    st["same_point_only"] = [(not st.exposed.iloc[j]) and any(x[1] == "same" for x in expo.get(j, [])) for j in range(len(st))]
    fy = [sorted({x[3] for x in expo.get(j, []) if x[1] in ("down", "up")}) for j in range(len(st))]
    st["first_years_exposed"] = fy
    st["cutoff"] = [min(f) if f else None for f in fy]
    st["shared"] = [len(f) > 1 for f in fy]
    steps["5 exposed (down- or upstream within 20 km along the river of >= 1 event plant)"] = int(st.exposed.sum())
    steps["5a   of which downstream of >= 1 event plant"] = int(st.exposed_down.sum())
    steps["5b   of which upstream of >= 1 event plant"] = int(st.exposed_up.sum())
    steps["5c   of which both down- and upstream (of different or the same plants)"] = int((st.exposed_down & st.exposed_up).sum())
    steps["5d   unexposed stations 'same point' (|distance| <= 0.1 km) with an event plant and no other exposure"] = int(st.same_point_only.sum())
    steps["6 shared: exposed to event plants with different first years (dropped from the primary analysis)"] = int(st.shared.sum())
    steps["7 exposed and not shared"] = int((st.exposed & ~st.shared).sum())
    # --- plants with any works: downstream within 50 km (pool exclusion) -----------------------------------------------------------------------------
    st["down50"] = False
    st["same_works_plant"] = False        # within 0.1 km of a works plant's discharge point: neither up- nor downstream (boundary case)
    for i, e in anyp[anyp.snapped].iterrows():
        a = river.around(int(e.reach), float(e.pos), st_by_reach, st_pos, POOL_KM, sides=("down",))
        for j, (side, d) in a.items():
            if side == "down":
                st.iat[j, st.columns.get_loc("down50")] = True
            elif side == "same":
                st.iat[j, st.columns.get_loc("same_works_plant")] = True
    # --- unplaceable event plants within 20 km straight line --------------------------------------------------------------------------------------
    un = ev[ev.has_xy & ~ev.snapped]
    st["near_unplaced_event"] = False
    if len(un):
        tr = cKDTree(xyz(st.lat.fillna(0).values, st.lon.fillna(0).values))
        for i, e in un.iterrows():
            for j in tr.query_ball_point(xyz([e.lat], [e.lon])[0], chord(EXPO_KM)):
                if st.has_xy.iloc[j]:
                    st.iat[j, st.columns.get_loc("near_unplaced_event")] = True
    G["stations"]["steps"] = steps
    G["stations"]["event_plants_with_coordinates_not_snapped(within_20km_straight_line_pool_rule)"] = int(len(un))
    # load cut-off (see docstring): plan cut-off if exposed; ceiling if usable but unexposed; 0 (no value read) if the station can never be used
    st["load_cut"] = np.where(st.snapped, np.where(st.exposed, st.cutoff.fillna(0), CEIL), 0).astype(int)
    G["stations"]["load_cutoff_distribution"] = {str(k): int(v) for k, v in st.load_cut.value_counts().sort_index().items()}
    return ev, anyp, st, plant_side, expo, G




# ====================================================================================================== PART 5: RESULTS (loader with the cut-off filter)
from lxml import etree  # noqa: E402

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _col_idx(ref):
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = n * 26 + ord(ch.upper()) - 64
        else:
            break
    return n - 1


def xlsx_rows(path, want_header_key="Kod stanowiska"):
    """stream the rows of the first sheet whose first row contains want_header_key; yields {column index: value} (numbers as float, text as str)."""
    z = zipfile.ZipFile(path)
    ss = []
    try:
        f = z.open("xl/sharedStrings.xml")
        for ev, el in etree.iterparse(f, tag=NS + "si"):
            ss.append("".join(t.text or "" for t in el.iter(NS + "t")))
            el.clear()
    except KeyError:
        pass
    wb = etree.parse(z.open("xl/workbook.xml"))
    rels = etree.parse(z.open("xl/_rels/workbook.xml.rels"))
    rid = {r.get("Id"): r.get("Target") for r in rels.getroot()}
    sheets = []
    for s in wb.getroot().iter(NS + "sheet"):
        t = rid[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")].lstrip("/")
        sheets.append((s.get("name"), t if t.startswith("xl/") else "xl/" + t))
    for name, target in sheets:
        first = True
        ok = False
        for ev, row in etree.iterparse(z.open(target), tag=NS + "row"):
            vals = {}
            for c in row:
                t = c.get("t")
                v = c.find(NS + "v")
                if t == "s":
                    x = ss[int(v.text)] if v is not None and v.text is not None else None
                elif t == "inlineStr":
                    x = "".join(tt.text or "" for tt in c.iter(NS + "t"))
                else:
                    x = v.text if v is not None else None
                    if x is not None and t not in ("str", "e", "b"):
                        try:
                            x = float(x)
                        except ValueError:
                            pass
                if x is not None:
                    vals[_col_idx(c.get("r"))] = x
            row.clear()
            while row.getprevious() is not None:
                del row.getparent()[0]
            if first:
                first = False
                hv = {x.strip() for x in vals.values() if isinstance(x, str)}
                if not (want_header_key in hv and "Wartość" in hv):
                    break           # not the results sheet
                ok = True
            yield vals
        if ok:
            return
    raise RuntimeError("no results sheet in " + path)


def result_files():
    out = [(2016, glob.glob(f"{U}/archive_zip/extracted/RW_2016/*/Dane pomiarowe_2016_RW.xlsx")[0]),
           (2017, glob.glob(f"{U}/archive_zip/extracted/RW_2017/*/Dane pomiarowe_2017_RW.xlsx")[0]),
           (2018, glob.glob(f"{U}/archive_zip/extracted/RW_2018/*/Dane pomiarowe_2018_RW.xlsx")[0]),
           (2019, glob.glob(f"{U}/rw_2019/extracted/*/fizykochemia*.xlsx")[0])]
    for y, d in ((2020, f"{U}/rw_2020/extracted/*"), (2021, f"{U}/archive_zip/extracted/RW_2021/*"), (2022, f"{U}/archive_zip/extracted/RW_2022/*"),
                 (2023, f"{U}/archive_zip/extracted/RW_2023"), (2024, f"{U}/archive_zip/extracted/RW_2024")):
        for p in sorted(glob.glob(d + "/*.xlsx")):
            if re.match(r"^\d\d_", os.path.basename(p)):
                out.append((y, p))
    out.append((2025, f"{U}/rw_2025/Dane za 2025_RW.xlsx"))
    return out


PPK_RE = re.compile(r"^PL\d\dS\d{4}_\d{4}$")


def param_of(det):
    d = det.strip()
    if re.match(r"^3\.5\.1([._ ]|$)", d) and "Azot amonowy" in d:
        return "NH4"
    if re.match(r"^3\.2\.2", d) and "BZT5" in d:
        return "BOD5"
    if re.match(r"^3\.5\.7", d) and "Fosfor ogólny" in d:
        return "TP"
    return None


def unit_key(u):
    u = re.sub(r"\s+", "", str(u).lower()).replace("³", "3").replace("₂", "2")
    return u.replace("dm3", "l")


# every spelling seen in the files for each parameter; all are mg per litre of the form named by the determinand
# (ammonium nitrogen as N, BOD5 as O2, total phosphorus as P); factor 1. Anything else (blank, '2.2') is excluded and counted.
UNIT_OK = {"NH4": {"mg/l", "mgn-nh4/l", "mgn/l", "mg/ln-nh4", "mg/ln", "mgnnh4/l", "mg/n-nh4l", "mg/lnnh4"},
           "BOD5": {"mg/l", "mgo2/l", "mg/lo2"},
           "TP": {"mg/l", "mgp/l", "mg/lp"}}

CUT = {}      # ppk -> load cut-off year (set before the pool is forked)


def load_file(arg):
    y, path = arg
    it = xlsx_rows(path)
    hdr = next(it)
    h = {}
    for k, v in hdr.items():
        if isinstance(v, str):
            h.setdefault(re.sub(r"\s+", " ", v.strip()), k)

    def find(prefix, exclude=None):
        for k, v in h.items():
            if k.startswith(prefix) and not (exclude and k.startswith(exclude)):
                return v
    ic = dict(st=find("Kod stanowiska"), det=find("Wskaźnik"), val=find("Wartość"), unit=find("Jednostka"), loq=find("Granica oznaczalności"),
              flag=find("Czy poniżej granicy oznaczalności"))
    assert all(v is not None for v in ic.values()), (path, ic)
    pres = collections.Counter()
    kept = []
    cnt = collections.Counter()
    units_all = collections.Counter()
    for r in it:
        cnt["rows_total"] += 1
        det = r.get(ic["det"])
        if not isinstance(det, str):
            continue
        par = param_of(det)
        if par is None:
            continue
        code = str(r.get(ic["st"], "")).strip()
        ppk = code[:14]
        if not PPK_RE.match(ppk):
            cnt[f"{par}|station_code_not_a_ppk_pattern"] += 1
            continue
        cnt[f"{par}|rows"] += 1
        pres[(ppk, par, y)] += 1
        units_all[(par, y, str(r.get(ic["unit"], "")).strip())] += 1          # unit string is metadata, not a value
        cut = CUT.get(ppk, 0)
        if y >= cut:
            cnt[f"{par}|withheld_at_or_after_cutoff"] += 1      # value, flag and limit of this row are NOT read
            continue
        # ---- from here on only rows dated before the station's cut-off ----
        uk = unit_key(r.get(ic["unit"], ""))
        if uk not in UNIT_OK[par]:
            cnt[f"{par}|unit_not_recognised_excluded"] += 1
            continue
        flag = None
        for off in (0, 1, 2):          # 2017: for 981 ammonium rows (similar for the other two) the flag sits one or two columns to the left
            c = r.get(ic["flag"] - off)
            if isinstance(c, str) and c.strip().lower() in ("tak", "nie"):
                flag = c.strip().lower() == "tak"
                if off:
                    cnt[f"{par}|flag_found_left_of_header_position"] += 1
                break
        val = num(r.get(ic["val"]))
        loq = num(r.get(ic["loq"]))
        if flag is None:
            flag = False if val is not None else None
            if flag is None:
                cnt[f"{par}|no_flag_and_no_value_excluded"] += 1
                continue
            cnt[f"{par}|flag_missing_value_present_taken_as_quantified"] += 1
        if flag:
            kept.append((ppk, par, y, float("nan"), 1, loq if (loq is not None and loq > 0) else float("nan")))
            if not (loq is not None and loq > 0):
                cnt[f"{par}|flagged_without_own_limit"] += 1
        else:
            if val is None:
                cnt[f"{par}|quantified_without_value_excluded"] += 1
                continue
            if val <= 0:
                cnt[f"{par}|quantified_value_not_positive_excluded"] += 1
                continue
            kept.append((ppk, par, y, val, 0, loq if (loq is not None and loq > 0) else float("nan")))
        cnt[f"{par}|kept"] += 1
    return y, os.path.basename(path), pres, kept, cnt, units_all


def load_results(cut):
    """Load ammonium nitrogen, BOD5 and total phosphorus 2016-2025. cut: ppk -> year; rows dated at or after it are never parsed."""
    global CUT
    CUT = cut
    import hashlib
    key = hashlib.sha1(json.dumps(sorted(cut.items())).encode()).hexdigest()[:12]
    cp = f"{CACHE}/results_{key}.pkl"
    if os.path.exists(cp):
        log("results cache hit", cp)
        return pickle.load(open(cp, "rb"))
    from multiprocessing import Pool
    files = result_files()
    log("loading", len(files), "result files")
    with Pool(4) as pool:
        out = pool.map(load_file, files, chunksize=1)
    pres = collections.Counter()
    kept = []
    cnt = collections.Counter()
    units = collections.Counter()
    rows_year = collections.Counter()
    for y, fn, p, k, c, u in out:
        pres.update(p)
        kept += k
        for kk, v in c.items():
            if kk == "rows_total":
                rows_year[y] += v
            else:
                cnt[(y, kk)] += v
        units.update(u)
    K = pd.DataFrame(kept, columns=["ppk", "par", "year", "val", "flag", "loq"])
    # ---- assertion of the absolute rule: no kept row is dated at or after its station's cut-off ----
    cutser = K.ppk.map(CUT)
    assert cutser.notna().all()
    assert (K.year < cutser).all(), "a value at or after the station's cut-off was kept"
    res = (K, pres, cnt, units, rows_year)
    pickle.dump(res, open(cp, "wb"))
    return res


# ====================================================================================================== PART 6: STATION-YEAR MEANS
def station_year_means(K, pres, cnt):
    """below-limit rule: flagged row = half of its own limit; limit missing -> half of the lowest limit reported for that parameter and year
    (lowest positive limit among the rows loaded for that parameter and year, i.e. the pre-cut-off rows). Returns the table of station-year means of ln."""
    K = K.copy()
    low = K[K.loq.notna()].groupby(["par", "year"]).loq.min()
    K["fb"] = [low.get((p, y), np.nan) for p, y in zip(K.par, K.year)]
    own = K.loq.notna()
    K["fallback_used"] = (K.flag == 1) & ~own
    lim = np.where(own, K.loq, K.fb)
    conc = np.where(K.flag == 1, lim / 2.0, K.val)
    K["conc"] = conc
    n_unusable = int(np.isnan(conc).sum())
    K = K[~np.isnan(K.conc)].copy()
    K["lx"] = np.log(K.conc)
    g = K.groupby(["par", "ppk", "year"])
    SY = g.agg(n=("lx", "size"), nflag=("flag", "sum"), ybar=("lx", "mean"), nfb=("fallback_used", "sum")).reset_index()
    info = dict(rows_kept_pre_cutoff=int(len(K) + n_unusable), flagged_rows=int((K.flag == 1).sum()), flagged_rows_fallback_limit_used=int(K.fallback_used.sum()),
                rows_dropped_no_value_and_no_limit_anywhere=n_unusable, share_flagged_all_kept_rows=round(float((K.flag == 1).mean()), 4))
    tab = {}
    for (p, y), gg in K.groupby(["par", "year"]):
        tab[f"{p}|{y}"] = dict(rows=int(len(gg)), flagged=int((gg.flag == 1).sum()), share_flagged=round(float((gg.flag == 1).mean()), 4),
                               fallback_used=int(gg.fallback_used.sum()), lowest_limit_used_for_fallback=(None if np.isnan(low.get((p, y), np.nan)) else float(low[(p, y)])))
    info["by_parameter_year"] = tab
    info["by_parameter"] = {p: dict(rows=int(len(gg)), flagged=int((gg.flag == 1).sum()), share_flagged=round(float((gg.flag == 1).mean()), 4),
                                    flagged_with_fallback=int(gg.fallback_used.sum()), share_of_flagged_needing_fallback=round(float(gg.fallback_used.sum() / max(1, (gg.flag == 1).sum())), 4))
                            for p, gg in K.groupby("par")}
    return SY, info


# ====================================================================================================== PART 7: GATE
def test_a(D, seed=SEED):
    """design (a): one observation per plant = downstream change minus upstream change; the label swap within a plant turns D into -D."""
    D = np.asarray(D, float)
    n = len(D)
    if n == 0:
        return dict(N=0)
    rng = np.random.default_rng(seed)
    S = rng.integers(0, 2, size=(NPERM, n)) * 2 - 1
    perm = (S * D).mean(axis=1)
    lo, hi = np.percentile(perm, [2.5, 97.5])
    est = float(D.mean())
    return dict(N=int(n), estimate=est, interval_2_5=float(lo), interval_97_5=float(hi), half_width=float((hi - lo) / 2), estimate_inside_interval=bool(lo <= est <= hi),
                se_of_mean_by_formula=float(D.std(ddof=1) / math.sqrt(n)) if n > 1 else None)


def test_b(strata, seed=SEED):
    """design (b): strata[(voivodeship, y1, y2)] = (event changes, comparison-station changes). Statistic: mean over event units of
    (own change - mean change of the comparison stations of its stratum). Permutation of event status across ALL units (events and comparison
    stations) within each stratum, the number of events per stratum fixed."""
    keys = sorted(k for k, (E, C) in strata.items() if len(E) > 0 and len(C) > 0)
    dropped_events = int(sum(len(E) for k, (E, C) in strata.items() if len(E) > 0 and len(C) == 0))
    if not keys:
        return dict(N=0, events_dropped_no_comparison_station=dropped_events)
    NE = sum(len(strata[k][0]) for k in keys)
    est = sum(np.sum(strata[k][0]) - len(strata[k][0]) * np.mean(strata[k][1]) for k in keys) / NE
    rng = np.random.default_rng(seed)
    perm = np.zeros(NPERM)
    for k in keys:
        E, C = np.asarray(strata[k][0], float), np.asarray(strata[k][1], float)
        allv = np.concatenate([E, C])
        nE = len(E)
        for b in range(NPERM):
            idx = rng.permutation(len(allv))
            perm[b] += allv[idx[:nE]].sum() - nE * allv[idx[nE:]].mean()
    perm /= NE
    lo, hi = np.percentile(perm, [2.5, 97.5])
    return dict(N=int(NE), n_strata=len(keys), n_comparison_station_observations=int(sum(len(strata[k][1]) for k in keys)), estimate=float(est),
                interval_2_5=float(lo), interval_97_5=float(hi), half_width=float((hi - lo) / 2), estimate_inside_interval=bool(lo <= est <= hi),
                events_dropped_no_comparison_station=dropped_events)


def smd(strata_levels):
    """standardised difference of the pre-cut-off level, event units vs comparison stations, within voivodeship x year pair strata.
    numerator: mean over event units of (own level - mean level of the comparison stations in its stratum); denominator: pooled within-stratum SD of
    the level over all units of the strata used.  Also the event-weighted mean of the per-stratum standardised differences (stratum SD)."""
    keys = [k for k, (E, C) in strata_levels.items() if len(E) > 0 and len(C) > 0]
    if not keys:
        return dict(N=0)
    NE = sum(len(strata_levels[k][0]) for k in keys)
    num_ = sum(np.sum(strata_levels[k][0]) - len(strata_levels[k][0]) * np.mean(strata_levels[k][1]) for k in keys) / NE
    ss, dfree = 0.0, 0
    for k in keys:
        allv = np.concatenate([strata_levels[k][0], strata_levels[k][1]])
        ss += float(((allv - allv.mean()) ** 2).sum())
        dfree += len(allv) - 1
    sd = math.sqrt(ss / dfree) if dfree > 0 else float("nan")
    # per-stratum version (strata with >= 3 units)
    per, w = [], []
    for k in keys:
        allv = np.concatenate([strata_levels[k][0], strata_levels[k][1]])
        if len(allv) >= 3 and allv.std(ddof=1) > 0:
            per.append((np.mean(strata_levels[k][0]) - np.mean(strata_levels[k][1])) / allv.std(ddof=1))
            w.append(len(strata_levels[k][0]))
    return dict(N_events=int(NE), n_strata=len(keys), mean_difference_in_log_units=float(num_), pooled_within_stratum_sd=float(sd), standardised_difference=float(num_ / sd),
                per_stratum_version=(float(np.average(per, weights=w)) if per else None), n_strata_in_per_stratum_version=len(per))


def analyse(ev, anyp, st, plant_side, K, pres, SY, cnt_info):
    A = {}
    st = st.reset_index(drop=True)
    pidx = {p: j for j, p in enumerate(st.ppk)}
    PRES = {p: collections.defaultdict(set) for p in ("NH4", "BOD5", "TP")}
    for (ppk, par, y), n in pres.items():
        PRES[par][ppk].add(y)
    PRES = {p: {k: sorted(v) for k, v in d.items()} for p, d in PRES.items()}
    YB = {p: {} for p in PRES}
    NF = {}
    for r in SY.itertuples():
        YB[r.par][(r.ppk, r.year)] = r.ybar
        if r.par == "NH4":
            NF[(r.ppk, r.year)] = (r.n, r.nflag)
    cut = dict(zip(st.ppk, st.load_cut))
    # the same assertion on the station-year table that all statistics are computed from
    assert all(y < cut[ppk] for (ppk, y) in YB["NH4"]) and all(y < cut[ppk] for p in ("BOD5", "TP") for (ppk, y) in YB[p])
    has_nh4 = np.array([p in PRES["NH4"] for p in st.ppk])
    st["has_nh4"] = has_nh4
    # ------------------------------------------------------------------------------------------------------------------- station counts through the steps
    pool_steps = collections.OrderedDict()
    nh4_ppk = set(PRES["NH4"])
    pool_steps["P0 stations with >= 1 ammonium result row 2016-2025 (any outcome), all ppk codes in the result files"] = len(nh4_ppk)
    in_prog = nh4_ppk & set(st.ppk)
    pool_steps["P1 of which in the programme files (hence with a coordinate)"] = len(in_prog)
    m = st.has_nh4.values.copy()
    pool_steps["P2 coordinates stable (shift <= 1 km)"] = int((m & st.keep_loc.values).sum())
    m = m & st.keep_loc.values
    m = m & st.snapped.values
    pool_steps["P3 snapped to the river network (1.5 km)"] = int(m.sum())
    m = m & ~st.down50.values
    pool_steps["P4 not downstream within 50 km of any plant with recorded works"] = int(m.sum())
    m = m & ~st.same_works_plant.values
    pool_steps["P5 not within 0.1 km of a works plant's discharge point (boundary case, neither up nor downstream)"] = int(m.sum())
    m = m & ~st.near_unplaced_event.values
    pool_steps["P6 not within 20 km (straight line) of an event plant that cannot be placed on the network = comparison pool"] = int(m.sum())
    st["pool"] = m
    pool_steps["info: pool stations upstream of an event plant within 20 km (cut-off applies)"] = int((m & st.exposed.values).sum())
    pool_steps["info: pool stations shared between event plants with different first years (kept in the pool; plan lists no such exclusion)"] = int((m & st.shared.values).sum())
    pool_steps["info: pool stations never exposed to an event plant"] = int((m & ~st.exposed.values).sum())
    A["comparison_pool_steps"] = pool_steps
    pool_by_voiv = collections.defaultdict(list)
    for j in np.flatnonzero(m):
        pool_by_voiv[st.voiv.iloc[j]].append(st.ppk.iloc[j])
    # eligible station set for the plant-side stations
    elig = (st.snapped & ~st.shared & st.has_nh4 & st.keep_loc).values
    A["event_side_station_steps"] = {
        "S1 programme stations with coordinates, stable, snapped (step 4 of the station table)": int(st.snapped.sum()),
        "S2 exposed within 20 km along the river": int(st.exposed.sum()),
        "S3 exposed and not shared": int((st.exposed & ~st.shared).sum()),
        "S4 exposed, not shared, with >= 1 ammonium result row (the eligible stations, reading A)": int((st.exposed & ~st.shared & st.has_nh4).sum()),
        "S4a   of which downstream of >= 1 event plant": int((st.exposed_down & ~st.shared & st.has_nh4).sum()),
        "S4b   of which upstream of >= 1 event plant": int((st.exposed_up & ~st.shared & st.has_nh4).sum()),
        "exposed stations dropped as shared that have ammonium rows": int((st.exposed & st.shared & st.has_nh4).sum()),
    }

    # ------------------------------------------------------------------------------------------------------------------- pair helpers
    def main_pair(ppk, F, L):
        ys = PRES["NH4"].get(ppk, [])
        b = [y for y in ys if y < F]
        a = [y for y in ys if y > L]
        return (max(b), min(a)) if b and a else None

    def usable(par, ppk, pair):
        return pair is not None and (ppk, pair[0]) in YB[par] and (ppk, pair[1]) in YB[par]

    def placebo_pair(ppk, F):
        ys = [y for y in PRES["NH4"].get(ppk, []) if y < F]
        return (ys[-2], ys[-1]) if len(ys) >= 2 else None

    def six_pair(ppk, F):
        ys = [y for y in PRES["NH4"].get(ppk, []) if y < F]
        return (ys[-1] - 6, ys[-1]) if ys and (ys[-1] - 6) in ys else None

    def delta(par, ppk, pair):
        if not usable(par, ppk, pair):
            return float("nan")
        return YB[par][(ppk, pair[1])] - YB[par][(ppk, pair[0])]

    # candidates for each event: eligible downstream / upstream stations sorted by along-river distance
    evs = ev[ev.snapped].reset_index(drop=True)
    cand = {}
    for e in evs.itertuples():
        ds, us = [], []
        for j, (side, d) in plant_side[e.plant_id].items():
            if not elig[j]:
                continue
            (ds if side == "down" else us if side == "up" else []).append((d, st.ppk.iloc[j]))
        cand[e.plant_id] = (sorted(ds), sorted(us))

    def choose(cands, needf, reading):
        """A: the nearest eligible station, whatever data it has. B: the nearest eligible station that has the pair asked for."""
        if reading == "A":
            return (cands[0][1], needf(cands[0][1])) if cands else None
        for d, ppk in cands:
            p = needf(ppk)
            if p is not None:
                return (ppk, p)
        return None

    out = {}
    for reading in ("A", "B"):
        R = {}
        # ---------------------------------------------------------- bar 2 (presence only): all events with a main pair
        by_year = {}
        tot_a = tot_b = tot_b_strict = 0
        diag2 = collections.Counter()
        main_units = []
        for e in evs.itertuples():
            F, L = int(e.first_year), int(e.last_year)
            cd, cu = cand[e.plant_id]
            needf = lambda ppk, F=F, L=L: main_pair(ppk, F, L)
            D = choose(cd, needf, reading)
            Uu = choose(cu, needf, reading)
            okb = D is not None and D[1] is not None
            oka = okb and Uu is not None and Uu[1] is not None and Uu[1] == D[1]
            tot_a += oka
            tot_b += okb
            diag2["events_with_eligible_downstream_station"] += bool(cd)
            diag2["events_with_eligible_upstream_station"] += bool(cu)
            diag2["events_with_both"] += bool(cd and cu)
            diag2["downstream_choice_has_main_pair"] += okb
            diag2["upstream_choice_has_main_pair"] += bool(Uu is not None and Uu[1] is not None)
            strict = False
            if okb:
                jD = pidx[D[0]]
                v = st.voiv.iloc[jD]
                y1, y2 = D[1]
                for q in pool_by_voiv.get(v, ()):
                    ys = PRES["NH4"].get(q, [])
                    if y1 in ys and y2 in ys and q != D[0]:
                        strict = True
                        break
            tot_b_strict += strict
            c = by_year.setdefault(F, [0, 0, 0, 0])
            c[0] += 1
            c[1] += bool(oka)
            c[2] += bool(okb)
            c[3] += bool(strict)
        R["bar2_main_pair_counts"] = dict(diagnostics=dict(diag2), events_placed_on_network=int(len(evs)), a_events_with_main_pair=int(tot_a), b_events_with_main_pair=int(tot_b),
                                          b_events_with_main_pair_and_at_least_one_pool_station_with_both_years_in_voivodeship_presence_only=int(tot_b_strict),
                                          by_first_year={str(k): dict(zip(["events", "a", "b", "b_with_pool_station"], v)) for k, v in sorted(by_year.items())})
        # ---------------------------------------------------------- bar 1: placebo, events with first year 2021-2024
        gate = evs[(evs.first_year >= 2021) & (evs.first_year <= 2024)]
        R["gate_events"] = int(len(gate))
        for pairkind, pf in (("two_year", placebo_pair), ("six_year", six_pair)):
            sel = []
            diag = collections.Counter()
            for e in gate.itertuples():
                F = int(e.first_year)
                cd, cu = cand[e.plant_id]
                diag["gate_events"] += 1
                diag["with_eligible_downstream_station"] += bool(cd)
                diag["with_eligible_upstream_station"] += bool(cu)
                needf = lambda ppk, F=F: (pf(ppk, F) if usable("NH4", ppk, pf(ppk, F)) else None)
                if reading == "A":
                    D = (cd[0][1], pf(cd[0][1], F)) if cd else None
                    Uu = (cu[0][1], pf(cu[0][1], F)) if cu else None
                    # reading A: nearest eligible station; its pair must exist and have usable values
                    if D and not usable("NH4", D[0], D[1]):
                        D = (D[0], None)
                    if Uu and not usable("NH4", Uu[0], Uu[1]):
                        Uu = (Uu[0], None)
                else:
                    D = choose(cd, needf, "B")
                    Uu = choose(cu, needf, "B")
                diag["downstream_station_has_pair"] += bool(D and D[1])
                diag["upstream_station_has_pair"] += bool(Uu and Uu[1])
                sel.append((e, D, Uu))
            # design (a)
            a_units = []
            for e, D, Uu in sel:
                if D and Uu and D[1] and Uu[1] and D[1] == Uu[1]:
                    a_units.append((e.plant_id, int(e.first_year), D[0], Uu[0], D[1]))
            for pid, F, dn_, up_, pair in a_units:
                assert pair[1] < F and pair[1] < cut[dn_] and pair[1] < cut[up_] and cut[dn_] == F and cut[up_] == F, "placebo year at or after a cut-off"
            diag["a_both_sides_same_pair"] = len(a_units)
            # design (b)
            b_units = [(e.plant_id, int(e.first_year), D[0], D[1]) for e, D, Uu in sel if D and D[1]]
            for pid, F, dn_, pair in b_units:
                assert pair[1] < F and pair[1] < cut[dn_] and cut[dn_] == F, "placebo year at or after a cut-off"
            diag["b_downstream_with_pair"] = len(b_units)
            diag["b_units_sharing_a_station_with_another_plant"] = len(b_units) - len({u[2] for u in b_units})
            R[f"placebo_{pairkind}_diagnostics"] = dict(diag)
            for par in ("NH4", "BOD5", "TP"):
                # (a)
                Dv, rows_a = [], []
                for pid, F, dn_, up_, pair in a_units:
                    d1, d2 = delta(par, dn_, pair), delta(par, up_, pair)
                    if not (np.isnan(d1) or np.isnan(d2)):
                        Dv.append(d1 - d2)
                        rows_a.append(dict(plant=pid, first_year=F, down=dn_, up=up_, pair=list(pair), d_down=round(d1, 4), d_up=round(d2, 4)))
                ra = test_a(Dv)
                ra["units_before_requiring_this_parameter"] = len(a_units)
                # (b)
                strata, rows_b, lev1, lev2 = {}, [], {}, {}
                for pid, F, dn_, pair in b_units:
                    d1 = delta(par, dn_, pair)
                    if np.isnan(d1):
                        continue
                    jv = st.voiv.iloc[pidx[dn_]]
                    key = (jv, pair[0], pair[1])
                    if key not in strata:
                        C, Lc1, Lc2 = [], [], []
                        for q in pool_by_voiv.get(jv, ()):
                            dq = delta(par, q, pair)
                            if not np.isnan(dq):
                                C.append(dq)
                                Lc1.append(YB[par][(q, pair[0])])
                                Lc2.append(0.5 * (YB[par][(q, pair[0])] + YB[par][(q, pair[1])]))
                        strata[key] = [[], C]
                        lev1[key] = [[], Lc1]
                        lev2[key] = [[], Lc2]
                    strata[key][0].append(d1)
                    lev1[key][0].append(YB[par][(dn_, pair[0])])
                    lev2[key][0].append(0.5 * (YB[par][(dn_, pair[0])] + YB[par][(dn_, pair[1])]))
                    rows_b.append(dict(plant=pid, first_year=F, down=dn_, pair=list(pair), voivodeship=jv, d_down=round(d1, 4)))
                rb = test_b(strata)
                rb["units_before_requiring_this_parameter"] = len(b_units)
                rb["comparison_stations_per_stratum_median"] = float(np.median([len(c) for e_, c in strata.values() if len(e_)])) if strata else None
                cell = dict(design_a=ra, design_b=rb)
                if par == "NH4":
                    cell["balance_bar4_level_at_first_placebo_year"] = smd(lev1)
                    cell["balance_bar4_level_mean_of_both_placebo_years"] = smd(lev2)
                    cell["units_a"] = rows_a
                    cell["units_b"] = rows_b
                R[f"placebo_{pairkind}_{par}"] = cell
        out[reading] = R
    A["readings"] = out
    # ------------------------------------------------------------------------------------------------------------------- bar 3: flagged ammonium station-years downstream
    sy = SY[SY.par == "NH4"].copy()
    sy["f"] = sy.nflag / sy.n
    sy["over_half"] = sy.f > 0.5
    ex_dn = set(st.ppk[(st.exposed_down & st.snapped & st.keep_loc).values])
    ex_dn_ns = set(st.ppk[(st.exposed_down & ~st.shared & st.snapped & st.keep_loc).values])
    b3 = {}
    for nm, S in (("all_stations_downstream_within_20km_of_any_event_plant", ex_dn), ("same_excluding_shared_stations", ex_dn_ns)):
        s = sy[sy.ppk.isin(S)]
        b3[nm] = dict(stations_with_ammonium_pre_cutoff=int(s.ppk.nunique()), station_years=int(len(s)), station_years_over_half_flagged=int(s.over_half.sum()),
                      share=round(float(s.over_half.mean()), 4) if len(s) else None, rows=int(s.n.sum()), share_of_rows_flagged=round(float(s.nflag.sum() / s.n.sum()), 4) if len(s) else None)
    for reading in ("A", "B"):
        units = out[reading]["placebo_two_year_NH4"]["units_b"]
        S = {u["down"] for u in units}
        s = sy[sy.ppk.isin(S)]
        b3[f"nearest_eligible_downstream_stations_of_gate_events_reading_{reading}"] = dict(stations=len(S), station_years=int(len(s)), station_years_over_half_flagged=int(s.over_half.sum()),
                                                                                            share=round(float(s.over_half.mean()), 4) if len(s) else None)
    A["bar3_flagged_share"] = b3
    A["_cut_pidx_len"] = len(pidx)
    return A, st, PRES, YB


# ====================================================================================================== PART 8: ORCHESTRATION
def gate_table(A):
    t = {}
    for reading, R in A["readings"].items():
        rows = []
        pa, pb = R["placebo_two_year_NH4"]["design_a"], R["placebo_two_year_NH4"]["design_b"]

        def bar1(x):
            if x.get("N", 0) == 0:
                return "FAIL (no observations)"
            ok = x["estimate_inside_interval"] and x["half_width"] <= 0.15
            return ("PASS" if ok else "FAIL") + f" (estimate {x['estimate']:.3f}, interval [{x['interval_2_5']:.3f}, {x['interval_97_5']:.3f}], half-width {x['half_width']:.3f}; inside={x['estimate_inside_interval']}, half-width<=0.15={x['half_width'] <= 0.15})"
        rows.append(dict(bar="1 pre-trend and precision, design (a)", judged_on=f"N={pa.get('N', 0)} plants", verdict=bar1(pa)))
        rows.append(dict(bar="1 pre-trend and precision, design (b)", judged_on=f"N={pb.get('N', 0)} plants", verdict=bar1(pb)))
        b2 = R["bar2_main_pair_counts"]
        rows.append(dict(bar="2 sample, design (a) >= 100", judged_on=f"N={b2['a_events_with_main_pair']} events", verdict="PASS" if b2["a_events_with_main_pair"] >= 100 else "FAIL"))
        rows.append(dict(bar="2 sample, design (b) >= 150", judged_on=f"N={b2['b_events_with_main_pair']} events", verdict="PASS" if b2["b_events_with_main_pair"] >= 150 else "FAIL"))
        b3 = A["bar3_flagged_share"]["all_stations_downstream_within_20km_of_any_event_plant"]
        rows.append(dict(bar="3 flagged share < 40%", judged_on=f"{b3['station_years_over_half_flagged']} of {b3['station_years']} station-years", verdict="PASS" if b3["share"] < 0.40 else "FAIL"))
        s1 = R["placebo_two_year_NH4"].get("balance_bar4_level_at_first_placebo_year", {})
        s2 = R["placebo_two_year_NH4"].get("balance_bar4_level_mean_of_both_placebo_years", {})
        if s1.get("N_events", 0) == 0:
            v4 = "FAIL (no stratum with events and comparison stations)"
        else:
            ok = abs(s1["standardised_difference"]) <= 0.25 and abs(s2["standardised_difference"]) <= 0.25
            v4 = ("PASS" if ok else "FAIL") + f" (level at first placebo year {s1['standardised_difference']:.3f}; mean of both placebo years {s2['standardised_difference']:.3f})"
        rows.append(dict(bar="4 balance for (b) |SMD| <= 0.25", judged_on=f"N={s1.get('N_events', 0)} event units", verdict=v4))
        t[reading] = rows
    return t


def main():
    t0 = time.time()
    ev, anyp, st, plant_side, expo, G = build_geography()
    log("geography done", round(time.time() - t0))
    cut = dict(zip(st.ppk, st.load_cut))
    K, pres, cnt, units, rows_year = load_results(cut)
    log("results loaded", round(time.time() - t0), "kept rows", len(K))
    SY, sinfo = station_year_means(K, pres, cnt)
    A, st2, PRES, YB = analyse(ev, anyp, st, plant_side, K, pres, SY, sinfo)
    RES["plan"] = "results/revival/R60_POLAND_WASTEWATER_PLAN.md version 2"
    RES["run_date"] = time.strftime("%Y-%m-%d %H:%M")
    RES["events_and_plants"] = G["events"]
    RES["stations"] = G["stations"]
    RES["results_loading"] = dict(
        rows_total_by_year={str(y): int(v) for y, v in sorted(rows_year.items())},
        rule="rows dated at or after the station's cut-off: presence counted, value/flag/limit never parsed; kept rows asserted to be dated before the cut-off",
        counts_by_year_and_key={f"{y}|{k}": int(v) for (y, k), v in sorted(cnt.items())},
        kept_rows=int(len(K)), kept_rows_by_parameter={p: int(v) for p, v in K.groupby("par").size().items()},
        max_year_kept_by_station_cutoff_check="assertion passed: every kept row year < its station's load cut-off",
        presence_stations_by_parameter_year={p: {str(y): int(len({k for (k, pp, yy) in pres if pp == p and yy == y})) for y in YEARS} for p in ("NH4", "BOD5", "TP")})
    uy = collections.defaultdict(dict)
    for (p, y, u), n in sorted(units.items()):
        uy[f"{p}|{y}"][u if u != "" else "(blank)"] = int(n)
    RES["units_all_rows_unit_strings"] = uy
    RES["units_harmonisation"] = dict(
        recognised_as_mg_per_litre_of_the_stated_form={p: sorted(v) for p, v in UNIT_OK.items()},
        note="The comparison key lower-cases, removes blanks, turns dm3 into l. Ammonium nitrogen: every recognised spelling (mg N-NH4/l, mgN/l, mg/l N-NH4, mg/l, mg/dm3 ...) is mg N per litre, the determinand being 'Azot amonowy'; "
             "BOD5: mg O2/l; total phosphorus: mg P/l (determinand 'Fosfor ogólny'). No microgram, no NH4+ or PO4 spelling occurs for these three determinands in any year (checked over all rows). "
             "Therefore no conversion factor is applied (all factors 1). Rows with a blank unit (121 per parameter in 2017) or the unit '2.2' (10 BOD5 rows in 2018) are excluded from the statistics and counted. "
             "'Amoniak całkowity' and 'Amoniak niejonowy' (2016-17 only) are different determinands and are not used.")
    RES["below_limit_rule"] = sinfo
    RES["analysis"] = A
    RES["gate_table"] = gate_table(A)
    RES["elapsed_seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(RES, open(OUT, "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    log("written", OUT)


if __name__ == "__main__":
    main()
