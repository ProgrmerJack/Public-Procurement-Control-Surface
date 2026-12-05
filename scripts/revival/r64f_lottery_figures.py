#!/usr/bin/env python3
"""Draw the two lottery figures for the manuscript from stored results only.

Reads:  results/revival/r64e_effect_by_quarter.csv
        results/revival/r65_published_benefit.json
Writes: figures/fig_lottery_by_quarter.{png,svg}
        figures/fig_lottery_benefit_by_county.{png,svg}

No estimate is recomputed here; every plotted number is read from the two files
(percentages are the stored shares x 100, benefits the stored dollars / 1000).
Colours: categorical slots 1 (blue) and 2 (orange) of the validated default palette
(light mode, surface #ffffff); text uses the ink tokens, never a series colour.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[2]
CSV = ROOT / "results/revival/r64e_effect_by_quarter.csv"
JSN = ROOT / "results/revival/r65_published_benefit.json"
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)

MM = 1 / 25.4
BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1 and 2 (light)
INK, INK2 = "#191919", "#666666"             # primary / secondary text
GRID, AXIS, SURFACE = "#e7e7e7", "#c2c2c2", "#ffffff"


def tint(hex_colour, keep=0.55):
    """Lighter version of a hue (mix with the white surface)."""
    rgb = [int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c * keep + 255 * (1 - keep)):02x}" for c in rgb)


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 7.5,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8,
    "axes.labelcolor": INK2, "axes.labelsize": 8,
    "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.major.size": 3, "ytick.major.size": 3,
    "text.color": INK,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "svg.fonttype": "path",
})


def tidy(ax, grid_axis):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8, linestyle="-")


def save(fig, stem):
    fig.savefig(OUT / f"{stem}.png", dpi=300)
    fig.savefig(OUT / f"{stem}.svg")


# --------------------------------------------------------------------------------------
# Figure 1: share of districts with an electric school bus, by quarter
# --------------------------------------------------------------------------------------
def figure1():
    # by-quarter series on the main sample (R69 item 2): 369 selected, 889 non-selected
    import json as _json
    _t = _json.load(open(OUT.parent / "results" / "revival" / "r69_main_table.json"))["item2_by_quarter"]["table"]
    d = pd.DataFrame(_t).rename(columns={"e_share_selected": "b_share_selected",
                                         "e_share_non_selected": "b_share_non_selected"})
    assert int(d["a_selected_of"].iloc[0]) == 369 and int(d["a_non_selected_of"].iloc[0]) == 889
    q = d["quarter"].tolist()
    x = list(range(len(q)))
    pct = lambda col: (d[col] * 100).tolist()
    series = [  # (column, colour, dashed, label stem)
        ("a_share_selected", BLUE, False, "Selected: delivered"),
        ("b_share_selected", BLUE, True, "Selected: any stage"),
        ("a_share_non_selected", ORANGE, False, "Not selected: delivered"),
        ("b_share_non_selected", ORANGE, True, "Not selected: any stage"),
    ]

    fig = plt.figure(figsize=(140 * MM, 80 * MM))
    ax = fig.add_axes([15 / 140, 15 / 80, 76 / 140, 63 / 80])
    tidy(ax, "y")
    ax.set_xlim(-0.6, len(q) - 1)
    ax.set_ylim(0, 100)
    ax.set_yticks(range(0, 101, 20))
    ax.set_xticks(x[::2])
    ax.set_xticklabels(q[::2], fontsize=7)
    ax.set_ylabel("Districts with an electric school bus (%)")

    # reference line at the first quarter (results announced)
    ax.axvline(0, color=INK2, linewidth=0.8, zorder=1)
    ax.text(0.15, 96, "Lottery results announced, October 2022", fontsize=7, color=INK2,
            va="center", ha="left")

    placed = {}
    # label heights (data units); selected pair is offset because the lines end 1.4 points apart
    label_y_override = {"b_share_selected": 92.0, "a_share_selected": 77.0}
    xe = x[-1]
    for col, colour, dashed, stem in series:
        y = pct(col)
        line_colour = tint(colour) if dashed else colour
        ax.plot(x, y, color=line_colour, linewidth=2 if not dashed else 1.8,
                linestyle=(0, (4, 2.2)) if dashed else "-", solid_capstyle="round",
                zorder=3 if not dashed else 2)
        ly = label_y_override.get(col, y[-1])
        # connector (gray hairline) + short key stub in the series style, then the text
        ax.plot([xe, xe + 0.35], [y[-1], ly], color=INK2, linewidth=0.6, clip_on=False, zorder=1)
        ax.plot([xe + 0.35, xe + 0.95], [ly, ly], color=line_colour, linewidth=2 if not dashed else 1.8,
                linestyle=(0, (3, 1.8)) if dashed else "-", clip_on=False, solid_capstyle="butt")
        ax.text(xe + 1.1, ly, f"{stem} {y[-1]:.0f}%", va="center", ha="left",
                fontsize=7.5, color=INK, clip_on=False)
        placed[stem] = (y[-1], d[col].iloc[-1])

    fig.text(15 / 140, 3.5 / 80,
             "369 selected and 889 non-selected priority districts; adoption data to 2025 Q4.",
             fontsize=7, color=INK2, ha="left", va="center")
    save(fig, "fig_lottery_by_quarter")
    plt.close(fig)
    print("Figure 1 values placed (label %, source share):")
    for k, (p, s) in placed.items():
        print(f"  {k:26s} {p:.1f}%  source {s}")


# --------------------------------------------------------------------------------------
# Figure 2: where the lottery's buses went and the published benefit per bus
# --------------------------------------------------------------------------------------
def figure2():
    j = json.load(open(JSN))
    classes = ["Large central metro", "Large fringe metro", "Medium metro", "Small metro",
               "Micropolitan", "Non-core"]
    names = ["Large central metro", "Large fringe metro", "Medium metro", "Small metro",
             "Micropolitan", "Rural (non-core)"]
    shares = [j["class_table"]["classes"][c]["share_of_additional_buses"] * 100 for c in classes]
    res = j["benefits"]["results"]["base"]
    tot = lambda key: [res[key]["groups"][c]["total"]["benefit_usd_per_additional_bus"] / 1000 for c in classes]
    my2010, my2005, fleet17 = tot("MY2010"), tot("MY2005"), tot("fleet2017")
    cost = j["benefits"]["incremental_cost_published"] / 1000
    # federal dollars per additional bus: the agency's current awards on the main sample (R69 item 7), not the award at selection
    import json as _json, os as _os
    _r69 = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "results", "revival", "r69_main_table.json")))
    fed_src = _r69["item7_dollars_per_additional_bus"]["bases"]["agency_current_total_awarded_(absent_selectees_count_zero)"]["point"]
    fed = fed_src / 1000
    assert cost == 156 and round(fed) == 425
    assert all(a < b < c for a, b, c in zip(my2010, fleet17, my2005))

    n = len(classes)
    ypos = list(range(n))
    W, H = 180, 100
    fig = plt.figure(figsize=(W * MM, H * MM))
    bottom, height = 22 / H, 62 / H
    axL = fig.add_axes([34 / W, bottom, 38 / W, height])
    axR = fig.add_axes([80 / W, bottom, 95 / W, height], sharey=axL)

    # left: share of additional buses
    tidy(axL, "x")
    axL.barh(ypos, shares, height=0.42, color=BLUE, zorder=3)
    for yp, s in zip(ypos, shares):
        axL.text(s + 0.6, yp, f"{s:.0f}%", va="center", ha="left", fontsize=7.5, color=INK)
    axL.set_xlim(0, 28)
    axL.set_xticks([0, 10, 20])
    axL.set_ylim(n - 0.5, -0.5)
    axL.set_yticks(ypos)
    axL.set_yticklabels(names, color=INK)
    axL.spines["left"].set_color(AXIS)
    axL.set_xlabel("Share of additional buses (%)")

    # right: benefit range per class
    tidy(axR, "x")
    plt.setp(axR.get_yticklabels(), visible=False)
    axR.tick_params(axis="y", length=0)
    for yp, lo, mid, hi in zip(ypos, my2010, fleet17, my2005):
        axR.plot([lo, hi], [yp, yp], color=BLUE, linewidth=1.6, solid_capstyle="round", zorder=3)
    kw = dict(markeredgecolor=SURFACE, markeredgewidth=0.9, linestyle="none", zorder=4)
    axR.plot(my2010, ypos, marker="o", markersize=6, color=BLUE, **kw)
    axR.plot(my2005, ypos, marker="s", markersize=5.5, color=BLUE, **kw)
    axR.plot(fleet17, ypos, marker="D", markersize=5.5, color=ORANGE, **kw)
    axR.set_xlim(0, 500)
    axR.set_xticks(range(0, 501, 100))
    axR.set_xlabel("Published benefit per bus (thousand 2022 US$)")

    for xv, text, ha, dx, yt in [(cost, "Extra lifetime cost of an\nelectric bus, $156,000", "left", 6, 4.5),
                             (fed, "Federal award per\nadditional bus, $425,000", "right", -6, 2.0)]:
        axR.axvline(xv, color=INK2, linewidth=0.8, zorder=2)
        axR.text(xv + dx, yt, text, fontsize=7, color=INK, ha=ha, va="center", linespacing=1.25)

    handles = [
        Line2D([], [], marker="o", markersize=6, color=BLUE, markeredgecolor=SURFACE, linestyle="none"),
        Line2D([], [], marker="s", markersize=5.5, color=BLUE, markeredgecolor=SURFACE, linestyle="none"),
        Line2D([], [], marker="D", markersize=5.5, color=ORANGE, markeredgecolor=SURFACE, linestyle="none"),
    ]
    leg = fig.legend(handles, ["replacing a 2010 bus", "replacing a 2005 bus",
                               "replacing the average 2017 bus"],
                     loc="lower left", bbox_to_anchor=(34 / W, (22 + 62 + 3) / H), ncol=3,
                     frameon=False, fontsize=7, handletextpad=0.2, columnspacing=0.9,
                     borderpad=0, borderaxespad=0)
    for t in leg.get_texts():
        t.set_color(INK)

    fig.text(8 / W, 5.5 / H,
             "Benefit values from one published valuation (ambient air pollution and climate);\n"
             "values for 2005 and 2010 buses derived from its per-mile figures.",
             fontsize=7, color=INK2, ha="left", va="center", linespacing=1.3)
    save(fig, "fig_lottery_benefit_by_county")
    plt.close(fig)

    print("Figure 2 values placed (share %, benefit thousand US$: 2010 / 2017 avg / 2005):")
    for nm, s, a, b, c in zip(names, shares, my2010, fleet17, my2005):
        print(f"  {nm:20s} share {s:5.2f}%  {a:7.2f} / {b:7.2f} / {c:7.2f}")
    print(f"  reference lines: cost {cost:.0f}k (source {j['benefits']['incremental_cost_published']}), "
          f"federal award {fed:.3f}k (source {fed_src}; "
          f"label rounds to $425,000)")


if __name__ == "__main__":
    figure1()
    figure2()
