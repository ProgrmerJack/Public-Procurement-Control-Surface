"""R11 fetch — all eForms notices (2024-01 .. 2026-11) reporting Clean Vehicles Directive vehicle counts (OPT-155/156),
with competition, price, buyer, award-criteria and green-flag fields. Output: $CVD_DIR/cvd_notices.jsonl"""
import json, os, time, urllib.request
OUT = os.environ.get("CVD_DIR", "cvd"); os.makedirs(OUT, exist_ok=True)
F = ["publication-number", "notice-type", "dispatch-date", "organisation-country-buyer", "buyer-identifier", "buyer-name", "buyer-legal-type",
     "classification-cpv", "BT-262-Lot", "BT-137-Lot", "BT-13713-LotResult", "BT-735-Lot", "BT-735-LotResult", "OPT-155-LotResult", "OPT-156-LotResult",
     "BT-759-LotResult", "BT-760-LotResult", "BT-27-Lot", "BT-710-LotResult", "BT-711-LotResult", "BT-720-Tender", "BT-06-Lot", "BT-774-Lot", "BT-805-Lot",
     "BT-539-Lot", "BT-541-Lot", "BT-105-Procedure", "winner-name", "winner-size", "winner-country", "BT-142-LotResult"]
def post(b):
    for k in range(6):
        try:
            r = urllib.request.Request("https://api.ted.europa.eu/v3/notices/search", data=json.dumps(b).encode(), headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(r, timeout=120))
        except Exception as e:
            print("retry", k, e, flush=True); time.sleep(5*(k+1))
    raise SystemExit("failed")
n = 0
with open(f"{OUT}/cvd_notices.jsonl", "w") as f:
    for lo, hi in [("20240101", "20241231"), ("20250101", "20251231"), ("20260101", "20261130")]:
        b = {"query": f"vehicle-type IN (vehicles vehicles-clean vehicles-zero-emission) AND publication-date>={lo} AND publication-date<={hi}",
             "fields": F, "limit": 250, "paginationMode": "ITERATION"}
        while True:
            r = post(b)
            for x in r.get("notices", []): x.pop("links", None); f.write(json.dumps(x)+"\n"); n += 1
            if not r.get("iterationNextToken") or not r.get("notices"): break
            b["iterationNextToken"] = r["iterationNextToken"]
        print(lo, hi, n, flush=True)
