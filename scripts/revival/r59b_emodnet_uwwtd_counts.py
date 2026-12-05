"""R59b EMODnet Human Activities UWWTD layers (treatment plants 2025-08-21, discharge points 2025-07-18): intake and COUNTS only.

Run with a Python that has pyogrio (GDAL OpenFileGDB driver), pyarrow, pandas, numpy, scipy, e.g. the project-local virtualenv
    python3 -m venv /tmp/venv_ogr && /tmp/venv_ogr/bin/pip install pyogrio pyarrow pandas numpy scipy
    /tmp/venv_ogr/bin/python -I scripts/revival/r59b_emodnet_uwwtd_counts.py
(this run used pyogrio 0.13.0 with bundled GDAL 3.12.4, reading with pyogrio.raw.read_arrow; no GIS desktop software).
Needs the output of r59_poland_pairing_counts.py (derived/pl_plant_investment_cost_rows_r59.csv, stations.csv) for the Polish matching.

Inputs:  /home/user/zdata/wastewater/emodnet_uwwtd/{treatment_plants_20250821,discharge_points_20250718}/extracted/*.gdb
         /home/user/zdata/wastewater/fr_portal_exports/raw/*.csv     (French ministry portal exports 2016-2024)
         /home/user/zdata/wastewater/pl_gios_programme/derived/pl_plant_investment_cost_rows_r59.csv  (KPOSK plant rows 2018-2024)
Output:  results/revival/r59b_emodnet_uwwtd_counts.json
Only recorded treatment categories are compared (no water-quality value is read or compared).
"""
import os, re, csv, glob, json, collections
import numpy as np
import pandas as pd
from pyogrio.raw import read_arrow
from scipy.spatial import cKDTree

W = "/home/user/zdata/wastewater"
E = f"{W}/emodnet_uwwtd"
OUT = "/home/user/Public-Procurement-Control-Surface/results/revival/r59b_emodnet_uwwtd_counts.json"
R_EARTH = 6371.0088
RES = {}


def rd(g, layer):
    meta, tab = read_arrow(g, layer=layer)
    return meta, tab.to_pandas()


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def chord(m):
    return 2 * np.sin(m / 1000 / (2 * R_EARTH))


def main():
    gp = glob.glob(f"{E}/treatment_plants_20250821/extracted/*.gdb")[0]
    gd = glob.glob(f"{E}/discharge_points_20250718/extracted/*.gdb")[0]
    mp, pdat = rd(gp, "EMODnet_HA_UWWTD_TreatmentPlants_Data_20250821")
    ml, ploc = rd(gp, "EMODnet_HA_UWWTD_TreatmentPlants_Locations_20250821")
    md, ddat = rd(gd, "EMODnet_HA_Discharge_Points_Data")
    mdl, dloc = rd(gd, "EMODnet_HA_UWWTD_Discharge_Points_Locations")
    RES["layers"] = {
        "plants_data": dict(rows=len(pdat), fields=list(pdat.columns), geometry="none (attribute table)"),
        "plants_locations": dict(rows=len(ploc), fields=[c for c in ploc.columns if c != "SHAPE"], geometry="Point, EPSG:4326"),
        "dcp_data": dict(rows=len(ddat), fields=list(ddat.columns), geometry="none (attribute table)"),
        "dcp_locations": dict(rows=len(dloc), fields=[c for c in dloc.columns if c != "SHAPE"], geometry="Point, EPSG:4326")}
    for d in (pdat, ddat):
        d["Year"] = d.Year.astype("Int64")
    # ---- plants
    p = pdat.copy()
    p["tr"] = p.Treatment.fillna("").str.strip().str.lower()
    LV = {"no treatment": 0, "primary": 1, "secondary": 2, "more stringent": 3}
    p["lvl"] = p.tr.map(LV)
    p["N"] = p.NRemoval.fillna("").str.strip().str.lower().map({"yes": 1, "no": 0})
    p["P"] = p.PRemoval.fillna("").str.strip().str.lower().map({"yes": 1, "no": 0})
    p["conn"] = p.CollecSyst.fillna("").str.strip().str.lower().str.startswith("connected")
    dup = p.duplicated(["uwwCode", "Year"], keep=False)
    RES["plants"] = dict(
        years_present=sorted(int(y) for y in p.Year.dropna().unique()),
        countries=sorted(p.Country_ID.dropna().unique()), n_countries=int(p.Country_ID.nunique()),
        rows_per_year={str(k): int(v) for k, v in p.groupby("Year").size().items()},
        distinct_codes=int(p.uwwCode.nunique()), duplicate_code_year_rows=int(dup.sum()),
        treatment_values_raw=p.Treatment.value_counts(dropna=False).to_dict(),
        treatment_values_after_case_normalisation=p.tr.value_counts().to_dict(),
        collecsyst_values=p.CollecSyst.value_counts(dropna=False).to_dict(), status_values=p.Status.value_counts(dropna=False).to_dict(),
        capacity_non_missing=int(p.Capacit_pe.notna().sum()), load_entering_non_missing=int(p.LoadEnt_pe.notna().sum()),
        aggcode_non_empty=int((p.aggCode.fillna("") != "").sum()), beginlife_non_missing=int(p.BeginLife.notna().sum()),
        per_country_year_plants={c: {str(y): int(n) for y, n in g.groupby("Year").size().items()} for c, g in p.groupby("Country_ID")},
        performance_fields_values={c: p[c].value_counts(dropna=False).to_dict() for c in ("BOD5_TP", "COD_TP", "TSS_TP", "NTot_TP", "PTot_TP", "Other_TP")},
        source_values=p.Source.value_counts(dropna=False).to_dict())
    # persistence of identifiers
    nr = p.groupby("uwwCode").Year.nunique()
    yrs = sorted(int(y) for y in p.Year.dropna().unique())
    pers = {}
    for a, b in zip(yrs, yrs[1:]):
        A = set(p.uwwCode[p.Year == a]); B = set(p.uwwCode[p.Year == b])
        pers[f"{a}->{b}"] = dict(codes_a=len(A), codes_b=len(B), in_both=len(A & B), share_of_a_found_in_b=round(len(A & B) / len(A), 3))
    RES["plants"]["id_persistence"] = dict(rounds_per_code={str(k): int(v) for k, v in sorted(nr.value_counts().items())}, adjacent_round_overlap=pers,
                                           note="uwwCode is the identifier in both layers; every Data code has a Locations row (one location per code, two duplicated codes)")
    byc = {}
    for c, g in p.groupby("Country_ID"):
        n = g.groupby("uwwCode").Year.nunique()
        byc[c] = dict(codes=int(len(n)), in_all_rounds_present_for_country=int((n == g.Year.nunique()).sum()), in_one_round_only=int((n == 1).sum()))
    RES["plants"]["id_persistence_by_country"] = byc
    # transitions between consecutive rounds present for the same plant
    q = p[~dup].copy()
    out_rows = []
    for code, g in q.sort_values("Year").groupby("uwwCode"):
        g = g.reset_index(drop=True)
        for i in range(len(g) - 1):
            a, b = g.loc[i], g.loc[i + 1]
            out_rows.append(dict(code=code, country=a.Country_ID, y0=int(a.Year), y1=int(b.Year), l0=a.lvl, l1=b.lvl, n0=a.N, n1=b.N, p0=a.P, p1=b.P,
                                 conn=bool(a.conn and b.conn), act=(a.Status == "Active" and b.Status == "Active")))
    T = pd.DataFrame(out_rows)
    T["gap"] = T.y1 - T.y0
    known = T.l0.notna() & T.l1.notna()
    T["up"] = known & (T.l1 > T.l0)
    T["down"] = known & (T.l1 < T.l0)
    T["N_up"] = (T.n0 == 0) & (T.n1 == 1)
    T["P_up"] = (T.p0 == 0) & (T.p1 == 1)
    T["NP_up"] = T.N_up | T.P_up
    strict = T.conn & T.act
    def agg(d):
        return dict(pairs_with_known_level=int((d.l0.notna() & d.l1.notna()).sum()), level_increase=int(d.up.sum()), level_decrease=int(d.down.sum()),
                    secondary_or_less_to_more_stringent=int((d.up & (d.l1 == 3)).sum()), N_removal_no_to_yes=int(d.N_up.sum()), P_removal_no_to_yes=int(d.P_up.sum()),
                    N_or_P_no_to_yes=int(d.NP_up.sum()))
    adj = T[T.gap == 2]
    RES["transitions"] = dict(
        definition="a plant (uwwCode) with a record in two consecutive reporting rounds present for it; level = No treatment 0 < Primary 1 < Secondary 2 < More stringent 3 (field Treatment, case normalised); "
                   "'No information available' and blank are unknown and excluded; the two (uwwCode, year) duplicates are dropped; increase = level in the later round higher",
        all_pairs=agg(T), calendar_adjacent_rounds_gap2=agg(adj), skipped_round_pairs_gap_gt2=agg(T[T.gap > 2]),
        pairs_connected_and_active_both_rounds_gap2=agg(adj[strict.loc[adj.index]]),
        by_year_pair_gap2={f"{a}->{a + 2}": agg(adj[adj.y0 == a]) for a in sorted(adj.y0.unique())},
        skipped_round_pairs_by_year_pair={f"{a}->{b}": agg(g) for (a, b), g in T[T.gap > 2].groupby(["y0", "y1"])},
        by_country_gap2={c: agg(g) for c, g in adj.groupby("country")},
        by_country_and_year_pair_level_increase_gap2={c: {f"{a}->{a + 2}": int(x) for a, x in g.groupby("y0").up.sum().items() if x} for c, g in adj.groupby("country")})
    T.to_pickle("/tmp/r59b_T.pkl")
    # ---- discharge points
    d = ddat.copy()
    RES["discharge_points"] = dict(
        years_present=sorted(int(y) for y in d.Year.dropna().unique()), countries=sorted(d.Country_ID.dropna().unique()),
        rows_per_year={str(k): int(v) for k, v in d.groupby("Year").size().items()},
        distinct_dcpCode_data=int(d.dcpCode.nunique()), distinct_dcpCode_locations=int(dloc.dcpCode.nunique()), duplicate_dcp_year_rows=int(d.duplicated(["dcpCode", "Year"]).sum()),
        per_country_year_dcp={c: {str(y): int(n) for y, n in g.groupby("Year").size().items()} for c, g in d.groupby("Country_ID")},
        rounds_per_dcp={str(k): int(v) for k, v in sorted(d.groupby("dcpCode").Year.nunique().value_counts().items())},
        uwwCode_non_empty=int((d.uwwCode.fillna("") != "").sum()), uwwCode_found_in_plants_layer=int(d.uwwCode.isin(set(p.uwwCode)).sum()),
        distinct_uwwCode_in_dcp=int(d.uwwCode.nunique()), plants_codes_with_a_dcp=int(len(set(p.uwwCode) & set(d.uwwCode))),
        dcpWBType_values=d.dcpWBType.value_counts(dropna=False).to_dict(), dcpTypeRCA_values=d.dcpTypeRCA.value_counts(dropna=False).to_dict(),
        dcpWBID_non_empty=int((d.dcpWBID.fillna("") != "").sum()), dcpWBID_non_empty_by_country={k: int(v) for k, v in d[d.dcpWBID.fillna("") != ""].groupby("Country_ID").size().items()},
        dcpWFDRBD_non_empty=int((d.dcpWFDRBD.fillna("") != "").sum()), rcaCode_non_empty=int((d.rcaCode.fillna("") != "").sum()),
        dcpState_values=d.dcpState.value_counts(dropna=False).to_dict(),
        coordinates=dict(lat_range=[float(dloc.Latitude.min()), float(dloc.Latitude.max())], lon_range=[float(dloc.Longitude.min()), float(dloc.Longitude.max())],
                         missing=int(dloc.Latitude.isna().sum()), dcpNuts_non_empty=int((dloc.dcpNuts.fillna("") != "").sum())))
    RES["plants"]["coordinates"] = dict(lat_range=[float(ploc.Latitude.min()), float(ploc.Latitude.max())], lon_range=[float(ploc.Longitude.min()), float(ploc.Longitude.max())],
                                        missing=int(ploc.Latitude.isna().sum()))
    # ---- matching, France
    fr = {}
    fr_xy = {}
    for f in sorted(glob.glob(f"{W}/fr_portal_exports/raw/*.csv")):
        with open(f, encoding="utf8", newline="") as fh:
            r = csv.reader(fh, delimiter="|", quotechar='"')
            h = next(r)
            for row in r:
                code = row[28].strip()
                if not code:
                    continue
                fr.setdefault(code, 0)
                fr[code] += 1
                try:
                    la, lo = float(row[43].replace(",", ".")), float(row[44].replace(",", "."))
                    if 41 < la < 52 and -6 < lo < 10:
                        fr_xy[code] = (la, lo)
                except ValueError:
                    pass
    loc = ploc.drop_duplicates("uwwCode").set_index("uwwCode")
    def match(country, ext_codes, ext_xy, norm_code):
        pl = sorted(p.uwwCode[p.Country_ID == country].unique())
        by_code = {u for u in pl if norm_code(u) in ext_codes}
        ext_keys = sorted(ext_xy)
        tree = cKDTree(xyz([ext_xy[k][0] for k in ext_keys], [ext_xy[k][1] for k in ext_keys]))
        by_xy, both_agree, xy_only = set(), 0, set()
        near_code = {}
        for u in pl:
            if u in loc.index:
                la, lo = loc.loc[u, "Latitude"], loc.loc[u, "Longitude"]
                if np.isnan(la):
                    continue
                dd, j = tree.query(xyz([la], [lo])[0], distance_upper_bound=chord(200))
                if np.isfinite(dd):
                    by_xy.add(u)
                    near_code[u] = ext_keys[j]
        agree = sum(1 for u in by_code & by_xy if near_code[u] == norm_code(u))
        return dict(emodnet_plants=len(pl), matched_by_code=len(by_code), matched_by_coordinates_200m=len(by_xy), matched_by_either=len(by_code | by_xy),
                    matched_by_both=len(by_code & by_xy), of_matched_by_both_nearest_coordinate_match_has_same_code=agree,
                    by_coordinates_only=len(by_xy - by_code), not_matched=len(pl) - len(by_code | by_xy))
    frm = match("FR", set(fr), fr_xy, lambda u: u[2:] if u.startswith("FR") else u)
    frm["code_style_example"] = sorted(p.uwwCode[p.Country_ID == "FR"].unique())[:3]
    frm["portal_codes_distinct_all_years"] = len(fr)
    frm["portal_codes_with_wgs84_plant_coordinates"] = len(fr_xy)
    frm["emodnet_FR_plants_by_year_round_matched_by_code"] = {str(y): [int((g.uwwCode.map(lambda u: u[2:] in fr)).sum()), int(len(g))] for y, g in p[p.Country_ID == "FR"].groupby("Year")}
    # ---- Poland
    pk = pd.read_csv(f"{W}/pl_gios_programme/derived/pl_plant_investment_cost_rows_r59.csv")
    pk_codes = set(pk.plant_id.str.strip().str.upper())
    pk_xy = {}
    for r in pk.itertuples():
        for la, lo in ((r.plant_lat, r.plant_lon), (r.dp_lat, r.dp_lon)):
            if pd.notna(la) and pd.notna(lo) and 48.9 <= la <= 55 and 14 <= lo <= 24.3:
                pk_xy.setdefault(r.plant_id, []).append((la, lo))
    keys, pts = [], []
    for k, v in pk_xy.items():
        for x in v:
            keys.append(k); pts.append(x)
    ptree = cKDTree(xyz([a for a, b in pts], [b for a, b in pts]))
    pl = sorted(p.uwwCode[p.Country_ID == "PL"].unique())
    by_code = {u for u in pl if u.strip().upper() in pk_codes}
    by_xy = set(); near = {}
    for u in pl:
        la, lo = loc.loc[u, "Latitude"], loc.loc[u, "Longitude"]
        dd, j = ptree.query(xyz([la], [lo])[0], distance_upper_bound=chord(200))
        if np.isfinite(dd):
            by_xy.add(u); near[u] = keys[j]
    agree = sum(1 for u in by_code & by_xy if near[u] == u.strip().upper())
    sty = collections.Counter(("PL+letters+digits" if re.match(r"^PL[A-Z]{2}\d{4}$", u.strip()) else "numeric" if u.strip().isdigit() else "other") for u in pl)
    plm = dict(emodnet_plants=len(pl), code_styles=dict(sty), kposk_plant_codes_2018_2024=len(pk_codes), matched_by_code=len(by_code), matched_by_coordinates_200m=len(by_xy),
               matched_by_either=len(by_code | by_xy), matched_by_both=len(by_code & by_xy), of_matched_by_both_nearest_coordinate_match_has_same_code=agree,
               by_coordinates_only=len(by_xy - by_code), not_matched=len(pl) - len(by_code | by_xy), code_style_example=pl[:3],
               emodnet_PL_rounds_by_code_style={str(y): dict(collections.Counter(("PL+letters+digits" if re.match(r"^PL[A-Z]{2}\d{4}$", str(u).strip()) else "numeric" if str(u).strip().isdigit() else "other") for u in g.uwwCode)) for y, g in p[p.Country_ID == "PL"].groupby("Year")})
    # Polish water-body codes in EMODnet discharge points vs the programme tables
    st = pd.read_csv(f"{W}/pl_gios_programme/stations.csv")
    jc = set(st.jcwp_code.dropna().str.upper())
    dpl = d[(d.Country_ID == "PL") & (d.dcpWBID.fillna("") != "")]
    norm_wb = dpl.dcpWBID.str.strip().str.upper().map(lambda s: s if s.startswith("PL") else "PL" + s)
    plm["dcp_water_body_codes_PL"] = dict(rows_with_dcpWBID=int(len(dpl)), distinct=int(norm_wb.nunique()), distinct_found_among_programme_jcwp_codes=int(len(set(norm_wb) & jc)),
                                          note="dcpWBID of Polish discharge points compared to Kod jcwp of the programme stations after adding the 'PL' prefix where missing")
    RES["matching"] = dict(France=frm, Poland=plm,
                           note="EMODnet is filtered to plants in coastal NUTS-3 regions, so only a part of each country's plants is present; match by national code (France: 'FR' + 12-digit portal code; Poland: KPOSK plant id) or by nearest coordinate within 200 m (WGS84 plant coordinates in the portal exports; KPOSK plant or discharge-point coordinates)")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(RES, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    print("written", OUT)


if __name__ == "__main__":
    main()
