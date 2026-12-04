"""R41 step 3 — Callaway-Sant'Anna (moderndid, doubly robust, never-treated and not-yet-treated controls, universal base
period) on the R41 panel ($ZD/uk_nhs/psds/r41_panel.parquet): winsorised log heating CO2 (ly_w; primary per plan) and
winsorised log CO2 at DESNZ 2025 factors (lc_w; post-hoc). Unbalanced DEC panel: allow_unbalanced_panel=True.
Run in the moderndid venv. Output: results/revival/r41c_cs.json"""
import os, json, pandas as pd
from moderndid import att_gt, aggte
ZD = os.environ["ZD"]
d = pd.read_parquet(f"{ZD}/uk_nhs/psds/r41_panel.parquet")
d["id"] = pd.factorize(d.uprn)[0] + 1; d["yr"] = d.yr.astype(int); d["g"] = d.g.astype(int)
out = {}
for y in ["ly_w", "lc_w", "lth_w"]:
    for cg in ["nevertreated", "notyettreated"]:
        try:
            r = att_gt(data=d[["id", "yr", "g", y]].dropna(), yname=y, tname="yr", idname="id", gname="g", control_group=cg,
                       base_period="universal", est_method="dr", allow_unbalanced_panel=True, random_state=20261205)
            s = aggte(r, type="simple"); dy = aggte(r, type="dynamic")
            out[f"{y}_{cg}"] = {"simple": str(s)[:1200], "dynamic": str(dy)[:2500]}
        except Exception as e: out[f"{y}_{cg}"] = f"ERR {type(e).__name__}: {str(e)[:300]}"
json.dump(out, open("/home/user/Public-Procurement-Control-Surface/results/revival/r41c_cs.json", "w"), indent=1)
for k, v in out.items(): print("=====", k); print(v if isinstance(v, str) else v["simple"])


# ---- Diagnostics added after CS and TWFE disagreed (CLAUDE.md rule 7), 2026-12-04 ----
# Located cause: property-type x year trends. TWFE uprn+pt_yr: heating -0.208 (0.057), CO2-2025 -0.063 (0.031);
# TWFE uprn+yr: -0.133 (0.063), -0.013 (0.034). CS without covariates: -0.083 (0.090), +0.048 (0.076).
# Results of the two blocks below are in results/revival/r41c_cs_covariates.json and the R41 ledger entry.
def balanced_check():
    import pandas as pd, re
    from moderndid import att_gt, aggte
    d = pd.read_parquet('/home/user/zdata/uk_nhs/psds/r41_panel.parquet'); d['yr']=d.yr.astype(int); d['g']=d.g.astype(int)
    for y0, y1 in [(2019, 2025), (2020, 2025), (2018, 2024)]:
        s = d[d.yr.between(y0, y1)]; n = s.groupby('uprn').yr.nunique(); keep = n[n == y1 - y0 + 1].index; s = s[s.uprn.isin(keep)].copy()
        s = s[(s.g == 0) | ((s.g > y0 + 1) & (s.g <= y1))]
        s['id'] = pd.factorize(s.uprn)[0] + 1
        print(f'balanced {y0}-{y1}: treated', s[s.g > 0].uprn.nunique(), 'controls', s[s.g == 0].uprn.nunique())
        for y in ['ly_w', 'lc_w']:
            r = att_gt(data=s[['id','yr','g',y]], yname=y, tname='yr', idname='id', gname='g', control_group='nevertreated', base_period='universal', est_method='dr', random_state=1)
            a = str(aggte(r, type='simple')); m = re.search(r'│\s*(-?[\d.]+)\s*│\s*([\d.]+)\s*│', a); print('  CS', y, m.groups())
        import pyfixest as pf
        s['post'] = ((s.g > 0) & (s.yr >= s.g)).astype(int)
        for y in ['ly_w', 'lc_w']:
            t = pf.feols(f'{y} ~ post | uprn + yr', data=s, vcov={'CRV1': 'rec'}).tidy().loc['post']; print('  TWFE', y, round(t.Estimate, 4), round(t['Std. Error'], 4))

def covariate_check():
    import pandas as pd, re, json
    from moderndid import att_gt, aggte
    d = pd.read_parquet('/home/user/zdata/uk_nhs/psds/r41_panel.parquet'); d['yr']=d.yr.astype(int); d['g']=d.g.astype(int)
    top = d[d.g > 0].drop_duplicates('uprn').ptype.value_counts(); keep = top[top >= 5].index
    d = d[d.ptype.isin(keep)].copy()
    for k in keep[1:]: d['pt_' + re.sub(r'\W+', '_', k)[:20]] = (d.ptype == k).astype(int)
    cov = ' + '.join(c for c in d.columns if c.startswith('pt_') and c != 'pt_yr')
    d['id'] = pd.factorize(d.uprn)[0] + 1; out = {}
    for y in ['ly_w', 'lc_w']:
        r = att_gt(data=d[['id','yr','g',y] + [c for c in d.columns if c.startswith('pt_') and c != 'pt_yr']], yname=y, tname='yr', idname='id', gname='g',
                   xformla='~ ' + cov, control_group='nevertreated', base_period='universal', est_method='dr', allow_unbalanced_panel=True, random_state=1)
        a = str(aggte(r, type='simple', na_rm=True)); m = re.search(r'│\s*(-?[\d.]+)\s*│\s*([\d.]+)\s*│', a); out[y] = m.groups(); print('CS + property type', y, m.groups())
    json.dump(out, open('/home/user/Public-Procurement-Control-Surface/results/revival/r41c_cs_covariates.json', 'w'))

if os.environ.get("R41_DIAG"): balanced_check(); covariate_check()
