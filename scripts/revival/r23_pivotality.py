"""R23 — Pivotality: do green award criteria change WHO wins (winner is not the lowest tender), and at what premium over the
lowest tender? A direct, contract-level measure of whether voluntary green criteria bind on selection.

Specification (written 2026-12-04 before the full 2024-26 fetch completed; data-cleaning choices marked [prototype] were
made after inspecting 2024-01..04 only):
* Sample: eForms contract-award notices 2024-01..2026-11 with exactly one lot and one lot result, a reported lowest tender
  value (BT-710, min over values) and exactly one winning tender value (BT-720).
  r = winning / lowest. Excluded: r < 0.999 (winner below 'lowest': inconsistent reporting) and r > 3 (unit errors).
  [prototype] Spain excluded: winning values reported incl. VAT (spikes at r = 1.21 / 1.10 in 932 + 133 of 2,005 notices).
* Outcome A: non_lowest = 1{r > 1.001}. Outcome B: premium = log(r) (all awards; 0 when the lowest wins).
* Treatment: green = any non-'none' BT-805 (green procurement criteria) or BT-774 (environmental impact) on the lot.
* Main model (LPM / OLS): y ~ green | country x CPV2 x year + criteria type (price-only / quality-cost / missing),
  CRV1 by buyer. Within-buyer variant: y ~ green + criteria type | buyer + CPV2 x year.
  Key contrast: within quality/cost-criteria awards (where a non-price criterion can change the winner).
* Placebo: price-only awards (a green flag should not change the winner when price alone decides; residual reflects
  reporting noise).
* Competition (reference): received tenders, from BT-759 'tenders'.
* Added 2026-12-04 before the full-sample run (policy hook verified in COM(2026) 590 final, Art. 98(4): quality criteria
  >= 30% of total points): quality weight = 100 - price weight from BT-539/BT-541 ('price' type weights); contrast
  non_lowest and premium for quality weight >= 30% vs < 30% among quality/cost awards, cty FE and buyer FE.
Post-hoc fixes after the fresh-context review (2026-12-04; labelled, applied before any use of the results):
  D4 require exactly one lot result entry and one BT-710 value; D1 award weights normalised to shares of their sum, 'cost'
  (life-cycle cost) treated as price-like, cost-only awards classed with price-only, quality share = 1 - (price+cost)/sum;
  buyer-FE premium model added; D2 countries where winning = lowest in every row (no outcome variation, e.g. CHE)
  dropped; D3 rows with winning > highest tender (BT-711) dropped; sensitivity: also drop exact VAT-rate ratios.
Inputs: $PIVOT_DIR/*.jsonl (fields from r2_fetch_eforms_api.py FIELDS_MODE=pivot); $EFORMS_DIR and $EFORMS26_DIR jsonl for
country, buyer and CPV (joined on publication-number). Output: results/revival/r23_pivotality.json
"""
import os, json, glob, platform, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
meta = {}
for d in [os.environ["EFORMS_DIR"], os.environ.get("EFORMS26_DIR", "")]:
    for fn in glob.glob(f"{d}/*.jsonl") if d else []:
        for line in open(fn):
            x = json.loads(line)
            cpv = (x.get("BT-262-Lot") or x.get("classification-cpv") or [""])[0]
            meta[x["publication-number"]] = ((x.get("organisation-country-buyer") or [None])[0],
                                             (x.get("buyer-identifier") or [None])[0] or json.dumps(x.get("buyer-name"), sort_keys=True),
                                             cpv[:2], (x.get("dispatch-date") or "")[:4])
rows = []
for fn in sorted(glob.glob(os.environ["PIVOT_DIR"] + "/*.jsonl")):
    for line in open(fn):
        x = json.loads(line)
        lots = set(x.get("BT-137-Lot") or []); res = x.get("BT-13713-LotResult") or []
        if len(lots) != 1 or len(res) > 1: continue                          # D4
        lo, win, hi = x.get("BT-710-LotResult"), x.get("BT-720-Tender"), x.get("BT-711-LotResult")
        if not lo or not win or len(lo) != 1: continue                          # D4
        try: lo = float(lo[0]); w = [float(v) for v in win]; hi = float(hi[0]) if hi and len(hi) == 1 else np.nan
        except ValueError: continue
        if len(w) != 1 or lo <= 0: continue
        m = meta.get(x["publication-number"])
        if not m: continue
        crit = set(x.get("BT-539-Lot") or [])
        if crit and crit <= {"price", "cost"}: crit = {"price"}                  # D1: cost-only = price-like
        types, vals = x.get("BT-760-LotResult") or [], x.get("BT-759-LotResult") or []
        tv = [int(float(v)) for t, v in zip(types, vals) if t == "tenders"] if len(types) == len(vals) else []
        ty, wt = x.get("BT-539-Lot") or [], x.get("BT-541-Lot") or []
        try:                                                                     # D1: normalise to shares
            ws = [float(w) for w in wt] if len(ty) == len(wt) and ty else []
            tot = sum(ws); pw = 100*sum(w for t_, w in zip(ty, ws) if t_ in ("price", "cost"))/tot if tot > 0 else np.nan
        except ValueError: pw = np.nan
        rows.append(dict(qual_w=(100 - pw) if pw == pw and 0 <= pw <= 100 else np.nan, above_hi=int(hi == hi and w[0] > hi*1.001), pub=x["publication-number"], country=m[0], buyer=m[1], cpv2=m[2], yr=m[3], r=w[0]/lo,
                         green=int(bool(set(x.get("BT-805-Lot") or []) - {"none"} or set(x.get("BT-774-Lot") or []) - {"none"})),
                         crit="price-only" if crit == {"price"} else ("missing" if not crit else "quality/cost"),
                         tenders=min(tv) if tv else np.nan))
d = pd.DataFrame(rows); R = {"n_joined": len(d)}
R["excluded"] = {"r_below_0.999": int((d.r < 0.999).sum()), "r_above_3": int((d.r > 3).sum()), "ESP": int((d.country == "ESP").sum())}
d = d[(d.r >= 0.999) & (d.r <= 3) & (d.country != "ESP")].copy()
R["excluded"]["winner_above_highest"] = int(d.above_hi.sum()); d = d[d.above_hi == 0]                       # D3
novar = [c for c, g in d.groupby("country") if (g.r <= 1.001).all()]; R["excluded"]["no_variation_countries"] = novar  # D2
d = d[~d.country.isin(novar)].copy()
d["non_lowest"] = (d.r > 1.001).astype(int); d["prem"] = np.log(d.r).clip(lower=0); d["cty"] = d.country + "_" + d.cpv2 + "_" + d.yr
if os.environ.get("FRAME_OUT"): d.to_parquet(os.environ["FRAME_OUT"])
R["n_analysis"] = len(d); R["n_buyers"] = int(d.buyer.nunique()); R["countries"] = int(d.country.nunique())
R["raw"] = {f"{c}|green={g}": {"n": int(len(s)), "non_lowest": round(s.non_lowest.mean(), 3), "mean_log_premium": round(s.prem.mean(), 4),
            "median_premium_if_non_lowest": round(float(np.expm1(s.prem[s.non_lowest == 1].median())), 3) if s.non_lowest.sum() else None}
            for (c, g), s in d.groupby(["crit", "green"])}
def est(data, fml, var="green"):
    f = pf.feols(fml, data=data, vcov={"CRV1": "buyer"}); t = f.tidy().loc[var]
    return {"b": round(float(t.Estimate), 4), "se": round(float(t["Std. Error"]), 4), "p": round(float(t["Pr(>|t|)"]), 4), "N": int(f._N)}
q = d[d.crit == "quality/cost"]; p = d[d.crit == "price-only"]
R["quality_cost"] = {"non_lowest_cty_fe": est(q, "non_lowest ~ green | cty"), "non_lowest_buyer_fe": est(q, "non_lowest ~ green | buyer + cpv2^yr"),
                     "log_premium_cty_fe": est(q, "prem ~ green | cty"), "log_premium_buyer_fe": est(q, "prem ~ green | buyer + cpv2^yr")}
qw = q.dropna(subset=["qual_w"]).assign(q30=lambda z: (z.qual_w >= 30).astype(int))
R["quality_weight_ge30"] = {"n": int(len(qw)), "share_ge30": round(qw.q30.mean(), 3),
                            "non_lowest_cty_fe": est(qw, "non_lowest ~ q30 | cty", "q30"), "non_lowest_buyer_fe": est(qw, "non_lowest ~ q30 | buyer + cpv2^yr", "q30"),
                            "log_premium_cty_fe": est(qw, "prem ~ q30 | cty", "q30"), "log_premium_buyer_fe": est(qw, "prem ~ q30 | buyer + cpv2^yr", "q30")}
VAT = [1.07, 1.1, 1.19, 1.2, 1.21, 1.23, 1.24, 1.25, 1.27]
s_ = d[~d.r.round(3).isin(VAT)]; qs = s_[s_.crit == "quality/cost"]
R["sensitivity_drop_vat_ratios"] = {"n": int(len(s_)), "green_non_lowest_cty_fe": est(qs, "non_lowest ~ green | cty"),
    "q30_non_lowest_cty_fe": est(qs.dropna(subset=["qual_w"]).assign(q30=lambda z: (z.qual_w >= 30).astype(int)), "non_lowest ~ q30 | cty", "q30")}
R["placebo_price_only"] = {"non_lowest_cty_fe": est(p, "non_lowest ~ green | cty"), "log_premium_cty_fe": est(p, "prem ~ green | cty")}
R["all_with_crit_control"] = {"non_lowest": est(d, "non_lowest ~ green + C(crit) | cty"), "log_premium": est(d, "prem ~ green + C(crit) | cty")}
t = q.dropna(subset=["tenders"]).query("tenders >= 1 and tenders <= 200").assign(lt=lambda z: np.log(z.tenders), sb=lambda z: (z.tenders == 1).astype(int))
R["competition_reference_quality_cost"] = {"single_bid": est(t, "sb ~ green | cty"), "log_tenders": est(t, "lt ~ green | cty")}
R["by_country_quality_cost_non_lowest"] = {c: {"n": int(len(s)), "green": int(s.green.sum()), "gap": round(s[s.green == 1].non_lowest.mean() - s[s.green == 0].non_lowest.mean(), 3)}
                                           for c, s in q.groupby("country") if s.green.sum() >= 30 and (s.green == 0).sum() >= 30}
R["versions"] = {"python": platform.python_version(), "pandas": pd.__version__, "pyfixest": pf.__version__}
json.dump(R, open(OUT/"r23_pivotality.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
