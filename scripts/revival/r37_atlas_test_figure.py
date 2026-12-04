"""R37 — Figure 1 (v2): the atlas as a test.
Panel a: x = ex-ante attainment (R33 positions), y = delivered change in the required quantity beyond the counterfactual
(pp; R35), ±1.96 SE where a standard error exists. Colour = adjudicated valve (R36): closed / open. Filled marker =
counterfactual (comparison group or pre-rule trend); hollow = before-after only. Unmeasured cells: rug below the axis.
Panel b: share of headroom closed among binding cells with measured delivery, by valve (H2).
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
COL = {"CLOSED": "#257de0", "OPEN": "#f47230", "UNKNOWN": "#8c8c8c"}
LAB = {7: "Norway ferries", 10: "US federal ZEV", 6: "EU CVD buses", 4: "EGalim organic", 5: "EGalim quality+organic",
       11: "Norway 30% rule", 3: "California ICT", 37: "Connecticut buses", 36: "Maryland MTA", 40: "California state fleet",
       21: "Japan GPA items (median)"}
OFF = {7: (7, 6), 10: (7, 0), 6: (7, -2), 4: (7, -6), 5: (7, 5), 11: (7, 0), 3: (-7, 9), 37: (7, 0), 36: (7, -4), 40: (-7, 9), 21: (7, 5)}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "xtick.color": "#666666",
                     "ytick.color": "#666666", "axes.labelcolor": "#191919", "svg.fonttype": "none"})
fig = plt.figure(figsize=(7.2, 3.9), dpi=150); gs = fig.add_gridspec(1, 2, width_ratios=[2.6, 1], wspace=0.28)
ax = fig.add_subplot(gs[0])
for x0 in (1/3, 2/3): ax.axvline(x0, color="#cccccc", lw=0.8, ls=(0, (3, 3)), zorder=0)
ax.axhline(0, color="#999999", lw=0.8, zorder=0)
meas = d[d.delta_pp.notna()]; unm = d[d.delta_pp.isna()]
for _, r in meas.iterrows():
    c = COL.get(r.valve_final, COL["UNKNOWN"]); filled = r.counterfactual in ("comparison", "trend")
    if r.se_pp == r.se_pp and r.se_pp is not None:
        ax.plot([r.x, r.x], [r.delta_pp - 1.96*r.se_pp, r.delta_pp + 1.96*r.se_pp], color=c, lw=1.6, alpha=0.6, solid_capstyle="round", zorder=2)
    ax.scatter(r.x, r.delta_pp, s=48, facecolor=c if filled else "white", edgecolor=c, linewidth=1.6, zorder=3)
    dx, dy = OFF.get(r.cell_id, (6, 0))
    ax.annotate(LAB.get(r.cell_id, str(r.cell_id)), (r.x, r.delta_pp), xytext=(dx, dy), textcoords="offset points", fontsize=6.8,
                ha="left" if dx > 0 else "right", va="center", color="#191919")
ylo = -45
for _, r in unm.iterrows():
    ax.plot([r.x, r.x], [ylo + 1, ylo + 5], color=COL.get(r.valve_final, COL["UNKNOWN"]), lw=1.2, alpha=0.8)
ax.text(1.04, ylo + 3, f"{len(unm)} cells not\nyet measured", fontsize=6.5, color="#666666", va="center", ha="right")
ax.set_xlim(-0.04, 1.06); ax.set_ylim(ylo, 90)
ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.set_xlabel("Share already meeting the requirement before it applied")
ax.set_ylabel("Delivered change in the required quantity\nbeyond the counterfactual (percentage points)")
for x0, x1, t in [(-0.04, 1/3, "binding"), (1/3, 2/3, "intermediate"), (2/3, 1.06, "slack")]: ax.text((x0+x1)/2, 86, t, ha="center", fontsize=7, color="#666666")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
ax.set_title("a  Ex-ante slack, legal valves and delivery", loc="left", fontsize=8, color="#191919")
h = [Line2D([], [], marker="o", ls="", markerfacecolor=COL["CLOSED"], markeredgecolor=COL["CLOSED"], label="Valve closed"),
     Line2D([], [], marker="o", ls="", markerfacecolor=COL["OPEN"], markeredgecolor=COL["OPEN"], label="Valve open"),
     Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#666666", markeredgewidth=1.6, label="Before–after only (no counterfactual)")]
ax.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, 0.96), frameon=False, fontsize=6.8)
# panel b
bx = fig.add_subplot(gs[1]); bnd = d[(d.class_final == "binding") & d.headroom_closed.notna() & d.valve_final.isin(["CLOSED", "OPEN"])]
for i, k in enumerate(["CLOSED", "OPEN"]):
    s = bnd[bnd.valve_final == k]
    for j, (_, r) in enumerate(s.sort_values("headroom_closed").iterrows()):
        filled = r.counterfactual in ("comparison", "trend")
        bx.scatter(i + (j - (len(s)-1)/2)*0.09, 100*r.headroom_closed, s=40, facecolor=COL[k] if filled else "white", edgecolor=COL[k], linewidth=1.6, zorder=3)
    if len(s): bx.plot([i - 0.28, i + 0.28], [100*s.headroom_closed.median()]*2, color="#191919", lw=1.2, zorder=4)
bx.axhline(0, color="#999999", lw=0.8, zorder=0)
bx.set_xticks([0, 1]); bx.set_xticklabels([f"Closed\n(n={int((bnd.valve_final=='CLOSED').sum())})", f"Open\n(n={int((bnd.valve_final=='OPEN').sum())})"])
bx.set_xlim(-0.6, 1.6); bx.set_ylabel("Share of headroom closed (%)")
for sp in ["top", "right"]: bx.spines[sp].set_visible(False)
bx.set_title("b  Binding cells: headroom closed", loc="left", fontsize=8, color="#191919")
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig1_atlas_test.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
