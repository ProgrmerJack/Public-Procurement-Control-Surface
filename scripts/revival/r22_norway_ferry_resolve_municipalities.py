import pandas as pd, json, collections, re, warnings; warnings.filterwarnings('ignore')
m=pd.read_excel('/home/user/zdata/no_ferry/mo2026.xlsx',sheet_name='Statisk 01.01.2026',header=11).iloc[:,:9]
fy=dict(zip(m.Samband,m.Fylkeskommune.astype(str).str.strip()))
PRE={'Østfold':'31','Akershus':'32','Buskerud':'33','Innlandet':'34','Vestfold':'39','Telemark':'40','Agder':'42','Rogaland':'11','Vestland':'46','Møre og Romsdal':'15','Trøndelag':'50','Nordland':'18','Troms':'55','Finnmark':'56','Oslo':'03'}
def prefixes(f): return {v for k,v in PRE.items() if k.lower() in f.lower()}
c=pd.read_csv('/home/user/zdata/no_ferry/conn_places.csv')
GOOD=('ferjekai','ferjeleie','kai','havn','tettsted','by','bygd','grend','tettbebyggelse','øy','gard','bruk')
rows=[];unres=[]
for _,r in c.iterrows():
    pf=prefixes(fy.get(r.samband,'')); cands=json.loads(r.cands) if isinstance(r.cands,str) and r.cands!='null' else []
    inc=[x for x in cands if not pf or x[0][:2] in pf]
    good=[x for x in inc if x[2] and x[2].lower().startswith(GOOD)] or inc
    ks=collections.Counter(x[0] for x in good)
    if ks: rows.append(dict(samband=r.samband,start=r.start,place=r.place,m=int(ks.most_common(1)[0][0]),amb=len(ks)))
    else: unres.append((r.samband,r.place,fy.get(r.samband)))
o=pd.DataFrame(rows); o.to_csv('/home/user/zdata/no_ferry/conn_muni.csv',index=False)
print('resolved endpoints',len(o),'ambiguous (>1 kommune in county)',(o.amb>1).sum(),'unresolved',len(unres)); print(unres[:25])
print('connections with >=1 resolved endpoint',o.samband.nunique(),'municipalities',o.m.nunique())
