"""R26 — Download Kystverket MarU annual workbooks (v1.10, Oct 2026 release; open) and aggregate to municipality x year x
vessel_type x gt_group (sums of seconds, kWh, battery kWh, shore-power kWh, MDO-equivalent fuel, CO2e, distance).
Raw workbooks are deleted after aggregation. Source: https://www.kystverket.no/klima-og-barekraft/maru/
Note (MarU method / FAQ): vessels registered with fuel type 'Electric' get a fixed electrification factor in the model,
so modelled CO2e for electric ferries is not an independent measurement; battery kWh, operating seconds and distance
are reported alongside. Output: $MARU_DIR/maru_muni_year.parquet"""
import os, subprocess, pandas as pd
D = os.environ["MARU_DIR"]; URL = "https://www.kystverket.no/globalassets/maru-2026/aru-okt-26/maru_report_1_10_excel_{y}.xlsx/download"
KEYS = ["year", "municipality_name", "county_name", "vessel_type", "gt_group", "municipality_voyage_type"]
VALS = ["sum_seconds", "sum_kwh", "sum_kwh_battery", "sum_kwh_shore_power", "sum_fuel_mdo_equivalent_tonnes", "sum_co2e_tonnes", "distance_kilometers"]
parts = []
for y in range(2016, 2025):
    out = f"{D}/agg_{y}.parquet"
    if not os.path.exists(out):
        fn = f"{D}/maru_{y}.xlsx"
        if not os.path.exists(fn): subprocess.run(["curl", "-s", "-L", "-o", fn, URL.format(y=y)], check=True)
        d = pd.read_excel(fn, usecols=KEYS + VALS)
        d = d[d.municipality_name.notna()].groupby(KEYS, dropna=False)[VALS].sum().reset_index()
        d.to_parquet(out); os.remove(fn); print(y, len(d), flush=True)
    parts.append(pd.read_parquet(out))
pd.concat(parts).to_parquet(f"{D}/maru_muni_year.parquet"); print("done")
