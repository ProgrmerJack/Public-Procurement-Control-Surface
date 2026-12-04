import gc, duckdb, pandas as pd, numpy as np, pyfixest as pf, json, sys, warnings
warnings.filterwarnings('ignore')
D = '/home/user/zdata/us'
con = duckdb.connect(); con.execute("SET threads=4; SET memory_limit='4GB'")
desc = json.load(open(f'{D}/rms_codes.json'))
none_codes = {'C'}
far_only = {'A', 'B'}                                   # recovered-material clauses only (FAR 52.223-4 / -9)
spec_codes = {'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M'}  # substantive: energy-efficient / bio-based / env. preferable / 2024 sustainable-products clauses
far_codes = far_only
q = lambda S: "(" + ",".join(f"'{x}'" for x in sorted(S)) + ")"
SQL = f"""SELECT fy, fy-2012 AS fy_c, offers, v_all0, v_ex0, obl0, v_all_T, v_ex_T, obl_T,
 (coalesce(rms,'')='')::INT rms_missing, (coalesce(rms,'') IN {q(far_only|spec_codes)})::INT green_any, (coalesce(rms,'') IN {q(far_only)})::INT green_far,
 (coalesce(rms,'') IN {q(spec_codes)})::INT green_spec,
 coalesce(naics2 IN ('21','22','23','31','32','33','48','49') OR naics_code LIKE '562%', false)::INT carbon,
 (end_cur IS NOT NULL AND end_cur < DATE '2026-06-30')::INT done,
 hash(coalesce(awarding_agency_code,'')||'_'||coalesce(awarding_office_code,'')) office_id,
 hash(coalesce(awarding_agency_code,'')||'_'||coalesce(awarding_office_code,''), psc4) cell,
 hash(coalesce(awarding_agency_code,'')||'_'||coalesce(awarding_office_code,''), psc4, fy) cell_fy,
 hash(psc4, fy) psc4_fy,
 hash(coalesce(awarding_agency_code,'')||'_'||coalesce(awarding_office_code,''), naics4) cellN,
 hash(coalesce(awarding_agency_code,'')||'_'||coalesce(awarding_office_code,''), naics4, fy) cellN_fy
 FROM '{D}/us_base_awards_competed.parquet' WHERE fy BETWEEN 2012 AND 2025 AND extent_competed_code IN ('A','D','F','CDO') AND """
WHERE = {
 'standalone_ge250k': "award_type_code IN ('B','D') AND v_all0 >= 250000",
 'idv_competed': "award_or_idv_flag = 'IDV'",
 'orders_ge250k': "award_type_code IN ('A','C') AND v_all0 >= 250000",
 'standalone_ge25k': "award_type_code IN ('B','D') AND v_all0 >= 25000",
 'standalone_all': "award_type_code IN ('B','D') AND v_all0 > 0",
}
def load(w):
    df = con.execute(SQL + w).df()
    for c in ['office_id','cell','cell_fy','psc4_fy','cellN','cellN_fy']:
        df[c] = pd.factorize(df[c])[0].astype(np.int32)
    df['offers_c'] = df['offers'].where((df['offers'] >= 1) & (df['offers'] < 999))
    df['single'] = np.where(df['offers_c'].notna(), (df['offers_c'] == 1).astype(float), np.nan)
    df['logoff'] = np.log(df['offers_c'])
    df['logv'] = np.log(df['v_all0'].where(df['v_all0'] > 0))
    done = df['done'] == 1
    def lr(a, b):
        ok = (df[a] > 0) & (df[b] > 0) & done
        return np.log(df[a].where(ok) / df[b].where(ok))
    df['cg_ceiling'] = lr('v_all_T', 'v_all0')     # growth of base+all-options (ceiling) value
    df['cg_current'] = lr('v_ex_T', 'v_ex0')       # growth of base+exercised-options value
    df['cg_oblig'] = lr('obl_T', 'obl0')           # growth of obligations
    df['cg_final_vs_ceiling0'] = lr('v_ex_T', 'v_all0')
    df['overrun'] = np.where(df['cg_ceiling'].notna(), (df['cg_ceiling'] > np.log(1.01)).astype(float), np.nan)
    return df
R = {'meta': {'n_competed_base_awards_in_file': int(con.execute(f"select count(*) from '{D}/us_base_awards_competed.parquet'").fetchone()[0]),
              'rms_code_descriptions': desc, 'green_any_codes': sorted(far_only | spec_codes),
              'green_far_codes': sorted(far_codes), 'green_spec_codes': sorted(spec_codes), 'sample_where': WHERE}}
def fit(fml, d, name):
    try:
        m = pf.feols(fml, data=d, vcov={'CRV1': 'office_id'}, lean=True)
        t = m.tidy()
        out = {'formula': fml, 'nobs': int(m._N), 'n_clusters_in_sample': int(d['office_id'].nunique()),
               'coef': {k: {'est': float(t.loc[k, 'Estimate']), 'se': float(t.loc[k, 'Std. Error'])} for k in t.index}}
        print(name, fml, out['nobs'], {k: (round(v['est'], 5), round(v['se'], 5)) for k, v in out['coef'].items()}, flush=True)
        return out
    except Exception as e:
        print('ERR', name, fml, e, flush=True); return {'formula': fml, 'error': str(e)}
    finally:
        gc.collect()

import os, gc
ONLY = sys.argv[1:] or list(WHERE)
TREND_ONLY = {'standalone_all'}
if os.path.exists(f'{D}/us_results.json') and sys.argv[1:]:
    old = json.load(open(f'{D}/us_results.json')); old.update({k: v for k, v in R.items() if k == 'meta'}); R = old
for sname in ONLY:
    w = WHERE[sname]
    d = load(w); d = d[d['single'].notna()].copy(); gc.collect()
    S = R[sname] = {'n': int(len(d))}
    print('=== sample', sname, len(d), flush=True)
    # 1. trend
    yr = d.groupby('fy').agg(n=('single', 'size'), single_share=('single', 'mean'), mean_offers=('offers_c', 'mean'),
                             green_any=('green_any', 'mean'), green_spec=('green_spec', 'mean'), green_far=('green_far', 'mean'),
                             rms_missing=('rms_missing', 'mean'))
    S['by_fy'] = yr.reset_index().to_dict('records')
    print(yr.round(4).to_string(), flush=True)
    S['trend_raw'] = fit('single ~ fy_c', d, sname)
    S['trend_within_office_psc4'] = fit('single ~ fy_c | cell', d, sname)
    S['trend_within_office_naics4'] = fit('single ~ fy_c | cellN', d, sname)
    S['trend_within_office_psc4_logoffers'] = fit('logoff ~ fy_c | cell', d, sname)
    m = pf.feols('single ~ i(fy, ref=2012) | cell', d, vcov={'CRV1': 'office_id'}); t = m.tidy()
    S['fy_profile_within_office_psc4'] = {k: {'est': float(t.loc[k, 'Estimate']), 'se': float(t.loc[k, 'Std. Error'])} for k in t.index}
    print(t[['Estimate', 'Std. Error']].round(4).to_string(), flush=True)
    S['trend_within_office_psc4_2012_2023'] = fit('single ~ fy_c | cell', d[d.fy <= 2023], sname)
    if sname in TREND_ONLY:
        S['note'] = 'trend models only (memory limits)'; json.dump(R, open(f'{D}/us_results.json', 'w'), indent=1, default=str); del d; gc.collect(); continue
    # 2. green vs competition
    for g in ['green_any', 'green_spec', 'green_far']:
        S[f'{g}_single_fe_cellfy'] = fit(f'single ~ {g} | cell_fy', d, sname)
        S[f'{g}_single_fe_office_psc4fy'] = fit(f'single ~ {g} | office_id + psc4_fy', d, sname)
        S[f'{g}_logoff_fe_cellfy'] = fit(f'logoff ~ {g} | cell_fy', d, sname)
        S[f'{g}_logoff_fe_office_psc4fy'] = fit(f'logoff ~ {g} | office_id + psc4_fy', d, sname)
    S['green_any_single_fe_cellfy_ctrl_logv'] = fit('single ~ green_any + logv | cell_fy', d, sname)
    S['green_any_single_fe_cellNfy'] = fit('single ~ green_any | cellN_fy', d, sname)
    # 4. carbon heterogeneity
    S['green_any_x_carbon_single'] = fit('single ~ green_any + green_any:carbon | cell_fy', d, sname)
    S['green_spec_x_carbon_single'] = fit('single ~ green_spec + green_spec:carbon | cell_fy', d, sname)
    S['green_any_x_carbon_logoff'] = fit('logoff ~ green_any + green_any:carbon | cell_fy', d, sname)
    S['carbon_share'] = float(d['carbon'].mean())
    S['green_any_share_by_carbon'] = d.groupby('carbon')['green_any'].mean().to_dict()
    # 3. cost growth (skip for IDVs: ceiling values not comparable)
    if sname != 'idv_competed':
        dc = d[d['cg_ceiling'].notna()].copy()
        for c in ['cg_ceiling', 'cg_current', 'cg_oblig', 'cg_final_vs_ceiling0']:   # winsorize 1/99 within sample
            lo, hi = dc[c].quantile([.01, .99]); dc[c] = dc[c].clip(lo, hi)
        S['cg_quantiles_raw'] = {c: d[c].quantile([.1, .25, .5, .75, .9]).to_dict() for c in ['cg_ceiling', 'cg_current', 'cg_oblig']}
        S['n_costgrowth'] = int(len(dc))
        S['cg_means'] = {c: float(dc[c].mean()) for c in ['cg_ceiling', 'cg_current', 'cg_oblig', 'cg_final_vs_ceiling0', 'overrun']}
        for y in ['cg_ceiling', 'cg_current', 'cg_oblig', 'overrun']:
            S[f'{y}_on_single_fe_cellfy'] = fit(f'{y} ~ single | cell_fy', dc, sname)
            S[f'{y}_on_single_fe_office_psc4fy'] = fit(f'{y} ~ single | office_id + psc4_fy', dc, sname)
            S[f'{y}_on_green_any_fe_cellfy'] = fit(f'{y} ~ green_any | cell_fy', dc, sname)
            S[f'{y}_on_green_spec_fe_cellfy'] = fit(f'{y} ~ green_spec | cell_fy', dc, sname)
        S['cg_ceiling_on_single_green_logv_fe_cellfy'] = fit('cg_ceiling ~ single + green_any + logv | cell_fy', dc, sname)
        S['cg_ceiling_green_x_carbon'] = fit('cg_ceiling ~ green_any + green_any:carbon | cell_fy', dc, sname)
        S['cg_ceiling_single_x_carbon'] = fit('cg_ceiling ~ single + single:carbon | cell_fy', dc, sname)
    json.dump(R, open(f'{D}/us_results.json', 'w'), indent=1, default=str)
json.dump(R, open(f'{D}/us_results.json', 'w'), indent=1, default=str)
print('DONE')
