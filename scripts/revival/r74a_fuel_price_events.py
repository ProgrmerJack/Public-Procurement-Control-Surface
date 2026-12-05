#!/usr/bin/env python3
"""R74 Stage A: fuel-price event list (amended definition), bar 1, border-leg count.

Spec: results/revival/R74_FUEL_REFORM_NO2_GATE_PLAN.md (section "Amendment after review" governs).
Price data only. No satellite or air-quality data is read here.

Run:  python3 -I scripts/revival/r74a_fuel_price_events.py
Reads (untrusted downloads, parsed by hand / openpyxl):
  /home/user/zdata/fuel_no2/prices/raw/Global_Fuel_Prices_Database.xlsx
  /home/user/zdata/fuel_no2/cities/raw/{cities15000.zip,countryInfo.txt}
  /home/user/zdata/fuel_no2/borders/raw/ne_10m_admin_0_countries.zip
  /home/user/zdata/fuel_no2/wb_class/raw/wb_countries.json
Writes results/revival/r74a_fuel_price_events.json, r74a_events.csv, r74a_events.sha256
"""
import csv
import datetime as dt
import difflib
import hashlib
import io
import json
import math
import re
import struct
import zipfile
from collections import Counter, defaultdict

import numpy as np
import openpyxl

REPO = "/home/user/Public-Procurement-Control-Surface"
ZD = "/home/user/zdata/fuel_no2"
XLSX = ZD + "/prices/raw/Global_Fuel_Prices_Database.xlsx"
CITIES_ZIP = ZD + "/cities/raw/cities15000.zip"
COUNTRYINFO = ZD + "/cities/raw/countryInfo.txt"
NE_ZIP = ZD + "/borders/raw/ne_10m_admin_0_countries.zip"
WB_JSON = ZD + "/wb_class/raw/wb_countries.json"
OUT = REPO + "/results/revival/"

NM = 113  # Dec 2015 .. Apr 2025
M0 = (2015, 12)
RISE = 0.20            # 20% month-on-month
STABLE_TOL = 0.02      # change under 2%
STABLE_MIN = 6         # in at least 6 of previous 12 months
LOGR = math.log(1 + RISE)


def midx(y, m):
    return (y - M0[0]) * 12 + (m - M0[1])


def mlabel(i):
    y = M0[0] + (M0[1] - 1 + i) // 12
    m = (M0[1] - 1 + i) % 12 + 1
    return "%04d-%02d" % (y, m)


USABLE_LO, USABLE_HI = midx(2019, 5), midx(2024, 4)
Y2020_LO, Y2020_HI = midx(2020, 2), midx(2020, 12)

# ---------------------------------------------------------------- price file
SEL = {  # fuel, grade, LCU sheet, USD sheet, LCU first month col (0-based), USD last data row, LCU has country cols
    "regular": ("gasoline", "Regular Gasoline (below RON 95)", "Reg Gasoline (below RON 95) USD"),
    "premium": ("gasoline", "Premium Gasoline RON95 or above", "Premium Gasoline RON95or ab USD"),
    "diesel": ("diesel", "Diesel", "Diesel USD"),
}
NONRETAIL = re.compile(r"ex-refinery|excluding tax|wholesale|fishermen|foreigner|contraband|kpayo|refinery gate", re.I)
MARK_RE = re.compile(
    r"assum|no change|no update|no new|no adjust|frozen|remain fixed|unchanged|stay at this level|last week of previous|maintain",
    re.I)
URL_RE = re.compile(r"https?://\S+")


def normlab(s):
    return re.sub(r"\s+", "", str(s).lower())


def num(v):
    """numeric value or nan. Numeric strings (stored as text with nbsp) are parsed and counted."""
    if v is None:
        return float("nan"), False
    if isinstance(v, bool):
        return float("nan"), False
    if isinstance(v, (int, float)):
        return float(v), False
    if isinstance(v, str):
        t = v.replace("\xa0", "").replace(" ", "").replace(",", "")
        try:
            return float(t), True
        except ValueError:
            return float("nan"), False
    return float("nan"), False


def month_cols(ws):
    cols = {}
    for c in ws[1]:
        if isinstance(c.value, dt.datetime):
            cols[c.column] = midx(c.value.year, c.value.month)
    return cols


def read_sheet_values(ws, rows, cols, with_meta):
    """returns dict row -> (values[NM], mark[NM], hl[NM], text_numeric_count, nonnumeric_text_count)"""
    out = {}
    for r in rows:
        v = [float("nan")] * NM
        mk = [False] * NM
        hl = [False] * NM
        ntext = 0
        nbad = 0
        for col, mi in cols.items():
            if mi < 0 or mi >= NM:
                continue
            c = ws.cell(r, col)
            x, was_text = num(c.value)
            if was_text:
                ntext += 1
            elif isinstance(c.value, str):
                nbad += 1
            v[mi] = x
            if with_meta:
                if c.comment is not None:
                    t = c.comment.text.replace("\n", " ")
                    t = re.sub(r"^\[Threaded comment\].*?Comment:\s*", "", t)
                    t = URL_RE.sub(" ", t)
                    if MARK_RE.search(t):
                        mk[mi] = True
                f = c.fill
                if f is not None and f.fill_type == "solid" and isinstance(f.fgColor.rgb, str) and f.fgColor.rgb == "FFFFFF00" and not math.isnan(x):
                    hl[mi] = True
        out[r] = (v, mk, hl, ntext, nbad)
    return out


def load_prices():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    series = []
    align_notes = []
    for grade, (fuel, sl, su) in SEL.items():
        wl, wu = wb[sl], wb[su]
        cl, cu = month_cols(wl), month_cols(wu)
        last_u = max(r for r in range(2, wu.max_row + 1) if wu.cell(r, 1).value and wu.cell(r, 1).value != "Time flag")
        has_cc = wl.cell(1, 2).value == "Country"
        rl = [r for r in range(2, wl.max_row + 1) if wl.cell(r, 1).value]
        ru = [r for r in range(2, last_u + 1) if wu.cell(r, 1).value]
        pairs = []
        if has_cc:  # regular sheet: same row order in both sheets; verified by country code
            assert len(rl) == len(ru) == 119, (len(rl), len(ru))
            for a, b in zip(rl, ru):
                assert a == b
                assert wl.cell(a, 3).value in (None, wu.cell(b, 3).value), (a, wl.cell(a, 3).value, wu.cell(b, 3).value)
                pairs.append((a, b))
        else:
            la = [normlab(wl.cell(r, 1).value) for r in rl]
            lb = [normlab(wu.cell(r, 1).value) for r in ru]
            sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
            used_a, used_b = set(), set()
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == "equal":
                    for k in range(i2 - i1):
                        pairs.append((rl[i1 + k], ru[j1 + k]))
                        used_a.add(i1 + k)
                        used_b.add(j1 + k)
                elif tag == "replace" and (i2 - i1) == (j2 - j1):
                    for k in range(i2 - i1):
                        pairs.append((rl[i1 + k], ru[j1 + k]))
                        used_a.add(i1 + k)
                        used_b.add(j1 + k)
                        align_notes.append(f"{grade}: positional pairing of differently-worded rows: LCU row {rl[i1+k]} '{wl.cell(rl[i1+k],1).value}' <-> USD row {ru[j1+k]} '{wu.cell(ru[j1+k],1).value}'")
            left_a = [i for i in range(len(rl)) if i not in used_a]
            left_b = [j for j in range(len(ru)) if j not in used_b]
            for i in left_a:
                best, bj = 0.0, None
                for j in left_b:
                    if j in used_b:
                        continue
                    s = difflib.SequenceMatcher(None, la[i], lb[j]).ratio()
                    if s > best:
                        best, bj = s, j
                if bj is not None and best >= 0.8:
                    pairs.append((rl[i], ru[bj]))
                    used_b.add(bj)
                    used_a.add(i)
                    align_notes.append(f"{grade}: fuzzy pairing ratio {best:.2f}: LCU row {rl[i]} '{wl.cell(rl[i],1).value}' <-> USD row {ru[bj]} '{wu.cell(ru[bj],1).value}'")
                else:
                    align_notes.append(f"{grade}: LCU row {rl[i]} '{wl.cell(rl[i],1).value}' has NO USD counterpart (cannot enter events)")
                    pairs.append((rl[i], None))
            for j in range(len(ru)):
                if j not in used_b:
                    align_notes.append(f"{grade}: USD row {ru[j]} '{wu.cell(ru[j],1).value}' has NO LCU counterpart (unused)")
            pairs.sort(key=lambda p: p[0])
        lv = read_sheet_values(wl, [p[0] for p in pairs], cl, True)
        uv = read_sheet_values(wu, [p[1] for p in pairs if p[1]], cu, False)
        for a, b in pairs:
            v, mk, hl, ntext, nbad = lv[a]
            if b is not None:
                u = uv[b][0]
                country = wu.cell(b, 2).value
                iso3 = wu.cell(b, 3).value
                unit_u = wu.cell(b, 4).value
            else:
                u = [float("nan")] * NM
                country = wl.cell(a, 2).value if has_cc else None
                iso3 = wl.cell(a, 3).value if has_cc else None
                unit_u = None
            label = str(wl.cell(a, 1).value).strip()
            # code fix-ups where the database's own VLOOKUP gave no usable ISO3 code
            if iso3 in (None, "#N/A", "France", "ANT") and b is not None:
                lab = label.lower()
                fix = None
                if lab.startswith("french guiana"):
                    fix = "GUF"
                elif lab.startswith("martinique"):
                    fix = "MTQ"
                elif lab.startswith("curacao"):
                    fix = "CUW"
                elif lab.startswith("moldova"):
                    fix = "MDA"
                elif lab.startswith("saint lucia"):
                    fix = "LCA"
                if fix:
                    align_notes.append(f"{grade}: ISO3 code in database was {iso3!r} for '{label}'; set to {fix} by script")
                    iso3 = fix
            series.append(dict(grade=grade, fuel=fuel, label=label, row_lcu=a, row_usd=b, country=country, iso3=iso3,
                               unit=str(wl.cell(a, 4).value if has_cc else wl.cell(a, 2).value), unit_usd_sheet=unit_u,
                               lcu=v, usd=u, mark=mk, hl=hl, n_text_numeric=ntext, n_text_nonnumeric=nbad,
                               nonretail=bool(NONRETAIL.search(label))))
    # alignment sanity: correlation of log levels LCU vs USD
    low_corr = []
    for s in series:
        a = np.array(s["lcu"]); b = np.array(s["usd"])
        ok = (a > 0) & (b > 0)
        if ok.sum() >= 12:
            la, lb = np.log(a[ok]), np.log(b[ok])
            if la.std() > 0 and lb.std() > 0:
                c = float(np.corrcoef(la, lb)[0, 1])
                s["lev_corr"] = c
                if c < 0.3:
                    low_corr.append((s["grade"], s["label"], round(c, 3)))
    return series, align_notes, low_corr


# ---------------------------------------------------------------- series event logic
def mom(x, t):
    a, b = x[t], x[t - 1]
    if np.isnan(a) or np.isnan(b) or a <= 0 or b <= 0:
        return float("nan")
    return a / b - 1.0


def prev12_stats(s, t):
    """eligibility of the previous 12 months t-12..t-1 (changes need t-13..t-1)."""
    x = s["lcu"]
    if t < 13:
        return dict(ok=False, reason="short_history")
    win = x[t - 13:t]
    if any(np.isnan(v) or v <= 0 for v in win):
        return dict(ok=False, reason="gap_in_prev12")
    n_mark = sum(1 for k in range(t - 12, t) if s["mark"][k])
    n_hl = sum(1 for k in range(t - 12, t) if s["hl"][k])
    chg = [x[k] / x[k - 1] - 1 for k in range(t - 12, t)]
    n_stable = sum(1 for c in chg if abs(c) < STABLE_TOL)
    n_ident = sum(1 for k in range(t - 12, t) if x[k] == x[k - 1])
    return dict(ok=True, n_mark=n_mark, n_hl=n_hl, n_stable=n_stable, n_ident=n_ident)


def before3(x, t):
    w = x[t - 3:t]
    if t < 3 or any(np.isnan(v) or v <= 0 for v in w):
        return float("nan")
    return float(np.mean(w))


def scan_series(s):
    """returns lists: cands (amended-rule candidates, passing), rejects (both-currency rises failing clean tests),
    lcu_rises (original local-currency rule), cuts"""
    cands, rejects, lcu_only, cuts = [], [], [], []
    for t in range(13, NM):
        rl = mom(s["lcu"], t)
        if np.isnan(rl):
            continue
        ru = mom(s["usd"], t)
        st = prev12_stats(s, t)
        if rl >= RISE:
            if not st["ok"]:
                if not np.isnan(ru) and ru >= RISE:
                    rejects.append((t, st["reason"], rl, ru))
                continue
            if st["n_stable"] < STABLE_MIN:
                if not np.isnan(ru) and ru >= RISE:
                    rejects.append((t, "stable_months_lt_6", rl, ru))
                continue
            # local-currency rule met (stable, administered). Currency test:
            if np.isnan(ru):
                rejects.append((t, "usd_missing", rl, ru))
                lcu_only.append((t, rl, ru, st, "usd_missing"))
                continue
            if ru < RISE:
                lcu_only.append((t, rl, ru, st, "usd_rise_below_20pct"))
                continue
            if st["n_mark"] > 0:
                rejects.append((t, "marked_imputed_or_carried_in_prev12", rl, ru))
                continue
            if st["n_hl"] > 0:
                rejects.append((t, "highlighted_cell_in_prev12", rl, ru))
                continue
            b_l, b_u = before3(s["lcu"], t), before3(s["usd"], t)
            if np.isnan(b_l) or np.isnan(b_u):
                rejects.append((t, "price_before_incomplete", rl, ru))
                continue
            cands.append(dict(t=t, rl=rl, ru=ru, st=st, b_l=b_l, b_u=b_u))
        elif rl <= -RISE:
            if st["ok"] and st["n_stable"] >= STABLE_MIN:
                cuts.append((t, rl, ru, st))
    return cands, rejects, lcu_only, cuts


# ---------------------------------------------------------------- geography
def read_dbf(b):
    n, hl, rl = struct.unpack("<xxxxIHH", b[:12])
    fields = []
    pos = 32
    while b[pos] != 0x0D:
        name = b[pos:pos + 11].split(b"\0")[0].decode()
        ln = b[pos + 16]
        fields.append((name, ln))
        pos += 32
    recs = []
    for i in range(n):
        rec = b[hl + i * rl: hl + (i + 1) * rl]
        off = 1
        d = {}
        for name, ln in fields:
            d[name] = rec[off:off + ln].decode("utf-8", "replace").replace("\x00", "").strip()
            off += ln
        recs.append(d)
    return recs


def read_shp(b):
    """polygon shapefile -> list of list of rings (each ring: ndarray (n,2) lon,lat)"""
    pos = 100
    geoms = []
    while pos < len(b):
        _, cl = struct.unpack(">ii", b[pos:pos + 8])
        c = b[pos + 8: pos + 8 + cl * 2]
        pos += 8 + cl * 2
        st = struct.unpack("<i", c[:4])[0]
        if st == 0:
            geoms.append([])
            continue
        assert st == 5, st
        npart, npt = struct.unpack("<ii", c[36:44])
        parts = list(struct.unpack("<%di" % npart, c[44:44 + 4 * npart])) + [npt]
        pts = np.frombuffer(c[44 + 4 * npart: 44 + 4 * npart + 16 * npt], dtype="<f8").reshape(npt, 2)
        geoms.append([pts[parts[i]:parts[i + 1]] for i in range(npart)])
    return geoms


def load_borders():
    z = zipfile.ZipFile(NE_ZIP)
    recs = read_dbf(z.read("ne_10m_admin_0_countries.dbf"))
    geoms = read_shp(z.read("ne_10m_admin_0_countries.shp"))
    assert len(recs) == len(geoms)
    key = []
    for r in recs:
        k = r["ISO_A3_EH"]
        if k in ("", "-99"):
            k = r["WB_A3"]
        if k in ("", "-99"):
            k = r["ADM0_A3"]
        if k == "KSV":  # Kosovo: GeoNames / World Bank code XKX
            k = "XKX"
        key.append(k)
    # vertex -> set of record indices
    vmap = defaultdict(set)
    for i, g in enumerate(geoms):
        for ring in g:
            for p in np.round(ring, 6):
                vmap[(p[0], p[1])].add(i)
    shared = defaultdict(list)  # (i,j) -> list of segments (x1,y1,x2,y2) in lon/lat
    for i, g in enumerate(geoms):
        for ring in g:
            r = np.round(ring, 6)
            for k in range(len(r) - 1):
                p, q = (r[k][0], r[k][1]), (r[k + 1][0], r[k + 1][1])
                common = (vmap[p] & vmap[q]) - {i}
                for j in common:
                    shared[(i, j)].append((p[0], p[1], q[0], q[1]))
    return recs, key, shared


def seg_dist_km(lon, lat, segs):
    """min distance (km) from point to segment set; local equirectangular projection around the point."""
    R = 6371.0088
    k = math.pi / 180.0
    coslat = math.cos(lat * k)
    x1 = (segs[:, 0] - lon) * k * coslat * R
    y1 = (segs[:, 1] - lat) * k * R
    x2 = (segs[:, 2] - lon) * k * coslat * R
    y2 = (segs[:, 3] - lat) * k * R
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    t = np.where(L2 > 0, np.clip(-(x1 * dx + y1 * dy) / np.where(L2 > 0, L2, 1), 0, 1), 0)
    px, py = x1 + t * dx, y1 + t * dy
    return float(np.sqrt(px * px + py * py).min())


def seg_len_km(segs):
    R = 6371.0088
    k = math.pi / 180.0
    lat = (segs[:, 1] + segs[:, 3]) / 2
    dx = (segs[:, 2] - segs[:, 0]) * k * np.cos(lat * k) * R
    dy = (segs[:, 3] - segs[:, 1]) * k * R
    return float(np.sqrt(dx * dx + dy * dy).sum())


def load_cities():
    ci = {}
    for line in open(COUNTRYINFO, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        ci[f[0]] = f[1]  # iso2 -> iso3
    cities = []
    z = zipfile.ZipFile(CITIES_ZIP)
    for line in io.TextIOWrapper(z.open("cities15000.txt"), encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        cc = f[8]
        cities.append(dict(name=f[1], lat=float(f[4]), lon=float(f[5]), cc=cc, iso3=ci.get(cc), pop=int(f[14] or 0)))
    return cities, ci


def load_wb():
    d = json.load(open(WB_JSON))[1]
    reg = {}
    for e in d:
        r = e["region"]["value"].strip()
        if r and r != "Aggregates":
            reg[e["id"]] = r
    return reg


# ---------------------------------------------------------------- main
def main():
    series, align_notes, low_corr = load_prices()
    wbreg = load_wb()
    cities, ci = load_cities()

    cities500 = defaultdict(int)
    for c in cities:
        if c["pop"] >= 500000 and c["iso3"]:
            cities500[c["iso3"]] += 1

    # ---- file description
    desc = dict(
        n_series={g: sum(1 for s in series if s["grade"] == g) for g in SEL},
        n_series_without_usd_counterpart=sum(1 for s in series if s["row_usd"] is None),
        countries={g: len({s["iso3"] for s in series if s["grade"] == g and s["iso3"]}) for g in SEL},
        countries_all=len({s["iso3"] for s in series if s["iso3"]}),
        months=NM, first_month=mlabel(0), last_month=mlabel(NM - 1),
        series_with_text_stored_numbers=sum(1 for s in series if s["n_text_numeric"]),
        cells_text_stored_numbers=sum(s["n_text_numeric"] for s in series),
        cells_nonnumeric_text=sum(s["n_text_nonnumeric"] for s in series),
        cells_marked_by_comment_keyword=sum(sum(s["mark"]) for s in series),
        cells_highlighted_yellow=sum(sum(s["hl"]) for s in series),
        nonretail_series=[s["label"] + " [" + s["grade"] + "]" for s in series if s["nonretail"]],
        alignment_notes=align_notes,
        low_level_correlation_lcu_vs_usd=low_corr,
    )
    nn = {g: [] for g in SEL}
    for s in series:
        v = np.array(s["lcu"])
        nn[s["grade"]].append(int((~np.isnan(v)).sum()))
    desc["numeric_cells_lcu"] = {g: int(sum(v)) for g, v in nn.items()}
    # fraction of consecutive numeric pairs with exactly identical values
    ident = tot = 0
    for s in series:
        x = s["lcu"]
        for t in range(1, NM):
            if not (np.isnan(x[t]) or np.isnan(x[t - 1])):
                tot += 1
                ident += x[t] == x[t - 1]
    desc["share_consecutive_pairs_exactly_identical_lcu"] = ident / tot
    desc["consecutive_numeric_pairs_lcu"] = tot
    # gaps inside a series' span
    gaps = 0
    for s in series:
        idx = [i for i in range(NM) if not np.isnan(s["lcu"][i])]
        if idx:
            gaps += sum(1 for i in range(idx[0], idx[-1] + 1) if np.isnan(s["lcu"][i]))
    desc["blank_or_text_cells_inside_series_span"] = gaps

    # ---- scan
    all_cands = []   # per series candidates
    rejects_all = []
    lcu_only_all = []
    cuts_all = []
    for si, s in enumerate(series):
        if s["row_usd"] is None:
            continue
        c, rj, lo, cu = scan_series(s)
        for x in c:
            x["si"] = si
            all_cands.append(x)
        for r in rj:
            rejects_all.append((si,) + r)
        for r in lo:
            lcu_only_all.append((si,) + r)
        for r in cu:
            cuts_all.append((si,) + r)

    def cname(s):
        return s["country"] or s["iso3"] or "?"

    # ---- country-level events per fuel
    events = []
    rank = {"regular": 0, "premium": 1, "diesel": 0}
    for fuel in ("gasoline", "diesel"):
        by_c = defaultdict(list)
        for x in all_cands:
            s = series[x["si"]]
            if s["fuel"] == fuel and s["iso3"]:
                by_c[s["iso3"]].append(x)
        for iso, lst in by_c.items():
            lst.sort(key=lambda x: (x["t"], series[x["si"]]["nonretail"], rank[series[x["si"]]["grade"]], series[x["si"]]["row_lcu"]))
            acc = []
            for x in lst:
                if acc and x["t"] - acc[-1]["t"] <= 12:
                    acc[-1].setdefault("merged", []).append(x)
                    continue
                if acc and False:
                    pass
                acc.append(x)
            # same-month duplicates are merged above (diff 0 <= 12) -> n_series_with_event
            for e in acc:
                e["iso3"] = iso
                e["fuel"] = fuel
                events.append(e)

    # staged flag: further LCU rise >= 20% in months 1..12 after the event in any retail series of that country+fuel
    for e in events:
        s = series[e["si"]]
        t = e["t"]
        fm = []
        for s2 in series:
            if s2["iso3"] == e["iso3"] and s2["fuel"] == e["fuel"] and not s2["nonretail"]:
                for k in range(t + 1, min(t + 13, NM)):
                    r = mom(s2["lcu"], k)
                    if not np.isnan(r) and r >= RISE:
                        fm.append(k)
        e["further_months"] = sorted(set(fm))
        e["staged"] = bool(fm)
        e["n_series_event"] = 1 + len(e.get("merged", []))
        if t + 12 < NM:
            e["cum_l"] = math.log(s["lcu"][t + 12] / e["b_l"]) if s["lcu"][t + 12] > 0 else float("nan")
            e["cum_u"] = math.log(s["usd"][t + 12] / e["b_u"]) if (not np.isnan(s["usd"][t + 12]) and s["usd"][t + 12] > 0) else float("nan")
        else:
            e["cum_l"] = e["cum_u"] = float("nan")

    # gasoline event months per country for diesel-only flag
    gas_ev = defaultdict(list)
    for e in events:
        if e["fuel"] == "gasoline":
            gas_ev[e["iso3"]].append(e["t"])
    # also gasoline event months including nonretail-only? (events list already includes all series)

    # ---- country reference USD gasoline price (retail regular series; fallback premium) 3 months before t
    def ref_usd(iso, t):
        for grade in ("regular", "premium"):
            vals = []
            for s in series:
                if s["iso3"] == iso and s["grade"] == grade and not s["nonretail"] and s["row_usd"] is not None:
                    w = s["usd"][t - 3:t]
                    if t >= 3 and all((not np.isnan(v)) and v > 0 for v in w):
                        vals.append(float(np.mean(w)))
            if vals:
                return float(np.median(vals)), grade, len(vals)
        return None, None, 0

    # ---- borders
    recs, key, shared = load_borders()
    key_to_idx = defaultdict(list)
    for i, k in enumerate(key):
        key_to_idx[k].append(i)
    neigh = defaultdict(lambda: defaultdict(list))  # iso -> neighbour iso -> segments
    for (i, j), segs in shared.items():
        if key[i] != key[j]:
            neigh[key[i]][key[j]].extend(segs)
    neigh_arr = {a: {b: np.array(v) for b, v in d.items()} for a, d in neigh.items()}
    ne_keys = set(key)
    price_codes = {s_["iso3"] for s_ in series if s_["iso3"]}
    unmatched_price_codes = sorted(c for c in price_codes if c not in ne_keys)
    unmatched_city_iso3 = sorted({c["iso3"] for c in cities if c["iso3"] and c["iso3"] not in ne_keys})
    # adjacency sanity on known land borders
    known = [("NGA", "BEN"), ("NGA", "NER"), ("NGA", "CMR"), ("NGA", "TCD"), ("KAZ", "RUS"), ("USA", "CAN"), ("USA", "MEX"),
             ("IRN", "IRQ"), ("ZAF", "ZWE"), ("DEU", "FRA"), ("ARG", "BRA"), ("KEN", "TZA"), ("PAK", "IND"), ("CHN", "VNM"), ("ECU", "PER")]
    adj_check = {f"{a}-{b}": (b in neigh_arr.get(a, {})) for a, b in known}

    cities100 = defaultdict(list)
    for c in cities:
        if c["pop"] >= 100000 and c["iso3"]:
            cities100[c["iso3"]].append(c)

    def border_cities(iso_event, iso_nb):
        segs = neigh_arr.get(iso_event, {}).get(iso_nb)
        if segs is None:
            return None
        out = []
        for c in cities100.get(iso_nb, []):
            d = seg_dist_km(c["lon"], c["lat"], segs)
            if d <= 100.0:
                out.append((c["name"], c["pop"], round(d, 1)))
        return out

    # ---- build rows
    rows = []
    for e in sorted(events, key=lambda e: (e["fuel"], e["t"], e["iso3"])):
        s = series[e["si"]]
        t = e["t"]
        iso = e["iso3"]
        in_win = USABLE_LO <= t <= USABLE_HI
        y2020 = Y2020_LO <= t <= Y2020_HI
        diesel_only = (e["fuel"] == "diesel") and not any(abs(t - g) <= 3 for g in gas_ev.get(iso, []))
        usable = in_win and not y2020 and not s["nonretail"]
        e.update(in_win=in_win, y2020=y2020, diesel_only=diesel_only, usable=usable)
        rec = dict(
            country=cname(s), iso3=iso, wb_region=wbreg.get(iso, "not in WB classification (territory)"),
            fuel=e["fuel"], grade=s["grade"], series=s["label"], event_month=mlabel(t),
            price_before_lcu=round(e["b_l"], 6), price_before_usd=round(e["b_u"], 6),
            price_event_lcu=round(s["lcu"][t], 6), price_event_usd=round(s["usd"][t], 6),
            log_rise_lcu=round(math.log(s["lcu"][t] / e["b_l"]), 5), log_rise_usd=round(math.log(s["usd"][t] / e["b_u"]), 5),
            log_rise_lcu_vs_prev_month=round(math.log(1 + e["rl"]), 5), log_rise_usd_vs_prev_month=round(math.log(1 + e["ru"]), 5),
            cum12_log_rise_lcu=("" if math.isnan(e["cum_l"]) else round(e["cum_l"], 5)),
            cum12_log_rise_usd=("" if math.isnan(e["cum_u"]) else round(e["cum_u"], 5)),
            staged=e["staged"], further_rise_months=";".join(mlabel(k) for k in e["further_months"]),
            during_feb_dec_2020=y2020, outside_may2019_apr2024=not in_win, diesel_only=diesel_only,
            nonretail_series=s["nonretail"],
            n_prev12_changes_under_2pct=e["st"]["n_stable"], n_prev12_exactly_identical=e["st"]["n_ident"],
            n_series_with_event_same_window=e["n_series_event"],
            usable_under_plan=usable,
        )
        # diagnostics only (not part of the plan's rule; not used to filter anything above)
        nxt = [s["lcu"][t + k] for k in range(1, 4) if t + k < NM and not np.isnan(s["lcu"][t + k])]
        e["reverts"] = bool(nxt and min(nxt) <= s["lcu"][t - 1])
        e["rebound"] = bool(math.log(s["lcu"][t] / e["b_l"]) < math.log(1 + RISE))
        rec["diag_price_back_to_prev_month_level_within_3m"] = e["reverts"]
        rec["diag_rise_vs_3mo_before_under_20pct"] = e["rebound"]
        rec["diag_log_price_t_plus_3_vs_before_lcu"] = (round(math.log(s["lcu"][t + 3] / e["b_l"]), 5) if t + 3 < NM and s["lcu"][t + 3] > 0 else "")
        # border leg (gasoline, usable)
        if e["fuel"] == "gasoline" and usable:
            r0, g0, n0 = ref_usd(iso, t)
            nb_list = []
            for nb in sorted(neigh_arr.get(iso, {})):
                rn, gn, nn_ = ref_usd(nb, t)
                if r0 is None or rn is None:
                    nb_list.append(dict(neighbour=nb, status="no_price" if rn is None else "event_country_ref_missing"))
                    continue
                ratio = rn / r0
                d = dict(neighbour=nb, usd_ref_event=round(r0, 4), usd_ref_neighbour=round(rn, 4), ratio=round(ratio, 3),
                         qualifies=bool(ratio >= 1.30), shared_border_km=round(seg_len_km(neigh_arr[iso][nb]), 1))
                if d["qualifies"]:
                    bc = border_cities(iso, nb)
                    d["cities100k_within100km"] = [dict(name=a, pop=b, km=c) for a, b, c in bc]
                nb_list.append(d)
            q = [d for d in nb_list if d.get("qualifies")]
            ncit = sum(len(d["cities100k_within100km"]) for d in q)
            rec["n_neighbours_usd_30pct_higher"] = len(q)
            rec["n_border_cities_100k_within_100km"] = ncit
            rec["border_leg_event"] = bool(len(q) >= 1 and ncit >= 3)
            e["neigh"] = nb_list
            e["border_leg"] = rec["border_leg_event"]
            e["border_leg_single_neighbour"] = any(len(d["cities100k_within100km"]) >= 3 for d in q)
            e["n_q"] = len(q)
            e["n_bc"] = ncit
        else:
            rec["n_neighbours_usd_30pct_higher"] = ""
            rec["n_border_cities_100k_within_100km"] = ""
            rec["border_leg_event"] = ""
        e["rec"] = rec
        rows.append(rec)

    # ---- write CSV
    cols = list(rows[0].keys())
    with open(OUT + "r74a_events.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    sha = hashlib.sha256(open(OUT + "r74a_events.csv", "rb").read()).hexdigest()
    open(OUT + "r74a_events.sha256", "w").write(sha + "  r74a_events.csv\n")

    # ---- bar 1
    ug = [e for e in events if e["fuel"] == "gasoline" and e["usable"]]
    ug_c = sorted({e["iso3"] for e in ug})
    per_c = {c: cities500.get(c, 0) for c in ug_c}
    tot_cities = sum(per_c.values())
    maxc = max(per_c, key=lambda c: per_c[c]) if per_c else None
    lr = np.array([math.log(series[e["si"]]["lcu"][e["t"]] / e["b_l"]) for e in ug])
    lr_prev = np.array([math.log(1 + e["rl"]) for e in ug])
    lr_usd = np.array([math.log(series[e["si"]]["usd"][e["t"]] / e["b_u"]) for e in ug])

    def q3(a):
        return [float(np.percentile(a, p)) for p in (25, 50, 75)] if len(a) else []

    bar1 = dict(
        n_usable_gasoline_events=len(ug), n_countries=len(ug_c), countries=ug_c,
        events_per_country=dict(Counter(e["iso3"] for e in ug)),
        cities_ge500k_by_country=per_c, cities_ge500k_total=tot_cities,
        largest_country=maxc, largest_country_cities=per_c.get(maxc), largest_country_share=(per_c[maxc] / tot_cities if tot_cities else None),
        log_rise_lcu_vs_3mo_before_q25_median_q75=q3(lr), log_rise_lcu_vs_prev_month_q25_median_q75=q3(lr_prev),
        log_rise_usd_vs_3mo_before_q25_median_q75=q3(lr_usd),
        clause_events_ge25=len(ug) >= 25, clause_countries_ge15=len(ug_c) >= 15,
        clause_cities_ge60=tot_cities >= 60, clause_max_share_le30pct=(per_c[maxc] / tot_cities <= 0.30) if tot_cities else False,
    )
    bar1["bar1_met"] = bool(bar1["clause_events_ge25"] and bar1["clause_countries_ge15"] and bar1["clause_cities_ge60"] and bar1["clause_max_share_le30pct"])
    bar1["note_gasoline_scope"] = "gasoline = Regular and Premium gasoline sheets together; one event per country-window; non-retail series excluded from usable"
    # sensitivity: regular-grade-only events, and no 'staged' removal
    bar1["sensitivity_regular_grade_only_events"] = len([e for e in ug if series[e["si"]]["grade"] == "regular"])
    bar1["sensitivity_regular_grade_only_countries"] = len({e["iso3"] for e in ug if series[e["si"]]["grade"] == "regular"})
    ug_clean = [e for e in ug if not e["reverts"] and not e["rebound"]]
    bar1["sensitivity_excluding_diag_flagged"] = dict(
        n_events=len(ug_clean), n_countries=len({e["iso3"] for e in ug_clean}),
        n_flagged_reverts=sum(1 for e in ug if e["reverts"]), n_flagged_rise_vs_3mo_before_under_20pct=sum(1 for e in ug if e["rebound"]),
        note="diagnostic only: drops usable events whose price returns to its previous-month level within 3 months, or whose rise against the 3-month-before mean is under 20%")
    bar1["n_staged_among_usable"] = sum(1 for e in ug if e["staged"])
    bar1["n_usable_excluding_staged"] = sum(1 for e in ug if not e["staged"])

    # ---- bar 4 count
    bar4 = dict(
        n_events_assessed=len(ug),
        n_events_with_ge1_neighbour_30pct_higher=sum(1 for e in ug if e.get("n_q", 0) >= 1),
        n_events_border_leg_met=sum(1 for e in ug if e.get("border_leg")),
        n_events_border_leg_met_single_neighbour_variant=sum(1 for e in ug if e.get("border_leg_single_neighbour")),
        threshold=10, count_met=sum(1 for e in ug if e.get("border_leg")) >= 10,
        per_event=[dict(country=series[e["si"]]["country"], iso3=e["iso3"], month=mlabel(e["t"]), n_qualifying_neighbours=e.get("n_q"),
                        n_border_cities=e.get("n_bc"), border_leg=e.get("border_leg"), neighbours=e.get("neigh")) for e in ug],
        distance_method="great-circle-free local planar approximation: for each city, shared-border segments (consecutive Natural Earth 10m vertices common to both country polygons, rounded to 1e-6 deg) are projected equirectangular around the city (R=6371.0088 km) and the minimum point-to-segment distance is taken; city 'on the neighbour's side' = GeoNames country code of the city equals the neighbour; population = GeoNames population field (city proper); cities of 100000+ from cities15000.",
        adjacency_sanity_check=adj_check,
        price_db_codes_not_in_natural_earth=unmatched_price_codes,
        geonames_iso3_not_in_natural_earth=unmatched_city_iso3,
    )

    # ---- cuts and currency-driven rises
    def lst(items, kind):
        out = []
        for it in items:
            si, t = it[0], it[1]
            s = series[si]
            out.append(dict(country=cname(s), iso3=s["iso3"], fuel=s["fuel"], grade=s["grade"], series=s["label"], month=mlabel(t),
                            in_usable_window=(USABLE_LO <= t <= USABLE_HI and not (Y2020_LO <= t <= Y2020_HI)),
                            mom_lcu=round(it[2], 4), mom_usd=(None if (it[3] is None or np.isnan(it[3])) else round(it[3], 4))))
        return out

    cuts = lst([(c[0], c[1], c[2], c[3]) for c in cuts_all], "cut")
    cur = lst([(c[0], c[1], c[2], c[3]) for c in lcu_only_all], "cur")
    for x, c in zip(cur, lcu_only_all):
        x["why"] = c[5]
        x["n_prev12_changes_under_2pct"] = c[4]["n_stable"]

    def merge_first(lst_):  # original rule: merge within 12 months in same country+fuel
        lst_ = sorted(lst_, key=lambda x: (x["iso3"] or "", x["fuel"], x["month"]))
        out, last = [], {}
        for x in lst_:
            k = (x["iso3"], x["fuel"])
            t = midx(int(x["month"][:4]), int(x["month"][5:]))
            if k in last and t - last[k] <= 12:
                continue
            last[k] = t
            out.append(x)
        return out

    def by_country(lst_):
        return dict(sorted(Counter((x["country"], x["fuel"]) for x in lst_).items()))

    def bc(lst_):
        d = defaultdict(dict)
        for (c, f), n in Counter((x["country"], x["fuel"]) for x in lst_).items():
            d[f][c] = n
        return {f: dict(sorted(v.items())) for f, v in d.items()}

    cuts_m = merge_first(cuts)
    cur_m = merge_first([x for x in cur if x["why"] == "usd_rise_below_20pct"])
    cur_miss_m = merge_first([x for x in cur if x["why"] == "usd_missing"])
    cur_m_gas_win = [x for x in cur_m if x["fuel"] == "gasoline" and x["in_usable_window"]]
    cuts_gas_win = [x for x in cuts_m if x["fuel"] == "gasoline" and x["in_usable_window"]]

    # rejected-candidate reasons
    rej = Counter()
    for r in rejects_all:
        s = series[r[0]]
        rej[(s["fuel"], r[2])] += 1
    rej_d = {f"{k[0]}:{k[1]}": v for k, v in sorted(rej.items())}

    rej_list = []
    for r in rejects_all:
        s_ = series[r[0]]
        t = r[1]
        rej_list.append(dict(country=cname(s_), iso3=s_["iso3"], fuel=s_["fuel"], grade=s_["grade"], series=s_["label"], month=mlabel(t),
                             in_usable_window=(USABLE_LO <= t <= USABLE_HI and not (Y2020_LO <= t <= Y2020_HI)), reason=r[2],
                             mom_lcu=round(r[3], 4), mom_usd=(None if np.isnan(r[4]) else round(r[4], 4))))
    rej_list.sort(key=lambda x: (x["fuel"], x["month"], x["country"]))
    # ---- table of usable gasoline events
    table = [dict(country=series[e["si"]]["country"], iso3=e["iso3"], month=mlabel(e["t"]), log_rise_lcu=round(math.log(series[e["si"]]["lcu"][e["t"]] / e["b_l"]), 3),
                  log_rise_usd=round(math.log(series[e["si"]]["usd"][e["t"]] / e["b_u"]), 3), staged=e["staged"],
                  grade=series[e["si"]]["grade"], border_leg=e.get("border_leg")) for e in sorted(ug, key=lambda e: e["t"])]

    # all gasoline events (incl. unusable) summary
    all_gas = [dict(country=series[e["si"]]["country"], month=mlabel(e["t"]), usable=e["usable"], y2020=e["y2020"], outside=not e["in_win"], nonretail=series[e["si"]]["nonretail"]) for e in sorted([e for e in events if e["fuel"] == "gasoline"], key=lambda e: e["t"])]
    dies = [dict(country=series[e["si"]]["country"], month=mlabel(e["t"]), usable=e["usable"], diesel_only=e["diesel_only"], staged=e["staged"]) for e in sorted([e for e in events if e["fuel"] == "diesel"], key=lambda e: e["t"])]

    # series snapshot for well-known reforms (price-series-only diagnosis)
    def snap(iso, grade, t0, t1, label_contains=None):
        out = []
        for s in series:
            if s["iso3"] == iso and s["grade"] == grade and (label_contains is None or label_contains in s["label"]):
                out.append(dict(series=s["label"], lcu={mlabel(t): (None if np.isnan(s["lcu"][t]) else round(s["lcu"][t], 3)) for t in range(t0, t1)},
                                usd={mlabel(t): (None if np.isnan(s["usd"][t]) else round(s["usd"][t], 3)) for t in range(t0, t1)}))
        return out

    known_checks = {
        "NGA_premium_2023": snap("NGA", "premium", midx(2023, 3), midx(2023, 10)),
        "NGA_premium_2024": snap("NGA", "premium", midx(2024, 3), midx(2024, 11)),
        "IDN_regular_2022": snap("IDN", "regular", midx(2022, 7), midx(2022, 11)),
        "EGY_regular_2019": snap("EGY", "regular", midx(2019, 4), midx(2019, 8)),
        "ANGOLA_diesel_2023_2024": [dict(series=s["label"], lcu={mlabel(t): round(s["lcu"][t], 2) for t in range(midx(2023, 5), midx(2024, 5)) if not np.isnan(s["lcu"][t])}) for s in series if s["iso3"] == "AGO" and s["grade"] == "diesel"],
        "ANGOLA_premium_or_regular": [dict(series=s["label"], grade=s["grade"]) for s in series if s["iso3"] == "AGO" and s["fuel"] == "gasoline"],
        "SDN_series": [dict(series=s["label"], grade=s["grade"]) for s in series if s["iso3"] == "SDN"],
        "KAZ_series": [dict(series=s["label"], grade=s["grade"]) for s in series if s["iso3"] == "KAZ"],
        "ECU_series": [dict(series=s["label"], grade=s["grade"]) for s in series if s["iso3"] == "ECU"],
    }

    res = dict(
        stage="A (price data only; no satellite or air-quality data read)",
        sha256_events_csv=sha,
        price_file=desc,
        parameters=dict(rise=RISE, stable_tol=STABLE_TOL, stable_min=STABLE_MIN, usable_window=[mlabel(USABLE_LO), mlabel(USABLE_HI)], excluded_2020=[mlabel(Y2020_LO), mlabel(Y2020_HI)]),
        n_events_all={"gasoline": sum(1 for e in events if e["fuel"] == "gasoline"), "diesel": sum(1 for e in events if e["fuel"] == "diesel")},
        n_events_usable={"gasoline": len(ug), "diesel": sum(1 for e in events if e["fuel"] == "diesel" and e["usable"])},
        n_events_2020_feb_dec={"gasoline": sum(1 for e in events if e["fuel"] == "gasoline" and e["y2020"]), "diesel": sum(1 for e in events if e["fuel"] == "diesel" and e["y2020"])},
        n_events_outside_window={"gasoline": sum(1 for e in events if e["fuel"] == "gasoline" and not e["in_win"]), "diesel": sum(1 for e in events if e["fuel"] == "diesel" and not e["in_win"])},
        n_events_nonretail_series={"gasoline": sum(1 for e in events if e["fuel"] == "gasoline" and series[e["si"]]["nonretail"]), "diesel": sum(1 for e in events if e["fuel"] == "diesel" and series[e["si"]]["nonretail"])},
        bar1=bar1, bar4_count=bar4,
        usable_gasoline_event_table=table,
        all_gasoline_events=all_gas, diesel_events=dies,
        rejected_candidates_both_currency_rise_ge20_failing_clean_tests_by_reason=rej_d,
        rejected_candidates_list=[x for x in rej_list if x["fuel"] == "gasoline"],
        price_cuts_ge20pct=dict(definition="local-currency month-on-month fall of 20% or more in a series with >=6 of previous 12 months under 2% change and no gap in previous 12 months (no imputed-marker test); merged within 12 months per country+fuel",
                                 count_all=len(cuts_m), count_gasoline_usable_window=len(cuts_gas_win), by_country=bc(cuts_m), list=cuts_m),
        currency_driven_rises_removed=dict(definition="local-currency rise >=20% month-on-month in a series with >=6 of previous 12 months under 2% change and no gap in previous 12 months, but US-dollar rise <20% (series with USD price missing are listed separately); merged within 12 months per country+fuel; no imputed-marker test",
                                           count_all=len(cur_m), count_gasoline_usable_window=len(cur_m_gas_win), by_country=bc(cur_m), list=cur_m,
                                           lcu_rise_but_usd_missing_not_counted_as_currency_driven=dict(count_all=len(cur_miss_m), by_country=bc(cur_miss_m), list=cur_miss_m)),
        well_known_reform_checks=known_checks,
    )
    json.dump(res, open(OUT + "r74a_fuel_price_events.json", "w"), indent=1, default=lambda o: (None if (isinstance(o, float) and math.isnan(o)) else (bool(o) if isinstance(o, np.bool_) else float(o) if isinstance(o, np.floating) else int(o) if isinstance(o, np.integer) else str(o))))
    print("sha256", sha)
    print("events gasoline all/usable", res["n_events_all"], res["n_events_usable"])
    print("bar1", json.dumps({k: v for k, v in bar1.items() if k not in ("events_per_country",)}, default=str)[:3000])
    print("bar4", {k: v for k, v in bar4.items() if k not in ("per_event",)})


if __name__ == "__main__":
    main()
