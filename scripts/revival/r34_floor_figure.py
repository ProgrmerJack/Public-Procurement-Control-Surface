"""R34 — Figure 2: award-level pivotality and the proposed EU 30% quality floor (COM(2026) 590 Art. 98(4)).
Inputs: results/revival/r29_quality_floor_policy.json and r23_pivotality.json (single-lot eForms awards, 2024-01 to
2026-11, n = 91,740 after cleaning). (a) award shares by evaluation regime. (b) P(winner is not the lowest tender) and
(c) premium of the winning tender over the lowest tender, each as a within-country contrast with 95% CIs (CRV1 by buyer).
The regime contrasts are associational, because buyers choose the regime. The green-criterion row compares awards with
and without a green criterion, within quality/cost awards, with country fixed effects (R23).
Outputs: results/revival/figures/fig2_floor_pivotality.{png,svg}"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RES = Path(__file__).resolve().parents[2]/"results"/"revival"; FIG = RES/"figures"
P = json.load(open(RES/"r29_quality_floor_policy.json")); Q = json.load(open(RES/"r23_pivotality.json"))
C = {"price_only": "#84b9f3", "q_lt30": "#2370cd", "q_ge30": "#0e3d7e", "missing": "#c4c4c4", "green": "#666666"}
LBL = {"price_only": "Price only", "q_lt30": "Quality <30%", "q_ge30": "Quality ≥30%", "missing": "Criteria not reported"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#666666", "xtick.color": "#666666",
                     "ytick.color": "#191919", "axes.labelcolor": "#191919", "svg.fonttype": "none"})
fig = plt.figure(figsize=(7.2, 3.9), dpi=150)
gs = fig.add_gridspec(2, 2, height_ratios=[0.75, 2.2], hspace=0.6, wspace=0.08)
# (a) shares
ax = fig.add_subplot(gs[0, :]); left = 0
for k in ["price_only", "q_lt30", "q_ge30", "missing"]:
    w = P["shares"][k]; ax.barh(0, w, left=left, color=C[k], edgecolor="white", linewidth=2, height=0.55)
    if w > 0.2:
        ax.text(left + w/2, 0, f"{LBL[k]} {w*100:.0f}%", ha="center", va="center", fontsize=7,
                color="white" if k in ("q_lt30", "q_ge30") else "#191919")
    else:
        ax.text(left + w/2, -0.36, f"{LBL[k]}\n{w*100:.0f}%", ha="center", va="top", fontsize=7, color="#191919")
    left += w
below = P["shares"]["price_only"] + P["shares"]["q_lt30"]
ax.annotate("", xy=(0, 0.48), xytext=(below, 0.48), arrowprops=dict(arrowstyle="-", color="#191919", lw=0.8))
ax.text(below/2, 0.56, f"Below the proposed 30% floor: {P['implied_if_all_below_floor_move_to_ge30']['share_of_awards_below_floor']*100:.0f}% "
        "of awards with reported criteria", ha="center", va="bottom", fontsize=7, color="#191919")
ax.set_xlim(0, 1); ax.set_ylim(-1.1, 0.9); ax.axis("off")
ax.set_title("a  Award-evaluation regime, eForms single-lot awards 2024–26 (n = 91,740)", loc="left", fontsize=8, color="#191919", pad=2)
# (b), (c) contrasts
est = P["within_cty_vs_price_only"]
rows = [("Green criterion vs none\n(within quality awards)", "green"), ("Quality <30%\nvs price only", "q_lt30"), ("Quality ≥30%\nvs price only", "q_ge30")]
g_nl = Q["quality_cost"]["non_lowest_cty_fe"]; g_pr = Q["quality_cost"]["log_premium_cty_fe"]
for j, (yv, title, xl, gv) in enumerate([("non_lowest", "b  Winner is not the lowest tender", "Difference (percentage points)", g_nl),
                                          ("prem", "c  Premium of winner over lowest tender", "Difference (% of lowest tender, log points × 100)", g_pr)]):
    ax = fig.add_subplot(gs[1, j])
    for i, (lab, k) in enumerate(rows):
        b, se = (gv["b"], gv["se"]) if k == "green" else (est[yv][k]["b"], est[yv][k]["se"])
        ax.plot([100*(b - 1.96*se), 100*(b + 1.96*se)], [i, i], color=C[k], lw=2, solid_capstyle="round")
        ax.scatter([100*b], [i], s=42, color=C[k], zorder=3, edgecolor="white", linewidth=1)
        ax.annotate(f"{100*b:+.1f}", (100*(b + 1.96*se), i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=7, color="#191919")
    ax.axvline(0, color="#999999", lw=0.8, zorder=0)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows] if j == 0 else [])
    ax.set_ylim(-0.6, len(rows) - 0.4); ax.tick_params(axis="y", length=0)
    ax.set_xlim(-2.5, 11.5) if j == 0 else ax.set_xlim(-0.6, 2.0)
    ax.set_xlabel(xl, fontsize=7); ax.set_title(title, loc="left", fontsize=8, color="#191919")
    for sp in ["top", "right", "left"]: ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color="#eeeeee", lw=0.6); ax.set_axisbelow(True)
imp = P["implied_if_all_below_floor_move_to_ge30"]
fig.text(0.01, -0.04, f"Implied by the contrasts if every award below the floor moved to ≥30% quality (no derogations): the winner would change in "
         f"{imp['additional_winner_changes_pp_of_all_awards']:.1f} percentage points more awards at a mean premium of +{imp['additional_mean_log_premium_all_awards']*100:.1f}%. "
         "Contrasts are within country, with 95% CIs clustered by buyer; regime contrasts are associational.",
         fontsize=6.5, color="#666666", ha="left", wrap=True)
for ext in ["png", "svg"]: fig.savefig(FIG/f"fig2_floor_pivotality.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
print("ok")
