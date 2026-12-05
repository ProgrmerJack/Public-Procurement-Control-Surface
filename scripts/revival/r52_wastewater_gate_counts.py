"""R52 wastewater gate: COUNTS ONLY (feasibility gate, phase 1). No effect is estimated; no concentration is read.

Run:  python3 -I scripts/revival/r52_wastewater_gate_counts.py [--selftest]
Output: results/revival/r52_wastewater_gate_counts.json

Parts
  E(i) TED works awards for sewage-treatment CPV codes (raw TED CSV extracts, /home/user/zdata/tedcsv/can_YYYY.parquet).
  A    UWWTD plant register: rounds, plants per round x country, identifier persistence, treatment-level increases.
  B    River stations with >= 6 annual values (presence of a non-missing annual value only), by country x decade.
  C    Pairing potential: for each upgrade event, stations (ammonium, >=3 yrs before and >=3 yrs after) within 5/10/20 km.

A, B, C read ONLY: the plant tables (UWWTPS, discharge points), the station table, and for the annual table only
(station, determinand, year, is-non-missing flag, LOQ-flag column text). The annual value column is used as `notna()`;
no value is printed, summed, averaged or stored.

STATUS (2026-12-05): the EEA hosts (sdi.eea.europa.eu, discodata.eea.europa.eu, ...) answered with a "temporary disruption" page,
so /home/user/zdata/wastewater/uwwtd and /wq hold no data tables. A, B, C then report status="inputs_missing". The column-name
candidates below are NOT VERIFIED against real files (they are from memory of the Waterbase documentation); the loader fails
loudly (status="schema_mismatch") rather than guess. --selftest checks the logic on a tiny synthetic fixture (never written to results).
"""
import json, os, re, sys, glob, tempfile, math
import numpy as np
import pandas as pd

ROOT = "/home/user/zdata/wastewater"
TED = "/home/user/zdata/tedcsv"
OUT = "/home/user/Public-Procurement-Control-Surface/results/revival/r52_wastewater_gate_counts.json"
CPVS = ["45252100", "45252127", "45252200", "45232420", "45232421"]
LARGE = ["FR", "DE", "IT", "ES", "PL", "RO", "CZ", "GR", "PT", "HU", "BG", "SK", "HR", "LT"]
RADII = [5, 10, 20]


# ----------------------------------------------------------------------------------------------------------------- E(i)
def part_E():
    res = {"definition": {
        "cpv_codes": CPVS,
        "match": "main CPV in set (cpv_main) OR any of the codes in ADDITIONAL_CPVS (split on '---') (cpv_any)",
        "works_only": "TYPE_OF_CONTRACT == 'W'", "cancelled_excluded": True,
        "unit_award_rows": "distinct (ID_NOTICE_CAN, ID_LOT_AWARDED, ID_AWARD) rows (one row per awarded lot/contract-winner record)",
        "unit_notices": "distinct ID_NOTICE_CAN",
        "years_on_disk": "2012-2023 only (can_2012..can_2023); 2009-2011 NOT ON DISK",
        "share_offers": "share of award rows with non-missing NUMBER_OFFERS (>0 not required; zero reported separately)",
        "share_value": "share of award rows with non-missing AWARD_VALUE_EURO (value_euro = notice total not used)"}}
    rows = []
    ex = {}
    for y in range(2012, 2024):
        f = f"{TED}/can_{y}.parquet"
        if not os.path.exists(f):
            continue
        d = pd.read_parquet(f, columns=["ID_NOTICE_CAN", "YEAR", "ISO_COUNTRY_CODE", "TYPE_OF_CONTRACT", "CPV", "ADDITIONAL_CPVS",
                                        "CANCELLED", "ID_LOT_AWARDED", "ID_AWARD", "NUMBER_OFFERS", "AWARD_VALUE_EURO", "TITLE"])
        d = d[(d.TYPE_OF_CONTRACT == "W") & (d.CANCELLED.astype(str) != "1")]
        main = d.CPV.astype(str).isin(CPVS)
        add = d.ADDITIONAL_CPVS.fillna("").astype(str).apply(lambda s: any(c in CPVS for c in s.split("---")))
        d = d.assign(cpv_main=main, cpv_any=main | add)
        d = d[d.cpv_any].drop_duplicates(["ID_NOTICE_CAN", "ID_LOT_AWARDED", "ID_AWARD"])
        d["year"] = y
        d["has_offers"] = pd.to_numeric(d.NUMBER_OFFERS, errors="coerce").notna()
        d["has_value"] = pd.to_numeric(d.AWARD_VALUE_EURO, errors="coerce").notna()
        d["one_offer"] = pd.to_numeric(d.NUMBER_OFFERS, errors="coerce") == 1
        rows.append(d[["ID_NOTICE_CAN", "ISO_COUNTRY_CODE", "year", "cpv_main", "cpv_any", "has_offers", "has_value", "one_offer", "TITLE", "CPV"]])
    a = pd.concat(rows, ignore_index=True)
    out = {}
    for lab, sub in [("cpv_any", a), ("cpv_main", a[a.cpv_main])]:
        g = sub.groupby(["ISO_COUNTRY_CODE", "year"])
        t = pd.DataFrame({"award_rows": g.size(), "notices": g.ID_NOTICE_CAN.nunique(),
                          "n_with_offers": g.has_offers.sum(), "n_with_value": g.has_value.sum()}).reset_index()
        out[lab] = {
            "total_award_rows": int(len(sub)), "total_notices": int(sub.ID_NOTICE_CAN.nunique()),
            "by_year": {int(k): {"award_rows": int(v.award_rows.sum()), "notices": int(v.notices.sum()),
                                 "share_with_offers": round(float(v.n_with_offers.sum() / v.award_rows.sum()), 3),
                                 "share_with_value": round(float(v.n_with_value.sum() / v.award_rows.sum()), 3)}
                        for k, v in t.groupby("year")},
            "by_country": {k: {"award_rows": int(v.award_rows.sum()), "notices": int(v.notices.sum()),
                               "share_with_offers": round(float(v.n_with_offers.sum() / v.award_rows.sum()), 3),
                               "share_with_value": round(float(v.n_with_value.sum() / v.award_rows.sum()), 3)}
                           for k, v in t.groupby("ISO_COUNTRY_CODE")},
            "by_country_year_award_rows": {k: {int(y): int(n) for y, n in zip(v.year, v.award_rows)} for k, v in t.groupby("ISO_COUNTRY_CODE")},
        }
    res["counts"] = out
    top = a.groupby("ISO_COUNTRY_CODE").size().sort_values(ascending=False)
    res["countries_ranked_award_rows_cpv_any"] = {k: int(v) for k, v in top.items()}
    # five example titles per large country (distinct, longest-first not used; first five by notice id)
    big = [c for c in top.index[:8]]
    exs = {}
    for c in big:
        s = a[(a.ISO_COUNTRY_CODE == c) & a.TITLE.notna() & a.cpv_main].drop_duplicates("ID_NOTICE_CAN").sort_values("ID_NOTICE_CAN")
        if s.TITLE.nunique() < 5:   # too few main-CPV titles: fall back to main-or-additional CPV
            s = a[(a.ISO_COUNTRY_CODE == c) & a.TITLE.notna()].drop_duplicates("ID_NOTICE_CAN").sort_values("ID_NOTICE_CAN")
        s = s.drop_duplicates("TITLE")
        pick = s.iloc[np.linspace(0, len(s) - 1, 5).astype(int)] if len(s) >= 5 else s
        exs[c] = [{"notice": str(r.ID_NOTICE_CAN), "year": int(r.year), "cpv": str(r.CPV), "title": str(r.TITLE)[:160]} for r in pick.itertuples()]
    res["example_titles_evenly_spaced_by_notice_id_main_cpv_first"] = exs
    return res


# ----------------------------------------------------------------------------------------------------------------- helpers
def pick(df, cands, what, required=True):
    low = {c.lower(): c for c in df.columns}
    for c in cands:
        if c.lower() in low:
            return low[c.lower()]
    if required:
        raise KeyError(f"{what}: none of {cands} in columns {list(df.columns)[:40]}")
    return None


def read_table(path):
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(path, sep=None, engine="python", encoding=enc, dtype=str)
        except UnicodeDecodeError:
            continue
        except pd.errors.ParserError:
            continue
    raise IOError(path)


def haversine_tree(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    xyz = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    from scipy.spatial import cKDTree
    return cKDTree(xyz)


def km_to_chord(km):
    return 2 * math.sin(km / 6371.0 / 2)


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


LEVELS = ["none", "primary", "secondary", "secondary+N", "secondary+P", "secondary+N+P"]
RANK = {"none": 0, "primary": 1, "secondary": 2, "secondary+N": 3, "secondary+P": 3, "secondary+N+P": 4}


def truthy(s):
    return s.astype(str).str.strip().str.lower().isin(["1", "true", "t", "yes", "y", "-1"])


def level_of(df, cols):
    prim, sec, n, p = (truthy(df[cols[k]]) if cols[k] else pd.Series(False, index=df.index) for k in ("prim", "sec", "n", "p"))
    lv = np.where(~(prim | sec | n | p), "none",
         np.where(~(sec | n | p), "primary",
         np.where(n & p, "secondary+N+P", np.where(n, "secondary+N", np.where(p, "secondary+P", "secondary")))))
    return pd.Series(lv, index=df.index)


# ----------------------------------------------------------------------------------------------------------------- loading
def find_plant_tables(base):
    """Return {round_label: path} for UWWTPS-like tables found anywhere under base (round label = first 4-digit year in the path)."""
    out = {}
    for p in glob.glob(base + "/**/*", recursive=True):
        n = os.path.basename(p).lower()
        if os.path.isfile(p) and n.endswith((".csv", ".txt", ".tsv")) and re.search(r"uwwtps|treatmentplant|treatment_plant", n) and "disch" not in n:
            m = re.search(r"(20[0-2]\d)", p[len(base):])
            out[m.group(1) if m else n] = p
    return out


def load_plants(path):
    d = read_table(path)
    c = dict(
        code=pick(d, ["uwwCode", "uwwtpCode", "plant_code", "uww_code"], "plant id"),
        cc=pick(d, ["rptMStateKey", "countryCode", "country_code", "MemberState"], "country", required=False),
        lat=pick(d, ["uwwLatitude", "latitude", "lat"], "plant lat", required=False),
        lon=pick(d, ["uwwLongitude", "longitude", "lon", "long"], "plant lon", required=False),
        prim=pick(d, ["uwwPrimaryTreatment", "primaryTreatment"], "primary", required=False),
        sec=pick(d, ["uwwSecondaryTreatment", "secondaryTreatment"], "secondary", required=False),
        n=pick(d, ["uwwNRemoval", "nRemoval"], "N removal", required=False),
        p=pick(d, ["uwwPRemoval", "pRemoval"], "P removal", required=False))
    if not (c["sec"] or c["prim"]):
        raise KeyError("no treatment columns")
    o = pd.DataFrame({"code": d[c["code"]].astype(str).str.strip(),
                      "cc": (d[c["cc"]].astype(str).str.upper().str[:2] if c["cc"] else d[c["code"]].astype(str).str[:2].str.upper()),
                      "lat": pd.to_numeric(d[c["lat"]], errors="coerce") if c["lat"] else np.nan,
                      "lon": pd.to_numeric(d[c["lon"]], errors="coerce") if c["lon"] else np.nan,
                      "level": level_of(d, c)})
    return o.drop_duplicates("code")


def load_dcp(base):
    """Discharge points: dict uwwCode -> list of (lat, lon) from per-round tables; latest round wins. Returns DataFrame code, lat, lon."""
    frames = []
    for p in glob.glob(base + "/**/*", recursive=True):
        n = os.path.basename(p).lower()
        if os.path.isfile(p) and n.endswith((".csv", ".txt", ".tsv")) and re.search(r"dischargepoint|discharge_point|dcp", n):
            d = read_table(p)
            try:
                code = pick(d, ["uwwCode", "uwwtpCode"], "dcp->plant")
                lat = pick(d, ["dcpLatitude", "latitude", "lat"], "dcp lat")
                lon = pick(d, ["dcpLongitude", "longitude", "lon", "long"], "dcp lon")
            except KeyError:
                continue
            frames.append(pd.DataFrame({"code": d[code].astype(str).str.strip(), "lat": pd.to_numeric(d[lat], errors="coerce"),
                                        "lon": pd.to_numeric(d[lon], errors="coerce")}))
    if not frames:
        return pd.DataFrame(columns=["code", "lat", "lon"])
    return pd.concat(frames).dropna().drop_duplicates()


def part_A(base):
    tabs = find_plant_tables(base)
    if not tabs:
        return {"status": "inputs_missing", "looked_in": base, "note": "no UWWTPS-like CSV found"}, None
    try:
        rounds = {k: load_plants(v) for k, v in sorted(tabs.items())}
    except KeyError as e:
        return {"status": "schema_mismatch", "error": str(e)}, None
    keys = sorted(rounds)
    res = {"status": "ok", "rounds": keys, "files": {k: tabs[k] for k in keys},
           "plants_per_round_by_country": {k: rounds[k].groupby("cc").size().to_dict() for k in keys},
           "plants_per_round": {k: int(len(rounds[k])) for k in keys}}
    # persistence
    pers = {}
    for a, b in zip(keys[:-1], keys[1:]):
        A, B = rounds[a], rounds[b]
        both = A.merge(B, on="code", suffixes=("_a", "_b"))
        pers[f"{a}->{b}"] = {"in_a": int(len(A)), "in_b": int(len(B)), "in_both": int(len(both)),
                             "share_of_a_found_in_b": round(len(both) / max(1, len(A)), 3),
                             "by_country_share_of_a_found_in_b": {c: round(float(v), 3) for c, v in
                                                                 (A.assign(f=A.code.isin(B.code)).groupby("cc").f.mean()).items()}}
    res["identifier_persistence"] = pers
    # events
    ev = []
    for a, b in zip(keys[:-1], keys[1:]):
        m = rounds[a].merge(rounds[b], on="code", suffixes=("_a", "_b"))
        m = m[m.level_a.map(RANK) < m.level_b.map(RANK)]
        for r in m.itertuples():
            ev.append({"code": r.code, "cc": r.cc_b or r.cc_a, "round_a": a, "round_b": b, "from": r.level_a, "to": r.level_b,
                       "lat": r.lat_b if pd.notna(r.lat_b) else r.lat_a, "lon": r.lon_b if pd.notna(r.lon_b) else r.lon_a})
    ev = pd.DataFrame(ev)
    res["n_events"] = int(len(ev))
    if len(ev):
        ev["period"] = ev.round_a + "->" + ev.round_b
        ev["type"] = ev["from"] + "->" + ev["to"]
        res["events_by_type"] = {k: int(v) for k, v in ev.groupby("type").size().items()}
        res["events_by_period"] = {k: int(v) for k, v in ev.groupby("period").size().items()}
        res["events_by_country"] = {k: int(v) for k, v in ev.groupby("cc").size().items()}
        res["events_by_country_period_type"] = {f"{c}|{p}|{t}": int(n) for (c, p, t), n in ev.groupby(["cc", "period", "type"]).size().items()}
    return res, ev


def part_B(base):
    ann = [p for p in glob.glob(base + "/**/*", recursive=True) if os.path.isfile(p) and re.search(r"aggregateddata(?!bywaterbody)", os.path.basename(p).lower())
           and p.lower().endswith((".csv", ".txt", ".tsv"))]
    site = [p for p in glob.glob(base + "/**/*", recursive=True) if os.path.isfile(p) and re.search(r"spatialobject|monitoringsite", os.path.basename(p).lower())
            and p.lower().endswith((".csv", ".txt", ".tsv"))]
    if not ann or not site:
        return {"status": "inputs_missing", "looked_in": base, "annual_found": len(ann), "site_found": len(site)}, None, None
    try:
        a = read_table(ann[0])
        s = read_table(site[0])
        ca = dict(site=pick(a, ["monitoringSiteIdentifier"], "site"), det=pick(a, ["observedPropertyDeterminandCode", "determinand"], "determinand"),
                  yr=pick(a, ["phenomenonTimeReferenceYear", "year"], "year"), val=pick(a, ["resultMeanValue", "mean"], "mean"),
                  loq=pick(a, ["resultQualityObservedValueBelowLOQ", "belowLOQ"], "LOQ flag", required=False),
                  mat=pick(a, ["parameterWaterBodyCategory", "waterBodyCategory"], "category", required=False))
        cs = dict(site=pick(s, ["monitoringSiteIdentifier"], "site"), cc=pick(s, ["countryCode", "country"], "country", required=False),
                  lat=pick(s, ["lat", "latitude"], "lat"), lon=pick(s, ["lon", "longitude", "long"], "lon"),
                  cat=pick(s, ["waterBodyCategory", "monitoringSiteType", "specialisedMonitoringSiteType"], "type", required=False))
    except KeyError as e:
        return {"status": "schema_mismatch", "error": str(e)}, None, None
    # presence-only table: value column reduced to a boolean immediately
    P = pd.DataFrame({"site": a[ca["site"]], "det": a[ca["det"]].astype(str), "year": pd.to_numeric(a[ca["yr"]], errors="coerce"),
                      "present": pd.to_numeric(a[ca["val"]], errors="coerce").notna(),
                      "loq_flag": a[ca["loq"]].astype(str) if ca["loq"] else "NA",
                      "cat": a[ca["mat"]].astype(str) if ca["mat"] else "NA"})
    S = pd.DataFrame({"site": s[cs["site"]], "cc": s[cs["cc"]].astype(str).str.upper().str[:2] if cs["cc"] else s[cs["site"]].astype(str).str[:2].str.upper(),
                      "lat": pd.to_numeric(s[cs["lat"]], errors="coerce"), "lon": pd.to_numeric(s[cs["lon"]], errors="coerce")}).drop_duplicates("site")
    DET = {"ammonium": r"ammon|nh4|3164", "bod5": r"bod|3133|biochemical", "orthophosphate": r"orthophos|po4|3152"}
    res = {"status": "ok", "annual_file": ann[0], "site_file": site[0], "loq_flag_values_seen": sorted(P.loq_flag.unique())[:20],
           "note_rivers": "river restriction uses the category column when present (value containing 'R' / 'river'); NOT VERIFIED"}
    PP = P[P.present & P.year.notna()]
    if ca["mat"]:
        PP = PP[PP.cat.str.lower().str.contains("riv|^r$|^rw", regex=True)]
    for k, rx in DET.items():
        q = PP[PP.det.str.lower().str.contains(rx, regex=True)]
        n = q.groupby("site").year.nunique()
        keep = n[n >= 6].index
        st = S[S.site.isin(keep)]
        dec = q[q.site.isin(keep)].assign(dec=lambda d: (d.year // 10 * 10).astype(int)).groupby(["site", "dec"]).year.nunique()
        res[k] = {"stations_with_ge6_annual_values_total": int(len(keep)),
                  "by_country": st.groupby("cc").size().astype(int).to_dict(),
                  "by_country_decade_stations_with_ge6_values_within_decade": {f"{c}|{dd}": int(v) for (c, dd), v in
                       dec[dec >= 6].reset_index().merge(S, on="site").groupby(["cc", "dec"]).size().items()},
                  "stations_with_ge6_values_within_decade_by_decade": {int(dd): int(v) for dd, v in dec[dec >= 6].reset_index().groupby("dec").size().items()}}
    return res, PP.assign(_d=PP.det.str.lower()), S


def part_C(ev, PP, S, dcp):
    if ev is None or PP is None:
        return {"status": "inputs_missing"}
    am = PP[PP.det.str.lower().str.contains(r"ammon|nh4|3164", regex=True)]
    years = am.groupby("site").year.apply(lambda s: np.array(sorted(set(s.astype(int)))))
    S2 = S[S.site.isin(years.index)].dropna(subset=["lat", "lon"]).reset_index(drop=True)
    tree = __import__("scipy.spatial", fromlist=["cKDTree"]).cKDTree(xyz(S2.lat.values, S2.lon.values))
    dmap = dcp.groupby("code")[["lat", "lon"]].apply(lambda g: g.values).to_dict() if len(dcp) else {}
    ref = lambda lab: int(re.search(r"(20\d\d)", lab).group(1))
    out = {r: 0 for r in RADII}
    by_cc = {r: {} for r in RADII}
    n_ev_with_loc = 0
    for e in ev.itertuples():
        pts = dmap.get(e.code)
        if pts is None or len(pts) == 0:
            pts = np.array([[e.lat, e.lon]]) if pd.notna(e.lat) else None
        if pts is None:
            continue
        n_ev_with_loc += 1
        y0, y1 = ref(e.round_a), ref(e.round_b)
        hit = {r: False for r in RADII}
        for lat, lon in pts:
            for r in RADII:
                if hit[r]:
                    continue
                for j in tree.query_ball_point(xyz(np.array([lat]), np.array([lon]))[0], km_to_chord(r)):
                    yy = years[S2.site[j]]
                    if (yy <= y0).sum() >= 3 and (yy >= y1).sum() >= 3:
                        hit[r] = True
                        break
        for r in RADII:
            if hit[r]:
                out[r] += 1
                by_cc[r][e.cc] = by_cc[r].get(e.cc, 0) + 1
    return {"status": "ok", "events_with_location": n_ev_with_loc,
            "events_with_ge1_station": {f"{r}km": out[r] for r in RADII},
            "by_country": {f"{r}km": by_cc[r] for r in RADII},
            "definition": "ammonium annual series: >=3 distinct years <= earlier reporting year AND >=3 distinct years >= later reporting year; straight-line distance to discharge point (plant coordinates if no discharge point); no flow direction"}


# ----------------------------------------------------------------------------------------------------------------- selftest
def selftest():
    d = tempfile.mkdtemp(prefix="r52_selftest_")
    os.makedirs(d + "/uwwtd/2014"); os.makedirs(d + "/uwwtd/2018"); os.makedirs(d + "/wq")
    def plants(rows):
        return pd.DataFrame(rows, columns=["uwwCode", "rptMStateKey", "uwwLatitude", "uwwLongitude", "uwwPrimaryTreatment", "uwwSecondaryTreatment", "uwwNRemoval", "uwwPRemoval"])
    plants([["DE1", "DE", 50.0, 8.0, 1, 0, 0, 0], ["DE2", "DE", 51.0, 9.0, 1, 1, 0, 0], ["FR1", "FR", 45.0, 2.0, 1, 1, 0, 0]]).to_csv(d + "/uwwtd/2014/T_UWWTPS.csv", index=False)
    plants([["DE1", "DE", 50.0, 8.0, 1, 1, 0, 0], ["DE2", "DE", 51.0, 9.0, 1, 1, 1, 1], ["FR1", "FR", 45.0, 2.0, 1, 1, 0, 0], ["FR9", "FR", 46, 3, 1, 1, 0, 0]]).to_csv(d + "/uwwtd/2018/T_UWWTPS.csv", index=False)
    pd.DataFrame([["DE1", 50.02, 8.02], ["DE2", 51.0, 9.3]], columns=["uwwCode", "dcpLatitude", "dcpLongitude"]).to_csv(d + "/uwwtd/2018/T_DischargePoints.csv", index=False)
    pd.DataFrame([["S1", "DE", 50.0, 8.05], ["S2", "DE", 51.0, 9.0]], columns=["monitoringSiteIdentifier", "countryCode", "lat", "lon"]).to_csv(d + "/wq/Waterbase_S_SpatialObject_DerivedData.csv", index=False)
    rows = [["S1", "EEA_3164-01-0", y, 1.0, "0", "RW"] for y in range(2008, 2024)] + [["S2", "EEA_3164-01-0", y, 1.0, "0", "RW"] for y in (2010, 2011, 2012, 2019)]
    pd.DataFrame(rows, columns=["monitoringSiteIdentifier", "observedPropertyDeterminandCode", "phenomenonTimeReferenceYear", "resultMeanValue", "resultQualityObservedValueBelowLOQ", "waterBodyCategory"]).to_csv(d + "/wq/Waterbase_T_AggregatedData.csv", index=False)
    A, ev = part_A(d + "/uwwtd")
    B, PP, S = part_B(d + "/wq")
    C = part_C(ev, PP, S, load_dcp(d + "/uwwtd"))
    assert A["n_events"] == 2, A
    assert A["events_by_type"] == {"primary->secondary": 1, "secondary->secondary+N+P": 1}, A
    assert B["ammonium"]["stations_with_ge6_annual_values_total"] == 1, B
    assert C["events_with_ge1_station"] == {"5km": 1, "10km": 1, "20km": 1}, C   # DE1 at ~3.5 km from S1; DE2 dcp 21 km from S2 => none, S2 has only 3+1 years anyway
    print("selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    result = {"script": "scripts/revival/r52_wastewater_gate_counts.py", "run_date": "2026-12-05"}
    result["E_i_ted_sewage_treatment_works_awards"] = part_E()
    A, ev = part_A(ROOT + "/uwwtd")
    result["A_plant_register"] = A
    B, PP, S = part_B(ROOT + "/wq")
    result["B_river_stations"] = B
    if ev is not None and PP is not None:
        result["C_pairing_potential"] = part_C(ev, PP, S, load_dcp(ROOT + "/uwwtd"))
    else:
        result["C_pairing_potential"] = {"status": "inputs_missing", "needs": "A events and B annual table and station table"}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(result, open(OUT, "w"), indent=1, default=str)
    print("written", OUT)
