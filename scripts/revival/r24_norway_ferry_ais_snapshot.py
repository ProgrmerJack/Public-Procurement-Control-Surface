"""R24 — Which vessels serve each Norwegian ferry connection now, and are they electric?
Open data only:
  * endpoint coordinates: Kartverket place names (scratch geocoding -> $NOF_DIR/endpoint_coords.csv);
  * AIS positions: Kystdatahuset open API /ais/positions/within-bbox-time (open history starts 2024);
  * MMSI -> IMO: Kystdatahuset open API /ship/data/nsr/for-mmsis-imos;
  * propulsion: Statens vegvesen ferry register (Qry_Ferjer, decoded from the market-overview workbook's data model;
    snapshot ~2021-22) -> $NOF_DIR/model_Qry_Ferjer__2.csv.
A vessel serves a connection on a sample day if it is seen at near-zero speed (<1 kn) within ~600 m of at least two
endpoints of that connection. Sample days: 2nd Wednesday of Mar, Jun, Sep 2024 and Mar 2025, 05:00-21:00 local.
Output: $NOF_DIR/conn_vessels_2024.csv (samband, mmsi, imo, name, energy carrier, build year, days seen)."""
import os, json, time, hashlib, datetime as dt, urllib.request
import pandas as pd
D = os.environ["NOF_DIR"]; API = "https://kystdatahuset.kystverket.no/ws/api"
CACHE = f"{D}/ais_cache"; os.makedirs(CACHE, exist_ok=True)
def post(path, body, key=None):
    fn = f"{CACHE}/{key}.json" if key else None
    if fn and os.path.exists(fn): return json.load(open(fn))
    for k in range(5):
        try:
            req = urllib.request.Request(f"{API}/{path}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=180)); break
        except Exception as e:
            time.sleep(5*(k+1)); r = None
    if r is None: return {"success": False, "data": []}
    if fn: json.dump(r, open(fn, "w"))
    return r
def second_wednesday(y, m):
    d = dt.date(y, m, 8); return d + dt.timedelta(days=(2 - d.weekday()) % 7)
DAYS = [second_wednesday(2024, 3), second_wednesday(2024, 6), second_wednesday(2024, 9), second_wednesday(2025, 3)]
ep = pd.read_csv(f"{D}/endpoint_coords.csv").dropna(subset=["lat"])
from concurrent.futures import ThreadPoolExecutor
def spec(sb, e, day):
    s = day.strftime("%Y%m%d")
    bbox = f"{e.lon-0.012:.5f},{e.lat-0.006:.5f},{e.lon+0.012:.5f},{e.lat+0.006:.5f}"
    return ({"bbox": bbox, "start": s+"0400", "end": s+"2000", "minSpeed": 0}, hashlib.md5(f"{sb}|{e.endpoint}".encode()).hexdigest()[:12] + "_" + s)
jobs = [spec(sb, e, day) for sb, g in ep.groupby("samband") if len(g) >= 2 for day in DAYS for e in g.itertuples()]
with ThreadPoolExecutor(max_workers=4) as ex:   # moderate parallelism; responses cached so the run is resumable
    list(ex.map(lambda j: post("ais/positions/within-bbox-time", j[0], key=j[1]), jobs))
rows = []
for sb, g in ep.groupby("samband"):
    if len(g) < 2: continue
    for day in DAYS:
        seen = {}
        for i, e in enumerate(g.itertuples()):
            bbox = f"{e.lon-0.012:.5f},{e.lat-0.006:.5f},{e.lon+0.012:.5f},{e.lat+0.006:.5f}"
            s = day.strftime("%Y%m%d")
            r = post("ais/positions/within-bbox-time", {"bbox": bbox, "start": s+"0400", "end": s+"2000", "minSpeed": 0},
                     key=hashlib.md5(f"{sb}|{e.endpoint}".encode()).hexdigest()[:12] + "_" + s)
            for x in r.get("data") or []:
                if x[5] is not None and x[5] < 1.0: seen.setdefault(x[0], set()).add(i)
        for mmsi, eps in seen.items():
            if len(eps) >= 2: rows.append(dict(samband=sb, day=str(day), mmsi=mmsi))
v = pd.DataFrame(rows)
mm = sorted(int(x) for x in v.mmsi.unique()); info = []  # plain ints: json cannot encode numpy int64
for k in range(0, len(mm), 50):
    r = post("ship/data/nsr/for-mmsis-imos", {"mmsi": mm[k:k+50], "imo": [], "callsign": [], "shipIds": []})
    info += [dict(mmsi=x["mmsino"], imo=x["imono"], shipname=x["shipname"], nsr_type=x["shiptypeeng"]) for x in r.get("data") or []]
info = pd.DataFrame(info).drop_duplicates("mmsi")
reg = pd.read_csv(f"{D}/model_Qry_Ferjer__2.csv")[["Navn fartøy", "IMOnr", "Byggeår", "Primær energibærer", "Energibærer 2", "Batteri?"]]
reg.columns = ["reg_name", "imo", "built", "energy1", "energy2", "battery"]
reg["imo"] = pd.to_numeric(reg.imo, errors="coerce"); info["imo"] = pd.to_numeric(info.imo, errors="coerce")
reg = reg.dropna(subset=["imo"])  # review fix: NaN keys matched each other (all no-IMO vessels joined MF Rødvendfjord)
out = (v.groupby(["samband", "mmsi"]).day.nunique().rename("days_seen").reset_index()
       .merge(info, on="mmsi", how="left").merge(reg, on="imo", how="left"))
out.to_csv(f"{D}/conn_vessels_2024.csv", index=False)
print("connections with >=1 vessel:", out.samband.nunique(), "| vessel-connection pairs:", len(out),
      "| matched to register:", int(out.reg_name.notna().sum()))
