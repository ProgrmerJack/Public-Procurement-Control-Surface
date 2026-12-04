import pandas as pd, json, re, urllib.request, urllib.parse, time, sys
d=pd.read_excel('/home/user/zdata/no_ferry/mo2026.xlsx',sheet_name='Statisk 01.01.2026',header=11).iloc[:,:9]
d=d[d.Samband.notna() & d.Fra_Dato.notna()].copy()
d['start']=pd.to_datetime(d.Fra_Dato,errors='coerce'); d=d[d.start.notna()]
print(len(d)); print(d.start.dt.year.value_counts().sort_index().to_dict()); print(d.Driftsform.value_counts().to_dict())
cache={}
def kommune(name):
    name=re.sub(r'\(.*?\)','',name).strip()
    if name in cache: return cache[name]
    u='https://ws.geonorge.no/stedsnavn/v1/navn?'+urllib.parse.urlencode({'sok':name,'fuzzy':'false','utkoordsys':4258,'treffPerSide':10,'side':1})
    try: r=json.load(urllib.request.urlopen(u,timeout=30))
    except Exception as e: cache[name]=None; return None
    ks=[]
    for n in r.get('navn',[]):
        for k in n.get('kommuner',[]): ks.append((k['kommunenummer'],k['kommunenavn'],n.get('navneobjekttype')))
    cache[name]=ks; time.sleep(0.2); return ks
rows=[]
for _,r in d.iterrows():
    ends=[e.strip() for e in re.split(r'\s[-–]\s',str(r.Samband))]
    for e in ends:
        ks=kommune(e)
        rows.append(dict(samband=r.Samband,start=r.start,end=r.Til_Dato,oppdrag=r.Oppdragsgiver,drift=r.Driftsform,operator=r['Operatør'],place=e,cands=json.dumps(ks,ensure_ascii=False)))
pd.DataFrame(rows).to_csv('/home/user/zdata/no_ferry/conn_places.csv',index=False)
