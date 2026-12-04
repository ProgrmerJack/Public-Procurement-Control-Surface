"""R37 — Figure 1 (v2): the atlas as a test.
Panel a: x = ex-ante attainment (R33 positions), y = delivered change in the required quantity beyond the counterfactual
(pp; R35), ±1.96 SE where a standard error exists. Colour = adjudicated class. Filled marker = counterfactual
(comparison group or pre-rule trend); hollow = before-after only. Unmeasured cells: rug below the axis.
Panel b: share of headroom closed, per measured cell with headroom. Valve status is not encoded: 38 of 39 cells carry
a legal valve (R36), so the pre-specified valve test (H2) could not be run and valves are reported descriptively.
Outputs: results/revival/figures/fig1_atlas_test.{png,svg}"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
pos = pd.read_csv(RES/"fig1_slack_atlas_data.csv")[["cell_id", "x", "class_final"]]
v = pd.read_csv(RES/"r36_valve_adjudicated.csv")[["cell_id", "valve_final"]]
dm = pd.read_csv(RES/"r35_delivery_measures.csv")
d = pos.merge(v, on="cell_id", how="left").merge(dm, on="cell_id", how="left")
COL = {"binding": "#257de0", "intermediate": "#00b894", "slack": "#f47230", "label": "#8c8c8c", "not codable": "#8c8c8c"}
LAB = {7: "Norway ferries", 10: "US federal ZEV", 6: "EU CVD buses", 4: "EGalim organic", 5: "EGalim quality+organic",
       11: "Norway 30% rule", 3: "California ICT", 37: "Connecticut buses", 36: "Maryland MTA", 40: "California state fleet",
       21: "Japan GPA (median)"}
TXT = {7: (0.06, 34), 21: (0.24, 27), 11: (0.6, 27), 10: (0.02, 5), 5: (0.15, 14), 4: (0.34, 3), 3: (0.68, -6),
       40: (0.99, 8), 37: (0.55, 51.6), 6: (0.07, -8), 36: (0.03, -18)}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "xtick.color": "#666666",
                     "ytick.color": "#666666", "axes.labelcolor": "#191919", "svg.fonttype": "none"})
fig = plt.figure(figsize=(7.2, 3.9), dpi=150); gs = fig.add_gridspec(1, 2, width_ratios=[2.3, 1], wspace=0.75)
ax = fig.add_subplot(gs[0])
for x0 in (1/3, 2/3): ax.axvline(x0, color="#cccccc", lw=0.8, ls=(0, (3, 3)), zorder=0)
ax.axhline(0, color="#999999", lw=0.8, zorder=0)
meas = d[d.delta_pp.notna()]; unm = d[d.delta_pp.isna()]
for _, r in meas.iterrows():
    c = COL[r.class_final]; filled = r.counterfactual in ("comparison", "trend")
    if r.se_pp == r.se_pp and r.se_pp is not None:
        ax.plot([r.x, r.x], [r.delta_pp - 1.96*r.se_pp, r.delta_pp + 1.96*r.se_pp], color=c, lw=1.6, alpha=0.6, solid_capstyle="round", zorder=2)
    ax.scatter(r.x, r.delta_pp, s=48, facecolor=c if filled else "white", edgecolor=c, linewidth=1.6, zorder=3)
    tx, ty = TXT[r.cell_id]
    ax.annotate(LAB.get(r.cell_id, str(r.cell_id)), (r.x, r.delta_pp), xytext=(tx, ty), textcoords="data", fontsize=6.8,
                ha="left" if tx > r.x else "right", va="center", color="#191919",
                arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.5, shrinkA=1, shrinkB=4))
ylo = -45
for _, r in unm.iterrows():
    ax.plot([r.x, r.x], [ylo + 1, ylo + 5], color=COL[r.class_final], lw=1.2, alpha=0.8)
ax.text(1.04, ylo + 9, f"Rug: {len(unm)} cells not yet measured", fontsize=6.5, color="#666666", va="bottom", ha="right")
ax.set_xlim(-0.04, 1.06); ax.set_ylim(ylo, 90)
ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.set_xlabel("Share already meeting the requirement before it applied")
ax.set_ylabel("Delivered change in the required quantity\nbeyond the counterfactual (percentage points)")
for x0, x1, t in [(-0.04, 1/3, "binding"), (1/3, 2/3, "intermediate"), (2/3, 1.06, "slack")]: ax.text((x0+x1)/2, 86, t, ha="center", fontsize=7, color="#666666")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
ax.set_title("a  Ex-ante slack and delivered change", loc="left", fontsize=8, color="#191919")
h = [Line2D([], [], marker="o", ls="", markerfacecolor=COL[k], markeredgecolor=COL[k], label=k.capitalize()) for k in ["binding", "intermediate", "slack"]] + [
     Line2D([], [], marker="o", ls="", markerfacecolor="#666666", markeredgecolor="#666666", label="Against comparison group or pre-rule trend"),
     Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#666666", markeredgewidth=1.6, label="Before–after only")]
fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, -0.07), ncol=5, frameon=False, fontsize=6.8, handletextpad=0.3, columnspacing=1.0)
# panel b: share of headroom closed
bx = fig.add_subplot(gs[1]); hc = d[d.headroom_closed.notna()].sort_values("headroom_closed").reset_index(drop=True)
for i, r in hc.iterrows():
    c = COL[r.class_final]; filled = r.counterfactual in ("comparison", "trend")
    bx.scatter(100*r.headroom_closed, i, s=40, facecolor=c if filled else "white", edgecolor=c, linewidth=1.6, zorder=3)
bx.axvline(0, color="#999999", lw=0.8, zorder=0); bx.axvline(100, color="#cccccc", lw=0.8, ls=(0, (3, 3)), zorder=0)
bx.set_yticks(range(len(hc))); bx.set_yticklabels([LAB.get(c, str(c)) for c in hc.cell_id], fontsize=6.8)
bx.tick_params(axis="y", length=0); bx.set_xlabel("Share of headroom closed (%)"); bx.set_xlim(-75, 120)
for sp in ["top", "right", "left"]: bx.spines[sp].set_visible(False)
bx.set_title("b  Headroom closed", loc="left", fontsize=8, color="#191919")
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig1_atlas_test.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
