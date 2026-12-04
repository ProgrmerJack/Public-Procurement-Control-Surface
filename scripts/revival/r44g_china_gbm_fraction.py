"""R44g — Data-based coverage fraction for China's green-building-materials (GBM) procurement rule (replaces the assumed
0.05/0.15/0.40). Numerator: official cumulative GBM purchases under the rule, 3,800 亿元 (380 bn yuan) across 1,080
government-procured works projects in 101 cities (CNCA/SAMR 2026-08-20, research_notes/China green public procurement
statutes/notes.md). Pilot start: 财库〔2020〕31号 (October 2020), so ~5.8 years to August 2026.
Annual flow: lower = evenly spread (380/5.8); upper = concentrated in the 101-city phase (from 2025-01-01, ~1.6 years;
380/1.6); central = geometric mean.
Denominator: annual building-material purchases embodied in China's public construction demand (EXIOBASE 3.9.6, 2022):
construction output bought by government final consumption + public share x GFCF (r44c, pub_lo), times the input
coefficient of China's construction sector on building-material industries (EXIOBASE industries 63-72: rubber/plastic,
glass, ceramics, bricks, cement/lime, other non-metallic minerals, basic iron and steel incl. secondary), converted at
the 2022 average 7.08 CNY/EUR (ECB reference rate, 2022 annual average 7.0788).
Fraction f = annual covered GBM purchases / annual public construction material purchases, applied to the construction
product group of China's sub-national tier (as in r44d).
Output: results/revival/r44g_china_gbm_fraction.json"""
import os, io, json, zipfile
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; RES = Path(__file__).resolve().parents[2]/"results"/"revival"
z = zipfile.ZipFile(f"{ZD}/mrio/exio/IOT_2022_ixi.zip")
A = pd.read_csv(io.BytesIO(z.read("A.txt")), sep="\t", header=[0, 1], index_col=[0, 1])
Y = pd.read_csv(io.BytesIO(z.read("Y.txt")), sep="\t", header=[0, 1], index_col=[0, 1])
names = list(A.loc["CN"].index); cons = names[112]                       # 'Construction (45)'
mat_idx = [names[i] for i in range(63, 73)]
coef = float(A.loc[(slice(None), mat_idx), ("CN", cons)].sum())           # materials (all origins) per EUR of CN construction output
P = pd.read_csv(RES/"r44c_procurement_footprint.csv").set_index("region"); pub = float(P.loc["CN", "pub_lo"])
gov = [c for c in Y.columns.get_level_values(1).unique() if "government" in c.lower()][0]
gfcf = [c for c in Y.columns.get_level_values(1).unique() if "fixed capital" in c.lower()][0]
yc = Y[("CN", gov)].loc[(slice(None), cons)].sum() + pub*Y[("CN", gfcf)].loc[(slice(None), cons)].sum()   # M EUR, all origins
mat_MEUR = yc*coef; mat_bn_yuan = mat_MEUR*7.0788/1e3
cum = 3800.0  # 亿元 -> bn yuan = 380
ann = {"lower": 380/5.8, "upper": 380/1.6}; ann["central"] = float(np.sqrt(ann["lower"]*ann["upper"]))
f = {k: v/mat_bn_yuan for k, v in ann.items()}
R = {"china_public_construction_demand_MEUR": round(float(yc)), "materials_input_coefficient": round(coef, 3),
     "public_construction_materials_bn_yuan_per_year": round(float(mat_bn_yuan), 1),
     "annual_GBM_purchases_bn_yuan": {k: round(v, 1) for k, v in ann.items()},
     "coverage_fraction": {k: round(float(v), 4) for k, v in f.items()},
     "replaces_assumed": {"lower": 0.05, "central": 0.15, "upper": 0.40},
     "notes": ["numerator is cumulative GBM purchases (official); annualisation bounds are the main uncertainty",
               "fraction applied to China's construction group (sub-national tier), consistent with r44d"]}
json.dump(R, open(RES/"r44g_china_gbm_fraction.json", "w"), indent=1); print(json.dumps(R, indent=1))
