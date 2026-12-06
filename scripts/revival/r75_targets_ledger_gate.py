#!/usr/bin/env python3
"""R75 targets-ledger data gate: counts only. Run as: python3 -I scripts/revival/r75_targets_ledger_gate.py

Reads downloads under /home/user/zdata/targets_ledger/ (untrusted data, parsed only as text/tables),
assembles target rows from each source, removes duplicates, applies the metadata-only scoreable rule of the
plan's amendment, and writes results/revival/r75_targets_ledger_gate.json and r75_targets_counted.csv.

STRICT RULE: no target is scored met/missed; outcome series are used ONLY through coverage sets (which
country-years hold a non-missing entry). Outcome values are never printed or stored.

Fixed conventions (pre-committed before counting):
 * type precedence: 1 coal/fossil phase-down, 2 vehicles, 3 methane/flaring, 4 forests/restoration,
   5 energy efficiency or intensity (any per-GDP / per-capita ratio incl. emissions intensity),
   6 renewables, 7 emissions, 8 other ("other" does not count towards the type bar).
 * distinct target key = (country, metric class, target year, value).
 * scoreable (primary, strict) needs: national level, valid country, type 1..7, value, unit, direction,
   comparator absolute or relative-to-stated-base-year (base year stated), one target year <= 2025,
   scope fields stated (for emissions: gas coverage AND land-use treatment; renewables: carrier and
   technology scope), not conditional, not BAU-relative, an independent series in the list of outcome
   series, and a non-missing coverage entry for country in target year (and base year).
 * sensitivity (relaxed): emission scope counts as stated when the dataset's own documentation states the
   gas basket (GHG), land use not required.
"""
import csv, glob, hashlib, html, json, math, os, re, sys, zipfile
from collections import Counter, defaultdict
import pandas as pd

Z = '/home/user/zdata/targets_ledger'
REPO = '/home/user/Public-Procurement-Control-Surface'
OUT_JSON = REPO + '/results/revival/r75_targets_ledger_gate.json'
OUT_CSV = REPO + '/results/revival/r75_targets_counted.csv'
TYPE_NAME = {1: 'coal/fossil phase-down', 2: 'vehicles', 3: 'methane/flaring', 4: 'forests/restoration',
             5: 'energy efficiency/intensity', 6: 'renewables', 7: 'emissions', 8: 'other'}

# ---------------------------------------------------------------- reference tables
wb = json.load(open(Z + '/z6_wb_income/wb_countries.json'))[1]
WB = {c['id']: c for c in wb if c['incomeLevel']['value'] != 'Aggregates'}
INCOME = {k: v['incomeLevel']['value'] for k, v in WB.items()}
NAME2ISO = {v['name'].lower(): k for k, v in WB.items()}
NAME2ISO.update({'czech republic': 'CZE', 'slovak republic': 'SVK', 'united kingdom': 'GBR', 'turkey': 'TUR',
                 'united states of america': 'USA', 'republic of sudan': 'SDN', 'republic of the congo': 'COG',
                 'democratic republic of the congo': 'COD', 'côte d&#039;ivoire': 'CIV', "côte d'ivoire": 'CIV',
                 'gambia': 'GMB', 'democratic republic of the congo': 'COD', 'congo': 'COG', 'united states of america': 'USA', 'burkina faso': 'BFA', 'north macedonia': 'MKD', 'kyrgyzstan': 'KGZ', 'slovenia': 'SVN',
                 'somalia': 'SOM', 'tanzania': 'TZA', 'egypt': 'EGY', 'iran': 'IRN', 'laos': 'LAO'})


def is_country(c):
    return c in WB


# ---------------------------------------------------------------- outcome-series COVERAGE (never values)
COV = {}


def build_coverage():
    # Ember: coverage sets of (iso3, year) with a non-missing entry
    e = pd.read_csv(Z + '/z5b_ember/release_generation_yearly_global.csv',
                    usecols=['ISO 3 code', 'Year', 'Area type', 'Electricity source', 'Generation (TWh)',
                             'Share of generation (%)', 'Capacity (GW)'])
    e = e[e['Area type'] == 'Country or economy']
    def cov(src, col):
        s = e[(e['Electricity source'] == src) & e[col].notna()]
        return set(zip(s['ISO 3 code'], s['Year'].astype(int)))
    COV['ember_ren_share'] = cov('Renewables', 'Share of generation (%)')
    COV['ember_ren_cap'] = cov('Renewables', 'Capacity (GW)')
    COV['ember_hydro_share'] = cov('Hydro', 'Share of generation (%)')
    COV['ember_coal_gen'] = cov('Coal', 'Generation (TWh)')
    COV['ember_years'] = (int(e.Year.min()), int(e.Year.max()))
    COV['ember_countries'] = int(e['ISO 3 code'].nunique())
    del e
    # PRIMAP-hist (third-party scenario HISTTP); only presence of an entry is tested, nothing is printed
    f = Z + '/z5a_primap/Guetschow_et_al_2026-PRIMAP-hist_v2.8_final_22-Sep-2026.csv'
    f2 = Z + '/z5a_primap/Guetschow_et_al_2026-PRIMAP-hist_v2.8_final_no_extrap_22-Sep-2026.csv'
    for tag, fn in (('primap', f), ('primap_noextrap', f2)):
        p = pd.read_csv(fn)
        yrs = [c for c in p.columns if re.fullmatch(r'\d{4}', c)]
        p = p[p['scenario (PRIMAP-hist)'] == 'HISTTP']
        for key, ent, cat in (('ghg', 'KYOTOGHG (AR6GWP100)', 'M.0.EL'), ('ch4', 'CH4', 'M.0.EL'), ('ch4_fug', 'CH4', '1.B')):
            q = p[(p['entity'] == ent) & (p['category (IPCC2006_PRIMAP)'] == cat)]
            nn = q[yrs].notna()
            s = set()
            for iso, row in zip(q['area (ISO3)'], nn.values):
                for y, ok in zip(yrs, row):
                    if ok:
                        s.add((iso, int(y)))
            COV[f'{tag}_{key}'] = s
        COV[f'{tag}_years'] = (int(yrs[0]), int(yrs[-1]))
        COV[f'{tag}_countries'] = int(p['area (ISO3)'].nunique())
        del p
    # Eurostat nrg_ind_ren (overall renewable share): keys of the JSON-stat value dict, no value read
    d = json.load(open(Z + '/z5c_eurostat/nrg_ind_ren_REN_PC.json'))
    ids = d['id']; sizes = d['size']
    idx = {k: list(v['category']['index'].keys()) for k, v in d['dimension'].items()}
    s = set()
    for flat in d['value'].keys():
        n = int(flat); coords = []
        for sz in reversed(sizes):
            coords.append(n % sz); n //= sz
        coords = list(reversed(coords))
        geo = idx['geo'][coords[ids.index('geo')]]; yr = idx['time'][coords[ids.index('time')]]
        s.add((geo, int(yr)))
    EU2ISO = {'AT': 'AUT', 'BE': 'BEL', 'BG': 'BGR', 'HR': 'HRV', 'CY': 'CYP', 'CZ': 'CZE', 'DK': 'DNK', 'EE': 'EST',
              'FI': 'FIN', 'FR': 'FRA', 'DE': 'DEU', 'EL': 'GRC', 'HU': 'HUN', 'IE': 'IRL', 'IT': 'ITA', 'LV': 'LVA',
              'LT': 'LTU', 'LU': 'LUX', 'MT': 'MLT', 'NL': 'NLD', 'PL': 'POL', 'PT': 'PRT', 'RO': 'ROU', 'SK': 'SVK',
              'SI': 'SVN', 'ES': 'ESP', 'SE': 'SWE', 'UK': 'GBR', 'NO': 'NOR', 'IS': 'ISL', 'LI': 'LIE', 'CH': 'CHE',
              'TR': 'TUR', 'ME': 'MNE', 'MK': 'MKD', 'AL': 'ALB', 'RS': 'SRB', 'BA': 'BIH', 'XK': 'XKX', 'MD': 'MDA',
              'UA': 'UKR', 'GE': 'GEO'}
    COV['eurostat_ren'] = {(EU2ISO.get(g, g), y) for g, y in s}
    COV['eurostat_geos'] = sorted({g for g, _ in s})
    COV['eurostat_years'] = (min(y for _, y in s), max(y for _, y in s))


def covered(setname, iso, years):
    return all((iso, int(y)) in COV[setname] for y in years if y not in (None, ''))


# ---------------------------------------------------------------- record model
FIELDS = ['source', 'country', 'type', 'metric', 'mclass', 'value', 'unit', 'direction', 'cmp', 'base_year', 'target_year',
          'scope_ok', 'scope_relaxed_ok', 'lulucf', 'cond', 'bau', 'level', 'legal_status', 'source_doc', 'missing', 'note']


def rec(**k):
    r = {f: '' for f in FIELDS}
    r.update(k)
    r['missing'] = list(k.get('missing', []))
    return r


def num(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except Exception:
        return None


def yr(x):
    v = num(x)
    return int(v) if v is not None and 1900 < v < 2200 else None


def mclass(t, metric, unit, cmp_):
    m = metric.lower()
    if t == 6:
        if 'transport' in m: return 'RE_transport'
        if 'heating' in m or 'heat' in m: return 'RE_heat'
        if any(w in m for w in ('capacity', ' mw', ' gw', 'installed', 'kw')): return 'RE_capacity'
        if any(w in m for w in ('electric', 'generation', 'gwh', 'power')): return 'RE_electricity'
        if 'final' in m: return 'RE_final_energy'
        if 'primary' in m: return 'RE_primary'
        return 'RE_energy_unspecified'
    if t == 7:
        if m.startswith('sector:'): return 'GHG_sector'
        if unit.startswith('net') or (str(unit) in ('net', 'net GHG', 'net CO2') ): return 'GHG_net_zero'
        if cmp_ == 'B': return 'GHG_vs_BAU'
        if cmp_ == 'R': return 'GHG_vs_base'
        return 'GHG_level'
    if t == 1:
        return 'coal_power' if 'coal' in m else 'fossil_other'
    if t == 3:
        return 'methane_fugitive' if ('fugitive' in m or 'oil and gas' in m) else ('methane_intensity' if 'per' in m else 'methane_other')
    toks = re.findall(r'[a-z]+', m)[:3]
    return TYPE_NAME[t].split('/')[0] + ':' + '_'.join(toks)


# ---------------------------------------------------------------- source 1: Erlangen renewables V3
def src_erl_ren():
    d = pd.read_csv(Z + '/z1_erlangen_renew/renewables_targets_dataV3.csv', sep=';', encoding='utf-8-sig')
    out = []
    for _, r in d.iterrows():
        misc = '' if pd.isna(r['Miscellaneous']) else str(r['Miscellaneous'])
        elec = r['Target_type'] == 'Electricity'
        metric = ('RE share of electricity' if elec else 'RE share of final energy') + '; tech=' + str(r['RE_technology'])
        miss = []
        ty = yr(r['Year_target'])
        if ty is None: miss.append('target_year')
        partial = any(k in misc for k in ('rural', 'urban', 'grid-connected'))
        relative = r['Unit'] == 'Percent additional'
        if relative: miss.append('base_year')
        out.append(rec(source='erlangen_renewables_v3', country=r['Country_code'], type=6, metric=metric,
                       mclass='RE_electricity' if elec else 'RE_final_energy', value=num(r['Target_average']), unit='pct',
                       direction='increase', cmp='R' if relative else 'A', base_year='', target_year=ty if ty else '',
                       scope_ok='Y' if not partial else 'N', scope_relaxed_ok='Y' if not partial else 'N',
                       cond='Y' if 'Conditional' in misc else 'N', bau='N', level='N', legal_status='',
                       source_doc=str(r['Source']), missing=miss + (['scope(partial coverage)'] if partial else []),
                       note=('hydro excluded' if 'hydro' in str(r['RE_technology']).lower() else 'all tech')
                       + ('; range' if not pd.isna(r['Target_minimum']) else '')))
    return out, d


# ---------------------------------------------------------------- source 1b: Erlangen climate V3 (global; supersedes the EU-27 V1/V2 files)
def src_erl_clim():
    d = pd.read_csv(Z + '/z1c_erlangen_climate_v3/climate_targets_dataV3.csv', sep=';', encoding='utf-8-sig')
    out = []
    for _, r in d.iterrows():
        iso = r['Country_code']
        ttype = r['Target_type']; unit = str(r['Target_unit'])
        ty = yr(r['Year_target']); by = yr(r['Year_base'])
        lt = r['Long_term_type']
        miss = []
        if ty is None: miss.append('target_year')
        val = num(r['Target_average'])
        if val is None: miss.append('value')
        intensity = ttype == 'Intensity'
        if pd.notna(lt) and val == -100:
            t = 7; cmp_ = 'A'; metric = 'net zero'; unit_n = 'net'; val_n = 0.0; by_n = ''
        else:
            t = 5 if intensity else 7
            cmp_ = {'Baseline': 'R', 'BAU': 'B', 'Trajectory': 'A', 'Intensity': 'R'}.get(ttype, '')
            metric = f'GHG {ttype} target'
            unit_n = unit; val_n = val; by_n = by if cmp_ == 'R' else ''
            if cmp_ == 'R' and by is None: miss.append('base_year')
            if cmp_ == '': miss.append('comparator')
        m = str(r['Miscellaneous']) if pd.notna(r['Miscellaneous']) else ''
        partial = bool(re.search(r'only|sector|power|energy|transport|industr|agri', m, re.I)) and m != ''
        cond = 'Y' if r['Conditionality'] == 'Conditional' else 'N'
        out.append(rec(source='erlangen_climate_v3', country=iso, type=t, metric=metric,
                       mclass=mclass(t, metric, unit_n, cmp_), value=val_n, unit=unit_n,
                       direction='reduce' if t == 7 and unit_n != 'net' else ('zero' if unit_n == 'net' else 'reduce'),
                       cmp=cmp_, base_year=by_n, target_year=ty if ty else '',
                       scope_ok='N', scope_relaxed_ok='N' if partial else 'Y', lulucf='unstated', cond=cond,
                       bau='Y' if ttype == 'BAU' else 'N', level='N', legal_status='', source_doc=str(r['Source']),
                       missing=miss + ['scope(land use not stated)'], note=m))
    return out, d


# ---------------------------------------------------------------- source 2: CPR annotated passages (my reading)
def src_passages():
    fl = Z + '/z2a_cpr_national_targets/passage_coding.psv'
    out = []; read = set(); none_lines = []
    for ln in open(fl):
        ln = ln.rstrip('\n')
        if not ln or ln.startswith('#'): continue
        p = ln.split('|')
        read.add(int(p[0]))
        if p[2] == 'NONE':
            none_lines.append((int(p[0]), p[3] if len(p) > 3 else '')); continue
        idx, geo, ctry, lvl, ty, metric, value, unit, cmp_, base, year, cond, bau, scope, compl, miss = p[:16]
        t = int(ty)
        v = num(value.split('-')[0]) if value not in ('-', '') else None
        if re.fullmatch(r'[\d.]+-[\d.]+', value):
            a, b = value.split('-'); v = (float(a) + float(b)) / 2
        out.append(rec(source='cpr_passages', country=ctry, type=t, metric=metric, mclass=mclass(t, metric, unit, cmp_),
                       value=v if v is not None else '', unit=unit, direction='zero' if unit.startswith('net') else 'change',
                       cmp=cmp_, base_year=base if base not in ('-', '') else '', target_year=int(year) if year.isdigit() else '',
                       scope_ok=scope, scope_relaxed_ok=scope, lulucf='', cond=cond, bau=bau, level=lvl,
                       legal_status='', source_doc=f'CPR passage {idx} (geo={geo})',
                       missing=[] if miss == '-' else [x for x in re.split(r'[,]', miss) if x], note='compl=' + compl))
    return out, read, none_lines


# ---------------------------------------------------------------- source 3: Climate Watch ndc_content (+ Pledges)
GWORD = re.compile(r'(\d+(?:\.\d+)?)\s*(?:%|per\s?cent|percent)', re.I)


def clean(t):
    t = html.unescape(str(t)); t = re.sub(r'<[^>]+>', ' ', t); return re.sub(r'\s+', ' ', t).strip()


def parse_targets(text):
    """deterministic regex reading of a target text -> list of dicts (value, year, base, bau, cond)"""
    t = clean(text); res = []
    ms = list(GWORD.finditer(t))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        win = t[m.end(): min(end, m.end() + 170)]
        pre = t[max(0, m.start() - 110): m.start()]
        y = re.search(r'(?:by|in|until|before|to|for)\s+(?:the\s+year\s+)?(20[1-5]\d)', win) or re.search(r'\b(20[1-5]\d)\b', win)
        if not y:
            y = re.search(r'(?:by|in)\s+(20[1-5]\d)', pre)
        base = re.search(r'(?:below|from|compared (?:to|with)|relative to|against|over|vs\.?|than|baseline of)\s+(?:the\s+)?(?:\w+\s+){0,3}?(?:levels?\s+(?:of|in)\s+)?(?:the\s+)?(?:year\s+)?(19\d\d|20[01]\d)\b', win)
        bau = re.search(r'business[- ]as[- ]usual|\bBAU\b|baseline scenario|reference scenario|projected', win + pre, re.I)
        cw = (win + pre).lower()
        cond = 'N'
        if re.search(r'(?<!un)conditional', cw): cond = 'Y'
        res.append(dict(value=float(m.group(1)), year=int(y.group(1)) if y else None,
                        base=int(base.group(1)) if base else None, bau=bool(bau), cond=cond,
                        ctx=(pre[-60:] + m.group(0) + win[:60])))
    return res


def kind_from_text(ctx):
    c = ctx.lower()
    if 'coal' in c: return 1
    if re.search(r'vehicle|\bev\b|electric car|fleet', c): return 2
    if 'methane' in c or 'flaring' in c: return 3
    if re.search(r'forest|hectare|reforest|afforest|deforest|tree cover', c): return 4
    if re.search(r'efficien|intensity|per unit of gdp|per capita|energy saving', c): return 5
    if re.search(r'renewable|solar|wind|hydro|non-fossil|electricity', c): return 6
    if re.search(r'emission|ghg|greenhouse|co2|carbon', c): return 7
    return 8


def src_climatewatch():
    d = pd.read_csv(Z + '/z3_climatewatch/ex/ndc_content.csv')
    out = []; stats = Counter()
    cw = d[d.Source == 'Climate Watch']
    # country-level agreement of coverage fields (rows cannot be paired to a specific NDC version)
    land = {}; gas = {}
    for iso, g in cw[cw['Indicator ID'] == 'coverage_lulucf'].groupby('ISO'):
        vals = set(g['Value'].astype(str).str.lower())
        land[iso] = 'included' if all('covered' in v and 'not' not in v for v in vals) else ('excluded' if all('not' in v for v in vals) else 'mixed')
    for iso, g in cw[cw['Indicator ID'] == 'coverage_ghg'].groupby('ISO'):
        gas[iso] = len(set(g['Value'].astype(str))) >= 1
    for key, typ in (('ghg_target', None), ('non_ghg_target', None)):
        g = cw[cw['Indicator ID'] == key]
        stats[key + '_rows'] = len(g)
        for _, r in g.iterrows():
            txt = r['Value']
            if pd.isna(txt): continue
            for pt in parse_targets(txt):
                t = 7 if key == 'ghg_target' else kind_from_text(pt['ctx'])
                if key == 'ghg_target' and re.search(r'intensity|per unit|per capita|per gdp', pt['ctx'], re.I): t = 5
                if key == 'ghg_target' and re.search(r'renewable|forest|efficien', pt['ctx'], re.I): t = kind_from_text(pt['ctx'])
                miss = []
                if pt['year'] is None: miss.append('target_year')
                cmp_ = 'B' if pt['bau'] else ('R' if pt['base'] else 'A')
                if cmp_ == 'A' and t in (5, 7): miss.append('comparator(base or BAU not stated)')
                lu = land.get(r['ISO'], 'unstated')
                scope_ok = 'Y' if (key == 'ghg_target' and lu in ('included', 'excluded') and gas.get(r['ISO'])) else 'N'
                if scope_ok == 'N': miss.append('scope')
                out.append(rec(source='climatewatch_ndc', country=r['ISO'], type=t, metric=clean(pt['ctx'])[:90],
                               mclass=mclass(t, pt['ctx'], 'pct', cmp_), value=pt['value'], unit='pct', direction='change', cmp=cmp_,
                               base_year=pt['base'] or '', target_year=pt['year'] or '', scope_ok=scope_ok,
                               scope_relaxed_ok='Y' if key == 'ghg_target' else 'N', lulucf=lu, cond=pt['cond'], bau='Y' if pt['bau'] else 'N',
                               level='N', legal_status='', source_doc='Climate Watch NDC content / ' + key, missing=miss))
    pl = d[d.Source == 'Pledges']
    stats['pledge_countries'] = pl.ISO.nunique()
    for iso, g in pl.groupby('ISO'):
        f = {k: v for k, v in zip(g['Indicator ID'], g['Value'])}
        summ = clean(f.get('pledge_summary', ''))
        pts = parse_targets(summ)
        stats['pledge_with_percent'] += 1 if pts else 0
        ty = yr(f.get('pledge_target_year')); by = yr(f.get('pledge_base_year'))
        for pt in pts:
            bau = pt['bau'] or 'BAU' in str(f.get('pledge_ghg_type', '')) or 'aseline' in str(f.get('pledge_ghg_type', ''))
            year = pt['year'] or ty
            miss = []
            if year is None: miss.append('target_year')
            cmp_ = 'B' if bau else ('R' if (pt['base'] or by) else 'A')
            if cmp_ == 'A': miss.append('comparator')
            out.append(rec(source='climatewatch_pledges2020', country=iso, type=kind_from_text(pt['ctx']) if kind_from_text(pt['ctx']) != 7 else 7,
                           metric='pledge: ' + pt['ctx'][:80], mclass=mclass(7, pt['ctx'], 'pct', cmp_), value=pt['value'], unit='pct',
                           direction='change', cmp=cmp_, base_year=pt['base'] or by or '', target_year=year or '',
                           scope_ok='N', scope_relaxed_ok='Y', lulucf='unstated', cond=pt['cond'], bau='Y' if bau else 'N',
                           level='N', legal_status='', source_doc='Climate Watch Pledges (2020)', missing=miss + ['scope']))
    return out, d, stats


# ---------------------------------------------------------------- source 4a: Climate Policy Database v2025 impact indicators
CPDB_MAP = {'GHG emissions reduction (%)': (7, 'pct red'), 'GHG emissions reduction (GtCO2eq)': (7, 'GtCO2e red'),
            'Share of renewables (%)': (6, 'pct'), 'Capacity of renewables (MW)': (6, 'MW'),
            'Energy efficiency improvement target (%)': (5, 'pct'), 'Energy intensity per GDP improvement target (%)': (5, 'pct'),
            'Vehicle fuel consumption (km/l)': (2, 'km/l'), 'Vehicle emissions standards (gCO2/km)': (2, 'gCO2/km'),
            'Afforested/Reforested area (ha/year)': (4, 'ha/yr'), 'GHG intensity per GDP target (gCO2eq/US$)': (5, 'gCO2/US$'),
            'Energy efficiency target (J/US$)': (5, 'J/US$')}


def src_cpdb():
    d = pd.read_csv(Z + '/z4a_cpdb/ClimatePolicyDatabase_v2025.csv', low_memory=False)
    out = []; st = Counter()
    for _, r in d.iterrows():
        if pd.isna(r['impact_indicators.name']): continue
        st['rows_with_indicator'] += 1
        names = [x.strip() for x in str(r['impact_indicators.name']).split(', ')]
        # names contain no commas except none observed; values and years are parallel lists
        vals = [x.strip() for x in str(r['impact_indicators.value']).split(',')]
        tys = [x.strip() for x in str(r['impact_indicators.target_year']).split(',')]
        bys = [x.strip() for x in str(r['impact_indicators.base_year']).split(',')] if pd.notna(r['impact_indicators.base_year']) else []
        if not (len(names) == len(vals) == len(tys)):
            st['misaligned_lists'] += 1; continue
        pi = str(r['policy_instrument']) if pd.notna(r['policy_instrument']) else ''
        legal = 'non-binding' if 'non-binding' in pi else ('binding regulatory instrument' if re.search(r'Regulatory|standards|Law', pi) else '')
        for i, n in enumerate(names):
            if n not in CPDB_MAP: st['unmapped_name'] += 1; continue
            t, u = CPDB_MAP[n]
            by = yr(bys[i]) if i < len(bys) and len(bys) == len(names) else None
            miss = ['scope']
            ty = yr(tys[i])
            if ty is None: miss.append('target_year')
            cmp_ = 'R' if by else 'A'
            if t == 7 and not by: miss.append('base_year')
            if t == 5 and not by: miss.append('base_year')
            out.append(rec(source='cpdb_v2025', country=r['country_iso'], type=t, metric=n, mclass=mclass(t, n, u, cmp_),
                           value=num(vals[i]) if num(vals[i]) is not None else '', unit=u, direction='change', cmp=cmp_,
                           base_year=by or '', target_year=ty or '', scope_ok='N', scope_relaxed_ok='N', cond='N', bau='N',
                           level='N' if r['jurisdiction'] == 'Country' else 'S', legal_status=legal,
                           source_doc=str(r['reference'])[:120], missing=miss))
    return out, d, st


# ---------------------------------------------------------------- source 4b: Net Zero Tracker via OWID copy
def src_nzt():
    d = pd.read_csv(Z + '/z4b_nzt_owid/net-zero-targets.csv'); c = d.columns[-1]
    out = []
    for _, r in d.iterrows():
        m = re.match(r'(.*?)\s*\((\d{4})\)', str(r[c]))
        if not m: continue
        status = m.group(1).strip(); y = int(m.group(2))
        out.append(rec(source='nzt_owid', country=r['Code'], type=7, metric='net zero (status ' + status + ')', mclass='GHG_net_zero',
                       value=0.0, unit='net', direction='zero', cmp='A', target_year=y, scope_ok='N', scope_relaxed_ok='N',
                       lulucf='unstated', cond='N', bau='N', level='N', legal_status=status, source_doc='Net Zero Tracker via OWID',
                       missing=['scope(gases, land use not stated)']))
    return out, d


# ---------------------------------------------------------------- source 4d: EU 2020 national targets (EUR-Lex)
def clean_eurlex(f):
    t = open(f, errors='ignore').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    t = re.sub(r'</(td|th)>', '|', t); t = re.sub(r'</tr>', '\n', t); t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'[ \t\xa0\n]+', ' ', html.unescape(t))


def src_eu2020():
    out = []
    t = clean_eurlex(Z + '/z4d_eu2020/dir_2009_28_EC.html'); i = t.find('ANNEX I National overall targets')
    seg = t[i:i + 2500]
    for m in re.finditer(r'\| ([A-Z][A-Za-z ]+?) \| (\d+,\d) % \| (\d+) %(?= \|)', seg):
        iso = NAME2ISO.get(m.group(1).strip().lower())
        out.append(rec(source='eu_directive_2009_28', country=iso or m.group(1), type=6, metric='RE share of gross final energy consumption (2020 national target)',
                       mclass='RE_final_energy', value=float(m.group(3)), unit='pct', direction='increase', cmp='A', target_year=2020,
                       scope_ok='Y', scope_relaxed_ok='Y', cond='N', bau='N', level='N', legal_status='in law (EU Directive, binding)',
                       source_doc='Directive 2009/28/EC Annex I', missing=[]))
    t = clean_eurlex(Z + '/z4d_eu2020/dec_406_2009_EC.html'); idxs = [m.start() for m in re.finditer('ANNEX II', t)]
    seg = t[idxs[-1]: idxs[-1] + 1800] if idxs else ''
    seg = t[idxs[0]:] if len(idxs) == 1 else seg
    for m in re.finditer(r'\| ([A-Z][A-Za-z ]+?) \| ([–-]?\d+) %(?= \|)', t[idxs[0]:idxs[0] + 1300] if idxs else ''):
        iso = NAME2ISO.get(m.group(1).strip().lower())
        if not iso: continue
        v = float(m.group(2).replace('–', '-'))
        out.append(rec(source='eu_decision_406_2009', country=iso, type=7, metric='SECTOR: non-ETS GHG change 2020 vs 2005', mclass='GHG_sector',
                       value=v, unit='pct change', direction='change', cmp='R', base_year=2005, target_year=2020, scope_ok='Y',
                       scope_relaxed_ok='Y', lulucf='excluded', cond='N', bau='N', level='N', legal_status='in law (EU Decision, binding)',
                       source_doc='Decision 406/2009/EC Annex II', missing=[]))
    return out


# ---------------------------------------------------------------- source 4c: Bonn Challenge pledges pages
def src_bonn():
    out = []; unmatched = []
    for f in sorted(glob.glob(Z + '/z4c_bonn/pages/*.html')):
        t = open(f, errors='ignore').read()
        name = re.search(r'<title>\s*([^<|]+?)\s*\|', t)
        name = html.unescape(name.group(1)).strip() if name else os.path.basename(f)[:-5]
        vals = re.findall(r'pledge-dates__date-value">\s*([^<]*?)\s*</div>', t)
        pa = re.search(r'pledged-area">.*?pledge-graph__data-value">\s*([^<]*?)\s*</div>', t, re.S)
        ha = re.match(r'([\d,]+)', pa.group(1)) if pa else None
        iso = NAME2ISO.get(name.lower())
        if not iso:
            unmatched.append(name); continue
        v = float(ha.group(1).replace(',', '')) if ha else None
        ty = yr(vals[1]) if len(vals) > 1 and vals[1] else None
        out.append(rec(source='bonn_challenge', country=iso, type=4, metric='forest landscape restoration pledge (area)', mclass='forest_restoration_area',
                       value=v if v else '', unit='ha', direction='increase', cmp='A', target_year=ty or '', scope_ok='Y', scope_relaxed_ok='Y',
                       cond='N', bau='N', level='N', legal_status='', source_doc='bonnchallenge.org/pledges/' + os.path.basename(f)[:-5],
                       missing=([] if ty else ['target_year']) + ([] if v else ['value'])))
    return out, unmatched


# ---------------------------------------------------------------- series availability (coverage only)
def series_check(r):
    """returns (series_name or None, reason or None). reason None = covered."""
    t = r['type']; c = r['country']; ty = r['target_year']; by = r['base_year']
    yrs = [ty] + ([by] if (r['cmp'] == 'R' and str(by).isdigit()) else [])
    yrs = [int(y) for y in yrs if str(y).isdigit()]
    mc = r['mclass']; m = r['metric'].lower()
    if t == 6:
        if mc == 'RE_capacity' and re.search(r'wind|solar|\bpv\b|hydro|biomass|biogas|offshore|nuclear|geothermal|cogeneration', m):
            return None, 'no independent series check for single-technology capacity (only aggregate renewables checked)'
        if mc in ('RE_electricity', 'RE_capacity'):
            nonhydro = 'hydro' in m and any(w in m for w in ('non-hydro', 'excl', 'except', 'other than', 'non-large', 'small', 'mini'))
            sets = ['ember_ren_cap'] if mc == 'RE_capacity' else ['ember_ren_share']
            if nonhydro: sets.append('ember_hydro_share')
            ok = all(covered(s, c, yrs) for s in sets)
            return 'Ember', None if ok else 'no coverage entry (country-year)'
        if mc == 'RE_final_energy' and 'gross final' in m or (mc == 'RE_final_energy' and r['source'].startswith(('erlangen', 'eu_dir'))):
            ok = covered('eurostat_ren', c, yrs)
            return 'Eurostat', None if ok else 'no coverage entry (country-year; Eurostat covers European countries only)'
        return None, 'no independent series for this metric (not electricity/capacity/overall final-energy share)'
    if t == 7:
        if mc in ('GHG_vs_base', 'GHG_level', 'GHG_net_zero'):
            if r['lulucf'] == 'included' or mc == 'GHG_net_zero':
                return None, 'no independent series (PRIMAP-hist file holds national total excluding land use only)'
            if r['lulucf'] == 'unstated' and r['_strict']:
                return None, 'land use not stated'
            ok = covered('primap_ghg', c, yrs)
            return 'PRIMAP-hist', None if ok else 'no coverage entry (country-year)'
        return None, 'no independent series (sector subset / BAU)'
    if t == 3:
        if mc == 'methane_fugitive':
            ok = covered('primap_ch4_fug', c, yrs)
            return 'PRIMAP-hist', None if ok else 'no coverage entry (country-year)'
        return None, 'no independent series for this methane metric'
    if t == 1:
        if mc == 'coal_power':
            ok = covered('ember_coal_gen', c, yrs)
            return 'Ember', None if ok else 'no coverage entry (country-year)'
        return None, 'no independent series for this fossil metric'
    return None, 'no independent series in the list for type ' + TYPE_NAME[t]


# ---------------------------------------------------------------- main
def main():
    build_coverage()
    allrecs = []; info = {}
    r1, d1 = src_erl_ren(); allrecs += r1
    r1c, d1c = src_erl_clim(); allrecs += r1c
    r2, read, none_lines = src_passages(); allrecs += r2
    r3, d3, st3 = src_climatewatch(); allrecs += r3
    r4, d4, st4 = src_cpdb(); allrecs += r4
    r5, d5 = src_nzt(); allrecs += r5
    r6 = src_eu2020(); allrecs += r6
    r7, bonn_unmatched = src_bonn(); allrecs += r7

    # ---- per-source raw counts
    raw = Counter(r['source'] for r in allrecs)
    # ---- national + valid-country filter
    excl = Counter()
    kept = []
    for r in allrecs:
        if r['level'] != 'N': excl['not national (%s)' % r['level']] += 1; continue
        if not is_country(r['country']): excl['country not identified/valid'] += 1; continue
        kept.append(r)
    # ---- completeness
    for r in kept:
        miss = list(r['missing'])
        if r['value'] == '' or r['value'] is None: miss.append('value')
        if not r['unit']: miss.append('unit')
        if r['cmp'] == 'R' and not str(r['base_year']).isdigit(): miss.append('base_year')
        if r['target_year'] == '': miss.append('target_year')
        if r['cmp'] == '': miss.append('comparator')
        r['missing_all'] = sorted(set(m.split('(')[0] if m.startswith('scope') else m for m in miss))
        r['_has_scope_gap'] = r['scope_ok'] != 'Y'
    # ---- duplicate removal: key (country, metric class, target year, value)
    def key(r):
        v = r['value']
        return (r['country'], r['mclass'], r['target_year'], round(float(v), 2) if v not in ('', None) else None)
    groups = defaultdict(list)
    for r in kept: groups[key(r)].append(r)
    distinct = []; dup_within = 0; dup_cross = 0; pair = Counter()
    def completeness(r):
        return (r['scope_ok'] == 'Y', len(r['missing_all']) == 0, r['legal_status'] != '')
    for k, g in groups.items():
        if k[3] is None or k[2] == '':
            # no value or no year: cannot be matched; keep each record as its own entry
            for r in g:
                r['sources'] = [r['source']]; r['n_merged'] = 1; distinct.append(r)
            continue
        best = sorted(g, key=lambda r: (not (r['scope_ok'] == 'Y'), len(r['missing_all']), r['source']))[0]
        srcs = sorted(set(x['source'] for x in g))
        n = len(g) - 1
        if len(srcs) == 1: dup_within += n
        else:
            dup_cross += n
            for a in srcs:
                for b in srcs:
                    if a < b: pair[(a, b)] += 1
        merged = dict(best)
        merged['sources'] = srcs; merged['n_merged'] = len(g)
        ls = [x['legal_status'] for x in g if x['legal_status']]
        merged['legal_status'] = ls[0] if ls else ''
        # merged field fill: scope stated by any source that also supplies all other fields
        distinct.append(merged)
    # ---- classify each distinct target
    def band(y):
        if y == '' or y is None: return ''
        y = int(y)
        return '<=2023' if y <= 2023 else ('2024' if y == 2024 else ('2025' if y == 2025 else '>2025'))
    def classify(r, strict):
        r['_strict'] = strict
        reasons = []
        t = r['type']
        if t == 8: reasons.append('other type (no independent series; not counted to type bar)')
        miss = [m for m in r['missing_all'] if not (m == 'scope' and not strict)]
        if not strict and r['scope_relaxed_ok'] == 'Y':
            miss = [m for m in miss if m != 'scope']
        elif strict and r['scope_ok'] != 'Y' and 'scope' not in miss:
            miss.append('scope')
        b = band(r['target_year'])
        if b == '>2025': return 'deadline after 2025', None, b, miss
        if miss: return 'missing field: ' + '+'.join(sorted(set(miss))), None, b, miss
        if r['bau'] == 'Y' or r['cmp'] == 'B': return 'relative to business-as-usual', None, b, miss
        if r['cond'] == 'Y': return 'conditional', None, b, miss
        if t == 8: return 'no independent series (type other)', None, b, miss
        ser, why = series_check(r)
        if ser is None: return why if why else 'no independent series', None, b, miss
        if why: return why, ser, b, miss
        return 'SCOREABLE', ser, b, miss
    rows = []
    for r in distinct:
        s_reason, s_ser, b, miss = classify(r, True)
        x_reason, x_ser, _, _ = classify(r, False)
        r['reason'] = s_reason; r['series'] = s_ser or ''; r['band'] = b
        r['scoreable'] = s_reason == 'SCOREABLE'
        r['reason_relaxed'] = x_reason; r['scoreable_relaxed'] = x_reason == 'SCOREABLE'
        r['income'] = INCOME.get(r['country'], '')
        rows.append(r)

    # ---- aggregates
    def agg(flag):
        sel = [r for r in rows if r[flag]]
        by_type = Counter(r['type'] for r in sel); by_band = Counter(r['band'] for r in sel)
        by_src = Counter(); by_src_c = defaultdict(set)
        for r in sel:
            for s in r['sources']: by_src[s] += 1; by_src_c[s].add(r['country'])
        non_re = [r for r in sel if r['type'] != 6]
        types50 = [t for t, n in by_type.items() if n >= 50 and t != 8]
        legal = sum(1 for r in sel if r['legal_status'])
        inc = sum(1 for r in sel if r['income'])
        return dict(n=len(sel), countries=len({r['country'] for r in sel}), by_type={TYPE_NAME[k]: v for k, v in sorted(by_type.items())},
                    by_band=dict(by_band), by_source={k: v for k, v in by_src.items()}, countries_by_source={k: len(v) for k, v in by_src_c.items()},
                    n_outside_renewables=len(non_re), countries_outside_renewables=len({r['country'] for r in non_re}),
                    n_types_ge50=len(types50), types_ge50=[TYPE_NAME[t] for t in types50],
                    share_legal_known=round(legal / len(sel), 4) if sel else None, share_income_group=round(inc / len(sel), 4) if sel else None,
                    cross=dict(Counter((TYPE_NAME[r['type']], r['band']) .__str__() for r in sel)))
    def decision(a):
        n = a['n']; non_re = a['n_outside_renewables']; nt = a['n_types_ge50']; cn = a['countries_outside_renewables']
        if n >= 600 and non_re >= 200 and nt >= 4 and cn >= 40: return 'Pass (row 1: 600+, 200+ outside renewables, 4+ types >=50, 40+ countries with non-renewable target)'
        if n >= 400: return 'Narrow (row 2: 400+ scoreable but not all Pass conditions)'
        return 'Fail (row 3: under 400 scoreable)'
    A = agg('scoreable'); AX = agg('scoreable_relaxed')
    A['decision_row'] = decision(A); AX['decision_row'] = decision(AX)

    # ---- not-scoreable by reason, restricted to targets with deadline <= 2025
    le25 = [r for r in rows if r['band'] in ('<=2023', '2024', '2025')]
    reason_c = Counter(r['reason'] for r in le25 if not r['scoreable'])
    reason_missing_field = Counter()
    for r in le25:
        if r['reason'].startswith('missing field'):
            for m in r['reason'].split(': ')[1].split('+'): reason_missing_field[m] += 1
    nonex = {'relative to business-as-usual': sum(1 for r in le25 if r['bau'] == 'Y' or r['cmp'] == 'B'),
             'conditional': sum(1 for r in le25 if r['cond'] == 'Y')}
    # passages
    pas = [r for r in allrecs if r['source'] == 'cpr_passages']
    pass_lines = len(pas)
    pas_by_p = defaultdict(list)
    for r in pas:
        pas_by_p[int(r['source_doc'].split()[2])].append(r)
    flagged = pd.read_parquet(Z + '/z2a_cpr_national_targets/train-00000-of-00001.parquet')
    flagged = flagged[(flagged[['annotation_NZT', 'annotation_Reduction', 'annotation_Other']].sum(axis=1) > 0)]
    n_flagged = len(flagged)
    complete_pas = [r for r in pas if r['note'] == 'compl=Y' and r['level'] == 'N' and is_country(r['country'])]
    def pstat(f): return sum(1 for p, rs in pas_by_p.items() if any(f(r) for r in rs))
    passage_summary = dict(
        flagged_target_passages_in_file=int(n_flagged), passages_read_by_me=len(read), passages_not_yet_read=int(n_flagged) - len(read),
        passages_with_no_target_found=len(none_lines), none_reasons=dict(Counter(x[1] for x in none_lines)),
        target_lines_coded=pass_lines, passages_stating_a_number=pstat(lambda r: r['value'] != ''),
        passages_stating_a_deadline_year=pstat(lambda r: r['target_year'] != ''),
        passages_with_a_complete_national_target=len({int(r['source_doc'].split()[2]) for r in complete_pas}),
        complete_national_target_lines=len(complete_pas),
        complete_by_type={TYPE_NAME[k]: v for k, v in sorted(Counter(r['type'] for r in complete_pas).items())},
        complete_conditional=sum(1 for r in complete_pas if r['cond'] == 'Y'), complete_bau=sum(1 for r in complete_pas if r['bau'] == 'Y'),
        complete_deadline_le2025=sum(1 for r in complete_pas if r['target_year'] != '' and int(r['target_year']) <= 2025),
        lines_not_complete=Counter(m for r in pas if r['note'] != 'compl=Y' for m in (r['missing'] or ['unspecified'])),
        lines_by_level=dict(Counter(r['level'] for r in pas)),
        country_label_mismatch_lines=sum(1 for r in pas if r['country'] not in ('UNK',) and r['source_doc'].split('geo=')[1].rstrip(')') != r['country']),
        country_unidentified_lines=sum(1 for r in pas if r['country'] == 'UNK'))
    passage_summary['lines_not_complete'] = dict(passage_summary['lines_not_complete'])

    # ---- per-source access/fields summary (rows/countries computed from files)
    def nc(df, col): return int(df[col].nunique())
    srcinfo = {
        'erlangen_renewables_v3': dict(url='https://zenodo.org/records/21106558', access='opened normally (Zenodo API, no account)',
            licence='record metadata CC BY 4.0; record text and metadata files say CC BY-SA 4.0 (conflict)', rows=len(d1), countries=nc(d1, 'Country_code'),
            fields_structured=['country', 'metric (electricity / final energy)', 'unit (percent)', 'direction (implied: increase)', 'value (min/max/average/consistent)',
                               'comparator (absolute share; 2 rows "Percent additional")', 'target year', 'scope (technology field; Miscellaneous notes)', 'conditional (Miscellaneous only: 1 row)', 'source document (URL)', 'income group'],
            fields_text_only=['base year (none; only 2 relative rows)', 'legal status (absent)']),
        'erlangen_climate_v3_global': dict(url='https://zenodo.org/records/21107298', access='opened normally (found while checking the EU-27 files; global, 2026-07)',
            licence='record CC BY 4.0; metadata files CC BY-SA 4.0', rows=len(d1c), countries=nc(d1c, 'Country_code'),
            fields_structured=['country', 'metric type (baseline/BAU/trajectory/intensity)', 'unit', 'direction (negative = reduction)', 'value', 'comparator', 'base year', 'target year', 'conditional flag', 'source document', 'BAU level (text)'],
            fields_text_only=['gas coverage and land use (only dataset documentation; Miscellaneous notes)', 'legal status (absent)']),
        'erlangen_climate_v1_v2_eu27': dict(url='https://zenodo.org/records/15476049 and /18482359', access='opened normally', licence='CC BY 4.0 (record)',
            rows='141 (V1, 27 countries) and 162 (V2, 27 countries)', note='V2 holds the 162 rows that V3 marks as added in V1; V3 used'),
        'cpr_passages': dict(url='https://huggingface.co/datasets/ClimatePolicyRadar/national-climate-targets', access='opened normally (not gated)', licence='CC BY 4.0',
            rows=int(pd.read_parquet(Z + '/z2a_cpr_national_targets/train-00000-of-00001.parquet').shape[0]), flagged_as_target=int(n_flagged),
            countries_flagged=int(flagged.geography.nunique()),
            fields_structured=['text', 'geography (country code; unreliable for some documents)', 'region', 'translated', 'annotation flags NZT/Reduction/Other'],
            fields_text_only=['value', 'metric', 'unit', 'direction', 'comparator', 'base year', 'target year', 'scope', 'conditional', 'legal status', 'source document']),
        'cpr_stocktake': dict(url='https://huggingface.co/datasets/ClimatePolicyRadar/global-stocktake-documents', access='opened normally (not gated)', licence='CC BY 4.0 per card (tag "cc")',
            rows='1,241,872 text blocks in full_text.parquet (card says 1,578,645); 1,742 documents in metadata.csv', countries=200,
            fields_structured=['document metadata, geography_iso, date, type'], fields_text_only=['every target field']),
        'climatewatch': dict(url='https://www.climatewatchdata.org/api/v1/data/ndc_content/download.csv', access='opened normally (public bulk file, no account)',
            licence='Climate Watch NDC content: CC BY-NC 4.0 (sources.csv); DIE rows CC BY 4.0; WB rows World Bank terms', rows=len(d3), countries=nc(d3, 'ISO'),
            fields_structured=['country', 'target year (text field)', 'target type flags (base-year / baseline / fixed-level / trajectory / intensity)', 'gas coverage (text)', 'land-use coverage flag', 'source document (pledge link)'],
            fields_text_only=['value', 'unit', 'comparator numbers', 'base-year number', 'conditional flag', 'legal status']),
        'cpdb_v2025': dict(url='https://zenodo.org/records/19682932 (linked from climatepolicydatabase.org)', access='opened normally (Zenodo CSV; the site page itself has no direct file link)',
            licence='CC BY 4.0 (Zenodo record)', rows=len(d4), countries=nc(d4, 'country_iso'),
            fields_structured=['country', 'metric name with unit (impact_indicators.name)', 'value', 'base year (partial)', 'target year', 'policy instrument / status (legal-type hints)', 'source reference'],
            fields_text_only=['scope', 'direction (implicit in name)', 'conditional', 'legal status of the target itself']),
        'nzt_owid': dict(url='https://zerotracker.net (Download Data) ; copy used: https://ourworldindata.org/grapher/net-zero-targets', access='Net Zero Tracker own download NOT opened: the Download Data button opens a name/e-mail form with reCAPTCHA and e-mails a link. OWID copy (status + year only, 197 countries) opened normally',
            licence='not stated in the downloaded files (NZT terms page states no licence); OWID file metadata cites Net Zero Tracker (2026)', rows=len(d5), countries=nc(d5, 'Entity'),
            fields_structured=['country', 'target status (in law / policy / pledge ...)', 'target year'], fields_text_only=['interim targets (not in the copy)', 'value', 'base year', 'scope']),
        'bonn_challenge': dict(url='https://www.bonnchallenge.org/pledges', access='opened normally (84 pledge pages)', licence='not stated on the pages read (copyright IUCN footer)',
            rows=84, countries='see json: matched country-level pledges', fields_structured=['pledging entity', 'pledged area (ha)', 'target date (39 of 84 pages)'], fields_text_only=['legal status']),
        'new_york_declaration': dict(url='https://forestdeclaration.org/', access='forestdeclaration.org opened normally; nydfglobalplatform.org blocked (Cloudflare challenge, not retried)',
            licence='not read', note='global goals; no country-level quantified list found on the pages read'),
        'eu_2020_targets': dict(url='https://eur-lex.europa.eu (Directive 2009/28/EC Annex I; Decision 406/2009/EC Annex II)', access='opened normally',
            licence='EU legal text, reuse per EUR-Lex terms (not read)', rows=len(r6), countries=len({r['country'] for r in r6}),
            fields_structured=['country', 'value', 'target year 2020', 'unit', 'legal status (binding act)', 'source document'], fields_text_only=['energy-efficiency national 2020 targets: not located as a table (Eurostat Statistics Explained page opened; no structured national-target table found)']),
        'primap_hist': dict(url='https://zenodo.org/records/22876287', access='opened normally', licence='CC BY-NC-SA 4.0 (record)', years=COV['primap_years'], countries=COV['primap_countries'],
            definition='national emissions by gas and IPCC category, scenario HISTCR (country-reported priority) and HISTTP (third-party priority; used here); the CSV holds national total excluding land use (M.0.EL), sectors 1,2,M.AG,4,5, no land-use category'),
        'ember': dict(url='https://ember-energy.org/data/yearly-electricity-data/', access='opened normally', licence='CC BY 4.0 (Ember Creative Commons page)', years=COV['ember_years'], countries=COV['ember_countries'],
            definition='yearly generation (TWh), share of generation, capacity (GW), emissions by source and country'),
        'eurostat_nrg_ind_ren': dict(url='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_ind_ren', access='opened normally (public API)', licence='Eurostat reuse policy (not read)',
            years=COV['eurostat_years'], geos=len(COV['eurostat_geos']), definition='share of renewable energy in gross final energy consumption, overall (REN) and by sector; only overall downloaded'),
        'satellite_forest': dict(url='https://data-api.globalforestwatch.org/dataset/umd_tree_cover_loss ; Hansen GFC download page', access='dataset description and download page opened; no country-statistics table opened (country query needs an API key; not used)',
            licence='CC BY 4.0 (API metadata)', years='2001-2025 (version 1.13 per page)', definition='annual tree cover loss, 30 m raster; tree cover = vegetation above 5 m, natural forest or plantation'),
        'world_bank_income': dict(url='https://api.worldbank.org/v2/country', access='opened normally', licence='not stated in the response', rows=len(WB)),
    }

    # ---- write CSV
    cols = ['target_id', 'country', 'type', 'type_name', 'metric', 'metric_class', 'value', 'unit', 'direction', 'comparator', 'base_year',
            'target_year', 'deadline_band', 'scope_stated', 'conditional', 'bau_relative', 'legal_status', 'income_group', 'sources', 'n_merged',
            'source_doc', 'scoreable', 'reason', 'scoreable_relaxed_scope', 'reason_relaxed', 'series', 'missing_fields']
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    rows.sort(key=lambda r: (r['country'], r['type'], str(r['target_year']), str(r['value'])))
    with open(OUT_CSV, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(cols)
        for i, r in enumerate(rows, 1):
            w.writerow([f'T{i:05d}', r['country'], r['type'], TYPE_NAME[r['type']], r['metric'], r['mclass'], r['value'], r['unit'], r['direction'],
                        r['cmp'], r['base_year'], r['target_year'], r['band'], r['scope_ok'], r['cond'], r['bau'], r['legal_status'], r['income'],
                        ';'.join(r['sources']), r['n_merged'], r['source_doc'], int(r['scoreable']), r['reason'], int(r['scoreable_relaxed']),
                        r['reason_relaxed'], r['series'], ';'.join(r['missing_all'])])
    # ---- json
    out = dict(
        generated_by='scripts/revival/r75_targets_ledger_gate.py', note='counts only; no target scored; outcome series used through coverage sets only',
        coverage_tables=dict(ember_years=COV['ember_years'], ember_renewables_share_country_years=len(COV['ember_ren_share']),
                             primap_years=COV['primap_years'], primap_ghg_country_years=len(COV['primap_ghg']),
                             primap_noextrap_years=COV['primap_noextrap_years'], primap_noextrap_ghg_country_years=len(COV['primap_noextrap_ghg']),
                             eurostat_ren_years=COV['eurostat_years'], eurostat_ren_country_years=len(COV['eurostat_ren'])),
        sources=srcinfo, bonn_unmatched_entities=bonn_unmatched, raw_target_records_by_source=dict(raw), excluded_before_counting=dict(excl),
        passages=passage_summary,
        duplicates=dict(matching_rule='(country, metric class, target year, value rounded to 2 dp); records without value or year are never merged',
                        records_after_national_and_country_filter=len(kept), distinct=len(rows), removed_as_duplicates=len(kept) - len(rows),
                        removed_within_same_source=dup_within, removed_across_sources=dup_cross,
                        cross_source_matches={'|'.join(k): v for k, v in pair.items()}),
        distinct_by_type=dict(Counter(TYPE_NAME[r['type']] for r in rows)),
        distinct_by_band=dict(Counter(r['band'] for r in rows)), distinct_le2025=len(le25),
        distinct_le2025_by_type=dict(Counter(TYPE_NAME[r['type']] for r in le25)),
        scoreable_primary_strict=A, scoreable_sensitivity_relaxed_scope=AX,
        not_scoreable_deadline_le2025_by_first_failing_reason=dict(reason_c.most_common()),
        not_scoreable_missing_field_breakdown=dict(reason_missing_field.most_common()),
        not_scoreable_nonexclusive_counts_le2025=nonex,
        decision_primary=A['decision_row'], decision_relaxed=AX['decision_row'],
        decision_four_numbers=dict(scoreable=A['n'], outside_renewables=A['n_outside_renewables'], types_with_50_or_more=A['n_types_ge50'],
                                   countries_with_nonrenewable_target=A['countries_outside_renewables']),
    )
    json.dump(out, open(OUT_JSON, 'w'), indent=1, default=str)
    print(json.dumps({k: out[k] for k in ('duplicates', 'distinct_le2025', 'decision_primary', 'decision_four_numbers', 'decision_relaxed')}, indent=1, default=str))


if __name__ == '__main__':
    main()
