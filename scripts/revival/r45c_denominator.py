"""R45c: one definition of the public-procurement emissions denominator, used by every text, table and figure.
Primary: OECD ICIO 2025 extended (2022) with OECD GHG Footprints production emissions (r44h), lower public-investment
boundary (general-government share of GFCF, IMF ICSD 2015-19).
Range: the min and max over the stated structural alternatives, each varied one at a time from the primary:
  (a) MRIO: EXIOBASE 3.9.6 (r44c);
  (b) public-investment boundary: + public-private partnerships (upper ICSD share) in ICIO;
  (c) EXIOBASE construction-weighted upper (r44c);
  (d) China's general-government GFCF share: IMF ICSD gives 0.365, about twice other countries; alternative = the median
      share of the other ICIO countries with ICSD data (data-anchored low), plus 0.40 (high). Arbitrary grid values
      are reported for reference only and do not enter the range.
Output: results/revival/r45_denominator.json"""
import json
from pathlib import Path
import pandas as pd
RES = Path(__file__).resolve().parents[2]/"results"/"revival"
I = pd.read_csv(RES/"r44h_icio_footprint.csv").set_index("iso3")
H = json.load(open(RES/"r44h_icio_footprint.json")); C = json.load(open(RES/"r44c_procurement_footprint.json"))
prim = I.proc_lo_Mt.sum()/1e3; tot_fp = I.total_fp_Mt.sum()/1e3
alt = {"EXIOBASE 3.9.6 (lower boundary)": C["procurement_Gt"][0],
       "ICIO, public investment incl. PPP": I.proc_hi_Mt.sum()/1e3,
       "EXIOBASE, construction-weighted upper": C["procurement_construction_weighted_upper_Gt"]}
cn = I.loc["CHN"]
medo = float(I.loc[(I.index != "CHN") & ~I.pub_imputed.astype(bool), "pub_lo"].median())
def cn_alt(s_): return (I.proc_lo_Mt.sum() - cn.proc_lo_Mt + cn.gov_cons_Mt + s_*cn.gfcf_Mt)/1e3
alt[f"ICIO, China public GFCF share = other-country median ({medo:.3f})"] = cn_alt(medo)
alt["ICIO, China public GFCF share 0.40"] = cn_alt(0.40)
grid = {f"{s_:.2f}": round(cn_alt(s_), 2) for s_ in [0.10, 0.20, 0.30, 0.40]}
lo, hi = min(min(alt.values()), prim), max(max(alt.values()), prim)
R = {"primary_Gt": round(prim, 2), "primary_share_of_global_footprint_pct": round(100*prim/tot_fp, 1),
     "global_footprint_Gt_ICIO": round(tot_fp, 1), "range_Gt": [round(lo, 1), round(hi, 1)],
     "alternatives_Gt": {k: round(v, 2) for k, v in alt.items()},
     "china_public_gfcf_share_icsd": round(float(cn.pub_lo), 3), "china_share_of_primary_pct": round(100*cn.proc_lo_Mt/1e3/prim, 1),
     "china_share_grid_reference_only_Gt": grid,
     "statement": (f"Public procurement embodies {prim:.1f} Gt CO2e ({100*prim/tot_fp:.0f}% of the global consumption footprint; "
                   f"OECD ICIO 2022), {lo:.1f}-{hi:.1f} Gt across input-output model, public-investment boundary and "
                   f"China's public-investment share.")}
json.dump(R, open(RES/"r45_denominator.json", "w"), indent=1); print(json.dumps(R, indent=1))
