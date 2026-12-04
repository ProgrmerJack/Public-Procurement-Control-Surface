"""Fetch 2024-2026 eForms contract-award notices (can-standard, can-social) from the TED Search API v3
with green-procurement, award-criteria and received-tender fields. Output: $EFORMS_DIR/YYYY-MM.jsonl"""
import json, sys, time, urllib.request, calendar, os
FIELDS=["publication-number","notice-type","dispatch-date","organisation-country-buyer","buyer-legal-type","contract-nature-main-proc",
 "BT-105-Procedure","BT-137-Lot","BT-262-Lot","classification-cpv","BT-27-Lot","BT-06-Lot","BT-774-Lot","BT-805-Lot","BT-775-Lot","BT-776-Lot",
 "BT-539-Lot","BT-541-Lot","BT-765-Lot","BT-60-Lot","BT-13713-LotResult","BT-142-LotResult","BT-759-LotResult","BT-760-LotResult",
 "BT-710-LotResult","BT-711-LotResult","winner-size","winner-country","winner-identifier","winner-name","BT-36-Lot","buyer-identifier","buyer-name"]
# FIELDS_MODE=pivot: minimal set for the pivotality test (R23): lowest/highest/winning tender values, lots, criteria, green flags
if os.environ.get("FIELDS_MODE")=="pivot":
    FIELDS=["publication-number","BT-720-Tender","BT-710-LotResult","BT-711-LotResult","BT-13713-LotResult","BT-137-Lot",
            "BT-759-LotResult","BT-760-LotResult","BT-539-Lot","BT-541-Lot","BT-805-Lot","BT-774-Lot","BT-06-Lot"]
OUT=os.environ.get("EFORMS_DIR","eforms_api"); os.makedirs(OUT,exist_ok=True)
def post(body):
    for k in range(6):
        try:
            req=urllib.request.Request("https://api.ted.europa.eu/v3/notices/search",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
            return json.load(urllib.request.urlopen(req,timeout=120))
        except Exception as e:
            print("retry",k,e,flush=True); time.sleep(5*(k+1))
    raise SystemExit("failed")
def month(y,m):
    fn=f"{OUT}/{y}-{m:02d}.jsonl"
    if os.path.exists(fn+".done"): return
    last=calendar.monthrange(y,m)[1]
    q=f"publication-date>={y}{m:02d}01 AND publication-date<={y}{m:02d}{last} AND notice-type IN (can-standard can-social)"
    body={"query":q,"fields":FIELDS,"limit":250,"paginationMode":"ITERATION"}
    n=0
    with open(fn,"w") as f:
        while True:
            r=post(body)
            for x in r.get("notices",[]):
                x.pop("links",None); f.write(json.dumps(x)+"\n"); n+=1
            tok=r.get("iterationNextToken")
            if not tok or not r.get("notices"): break
            body["iterationNextToken"]=tok
    open(fn+".done","w").write(str(n)); print(y,m,n,flush=True)
YM=os.environ.get('YEARS','2024,2025')
for y in [int(v) for v in YM.split(',')]:
    for m in range(1,13):
        if y==2026 and m>11: continue
        month(y,m)
