"""R45f: main figure. One funnel in absolute Gt CO2e of world public-procurement emissions (OECD ICIO 2022, primary),
from all procurement emissions down to numeric requirements whose threshold is above pre-rule practice.
Each bar is stacked: tracker-assessed jurisdictions (blue), China (orange, primary-statute supplement); the top bar
also shows jurisdictions not assessed (grey). Whiskers: pre-specified coder interval (both coders vs either coder) on
assessed + China. EXIOBASE central shown as an open marker (MRIO sensitivity).
Inputs: results/revival/r45_statute_coverage.json, r45_denominator.json. Outputs: results/revival/figures/fig_funnel_gt.{png,svg}"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
R = json.load(open(RES/"r45_statute_coverage.json")); D = json.load(open(RES/"r45_denominator.json"))
c, IV, ex = R["icio"]["central"], R["icio"]["interval"], R["exiobase"]["central"]
BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#c9c9c9", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": INK, "axes.labelcolor": INK, "svg.fonttype": "none"})
world = c["denominators_Gt"]["world"]; ass = c["denominators_Gt"]["assessed"]; cn = c["china_Gt"]
layers = [("paper", "Rule listed and in force"), ("binding", "Rule binds public buyers"),
          ("env", "Rule requires environmental content"), ("numeric", "Requirement is numeric"),
          ("numeric_binds_beyond_practice", "Numeric threshold above\npre-rule practice")]
fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
rows = [("All public-procurement emissions", ass, cn, world - ass - cn, None)]
for k, lab in layers:
    a = c[k]["Gt"]; ch = c[k]["incl_china_Gt"] - a
    rows.append((lab, a, ch, 0.0, (IV[k]["incl_china_Gt"][0], IV[k]["incl_china_Gt"][1], ex[k]["incl_china_Gt"])))
n = len(rows)
for i, (lab, a, ch, rest, rng) in enumerate(rows):
    y = n - 1 - i
    ax.barh(y, a, color=BLUE, height=0.62, edgecolor="white", linewidth=1)
    ax.barh(y, ch, left=a, color=ORANGE, height=0.62, edgecolor="white", linewidth=1)
    if rest > 0: ax.barh(y, rest, left=a + ch, color=GREY, height=0.62, edgecolor="white", linewidth=1)
    tot = a + ch
    if rng is not None:
        l_, u_, e_ = rng
        if u_ - l_ > 1e-3:
            ax.plot([l_, u_], [y, y], color=INK, lw=0.9); ax.plot([l_, l_], [y - 0.12, y + 0.12], color=INK, lw=0.9); ax.plot([u_, u_], [y - 0.12, y + 0.12], color=INK, lw=0.9)
        ax.scatter([e_*world/R["exiobase"]["central"]["denominators_Gt"]["world"]], [y], s=16, facecolor="white", edgecolor=INK, lw=0.8, zorder=4)
        xt = max(u_, tot, e_*world/R["exiobase"]["central"]["denominators_Gt"]["world"]) + 0.12
        ax.text(xt, y, f"{tot:.2f} Gt  ({100*tot/world:.1f}% of world)", va="center", fontsize=7, color=INK)
    else:
        ax.text(world + 0.08, y, f"{world:.1f} Gt", va="center", fontsize=7, color=INK)
ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in rows][::-1])
ax.set_xlim(0, world*1.32); ax.set_xlabel("Gt CO$_2$e per year (2022)")
for sp in ["top", "right", "left"]: ax.spines[sp].set_visible(False)
ax.tick_params(axis="y", length=0); ax.grid(axis="x", color="#eeeeee", lw=0.6); ax.set_axisbelow(True)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
ax.legend(handles=[Patch(color=BLUE, label=f"Tracker-assessed jurisdictions ({100*ass/world:.0f}% of emissions)"),
                   Patch(color=ORANGE, label=f"China, primary statutes ({100*cn/world:.0f}%)"),
                   Patch(color=GREY, label="Not assessed"),
                   Line2D([], [], color=INK, lw=0.9, label="Coder interval (both / either coder)"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=INK, label="EXIOBASE, rescaled to ICIO total")],
          loc="lower right", frameon=False, fontsize=6.6)
ax.set_title(f"Public-procurement emissions covered by climate-procurement rules, coded from legal text "
             f"(denominator {D['primary_Gt']:.1f} Gt; range {D['range_Gt'][0]:.1f}–{D['range_Gt'][1]:.1f} Gt)",
             loc="left", fontsize=8, color=INK)
FIG.mkdir(exist_ok=True)
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig_funnel_gt.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
