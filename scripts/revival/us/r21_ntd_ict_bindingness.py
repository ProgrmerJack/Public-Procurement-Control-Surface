"""R21 — Is California's Innovative Clean Transit (ICT) zero-emission bus purchase requirement binding? Descriptive.
Data: NTD 2025 Revenue Vehicle Inventory (data.transportation.gov ifzt-j53d) + 2025 Reporter Agency Information (jm7a-9hsy),
downloaded 2026-12-04 to $NTD_DIR/rvi2025.csv, agency2025.csv. Buses = Bus/Articulated/Over-the-road/Double Decker;
ZEB = Electric Battery/Hydrogen fuel; purchase year proxied by manufacture year (survivors in the 2025 inventory).
'Large' agency proxied by >100 buses in the inventory (ICT definition uses 2017 fleet in UZA >200k; not reproduced).
ICT: large agencies 25% of new bus purchases ZEB from 2023 (13 CCR 2023.1). Output: printed table."""
import os, pandas as pd
D = os.environ["NTD_DIR"]
d = pd.read_csv(f"{D}/rvi2025.csv", low_memory=False, dtype={"NTD ID": str}); a = pd.read_csv(f"{D}/agency2025.csv", low_memory=False, dtype={"NTD ID": str})
k = lambda s: s.astype(str).str.strip().str.lstrip("0"); d["k"] = k(d["NTD ID"]); a["k"] = k(a["NTD ID"])
b = d[d["Vehicle Type"].isin(["Bus", "Articulated Bus", "Over-the-road Bus", "Double Decker Bus"])].copy()
b["state"] = b.k.map(a.drop_duplicates("k").set_index("k")["State"]); b["n"] = b["Total Fleet Vehicles"].fillna(0); b["yr"] = b["Manufacture Year"]
b["zeb"] = b["Fuel Type"].isin(["Electric Battery", "Hydrogen", "Hybrid Diesel/Electric Battery"]).astype(int)
ca = b[b.state == "CA"]; fleet = ca.groupby("k").n.sum(); big = fleet[fleet > 100].index
share = lambda z: pd.Series({"n": z.n.sum(), "zsh": (z.n*z.zeb).sum()/z.n.sum()})
for lab, (y0, y1) in {"2020-22 (before binding)": (2020, 2022), "2023-25 (binding)": (2023, 2025)}.items():
    p = ca[ca.k.isin(big) & ca.yr.between(y0, y1)].groupby("k").apply(share)
    print(lab, "large agencies buying:", len(p), ">=25% ZEB:", int((p.zsh >= .25).sum()), "median:", round(p.zsh.median(), 2))
