#!/usr/bin/env python3
"""R76 Stage A: pre-period price exposure for every country, bars A1-A4.

Spec: results/revival/R76_OIL_PASS_THROUGH_NO2_GATE_PLAN.md (section "Amendment after review" governs).
Prices and country classifications only. No satellite or air-quality data is read here.

Run:  python3 -I scripts/revival/r76a_pass_through_exposure.py
Reads (untrusted downloads):
  /home/user/zdata/fuel_no2/prices/raw/Global_Fuel_Prices_Database.xlsx   (loaded with the r74a loader)
  /home/user/zdata/fuel_no2/brent/raw/CMO-Historical-Data-Monthly.xlsx    (World Bank Pink Sheet, Brent, monthly USD)
  /home/user/zdata/fuel_no2/wdi/raw/{TX.VAL.FUEL.ZS.UN,PA.NUS.FCRF,FP.CPI.TOTL}.json  (WDI API, 2015-2019)
  /home/user/zdata/fuel_no2/wdi/raw/OGHIST.xlsx                           (WB income classification history)
  /home/user/zdata/fuel_no2/wb_class/raw/wb_countries.json                (WB API country list: current region)
Writes results/revival/r76a_pass_through_exposure.json, r76a_exposure_by_country.csv, r76a_exposure_by_country.sha256
"""
import csv
import hashlib
import importlib.util
import json
import math
from collections import defaultdict

import numpy as np
import openpyxl
from scipy import stats

REPO = "/home/user/Public-Procurement-Control-Surface"
ZD = "/home/user/zdata/fuel_no2"
OUT = REPO + "/results/revival/"
BRENT_XLSX = ZD + "/brent/raw/CMO-Historical-Data-Monthly.xlsx"
WDI = ZD + "/wdi/raw/"
OGHIST = ZD + "/wdi/raw/OGHIST.xlsx"
WB_JSON = ZD + "/wb_class/raw/wb_countries.json"

_sp = importlib.util.spec_from_file_location("r74a", REPO + "/scripts/revival/r74a_fuel_price_events.py")
r74a = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(r74a)
midx, mlabel, NM = r74a.midx, r74a.mlabel, r74a.NM

# window endpoints = three-month means centred on these months
E_FEB16, E_JUN17, E_OCT18 = midx(2016, 2), midx(2017, 6), midx(2018, 10)
E_JAN21, E_JUN22 = midx(2021, 1), midx(2022, 6)
COARSE_LO, COARSE_HI = midx(2015, 12), midx(2019, 12)
EXPORTER_SHARE = 20.0


# ------------------------------------------------------------------ helpers
def mean3(x, c, min_n=3):
    w = x[c - 1:c + 2]
    ok = [v for v in w if not np.isnan(v) and v > 0]
    if len(ok) < min_n:
        return float("nan")
    return float(np.mean(ok))


def dlog(x, a, b, min_n=3):
    ma, mb = mean3(x, a, min_n), mean3(x, b, min_n)
    if np.isnan(ma) or np.isnan(mb):
        return float("nan")
    return math.log(mb) - math.log(ma)


def pear(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def spear(a, b):
    if len(a) < 3:
        return float("nan")
    return float(stats.spearmanr(a, b)[0])


def dist(a):
    a = np.asarray(a, float)
    if len(a) == 0:
        return dict(n=0)
    d = dict(n=int(len(a)), mean=float(a.mean()), sd=float(a.std(ddof=1)) if len(a) > 1 else float("nan"),
             min=float(a.min()), max=float(a.max()))
    for p in range(10, 100, 10):
        d["p%d" % p] = float(np.percentile(a, p))
    return d


def dummies(labels, prefix):
    lv = sorted(set(labels))
    cols, names = [], []
    for l in lv[1:]:  # first (alphabetical) level is the base
        cols.append(np.array([1.0 if x == l else 0.0 for x in labels]))
        names.append(prefix + ":" + l)
    return cols, names


def ols_r2(y, cols, names):
    """OLS with intercept. R-squared, adjusted R-squared, residual SD (df-adjusted), N, rank."""
    n = len(y)
    X = np.column_stack([np.ones(n)] + cols) if cols else np.ones((n, 1))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    rss = float(res @ res)
    tss = float(((y - y.mean()) ** 2).sum())
    k = int(np.linalg.matrix_rank(X))
    r2 = 1 - rss / tss
    adj = 1 - (1 - r2) * (n - 1) / (n - k) if n > k else float("nan")
    sd = math.sqrt(rss / (n - k)) if n > k else float("nan")
    return dict(n=int(n), n_columns_incl_intercept=int(X.shape[1]), rank=k, r2=float(r2), adj_r2=float(adj),
                resid_sd_df_adjusted=float(sd), resid_sd_rss_over_n=float(math.sqrt(rss / n)), tss_sd=float(math.sqrt(tss / (n - 1))))


def ols_robust(y, x, cols, names):
    """y on [1, x, cols]; collinear dummy columns dropped greedily. HC1 and HC3 variance; F = (b/se)^2."""
    n = len(y)
    keep = [np.ones(n), np.asarray(x, float)]
    kept_names = ["const", "exposure"]
    dropped = []
    for c, nm in zip(cols, names):
        trial = np.column_stack(keep + [c])
        if np.linalg.matrix_rank(trial) > len(keep):
            keep.append(c)
            kept_names.append(nm)
        else:
            dropped.append(nm)
    X = np.column_stack(keep)
    k = X.shape[1]
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    meat1 = X.T @ (X * (e ** 2)[:, None])
    V1 = XtXi @ meat1 @ XtXi * n / (n - k)
    hh = np.minimum(h, 1 - 1e-9)
    meat3 = X.T @ (X * (e ** 2 / (1 - hh) ** 2)[:, None])
    V3 = XtXi @ meat3 @ XtXi
    out = dict(n=int(n), k=int(k), coef_exposure=float(b[1]), se_hc1=float(math.sqrt(V1[1, 1])),
               F_hc1=float(b[1] ** 2 / V1[1, 1]), se_hc3=float(math.sqrt(V3[1, 1])), F_hc3=float(b[1] ** 2 / V3[1, 1]),
               max_leverage=float(h.max()), n_leverage_ge_0_99=int((h >= 0.99).sum()),
               collinear_dummies_dropped=dropped)
    return out


# ------------------------------------------------------------------ inputs
def load_brent():
    wb = openpyxl.load_workbook(BRENT_XLSX, data_only=True)
    ws = wb["Monthly Prices"]
    col = None
    for c in range(1, ws.max_column + 1):
        if ws.cell(5, c).value == "Crude oil, Brent":
            col = c
    assert col is not None
    x = [float("nan")] * NM
    for r in range(7, ws.max_row + 1):
        lab = ws.cell(r, 1).value
        if isinstance(lab, str) and len(lab) == 7 and lab[4] == "M":
            y, m = int(lab[:4]), int(lab[5:])
            i = midx(y, m)
            v = ws.cell(r, col).value
            if 0 <= i < NM and isinstance(v, (int, float)):
                x[i] = float(v)
    return x


def load_wdi():
    out = {}
    for ind in ("TX.VAL.FUEL.ZS.UN", "PA.NUS.FCRF", "FP.CPI.TOTL"):
        d = json.load(open(WDI + ind + ".json"))[1]
        by = defaultdict(dict)
        for e in d:
            if e["value"] is not None and e["countryiso3code"]:
                by[e["countryiso3code"]][int(e["date"])] = float(e["value"])
        out[ind] = by
    return out


def load_wb_country():
    d = json.load(open(WB_JSON))[1]
    reg, inc_now, name = {}, {}, {}
    for e in d:
        r = e["region"]["value"].strip()
        if r and r != "Aggregates":
            reg[e["id"]] = r
            inc_now[e["id"]] = e["incomeLevel"]["value"]
            name[e["id"]] = e["name"]
    return reg, inc_now, name


def load_income_hist():
    wb = openpyxl.load_workbook(OGHIST, data_only=True)
    ws = wb["Country Analytical History"]
    cols = {}
    for c in range(1, ws.max_column + 1):
        yr = ws.cell(6, c).value
        if yr in (2018, 2019):
            cols[yr] = (c, ws.cell(5, c).value)
    res = {2018: {}, 2019: {}}
    for r in range(8, ws.max_row + 1):
        iso = ws.cell(r, 1).value
        if not isinstance(iso, str) or len(iso) != 3:
            continue
        for yr, (c, _) in cols.items():
            v = ws.cell(r, c).value
            if v in ("L", "LM", "UM", "H"):
                res[yr][iso] = v
    return res, cols


# ------------------------------------------------------------------ series choice (frozen; no use of exposure)
def choose_series(series):
    by = defaultdict(list)
    for s in series:
        if s["fuel"] == "gasoline" and s["iso3"] and s["row_usd"] is not None and not s["nonretail"]:
            by[s["iso3"]].append(s)
    chosen = {}
    for iso, lst in by.items():
        def has_data(s):
            return int(np.sum(~np.isnan(s["usd"][COARSE_LO:COARSE_HI + 1]))) > 0
        reg = [s for s in lst if s["grade"] == "regular" and has_data(s)]
        pool = reg if reg else [s for s in lst if s["grade"] == "premium" and has_data(s)]
        if not pool:
            continue

        def key(s):
            n_win = int(np.sum(~np.isnan(s["usd"][COARSE_LO:E_OCT18 + 2])))
            return (-n_win, 0 if "country average" in s["label"].lower() else 1,
                    0 if "regular" in s["label"].lower() else 1, s["row_lcu"])
        pool.sort(key=key)
        chosen[iso] = (pool[0], len(lst))
    return chosen


# ------------------------------------------------------------------ main
def main():
    series, align_notes, low_corr = r74a.load_prices()
    brent = load_brent()
    wdi = load_wdi()
    wbreg, wbinc_now, wbname = load_wb_country()
    inc_hist, inc_cols = load_income_hist()
    chosen = choose_series(series)

    bf = {k: mean3(brent, c) for k, c in dict(feb16=E_FEB16, jun17=E_JUN17, oct18=E_OCT18, jan21=E_JAN21, jun22=E_JUN22).items()}
    dB_full = math.log(bf["oct18"]) - math.log(bf["feb16"])
    dB_h1 = math.log(bf["jun17"]) - math.log(bf["feb16"])
    dB_h2 = math.log(bf["oct18"]) - math.log(bf["jun17"])
    dB_real = math.log(bf["jun22"]) - math.log(bf["jan21"])

    # which countries have any gasoline series in the file at all
    all_iso = sorted({s["iso3"] for s in series if s["fuel"] == "gasoline" and s["iso3"]})

    rows = []
    for iso in all_iso:
        row = dict(iso3=iso)
        ex = [s for s in series if s["iso3"] == iso]
        row["country"] = next((s["country"] for s in ex if s["country"]), None) or wbname.get(iso, iso)
        if iso in chosen:
            s, n_cand = chosen[iso]
            u, l = s["usd"], s["lcu"]
            row.update(series_used=s["label"], grade=s["grade"], n_candidate_series=n_cand)
            row["dp_full"] = dlog(u, E_FEB16, E_OCT18)
            row["dp_h1"] = dlog(u, E_FEB16, E_JUN17)
            row["dp_h2"] = dlog(u, E_JUN17, E_OCT18)
            row["dp_real"] = dlog(u, E_JAN21, E_JUN22)
            row["dp_full_ge2of3"] = dlog(u, E_FEB16, E_OCT18, 2)
            pairs = nz = zero = 0
            for t in range(COARSE_LO + 1, COARSE_HI + 1):
                a, b = l[t], l[t - 1]
                if not (np.isnan(a) or np.isnan(b)):
                    pairs += 1
                    if a == b:
                        zero += 1
                    else:
                        nz += 1
            row.update(n_pairs=pairs, n_nonzero_changes=nz, coarse=(zero / pairs if pairs else float("nan")))
            # annotated cells (comment keyword / yellow fill) inside the endpoint windows
            ann = 0
            for c in (E_FEB16, E_JUN17, E_OCT18, E_JAN21, E_JUN22):
                for t in range(c - 1, c + 2):
                    ann += int(s["mark"][t]) + int(s["hl"][t])
            row["annotated_cells_in_endpoint_windows"] = ann
        else:
            row.update(series_used="", grade="", n_candidate_series=0, dp_full=float("nan"), dp_h1=float("nan"), dp_h2=float("nan"),
                       dp_real=float("nan"), dp_full_ge2of3=float("nan"), n_pairs=0, n_nonzero_changes=0, coarse=float("nan"),
                       annotated_cells_in_endpoint_windows=0)
        row["exposure"] = row["dp_full"] / dB_full
        row["exp_h1"] = row["dp_h1"] / dB_h1
        row["exp_h2"] = row["dp_h2"] / dB_h2
        row["realised"] = row["dp_real"] / dB_real
        row["exposure_ge2of3"] = row["dp_full_ge2of3"] / dB_full
        fs = [v for y, v in wdi["TX.VAL.FUEL.ZS.UN"].get(iso, {}).items() if 2015 <= y <= 2019]
        row["fuel_share_mean"] = float(np.mean(fs)) if fs else float("nan")
        row["n_fuel_share_years"] = len(fs)
        row["exporter"] = "" if not fs else int(row["fuel_share_mean"] >= EXPORTER_SHARE)
        row["region"] = wbreg.get(iso, "")
        row["income"] = inc_hist[2019].get(iso, "")
        row["income_fy20"] = inc_hist[2018].get(iso, "")
        fx, cp = wdi["PA.NUS.FCRF"].get(iso, {}), wdi["FP.CPI.TOTL"].get(iso, {})
        row["dlog_fx_2016_2019"] = math.log(fx[2019] / fx[2016]) if 2016 in fx and 2019 in fx and fx[2016] > 0 and fx[2019] > 0 else float("nan")
        row["dlog_cpi_2016_2019"] = math.log(cp[2019] / cp[2016]) if 2016 in cp and 2019 in cp and cp[2016] > 0 and cp[2019] > 0 else float("nan")
        rows.append(row)

    has_exp = [r for r in rows if not np.isnan(r["exposure"])]
    imp = [r for r in has_exp if r["exporter"] == 0]
    exp_ = [r for r in has_exp if r["exporter"] == 1]
    noind = [r for r in has_exp if r["exporter"] == ""]

    res = dict(stage="A (prices and country classifications only; no satellite or air-quality data opened)")
    res["brent"] = dict(source_file="CMO-Historical-Data-Monthly.xlsx, sheet 'Monthly Prices', column 'Crude oil, Brent' ($/bbl), file header: 'Updated on January 03, 2025'",
                        three_month_means_usd=bf,
                        dlog_full_feb16_oct18=dB_full, dlog_h1_feb16_jun17=dB_h1, dlog_h2_jun17_oct18=dB_h2, dlog_realised_jan21_jun22=dB_real)
    res["endpoints_months_centred"] = dict(feb16=mlabel(E_FEB16), jun17=mlabel(E_JUN17), oct18=mlabel(E_OCT18), jan21=mlabel(E_JAN21), jun22=mlabel(E_JUN22),
                                           note="three-month mean of USD prices (arithmetic mean of the three monthly levels, all three must be numeric and positive) centred on the month; log taken of the mean")
    res["classification"] = dict(
        income="World Bank historical analytical classification OGHIST.xlsx ('Country Analytical History'), column for data year 2019 (%s, FY21, in force July 2020 - June 2021); the FY20 column (data year 2018, July 2019 - June 2020) is used only in the A3 sensitivity" % (inc_cols[2019][1],),
        region="CURRENT World Bank region from the API country list (wb_class/raw/wb_countries.json). No historical region file was obtained. Under the current list Afghanistan and Pakistan are in 'Middle East, North Africa, Afghanistan & Pakistan'; a sensitivity moves them to South Asia.")
    res["series_choice_rule"] = ("per country: retail gasoline series with a US-dollar counterpart; regular grade if any such series has a numeric USD price in Dec 2015-Dec 2019, else premium; "
                                 "within the grade: most numeric USD months in Dec 2015-Oct 2018, then label containing 'country average', then label containing 'regular', then first sheet row. "
                                 "Non-retail series (ex-refinery, excluding tax, foreigner, fishermen, contraband) are never used. Rule does not use the exposure.")

    # ---- 1. series and endpoints
    n_series_reg = sum(1 for r in rows if r["grade"] == "regular")
    n_series_prem = sum(1 for r in rows if r["grade"] == "premium")
    res["counts"] = dict(
        n_countries_with_gasoline_series_in_file=len(rows),
        n_countries_with_a_usable_retail_series=sum(1 for r in rows if r["series_used"]),
        n_series_used_regular=n_series_reg, n_series_used_premium=n_series_prem,
        premium_used_for=[r["iso3"] for r in rows if r["grade"] == "premium"],
        n_countries_with_more_than_one_candidate_series=sum(1 for r in rows if r["n_candidate_series"] > 1),
        n_countries_with_both_window_endpoints=len(has_exp),
        n_countries_with_both_endpoints_if_two_of_three_months_suffice=sum(1 for r in rows if not np.isnan(r["exposure_ge2of3"])),
        countries_with_series_but_missing_an_endpoint=[r["iso3"] for r in rows if r["series_used"] and np.isnan(r["exposure"])],
        n_countries_with_an_exposure_and_a_series_with_endpoint_annotations=sum(1 for r in has_exp if r["annotated_cells_in_endpoint_windows"] > 0),
        countries_with_annotated_cells_in_any_endpoint_window=[r["iso3"] for r in has_exp if r["annotated_cells_in_endpoint_windows"] > 0],
    )

    # ---- 2. exposure distributions; coarse
    res["exposure_distribution_all"] = dist([r["exposure"] for r in has_exp])
    res["exposure_distribution_importers"] = dist([r["exposure"] for r in imp])
    res["exposure_distribution_exporters"] = dist([r["exposure"] for r in exp_])
    cs = [r for r in has_exp if not np.isnan(r["coarse"])]
    res["coarse_exposure"] = dict(
        definition="share of consecutive-month pairs, Dec 2015-Dec 2019, with both local-currency prices present, whose values are exactly equal",
        n_countries_with_coarse_among_those_with_exposure=len(cs),
        n_countries_coarse_ge_half_among_those_with_exposure=sum(1 for r in cs if r["coarse"] >= 0.5),
        n_countries_with_coarse_all_series_used=sum(1 for r in rows if not np.isnan(r["coarse"])),
        n_countries_coarse_ge_half_all_series_used=sum(1 for r in rows if not np.isnan(r["coarse"]) and r["coarse"] >= 0.5),
        n_importers_coarse_ge_half=sum(1 for r in imp if r["coarse"] >= 0.5),
        distribution_all_with_exposure=dist([r["coarse"] for r in cs]),
        n_pairs_distribution_all_with_exposure=dist([r["n_pairs"] for r in cs]),
        n_with_fewer_than_36_pairs=sum(1 for r in cs if r["n_pairs"] < 36))

    # ---- 3. importers
    res["importer_classification"] = dict(
        rule="exporter if mean of available years 2015-2019 of TX.VAL.FUEL.ZS.UN >= 20; importer if the indicator exists and is below 20; no indicator = left out of main sample",
        among_all_countries_with_gasoline_series=dict(
            exporters=sum(1 for r in rows if r["exporter"] == 1), importers=sum(1 for r in rows if r["exporter"] == 0),
            without_indicator=sum(1 for r in rows if r["exporter"] == "")),
        among_countries_with_an_exposure=dict(exporters=len(exp_), importers=len(imp), without_indicator=len(noind)),
        exporters_with_exposure=[r["iso3"] for r in exp_],
        without_indicator_with_exposure=[r["iso3"] for r in noind],
        without_indicator_all=[r["iso3"] for r in rows if r["exporter"] == ""])

    # sensitivity (not the specified rule): countries missing an endpoint on the frozen series that have both endpoints on any other
    # retail gasoline series (any grade) with a US-dollar counterpart
    alt = []
    for r in rows:
        if r["series_used"] and np.isnan(r["exposure"]):
            for s in series:
                if s["fuel"] == "gasoline" and s["iso3"] == r["iso3"] and s["row_usd"] is not None and not s["nonretail"]:
                    d_ = dlog(s["usd"], E_FEB16, E_OCT18)
                    if not np.isnan(d_):
                        alt.append((r["iso3"], s["label"], s["grade"], d_ / dB_full, r["exporter"]))
                        break
    res["sensitivity_other_series_for_countries_missing_an_endpoint"] = dict(
        note="not the specified rule; first sheet-row series with both endpoints; not used anywhere else",
        n_countries=len(alt), n_of_them_importers=sum(1 for a in alt if a[4] == 0),
        importers_with_exposure_if_added=len(imp) + sum(1 for a in alt if a[4] == 0),
        list=[dict(iso3=a[0], series=a[1], grade=a[2], exposure=round(a[3], 3), exporter=a[4]) for a in alt])

    # ---- 4. A1
    a1 = dict(n_importers_with_exposure=len(imp), threshold=70, met=len(imp) >= 70)
    res["A1"] = a1

    # ---- 5. A2
    def a2set(sub):
        v = [r for r in sub if not np.isnan(r["exp_h1"]) and not np.isnan(r["exp_h2"])]
        a, b = [r["exp_h1"] for r in v], [r["exp_h2"] for r in v]
        return dict(n=len(v), pearson=pear(a, b), spearman=spear(a, b), exp_h1_dist=dist(a), exp_h2_dist=dist(b))
    a2 = dict(all=a2set(has_exp), importers=a2set(imp), threshold=0.6)
    for k in ("all", "importers"):
        a2[k]["met_pearson"] = bool(a2[k]["pearson"] >= 0.6)
        a2[k]["met_spearman"] = bool(a2[k]["spearman"] >= 0.6)
    res["A2"] = a2

    # ---- 6. A3
    def a3set(sub, income_key="income", move_afg_pak=False):
        v = [r for r in sub if r["region"] and r[income_key] and not np.isnan(r["dlog_fx_2016_2019"]) and not np.isnan(r["dlog_cpi_2016_2019"])]
        y = np.array([r["exposure"] for r in v])
        regs = [("South Asia" if (move_afg_pak and r["iso3"] in ("AFG", "PAK")) else r["region"]) for r in v]
        rc, rn = dummies(regs, "region")
        ic, inn = dummies([r[income_key] for r in v], "income")
        cols = rc + ic + [np.array([r["dlog_fx_2016_2019"] for r in v]), np.array([r["dlog_cpi_2016_2019"] for r in v])]
        out = ols_r2(y, cols, rn + inn + ["dlog_fx", "dlog_cpi"])
        out["n_region_levels"] = len(rn) + 1
        out["n_income_levels"] = len(inn) + 1
        out["n_with_exposure_but_dropped_for_missing_region_income_fx_or_cpi"] = len(sub) - len(v)
        out["dropped_iso3"] = [r["iso3"] for r in sub if r not in v]
        return out
    a3 = dict(all=a3set(has_exp), importers=a3set(imp), bar_resid_sd=0.1, closing_r2=0.7)
    for k in ("all", "importers"):
        a3[k]["resid_sd_ge_0_1"] = bool(a3[k]["resid_sd_df_adjusted"] >= 0.1)
        a3[k]["r2_ge_0_7_design_closes"] = bool(a3[k]["r2"] >= 0.7)
    a3["sensitivity_income_FY20_column"] = dict(all=a3set(has_exp, "income_fy20"), importers=a3set(imp, "income_fy20"))
    a3["sensitivity_afghanistan_pakistan_in_south_asia"] = dict(all=a3set(has_exp, move_afg_pak=True), importers=a3set(imp, move_afg_pak=True))
    res["A3"] = a3

    # ---- 7. A4
    def a4corr(sub):
        v = [r for r in sub if not np.isnan(r["realised"])]
        a, b = [r["exposure"] for r in v], [r["realised"] for r in v]
        return dict(n=len(v), pearson=pear(a, b), spearman=spear(a, b), realised_dist=dist(b))

    def a4reg(sub, drop_low):
        v = [r for r in sub if not np.isnan(r["dp_real"]) and r["region"] and r["income"]]
        if drop_low:
            v = [r for r in v if r["n_nonzero_changes"] > 6]
        y = np.array([r["dp_real"] for r in v])
        x = np.array([r["exposure"] for r in v])
        rc, rn = dummies([r["region"] for r in v], "region")
        ic, inn = dummies([r["income"] for r in v], "income")
        o = ols_robust(y, x, rc + ic, rn + inn)
        o["n_dropped_for_six_or_fewer_nonzero_changes"] = (len([r for r in sub if not np.isnan(r["dp_real"]) and r["region"] and r["income"]]) - len(v)) if drop_low else 0
        return o
    a4 = dict(correlation_all=a4corr(has_exp), correlation_importers=a4corr(imp),
              regression_dlog_usd_pump_price_jan21_jun22_on_exposure=dict(
                  importers=a4reg(imp, False), all=a4reg(has_exp, False),
                  importers_dropping_six_or_fewer_nonzero_changes=a4reg(imp, True), all_dropping_six_or_fewer_nonzero_changes=a4reg(has_exp, True)),
              n_with_six_or_fewer_nonzero_changes_among_exposure_countries=sum(1 for r in has_exp if r["n_nonzero_changes"] <= 6),
              n_with_six_or_fewer_nonzero_changes_among_importers=sum(1 for r in imp if r["n_nonzero_changes"] <= 6),
              thresholds=dict(correlation=0.4, F=20))
    for k in ("correlation_all", "correlation_importers"):
        a4[k]["met_pearson"] = bool(a4[k]["pearson"] >= 0.4)
        a4[k]["met_spearman"] = bool(a4[k]["spearman"] >= 0.4)
    for k, v in a4["regression_dlog_usd_pump_price_jan21_jun22_on_exposure"].items():
        v["F_ge_20_hc1"] = bool(v["F_hc1"] >= 20)
        v["F_ge_20_hc3"] = bool(v["F_hc3"] >= 20)
    res["A4"] = a4

    # ---- 9. face validity
    def face(sub):
        s = sorted(sub, key=lambda r: r["exposure"])
        f = lambda r: dict(country=r["country"], iso3=r["iso3"], series=r["series_used"], exposure=round(r["exposure"], 3),
                           coarse=round(r["coarse"], 3) if not np.isnan(r["coarse"]) else None, dlog_usd_price=round(r["dp_full"], 3))
        return dict(lowest_10=[f(r) for r in s[:10]], highest_10=[f(r) for r in s[::-1][:10]])
    res["face_validity_importers"] = face(imp)

    # ---- csv
    cols = ["country", "iso3", "series_used", "grade", "exposure", "exposure_half1_feb16_jun17", "exposure_half2_jun17_oct18",
            "coarse_exposure_share_months_no_change", "n_pairs_dec15_dec19", "n_nonzero_changes_dec15_dec19", "exporter_flag",
            "fuel_exports_pct_merch_exports_mean_2015_2019", "region", "income_group_2019", "dlog_fx_2016_2019", "dlog_cpi_2016_2019",
            "realised_passthrough_jan21_jun22", "dlog_usd_price_oct18_minus_feb16", "dlog_usd_price_jun22_minus_jan21"]
    fmt = lambda v: "" if (isinstance(v, float) and np.isnan(v)) else (repr(round(v, 8)) if isinstance(v, float) else v)
    with open(OUT + "r76a_exposure_by_country.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in sorted(rows, key=lambda r: r["iso3"]):
            w.writerow([fmt(v) for v in [r["country"], r["iso3"], r["series_used"], r["grade"], r["exposure"], r["exp_h1"], r["exp_h2"],
                                         r["coarse"], r["n_pairs"], r["n_nonzero_changes"], r["exporter"], r["fuel_share_mean"], r["region"],
                                         r["income"], r["dlog_fx_2016_2019"], r["dlog_cpi_2016_2019"], r["realised"], r["dp_full"], r["dp_real"]]])
    sha = hashlib.sha256(open(OUT + "r76a_exposure_by_country.csv", "rb").read()).hexdigest()
    open(OUT + "r76a_exposure_by_country.sha256", "w").write(sha + "  r76a_exposure_by_country.csv\n")
    res["sha256_exposure_by_country_csv"] = sha

    def jd(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return str(o)

    def clean(o):
        if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
            return None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v) for v in o]
        return o
    json.dump(clean(res), open(OUT + "r76a_pass_through_exposure.json", "w"), indent=1, default=jd)
    print(json.dumps(clean({k: res[k] for k in ("counts", "exposure_distribution_all", "exposure_distribution_importers", "coarse_exposure", "importer_classification", "A1", "A2", "A3", "A4")}), indent=1, default=jd)[:20000])
    print("sha256", sha)


if __name__ == "__main__":
    main()
