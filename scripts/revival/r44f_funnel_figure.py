"""R44f — Figure: the carbon-weighted green public procurement integrity funnel.
Inputs: results/revival/r44d_carbon_coverage.json, r44c_procurement_footprint.json.
Panel a: world public-procurement emissions (EXIOBASE 2022 + OECD GHGFP for 12 RoW jurisdictions) by evidence status.
Panel b: share of assessed procurement emissions covered at each layer; central dot, lower-upper scenario range;
blue = tracker-assessed jurisdictions (Oxford CPM surveys), orange = adding China (verified primary statutes).
Outputs: results/revival/figures/fig_funnel.{png,svg}"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
R = json.load(open(RES/"r44d_carbon_coverage.json")); C = json.load(open(RES/"r44c_procurement_footprint.json"))
m = R["main_proc_lo"]; cn = R["china_supplement"]; den = m["denominators_pct_world"]
BLUE, ORANGE, GREY, LGREY = "#257de0", "#f47230", "#8c8c8c", "#c9c9c9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "xtick.color": "#666666",
                     "ytick.color": "#191919", "axes.labelcolor": "#191919", "svg.fonttype": "none"})
fig = plt.figure(figsize=(7.2, 4.4), dpi=150); gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 3.1], hspace=0.35)
# panel a
ax = fig.add_subplot(gs[0]); left = 0
segs = [("Assessed via policy-tracker surveys", den["assessed"], BLUE, "white"),
        ("China (primary statutes)", den["china_unsurveyed"], ORANGE, "white"),
        ("Unsurveyed", den["other_unsurveyed_TR_ARG_THA_NGA"], GREY, "#191919"),
        ("Unresolved / outside", den["RoW_remainder_nonCPM_and_KEN_ETH_RWA_TZA"] + den["outside_frame_resolved"], LGREY, "#191919")]
small = 0
for lab, w, c, tc in segs:
    ax.barh(0, w, left=left, color=c, edgecolor="white", linewidth=2, height=0.6)
    if w > 8: ax.text(left + w/2, 0, f"{lab}\n{w:.0f}%", ha="center", va="center", fontsize=7, color=tc)
    else:
        ax.annotate(f"{lab} {w:.0f}%", (left + w/2, -0.3), xytext=(left + w/2 - 1, -0.62 - 0.32*small), textcoords="data",
                    ha="right", va="center", fontsize=6.5, color="#191919", arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.5))
        small += 1
    left += w
ax.set_xlim(0, 101); ax.set_ylim(-1.35, 0.6); ax.axis("off")
tot = C["procurement_Gt"]; hi = C["procurement_construction_weighted_upper_Gt"]
ax.set_title(f"a  Public-procurement emissions, {tot[0]:.1f}–{hi:.1f} Gt CO$_2$e ({C['procurement_share_pct'][0]:.0f}–"
             f"{C['procurement_construction_weighted_upper_share_pct']:.0f}% of global footprint): evidence status",
             loc="left", fontsize=8, color="#191919", pad=4)
# panel b
bx = fig.add_subplot(gs[1])
layers = [("paper", "Any rule on paper", None), ("mandatory", "Applies mandatorily to buyers", None),
          ("env_required_scope_weighted", "Requires environmental content\n(survey tick, product-scope weighted)", None),
          ("narrative_scope_weighted", "Requirement confirmed in\nthe firm's legal narrative", None),
          ("numeric_scope_weighted", "Numeric requirement", None)]
for i, (key, lab, _) in enumerate(layers):
    y = len(layers) - 1 - i
    for off, src, col, fld in [(0.14, m, BLUE, "pct_assessed"), (-0.14, cn, ORANGE, "pct_assessed_incl_china")]:
        lo, ce, up = (src[s][key][fld] for s in ["lower", "central", "upper"])
        bx.plot([lo, up], [y + off]*2, color=col, lw=2.2, alpha=0.45, solid_capstyle="round")
        bx.scatter([ce], [y + off], s=42, color=col, zorder=3, edgecolor="white", linewidth=0.8)
        bx.text(up + 1.2, y + off, f"{ce:.0f}%", va="center", fontsize=6.8, color="#191919")
bx.set_yticks(range(len(layers))); bx.set_yticklabels([l[1] for l in layers][::-1])
bx.set_xlim(0, 110); bx.set_xlabel("Share of assessed public-procurement emissions covered (%)")
bx.tick_params(axis="y", length=0); bx.grid(axis="x", color="#eeeeee", lw=0.6); bx.set_axisbelow(True)
for sp in ["top", "right", "left"]: bx.spines[sp].set_visible(False)
z = R["unknown_baseline_band_Z"]["central"]; zp = 100*z["Z_Gt"]/z["numeric_scope_weighted_Gt_total"]
bx.annotate(f"{zp:.0f}% of this has no measured\npre-rule baseline", (m["central"]["numeric_scope_weighted"]["pct_assessed"], 0.14),
            xytext=(70, 0.72), textcoords="data", fontsize=6.8, color="#191919", ha="left", va="center",
            arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.6))
bx.set_title("b  Coverage by layer (dot = central scenario; line = lower–upper scenarios)", loc="left", fontsize=8, color="#191919")
bx.legend(handles=[Line2D([], [], marker="o", ls="-", color=BLUE, label=f"Tracker-assessed jurisdictions ({den['assessed']:.0f}% of world)"),
                   Line2D([], [], marker="o", ls="-", color=ORANGE, label=f"Adding China ({den['assessed'] + den['china_unsurveyed']:.0f}% of world)")],
          loc="upper left", frameon=False, fontsize=6.8)
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig_funnel.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
