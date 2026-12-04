"""R30b — Callaway-Sant'Anna (moderndid 0.4.1, doubly robust, base_period=universal) on the R30 primary panel (ITT, log
Miljødirektoratet passenger CO2e). Run in a venv with moderndid. Output: results/revival/r30b_cs.json"""
import pandas as pd, json
from moderndid import att_gt, aggte
d=pd.read_parquet('/home/user/zdata/no_ferry/r30_panel_mdir.parquet')[['m','yr','ly','g']].copy()
d['m']=d.m.astype(int); d['yr']=d.yr.astype(int); d['g']=d.g.astype(int)
out={}
for cg in ['nevertreated','notyettreated']:
    r=att_gt(data=d, yname='ly', tname='yr', idname='m', gname='g', control_group=cg, base_period='universal', est_method='dr', bstrap=False) if False else att_gt(data=d, yname='ly', tname='yr', idname='m', gname='g', control_group=cg, base_period='universal', est_method='dr', random_state=20261204)
    s=aggte(r, type='simple'); dyn=aggte(r, type='dynamic')
    out[cg]={'simple':str(s)[:1500],'dynamic':str(dyn)[:3000]}
json.dump(out,open('/home/user/Public-Procurement-Control-Surface/results/revival/r30b_cs.json','w'),indent=1)
for k,v in out.items(): print('=====',k); print(v['simple']); print(v['dynamic'])
