"""R59 Poland: station coordinates from the inspectorate's detailed monitoring programmes, coverage of the river-result files,
and plant-investment pairing COUNTS.   Run:  python3 -I scripts/revival/r59_poland_pairing_counts.py   (about 5-10 minutes)

DATA INTAKE AND COUNTS ONLY. No effect is estimated; no water-quality value is read, compared or stored. River results enter only as
PRESENCE (at least one analysis row for a monitoring point, parameter and year) taken from the earlier presence table
(pl_gios_user/derived/pl_river_presence_station_parameter_year.csv). The programme workbooks contain planned sample numbers, not results.

Inputs (all untrusted data, read with plain readers: openpyxl/xlrd for workbooks, nothing executed):
  /home/user/zdata/wastewater/pl_gios_programme/extracted/*.xlsx      12 programme workbooks (2016..2026 and 2022-2027)
  /home/user/zdata/wastewater/pl_gios_user/derived/*                  presence table, station master (2016 coordinates)
  /home/user/zdata/wastewater/pl_kposk/raw/                           KPOSK reports 2018-2024, VI AKPOSK annex 3
  /home/user/zdata/wastewater/rivers/hydrorivers_eu/*.zip            HydroRIVERS v1.0 Europe
  /home/user/zdata/tedcsv/can_2014..2023.parquet                      raw TED award tables (buyer town)
Outputs:
  /home/user/zdata/wastewater/pl_gios_programme/stations.csv
  /home/user/zdata/wastewater/pl_gios_programme/derived/pl_plant_investment_cost_rows_r59.csv
  results/revival/r59_poland_pairing_counts.json
"""
import os, re, sys, csv, json, glob, math, zipfile, struct, unicodedata, collections, datetime, pickle
import numpy as np
import pandas as pd
import openpyxl, xlrd
from scipy.spatial import cKDTree

REPO = "/home/user/Public-Procurement-Control-Surface"
W = "/home/user/zdata/wastewater"
PROG = f"{W}/pl_gios_programme"
DER = f"{W}/pl_gios_user/derived"
KP = f"{W}/pl_kposk/raw"
OUT = f"{REPO}/results/revival/r59_poland_pairing_counts.json"
CACHE = "/tmp/r59_cache"
os.makedirs(CACHE, exist_ok=True)
os.makedirs(f"{PROG}/derived", exist_ok=True)
R_EARTH = 6371.0088
RES = {}


def hav_m(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * R_EARTH * 1000 * np.arcsin(np.sqrt(a))


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def chord(km):
    return 2 * math.sin(km / (2 * R_EARTH))


def norm(s):
    if s is None:
        return ""
    s = str(s).replace("ł", "l").replace("Ł", "L")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def num(x):
    """number from a cell: float, or string with decimal comma / nbsp / trailing blanks; None if not numeric."""
    if x is None:
        return None
    if isinstance(x, bool):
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


# ============================================================================================ PART 1: programme workbooks
def prog_files():
    out = {}
    for p in glob.glob(f"{PROG}/extracted/*.xlsx"):
        m = re.search(r"(2022-2027|\d{4})\.xlsx$", p)
        out[m.group(1)] = p
    return out


def clean(h):
    return re.sub(r"\s+", " ", str(h).replace("\n", " ")).strip() if h is not None else None


def is_tak(v):
    return str(v).strip().upper().startswith("TAK") if v is not None else False


def parse_programme(key, path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    hi = 0
    while not any(c == "Kod ppk" or (isinstance(c, str) and c.strip() == "Kod ppk") for c in rows[hi]):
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
        return None

    ix = dict(year=col.get("Rok"), ppk=col["Kod ppk"], name=col["Nazwa ppk"], lon=find("Długość geograficzna"), lat=find("Szerokość geograficzna"),
              voiv=col.get("Województwo"), cat=col.get("Kategoria jcwp"), jcwp=col["Kod jcwp"], jname=col["Nazwa jcwp"], status=col.get("Status jcwp"),
              area=find("Kategoria obszaru"), river=find("Nazwa badanego zbiornika"), MD=col.get("MD"), MO=col.get("MO"), MB=col.get("MB"))
    det = {"NH4": "Azot amonowy", "BOD5": "BZT5", "TP": "Fosfor ogólny", "DO": "Tlen rozpuszczony"}
    for k, v in det.items():
        ix[k] = col[v]
    recs, ncoordstr = [], 0
    ngrp = {}
    for r in rows[hi + 1:]:
        if len(r) <= ix["ppk"] or r[ix["ppk"]] in (None, ""):
            continue
        g = lambda k: (r[ix[k]] if ix[k] is not None and ix[k] < len(r) else None)
        lon, lat = num(g("lon")), num(g("lat"))
        if not (isinstance(g("lon"), float) and isinstance(g("lat"), float)):
            ncoordstr += 1
        rec = dict(file=key, year=int(g("year")) if ix["year"] is not None else (int(key) if key.isdigit() else None),
                   ppk=str(g("ppk")).strip(), name=clean(g("name")), lon=lon, lat=lat, voiv=(clean(g("voiv")) or "").lower(),
                   cat=clean(g("cat")), jcwp=clean(g("jcwp")), jname=clean(g("jname")), status=clean(g("status")), area=clean(g("area")),
                   river=clean(g("river")), MD=is_tak(g("MD")), MO=is_tak(g("MO")), MB=is_tak(g("MB")))
        for k in det:
            v = num(g(k))
            rec[k] = v if v is not None else 0.0
        recs.append(rec)
    # group columns (text flags) and determinand sample-count columns
    grp_cols = [c for c in hdr if c and (c.startswith("WSKAŹNIKI") or c.startswith("SUBSTANCJE") or c.startswith("SPECYFICZNE") or c in
                                          ("F-CHEM WODA", "BIOTA"))]
    gcount = {}
    for c in grp_cols:
        i = col[c]
        gcount[c] = sum(1 for r in rows[hi + 1:] if i < len(r) and is_tak(r[i]))
    # number of determinand columns with a numeric count column: columns after the last text flag group
    summary = dict(file=os.path.basename(path), key=key, sheets=[w.title for w in wb.worksheets], sheet=ws.title, header_row=hi + 1,
                   n_columns=len(hdr), n_data_rows=len(recs), distinct_ppk=len({r["ppk"] for r in recs}),
                   n_duplicate_ppk_rows=len(recs) - len({(r["ppk"], r["year"]) for r in recs}), coord_cells_not_plain_float=ncoordstr,
                   rows_MD=sum(r["MD"] for r in recs), rows_MO=sum(r["MO"] for r in recs), rows_MB=sum(r["MB"] for r in recs),
                   rows_with_NH4_count_gt0=sum(r["NH4"] > 0 for r in recs), rows_with_DO_gt0=sum(r["DO"] > 0 for r in recs),
                   rows_with_BOD5_gt0=sum(r["BOD5"] > 0 for r in recs), rows_with_TP_gt0=sum(r["TP"] > 0 for r in recs),
                   coord_min=[min(r["lon"] for r in recs if r["lon"] is not None), min(r["lat"] for r in recs if r["lat"] is not None)],
                   coord_max=[max(r["lon"] for r in recs if r["lon"] is not None), max(r["lat"] for r in recs if r["lat"] is not None)],
                   rows_without_coordinates=sum(r["lon"] is None or r["lat"] is None for r in recs),
                   rows_coords_outside_poland_box=sum(1 for r in recs if r["lon"] is not None and not okll(r["lat"], r["lon"])),
                   rows_with_coordinate_gt_1000=sum(1 for r in recs if any(v is not None and abs(v) > 1000 for v in (r["lon"], r["lat"]))),
                   header=hdr, group_column_TAK_counts=gcount,
                   year_values=sorted({r["year"] for r in recs}), rows_per_year={str(k): v for k, v in collections.Counter(r["year"] for r in recs).items()})
    return recs, summary


def build_stations():
    files = prog_files()
    allrecs, summ = {}, {}
    for key in sorted(files):
        recs, s = parse_programme(key, files[key])
        allrecs[key] = recs
        summ[key] = s
        print("programme", key, s["n_data_rows"], "rows,", s["distinct_ppk"], "ppk")
    # collapse exact duplicate rows within a (file, year, ppk)
    ann = {k: v for k, v in allrecs.items() if k != "2022-2027"}
    by = collections.defaultdict(list)
    for k, recs in allrecs.items():
        for r in recs:
            by[r["ppk"]].append(r)
    master = pd.read_csv(f"{DER}/pl_river_station_master.csv")
    m16 = {r.ppk_code: (r.lon_2016, r.lat_2016) for r in master.itertuples() if not pd.isna(r.lon_2016)}
    rows = []
    for ppk, recs in sorted(by.items()):
        a = [r for r in recs if r["file"] != "2022-2027"]
        p = [r for r in recs if r["file"] == "2022-2027"]
        yrs_a = sorted({r["year"] for r in a})
        yrs_p = sorted({r["year"] for r in p})
        valid_rows = [r for r in recs if r["lon"] is not None and okll(r["lat"], r["lon"])]
        variants = {(round(r["lon"], 5), round(r["lat"], 5)) for r in valid_rows}
        # chosen coordinate = the pair that occurs in most programme workbooks (ties: the most recent year)
        cnt = collections.Counter(k for k in {((round(r["lon"], 5), round(r["lat"], 5)), r["file"]) for r in valid_rows} for k in [k[0]])
        last = {}
        for r in valid_rows:
            k = (round(r["lon"], 5), round(r["lat"], 5))
            last[k] = max(last.get(k, 0), r["year"])
        c = None
        if cnt:
            best = max(cnt, key=lambda k: (cnt[k], last[k]))
            c = dict(lon=best[0], lat=best[1], year=last[best])
        shift = 0.0
        if c:
            shift = max(float(hav_m(c["lat"], c["lon"], v[1], v[0])) for v in variants)
        latest = sorted(a or p, key=lambda r: -r["year"])[0]
        rivers = sorted({norm(r["river"]) for r in recs if r["river"]} - {""})
        rows.append(dict(
            ppk_code=ppk, ppk_name=latest["name"], lon=None if not c else c["lon"], lat=None if not c else c["lat"],
            coord_year=None if not c else c["year"], coord_variants=len(variants), max_coord_shift_m=round(shift, 1),
            voivodeship=latest["voiv"].replace("pokarpackie", "podkarpackie"), category=latest["cat"], jcwp_code=latest["jcwp"], jcwp_name=latest["jname"],
            river_name=next((r["river"] for r in sorted(recs, key=lambda r: -r["year"]) if r["river"]), None) or latest["jname"],
            n_jcwp_codes=len({r["jcwp"] for r in recs if r["jcwp"]}),
            years_annual_programmes=" ".join(map(str, yrs_a)), years_plan_2022_27=" ".join(map(str, yrs_p)),
            years_any=" ".join(map(str, sorted(set(yrs_a) | set(yrs_p)))),
            years_NH4_scheduled=" ".join(str(y) for y in yrs_a if any(r["NH4"] > 0 for r in a if r["year"] == y)),
            years_MD=" ".join(str(y) for y in yrs_a if any(r["MD"] for r in a if r["year"] == y)),
            years_MO=" ".join(str(y) for y in yrs_a if any(r["MO"] for r in a if r["year"] == y)),
            years_MB=" ".join(str(y) for y in yrs_a if any(r["MB"] for r in a if r["year"] == y)),
            lon_2016_pobieranie=m16.get(ppk, (None, None))[0], lat_2016_pobieranie=m16.get(ppk, (None, None))[1],
            river_names_norm="|".join(rivers)))
    st = pd.DataFrame(rows)
    st.drop(columns=["river_names_norm"]).to_csv(f"{PROG}/stations.csv", index=False)
    st.to_pickle(f"{CACHE}/stations_full.pkl")
    # check against the 2016 coordinates (Pobieranie sheet) already on disk
    both = st[st.lon_2016_pobieranie.notna() & st.lon.notna()].copy()
    # programme-2016 coordinate specifically
    p16 = {r["ppk"]: (r["lon"], r["lat"]) for r in allrecs["2016"]}
    d16 = np.array([hav_m(m16[k][1], m16[k][0], p16[k][1], p16[k][0]) for k in p16 if k in m16 and p16[k][0] is not None])
    ex = [k for k in ("PL01S0201_0768", "PL02S0101_0453", "PL01S0701_3481", "PL12S0301_0079") if k in p16 and k in m16]
    if len(ex) < 3:
        ex = [k for k in sorted(p16) if k in m16][:3]
    examples = [dict(ppk=k, programme_2016=list(map(float, p16[k])), pobieranie_2016=list(map(float, m16[k])),
                     diff_m=round(float(hav_m(m16[k][1], m16[k][0], p16[k][1], p16[k][0])), 2)) for k in ex[:3]]
    RES["programmes"] = dict(workbooks=summ, n_stations_total=len(st), n_with_coordinates=int(st.lon.notna().sum()),
                             n_in_annual_programmes=int((st.years_annual_programmes != "").sum()),
                             n_only_in_2022_27_plan=int((st.years_annual_programmes == "").sum()),
                             n_ppk_with_coordinate_variants=int((st.coord_variants > 1).sum()),
                             n_ppk_shift_gt_10m=int((st.max_coord_shift_m > 10).sum()), n_ppk_shift_gt_100m=int((st.max_coord_shift_m > 100).sum()),
                             max_shift_m=float(st.max_coord_shift_m.max()),
                             compare_2016_programme_vs_pobieranie=dict(n_compared=int(len(d16)), median_m=float(np.median(d16)),
                                                                     n_gt_1m=int((d16 > 1).sum()), n_gt_10m=int((d16 > 10).sum()), n_gt_100m=int((d16 > 100).sum()),
                                                                     max_m=float(d16.max()), examples=examples),
                             coordinate_system="geographic decimal degrees (lon 14.12-24.14, lat 49.20-54.83, i.e. inside Poland); no value above 1000 in any "
                                               "coordinate column of any workbook, so no PUWG 1992 (EPSG:2180, metres) values; no conversion performed; datum not stated "
                                               "(WGS84/ETRS89 assumed)")
    return st, allrecs


# ============================================================================================ PART 2: coverage of the result files
def coverage(st):
    pres = pd.read_csv(f"{DER}/pl_river_presence_station_parameter_year.csv")
    pres = pres[pres.n_analysis_rows > 0]
    master = pd.read_csv(f"{DER}/pl_river_station_master.csv")
    pat = re.compile(r"^PL\d\dS\d{4}_\d{4}$")
    out = dict(presence_table_rows=int(len(pres)), key_pattern_share=float(pres.ppk_code.map(lambda s: bool(pat.match(s))).mean()),
               parameters=sorted(pres.parameter.unique().tolist()))
    # recheck of the raw 2017 and 2018 station-code format
    recheck = {}
    for y in (2017, 2018):
        fs = glob.glob(f"{W}/pl_gios_user/archive_zip/extracted/RW_{y}/**/Dane pomiarowe*{y}*.xlsx", recursive=True)
        if not fs:
            recheck[y] = "file not found"
            continue
        wb = openpyxl.load_workbook(fs[0], read_only=True, data_only=True)
        ws = wb["WYNIKI"]
        it = ws.iter_rows(values_only=True)
        h = [clean(c) for c in next(it)]
        j = h.index("Kod stanowiska")
        codes = collections.Counter()
        for r in it:
            if len(r) > j and r[j]:
                codes[str(r[j]).strip()] += 1
        c14 = collections.Counter()
        for k, v in codes.items():
            c14[k[:14]] += v
        okp = {k for k in c14 if pat.match(k)}
        in_prog = {k for k in okp if k in set(st.ppk_code)}
        recheck[y] = dict(file=os.path.basename(fs[0]), distinct_station_codes=len(codes), distinct_first14=len(c14), first14_matching_ppk_pattern=len(okp),
                          first14_not_matching_pattern=sorted(set(c14) - okp)[:12], n_not_matching=len(set(c14) - okp),
                          code_len_distribution={str(k): v for k, v in sorted(collections.Counter(len(k) for k in codes).items())},
                          first14_found_in_programme_table=len(in_prog), share_found=round(len(in_prog) / max(1, len(okp)), 4),
                          first14_not_in_programme_table=sorted(okp - in_prog)[:10],
                          example_codes=sorted(codes)[:3])
    out["raw_2017_2018_station_code_recheck"] = recheck
    stc = st.set_index("ppk_code")
    have_prog_only = set(stc.index[stc.lon.notna()])
    have_16 = set(master.ppk_code[master.lon_2016.notna()])
    have_prog = have_prog_only | have_16      # coordinates from any programme year, else from the 2016 sampling-event sheet
    sameyr = {}
    for y in range(2016, 2026):
        sameyr[y] = set(st.ppk_code[st.years_annual_programmes.map(lambda s, y=y: str(y) in s.split())])
    byparam = {p: collections.defaultdict(set) for p in pres.parameter.unique()}
    for r in pres.itertuples():
        byparam[r.parameter][r.ppk_code].add(int(r.year))
    anyres = collections.defaultdict(set)
    for r in master.itertuples():
        for y in str(r.years_with_any_result_rows).split():
            anyres[int(y)].add(r.ppk_code)
    four = collections.defaultdict(set)
    for p in ("ammonium_N", "BOD5", "total_P", "dissolved_O2"):
        for k, ys in byparam[p].items():
            for y in ys:
                four[y].add(k)
    nh4 = collections.defaultdict(set)
    for k, ys in byparam["ammonium_N"].items():
        for y in ys:
            nh4[y].add(k)
    tab = {}
    for y in range(2016, 2026):
        row = {}
        for nm, S in (("any_result_row", anyres[y]), ("any_of_4_parameters", four[y]), ("ammonium", nh4[y])):
            row[nm] = dict(n_codes=len(S), with_programme_coordinates=len(S & have_prog_only), with_coordinates_programme_or_2016_sheet=len(S & have_prog),
                           share=round(len(S & have_prog) / max(1, len(S)), 4), share_programme_only=round(len(S & have_prog_only) / max(1, len(S)), 4),
                           with_coordinates_from_same_year_programme=len(S & sameyr[y] & have_prog_only),
                           with_2016_sheet_coordinates=len(S & have_16), without_coordinates=len(S - have_prog))
        tab[str(y)] = row
    out["coverage_by_year"] = tab
    # repeat-visit pattern, ammonium, stations with coordinates
    nh4y = byparam["ammonium_N"]
    ge = {}
    for k_ in (2, 3, 4):
        ge[f">={k_}_years"] = dict(all=sum(len(v) >= k_ for v in nh4y.values()), with_coordinates=sum(len(v) >= k_ and kk in have_prog for kk, v in nh4y.items()))
    out["ammonium_stations_by_distinct_years"] = dict(n_stations=len(nh4y), n_with_coordinates=sum(k in have_prog for k in nh4y), **ge,
                                                      year_count_distribution_with_coordinates={str(n): c for n, c in sorted(collections.Counter(len(v) for k, v in nh4y.items() if k in have_prog).items())})
    gaps = collections.Counter()
    pat_cnt = collections.Counter()
    for k, ys in nh4y.items():
        if k not in have_prog or len(ys) < 2:
            continue
        s = sorted(ys)
        g = [b - a for a, b in zip(s, s[1:])]
        for x in g:
            gaps["1 (yearly)" if x == 1 else "3 (every three years)" if x == 3 else "other"] += 1
        gs = set(g)
        pat_cnt["all gaps 1" if gs == {1} else "all gaps 3" if gs == {3} else "only 1 and 3" if gs <= {1, 3} else "includes other gap"] += 1
    gap_sizes = collections.Counter()
    for k, ys in nh4y.items():
        if k in have_prog:
            s = sorted(ys)
            for a, b in zip(s, s[1:]):
                gap_sizes[b - a] += 1
    out["ammonium_gap_between_consecutive_result_years_with_coordinates"] = dict(
        pairs=dict(gaps), pairs_by_size={str(k): v for k, v in sorted(gap_sizes.items())}, stations_with_ge2_years_by_pattern=dict(pat_cnt),
        n_stations_ge2_years=sum(pat_cnt.values()))
    # stations that have ammonium results but no coordinates
    out["ammonium_stations_without_coordinates"] = sum(k not in have_prog for k in nh4y)
    return out, byparam, have_prog


# ============================================================================================ PART 3: KPOSK plants
def clsinv(s):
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
    old = {2018: dict(first=6, ag_id=0, ag_name=1, lead=9, gminy=11, pid=55, pname=56, st=57, rec=(62, 63, 64, 65), inv=93, pl=(59, 58), dp=(61, 60),
                      c_tot=116, c_inv=118, own=123, nf=124, wf=125, fo=126, fon=127, loan=None, oth=128),
           2019: dict(first=6, ag_id=0, ag_name=1, lead=9, gminy=11, pid=65, pname=66, st=67, rec=(75, 76, 77, 78), inv=103, pl=(142, 143), dp=(144, 145),
                      c_sum=(124, 125, 126, 127), c_inv=125, own=130, nf=131, wf=132, fo=133, fon=134, loan=135, oth=137),
           2020: dict(first=5, ag_id=0, ag_name=1, lead=10, gminy=12, pid=58, pname=59, st=60, rec=(68, 69, 70, 71), inv=96, pl=(135, 136), dp=(137, 138),
                      c_sum=(117, 118, 119, 120), c_inv=118, own=123, nf=124, wf=125, fo=126, fon=127, loan=128, oth=130),
           2021: dict(first=6, ag_id=0, ag_name=1, lead=10, gminy=12, pid=58, pname=59, st=60, rec=(68, 69, 70, 71), inv=96, pl=(135, 136), dp=(137, 138),
                      c_sum=(117, 118, 119, 120), c_inv=118, own=123, nf=124, wf=125, fo=126, fon=127, loan=128, oth=130)}
    out = []
    for y, c in old.items():
        sh = xlrd.open_workbook(f"{KP}/SPR{y}.xls").sheet_by_name(f"Sprawozdanie {y}")
        for r in range(c["first"], sh.nrows):
            row = sh.row_values(r)
            pid = str(row[c["pid"]]).strip()
            if not pid.startswith("PL"):
                continue
            t = clsinv(row[c["inv"]])
            if "c_tot" in c:
                tot = num(row[c["c_tot"]])
            else:
                vals = [num(row[i]) for i in c["c_sum"]]
                tot = sum(v for v in vals if v is not None) if any(v is not None for v in vals) else None
            out.append(dict(report_year=y, plant_id=pid, plant_name=str(row[c["pname"]]).strip(), status=str(row[c["st"]]).strip(),
                            ag_id=str(row[c["ag_id"]]).strip(), ag_name=str(row[c["ag_name"]]).strip(), lead_gmina=str(row[c["lead"]]).strip(),
                            gminy=str(row[c["gminy"]]).strip(), rec1=str(row[c["rec"][0]]).strip(), rec2=str(row[c["rec"][1]]).strip(),
                            rec3=str(row[c["rec"][2]]).strip(), rec_direct=str(row[c["rec"][3]]).strip(), inv_raw=str(row[c["inv"]]).strip(),
                            inv_type=t or "", inv_date="", inv_year=y if t else "",
                            plant_lat=num(row[c["pl"][0]]), plant_lon=num(row[c["pl"][1]]), dp_lat=num(row[c["dp"][0]]), dp_lon=num(row[c["dp"][1]]),
                            cost_investment=num(row[c["c_inv"]]), cost_plant_total=tot, own=num(row[c["own"]]), nfosigw=num(row[c["nf"]]),
                            wfosigw=num(row[c["wf"]]), foreign=num(row[c["fo"]]), foreign_name=str(row[c["fon"]]).strip(),
                            loans=num(row[c["loan"]]) if c["loan"] is not None else None, other=num(row[c["oth"]]),
                            cost_level="agglomeration row (plant and network on one row)"))
    new = {2022: dict(sheet="Oczyszczalnie 2022", ag_sheet="Aglomeracje 2022", ag_id=0, ag_name=1, pid=3, pname=4, st=5, rec=(15, 16, 17, 18), inv=60,
                      c_inv=65, c_tot=68, own=69, nf=70, wf=71, fo=72, fon=73, loan=74, oth=76, pl=(79, 80), dp=(81, 82)),
           2023: dict(sheet="Oczyszczalnie 2023", ag_sheet="Aglomeracje 2023", ag_id=1, ag_name=2, pid=4, pname=5, st=6, rec=(21, 22, 23, 24), dates=range(62, 68),
                      c_inv=74, c_tot=77, own=78, nf=79, wf=80, fo=81, fon=82, loan=83, oth=85, pl=(88, 89), dp=(90, 91)),
           2024: dict(sheet="Oczyszczalnie 2024", ag_sheet="Aglomeracje 2024", ag_id=1, ag_name=2, pid=4, pname=5, st=6, rec=(21, 22, 23, 24), dates=range(62, 68),
                      c_inv=74, c_tot=77, own=78, nf=79, wf=80, fo=81, fon=82, loan=83, oth=85, pl=(88, 89), dp=(90, 91))}
    fn = {2022: "SPR2022.xlsx", 2023: "SPR2023_tab.xlsx", 2024: "SPR2024_tab.xlsx"}
    for y, c in new.items():
        wb = openpyxl.load_workbook(f"{KP}/{fn[y]}", read_only=True, data_only=True)
        sn = {n.strip().lower(): n for n in wb.sheetnames}
        agn = next(v for k, v in sn.items() if k.startswith("aglomeracje"))
        ag = {}
        for r in wb[agn].iter_rows(values_only=True):
            if r and len(r) > 15 and isinstance(r[1], str) and r[1].startswith("PL") and len(r[1]) >= 7:
                ag[r[1].strip()] = (str(r[13] or "").strip(), str(r[15] or "").strip())
        pn = next(v for k, v in sn.items() if k.startswith("oczyszczalnie"))
        for row in wb[pn].iter_rows(values_only=True):
            if len(row) <= c["pl"][1]:
                continue
            pid = str(row[c["pid"]] or "").strip()
            if not pid.startswith("PL") or len(pid) < 7 or pid.startswith("PL "):
                continue
            agid = str(row[c["ag_id"]] or "").strip()
            lead, gm = ag.get(agid, ("", ""))
            base = dict(report_year=y, plant_id=pid, plant_name=str(row[c["pname"]] or "").strip(), status=str(row[c["st"]] or "").strip(), ag_id=agid,
                        ag_name=str(row[c["ag_name"]] or "").strip(), lead_gmina=lead, gminy=gm, rec1=str(row[c["rec"][0]] or "").strip(),
                        rec2=str(row[c["rec"][1]] or "").strip(), rec3=str(row[c["rec"][2]] or "").strip(), rec_direct=str(row[c["rec"][3]] or "").strip(),
                        plant_lat=num(row[c["pl"][0]]), plant_lon=num(row[c["pl"][1]]), dp_lat=num(row[c["dp"][0]]), dp_lon=num(row[c["dp"][1]]),
                        cost_investment=num(row[c["c_inv"]]), cost_plant_total=num(row[c["c_tot"]]), own=num(row[c["own"]]), nfosigw=num(row[c["nf"]]),
                        wfosigw=num(row[c["wf"]]), foreign=num(row[c["fo"]]), foreign_name=str(row[c["fon"]] or "").strip(),
                        loans=num(row[c["loan"]]), other=num(row[c["oth"]]), cost_level="plant (section 'na oczyszczalnie')")
            if y == 2022:
                t = clsinv(row[c["inv"]])
                out.append(dict(base, inv_raw=str(row[c["inv"]]).strip(), inv_type=t or "", inv_date="", inv_year=y if t else ""))
            else:
                got = {k: row[j] for k, j in zip(["BN", "M", "MO", "R", "RM", "L"], c["dates"]) if isinstance(row[j], (datetime.datetime, datetime.date))}
                if not got:
                    out.append(dict(base, inv_raw="", inv_type="", inv_date="", inv_year=""))
                for k, v in got.items():
                    out.append(dict(base, inv_raw=k, inv_type=k, inv_date=v.strftime("%Y-%m-%d"), inv_year=v.year))
    df = pd.DataFrame(out)
    # VI AKPOSK annex 3: planned investments (cost in thousand PLN), plant level where a plant id exists
    wb = openpyxl.load_workbook(f"{KP}/VIAKPOSK_zal3.xlsx", read_only=True, data_only=True)
    ak = {}
    for r in wb.worksheets[0].iter_rows(values_only=True):
        if len(r) > 120 and isinstance(r[64], str) and r[64].startswith("PL") and len(r[64]) >= 7:
            ak[r[64].strip()] = dict(plan_cost_plant_sludge_treat=num(r[108]), plan_cost_plant_sludge_all=num(r[110]), plan_cost_total=num(r[112]),
                                     plan_own=num(r[113]), plan_nfosigw=num(r[114]), plan_wfosigw=num(r[115]), plan_foreign=num(r[116]), plan_foreign_name=r[117])
    return df, ak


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


def augment(st):
    """station frame for pairing: programme stations plus monitoring points that only occur in the 2016 sampling-event sheet (coordinates from there)"""
    master = pd.read_csv(f"{DER}/pl_river_station_master.csv")
    ex = master[master.lon_2016.notna() & ~master.ppk_code.isin(set(st.ppk_code))]
    add = pd.DataFrame(dict(ppk_code=ex.ppk_code.values, ppk_name=ex.ppk_name_latest.values, lon=ex.lon_2016.values, lat=ex.lat_2016.values,
                            jcwp_code=ex.jcwp_code_latest.values, jcwp_name=None, river_names_norm=""))
    a = pd.concat([st, add], ignore_index=True)
    a["river_names_norm"] = a.river_names_norm.fillna("")
    return a


def pairing(st, byparam, have_prog):
    plants, ak = read_kposk()
    plants.to_csv(f"{PROG}/derived/pl_plant_investment_cost_rows_r59.csv", index=False)
    INC = ("BN", "M", "R", "RM")
    ev = plants[plants.inv_type.isin(INC) & plants.inv_year.apply(lambda v: str(v).isdigit() and 2018 <= int(v) <= 2024)].copy()
    ev["inv_year"] = ev.inv_year.astype(int)

    def coord(r):
        if okll(r.dp_lat, r.dp_lon):
            return r.dp_lat, r.dp_lon, "discharge"
        if okll(r.plant_lat, r.plant_lon):
            return r.plant_lat, r.plant_lon, "plant"
        return None, None, "none"
    cc = ev.apply(coord, axis=1, result_type="expand")
    ev["lat"], ev["lon"], ev["csrc"] = cc[0], cc[1], cc[2]
    ev = ev.sort_values(["inv_year", "plant_id", "report_year"]).drop_duplicates(["plant_id", "inv_year"]).reset_index(drop=True)
    ev["types_that_year"] = ev.apply(lambda r: ",".join(sorted(plants[(plants.plant_id == r.plant_id) & (plants.inv_year.astype(str) == str(r.inv_year)) &
                                                                      plants.inv_type.isin(INC)].inv_type.unique())), axis=1)
    out = dict(codes_used="BN new plant, M modernisation, R extension, RM extension+modernisation; excluded: MO (modernisation of the sludge part only), L (liquidation), "
                          "'several investments' (type not stated), other/unrecognised, E and IVS (2025 form only)",
               events_by_year={str(y): int((ev.inv_year == y).sum()) for y in range(2018, 2025)},
               events_total=int(len(ev)), distinct_plants=int(ev.plant_id.nunique()), events_without_coordinates=int((ev.csrc == "none").sum()),
               events_with_discharge_coordinates=int((ev.csrc == "discharge").sum()), events_with_plant_coordinates_only=int((ev.csrc == "plant").sum()))
    # stations with coordinates and ammonium results
    nh4 = byparam["ammonium_N"]
    S = st[st.ppk_code.isin(nh4.keys()) & st.lon.notna()].reset_index(drop=True)
    S["nh4_years"] = S.ppk_code.map(lambda k: sorted(nh4[k]))
    out["stations_with_coordinates_and_ammonium"] = int(len(S))
    tree = cKDTree(xyz(S.lat, S.lon))
    sy = S.nh4_years.tolist()
    snames = [set(x.split("|")) - {""} | ({norm(j)} if isinstance(j, str) and j else set()) for x, j in zip(S.river_names_norm, S.jcwp_name)]
    valid = ev[ev.csrc != "none"].index.tolist()
    near = {}
    for i in valid:
        r = ev.loc[i]
        near[i] = {R: tree.query_ball_point(xyz([r.lat], [r.lon])[0], chord(R)) for R in (5, 10, 20)}

    def ba(Y, j):
        return any(y < Y for y in sy[j]) and any(y > Y for y in sy[j])
    # name match: receiver (direct) vs river name of station
    def recnames(r):
        return {norm(r.rec_direct)} - {""}
    ev["rec_direct_norm"] = ev.rec_direct.map(norm)
    nm = {}
    for i in valid:
        r = ev.loc[i]
        rn = recnames(r)
        nm[i] = {R: [j for j in near[i][R] if rn and (snames[j] & rn)] for R in (5, 10, 20)}
    # HydroRIVERS
    arr, VX, VY, VR, VD = read_hydrorivers()
    rt = cKDTree(xyz(VY, VX))
    idmap = {int(v): k for k, v in enumerate(arr["HYRIV_ID"].astype(np.int64))}
    nxt = arr["NEXT_DOWN"].astype(np.int64)
    dn = arr["DIST_DN_KM"]
    tol = 1.5

    def snap(lat, lon):
        d, j = rt.query(xyz(lat, lon))
        d = d * R_EARTH
        return np.where(d <= tol, VR[j], -1), np.where(d <= tol, dn[VR[j]] + VD[j], np.nan)
    er, ed = snap(ev.lat.fillna(0).values, ev.lon.fillna(0).values)
    sr, sd = snap(S.lat.values, S.lon.values)
    chains = {}

    def chain(r0):
        if r0 in chains:
            return chains[r0]
        seen, r = {r0: 0}, r0
        for k in range(1, 600):
            ndn = int(nxt[r])
            if ndn == 0 or ndn not in idmap:
                break
            r = idmap[ndn]
            seen[r] = k
        chains[r0] = seen
        return seen

    def topo(i, j):
        """position of station j relative to plant event i: down / up / same_reach_down / same_reach_up / same_reach_undetermined / other / unsnapped"""
        if er[i] < 0 or sr[j] < 0:
            return "unsnapped"
        a, b = int(er[i]), int(sr[j])
        if a == b:
            if sd[j] < ed[i] - 0.1:
                return "down"
            if sd[j] > ed[i] + 0.1:
                return "up"
            return "same_point"
        if b in chain(a):
            return "down"
        if a in chain(b):
            return "up"
        return "other"

    def block(sel):
        """sel(i, R) -> list of station indices for event i within radius R"""
        res = {}
        for R in (5, 10, 20):
            n_st = n_ba = 0
            for i in valid:
                L = sel(i, R)
                if L:
                    n_st += 1
                if any(ba(int(ev.inv_year[i]), j) for j in L):
                    n_ba += 1
            res[f"within_{R}km"] = dict(plants_with_station=n_st, plants_with_before_and_after_station=n_ba)
        return res
    by_year = {}
    for y in range(2018, 2025):
        idx = [i for i in valid if ev.inv_year[i] == y]
        def mk(sel):
            r = {}
            for R in (5, 10, 20):
                a = b = 0
                for i in idx:
                    L = sel(i, R)
                    a += bool(L)
                    b += any(ba(y, j) for j in L)
                r[f"within_{R}km"] = [a, b]
            return r
        by_year[str(y)] = dict(plants=int((ev.inv_year == y).sum()), with_coordinates=len(idx), all_stations=mk(lambda i, R: near[i][R]),
                               same_receiver_name=mk(lambda i, R: nm[i][R]))
    out["by_year_[plants_with_station,plants_with_before_and_after]"] = by_year
    out["pooled_events"] = dict(all_stations=block(lambda i, R: near[i][R]), same_receiver_name=block(lambda i, R: nm[i][R]))
    # distinct plants pooled (a plant counts if any of its events qualifies)
    def distinct(sel):
        seen = {}
        for i in valid:
            ok = any(ba(int(ev.inv_year[i]), j) for j in sel(i, 20))
            seen[ev.plant_id[i]] = seen.get(ev.plant_id[i], False) or ok
        return dict(plants=len(seen), qualifying=sum(seen.values()))
    out["distinct_plants_before_after_20km"] = dict(all_stations=distinct(lambda i, R: near[i][R]), same_receiver_name=distinct(lambda i, R: nm[i][R]))
    # name match quality
    has20 = [i for i in valid if near[i][20]]
    out["receiver_name_match"] = dict(
        events_with_station_within_20km=len(has20), with_direct_receiver_name=sum(bool(ev.rec_direct_norm[i]) for i in has20),
        with_any_station_name_equal_20km=sum(bool(nm[i][20]) for i in has20),
        share_of_those_with_receiver_name=round(sum(bool(nm[i][20]) for i in has20) / max(1, sum(bool(ev.rec_direct_norm[i]) for i in has20)), 3),
        note="plant files give no water-body code, only receiving-water names (orders I-III and direct receiver); station river name = 'Nazwa badanego zbiornika lub cieku' "
             "(2016-2024 programmes) or the water-body name; equality of normalised names, so same name is not proof of the same water body")
    # HydroRIVERS classification of before-and-after stations within 20 km
    snapped_e = int(sum(er[i] >= 0 for i in valid))
    snapped_s = int((sr >= 0).sum())
    hyd = dict(snap_tolerance_km=tol, events_with_coordinates=len(valid), events_snapped=snapped_e, stations_snapped=snapped_s, stations_total=int(len(S)))

    def hclass(sel, label):
        cnt = collections.Counter()
        pl_down, pl_up, pl_both, pl_any = set(), set(), set(), set()
        for i in valid:
            Y = int(ev.inv_year[i])
            lst = [j for j in sel(i, 20) if ba(Y, j)]
            if not lst:
                continue
            ks = {topo(i, j) for j in lst}
            for j in lst:
                cnt[topo(i, j)] += 1
            key = (ev.plant_id[i], Y)
            pl_any.add(key)
            if "down" in ks:
                pl_down.add(key)
            if "up" in ks:
                pl_up.add(key)
            if "down" in ks and "up" in ks:
                pl_both.add(key)
        return dict(event_station_pairs_by_position=dict(cnt), events_with_before_after_station=len(pl_any), events_with_downstream_before_after_station=len(pl_down),
                    events_with_upstream_before_after_station=len(pl_up), events_with_both_upstream_and_downstream_before_after_station=len(pl_both))
    hyd["all_stations_within_20km"] = hclass(lambda i, R: near[i][R], "all")
    hyd["same_receiver_name_stations_within_20km"] = hclass(lambda i, R: nm[i][R], "name")
    # stations with ammonium years before AND after within 5 km restricted topologically
    hyd["note"] = ("position of a station relative to the plant's discharge point: both snapped to the nearest HydroRIVERS reach vertex within the tolerance; 'down' = the station's reach "
                   "is on the NEXT_DOWN path from the plant's reach (or later on the same reach by DIST_DN_KM), 'up' = the plant's reach is on the station's downstream path; 'other' = "
                   "different branch; 'unsnapped' = no reach within tolerance (small streams are missing in HydroRIVERS)")
    out["hydrorivers"] = hyd
    # costs, for the same plants
    ev["rep_row"] = ev.report_year
    cost_cols = ["cost_investment", "cost_plant_total", "own", "nfosigw", "wfosigw", "foreign", "loans", "other"]
    def cov(d):
        r = dict(events=int(len(d)), distinct_plants=int(d.plant_id.nunique()))
        for c in cost_cols:
            r[c + "_non_missing"] = int(d[c].notna().sum())
            r[c + "_gt0"] = int((d[c].fillna(0) > 0).sum())
            r[c + "_non_missing_distinct_plants"] = int(d.loc[d[c].notna(), "plant_id"].nunique())
        r["national_grants_nfosigw_or_wfosigw_gt0"] = int(((d.nfosigw.fillna(0) + d.wfosigw.fillna(0)) > 0).sum())
        r["foreign_name_non_empty"] = int(d.foreign_name.map(lambda s: s not in ("", "nan", "None")).sum())
        r["akposk_planned_cost_available_by_plant_id"] = int(d.plant_id.map(lambda p: p in ak and ak[p]["plan_cost_plant_sludge_all"] is not None).sum())
        r["akposk_planned_total_cost_available"] = int(d.plant_id.map(lambda p: p in ak and ak[p]["plan_cost_total"] is not None).sum())
        r["akposk_planned_foreign_gt0"] = int(d.plant_id.map(lambda p: p in ak and (ak[p]["plan_foreign"] or 0) > 0).sum())
        r["akposk_plant_id_found"] = int(d.plant_id.map(lambda p: p in ak).sum())
        return r
    ba_events = [i for i in valid if any(ba(int(ev.inv_year[i]), j) for j in near[i][20])]
    out["cost_fields"] = dict(
        definitions="amounts in thousand PLN spent IN THE REPORTING YEAR (not a project total): cost_investment = 'koszty związane z inwestycjami na oczyszczalni'; cost_plant_total = plant "
                    "expenditure total (2018: 'oczyszczalnia ogółem'; 2019-2021: sum of documentation, investments, sludge treatment, sludge disposal; 2022-2024: 'wydatki na "
                    "oczyszczalnie (suma)'); sources own / NFOŚiGW grant / WFOŚiGW grant / foreign funds (kwota and fund name) / loans / other. In 2018-2021 the sources are given for the "
                    "whole agglomeration row (network and plant), 2022-2024 for the plant. No separate EU-funds or total-project-cost field exists for completed investments; the "
                    "VI AKPOŚK annex 3 gives PLANNED needs per plant id (total, foreign funds amount) for 2020-2027",
        all_events=cov(ev), events_with_before_after_station_20km=cov(ev.loc[ba_events]),
        by_event_year={str(y): cov(ev[ev.inv_year == y]) for y in range(2018, 2025)})
    ev.drop(columns=["rep_row"]).to_pickle(f"{CACHE}/events.pkl")
    return out, ev, ak


# ============================================================================================ TED link
def ted_link(ev):
    cpvs = {"45252100", "45252127", "45252200", "45232420", "45232421"}
    frames = []
    for y in range(2014, 2024):
        d = pd.read_parquet(f"/home/user/zdata/tedcsv/can_{y}.parquet", columns=["ISO_COUNTRY_CODE", "TYPE_OF_CONTRACT", "CANCELLED", "CPV", "CAE_TOWN", "CAE_NAME", "TITLE", "YEAR", "ID_NOTICE_CAN", "ID_LOT_AWARDED"])
        d = d[(d.ISO_COUNTRY_CODE == "PL") & (d.TYPE_OF_CONTRACT == "W") & (d.CANCELLED != "1") & d.CPV.isin(cpvs)]
        frames.append(d)
    t = pd.concat(frames, ignore_index=True)
    t["towns"] = t.CAE_TOWN.fillna("").map(lambda s: {norm(x) for x in s.split("---")} - {""})
    out = dict(source="tedcsv/can_2014..2023.parquet (raw TED award tables; ted_awards_2012_2023.parquet has no buyer town, only buyer name)", award_rows=int(len(t)),
               notices=int(t.ID_NOTICE_CAN.nunique()), by_year={str(k): int(v) for k, v in t.groupby("YEAR").size().items()})
    idx = collections.defaultdict(list)
    for r in t.itertuples():
        for tw in r.towns:
            idx[tw].append(r)
    plants = ev.drop_duplicates("plant_id")
    ex, n_pl, n_ev = [], 0, 0
    matched = set()
    for r in plants.itertuples():
        names = {norm(r.ag_name), norm(r.lead_gmina)} | {norm(x) for x in re.split(r"[,;\n]", r.gminy)}
        names -= {""}
        hits = []
        for nm_ in names:
            hits += [(nm_, h) for h in idx.get(nm_, [])]
        if hits:
            n_pl += 1
            matched.add(r.plant_id)
            if len(ex) < 10 and (len(matched) % 3 == 1):
                nm_, h = hits[0]
                ex.append(dict(plant_id=r.plant_id, plant=r.plant_name, agglomeration=r.ag_name, event_year=int(r.inv_year), matched_name=nm_,
                               award_year=h.YEAR, buyer=h.CAE_NAME[:80] if isinstance(h.CAE_NAME, str) else None, buyer_town=h.CAE_TOWN, cpv=h.CPV, title=(h.TITLE if isinstance(h.TITLE, str) else "")[:110], n_awards_matched=len(hits)))
    out.update(plants_in_scope=int(len(plants)), plants_with_buyer_town_match=n_pl, share=round(n_pl / max(1, len(plants)), 3), examples=ex,
               note="rough: normalised exact equality of the TED buyer town to the commune names of the plant's agglomeration, its leading commune or the agglomeration name; "
                    "a big town contributes many plants and awards; the award need not concern the plant (CPV 45252100 also covers pumping stations, sludge units, industrial plants)")
    return out


def programme_vs_results(st, byparam):
    """scheduled (programme) versus present (results) stations by year, ammonium; counts only"""
    nh4 = collections.defaultdict(set)
    for k, ys in byparam["ammonium_N"].items():
        for y in ys:
            nh4[y].add(k)
    out = {}
    for y in range(2016, 2026):
        sched = set(st.ppk_code[st.years_annual_programmes.map(lambda x, y=y: str(y) in x.split())])
        sn = set(st.ppk_code[st.years_NH4_scheduled.map(lambda x, y=y: str(y) in x.split())])
        out[str(y)] = dict(scheduled_any_programme=len(sched), scheduled_with_ammonium_samples=len(sn), ammonium_result_stations=len(nh4[y]),
                           both=len(sn & nh4[y]), results_but_not_scheduled_ammonium=len(nh4[y] - sn), scheduled_ammonium_without_result=len(sn - nh4[y]))
    out["2026_scheduled_any"] = int(st.years_annual_programmes.map(lambda x: "2026" in x.split()).sum())
    out["2026_scheduled_ammonium"] = int(st.years_NH4_scheduled.map(lambda x: "2026" in x.split()).sum())
    out["2027_in_plan"] = int(st.years_plan_2022_27.map(lambda x: "2027" in x.split()).sum())
    out["n_years_in_annual_programmes_distribution"] = {str(k): int(v) for k, v in sorted(st.years_annual_programmes.map(lambda x: len(x.split())).value_counts().items())}
    for t in ("MD", "MO", "MB"):
        out[f"stations_with_{t}_in_some_year"] = int((st[f"years_{t}"] != "").sum())
    out["stations_by_category"] = st.category.value_counts(dropna=False).to_dict()
    out["stations_by_voivodeship"] = st.voivodeship.value_counts().to_dict()
    return out


def main():
    st, _ = build_stations()
    cov, byparam, have_prog = coverage(st)
    RES["coverage"] = cov
    RES["programme_vs_results"] = programme_vs_results(st, byparam)
    pr, ev, ak = pairing(augment(st), byparam, have_prog)
    RES["pairing"] = pr
    RES["ted"] = ted_link(ev)
    RES["notes"] = "presence counts only; no concentration statistic"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(RES, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
