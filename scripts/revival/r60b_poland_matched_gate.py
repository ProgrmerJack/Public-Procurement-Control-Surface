"""R60b Poland: across-plant design with comparison stations matched on starting level -- THE GATE of
results/revival/R60_POLAND_WASTEWATER_PLAN.md, section "R60b" (specified 2026-12-05 before running).

Run:  python3 -I scripts/revival/r60b_poland_matched_gate.py       (the first script's caches in /tmp/r60_cache are reused when present)
Outputs: results/revival/r60b_poland_matched_gate.json   (notes: research_notes/Poland wastewater gate/notes.md, section "R60b gate run")

ABSOLUTE RULE (unchanged): no water-quality value dated at or after a station's cut-off year is read into any statistic.
Implementation: everything is built on the first script's loader (r60_poland_wastewater_gate.load_results), which computes cut-offs from the
plant and station files BEFORE any result file is opened and, for every row dated at or after the station's cut-off, records presence only
(never parses value, flag or limit); kept rows are asserted to be before the cut-off.  Here every value used goes through val(), which asserts
(year < station's load cut-off) at the moment of use, and the whole station-year table is asserted once more.  The only things taken from
years at or after a cut-off are presence flags (the "after" year of a main pair, bar 2).  If the gate passes the estimate is NOT run.

Reading of eligibility: "B" of the first gate (the nearest station that also has the needed pair of years) is the single reading used here.
The script is new; the first script and its JSON are imported / read, not edited.
Everything read is untrusted data: python3 -I, readers only.
"""
import sys, os, json, math, time, collections
import numpy as np

REPO = "/home/user/Public-Procurement-Control-Surface"
sys.path.insert(0, f"{REPO}/scripts/revival")        # needed because -I removes the script directory from sys.path
import r60_poland_wastewater_gate as G1               # noqa: E402

OUT = f"{REPO}/results/revival/r60b_poland_matched_gate.json"
FIRST_JSON = f"{REPO}/results/revival/r60_poland_wastewater_gate.json"
SEED = 45
NPERM = 1000
CALIPER = 0.25          # pool standard deviations
CALIPER_SENS = 0.5
PARS = ("NH4", "BOD5", "TP")
log = G1.log


# ---------------------------------------------------------------------------------------------------------------- set-up (as in the first gate)
def setup():
    ev, anyp, st, plant_side, expo, Ginfo = G1.build_geography()
    st = st.reset_index(drop=True)
    cut = dict(zip(st.ppk, st.load_cut))
    K, pres, cnt, units, rows_year = G1.load_results(cut)
    SY, sinfo = G1.station_year_means(K, pres, cnt)
    pidx = {p: j for j, p in enumerate(st.ppk)}
    PRES = {p: collections.defaultdict(set) for p in PARS}
    for (ppk, par, y), n in pres.items():
        PRES[par][ppk].add(y)
    PRES = {p: {k: sorted(v) for k, v in d.items()} for p, d in PRES.items()}
    YB = {p: {} for p in PARS}
    for r in SY.itertuples():
        YB[r.par][(r.ppk, r.year)] = r.ybar
    # the absolute rule on the station-year table all statistics are computed from
    assert all(y < cut[ppk] for p in PARS for (ppk, y) in YB[p]), "a station-year at or after a cut-off is in the table"
    has_nh4 = np.array([p in PRES["NH4"] for p in st.ppk])
    st["has_nh4"] = has_nh4
    # comparison pool: identical to the first gate (P0..P6 chain)
    m = has_nh4 & st.keep_loc.values & st.snapped.values & ~st.down50.values & ~st.same_works_plant.values & ~st.near_unplaced_event.values
    pool_by_voiv = collections.defaultdict(list)
    for j in np.flatnonzero(m):
        pool_by_voiv[st.voiv.iloc[j]].append(st.ppk.iloc[j])
    pool_set = set(st.ppk[m])
    elig = (st.snapped & ~st.shared & st.has_nh4 & st.keep_loc).values
    evs = ev[ev.snapped].reset_index(drop=True)
    cand = {}
    for e in evs.itertuples():
        ds, us = [], []
        for j, (side, d) in plant_side[e.plant_id].items():
            if not elig[j]:
                continue
            if side == "down":
                ds.append((d, st.ppk.iloc[j]))
            elif side == "up":
                us.append((d, st.ppk.iloc[j]))
        cand[e.plant_id] = (sorted(ds), sorted(us))
    return dict(ev=ev, evs=evs, st=st, cut=cut, PRES=PRES, YB=YB, pidx=pidx, pool_by_voiv=pool_by_voiv, pool_set=pool_set, cand=cand,
                Ginfo=Ginfo, sinfo=sinfo, kept_rows=int(len(K)), kept_by_par={p: int(v) for p, v in K.groupby("par").size().items()})


class Ctx:
    def __init__(self, S):
        self.__dict__.update(S)

    def val(self, par, ppk, y):
        """the only way a water-quality value enters a statistic; asserts the absolute rule at the moment of use"""
        assert y < self.cut[ppk], f"value at or after the cut-off requested: {ppk} {y} cut {self.cut[ppk]}"
        return self.YB[par].get((ppk, y), float("nan"))

    def usable(self, par, ppk, pair):
        return pair is not None and (ppk, pair[0]) in self.YB[par] and (ppk, pair[1]) in self.YB[par]

    def placebo_pair(self, ppk, F):
        ys = [y for y in self.PRES["NH4"].get(ppk, []) if y < F]
        return (ys[-2], ys[-1]) if len(ys) >= 2 else None

    def main_pair(self, ppk, F, L):
        ys = self.PRES["NH4"].get(ppk, [])
        b = [y for y in ys if y < F]
        a = [y for y in ys if y > L]
        return (max(b), min(a)) if b and a else None

    def choose_B(self, cands, needf):
        """reading B: the nearest eligible station that has the pair asked for"""
        for d, ppk in cands:
            p = needf(ppk)
            if p is not None:
                return ppk, p
        return None


# ---------------------------------------------------------------------------------------------------------------- units and strata
def placebo_units(C):
    """event units: one downstream station per event plant (reading B), plants with first year 2021-2024, two-year placebo pair of NH4"""
    gate = C.evs[(C.evs.first_year >= 2021) & (C.evs.first_year <= 2024)]
    diag = collections.Counter()
    units = []
    for e in gate.itertuples():
        F = int(e.first_year)
        cd, cu = C.cand[e.plant_id]
        diag["gate_events_placed_on_network"] += 1
        diag["with_eligible_downstream_station"] += bool(cd)
        needf = lambda ppk, F=F: (C.placebo_pair(ppk, F) if C.usable("NH4", ppk, C.placebo_pair(ppk, F)) else None)
        D = C.choose_B(cd, needf)
        if D is None:
            continue
        ppk, pair = D
        assert pair[1] < F and pair[1] < C.cut[ppk] and C.cut[ppk] == F, "placebo year at or after a cut-off"
        units.append(dict(plant=e.plant_id, first_year=F, ppk=ppk, pair=pair, voiv=C.st.voiv.iloc[C.pidx[ppk]]))
    diag["event_units_with_placebo_pair_reading_B"] = len(units)
    diag["units_sharing_a_station_with_another_plant"] = len(units) - len({u["ppk"] for u in units})
    return units, dict(diag)


def pool_sd_by_year(C):
    """SD (ddof=1) of the NH4 log level across the whole comparison pool, within each year: caliper unit for a pair whose first year is that year"""
    sd, n = {}, {}
    for y in range(2016, 2025):
        v = [C.val("NH4", q, y) for q in C.pool_set if (q, y) in C.YB["NH4"] and y < C.cut[q]]
        if len(v) >= 2:
            sd[y], n[y] = float(np.std(v, ddof=1)), len(v)
    return sd, n


def build_strata(C, units, outcome):
    """strata[(voiv, y1, y2)]: units = event units followed by pool stations of the voivodeship with NH4 in both years; arrays: isev, lev (NH4 at y1,
    the matched variable), d (outcome change; units lacking the outcome are dropped), X (levels at y1 of the three parameters for balance)."""
    keys = collections.OrderedDict()
    for u in units:
        keys.setdefault((u["voiv"], u["pair"][0], u["pair"][1]), []).append(u)
    strata = {}
    for key in sorted(keys):
        v, y1, y2 = key
        rows = []
        for u in keys[key]:
            q = u["ppk"]
            d = C.val(outcome, q, y2) - C.val(outcome, q, y1)
            rows.append((True, q, u["plant"], d))
        for q in C.pool_by_voiv.get(v, ()):
            if C.usable("NH4", q, (y1, y2)):
                d = C.val(outcome, q, y2) - C.val(outcome, q, y1)
                rows.append((False, q, None, d))
        rows = [r for r in rows if not np.isnan(r[3])]
        isev = np.array([r[0] for r in rows], bool)
        ppks = [r[1] for r in rows]
        strata[key] = dict(isev=isev, ppk=ppks, plant=[r[2] for r in rows], d=np.array([r[3] for r in rows], float),
                           lev=np.array([C.val("NH4", q, y1) for q in ppks], float),
                           X={p: np.array([C.val(p, q, y1) for q in ppks], float) for p in PARS})
    return strata


def match_matrix(lev, tol):
    M = np.abs(lev[:, None] - lev[None, :]) <= tol
    np.fill_diagonal(M, False)
    return M


def observed(strata, sdy, mult):
    """matching of the real event units; returns the statistic and the matched sets"""
    tot, nm = 0.0, 0
    per_event = []          # (key, row index, n matches, own change, matched mean change)
    sets = {}
    for key in sorted(strata):
        s = strata[key]
        tol = mult * sdy[key[1]]
        M = match_matrix(s["lev"], tol)
        T = ~s["isev"]
        sets[key] = M & T[None, :]
        cnt = (M & T[None, :]).sum(1)
        for i in np.flatnonzero(s["isev"]):
            c = int(cnt[i])
            if c > 0:
                mm = float(s["d"][sets[key][i]].mean())
                per_event.append((key, int(i), c, float(s["d"][i]), mm))
                tot += s["d"][i] - mm
                nm += 1
            else:
                per_event.append((key, int(i), 0, float(s["d"][i]), None))
    n_events = int(sum(s["isev"].sum() for s in strata.values()))
    est = tot / nm if nm else float("nan")
    return dict(N_event_units=n_events, N_matched=nm, estimate=float(est)), per_event, sets


def permute(strata, sdy, mult, seed=SEED, nperm=NPERM):
    """1,000 permutations of event status among all units (event units and pool stations) within voivodeship x year pair; the number of event
    units per stratum fixed; re-matching in each draw (same caliper, in pool SD of the first year of the pair); statistic = mean over the
    (pseudo-)event units that keep a match of own change minus the mean change of their matches."""
    rng = np.random.default_rng(seed)
    tot = np.zeros(nperm)
    nm = np.zeros(nperm)
    for key in sorted(strata):
        s = strata[key]
        n, nE = len(s["d"]), int(s["isev"].sum())
        if nE == 0 or nE == n:
            continue
        M = match_matrix(s["lev"], mult * sdy[key[1]]).astype(np.float64)
        d = s["d"]
        R = rng.random((nperm, n))
        sel = np.argsort(np.argsort(R, axis=1), axis=1) < nE          # nE units drawn as "events"
        T = (~sel).astype(np.float64)
        cnt = T @ M.T                                                 # (draw, unit): number of matches among the pseudo-comparisons
        sm = (T * d[None, :]) @ M.T
        valid = sel & (cnt > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            contrib = np.where(valid, d[None, :] - sm / np.where(cnt > 0, cnt, 1), 0.0)
        tot += contrib.sum(1)
        nm += valid.sum(1)
    ok = nm > 0
    stat = np.where(ok, tot / np.where(ok, nm, 1), np.nan)
    lo, hi = np.nanpercentile(stat, [2.5, 97.5])
    return dict(interval_2_5=float(lo), interval_97_5=float(hi), centre=float((lo + hi) / 2), half_width=float((hi - lo) / 2),
                permutation_mean=float(np.nanmean(stat)), permutation_sd=float(np.nanstd(stat)),
                draws_with_no_matched_event=int((~ok).sum()), mean_matched_events_per_draw=float(nm.mean()))


def summarise_matches(per_event):
    cnts = np.array([c for (_, _, c, _, _) in per_event])
    bins = collections.OrderedDict([("0", int((cnts == 0).sum())), ("1", int((cnts == 1).sum())), ("2", int((cnts == 2).sum())),
                                    ("3-4", int(((cnts >= 3) & (cnts <= 4)).sum())), ("5-9", int(((cnts >= 5) & (cnts <= 9)).sum())),
                                    ("10-19", int(((cnts >= 10) & (cnts <= 19)).sum())), ("20+", int((cnts >= 20).sum()))])
    m = cnts[cnts > 0]
    return dict(event_units=int(len(cnts)), with_at_least_one_match=int((cnts > 0).sum()),
                matched_share=float((cnts > 0).mean()) if len(cnts) else None, units_without_match=int((cnts == 0).sum()),
                number_of_matches_bins=dict(bins), matches_per_matched_unit=dict(min=int(m.min()), median=float(np.median(m)), mean=float(m.mean()), max=int(m.max())) if len(m) else None,
                matches_exact_distribution={str(k): int(v) for k, v in sorted(collections.Counter(cnts.tolist()).items())})


def balance(strata, sets, sdy, per_event, var, y1_sd_alt=True):
    """standardised difference (event minus matched comparison, match-weighted: each event unit counts once, its comparison value is the mean over its
    matches) of the log level of `var` in the first year of the pair, over matched event units that have the variable (and at least one match that has it).
    Denominator (primary): pooled within-stratum SD of the variable over all event units and pool stations of the strata that contain a matched event
    (the convention of the first gate's balance bar).  Alternative denominator: event-weighted mean over matched events of the pool SD of the variable
    in the first year of the pair (across the whole pool)."""
    diffs, strata_used = [], set()
    for (key, i, c, own, mm) in per_event:
        if c == 0:
            continue
        s = strata[key]
        x = s["X"][var]
        if np.isnan(x[i]):
            continue
        mx = x[sets[key][i]]
        mx = mx[~np.isnan(mx)]
        if len(mx) == 0:
            continue
        diffs.append(float(x[i] - mx.mean()))
        strata_used.add(key)
    if not diffs:
        return dict(N=0)
    ss, df = 0.0, 0
    for key in strata_used:
        x = strata[key]["X"][var]
        x = x[~np.isnan(x)]
        ss += float(((x - x.mean()) ** 2).sum())
        df += len(x) - 1
    sd = math.sqrt(ss / df)
    out = dict(N_matched_event_units_with_variable=len(diffs), mean_difference_log_units=float(np.mean(diffs)), pooled_within_stratum_sd=float(sd),
               standardised_difference=float(np.mean(diffs) / sd))
    return out


def alt_sd(C, per_event, var):
    """event-weighted mean of the pool SD (whole pool, first year of the pair) of `var` over matched events"""
    cache, w = {}, []
    for (key, i, c, own, mm) in per_event:
        if c == 0:
            continue
        y1 = key[1]
        if y1 not in cache:
            v = [C.val(var, q, y1) for q in C.pool_set if (q, y1) in C.YB[var] and y1 < C.cut[q]]
            cache[y1] = float(np.std(v, ddof=1)) if len(v) > 1 else float("nan")
        w.append(cache[y1])
    return float(np.nanmean(w)) if w else float("nan")


def premat_smd(strata):
    """information: balance of the matched variable BEFORE matching (event units vs all pool stations of their stratum; first gate's convention)"""
    num_, n, ss, df = 0.0, 0, 0.0, 0
    for key, s in strata.items():
        E, Cc = s["lev"][s["isev"]], s["lev"][~s["isev"]]
        if len(E) == 0 or len(Cc) == 0:
            continue
        num_ += float(E.sum() - len(E) * Cc.mean())
        n += len(E)
        a = s["lev"]
        ss += float(((a - a.mean()) ** 2).sum())
        df += len(a) - 1
    return dict(N_events=n, standardised_difference=float(num_ / n / math.sqrt(ss / df))) if n else dict(N_events=0)


def full_run(C, units, sdy, mult, outcome="NH4", with_balance=True):
    strata = build_strata(C, units, outcome)
    obs, per_event, sets = observed(strata, sdy, mult)
    res = dict(caliper_in_pool_sd=mult, outcome=outcome, units_in_strata_events=int(sum(s["isev"].sum() for s in strata.values())),
               units_in_strata_pool_stations=int(sum((~s["isev"]).sum() for s in strata.values())), n_strata=len(strata))
    res.update(obs)
    if obs["N_matched"] > 0:
        perm = permute(strata, sdy, mult)
        res.update(perm)
        res["estimate_inside_interval"] = bool(perm["interval_2_5"] <= obs["estimate"] <= perm["interval_97_5"])
    res["matching"] = summarise_matches(per_event)
    if with_balance:
        res["balance_after_matching"] = {v: balance(strata, sets, sdy, per_event, v) for v in PARS}
        for v in PARS:
            b = res["balance_after_matching"][v]
            if b.get("N", 1) != 0:
                a = alt_sd(C, per_event, v)
                b["alt_denominator_pool_sd_first_year"] = a
                b["alt_standardised_difference"] = float(b["mean_difference_log_units"] / a)
        res["balance_before_matching_NH4_level"] = premat_smd(strata)
    return res, strata, per_event, sets


# ---------------------------------------------------------------------------------------------------------------- sample (bar 2)
def sample_bar(C, sdy_fn, mult):
    """events (first years 2018-2024, placed on the network) with a main pair (reading B: nearest eligible downstream station having a result year before
    the first year and one after the last year, by presence) and >= 1 pool station of the same voivodeship with the same main pair (presence of both
    years) whose pre-year NH4 level (before its cut-off) lies within the caliper of the event station's pre-year level.  The after-year: presence only."""
    c = collections.Counter()
    by_year = {}
    for e in C.evs.itertuples():
        F, L = int(e.first_year), int(e.last_year)
        cd, cu = C.cand[e.plant_id]
        D = C.choose_B(cd, lambda ppk, F=F, L=L: C.main_pair(ppk, F, L))
        row = by_year.setdefault(F, collections.Counter())
        row["events_placed"] += 1
        c["events_placed_on_network"] += 1
        if D is None:
            continue
        ppk, (y1, y2) = D
        c["events_with_main_pair"] += 1
        row["with_main_pair"] += 1
        assert y1 < F and y1 < C.cut[ppk], "pre-year at or after the cut-off"
        lev = C.val("NH4", ppk, y1)
        if np.isnan(lev):
            c["main_pair_but_no_usable_pre_year_level"] += 1
            continue
        sd = sdy_fn(y1)
        v = C.st.voiv.iloc[C.pidx[ppk]]
        found = False
        for q in C.pool_by_voiv.get(v, ()):
            ys = C.PRES["NH4"].get(q, [])
            if y1 in ys and y2 in ys and y1 < C.cut[q]:                # y2: presence only
                lq = C.val("NH4", q, y1)
                if not np.isnan(lq) and abs(lq - lev) <= mult * sd:
                    found = True
                    break
        if found:
            c["events_with_main_pair_and_a_match"] += 1
            row["with_main_pair_and_match"] += 1
    return dict(c), {str(k): dict(v) for k, v in sorted(by_year.items())}


# ---------------------------------------------------------------------------------------------------------------- main
def fmt(x, k=3):
    return "n/a" if x is None else f"{x:.{k}f}"


def main():
    t0 = time.time()
    S = setup()
    C = Ctx(S)
    log("set-up done", round(time.time() - t0))
    RES = dict(plan="results/revival/R60_POLAND_WASTEWATER_PLAN.md, section R60b", run_date=time.strftime("%Y-%m-%d %H:%M"),
               eligibility_reading="B (nearest eligible station that also has the needed pair of years), single reading",
               rule="no value dated at or after a station's cut-off is read: values come only from the first script's loader (rows at or after the cut-off: presence only), "
                    "every use goes through val() which asserts year < cut-off; the station-year table is asserted as well. The estimate on main pairs is NOT run.",
               loading=dict(kept_rows=S["kept_rows"], kept_rows_by_parameter=S["kept_by_par"]))
    # --- consistency with the first gate (reading B units and pool) ---
    first = json.load(open(FIRST_JSON))
    units, udiag = placebo_units(C)
    fb = first["analysis"]["readings"]["B"]["placebo_two_year_NH4"]["units_b"]
    fu = {(r["plant"], r["down"], tuple(r["pair"])) for r in fb}
    mine = {(u["plant"], u["ppk"], tuple(u["pair"])) for u in units}
    pool_n = first["analysis"]["comparison_pool_steps"][[k for k in first["analysis"]["comparison_pool_steps"] if k.startswith("P6")][0]]
    RES["consistency_with_first_gate"] = dict(event_units_here=len(units), event_units_first_gate_reading_B=len(fu), identical_unit_sets=bool(fu == mine),
                                              pool_size_here=len(C.pool_set), pool_size_first_gate=pool_n, voivodeships_with_pool=len(C.pool_by_voiv))
    assert fu == mine and len(C.pool_set) == pool_n, "event units or pool differ from the first gate"
    RES["event_units_diagnostics"] = udiag
    sd_y, sd_n = pool_sd_by_year(C)
    RES["pool_sd_of_log_ammonium_by_year"] = {str(y): dict(sd=round(sd_y[y], 4), n_pool_stations_with_level=sd_n[y]) for y in sd_y}
    sdy = lambda y: sd_y[y]
    # all pairs used must have a defined SD
    assert all(u["pair"][0] in sd_y for u in units)
    sdy_d = collections.defaultdict(lambda: float("nan"), sd_y)
    # ---- 2-3: primary run, ammonium, caliper 0.25 ----
    log("primary run")
    prim, strata, per_event, sets = full_run(C, units, sd_y, CALIPER, "NH4")
    RES["placebo_ammonium_caliper_0.25"] = prim
    log("primary done", round(time.time() - t0))
    # --- 5: sample ---
    cnt5, by_year5 = sample_bar(C, sdy, CALIPER)
    RES["sample_bar"] = dict(counts=cnt5, by_first_year=by_year5)
    # --- 6: information only ---
    info = {}
    for par in ("BOD5", "TP"):
        r, *_ = full_run(C, units, sd_y, CALIPER, par, with_balance=False)
        info[f"placebo_{par}_caliper_0.25"] = r
        log("info", par, round(time.time() - t0))
    r, *_ = full_run(C, units, sd_y, CALIPER_SENS, "NH4")
    info["placebo_NH4_caliper_0.5"] = r
    cs, _ = sample_bar(C, sdy, CALIPER_SENS)[0], None
    info["sample_bar_counts_caliper_0.5"] = cs
    RES["information_only"] = info
    # --- 7: gate table ---
    p = prim
    b1_ok = bool(p.get("estimate_inside_interval", False) and p.get("half_width", 9) <= 0.15)
    n_ok = cnt5.get("events_with_main_pair_and_a_match", 0)
    bo, tp = p["balance_after_matching"]["BOD5"], p["balance_after_matching"]["TP"]
    b3_ok = bool(bo.get("N", 1) != 0 and tp.get("N", 1) != 0 and abs(bo["standardised_difference"]) <= 0.25 and abs(tp["standardised_difference"]) <= 0.25)
    b3_alt_ok = bool(b3_ok is not None and abs(bo["alt_standardised_difference"]) <= 0.25 and abs(tp["alt_standardised_difference"]) <= 0.25)
    b4 = p["matching"]["matched_share"]
    RES["gate_table"] = [
        dict(bar="1 placebo estimate inside its interval and half-width <= 0.15 (ammonium, 2021-2024 first years, placebo pairs)",
             judged_on=f"N={p['N_matched']} matched event units (of {p['N_event_units']})",
             verdict=("PASS" if b1_ok else "FAIL") + f" (estimate {fmt(p['estimate'])}, interval [{fmt(p['interval_2_5'])}, {fmt(p['interval_97_5'])}], centre {fmt(p['centre'])}, half-width {fmt(p['half_width'])})"),
        dict(bar="2 sample: >= 150 event units with a main pair and >= 1 match", judged_on=f"{n_ok} of {cnt5.get('events_with_main_pair', 0)} events with a main pair",
             verdict="PASS" if n_ok >= 150 else "FAIL"),
        dict(bar="3 balance on BOD5 and TP in the first year of the pair, |SMD| <= 0.25 each", judged_on=f"BOD5 {fmt(bo.get('standardised_difference'))} (N={bo.get('N_matched_event_units_with_variable')}), TP {fmt(tp.get('standardised_difference'))} (N={tp.get('N_matched_event_units_with_variable')})",
             verdict=("PASS" if b3_ok else "FAIL") + f" (alternative denominator, pool SD of the first year: BOD5 {fmt(bo.get('alt_standardised_difference'))}, TP {fmt(tp.get('alt_standardised_difference'))}; verdict on it: {'PASS' if b3_alt_ok else 'FAIL'})"),
        dict(bar="4 matched share >= 80%", judged_on=f"{p['matching']['with_at_least_one_match']} of {p['matching']['event_units']} event units", verdict=("PASS" if b4 >= 0.8 else "FAIL") + f" ({b4:.3f})"),
    ]
    RES["all_four_bars_pass"] = bool(b1_ok and n_ok >= 150 and b3_ok and b4 >= 0.8)
    RES["estimate_run"] = "NOT run (by instruction: the lead launches it separately if the gate passes)"
    RES["elapsed_seconds"] = round(time.time() - t0)
    json.dump(RES, open(OUT, "w"), indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    log("written", OUT)
    for r in RES["gate_table"]:
        print(r["bar"], "|", r["judged_on"], "|", r["verdict"])


if __name__ == "__main__":
    main()
