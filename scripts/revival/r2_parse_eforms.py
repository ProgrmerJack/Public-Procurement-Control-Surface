"""R2 parser: eForms API jsonl -> one row per award notice (results/revival needs $DEPOSIT for carbon weights)."""
import os, json, glob, pandas as pd, numpy as np, re
# carbon weights from deposit parquet (cpv->ci)
import duckdb
PQ=os.environ.get('DEPOSIT','deposit')+'/procurement_awards_2012_2023.parquet'
ci=duckdb.sql(f"select cpv_division, any_value(carbon_kg_per_usd) ci from '{PQ}' where source='TED' and cpv_division is not null group by 1").df()
cimap=dict(zip(ci.cpv_division.astype(int),ci.ci))
rows=[]
for fn in sorted(glob.glob(os.environ.get('EFORMS_DIR','eforms_api')+'/*.jsonl')):
    for line in open(fn):
        x=json.loads(line)
        if 'BT-759-LotResult' not in x: continue
        lots=x.get('BT-137-Lot') or []
        res=x.get('BT-13713-LotResult') or []
        nl=len(set(lots)) if lots else len(set(res))
        types=x.get('BT-760-LotResult') or []; vals=x.get('BT-759-LotResult') or []
        if len(types)!=len(vals): continue
        multi = nl!=1 or len(set(res))!=1
        # tenders per result: take 'tenders' type values
        tv=[int(float(v)) for t,v in zip(types,vals) if t=='tenders']
        if not tv: tv=[int(float(v)) for t,v in zip(types,vals) if t=='t-esubm']
        if not tv: continue
        strat=set(x.get('BT-06-Lot') or []); g774=set(x.get('BT-774-Lot') or []); g805=set(x.get('BT-805-Lot') or [])
        crit=x.get('BT-539-Lot') or []; wts=x.get('BT-541-Lot') or []
        cpvm=(x.get('BT-262-Lot') or x.get('classification-cpv') or [None])[0]
        cpv2=int(cpvm[:2]) if cpvm else None
        val=None
        try: val=float((x.get('BT-27-Lot') or [None])[0])
        except: pass
        bid=(x.get('buyer-identifier') or [None])[0]
        bn=x.get('buyer-name') or {}
        bname=next(iter(bn.values()))[0] if bn else None
        rows.append(dict(pub=x['publication-number'],date=x.get('dispatch-date','')[:7],country=(x.get('organisation-country-buyer') or [None])[0],
          proc=x.get('BT-105-Procedure'),nature=x.get('contract-nature-main-proc'),cpv2=cpv2,ci=cimap.get(cpv2,0.20),
          n_lots=nl,multi=multi,n_tenders_min=min(tv),n_tenders_mean=np.mean(tv),n_results=len(tv),
          sb_share=np.mean([t==1 for t in tv]),
          env_imp=('env-imp' in strat),soc=('soc-obj' in strat),inn=('inn-pur' in strat),
          g774=sorted(g774-{'none'}),gpp_crit=sorted(g805-{'none'}),
          clim_mitig=('clim-mitig' in g774),
          price_only=(len(crit)>0 and set(crit)=={'price'}),has_quality=('quality' in crit),
          est_value=val,buyer_id=bid,buyer_name=bname,
          winner_size=(x.get('winner-size') or [None])[0]))
df=pd.DataFrame(rows)
df['green']=df.env_imp | (df.g774.str.len()>0) | (df.gpp_crit.str.len()>0)
df['gpp_formal']=df.gpp_crit.apply(lambda s: any(c in ('eu','national') for c in s))
df['g774']=df.g774.str.join('|'); df['gpp_crit']=df.gpp_crit.str.join('|')
df.to_parquet(os.environ.get('EFORMS_DIR','eforms_api')+'/eforms_can.parquet')
print(len(df)); print(df.describe(include='all').T.head(40))
