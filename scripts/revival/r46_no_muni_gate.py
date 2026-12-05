#!/usr/bin/env python3
"""R46 gate check: Norwegian municipal zero-emission fleet design (PRE-PERIOD ONLY).

Purpose: size the noise and the pre-rule slope BEFORE any post-rule test is run.
It must not look at any relationship between post-2021 municipal outcomes and headroom.

Guard rails
-----------
* Municipal OUTCOME variables (own cars+vans, zero-emission cars+vans, share) are read only for
  years <= LAST_PRE_YEAR (2021) through `Outcomes.get`, which raises for later years.
* The only reads of outcome-year columns after 2021 are two narrow functions:
    - `identity_2022_vs_2023`: row-by-row string identity of the three fleet columns, 2022 vs 2023.
    - `count_reporting`: number of municipalities with a non-missing own-fleet denominator per year.
  Neither returns a value of any post-2021 outcome, only booleans and counts.
* Market (headroom) tables 07849 are read for 2018 only in the analysis (the dose is a 2018 quantity).

Inputs (read-only): /home/user/zdata/cvd_holder/no/..., /home/user/zdata/no_muni_fleet/...
Output: results/revival/r46_no_muni_gate.json
Run: python3 -I scripts/revival/r46_no_muni_gate.py
"""
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import statsmodels.api as sm

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "revival" / "r46_no_muni_gate.json"
OUTCOME_A = Path("/home/user/zdata/cvd_holder/no/ssb_13227_kommunale_nullutslipp_2015_2023/KostraKlimaogene0087.csv")
OUTCOME_B = Path("/home/user/zdata/cvd_holder/no/ssb_14725_kommunale_nullutslipp_2024_2025/SamfKostra01.csv")
FLEET = Path("/home/user/zdata/no_muni_fleet")
KLASS = FLEET / "klass_131"
LAST_PRE_YEAR = 2021
SEED = 45
N_PERM = 2000

V_FLEET = "Person- og varebiler kommunen selv eier (antall)"
V_ZE_A = "Nullutslippsperson- og varebiler kommunen selv eier (antall)"
V_ZE_B = "Nullutslippskjøretøy kommunen selv eier (antall)"
V_SHARE = ("Andel nullutslippskjøretøy av totalt antall person- og varebiler "
           "kommunen eier (prosent)")
MISSING = {"", ".", "..", "-"}


def sha256(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()


def num(s):
    s = s.strip()
    if s in MISSING:
        return None
    return float(s.replace(",", ".").replace(" ", ""))


# ---------------------------------------------------------------- outcome reader (guarded)
class Outcomes:
    """Holds municipal outcome values for years <= LAST_PRE_YEAR only."""

    def __init__(self, path):
        with open(path, encoding="latin-1", newline="") as f:
            rows = list(csv.reader(f))
        header = rows[0]
        self._idx = {}
        for j, h in enumerate(header[1:], start=1):
            m = re.match(r"^(.*) (\d{4})$", h)
            if not m:
                continue
            var, yr = m.group(1), int(m.group(2))
            if yr <= LAST_PRE_YEAR and var in (V_FLEET, V_ZE_A, V_SHARE):
                self._idx[(var, yr)] = j  # later-year columns are never indexed
        self._data = {}
        self.names = {}
        for r in rows[1:]:
            m = re.match(r"^(\d{4}) (.*)$", r[0])
            if not m:
                continue  # aggregates (country, counties)
            code = m.group(1)
            self.names[code] = m.group(2).strip()
            self._data[code] = {k: num(r[j]) for k, j in self._idx.items()}

    def get(self, code, var, year):
        if year > LAST_PRE_YEAR:
            raise ValueError(f"refusing to read outcome year {year} > {LAST_PRE_YEAR}")
        return self._data[code][(var, year)]

    def codes(self):
        return list(self._data)


def identity_2022_vs_2023(path):
    """Row identity of the three fleet columns, 2022 vs 2023 (all rows incl. aggregates).
    Returns counts only."""
    with open(path, encoding="latin-1", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    res = {}
    for var in (V_FLEET, V_ZE_A, V_SHARE):
        j22, j23 = header.index(f"{var} 2022"), header.index(f"{var} 2023")
        same = [r[j22] == r[j23] for r in rows[1:]]
        res[var] = {"rows": len(same), "identical_rows": int(sum(same)),
                    "all_identical": bool(all(same))}
    # a row is "identical" if all three columns are identical
    cols = [(header.index(f"{v} 2022"), header.index(f"{v} 2023")) for v in (V_FLEET, V_ZE_A, V_SHARE)]
    all3 = [all(r[a] == r[b] for a, b in cols) for r in rows[1:]]
    res["all_three_columns"] = {"rows": len(all3), "identical_rows": int(sum(all3)),
                                "all_identical": bool(all(all3))}
    return res


def count_reporting(path_a, path_b):
    """Number of municipality rows (4-digit codes) with a non-missing own-fleet denominator, per year.
    `with_denominator_klass` counts only codes that exist in the KLASS 131 structure of the table
    (2020 structure for table 13227, 2024 structure for 14725); the other rows are Svalbard (2111)."""
    out = {}
    for path, years, struct in ((path_a, range(2015, 2024), 2020), (path_b, range(2024, 2026), 2024)):
        valid = set(klass_codes(struct))
        with open(path, encoding="latin-1", newline="") as f:
            rows = list(csv.reader(f))
        header = rows[0]
        muni = [r for r in rows[1:] if re.match(r"^\d{4} ", r[0])]
        for y in years:
            j = header.index(f"{V_FLEET} {y}")
            have = [r for r in muni if num(r[j]) is not None]
            out[str(y)] = {"municipality_rows_in_file": len(muni),
                           "with_denominator": len(have),
                           "with_denominator_klass": int(sum(r[0][:4] in valid for r in have)),
                           "klass_municipalities_in_structure": len(valid),
                           "klass_codes_without_denominator": sorted(c for c in valid if c not in {r[0][:4] for r in have})}
    return out


# ---------------------------------------------------------------- KLASS crosswalks
def klass_codes(year):
    d = json.load(open(KLASS / f"at{year}.json"))
    return sorted(c["code"] for c in d["codes"] if c["code"] != "9999")


def klass_table(i):
    return json.load(open(KLASS / f"ct{i}.json"))["correspondenceMaps"]


def succ(code, ms):
    """Successors of `code` in the newer version, given a change table (newer source, older target).
    Codes absent from the table are treated as unchanged."""
    s = {m["sourceCode"] for m in ms if m["targetCode"] == code}
    return s if s else {code}


def pred(code, ms):
    """Predecessors of newer-version `code` in the older version."""
    s = {m["targetCode"] for m in ms if m["sourceCode"] == code}
    return s if s else {code}


def crosswalk_2020_to_2024():
    c20, c24 = klass_codes(2020), klass_codes(2024)
    tabs = [klass_table(i) for i in (1012, 1013, 2490)]  # 2022->2020, 2023->2022, 2024->2023
    m = {}
    for c in c20:
        s = {c}
        for ms in tabs:
            n = set()
            for x in s:
                n |= succ(x, ms)
            s = n
        m[c] = s
    assert all(t in c24 for v in m.values() for t in v)
    preds = defaultdict(set)
    for c, v in m.items():
        for t in v:
            preds[t].add(c)
    one = [c for c, v in m.items() if len(v) == 1 and len(preds[next(iter(v))]) == 1]
    same = [c for c in one if m[c] == {c}]
    changed = [c for c in one if m[c] != {c}]
    non = {c: sorted(m[c]) for c in m if c not in one}
    # boundary adjustments recorded in the KLASS version-2024 change log (text, not in tables)
    boundary = {"1108": "Sandnes (border with 1130 Strand)", "1130": "Strand (border with 1108 Sandnes)",
                "1825": "Grane (border with 1826 Hattfjelldal)", "1826": "Hattfjelldal (border with 1825 Grane)"}
    return {
        "n_2020_municipalities": len(c20), "n_2024_municipalities": len(c24),
        "one_to_one_by_territory_n": len(one),
        "one_to_one_same_code_n": len(same),
        "one_to_one_code_changed_n": len(changed),
        "code_changed_note": "county reorganisation: Viken 30xx -> 31/32/33xx, Vestfold og Telemark 38xx -> 39/40xx, "
                             "Troms og Finnmark 54xx -> 55/56xx",
        "not_one_to_one": non,
        "not_one_to_one_note": "1507 Aalesund (2020 structure, incl. former Haram) -> 1508 Aalesund + 1580 Haram (re-split 2024-01-01)",
        "one_to_one_with_boundary_adjustment_in_2024": boundary,
        "method": "KLASS 131 change tables 1012 (2022-2020), 1013 (2023-2022), 2490 (2024-2023), composed; codes absent from a "
                  "change table treated as unchanged; boundary adjustments appear only in the KLASS change-log text",
    }, m


def components_2018(code20):
    """2018-structure codes whose union forms 2020-structure municipality `code20` (None if a component is split)."""
    t1008, t545 = klass_table(1008), klass_table(545)
    comp19 = pred(code20, t1008)           # 2020 -> 2019
    comp18 = set()
    for d in comp19:
        comp18 |= pred(d, t545)            # 2019 -> 2018
    return comp18


def split_sources_2019_to_2020():
    """2019 codes that feed more than one 2020 municipality (cannot be allocated)."""
    t1008 = klass_table(1008)
    feeds = defaultdict(set)
    for m in t1008:
        feeds[m["targetCode"]].add(m["sourceCode"])
    return {k for k, v in feeds.items() if len(v) > 1}


# ---------------------------------------------------------------- headroom (market stock, 2018)
def read_stock_2018(kjoring_filter=None):
    """Return {2018 code: (total cars+vans, electric cars+vans)} from table 07849, year 2018.
    kjoring_filter: None = all 7 'type kjoring', or a string e.g. 'Egentransport'."""
    p = FLEET / "07849" / "07849_2018.csv"
    with open(p, encoding="latin-1", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0][3].startswith("Personbiler") and rows[0][4].startswith("Varebiler"), rows[0]
    tot, el = defaultdict(float), defaultdict(float)
    for r in rows[1:]:
        code = r[0].split()[0]
        if not re.match(r"^\d{4}$", code):
            continue
        if kjoring_filter and r[1] != kjoring_filter:
            continue
        v = sum(x for x in (num(r[3]), num(r[4])) if x is not None)
        tot[code] += v
        if r[2] == "El.":
            el[code] += v
    return {c: (tot[c], el[c]) for c in tot}


def dose_2020_units(kjoring_filter=None):
    stock = read_stock_2018(kjoring_filter)
    splitters = split_sources_2019_to_2020()
    t545 = klass_table(545)
    # 2019 codes that are split sources -> their 2018 components
    split18 = set()
    for d in splitters:
        split18 |= pred(d, t545)
    dose, share_ze, excluded = {}, {}, {}
    for c in klass_codes(2020):
        comp = components_2018(c)
        if comp & split18:
            excluded[c] = "component 2018 unit split across two 2020 municipalities: " + ",".join(sorted(comp & split18))
            continue
        missing = [x for x in comp if x not in stock]
        if missing:
            excluded[c] = "component not in table 07849 2018: " + ",".join(missing)
            continue
        t = sum(stock[x][0] for x in comp)
        e = sum(stock[x][1] for x in comp)
        if t <= 0:
            excluded[c] = "zero stock"
            continue
        share_ze[c] = 100.0 * e / t
        dose[c] = 100.0 - share_ze[c]
    return dose, share_ze, excluded


# ---------------------------------------------------------------- statistics helpers
def wmean(x, w):
    return float(np.sum(w * x) / np.sum(w))


def wsd(x, w):
    m = wmean(x, w)
    return float(np.sqrt(np.sum(w * (x - m) ** 2) / np.sum(w)))


def pct(x, qs=(10, 50, 90)):
    return {f"p{q}": float(np.percentile(x, q)) for q in qs}


def wls_slope(y, x, w):
    xb, yb = wmean(x, w), wmean(y, w)
    return float(np.sum(w * (x - xb) * (y - yb)) / np.sum(w * (x - xb) ** 2))


def main():
    out = {"script": "scripts/revival/r46_no_muni_gate.py", "pre_period_only": True,
           "last_pre_outcome_year": LAST_PRE_YEAR, "seed": SEED, "n_perm": N_PERM,
           "inputs_sha256": {str(p): sha256(p) for p in (OUTCOME_A, OUTCOME_B,
                                                         FLEET / "07849" / "07849_2018.csv")}}

    # ---- (b) definitions and reporting counts (counts only for post-2021)
    out["b_reporting_municipalities_by_year"] = count_reporting(OUTCOME_A, OUTCOME_B)
    out["b_identity_2022_vs_2023_13227"] = identity_2022_vs_2023(OUTCOME_A)

    oc = Outcomes(OUTCOME_A)
    codes20 = set(klass_codes(2020))
    muni = [c for c in oc.codes() if c in codes20]
    out["b_municipalities_in_2020_structure"] = len(muni)

    def fleet(c, y):
        return oc.get(c, V_FLEET, y)

    def ze(c, y):
        return oc.get(c, V_ZE_A, y)

    def share(c, y):
        f, z = fleet(c, y), ze(c, y)
        if f is None or z is None or f <= 0:
            return None
        return 100.0 * z / f

    # consistency of computed share with SSB's own share column (pre-period only)
    diffs, share_present_counts_missing = [], 0
    for y in range(2015, LAST_PRE_YEAR + 1):
        for c in muni:
            s_ssb = oc.get(c, V_SHARE, y)
            s_me = share(c, y)
            if s_me is not None and s_ssb is not None:
                diffs.append(abs(s_me - s_ssb))
            if s_me is None and s_ssb is not None:
                share_present_counts_missing += 1
    out["b_share_consistency_pre_period"] = {
        "max_abs_diff_computed_vs_ssb_share_pp": float(max(diffs)) if diffs else None,
        "n_cells_compared": len(diffs),
        "n_cells_ssb_share_present_but_counts_missing_or_zero_fleet": share_present_counts_missing}

    # fleet-size distribution in 2021 (owned cars+vans)
    f21 = np.array([fleet(c, 2021) for c in muni if fleet(c, 2021) is not None])
    out["b_fleet_size_2021"] = {"n": int(len(f21)), **pct(f21), "mean": float(f21.mean()),
                                "min": float(f21.min()), "max": float(f21.max()),
                                "share_lt_10": float(np.mean(f21 < 10)), "n_lt_10": int(np.sum(f21 < 10)),
                                "share_lt_20": float(np.mean(f21 < 20)),
                                "n_zero": int(np.sum(f21 == 0))}
    f18 = np.array([fleet(c, 2018) for c in muni if fleet(c, 2018) is not None])
    out["b_fleet_size_2018"] = {"n": int(len(f18)), **pct(f18), "share_lt_10": float(np.mean(f18 < 10))}
    # national pre-period shares (pooled), 2015/2018/2021
    pooled = {}
    for y in (2015, 2018, 2021):
        cs = [c for c in muni if fleet(c, y) is not None and ze(c, y) is not None]
        pooled[str(y)] = {"n_municipalities": len(cs), "fleet_total": float(sum(fleet(c, y) for c in cs)),
                          "ze_total": float(sum(ze(c, y) for c in cs)),
                          "pooled_share_pct": 100.0 * sum(ze(c, y) for c in cs) / sum(fleet(c, y) for c in cs)}
    out["b_pooled_ze_share_pre_period"] = pooled

    # ---- (c) crosswalk 2020 -> 2024
    cw, _ = crosswalk_2020_to_2024()
    out["c_crosswalk_2020_to_2024"] = cw

    # ---- (e)(i) noise of changes
    def change_stats(y0, y1):
        cs = [c for c in muni if share(c, y0) is not None and share(c, y1) is not None]
        d = np.array([share(c, y1) - share(c, y0) for c in cs])
        w = np.array([fleet(c, y0) for c in cs])
        return {"years": f"{y0}->{y1}", "n": len(cs), "mean_change_pp_unweighted": float(d.mean()),
                "sd_change_pp_unweighted": float(d.std(ddof=1)),
                "mean_change_pp_weighted_by_start_fleet": wmean(d, w),
                "sd_change_pp_weighted_by_start_fleet": wsd(d, w),
                "weights": "owned cars+vans in the start year"}
    out["e_i_sd_of_change_in_share"] = [change_stats(2015, 2018), change_stats(2018, 2021)]

    # ---- (e)(ii) dose
    dose, ze_share_stock, excl = dose_2020_units()
    out["e_ii_dose_construction"] = {
        "definition": "dose_i = 100 - zero-emission share (%) of the local stock of passenger cars + vans in 2018; "
                      "zero-emission = fuel 'El.' in SSB table 07849 (hydrogen not separable; plug-in hybrids not included); "
                      "all 7 'type kjoring' categories; 2018-structure units summed into 2020-structure municipalities via KLASS 131",
        "n_2020_municipalities_with_dose": len(dose), "n_excluded": len(excl), "excluded": excl}
    d_all = np.array(list(dose.values()))
    ids_dose = [c for c in muni if c in dose]
    wd = np.array([fleet(c, 2018) if fleet(c, 2018) is not None else np.nan for c in ids_dose])
    d_in = np.array([dose[c] for c in ids_dose])
    ok = ~np.isnan(wd) & (wd > 0)
    out["e_ii_dose_stats"] = {
        "n": int(len(d_all)), "mean": float(d_all.mean()), "sd": float(d_all.std(ddof=1)),
        "p10": float(np.percentile(d_all, 10)), "p90": float(np.percentile(d_all, 90)),
        "min": float(d_all.min()), "max": float(d_all.max()),
        "mean_weighted_by_2018_municipal_fleet": wmean(d_in[ok], wd[ok]),
        "sd_weighted_by_2018_municipal_fleet": wsd(d_in[ok], wd[ok]),
        "ze_share_of_stock_2018_mean_pct": float((100 - d_all).mean())}

    # ---- (e)(iii) placebo regression 2018 -> 2021
    def placebo(dose_map, label):
        rows = []
        for c in muni:
            if c not in dose_map:
                continue
            s18, s21, f18_ = share(c, 2018), share(c, 2021), fleet(c, 2018)
            if s18 is None or s21 is None or not f18_ or f18_ <= 0:
                continue
            rows.append((c, s21 - s18, dose_map[c], f18_, c[:2]))
        y = np.array([r[1] for r in rows])
        x = np.array([r[2] for r in rows])
        w = np.array([r[3] for r in rows])
        grp = np.array([r[4] for r in rows])
        X = sm.add_constant(x)
        m_w = sm.WLS(y, X, weights=w)
        r_hc1 = m_w.fit(cov_type="HC1")
        gid = np.unique(grp, return_inverse=True)[1]
        r_cl = m_w.fit(cov_type="cluster", cov_kwds={"groups": gid})
        r_un = sm.OLS(y, X).fit(cov_type="HC1")
        # permutation of dose across municipalities
        rng = np.random.default_rng(SEED)
        coefs = np.empty(N_PERM)
        for k in range(N_PERM):
            coefs[k] = wls_slope(y, rng.permutation(x), w)
        obs = float(r_hc1.params[1])
        return {
            "label": label, "n": int(len(y)), "n_clusters_county2020": int(len(np.unique(grp))),
            "dependent_variable": "share_2021 - share_2018 (percentage points), municipal fleet",
            "regressor": "dose (pp)", "weights": "owned cars+vans 2018",
            "coef": obs, "se_hc1": float(r_hc1.bse[1]), "se_cluster_county2020": float(r_cl.bse[1]),
            "t_hc1": float(r_hc1.tvalues[1]), "t_cluster": float(r_cl.tvalues[1]),
            "intercept": float(r_hc1.params[0]),
            "sensitivity_unweighted_coef": float(r_un.params[1]), "sensitivity_unweighted_se_hc1": float(r_un.bse[1]),
            "outcome_mean_change_pp_weighted": wmean(y, w), "dose_sd_in_sample": float(x.std(ddof=1)),
            "permutation": {
                "n_perm": N_PERM, "seed": SEED,
                "coef_p2.5": float(np.percentile(coefs, 2.5)), "coef_p97.5": float(np.percentile(coefs, 97.5)),
                "coef_sd": float(coefs.std(ddof=1)),
                "two_sided_p_of_observed": float(np.mean(np.abs(coefs) >= abs(obs)))},
            "note": "county2020 = first two digits of the 2020-structure municipal code"}
    out["e_iii_placebo_2018_to_2021"] = placebo(dose, "main: all vehicle-use types")
    dose_eg, _, _ = dose_2020_units("Egentransport")
    out["e_iii_placebo_2018_to_2021_egentransport_dose"] = placebo(dose_eg, "sensitivity: dose from 'Egentransport' only")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("wrote", OUT)


if __name__ == "__main__":
    sys.exit(main())
