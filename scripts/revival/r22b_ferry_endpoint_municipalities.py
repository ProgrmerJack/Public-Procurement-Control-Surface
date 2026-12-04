"""R22b — endpoint -> municipality from coordinates (replaces the name-vote mapping of r22_norway_ferry_resolve_municipalities.py,
which a fresh-context review showed put ~11 in-window endpoints in the wrong municipality).
1. Endpoints whose geocoded type is not 'Ferjekai' are re-geocoded as '<name> ferjekai' nationwide (no county filter),
   keeping a Ferjekai hit if one exists (fixes e.g. Halsa, which lies across the county line from the buyer).
2. Municipality = Kartverket point-in-municipality lookup (ws.geonorge.no/kommuneinfo/v1/punkt) on the coordinates.
Inputs: $NOF_DIR/endpoint_coords.csv, the vegvesen workbook (contract start dates). Output: $NOF_DIR/conn_muni.csv"""
import os, re, json, time, urllib.request, urllib.parse, warnings
import pandas as pd
warnings.filterwarnings("ignore"); D = os.environ["NOF_DIR"]
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(u, timeout=30))
        except Exception: time.sleep(2*(k+1))
    return None
ep = pd.read_csv(f"{D}/endpoint_coords.csv")
for i, r in ep[ep.type.ne("Ferjekai")].iterrows():
    name = re.sub(r"\(.*?\)", "", str(r.endpoint)).strip()
    js = get("https://ws.geonorge.no/stedsnavn/v1/navn?" + urllib.parse.urlencode({"sok": name, "fuzzy": "false", "utkoordsys": 4258, "treffPerSide": 50}))
    fk = [n for n in (js or {}).get("navn", []) if (n.get("navneobjekttype") or "").lower() == "ferjekai"]
    if len(fk) == 1:
        p = fk[0]["representasjonspunkt"]; ep.loc[i, ["lat", "lon", "type"]] = [p["nord"], p["øst"], "Ferjekai (nationwide)"]
ep["m"] = None
for i, r in ep.dropna(subset=["lat"]).iterrows():
    js = get(f"https://ws.geonorge.no/kommuneinfo/v1/punkt?nord={r.lat}&ost={r.lon}&koordsys=4258")
    if js and js.get("kommunenummer"): ep.loc[i, "m"] = int(js["kommunenummer"])
    time.sleep(0.05)
MANUAL = {("Halsa - Kanestraum", "Halsa"): 5055}   # Halsa ferry quay lies in Heim (former Halsa municipality merged into Heim 2020); geocoder hit a farm in 1539
for (sb, e), k in MANUAL.items(): ep.loc[(ep.samband == sb) & (ep.endpoint == e), "m"] = k
m = pd.read_excel(f"{D}/mo2026.xlsx", sheet_name="Statisk 01.01.2026", header=11).iloc[:, :9]
start = dict(zip(m.Samband, m.Fra_Dato))
out = ep.dropna(subset=["m"]).assign(start=lambda d: d.samband.map(start))[["samband", "start", "endpoint", "m", "type"]]
out.to_csv(f"{D}/conn_muni.csv", index=False)
print("endpoints with municipality:", len(out), "of", len(ep), "| connections:", out.samband.nunique(), "| municipalities:", out.m.nunique())
