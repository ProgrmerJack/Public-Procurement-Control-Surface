"""R45f: main figure (static, 180 mm wide, two panels). Every number is read from results/revival/r45_statute_coverage.json (OECD ICIO 2022, central
codes); none is typed in.
(a) The funnel in Gt CO2e per year on one x-axis: all public-procurement emissions (assessed jurisdictions / China / not assessed); then rule listed and in
    force, rule binds public buyers, rule requires environmental content, requirement is numeric. Each bar is stacked assessed jurisdictions (excl. China)
    + China; the whisker is the pre-specified coder A/B interval (both coders vs either coder) on the total including China; the unfilled outlined bar under
    each bar is the law-firm surveys' value for the same layer EXCLUDING China (key tracker_layers -> excl_china; the surveys do not cover China), so it is
    to be read against the blue (assessed excl. China) part only.
(b) Zoom on the numeric layer (own x-axis in Gt; the whole axis is the last bar of (a)): row 1 splits it by the verdict on 'numeric threshold above
    pre-rule practice' (binds / partly / no baseline found / slack); row 2 splits the binds + partly emissions by monitored-compliance status (met / part-met / no change / reported, not on the rule's measure /
    unmonitored / too recent; the fourth is the status 'reported, not comparable' of the protocol correction of 2026-12-05).
Colour: categorical slots of the reference palette in fixed order (blue, orange | violet, aqua | green, yellow, red) plus two neutral greys for 'no
information' classes; each adjacent chain was run through the dataviz skill's validate_palette.js (results in the report). The 'reported, not on the
rule's measure' status is a hatched neutral (a seventh hue, magenta, next to red fails the normal-vision floor, 14.3 < 15); the mid grey is #6e6e6e
(the earlier #8a8a8a failed the floor next to aqua: 14.9, deutan 6.2). Text uses ink colours only. Outputs: results/revival/figures/fig_funnel_gt.{png,svg}"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
R = json.load(open(RES/"r45_statute_coverage.json"))["icio"]
c, IV, TR = R["central"], R["interval"], R["tracker_layers"]
VC = c["verdict_classes"]["central"]
den = c["denominators_Gt"]; world, ass, cn = den["world"], den["assessed"], c["china_Gt"]

SURF, INK, MUTED, GRID = "#ffffff", "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE = "#257de0", "#f47230"                                        # slots 1, 2: assessed (excl. China), China
VIOLET, AQUA = "#6a4ce2", "#00b894"                                        # slots 7, 3: verdict binds, partly
GREEN, YELLOW, RED = "#008a17", "#f2a600", "#ec4647"                      # slots 6, 4, 8: met, part-met, no change
GREY_MID, GREY_LIGHT = "#6e6e6e", "#c9c9c9"                               # neutral: no information (not assessed / no baseline / unmonitored), too recent / slack
mm = 1/25.4
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 7, "axes.edgecolor": "#c2c2c2", "xtick.color": MUTED, "ytick.color": INK,
                     "axes.labelcolor": MUTED, "svg.fonttype": "none", "hatch.linewidth": 0.6, "axes.linewidth": 0.6})

fig = plt.figure(figsize=(180*mm, 158*mm), dpi=200, facecolor=SURF)
gs = fig.add_gridspec(4, 1, height_ratios=[5.2, 0.75, 1.25, 1.75], hspace=0.22, left=0.235, right=0.975, top=0.955, bottom=0.075)
axa, axb1, axb2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[2]), fig.add_subplot(gs[3])
GAP = dict(edgecolor=SURF, linewidth=1.2)                                  # surface-coloured gap between touching segments

def style(ax, left=True):
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    if not left: ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", length=2.5, width=0.6)
    ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)

def txt_w(ax, s, size):
    t = ax.text(0, 0, s, fontsize=size, alpha=0); fig.canvas.draw()
    w = t.get_window_extent().width; t.remove(); return w

# ------------------------------------------------------------------ panel a
LAY = [("paper", "Rule listed and in force"), ("binding", "Rule binds public buyers"),
       ("env", "Rule requires environmental content"), ("numeric", "Requirement is numeric")]
rows = [("all", "All public-procurement\nemissions")] + LAY
H, HG = 0.52, 0.19                                                          # bar height, ghost-bar height
n = len(rows); ytick = []
for i, (k, lab) in enumerate(rows):
    y = (n - 1 - i)*1.0
    ytick.append(y)
    if k == "all":
        axa.barh(y, ass, color=BLUE, height=H, **GAP); axa.barh(y, cn, left=ass, color=ORANGE, height=H, **GAP)
        axa.barh(y, world - ass - cn, left=ass + cn, color=GREY_LIGHT, height=H, **GAP)
        axa.text(world + 0.1, y, f"{world:.2f}", va="center", fontsize=7, color=INK)
        continue
    a, tot = c[k]["Gt"], c[k]["incl_china_Gt"]; ch = tot - a
    axa.barh(y, a, color=BLUE, height=H, **GAP); axa.barh(y, ch, left=a, color=ORANGE, height=H, **GAP)
    lo, hi = IV[k]["incl_china_Gt"]
    if hi - lo > 1e-6:
        for xx in (lo, hi): axa.plot([xx, xx], [y - 0.13, y + 0.13], color=INK, lw=0.8, solid_capstyle="butt", zorder=5)
        axa.plot([lo, hi], [y, y], color=INK, lw=0.8, zorder=5)
    tk = TR[k]["excl_china"]["Gt"]; yg = y - H/2 - HG/2 - 0.06
    axa.barh(yg, tk, height=HG, facecolor="none", edgecolor=INK, linewidth=0.7, zorder=4)
    axa.text(max(tot, hi) + 0.1, y, f"{tot:.2f}", va="center", fontsize=7, color=INK)
    axa.text(tk + 0.1, yg, f"{tk:.2f}", va="center", fontsize=6.3, color=MUTED)
axa.set_yticks(ytick); axa.set_yticklabels([lab for _, lab in rows])
axa.set_xlim(0, world*1.09); axa.set_ylim(-0.75, n - 1 + 0.55)
axa.set_xlabel("Gt CO$_2$e per year (OECD ICIO 2022, central codes)", fontsize=7)
axa.text(max(c["numeric"]["incl_china_Gt"], IV["numeric"]["incl_china_Gt"][1]) + 0.55, 0, "zoomed in (b)", va="center", fontsize=6.3, color=MUTED, style="italic")
style(axa, left=False)
axa.legend(handles=[Patch(facecolor=BLUE, label=f"Assessed jurisdictions, excl. China"), Patch(facecolor=ORANGE, label="China"), Patch(facecolor=GREY_LIGHT, label="Not assessed"),
                    Line2D([], [], color=INK, lw=0.8, marker="|", markersize=6, label="Coder A/B interval (both vs either coder)"),
                    Patch(facecolor="none", edgecolor=INK, linewidth=0.7, label="Law-firm surveys, same layer (surveys do not cover China)")],
           loc="lower right", bbox_to_anchor=(1.0, 0.03), frameon=False, fontsize=6.6, handlelength=1.6, labelcolor=INK, borderaxespad=0.2)
axa.set_title("a  Public-procurement emissions covered by climate-procurement rules, by funnel layer", loc="left", fontsize=7.5, color=INK, fontweight="bold", pad=5)

# ------------------------------------------------------------------ panel b
numtot = VC["numeric_layer"]["incl_china"]["Gt"]
xmax = numtot*1.16
CL = VC["classes"]; CP = VC["compliance"]
verd = [("binds", "Binds", VIOLET, None), ("partly", "Partly", AQUA, None), ("unknown", "No baseline found", GREY_MID, None), ("slack", "Slack", GREY_LIGHT, "////")]
stat = [("met", "Met", GREEN, None), ("part-met", "Part-met", YELLOW, None), ("not moved", "No change", RED, None), ("reported, not comparable", "Reported, not on the rule's measure", GREY_LIGHT, "\\\\\\\\"), ("unmonitored", "Unmonitored", GREY_MID, None), ("too recent", "Too recent", GREY_LIGHT, None)]
vals1 = [CL[k]["incl_china"]["Gt"] for k, *_ in verd]
vals2 = [CP["binds"]["statuses"][k]["incl_china"]["Gt"] + CP["partly"]["statuses"][k]["incl_china"]["Gt"] for k, *_ in stat]
bp = VC["nested"]["binds_partly"]["incl_china"]["Gt"]

fmt = lambda v: f"{v:.3f}" if v < 0.01 else f"{v:.2f}"
def stack(ax, items, vals, total, name, ylo=-0.95):
    left = 0.0; H2 = 0.5
    for (k, lab, col, hatch), v in zip(items, vals):
        if v > 0:
            ax.barh(0, v, left=left, color=col, height=H2, hatch=hatch, **({"edgecolor": SURF, "linewidth": 1.2} if hatch is None else {"edgecolor": "#9a9a9a", "linewidth": 0.0}))
            if hatch is not None: ax.barh(0, v, left=left, color="none", height=H2, edgecolor=SURF, linewidth=1.2)
        left += v
    ax.text(left + xmax*0.012, 0, f"{left:.2f}", va="center", fontsize=7, color=INK)
    ax.set_xlim(0, xmax); ax.set_ylim(ylo, 0.7); ax.set_yticks([0]); ax.set_yticklabels([name]); style(ax, left=False)
    # value above each segment that is wide enough; the legend carries every value
    left = 0.0; fw = fig.get_figwidth()*fig.dpi*0.74
    for (k, lab, col, hatch), v in zip(items, vals):
        if v/xmax*fw > txt_w(ax, fmt(v), 6.5) + 8: ax.text(left + v/2, 0.30, fmt(v), ha="center", va="bottom", fontsize=6.5, color=INK)
        left += v
    return left

t1 = stack(axb1, verd, vals1, numtot, "Verdict on threshold vs\npre-rule practice")
t2 = stack(axb2, stat, vals2, bp, "Monitored compliance\n(binds + partly)", ylo=-1.55)
assert abs(t1 - numtot) < 1.5e-3 and abs(t2 - bp) < 1.5e-3, (t1, numtot, t2, bp)       # parts sum to the layer (rounded Gt)
axb1.tick_params(axis="x", labelbottom=False, bottom=False); axb1.spines["bottom"].set_visible(False)
axb2.set_xlabel("Gt CO$_2$e per year; panel b zooms in on the last bar of (a): its full length is the numeric layer", fontsize=7)
for ax, items, vals in ((axb1, verd, vals1), (axb2, stat, vals2)):
    hs = [Patch(facecolor=col, edgecolor="#9a9a9a" if h else col, hatch=h, linewidth=0.0, label=f"{lab} {fmt(v)}") for (k, lab, col, h), v in zip(items, vals)]
    ax.legend(handles=hs, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=3 if len(items) > 4 else len(items), frameon=False, fontsize=6.4, handlelength=1.1,
              columnspacing=1.0, handletextpad=0.4, labelcolor=INK, borderaxespad=0.0)
axb1.set_title("b  Zoom on the numeric layer: verdict above pre-rule practice, and monitored compliance of rules that bind or partly bind", loc="left", fontsize=7.5,
               color=INK, fontweight="bold", pad=5, x=-0.30)
FIG.mkdir(exist_ok=True)
for ext in ("png", "svg"): fig.savefig(FIG/f"fig_funnel_gt.{ext}", dpi=300 if ext == "png" else None, facecolor=SURF)
print("ok", {"numeric_layer_Gt": numtot, "verdict_Gt": vals1, "binds_partly_Gt": bp, "status_Gt": vals2})
