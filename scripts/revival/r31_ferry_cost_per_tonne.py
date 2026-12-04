"""R31 — Cost per tonne of the Norwegian zero/low-emission ferry requirement: an ex-post UPPER BOUND (2025 NOK).
Numerator = all real growth in public ferry compensation (state + county) + annuitised subsidies (Enova, NOx fund,
Hordaland 2016). It includes non-environmental changes (service, capacity, price adjustment), so it overstates the cost
of the requirement. Denominator = tonnes avoided per year from our own ITT estimates (R27) applied to treated
municipalities' own pre-treatment passenger-ship CO2e (modelled, AIS-based).
Sources (research_notes/Binding green procurement evidence gaps/norway_ferry_cost_energy_subsidy.md):
  state (riksveg) net cost 1,598.1 MNOK (2021) and 2,549.1 MNOK (2025 budget): Storting answer no. 687 (2024-25);
  county real growth 2019-2024 'just under 16%' after net->gross correction on 2,995.659 MNOK gross (2019): 2026 cost
  report cited in the notes; CPI (SSB 03014, 2015 = 100): 2019 110.8, 2021 116.1, 2025 137.7;
  Enova ferry grants 2017-2026 (Enova project list; ferry titles + three ferry grants without 'ferry' in the title),
  Hordaland 2016 grants 273.6 MNOK (DFØ case study), NOx fund ferry measures paid 1,000 MNOK.
Published ex-ante benchmarks (same notes): Menon/TØI/DNV 2018 battery 199 (avg) / 3,138 (dearest 10) NOK/t; Menon 2019
~2,600; Menon 2023 <5,000; DNV 2021 Nordland 2,037-4,524; regulation exception threshold 6,000; Menon 2025 excluded
connections 12,000-49,000 NOK/t.
Output: results/revival/r31_ferry_cost_per_tonne.json"""
import json
from pathlib import Path
import numpy as np
OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
CPI = {2019: 110.8, 2021: 116.1, 2025: 137.7}
state_real_2025 = (2549.1*CPI[2021]/CPI[2025] - 1598.1)*CPI[2025]/CPI[2021]        # real growth, in 2025 NOK
county_real_2025 = 0.16*2995.659*CPI[2025]/CPI[2019]                                 # 'just under 16%' (upper end)
enova = 372.1 + 30.0 + 31.4 + 9.4; hordaland_2016 = 273.6; nox_paid = 1000.0
grants = enova + hordaland_2016 + nox_paid
def annuity(r, n): return r/(1-(1+r)**-n)
R = {"inputs_MNOK": {"state_real_growth_2025NOK": round(state_real_2025, 1), "county_real_growth_2025NOK": round(county_real_2025, 1),
                     "grants_nominal_total": round(grants, 1), "enova_ferry": round(enova, 1), "hordaland_2016": hordaland_2016, "nox_paid": nox_paid}}
baseline_kt = 740.7
tonnes = {k: baseline_kt*(1-np.exp(b)) for k, b in {"twfe": -0.271, "imputation": -0.304, "stacked": -0.285}.items()}
R["tonnes_avoided_kt_per_year"] = {k: round(v, 1) for k, v in tonnes.items()}
out = {}
for life in [15, 30]:
    g_ann = grants*annuity(0.04, life)
    for k, t in tonnes.items():
        out[f"life{life}_{k}"] = round((state_real_2025 + county_real_2025 + g_ann)*1e6/(t*1e3), 0)
R["upper_bound_NOK_per_tonne"] = out
R["upper_bound_range_NOK_per_tonne"] = [min(out.values()), max(out.values())]
R["published_ex_ante_NOK_per_tonne"] = {"Menon/TOI/DNV 2018 battery avg": 199, "same, dearest 10": 3138, "Menon 2019": 2600, "Menon 2023": "<5000",
                                         "DNV 2021 Nordland": "2037-4524", "regulation exception threshold": 6000, "Menon 2025 excluded connections": "12000-49000"}
R["caveats"] = ["upper bound: all real compensation growth attributed to the requirement",
                "denominator uses AIS-modelled emissions (MarU electrification factors) and municipal passenger CO2e, which includes some non-ferry vessels",
                "grants annuitised at 4% real (Miljødirektoratet M-1084 convention) over 15 or 30 years",
                "connection-level compensation (needed for a DiD cost estimate) requires offentleglova requests to Statens vegvesen and counties"]
json.dump(R, open(OUT/"r31_ferry_cost_per_tonne.json", "w"), indent=1); print(json.dumps(R, indent=1))
