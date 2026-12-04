"""R39 — Figure 1 (v3): delivered change against headroom.
Panel a (cells, R35): x = headroom = target - pre-rule level of the required quantity (pp; <= 0 means the rule asked for
no more than existing practice), y = delivered change beyond the counterfactual (pp). Diagonal = full compliance (the
whole headroom closed); y = 0 = nothing delivered. Filled = comparison group or pre-rule trend; hollow = before-after only
(shown, excluded from all summaries). Slack-cell headroom: California state fleet = mean required share FY17/18-18/19
(17.5%) minus the trend forecast (32.8%); California ICT = 25% minus the 2020-22 baseline (26.0%). EU CVD is drawn as the
range across comparison sets (R38 sensitivity: rich non-EU CH/NO/IS -15.5 pp; Switzerland alone -8.9; all non-EU excl.
TR/UA -0.9), at the EU27 headroom. Ferries: battery share of car-ferry energy (MarU), ITT.
Panels b, c (units, R38): raw change against headroom for covered units (CA ICT agencies; EU member states) and
comparison units given the same placebo target; diagonal = full compliance.
Outputs: results/revival/figures/fig1_headroom.{png,svg}"""
import json
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
dm = pd.read_csv(RES/"r35_delivery_measures.csv"); at = pd.read_csv(RES/"slack_atlas_adjudicated.csv")[["cell_id", "class_final"]]
d = dm.merge(at, on="cell_id")
d.loc[d.cell_id == 40, "headroom_pp"] = 17.5 - 32.8; d.loc[d.cell_id == 3, "headroom_pp"] = 25.0 - 26.0
COL = {"binding": "#257de0", "intermediate": "#00b894", "slack": "#f47230"}
LAB = {7: "Norway ferries", 10: "US federal ZEV", 6: "EU CVD buses", 4: "EGalim organic", 5: "EGalim quality+organic",
       11: "Norway 30% rule", 3: "California ICT", 37: "Connecticut buses", 36: "Maryland MTA", 40: "California state fleet", 21: "Japan GPA (median)"}
TXT = {7: (101, 36), 10: (101, -4), 4: (60, -8), 5: (79, 27), 11: (30, 30), 3: (-5, 16), 37: (53, 62), 36: (96, -30),
       40: (-5, -14), 21: (75, 44), 6: (22, -24)}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "xtick.color": "#666666",
                     "ytick.color": "#666666", "axes.labelcolor": "#191919", "svg.fonttype": "none"})
fig = plt.figure(figsize=(7.2, 5.6), dpi=150); gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1], hspace=0.5, wspace=0.25)
ax = fig.add_subplot(gs[0, :])
xx = np.array([-25, 105]); ax.plot(xx, xx, color="#bbbbbb", lw=0.9, ls=(0, (4, 3)), zorder=0)
ax.text(78, 84, "full compliance\n(all headroom closed)", fontsize=6.5, color="#666666", ha="right")
ax.axhline(0, color="#999999", lw=0.8, zorder=0); ax.axvline(0, color="#999999", lw=0.8, zorder=0)
ax.text(-1, -38, "← asked for no more\nthan existing practice", fontsize=6.5, color="#666666", ha="right")
ax.text(1, -38, "asked for more →", fontsize=6.5, color="#666666", ha="left")
for _, r in d.iterrows():
    c = COL[r.class_final]; filled = r.counterfactual in ("comparison", "trend")
    if r.cell_id == 6:
        ax.plot([r.headroom_pp]*2, [-15.5, -0.9], color=c, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter(r.headroom_pp, -8.9, s=40, facecolor=c, edgecolor=c, zorder=3)
    else:
        if r.se_pp == r.se_pp:
            ax.plot([r.headroom_pp]*2, [r.delta_pp - 1.96*r.se_pp, r.delta_pp + 1.96*r.se_pp], color=c, lw=1.4, alpha=0.55, zorder=2)
        ax.scatter(r.headroom_pp, r.delta_pp, s=46, facecolor=c if filled else "white", edgecolor=c, linewidth=1.6, zorder=3)
    tx, ty = TXT[r.cell_id]; y0 = -8.9 if r.cell_id == 6 else r.delta_pp
    ax.annotate(LAB[r.cell_id], (r.headroom_pp, y0), xytext=(tx, ty), textcoords="data", fontsize=6.8, ha="left" if tx > r.headroom_pp else "right",
                va="center", color="#191919", arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.5, shrinkA=1, shrinkB=4))
allx = pd.read_csv(RES/"fig1_slack_atlas_data.csv")   # all codable rules: headroom proxy 100 x (1 - ex-ante attainment)
for _, r in allx.iterrows():
    ax.plot([100*(1 - r.x)]*2, [-50, -45], color=COL.get(r.class_final, "#8c8c8c"), lw=1.1, alpha=0.85, clip_on=False)
ax.text(104, -40, f"rug: headroom of all {len(allx)} coded rules", fontsize=6.3, color="#666666", ha="right", va="center")
ax.set_xlim(-25, 105); ax.set_ylim(-50, 95)
ax.set_xlabel("Headroom: target minus pre-rule level of the required quantity (percentage points)")
ax.set_ylabel("Delivered change beyond the\ncounterfactual (percentage points)")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
ax.set_title("a  Rules (cells): delivered change against headroom", loc="left", fontsize=8, color="#191919")
h = [Line2D([], [], marker="o", ls="", markerfacecolor=COL[k], markeredgecolor=COL[k], label=k.capitalize()) for k in COL] + [
     Line2D([], [], marker="o", ls="", markerfacecolor="#666666", markeredgecolor="#666666", label="Against comparison or pre-rule trend"),
     Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#666666", markeredgewidth=1.6, label="Before–after only (not summarised)")]
ax.legend(handles=h, loc="upper left", frameon=False, fontsize=6.5, ncol=1)
u = pd.read_csv(RES/"r38_unit_headroom.csv"); J = json.load(open(RES/"r38_unit_headroom.json"))
for j, (ins, title) in enumerate([("ICT", "b  California ICT: transit agencies"), ("CVD", "c  EU CVD: countries (bus + coach)")]):
    bx = fig.add_subplot(gs[1, j]); s = u[u.instrument == ins]
    lim = (min(-60, s.h.min() - 5), max(30, s.h.max() + 5))
    bx.plot(lim, lim, color="#bbbbbb", lw=0.9, ls=(0, (4, 3)), zorder=0); bx.axhline(0, color="#999999", lw=0.8, zorder=0); bx.axvline(0, color="#999999", lw=0.8, zorder=0)
    sz = lambda n: 8 + 60*np.sqrt(n/s.n_post.max())
    cmp_ = s[s.treated == 0]; tr = s[s.treated == 1]
    bx.scatter(cmp_.h, cmp_.d, s=sz(cmp_.n_post), facecolor="#c4c4c4", edgecolor="white", linewidth=0.5, zorder=2)
    bx.scatter(tr.h, tr.d, s=sz(tr.n_post), facecolor=COL["binding"], edgecolor="white", linewidth=0.5, zorder=3)
    bx.set_xlim(*lim); bx.set_xlabel("Headroom (pp)", fontsize=7); bx.set_ylabel("Change, first 3 years (pp)", fontsize=7)
    for sp in ["top", "right"]: bx.spines[sp].set_visible(False)
    bx.set_title(title, loc="left", fontsize=8, color="#191919")
fig.legend(handles=[Line2D([], [], marker="o", ls="", markerfacecolor=COL["binding"], markeredgecolor="white", markersize=7, label="Covered by the rule"),
                    Line2D([], [], marker="o", ls="", markerfacecolor="#c4c4c4", markeredgecolor="white", markersize=7, label="Comparison (same placebo target)")],
           loc="lower center", bbox_to_anchor=(0.5, -0.03), ncol=2, frameon=False, fontsize=7)
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig1_headroom.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
