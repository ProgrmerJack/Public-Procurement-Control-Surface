"""Figures for the Nature Sustainability revival (reads results/revival/*.json)."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; FIG = RES/"figures"; FIG.mkdir(exist_ok=True)
C = {"low": "#257de0", "mid": "#00b894", "high": "#f47230"}; INK = "#191919"; INK2 = "#666666"; GRID = "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 2})
r1 = json.load(open(RES/"r1_competition_erosion.json"))
r2 = json.load(open(RES/"r2_green_vs_competition.json")) if (RES/"r2_green_vs_competition.json").exists() else None
LAB = {"low": "Low carbon (≤0.20 kg/$)", "mid": "Mid (0.20–0.40)", "high": "High carbon (>0.40)"}

fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.6), constrained_layout=True)
# a: single-bid share by carbon tercile (country-equal weights)
s = r1["sb_by_tercile_country_equal"]
for t in ["low", "mid", "high"]:
    yrs = sorted(int(y) for y in s[t]); v = [100*s[t][str(y)] if str(y) in s[t] else 100*s[t][y] for y in yrs]
    ax[0].plot(yrs, v, color=C[t], marker="o", ms=3); ax[0].annotate(LAB[t].split(" (")[0], (yrs[-1], v[-1]), xytext=(3, 0), textcoords="offset points", va="center", fontsize=7, color=INK)
if r2:
    pass
ax[0].set_ylabel("Awards with a single bid (%)"); ax[0].set_xlim(2011.5, 2025.5); ax[0].set_title("a  Single bidding rose in every carbon tier", loc="left", fontsize=8, color=INK)
ax[0].text(2012, ax[0].get_ylim()[0]+0.5, "country-equal weights; TED 2012–2023", fontsize=6, color=INK2)
# b: share of cells rising + within-cell trend
tr = r1["within_cell_trend"]
xs = np.arange(3); w = 0.36
for i, per in enumerate(["2012-2016", "2017-2023"]):
    b = [tr[per][t]["pp_per_yr"] for t in ["low", "mid", "high"]]; e = [1.96*tr[per][t]["se"] for t in ["low", "mid", "high"]]
    ax[1].bar(xs+(i-0.5)*w, b, w*0.92, color=[C[t] for t in ["low", "mid", "high"]], alpha=0.45 if i == 0 else 1.0, yerr=e, ecolor=INK2, capsize=2, error_kw={"lw": 0.8})
ax[1].axhline(0, color=INK2, lw=0.8); ax[1].set_xticks(xs, ["Low", "Mid", "High"]); ax[1].set_ylabel("Within-market trend (pp per year)")
ax[1].set_title("b  Erosion is within markets", loc="left", fontsize=8, color=INK)
ax[1].text(-0.45, ax[1].get_ylim()[1]*0.92, "pale: 2012–16   solid: 2017–23", fontsize=6, color=INK2)
# c: share of procurement-embodied emissions awarded on a single bid
u = r1["uncontested_emissions"]; yrs = [d["year"] for d in u]
ax[2].plot(yrs, [100*d["sb_emis_share"] for d in u], color=INK, marker="o", ms=3, label="All sectors")
ax[2].plot(yrs, [100*d["sb_share_of_highC_emis"] for d in u], color=C["high"], marker="o", ms=3, label="High-carbon sectors")
ax[2].set_ylabel("Embodied emissions in single-bid awards (%)"); ax[2].legend(frameon=False, fontsize=7, loc="upper left")
ax[2].set_title("c  Uncontested carbon", loc="left", fontsize=8, color=INK)
for a_ in (ax[0], ax[2]): a_.set_xticks([2012, 2015, 2018, 2021])
ax[0].set_xlim(2011.5, 2026)
for a_ in ax: a_.tick_params(labelsize=7)
fig.savefig(FIG/"fig1_competition_erosion.png", dpi=300); fig.savefig(FIG/"fig1_competition_erosion.pdf")
print("fig1 ok")

if r2:
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8), constrained_layout=True)
    rows = [("Any green flag (primary)", r2["primary"]["green_i"]), ("  ×high-carbon interaction", r2["sec_het_high_carbon"]["green_i:high"]),
            ("Env. strategic objective (BT-06)", r2["components"]["envimp"]["envimp"]), ("EU/national GPP criteria (BT-805)", r2["components"]["gppf"]["gppf"]),
            ("Climate-mitigation aim (BT-774)", r2["components"]["clim"]["clim"]), ("Price-only award (comparator)", r2["components"]["price_only_i"]["price_only_i"])]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, r) in zip(y, rows):
        col = C["high"] if "Price" in lab else C["low"]
        ax[0].plot([100*r["ci"][0], 100*r["ci"][1]], [yi, yi], color=col, lw=2); ax[0].plot(100*r["b"], yi, "o", color=col, ms=6, mec="white", mew=1)
    ax[0].axvline(0, color=INK2, lw=0.8); ax[0].set_yticks(y, [r[0] for r in rows], fontsize=7); ax[0].grid(axis="y", visible=False)
    ax[0].set_xlabel("Change in single-bid probability (pp), within buyer"); ax[0].set_title("a  Green criteria coincide with more bidders", loc="left", fontsize=8, color=INK)
    s = r2["sb_by_tercile_green"]; xs = np.arange(3); w = 0.38
    for i, g in enumerate([False, True]):
        v = [100*next(x["mean"] for x in s if x["terc"] == t and x["green"] == g) for t in ["low", "mid", "high"]]
        bars = ax[1].bar(xs+(i-0.5)*w, v, w*0.92, color=[C[t] for t in ["low", "mid", "high"]], alpha=0.45 if not g else 1.0)
        for b_, vv in zip(bars, v): ax[1].text(b_.get_x()+b_.get_width()/2, vv+0.6, f"{vv:.0f}", ha="center", fontsize=6.5, color=INK)
    ax[1].set_xticks(xs, ["Low", "Mid", "High"]); ax[1].set_ylabel("Single-bid awards (%)"); ax[1].set_xlabel("Sector carbon intensity")
    ax[1].set_title("b  Raw single-bid shares, eForms 2024–25", loc="left", fontsize=8, color=INK)
    ax[1].set_ylim(0, 56); ax[1].text(-0.45, 53, "pale: no green flag   solid: green-flagged", fontsize=6, color=INK2)
    fig.savefig(FIG/"fig2_green_vs_competition.png", dpi=300); fig.savefig(FIG/"fig2_green_vs_competition.pdf"); print("fig2 ok")

# ---- Fig 3: the price of losing competition vs the price of green criteria ----
r5p = RES/"r5_green_criteria_legacy.json"; r6p = RES/"r6_eforms_prices.json"
if r5p.exists() and r6p.exists():
    r5 = json.load(open(r5p)); r6 = json.load(open(r6p))
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8), constrained_layout=True)
    for src, prof, col, lab in [(r5["price"]["bidder_count_profile"], None, C["low"], "TED 2012–23"), (r6["bidder_count_profile"], None, C["high"], "eForms 2024–25")]:
        ks = sorted(int(k.split("T.")[1].rstrip("]")) for k in src if k.startswith("C(nb)"))
        v = [0.0] + [100*(np.exp(src[f"C(nb)[T.{k}]"]["b"])-1) for k in ks]; x = [1] + ks
        ax[0].plot(x, v, color=col, marker="o", ms=3, label=lab)
    ax[0].axhline(0, color=INK2, lw=0.8); ax[0].set_xticks(range(1, 11), [str(i) for i in range(1, 10)]+["10+"])
    ax[0].set_xlabel("Number of bids received"); ax[0].set_ylabel("Price vs single-bid award (%)"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("a  Each extra bidder lowers the price", loc="left", fontsize=8, color=INK)
    rows = [("Single bid — TED 2012–23", r5["price"]["sb_buyer_FE"]["sb"], C["high"]), ("Single bid — eForms 2024–25", r6["sb"]["sb"], C["high"]),
            ("Green criteria — TED 2012–23", r5["price"]["green_MEAT_buyer_FE"]["g"], C["low"]), ("Green criteria — eForms 2024–25", r6["green"]["g"], C["low"])]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, r, col) in zip(y, rows):
        b, se = 100*r["b"], 100*r["se"]
        ax[1].plot([b-1.96*se, b+1.96*se], [yi, yi], color=col, lw=2); ax[1].plot(b, yi, "o", color=col, ms=6, mec="white", mew=1)
        ax[1].text(b+1.96*se+0.6, yi, f"{100*(np.exp(r['b'])-1):+.1f}%", va="center", fontsize=7, color=INK)
    ax[1].axvline(0, color=INK2, lw=0.8); ax[1].set_yticks(y, [r[0] for r in rows], fontsize=7); ax[1].grid(axis="y", visible=False)
    ax[1].set_xlim(-3, 19); ax[1].set_xlabel("Price vs estimate (log pts ×100)")
    ax[1].set_title("b  Price gaps (associations, within buyer)", loc="left", fontsize=8, color=INK)
    fig.savefig(FIG/"fig3_price_competition_vs_green.png", dpi=300); fig.savefig(FIG/"fig3_price_competition_vs_green.pdf"); print("fig3 ok")

# ---- Fig 4: green criteria select greener suppliers only where there is competition (exploratory) ----
r8p = RES/"r8_green_criteria_select_greener.json"
if r8p.exists():
    r8 = json.load(open(r8p)); fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), constrained_layout=True)
    L = r8["fe_ladder"]; steps = ["raw", "country", "market", "market+value", "buyer"]; xs = np.arange(len(steps))
    for nm, col, off in [("contested", C["low"], -0.1), ("single_bid", C["high"], 0.1)]:
        b = [100*L[nm][k]["b"] for k in steps]; se = [100*L[nm][k]["se"] for k in steps]
        ax[0].errorbar(xs+off, b, yerr=[1.96*x for x in se], color=col, marker="o", ms=4, lw=1.5, capsize=2, label="Contested" if nm == "contested" else "Single bid")
    ax[0].axhline(0, color=INK2, lw=0.8); ax[0].set_xticks(xs, ["Raw", "+Country", "+Market\n×month", "+Value", "+Buyer"], fontsize=7)
    ax[0].set_ylabel("Green-criteria effect on SBTi winner (pp)"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("a  Raw gaps are cross-country composition", loc="left", fontsize=8, color=INK)
    rows = [("Contested tenders", r8["green_contested_only"]["g"]), ("Single-bid tenders", r8["green_single_bid_only"]["g"])]
    for yi, (lab, r) in zip([1, 0], rows):
        b, se = 100*r["b"], 100*r["se"]; col = C["low"] if yi else C["high"]
        ax[1].plot([b-1.96*se, b+1.96*se], [yi, yi], color=col, lw=2); ax[1].plot(b, yi, "o", color=col, ms=6, mec="white", mew=1)
    ax[1].axvline(0, color=INK2, lw=0.8); ax[1].set_yticks([1, 0], [r[0] for r in rows], fontsize=7); ax[1].grid(axis="y", visible=False)
    ax[1].set_ylim(-0.6, 1.6); ax[1].set_xlabel("Green-criteria effect on SBTi winner (pp)")
    ax[1].set_title("b  2024–25 exploratory; NOT confirmed in 2026", loc="left", fontsize=8, color=INK)
    fig.savefig(FIG/"fig4_green_needs_competition.png", dpi=300); fig.savefig(FIG/"fig4_green_needs_competition.pdf"); print("fig4 ok")

# ---- Fig 5: Europe vs the rest — per-series trends in single bidding ----
r9p = RES/"r9_global_contrast.json"
if r9p.exists():
    r9 = json.load(open(r9p)); sl = r9["series_slopes"]
    NAMES = {"CAN_Quebec_SCT": "Québec", "CHL_ChileCompra_API": "Chile (API)", "CHL_ChileCompra_hist": "Chile (hist.)", "DOM_DGCP": "Dominican Rep.",
             "ECU_SERCOP": "Ecuador", "GBR_FTS": "UK (FTS)", "GEO_SPA": "Georgia", "GTM_Guatecompras": "Guatemala", "NGA_BPP": "Nigeria",
             "PAN_DGCP": "Panama", "PER_OSCE": "Peru (≤2013)", "PRY_DNCP": "Paraguay", "RWA_RPPA": "Rwanda", "XKX_PPRC": "Kosovo"}
    items = sorted(sl.items(), key=lambda kv: (-kv[1]["eu"], kv[1]["slope_pp_per_yr"]))
    fig, ax = plt.subplots(figsize=(7.2, 3.0), constrained_layout=True)
    x = np.arange(len(items)); v = [it[1]["slope_pp_per_yr"] for it in items]
    cols = [C["low"] if it[1]["eu"] else C["high"] for it in items]
    ax.bar(x, v, 0.8, color=cols); ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(x, [it[0] if it[1]["eu"] else NAMES.get(it[0], it[0]) for it in items], rotation=90, fontsize=6)
    ax.set_ylabel("Trend in single-bid share (pp per year)"); ax.grid(axis="x", visible=False)
    e, n, dd = r9["eu_trend"], r9["non_eu_trend"], r9["difference_eu_minus_non_eu"]
    ax.set_title(f"Within-series trend in single bidding — EU/EEA (blue, {r9['eu_series']} countries): {e['b_pp_per_yr']:+.2f} pp/yr; "
                 f"14 other OCDS systems (orange): {n['b_pp_per_yr']:+.2f} pp/yr; US federal (not shown): +0.24 to +0.58 pp/yr", loc="left", fontsize=6.5, color=INK)
    fig.savefig(FIG/"fig5_europe_vs_world.png", dpi=300); fig.savefig(FIG/"fig5_europe_vs_world.pdf"); print("fig5 ok")

# ---- Fig 6: stringency dose-response — environmental share of award-criteria weight ----
r16p = RES/"r16_stringency_and_teeth.json"
if r16p.exists():
    r16 = json.load(open(r16p)); S = r16["stringency"]; LABS = ["0-5", "5-10", "10-20", "20-30", ">30"]
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), constrained_layout=True)
    for a_, (y, ttl, sc) in zip(ax, [("sb", "a  Single bid (pp)", 100), ("lnb", "b  Number of bids (%)", 100), ("r", "c  Price vs estimate (%)", 100)]):
        bins = S[y]["buyer"]["bins"]; xs = np.arange(len(LABS)+1)
        b = [0.0]+[sc*bins[f"bin::{k}"]["b"] for k in LABS]; se = [0.0]+[sc*bins[f"bin::{k}"]["se"] for k in LABS]
        a_.errorbar(xs, b, yerr=[1.96*x for x in se], color=C["low"], marker="o", ms=4, lw=1.5, capsize=2)
        a_.axhline(0, color=INK2, lw=0.8); a_.set_xticks(xs, ["0"]+LABS, fontsize=7); a_.set_xlabel("Environmental weight in award (%)", fontsize=7)
        p10 = S[y]["buyer"]["per_10pp"]["envc"]; a_.set_title(ttl, loc="left", fontsize=8, color=INK)
        a_.text(0.02, 0.04, f"per +10 pp weight: {sc*10*p10['b']:+.2f} (SE {sc*10*p10['se']:.2f})", transform=a_.transAxes, fontsize=6, color=INK2)
    ax[0].set_ylabel("Effect vs no environmental criterion")
    fig.suptitle(f"Heavier green award criteria do not thin competition or raise prices (TED 2012–23, {r16['N_MEAT_awards']/1e6:.1f} M weighted awards in analysis sample, within buyer)", fontsize=7.5, x=0.01, ha="left", color=INK)
    fig.savefig(FIG/"fig6_stringency_dose_response.png", dpi=300); fig.savefig(FIG/"fig6_stringency_dose_response.pdf"); print("fig6 ok")
