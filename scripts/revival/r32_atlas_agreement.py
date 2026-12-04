"""R32 — Inter-coder agreement for the slack atlas (pre-adjudication). Coder 1 = researchers' coding
($ZD/slack/atlas_coder1_with_ids.csv); coder 2 = blind independent recoding ($ZD/slack/atlas_coder2.csv), 40 cells.
Coder 1's free-text class is mapped mechanically to {slack, intermediate, binding, label, not codable}:
'label' if 'label' in text; 'not codable' if missing/'pending'; else the first of slack/intermediate/binding to appear.
Krippendorff's alpha (2 coders, no imputation): nominal for class, interval for the ex-ante share (first number in the
field; '~' and '%' handled). Output: results/revival/r32_atlas_agreement.json"""
import os, re, json
from pathlib import Path
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
c1 = pd.read_csv(f"{ZD}/slack/atlas_coder1_with_ids.csv"); c2 = pd.read_csv(f"{ZD}/slack/atlas_coder2.csv")
def cls(t):
    t = str(t).lower()
    if "label" in t: return "label"
    if t in ("nan", "", "pending") or "not codable" in t: return "not codable"
    pos = {k: t.find(k) for k in ["slack", "intermediate", "binding"] if t.find(k) >= 0}
    return min(pos, key=pos.get) if pos else "not codable"
def num(t):
    t = str(t); m = re.search(r"(\d+(?:\.\d+)?)\s*(%)?", t.replace(",", ""))
    if not m: return np.nan
    v = float(m.group(1)); v = v/100 if (m.group(2) or v > 1) else v
    return v if 0 <= v <= 1 else np.nan
d = c1[["cell_id", "instrument", "binding_class", "share_already_compliant"]].merge(c2[["cell_id", "class", "exante_share"]], on="cell_id")
d["c1"] = d.binding_class.map(cls); d["c2"] = d["class"].map(cls)
d["s1"] = d.share_already_compliant.map(num); d["s2"] = pd.to_numeric(d.exante_share, errors="coerce")
def alpha_nominal(a, b):
    vals = sorted(set(a) | set(b)); idx = {v: i for i, v in enumerate(vals)}; o = np.zeros((len(vals),)*2)
    for x, y in zip(a, b): o[idx[x], idx[y]] += 1; o[idx[y], idx[x]] += 1
    n = o.sum(); nc = o.sum(1); do = (n - np.trace(o)); de = (n*n - (nc**2).sum())/(n - 1)
    return 1 - do/de if de > 0 else np.nan
def alpha_interval(a, b):
    a, b = np.asarray(a), np.asarray(b); allv = np.concatenate([a, b]); n = len(allv)
    do = np.mean((a - b)**2); de = np.sum((allv[:, None] - allv[None, :])**2)/(n*(n - 1))
    return 1 - do/de
both = d.dropna(subset=["s1", "s2"])
R = {"cells": int(len(d)), "class_agreement_pct": round(float((d.c1 == d.c2).mean())*100, 1),
     "alpha_nominal_class": round(float(alpha_nominal(d.c1, d.c2)), 3),
     "share_pairs": int(len(both)), "alpha_interval_share": round(float(alpha_interval(both.s1, both.s2)), 3),
     "confusion": pd.crosstab(d.c1, d.c2).to_dict(),
     "disagreements": d[d.c1 != d.c2][["cell_id", "instrument", "c1", "c2", "s1", "s2"]].round(3).to_dict("records")}
json.dump(R, open(OUT/"r32_atlas_agreement.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
