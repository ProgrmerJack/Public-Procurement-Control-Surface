import pandas as pd, numpy as np, re, html, json
T=open('/home/user/zdata/cvd_law/lg_data.xml.html',encoding='utf-8').read(); T=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',T)))
iso={'Luxembourg':'LUX','Sweden':'SWE','Denmark':'DNK','Finland':'FIN','Germany':'DEU','France':'FRA','Netherlands':'NLD','Austria':'AUT','Belgium':'BEL','Italy':'ITA','Ireland':'IRL','Spain':'ESP','Cyprus':'CYP','Malta':'MLT','Portugal':'PRT','Greece':'GRC','Slovenia':'SVN','Czechia':'CZE','Estonia':'EST','Slovakia':'SVK','Lithuania':'LTU','Poland':'POL','Croatia':'HRV','Hungary':'HUN','Latvia':'LVA','Romania':'ROU','Bulgaria':'BGR'}
h=T[T.find('Table 4: Minimum'):]; h=h[:h.find('. OJ C')]
tg={}
for c,i in iso.items():
    m=re.search(c+r' (\d+) % (\d+) % (\d+) % (\d+) %',h); tg[i]=dict(truck1=int(m[1]),truck2=int(m[2]),bus1=int(m[3]),bus2=int(m[4]))
l=T[T.find('Table 3: Minimum'):T.find('Table 4: Minimum')]
for c,i in iso.items():
    m=re.search(c+r' ([\d,]+) % ([\d,]+) %',l); tg[i]['ldv1']=float(m[1].replace(',','.')); tg[i]['ldv2']=float(m[2].replace(',','.'))
d=pd.read_parquet('/home/user/zdata/cvd/cvd_outcomes.parquet')
def cat(r):
    c=str(r.cpv5)
    if r.ctype=='pass-tran-serv' or c.startswith(('3412','6011','6012','6014')): return 'bus'
    if c.startswith(('3411','34136')) : return 'ldv'
    if c.startswith(('34134','34138','34139','3414','3420')): return 'truck'
    return 'other'
d['cat']=d.apply(cat,axis=1); d['per']=np.where(d.yr=='2026',2,1)
print(d.cat.value_counts())
g=d[d.cat!='other'].groupby(['country','cat','per']).agg(n=('tot','sum'),clean=('clean','sum'),zev=('zev','sum'),notices=('tot','size')).reset_index()
g['csh']=g.clean/g.n*100; g['zsh']=g.zev/g.n*100
g['target']=[tg.get(c,{}).get(f'{k}{p}',np.nan) for c,k,p in zip(g.country,g.cat,g.per)]
g['gap']=g.csh-g.target
g.to_csv('cvd_bind.csv',index=False)
for k in ['bus','ldv','truck']:
    x=g[(g.cat==k)&g.target.notna()&(g.notices>=5)]
    print(k, 'country-periods',len(x),'above target',(x.gap>0).sum(),'median gap pp',round(x.gap.median(),1))
    print(x.sort_values(['per','gap']).round(1).to_string(index=False))
json.dump(tg,open('cvd_targets.json','w'))
