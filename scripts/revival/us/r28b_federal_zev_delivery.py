"""R28b — US federal ZEV order (EO 14057, Dec 2021): did ZEV adoption deliver energy change, by agency?
Panel: agency x FY 2011-2025 from GSA FFR open data (r28 long file). Harmonisation: agency names normalised (case, 'the',
'&'->'and', U.S./US/United States, District/Dist); columns mapped to fuel (gasoline, diesel, e85, electricity, total GGE)
and inventory (fleet total = 'grand total' else 'total' in editions without a ZEV subtotal; BEV = 'battery electric' + 'low-speed electric' (newer editions) or
'electric' (older editions, which appear to include low-speed EVs); bev_excl_lsev reported separately; PHEV = gasoline + diesel plug-in hybrid; FCEV = 'hydrogen fuel cell' (or 'hydrogen' in
inventory of earlier editions)). In editions with a ZEV block, 'total' is the ZEV subtotal and is not used.
Analyses:
 (a) federal totals by FY: BEV/PHEV inventory, ZEV share, electricity GGE, petroleum (gasoline+diesel) GGE, per vehicle;
 (b) within-agency dose-response FY2016-2025: ln(petroleum GGE per vehicle) ~ BEV share + PHEV share | agency + FY,
     CRV1 by agency; and electricity GGE per BEV.
Output: results/revival/r28_federal_zev_delivery.json"""
import os, re, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
OUT = Path(__file__).resolve().parents[3]/"results"/"revival"
p = pd.read_parquet(os.environ["PANEL"])
def norm(a):
    a = a.lower().replace("&", "and")
    a = re.sub(r"\bu\.s\.|\bunited states\b|\bus\b", "us", a); a = re.sub(r"\bthe\b", "", a); a = a.replace("dist of columbia", "district of columbia")
    return re.sub(r"[^a-z ]", "", re.sub(r"\s+", " ", a)).strip()
p["ag"] = p.agency.map(norm)
p["col"] = p.column.str.replace(r"\s+", " ", regex=True).str.replace(r"\(see note\)", "", case=False, regex=True).str.strip().str.lower()
p = p[~p.ag.str.contains("total|defense total")]
w = p.pivot_table(index=["ag", "fy", "table"], columns="col", values="value", aggfunc="sum").reset_index()
f = w[w.table == "fuel"].set_index(["ag", "fy"]); inv = w[w.table == "inventory"].set_index(["ag", "fy"])
g = lambda d, c: d[c].fillna(0) if c in d else 0
fuel = pd.DataFrame({"gasoline": g(f, "gasoline"), "diesel": g(f, "diesel"), "e85": g(f, "ethanol/e-85"),
                     "electricity": g(f, "electric") + g(f, "electricity")})
has_zev_block = "zero-emission vehicles (zevs)" in inv
fleet = np.where(inv.get("grand total").notna(), inv.get("grand total"), inv.get("total")) if "grand total" in inv else inv["total"]
invd = pd.DataFrame({"fleet": fleet,
                     "bev": g(inv, "battery electric") + g(inv, "electric") + g(inv, "low-speed electric"),   # consistent: incl. low-speed EVs in all years
                     "bev_excl_lsev": g(inv, "battery electric") + g(inv, "electric"),
                     "phev": g(inv, "gasoline plug-in hybrid") + g(inv, "diesel plug-in hybrid"),
                     "fcev": g(inv, "hydrogen fuel cell")}, index=inv.index)
d = fuel.join(invd, how="inner").reset_index()
d = d[d.fleet > 0]; d["petro"] = d.gasoline + d.diesel; d["zev"] = d.bev + d.phev + d.fcev
R = {"agencies": int(d.ag.nunique()), "agency_years": int(len(d))}
tot = d.groupby("fy")[["fleet", "bev", "phev", "zev", "petro", "electricity", "gasoline"]].sum()
tot["zev_share"] = tot.zev/tot.fleet; tot["petro_per_vehicle"] = tot.petro/tot.fleet; tot["elec_per_bev"] = tot.electricity/tot.bev.replace(0, np.nan)
R["federal_totals"] = {int(k): {c: (round(float(v), 4) if c in ("zev_share",) else round(float(v), 1)) for c, v in r.items()} for k, r in tot.iterrows()}
s = d[(d.fy >= 2016) & (d.petro > 0)].copy()
s["lpv"] = np.log(s.petro/s.fleet); s["bev_sh"] = s.bev/s.fleet*100; s["phev_sh"] = s.phev/s.fleet*100
fit = pf.feols("lpv ~ bev_sh + phev_sh | ag + fy", data=s, vcov={"CRV1": "ag"})
t = fit.tidy()
R["dose_response_ln_petro_per_vehicle"] = {k: {"b_per_pp": round(float(t.loc[k].Estimate), 4), "se": round(float(t.loc[k]["Std. Error"]), 4)} for k in ["bev_sh", "phev_sh"]}
R["dose_response_ln_petro_per_vehicle"]["N"] = int(fit._N)
R["note"] = "b_per_pp: change in log petroleum GGE per vehicle per +1 pp of fleet share; a BEV displacing a vehicle's fuel fully would give about -0.01 per pp"
json.dump(R, open(OUT/"r28_federal_zev_delivery.json", "w"), indent=1); print(json.dumps(R, indent=1))
