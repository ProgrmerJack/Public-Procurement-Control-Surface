"""R33 — Organising figure: the slack atlas (adjudicated, 39 cells; two coders, R32).
x = ex-ante attainment: share of the requirement's own units (buyers, facilities, products, countries) already meeting it
    in the last 1-2 years before it applied. Position rule: the adjudicated value where adjudication set one; otherwise the
    mean of the two coders' numeric shares. Aggregate quotas (one fleet-wide share target) use baseline/target, capped at 1.
    Cells without a numeric ex-ante share (EPBD nZEB: not codable; UK PPN 06/21: no ex-ante number) are not plotted.
y = delivery evidence on the quantity the rule requires to be bought (coded here from the atlas delivery_evidence field
    and our own estimates R25-R31, R28b): causal estimate / measured change / measured, no change beyond practice /
    not yet measured.
colour = adjudicated class (binding <= 1/3, intermediate, slack >= 2/3; label = binding only on a label attribute).
hollow marker = explicit slack valve in the legal text; black ring = cost evidence measured.
Outputs: results/revival/figures/fig1_slack_atlas.{png,svg}, results/revival/fig1_slack_atlas_data.csv"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; FIG = RES/"figures"; FIG.mkdir(exist_ok=True)
a = pd.read_csv(RES/"slack_atlas_adjudicated.csv")
# x position (see docstring); comments give the source of each value
X = {1: 0.50,    # adjudicated: statutory limit = industry average
     2: 0.68, 3: 0.64,   # 3: agency-years 2020-22 (last years before the 2023 step)
     4: 0.31, 5: 0.12, 6: 0.04, 7: 0.035, 8: 0.58, 9: 0.24, 10: 0.005, 11: 0.56,
     13: 0.03, 14: 0.255, 15: 0.03, 16: 0.0, 17: 0.0075, 18: 0.0, 19: 0.0, 20: 0.004, 21: 0.21,
     24: 0.90, 25: 0.90, 26: 0.90, 27: 0.50, 28: 0.995, 29: 0.50, 30: 0.667, 31: 0.20, 32: 0.21, 33: 0.088,
     34: 0.25, 35: 0.063, 36: 0.0, 37: 0.515, 38: 0.0, 39: 0.0,
     40: 1.0}   # aggregate quota: fleet ZEV share 0.21-0.25 vs first quota 0.15 -> attainment >= 1
TIER = {7: 3,                                  # causal estimate (R25-R30): -24% modelled CO2e (ITT)
        10: 2, 6: 2, 4: 2, 5: 2, 11: 2,       # measured change in the required quantity
        3: 1, 8: 1, 1: 1}                     # measured, no change beyond existing practice
TIERS = ["Not yet measured", "Measured: no change\nbeyond existing practice", "Measured change in the\nrequired quantity", "Causal estimate:\noutcome improved"]
COST = {6, 7, 11}
COL = {"binding": "#257de0", "intermediate": "#00b894", "slack": "#f47230", "label": "#8c8c8c"}
CLS_LABEL = {"binding": "Binding (≤⅓ already compliant)", "intermediate": "Intermediate", "slack": "Slack (≥⅔ already compliant)", "label": "Binding only on a label attribute"}
d = a[a.cell_id.isin(X)].copy(); d["x"] = d.cell_id.map(X); d["tier"] = d.cell_id.map(TIER).fillna(0).astype(int)
d["valve"] = d.slack_valve.notna(); d["cost"] = d.cell_id.isin(COST)
d[["cell_id", "instrument", "jurisdiction", "class_final", "x", "tier", "valve", "cost"]].to_csv(RES/"fig1_slack_atlas_data.csv", index=False)
LAB = {7: "Norway ferries", 10: "US federal ZEV order", 6: "EU CVD buses", 4: "EGalim organic", 5: "EGalim quality+organic",
       11: "Norway 30% rule", 3: "California ICT buses", 8: "US EPAct AFVs", 1: "Buy Clean California",
       40: "California state fleet ZEV", 28: "Buy Clean New York", 25: "Buy Clean Colorado (CDOT)"}
# deterministic swarm inside each tier (offsets in tier units)
W, H = 7.2, 4.6; XR = (-0.04, 1.06); r = 0.016
pos = []
for t, g in d.groupby("tier"):
    placed = []
    for i, row in g.sort_values(["x", "cell_id"]).iterrows():
        for dy in [0] + [s*k*0.075 for k in range(1, 12) for s in (1, -1)]:
            if all((row.x - px)**2/(r*2.1)**2 + (dy - py)**2/0.072**2 >= 1 for px, py in placed): break
        placed.append((row.x, dy)); pos.append((i, t + dy))
d["y"] = pd.Series(dict(pos))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#666666", "ytick.color": "#191919", "svg.fonttype": "none"})
fig, ax = plt.subplots(figsize=(W, H), dpi=150)
for lo, hi, txt in [(-0.04, 1/3, "binding zone"), (1/3, 2/3, "intermediate"), (2/3, 1.06, "slack zone")]:
    ax.text((lo+hi)/2, 3.62, txt, ha="center", va="bottom", color="#666666", fontsize=7)
for v in (1/3, 2/3): ax.axvline(v, color="#bbbbbb", lw=0.8, ls=(0, (3, 3)), zorder=0)
for t in range(1, 4): ax.axhline(t - 0.5, color="#e5e5e5", lw=0.8, zorder=0)
for cls in ["binding", "intermediate", "slack", "label"]:
    for valve in (False, True):
        s = d[(d.class_final == cls) & (d.valve == valve)]
        if s.empty: continue
        ax.scatter(s.x, s.y, s=46, marker="o", facecolor="white" if valve else COL[cls], edgecolor=COL[cls],
                   linewidth=1.6 if valve else 0.9, zorder=3)
s = d[d.cost]; ax.scatter(s.x, s.y, s=130, marker="o", facecolor="none", edgecolor="#191919", linewidth=0.9, zorder=2)
OFF = {7: (8, 4), 10: (4, -13), 6: (6, 10), 4: (8, 6), 5: (10, 22), 11: (8, 6), 3: (8, 6), 8: (-8, 7), 1: (-8, -11),
       40: (-2, 27), 28: (-6, -14), 25: (-4, 15)}
for c, txt in LAB.items():
    row = d[d.cell_id == c].iloc[0]; dx, dy = OFF[c]
    ax.annotate(txt, (row.x, row.y), xytext=(dx, dy), textcoords="offset points", fontsize=7, color="#191919",
                ha="left" if dx > 0 else "right", va="center",
                arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5, shrinkA=0, shrinkB=4))
ax.set_xlim(*XR); ax.set_ylim(-0.75, 3.85)
ax.set_yticks(range(4)); ax.set_yticklabels(TIERS)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.set_xlabel("Share already meeting the requirement before it applied (ex-ante attainment)")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
ax.tick_params(axis="y", length=0)
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", markerfacecolor=COL[k], markeredgecolor=COL[k], markersize=6.5, label=CLS_LABEL[k]) for k in COL]
h += [Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#666666", markeredgewidth=1.6, markersize=6.5, label="Explicit slack valve in legal text"),
      Line2D([], [], marker="o", ls="", markerfacecolor="none", markeredgecolor="#191919", markersize=10, label="Cost evidence measured")]
ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, frameon=False, fontsize=7, handletextpad=0.3, columnspacing=1.2)
n = len(d); nb = (d.class_final == "binding").sum(); ns = (d.class_final == "slack").sum()
ax.set_title(f"Green procurement requirements by ex-ante slack and delivery evidence ({n} instrument cells, two coders)",
             loc="left", fontsize=8.5, color="#191919", pad=16)
fig.tight_layout()
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig1_slack_atlas.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print(n, "cells plotted;", d.class_final.value_counts().to_dict(), "; tiers:", d.tier.value_counts().sort_index().to_dict())
