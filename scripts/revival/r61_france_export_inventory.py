#!/usr/bin/env python3
"""R61: outcome-blind inventory of the nine French sanitation-portal yearly exports (2016-2024).

Counts and field descriptions only. No river water-quality file is opened. The exports are untrusted data:
read with the csv module only, run as `python3 -I`, nothing in them is executed.

Inputs : /home/user/zdata/wastewater/fr_portal_exports/raw/export-as-telechargement*.csv (nine files)
         /home/user/zdata/wastewater/fr_sandre_bulk/portal/dico.txt (portal data dictionary, 169 columns)
Outputs: results/revival/r61_france_export_inventory.json
         research_notes/France export inventory/notes.md
"""
import csv, json, os, re, sys, statistics, collections
from collections import Counter, defaultdict

ROOT = '/home/user/Public-Procurement-Control-Surface'
RAW = '/home/user/zdata/wastewater/fr_portal_exports/raw/'
DICO = '/home/user/zdata/wastewater/fr_sandre_bulk/portal/dico.txt'
OUT_JSON = ROOT + '/results/revival/r61_france_export_inventory.json'
OUT_NOTES = ROOT + '/research_notes/France export inventory/notes.md'
YEARS = list(range(2016, 2025))
FILES = {2016: 'export-as-telechargement.csv'}
for i in range(1, 9):
    FILES[2016 + i] = 'export-as-telechargement (%d).csv' % i
csv.field_size_limit(10**7)

# ----------------------------------------------------------------------------------------------- load
HEAD, DATA = {}, {}
for y in YEARS:
    with open(RAW + FILES[y], encoding='utf-8', newline='') as fh:
        rd = csv.reader(fh, delimiter='|', quotechar='"')
        HEAD[y] = next(rd)
        DATA[y] = [r for r in rd]
    # header year check: the year inside "Etat de agglomération en YYYY"
    assert str(y) in HEAD[y][10] and str(y) in HEAD[y][32], (y, HEAD[y][10])

C_CODE, C_BASIN, C_DEPT, C_REGION = 28, 0, 3, 2
C_BAND, C_AGSIZE, C_CAP = 16, 15, 45
C_COMM, C_CLOSE = 33, 34
C_BIO, C_N, C_P, C_DIS, C_LINE = 64, 65, 66, 67, 50
C_REQ_BIO, C_REQ_N, C_REQ_P = 54, 57, 60
C_SENS_N, C_SENS_P = 102, 104
def v(row, i): return row[i].strip()

PLANTS = {}      # year -> code -> row
DUPS = {}
for y in YEARS:
    d, dup = {}, 0
    for r in DATA[y]:
        c = v(r, C_CODE)
        if c in d: dup += 1; continue
        d[c] = r
    PLANTS[y], DUPS[y] = d, dup

def band(row):
    s = v(row, C_BAND)
    if s.startswith('Taille'): return '<200'
    if re.match(r'^[\[\]] ?200 ;', s): return '200-2000'
    if s.startswith('[ 2 000'): return '2000-10000'
    if s.startswith('[ 10 000'): return '10000-100000'
    if s.startswith('[ 100 000'): return '>=100000'
    return 'other:' + s
BIG_BANDS = {'2000-10000', '10000-100000', '>=100000'}
def big_band(row): return band(row) in BIG_BANDS
def big_cap(row):
    try: return int(float(v(row, C_CAP))) >= 2000
    except ValueError: return False
SIZE_FILTERS = {'all': lambda r: True, 'ge2000_band': big_band, 'ge2000_capacity': big_cap}

def basin(row):
    s = v(row, C_BASIN)
    if s in ('CORSE', 'RHONE-MEDITERRANEE', 'RHONE-MEDITERRANEE-CORSE'): return 'RHONE-MEDITERRANEE-CORSE'
    return s

PAIRS = [(y, y + 1) for y in range(2016, 2024)]
PAIRS_EXTRA = [(2018, 2020)]
def pk(p): return '%d->%d' % p
def median(xs): return statistics.median(xs) if xs else 0

# ----------------------------------------------------------------------------------------------- dictionary
def parse_dico():
    lines = [l.strip() for l in open(DICO, encoding='utf-8').read().split('\n')]
    out = {}
    for i, l in enumerate(lines):
        m = re.match(r'^(\d+) \|$', l)
        if m and i + 5 < len(lines) and lines[i + 2] == '|' and lines[i + 4] == '|':
            n = int(m.group(1))
            out[n - 1] = dict(name=lines[i + 1], type=lines[i + 3], unit=re.sub(r' \|$', '', lines[i + 5]))
    return out
DICT = parse_dico()

# ----------------------------------------------------------------------------------------------- columns (Q1)
GROUPS = {}
def setg(g, idxs):
    for i in idxs: GROUPS[i] = g
setg('identifiers/administrative', list(range(0, 10)) + [10, 11, 12, 13, 14, 28, 29, 30, 31, 32, 35, 36, 106, 107])
setg('location', [37, 38, 39, 40, 41, 42, 43, 44, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 104, 108, 109, 110])
setg('size', [15, 16, 17, 18, 45, 46, 47, 48, 49, 111, 112])
setg('treatment', [50, 51, 54, 57, 60, 64, 65, 66, 67, 68, 69])
setg('dates', [11, 23, 33, 34, 53, 91])
setg('deadlines/zone and conformity dates', [27, 55, 56, 58, 59, 61, 62, 103, 105, 149])
setg('compliance', [19, 20, 21, 22, 63, 70, 71, 72, 73, 74, 75, 147, 148, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159])
setg('measured performance / flows / volumes', [113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 160, 161, 162, 163, 164, 165, 166, 167, 168])
setg('reuse of treated water', list(range(124, 137)))
setg('collection-system actors', list(range(137, 147)))
setg('sludge and by-products', list(range(76, 91)))
setg('network (dry weather)', [24, 25, 26])
setg('administrative regime', [52])
for i in range(169): GROUPS.setdefault(i, 'other')
# the regulatory-order / sensitive-zone name fields belong to location and the dates are in deadlines
GROUPS[103] = GROUPS[105] = 'deadlines/zone and conformity dates'

EN = {
 0: 'river basin label', 1: 'basin code', 2: 'region name', 3: 'department number', 4: 'managing service directorate',
 5: 'managing service of the agglomeration', 6: 'SANDRE code of the agglomeration', 7: 'agglomeration name',
 8: 'main commune name', 9: 'INSEE code of main commune', 10: 'agglomeration status in the file year',
 11: 'year of creation of the agglomeration', 12: 'number of communes', 13: 'number of plants (STEU)',
 14: 'number of plants in service', 15: 'agglomeration size (PE/EH)',
 16: 'size band ("tranche obligation") of the agglomeration', 17: 'maximum of summed incoming pollution (PE)',
 18: 'sum of nominal capacities (PE)', 19: 'agglomeration equipment conformity (2023+: regulatory)',
 20: 'agglomeration performance conformity (2023+: regulatory)', 21: 'agglomeration collection conformity (<=2022: dry-weather collection)',
 22: 'agglomeration overall conformity', 23: 'agglomeration last update date', 24: 'majority network type',
 25: 'existence of dry-weather discharges', 26: 'percentage of direct dry-weather discharge',
 27: 'date collection brought into conformity', 28: 'plant code (STEU)', 29: 'plant name', 30: 'plant nature (urban, private, mixed...)',
 31: 'SANDRE plant-nature code', 32: 'plant status in the file year', 33: 'commissioning date of the plant',
 34: 'decommissioning (closure) date of the plant', 35: 'owner (contracting authority)', 36: 'operator',
 37: 'commune of location', 38: 'INSEE code of commune of location', 39: 'plant X coordinate (in the stated projection)',
 40: 'plant Y coordinate', 41: 'projection system of the plant X/Y', 42: 'SANDRE code of projection system',
 43: 'plant latitude (WGS84)', 44: 'plant longitude (WGS84)', 45: 'nominal capacity (PE/EH)', 46: 'nominal capacity (kg BOD5/day)',
 47: 'reference flow m3/d (2016-17) / computed 95th-percentile flow m3/d (2018+)', 48: 'maximum incoming load (PE)',
 49: 'incoming flow (m3/d)', 50: 'main water treatment line (filiere eau)', 51: 'main sludge line',
 52: 'administrative-regime order', 53: 'date of authorisation or receipt', 54: 'required UWWTD level: biological',
 55: 'deadline for required treatment: biological', 56: 'date of conformity with required treatment: biological',
 57: 'required UWWTD level: nitrogen', 58: 'deadline for required treatment: nitrogen', 59: 'date of conformity with required treatment: nitrogen',
 60: 'required UWWTD level: phosphorus', 61: 'deadline for required treatment: phosphorus', 62: 'date of conformity with required treatment: phosphorus',
 63: 'plant equipment conformity (UWWTD; 2023+: regulatory)', 64: 'existing treatment level: biological', 65: 'existing treatment level: nitrogen',
 66: 'existing treatment level: phosphorus', 67: 'existing treatment level: disinfection', 68: 'self-monitoring manual exists',
 69: 'self-monitoring manual validated', 70: 'plant performance conformity: BOD5', 71: 'plant performance conformity: COD',
 72: 'plant performance conformity: total nitrogen (NGL)', 73: 'plant performance conformity: total phosphorus (PT)',
 74: 'plant overall performance conformity', 75: 'cause of non-conformity', 76: 'sludge produced without reagent (t DM/yr)',
 77: 'sludge storage duration (months)', 78: 'reagent quantity used (t/yr)', 79: 'spreading plan exists', 80: 'agricultural spreading (t DM/yr)',
 81: 'incinerated (t DM/yr)', 82: 'composted as product (t DM/yr)', 83: 'landfilled (t DM/yr)', 84: 'industrial recovery (t DM/yr)',
 85: 'sent to another plant (t DM/yr)', 86: 'composting as waste', 87: 'transit', 88: 'by-product treatment unit',
 89: 'drying centre outside plant', 90: 'methanisation unit', 91: 'date of last plant modification (record)',
 92: 'name of receiving environment (water body receiving the discharge)', 93: 'type of receiving environment',
 94: 'name of river catchment', 95: 'discharge-point X coordinate', 96: 'discharge-point Y coordinate',
 97: 'discharge-point latitude (WGS84)', 98: 'discharge-point longitude (WGS84)', 99: 'discharge above 1500 m altitude',
 100: 'sensitive zone name', 101: 'sensitive zone code', 102: 'nitrogen sensitivity (yes/no)', 103: 'date of nitrogen sensitive-zone order',
 104: 'phosphorus sensitivity (yes/no)', 105: 'date of phosphorus sensitive-zone order', 106: 'SANDRE code of collection system',
 107: 'collection system name', 108: 'water-body code (WFD)', 109: 'water-body name', 110: 'connected commune',
 111: '95th-percentile flow m3/d (repeat of col 47)', 112: 'maximum number of years used for the percentile',
 113: 'mean annual BOD5 flux (kg BOD5)', 114: '% volume discharged over 5 years', 115: 'conformity of volume discharged over 5 years',
 116: '% BOD5 flux discharged over 5 years', 117: 'conformity of BOD5 flux discharged over 5 years',
 118: 'number of overflows with a discharge >= 20 days/yr', 119: 'conformity of overflows >= 20 days/yr', 120: 'number of years of measurement',
 121: 'volume discharged in rain, separate system (header says m3; values are Oui/Non)', 122: 'discharge time in rain, separate system (values Oui/Non)',
 123: 'mean annual volume of treated wastewater (m3)', 124: 'reuse volume at A8 (m3)', 125: 'reuse volume, agriculture (m3)',
 126: 'reuse volume, watering (m3)', 127: 'reuse volume, golf (m3)', 128: 'reuse volume, industry (m3)', 129: 'reuse volume, nature (m3)',
 130: 'reuse volume, other (m3)', 131: '% reuse, agriculture', 132: '% reuse, watering', 133: '% reuse, golf', 134: '% reuse, industry',
 135: '% reuse, nature', 136: '% reuse, other', 137: 'collection-system owner', 138: 'collection-system owner address',
 139: 'collection-system owner postcode', 140: 'collection-system owner city', 141: 'collection-system owner country',
 142: 'collection-system operator', 143: 'operator address', 144: 'operator postcode', 145: 'operator city', 146: 'operator country',
 147: 'regulatory conformity: discharge appropriate to receiving environment', 148: 'rain-time criterion retained (V volume, F flux, N days)',
 149: 'date the rain-time criterion was validated', 150: 'rain-time conformity of the collection-zone (ZGC, not SCL)',
 151: 'rain-time conformity of the collection-zone (same label, near-duplicate)', 152: 'rain-time conformity of the collection system (SCL)',
 153: 'conformity on other parameters (coded text)', 154: 'number of rain-time overflows >= 120 kg BOD5', 155: 'number of rain-time overflows < 120 kg BOD5',
 156: 'agglomeration regulatory equipment conformity (repeat)', 157: 'agglomeration regulatory performance conformity (repeat)',
 158: 'agglomeration regulatory collection conformity (repeat)', 159: 'agglomeration regulatory overall conformity (repeat)',
 160: 'repeat of col 114', 161: 'repeat of col 115', 162: 'repeat of col 116', 163: 'repeat of col 117', 164: 'repeat of col 118',
 165: 'repeat of col 119', 166: 'repeat of col 120', 167: 'rain-time volume discharged, separate system (yes/no)', 168: 'rain-time discharge time, separate system (yes/no)',
}

# ----------------------------------------------------------------------------------------------- helpers
def nonblank(x): return x.strip() != ''
def fill_counts(y):
    n = len(HEAD[y]); res = [0] * n
    for r in DATA[y]:
        for i in range(n):
            if r[i].strip() != '': res[i] += 1
    return res
FILL = {y: fill_counts(y) for y in YEARS}

def numzero(x):
    x = x.strip()
    try: return float(x) == 0.0
    except ValueError: return False

DATE_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})$')
def pdate(s):
    m = DATE_RE.match(s.strip())
    if not m: return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if y < 1 or mo < 1 or d < 1: return None
    return (y, mo, d)
SENTINELS = {'1899-12-30', '1900-01-01', '0000-00-00'}
import datetime
def ordinal(s):
    t = pdate(s)
    if not t: return None
    try: return datetime.date(*t).toordinal()
    except ValueError: return None

def pair_codes(p):
    a, b = p
    return [c for c in PLANTS[a] if c in PLANTS[b]]

def trans_series(col, p, filt):
    """Transitions of one field for plants present in both years; size filter applied on the earlier year."""
    a, b = p
    res = Counter(); combos = Counter(); n = 0
    for c in pair_codes(p):
        ra, rb = PLANTS[a][c], PLANTS[b][c]
        if not filt(ra): continue
        n += 1
        x, z = v(ra, col), v(rb, col)
        if x == z: res['unchanged_blank' if x == '' else 'unchanged_value'] += 1
        elif x == '': res['blank_to_value'] += 1; combos['(blank)->' + z] += 1
        elif z == '': res['value_to_blank'] += 1; combos[x + '->(blank)'] += 1
        else: res['value_to_other_value'] += 1; combos[x + '->' + z] += 1
    out = dict(n_plants_in_both=n, **{k: res.get(k, 0) for k in
               ['blank_to_value', 'value_to_blank', 'value_to_other_value', 'unchanged_value', 'unchanged_blank']})
    out['combos'] = dict(combos.most_common())
    return out

def flag_recoding(counts_by_pair):
    """counts_by_pair: dict pair-key -> count among the 8 consecutive pairs. flag when count >= 30 and >= 3x median of the other 7."""
    res = {}
    keys = list(counts_by_pair)
    for k in keys:
        others = [counts_by_pair[o] for o in keys if o != k]
        med = median(others)
        ratio = counts_by_pair[k] / max(med, 1)
        res[k] = dict(count=counts_by_pair[k], median_of_other_pairs=med, ratio=round(ratio, 2),
                      flagged=bool(counts_by_pair[k] >= 30 and ratio >= 3))
    return res

OUT = {'meta': dict(
    script='scripts/revival/r61_france_export_inventory.py', run_date='2026-12-05',
    rows={y: len(DATA[y]) for y in YEARS}, columns={y: len(HEAD[y]) for y in YEARS},
    duplicate_plant_code_rows={y: DUPS[y] for y in YEARS}, unique_plants={y: len(PLANTS[y]) for y in YEARS},
    plant_key='column 28 "Code du STEU" (first row kept when a code repeats)',
    size_filters={'ge2000_band': 'agglomeration size band ("Tranche obligation") is [2,000;10,000[, [10,000;100,000[ or [100,000;...[, taken in the EARLIER year of a pair',
                  'ge2000_capacity': 'plant nominal capacity (col 45) >= 2,000 PE in the EARLIER year of a pair'},
    labels='FILE = computed from the supplied exports; the English readings of column names and the code-order assumptions are the analyst\'s (NOT VERIFIED against the portal)',
    water_quality_data_opened=False)}

# ----------------------------------------------------------------------------------------------- Q1 columns
cols = []
renamed = []
for i in range(169):
    h169 = HEAD[2024][i].strip()
    h111 = HEAD[2016][i].strip() if i < 111 else None
    if i < 111:
        # compare the header in every 111-layout year to the 2016 one (ignoring the year token)
        norm = lambda s: re.sub(r'20\d\d', 'YYYY', s.strip())
        same_111 = all(norm(HEAD[y][i]) == norm(HEAD[2016][i]) for y in range(2016, 2023))
        same_169 = norm(HEAD[2023][i]) == norm(HEAD[2024][i])
        if norm(h111) != norm(h169): renamed.append(i)
    else:
        same_111 = None; same_169 = HEAD[2023][i].strip() == HEAD[2024][i].strip()
    d = DICT.get(i, {})
    cols.append(dict(idx=i, header_111_layout=h111, header_169_layout=h169, layouts='both' if i < 111 else '169 only',
                     group=GROUPS[i], english=EN[i], dict_type=d.get('type'), dict_unit=d.get('unit'),
                     dict_name=d.get('name'), same_header_across_111_layout_years=same_111,
                     same_header_2023_2024=same_169))
OUT['q1_columns'] = dict(
    columns=cols, renamed_between_layouts=renamed,
    n_dictionary_entries_parsed=len(DICT),
    dictionary_name_mismatches=[i for i in range(169) if DICT.get(i) and re.sub(r'\s+', ' ', DICT[i]['name']).strip().lower() != re.sub(r'\s+', ' ', HEAD[2024][i]).strip().lower()],
    dictionary_note='portal data dictionary (dico.txt, 169 columns, 2024 vintage) gives type, unit, definition and example only; no code list and no ordering of treatment levels',
)
# duplicate columns inside the 169 layout
dups169 = {}
for a, b in [(47, 111)] + [(114 + k, 160 + k) for k in range(0, 7)] + [(150, 151), (19, 156), (20, 157), (21, 158), (22, 159)] + [(121, 167), (122, 168)]:
    for y in (2023, 2024):
        eq = sum(1 for r in DATA[y] if r[a].strip() == r[b].strip())
        dups169['%d_vs_%d_%d' % (a, b, y)] = dict(rows_equal=eq, rows=len(DATA[y]))
OUT['q1_columns']['duplicate_looking_columns_equal_rows'] = dups169

# header keyword scan for effluent/yield style fields (Q7)
KEYS = ['rendement', 'concentration', 'mg/l', 'mg/', 'bilan', 'prélèv', 'prelev', 'échantillon', 'echantillon', 'sortie', 'abattement', 'flux', 'volume', 'débit', 'mesure']
scan = {}
for lay, y in (('111', 2016), ('169', 2024)):
    scan[lay] = {k: [HEAD[y][i].strip() for i in range(len(HEAD[y])) if k in HEAD[y][i].lower()] for k in KEYS}
OUT['q7_header_keyword_scan'] = scan

# ----------------------------------------------------------------------------------------------- Q2 transitions
SERIES = {'nitrogen_existing': C_N, 'phosphorus_existing': C_P, 'biological_existing': C_BIO,
          'disinfection_existing': C_DIS, 'main_water_line': C_LINE}
Q2 = {}
for sname, col in SERIES.items():
    Q2[sname] = {}
    for fname, filt in SIZE_FILTERS.items():
        tabs = {pk(p): trans_series(col, p, filt) for p in PAIRS + PAIRS_EXTRA}
        flags = {}
        for kind in ['blank_to_value', 'value_to_blank', 'value_to_other_value']:
            flags[kind] = flag_recoding({pk(p): tabs[pk(p)][kind] for p in PAIRS})
        tot = {pk(p): tabs[pk(p)]['blank_to_value'] + tabs[pk(p)]['value_to_blank'] + tabs[pk(p)]['value_to_other_value'] for p in PAIRS}
        flags['any_change'] = flag_recoding(tot)
        # sum of the combos over the eight consecutive pairs
        csum = Counter()
        for p in PAIRS:
            for k, n in tabs[pk(p)]['combos'].items(): csum[k] += n
        # combination-level flags: one from->to combination with >= 30 plants in a pair and >= 3x the median of its other seven pairs
        cflags = []
        for k in csum:
            series_k = {pk(p): tabs[pk(p)]['combos'].get(k, 0) for p in PAIRS}
            fl = flag_recoding(series_k)
            for pp, e in fl.items():
                if e['flagged']: cflags.append(dict(combo=k, pair=pp, count=e['count'], median_of_other_pairs=e['median_of_other_pairs']))
        Q2[sname][fname] = dict(by_pair=tabs, recoding_flags=flags, combo_flags=cflags, combos_summed_8_pairs=dict(csum.most_common()))
OUT['q2_treatment_transitions'] = dict(
    notes='plants present in both years (code match); order of levels NOT documented in the portal dictionary, so no transition is ranked up or down; value_to_other_value lists every from->to combination',
    flag_rule='flagged = count >= 30 and >= 3x the median of the other seven consecutive pairs (analyst rule, descriptive)',
    pair_2018_2020_note='2018->2020 skips the short 2019 file and is NOT one of the eight consecutive pairs; shown for reference',
    series=Q2)

# level-code vocabularies (FILE)
vocab = {}
for sname, col in [('required_bio', C_REQ_BIO), ('required_N', C_REQ_N), ('required_P', C_REQ_P), ('existing_bio', C_BIO),
                   ('existing_N', C_N), ('existing_P', C_P), ('existing_disinfection', C_DIS)]:
    vocab[sname] = {y: dict(Counter(v(r, col) for r in DATA[y]).most_common()) for y in YEARS}
OUT['q2_level_vocabulary_by_year'] = vocab

# ----------------------------------------------------------------------------------------------- Q3 required vs existing
RANK_N = {'': 0, 'Nitrification': 1, 'Dénitrification': 2, 'Dénitrification plus poussée': 3}
RANK_N_REQ = {'': 0, 'Dénitrification': 2, 'Dénitrification plus poussée': 3}
RANK_P = {'': 0, 'Déphosphatation': 1, 'Déphosphatation plus poussée': 2}
Q3 = {}
def cross(y, creq, cex, filt):
    c = Counter()
    for r in DATA[y]:
        if filt(r): c[(v(r, creq) or '(blank)') + ' | existing: ' + (v(r, cex) or '(blank)')] += 1
    return dict(sorted(c.items()))
for nut, creq, cex, rank, rankreq, csens in (('nitrogen', C_REQ_N, C_N, RANK_N, RANK_N_REQ, C_SENS_N),
                                              ('phosphorus', C_REQ_P, C_P, RANK_P, RANK_P, C_SENS_P),
                                              ('biological', C_REQ_BIO, C_BIO, None, None, None)):
    Q3[nut] = {}
    for fname in ('all', 'ge2000_band'):
        filt = SIZE_FILTERS[fname]
        sec = dict(crosstab_required_by_existing={str(y): cross(y, creq, cex, filt) for y in YEARS})
        # shortfall: strict = required non-blank & existing blank; named = rank(existing) < rank(required) (assumed order)
        sec['shortfall_by_year'] = {}
        for t in YEARS:
            cohort_strict = [c for c, r in PLANTS[t].items() if filt(r) and v(r, creq) != '' and v(r, cex) == '']
            entry = dict(n_required_nonblank=sum(1 for r in PLANTS[t].values() if filt(r) and v(r, creq) != ''),
                         n_strict_existing_blank=len(cohort_strict))
            def reach(cohort, test):
                by = Counter(); absent24 = 0; never = 0
                for c in cohort:
                    got = None
                    for s in range(t + 1, 2025):
                        rs = PLANTS[s].get(c)
                        if rs is not None and test(c, rs):
                            got = s; break
                    if got: by[got] += 1
                    elif c not in PLANTS[2024]: absent24 += 1
                    else: never += 1
                return dict(reached_first_observed_in={str(k): by[k] for k in sorted(by)}, n_reached=sum(by.values()),
                            not_reached_still_in_2024_file=never, absent_from_2024_file=absent24)
            if t < 2024:
                entry['strict_reach_existing_nonblank'] = reach(cohort_strict, lambda c, rs: v(rs, cex) != '')
            if rank:
                coh = [c for c, r in PLANTS[t].items() if filt(r) and rankreq.get(v(r, creq), 0) > rank.get(v(r, cex), 0) and v(r, creq) != '']
                entry['n_named_order_existing_below_required'] = len(coh)
                if t < 2024:
                    req_at_t = {c: rankreq.get(v(PLANTS[t][c], creq), 0) for c in coh}
                    entry['named_order_reach_existing_rank_ge_required_at_t'] = reach(coh, lambda c, rs: rank.get(v(rs, cex), 0) >= req_at_t[c])
            sec['shortfall_by_year'][str(t)] = entry
        Q3[nut][fname] = sec
    if csens:
        Q3[nut]['sensitivity_by_year'] = {}
        for y in YEARS:
            for fname in ('all', 'ge2000_band'):
                c = Counter()
                for r in DATA[y]:
                    if SIZE_FILTERS[fname](r):
                        c['sensitive=%s | required=%s' % (v(r, csens) or '(blank)', 'yes' if v(r, creq) else 'no')] += 1
                Q3[nut]['sensitivity_by_year'].setdefault(fname, {})[str(y)] = dict(sorted(c.items()))
OUT['q3_required_vs_existing'] = dict(
    notes=['required levels exist (cols 54, 57, 60); existing levels (64, 65, 66); the portal gives no ordering of codes',
           'strict shortfall: required level present and existing level blank (order-free; blank is read as no level recorded, NOT VERIFIED)',
           'named-order shortfall (N and P only): assumed order from the code names Nitrification < Denitrification < Denitrification plus poussee; Dephosphatation < Dephosphatation plus poussee; blank lowest (ASSUMPTION, not in the dictionary)',
           'biological: "Traitement approprie" versus "Traitement secondaire" has no assumed order here; only the cross-tabulation is given',
           'reach = first later export in which the condition holds; 2019 is a short file, so a plant absent in 2019 can only be seen reaching in 2020 or later'],
    series=Q3)

# ----------------------------------------------------------------------------------------------- Q4 compliance
COMP = {'plant_performance_overall_col74': 74, 'plant_equipment_col63': 63, 'agglo_performance_col20': 20,
        'agglo_equipment_col19': 19, 'agglo_global_col22': 22}
LEVEL_COLS = (C_BIO, C_N, C_P)
def ev(c, ya, yb):
    ra, rb = PLANTS[ya].get(c), PLANTS[yb].get(c)
    if ra is None or rb is None: return None
    lvl_any = any(v(ra, k) != v(rb, k) and v(rb, k) != '' for k in LEVEL_COLS)
    lvl_b2v = any(v(ra, k) == '' and v(rb, k) != '' for k in LEVEL_COLS)
    comm = v(ra, C_COMM) != v(rb, C_COMM) and v(rb, C_COMM) != ''
    return dict(lvl_any=lvl_any, lvl_b2v=lvl_b2v, comm=comm)
def dateyear(c, y):
    r = PLANTS[y].get(c)
    t = pdate(v(r, C_COMM)) if r is not None else None
    return t[0] if t else None
Q4 = {}
for cname, col in COMP.items():
    Q4[cname] = {}
    for fname in ('all', 'ge2000_band', 'ge2000_capacity'):
        filt = SIZE_FILTERS[fname]
        sec = {}
        for p in PAIRS + PAIRS_EXTRA:
            a, b = p
            full = Counter(); nc2c = []; c2nc = []
            nboth = 0
            for c in pair_codes(p):
                ra, rb = PLANTS[a][c], PLANTS[b][c]
                if not filt(ra): continue
                nboth += 1
                x, z = v(ra, col) or '(blank)', v(rb, col) or '(blank)'
                full[x + '->' + z] += 1
                if x == 'Non' and z == 'Oui': nc2c.append(c)
                if x == 'Oui' and z == 'Non': c2nc.append(c)
            ent = dict(n_plants_in_both=nboth, noncompliant_to_compliant=len(nc2c), compliant_to_noncompliant=len(c2nc),
                       non_to_other_code=sum(n for k, n in full.items() if k.startswith('Non->') and k != 'Non->Non' and k != 'Non->Oui'),
                       other_code_to_oui=sum(n for k, n in full.items() if k.endswith('->Oui') and not k.startswith(('Non->', 'Oui->'))),
                       oui_to_other_code=sum(n for k, n in full.items() if k.startswith('Oui->') and k not in ('Oui->Oui', 'Oui->Non')),
                       full_matrix=dict(sorted(full.items())))
            if p in PAIRS:
                cat = {k: Counter() for k in ('level_any|comm_export_change', 'level_blank_to_value|comm_export_change',
                                              'level_any|comm_date_year', 'level_blank_to_value|comm_date_year')}
                prev_unobs = 0
                for c in nc2c:
                    e0 = ev(c, a, b)
                    e1 = ev(c, a - 1, a) if a - 1 >= 2016 else None
                    if e1 is None: prev_unobs += 1
                    L = (e0['lvl_any'] or (e1 and e1['lvl_any']))
                    L2 = (e0['lvl_b2v'] or (e1 and e1['lvl_b2v']))
                    M = (e0['comm'] or (e1 and e1['comm']))
                    dy = dateyear(c, b)
                    M2 = dy in (a, b) if dy else False
                    for key, Lx, Mx in (('level_any|comm_export_change', L, M), ('level_blank_to_value|comm_export_change', L2, M),
                                        ('level_any|comm_date_year', L, M2), ('level_blank_to_value|comm_date_year', L2, M2)):
                        cat[key]['both' if (Lx and Mx) else 'level_only' if Lx else 'commissioning_only' if Mx else 'neither'] += 1
                ent['coincidence_of_noncompliant_to_compliant'] = {k: {kk: cat[k].get(kk, 0) for kk in ('level_only', 'commissioning_only', 'both', 'neither')} for k in cat}
                ent['coincidence_previous_pair_not_observable'] = prev_unobs
            sec[pk(p)] = ent
        Q4[cname][fname] = sec
OUT['q4_compliance_transitions'] = dict(
    notes=['compliant = "Oui", non-compliant = "Non"; other codes (Inc, N/A, Enc, blank, space) are neither and are counted under other_code',
           'level event (order-free) in a window = any of existing biological/N/P level changed between two exports with the later value non-blank (level_any) or changed from blank to a value (level_blank_to_value)',
           'commissioning event = column 33 differs between two exports with the later value non-blank (comm_export_change), or the commissioning date year in the later export is the pair year or the year before (comm_date_year)',
           'window = the pair itself (same year) or the pair before it (previous year); if the plant is missing from the previous pair it counts as no event and is tallied in coincidence_previous_pair_not_observable',
           'conformity columns changed definition: <=2022 "national" conformity, 2023+ "regulatory" conformity (portal dictionary text)'],
    series=Q4)
# vocabulary of compliance codes by year
OUT['q4_compliance_vocabulary_by_year'] = {cn: {y: dict(Counter(v(r, col) or '(blank)' for r in DATA[y]).most_common()) for y in YEARS} for cn, col in COMP.items()}

# ----------------------------------------------------------------------------------------------- Q5 dates
first_year = {}
for y in YEARS:
    for c in PLANTS[y]:
        first_year.setdefault(c, y)
Q5 = {}
def date_profile(rows, y_file):
    prof = dict(n=len(rows))
    yrs = Counter(); moy = Counter(); doy = Counter(); sent = Counter(); blank = 0; future = 0; jan1 = 0; dec31 = 0; jan1or_sent = 0
    lag = Counter()
    for r in rows:
        s = v(r, C_COMM)
        if s == '': blank += 1; continue
        if s in SENTINELS: sent[s] += 1; continue
        t = pdate(s)
        if not t: sent['unparsable:' + s] += 1; continue
        yrs[t[0]] += 1; moy[t[1]] += 1
        o = ordinal(s)
        if o: doy[datetime.date.fromordinal(o).timetuple().tm_yday] += 1
        if (t[1], t[2]) == (1, 1): jan1 += 1
        if (t[1], t[2]) == (12, 31): dec31 += 1
        if t[0] > y_file: future += 1
        lag[min(max(y_file - t[0], -1), 10) if y_file else 0] += 1
    prof.update(blank=blank, sentinel_or_unparsable=dict(sent), commissioning_year_counts={str(k): yrs[k] for k in sorted(yrs)},
                month_counts={str(k): moy[k] for k in sorted(moy)}, on_1_january=jan1, on_31_december=dec31,
                dayofyear_top10=[[k, n] for k, n in doy.most_common(10)],
                dayofyear_excluding_jan1_and_dec31_by_month={}, later_than_file_year=future,
                years_between_commissioning_year_and_file_year_capped=dict(sorted({str(k): n for k, n in lag.items()}.items(), key=lambda kv: int(kv[0]))))
    # day-of-year histogram in 12 months excluding Jan 1 and Dec 31 (placeholder-looking)
    m2 = Counter()
    for r in rows:
        t = pdate(v(r, C_COMM))
        if t and t[0] > 1950 and (t[1], t[2]) not in ((1, 1), (12, 31)): m2[t[1]] += 1
    prof['dayofyear_excluding_jan1_and_dec31_by_month'] = {str(k): m2[k] for k in sorted(m2)}
    prof['on_the_most_common_day_of_year_share'] = round(doy.most_common(1)[0][1] / max(1, sum(doy.values())), 4) if doy else None
    return prof
Q5['commissioning_all_plants_by_export'] = {str(y): date_profile(list(PLANTS[y].values()), y) for y in YEARS}
Q5['commissioning_first_appearing_in_export'] = {}
for y in YEARS:
    rows = [PLANTS[y][c] for c in PLANTS[y] if first_year[c] == y]
    Q5['commissioning_first_appearing_in_export'][str(y)] = date_profile(rows, y)
Q5['commissioning_first_appearing_note'] = '2016 = whole initial stock; 2019 includes codes first seen in 2019; codes absent from the short 2019 file but seen in 2016-18 are NOT first-appearing in 2020'
# closure
cl = {}
for y in YEARS:
    c = Counter(); yrs = Counter()
    for r in PLANTS[y].values():
        s = v(r, C_CLOSE)
        if s == '': c['blank'] += 1
        elif s in SENTINELS: c['sentinel ' + s] += 1
        else:
            c['real_date'] += 1; t = pdate(s); yrs[t[0] if t else -1] += 1
    cl[str(y)] = dict(counts=dict(c), real_closure_date_year_counts={str(k): yrs[k] for k in sorted(yrs)},
                      plant_status_values=dict(Counter(v(r, 32) for r in PLANTS[y].values())),
                      agglomeration_status_values=dict(Counter(v(r, 10) for r in PLANTS[y].values())))
Q5['closure'] = cl
# exits/entries per pair
ee = {}
for p in PAIRS:
    a, b = p
    exits = [c for c in PLANTS[a] if c not in PLANTS[b]]
    entries = [c for c in PLANTS[b] if c not in PLANTS[a]]
    key = lambda r: (v(r, 29).lower(), v(r, 38))
    ent_keys = Counter(key(PLANTS[b][c]) for c in entries)
    matched = sum(1 for c in exits if ent_keys.get(key(PLANTS[a][c]), 0) == 1)
    ee[pk(p)] = dict(in_a_not_b=len(exits), in_b_not_a=len(entries), exits_whose_name_and_INSEE_match_exactly_one_entrant=matched,
                     exits_with_closure_date_real_in_a=sum(1 for c in exits if v(PLANTS[a][c], C_CLOSE) not in ('',) and v(PLANTS[a][c], C_CLOSE) not in SENTINELS))
Q5['exits_and_entries_by_pair'] = ee
# commissioning date changes between exports
chg = {}
for p in PAIRS + PAIRS_EXTRA:
    a, b = p
    c1 = Counter(); mag = Counter(); dirn = Counter(); n = 0
    for c in pair_codes(p):
        x, z = v(PLANTS[a][c], C_COMM), v(PLANTS[b][c], C_COMM)
        n += 1
        if x == z: c1['same'] += 1; continue
        if x == '': c1['blank_to_value'] += 1; continue
        if z == '': c1['value_to_blank'] += 1; continue
        c1['value_to_other_value'] += 1
        oa, ob = ordinal(x), ordinal(z)
        if oa and ob:
            dd = ob - oa; dirn['later' if dd > 0 else 'earlier'] += 1
            ad = abs(dd); mag['<=31d' if ad <= 31 else '<=365d' if ad <= 365 else '>365d'] += 1
        if x == '2006-01-01' or z == '2006-01-01': c1['involving_2006-01-01'] += 1
        if (pdate(x) or (0, 0, 0))[1:] == (1, 1): c1['from_a_1_january'] += 1
        if (pdate(z) or (0, 0, 0))[1:] == (1, 1): c1['to_a_1_january'] += 1
    chg[pk(p)] = dict(n_plants_in_both=n, **dict(c1), magnitude=dict(mag), direction=dict(dirn))
Q5['commissioning_date_changes_between_exports'] = chg
# across the whole period
vals = defaultdict(list)
for y in YEARS:
    for c, r in PLANTS[y].items(): vals[c].append(v(r, C_COMM))
n_multi = sum(1 for c, l in vals.items() if len(l) >= 2)
n_changed = sum(1 for c, l in vals.items() if len(l) >= 2 and len(set(x for x in l if x != '')) >= 2)
Q5['commissioning_date_changes_whole_period'] = dict(plants_in_at_least_two_exports=n_multi, plants_with_two_or_more_distinct_nonblank_dates=n_changed,
                                                     plants_total_distinct_codes=len(vals))
# 2006-01-01 placeholder and Jan-1 share by export
Q5['placeholder_counts_by_export'] = {str(y): dict(c_2006_01_01=sum(1 for r in PLANTS[y].values() if v(r, C_COMM) == '2006-01-01'),
                                                    on_1_january=sum(1 for r in PLANTS[y].values() if (pdate(v(r, C_COMM)) or (0, 0, 0))[1:] == (1, 1)),
                                                    sentinels=sum(1 for r in PLANTS[y].values() if v(r, C_COMM) in SENTINELS)) for y in YEARS}
# record-update dates (vintage of the export)
Q5['record_update_date_by_export'] = {str(y): dict(Counter((pdate(v(r, 23)) or (0,))[0] for r in PLANTS[y].values()).most_common()) for y in YEARS}
Q5['plant_last_modification_date_year_by_export'] = {str(y): dict(sorted(Counter((pdate(v(r, 91)) or (0,))[0] for r in PLANTS[y].values()).items())) for y in YEARS}
# conformity-with-required-treatment dates equal to the commissioning date?
Q5['conformity_date_equals_commissioning_date_by_export'] = {str(y): {nm: sum(1 for r in PLANTS[y].values() if v(r, k) != '' and v(r, k) == v(r, C_COMM))
                                                                      for nm, k in (('bio_col56', 56), ('N_col59', 59), ('P_col62', 62))} for y in YEARS}
OUT['q5_dates'] = Q5

# ----------------------------------------------------------------------------------------------- Q6 deadlines
DL = {'deadline_required_bio_col55': 55, 'deadline_required_N_col58': 58, 'deadline_required_P_col61': 61,
      'conformity_date_bio_col56': 56, 'conformity_date_N_col59': 59, 'conformity_date_P_col62': 62,
      'sensitive_zone_order_N_col103': 103, 'sensitive_zone_order_P_col105': 105, 'collection_conformity_date_col27': 27,
      'rain_time_criterion_validation_date_col149_169layout': 149, 'authorisation_date_col53': 53}
Q6 = {}
for nm, col in DL.items():
    ent = {}
    for y in YEARS:
        if col >= len(HEAD[y]): continue
        rows = list(PLANTS[y].values())
        yrs = Counter(); sent = Counter(); nb = 0; future = 0
        for r in rows:
            s = v(r, col)
            if s == '': continue
            nb += 1
            if s in SENTINELS or (pdate(s) is None): sent[s] += 1; continue
            t = pdate(s); yrs[t[0]] += 1
            if t[0] > y: future += 1
        big = [r for r in rows if big_band(r)]
        ent[str(y)] = dict(nonblank=nb, nonblank_ge2000_band=sum(1 for r in big if v(r, col) != ''), n_plants=len(rows), n_plants_ge2000_band=len(big),
                           sentinel_or_unparsable=dict(sent), later_than_export_year=future,
                           year_counts={str(k): yrs[k] for k in sorted(yrs)})
    Q6[nm] = ent
OUT['q6_deadlines'] = dict(
    fields=Q6,
    notes='no field for a formal notice (mise en demeure) or for a size-class deadline exists in either layout (header scan); "Tranche obligation" is a size band only; deadlines exist per treatment type (bio, N, P); zone-order dates exist for N and P',
    header_scan_for_notice_or_deadline={'111': [HEAD[2016][i].strip() for i in range(111) if re.search(r'échéance|demeure|date|délai', HEAD[2016][i], re.I)],
                                        '169': [HEAD[2024][i].strip() for i in range(169) if re.search(r'échéance|demeure|date|délai', HEAD[2024][i], re.I)]})
# lag between zone order date and deadline, and deadline changes between exports
lag6 = {}
for nm, dcol, zcol in (('N', 58, 103), ('P', 61, 105)):
    for y in (2016, 2020, 2024):
        c = Counter(); n = 0
        for r in PLANTS[y].values():
            d, z = pdate(v(r, dcol)), pdate(v(r, zcol))
            if d and z and d[0] > 1950 and z[0] > 1950:
                n += 1
                k = d[0] - z[0]
                c[min(max(k, -5), 15)] += 1
        lag6['%s_%d' % (nm, y)] = dict(n_with_both=n, deadline_year_minus_zone_order_year_capped_m5_to_15=dict(sorted(c.items())))
OUT['q6_deadlines']['deadline_year_minus_zone_order_year'] = lag6
dchg = {}
for nm, col in (('bio_55', 55), ('N_58', 58), ('P_61', 61), ('zone_N_103', 103), ('zone_P_105', 105)):
    dchg[nm] = {}
    for p in PAIRS:
        a, b = p
        c = Counter()
        for cd in pair_codes(p):
            x, z = v(PLANTS[a][cd], col), v(PLANTS[b][cd], col)
            c['same' if x == z else 'blank_to_value' if x == '' else 'value_to_blank' if z == '' else 'value_to_other_value'] += 1
        dchg[nm][pk(p)] = dict(c)
OUT['q6_deadlines']['changes_between_consecutive_exports'] = dchg

# ----------------------------------------------------------------------------------------------- Q7 measured performance
MEAS = {46: 'nominal capacity kg BOD5/d', 47: 'flow m3/d (2016-17 reference flow; 2018+ 95th percentile)', 48: 'maximum incoming load (PE)', 49: 'incoming flow m3/d',
        111: '95th percentile flow m3/d (169 layout)', 112: 'years used for percentile', 113: 'mean annual BOD5 flux (kg)', 114: '% volume discharged over 5 yr',
        116: '% BOD5 flux discharged over 5 yr', 118: 'number of overflows >=20 d/yr', 120: 'number of years of measurement', 123: 'mean annual treated volume m3',
        124: 'reuse volume A8 m3', 125: 'reuse agri m3', 126: 'reuse watering m3', 127: 'reuse golf m3', 128: 'reuse industry m3', 129: 'reuse nature m3', 130: 'reuse other m3',
        154: 'number of rain-time overflows >=120 kg BOD5', 155: 'number of rain-time overflows <120 kg BOD5'}
Q7 = {}
for i, nm in MEAS.items():
    ent = {}
    for y in YEARS:
        if i >= len(HEAD[y]): continue
        rows = DATA[y]
        nb = sum(1 for r in rows if r[i].strip() != '')
        nz = sum(1 for r in rows if r[i].strip() != '' and not numzero(r[i]))
        big = [r for r in rows if big_band(r)]
        ent[str(y)] = dict(nonblank=nb, nonblank_and_nonzero=nz, nonblank_ge2000_band=sum(1 for r in big if r[i].strip() != ''),
                           nonblank_nonzero_ge2000_band=sum(1 for r in big if r[i].strip() != '' and not numzero(r[i])), n_rows=len(rows))
    Q7[str(i)] = dict(label=nm, header=HEAD[2024][i].strip(), dictionary_unit=DICT.get(i, {}).get('unit'), dictionary_type=DICT.get(i, {}).get('type'), by_year=ent)
OUT['q7_measured_performance'] = dict(
    fields=Q7,
    notes='no yearly effluent concentration, no removal yield, no number of self-monitoring samples/bilans field exists in either layout (header scan in q7_header_keyword_scan); performance appears only as Oui/Non conformity codes (cols 70-74, 115-119, 157, 161-165) and as mean annual BOD5 flux / treated volume / incoming load and flow',
    plant_performance_conformity_fill={str(y): {str(k): sum(1 for r in DATA[y] if r[k].strip() not in ('', 'N/A', 'Inc')) for k in (70, 71, 72, 73, 74)} for y in YEARS})

# ----------------------------------------------------------------------------------------------- Q8 2019 gap
ref_codes = {}
for c in PLANTS[2018]: ref_codes[c] = ('2018', PLANTS[2018][c])
for c in PLANTS[2020]: ref_codes[c] = ('2020', PLANTS[2020][c])   # prefer the 2020 row (basin split label, band)
univ = set(PLANTS[2018]) | set(PLANTS[2020])
present = set(PLANTS[2019])
missing = univ - present
both = set(PLANTS[2018]) & set(PLANTS[2020])
Q8 = dict(
    rows_2019=len(DATA[2019]), unique_codes_2019=len(PLANTS[2019]), rows_2018=len(DATA[2018]), rows_2020=len(DATA[2020]), rows_2017=len(DATA[2017]),
    shortfall_vs_2018=len(DATA[2018]) - len(DATA[2019]), shortfall_vs_2020=len(DATA[2020]) - len(DATA[2019]),
    shortfall_vs_mean_2018_2020=round((len(DATA[2018]) + len(DATA[2020])) / 2 - len(DATA[2019]), 1),
    union_2018_2020=len(univ), in_both_2018_2020=len(both), missing_from_2019_of_union=len(missing),
    missing_from_2019_of_both=len(both - present), in_2018_only_missing_2019=len((set(PLANTS[2018]) - set(PLANTS[2020])) - present),
    in_2020_only_missing_2019=len((set(PLANTS[2020]) - set(PLANTS[2018])) - present),
    in_2019_not_in_2018_or_2020=len(present - univ), in_2019_and_2018_and_2020=len(present & both))
def tab_by(keyf, universe):
    t = defaultdict(lambda: [0, 0])
    for c in universe:
        k = keyf(ref_codes[c][1])
        t[k][0] += 1
        if c in present: t[k][1] += 1
    return {k: dict(universe=n, present_2019=pr, missing=n - pr, coverage=round(pr / n, 4)) for k, (n, pr) in sorted(t.items())}
Q8['by_size_band'] = tab_by(band, univ)
Q8['by_basin_harmonised'] = tab_by(basin, univ)
Q8['by_basin_label_as_in_reference_file'] = tab_by(lambda r: v(r, C_BASIN), univ)
Q8['by_basin_and_band_ge2000'] = tab_by(lambda r: basin(r) + ' | ' + ('>=2000' if big_band(r) else '<2000'), univ)
Q8['by_region'] = tab_by(lambda r: v(r, C_REGION), univ)
dept = tab_by(lambda r: v(r, C_DEPT), univ)
Q8['departments_with_coverage_below_50pct'] = {k: x for k, x in dept.items() if x['coverage'] < 0.5}
Q8['n_departments'] = len(dept)
Q8['n_departments_zero_coverage'] = sum(1 for x in dept.values() if x['present_2019'] == 0)
Q8['n_departments_full_coverage'] = sum(1 for x in dept.values() if x['missing'] == 0)
Q8['2019_basin_labels'] = dict(Counter(v(r, C_BASIN) for r in PLANTS[2019].values()))
Q8['2019_size_band_labels_raw'] = dict(Counter(v(r, C_BAND) for r in PLANTS[2019].values()))
OUT['q8_2019_gap'] = Q8

# ----------------------------------------------------------------------------------------------- other: fill counts, size band consistency
OUT['fill_counts_nonblank_by_year'] = {str(y): {str(i): FILL[y][i] for i in range(len(HEAD[y]))} for y in YEARS}
OUT['band_by_year'] = {str(y): dict(Counter(band(r) for r in PLANTS[y].values())) for y in YEARS}
OUT['band_labels_raw_by_year'] = {str(y): dict(Counter(v(r, C_BAND) for r in PLANTS[y].values())) for y in YEARS}
OUT['plants_in_both_consecutive_years'] = {pk(p): len(pair_codes(p)) for p in PAIRS + PAIRS_EXTRA}
OUT['coordinate_fields'] = dict(
    projection_values_2024=dict(Counter(v(r, 41) for r in PLANTS[2024].values()).most_common()),
    plant_xy_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 39) != '' and v(r, 40) != '') for y in YEARS},
    plant_latlon_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 43) != '' and v(r, 44) != '') for y in YEARS},
    discharge_xy_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 95) != '' and v(r, 96) != '') for y in YEARS},
    discharge_latlon_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 97) != '' and v(r, 98) != '') for y in YEARS},
    receiving_name_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 92) != '') for y in YEARS},
    water_body_code_nonblank={str(y): sum(1 for r in PLANTS[y].values() if v(r, 108) != '') for y in YEARS},
    receiving_type_values_2024=dict(Counter(v(r, 93) for r in PLANTS[2024].values()).most_common()))

os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
with open(OUT_JSON, 'w', encoding='utf-8') as fh:
    json.dump(OUT, fh, ensure_ascii=False, indent=1)

# ======================================================================================================= notes
def ybucket(k):
    k = int(k)
    if k < 1950: return 'pre-1950'
    if k < 2000: return '%ds' % (k // 10 * 10)
    return str(k)
def ykey(b): return -1 if b == 'pre-1950' else int(b.rstrip('s'))
def md_table(headers, rows):
    s = '| ' + ' | '.join(headers) + ' |\n|' + '|'.join(['---'] * len(headers)) + '|\n'
    for r in rows: s += '| ' + ' | '.join(str(x) for x in r) + ' |\n'
    return s
def fmt(n): return '{:,}'.format(n)
L = []
W = L.append
W('# France sanitation-portal yearly exports 2016-2024: outcome-blind inventory (R61)\n')
W('Written 2026-12-05 by `scripts/revival/r61_france_export_inventory.py` (full numbers in `results/revival/r61_france_export_inventory.json`). '
  'Counts and field descriptions only. No river water-quality file was opened. Labels: FILE = computed from the nine supplied exports; '
  'NOT VERIFIED = not checked against the portal; "assumption" = analyst reading. No recommendation is made.\n')
W('Files: `/home/user/zdata/wastewater/fr_portal_exports/raw/` (nine pipe-delimited, quoted, UTF-8 files; read with the csv module under `python3 -I`; nothing executed). '
  'One row = one plant (STEU); plant key = column 28 "Code du STEU" (first row kept when a code repeats). Size filter "2,000 PE and more" = the agglomeration size band ("Tranche obligation") is 2,000-10,000, 10,000-100,000 or 100,000+ in the EARLIER year of a pair; the same tables using plant nominal capacity (col 45) >= 2,000 are in the JSON (`ge2000_capacity`).\n')
W(md_table(['year', 'rows', 'columns', 'unique plant codes', 'repeated-code rows', 'in both this and the next year'],
           [[y, fmt(len(DATA[y])), len(HEAD[y]), fmt(len(PLANTS[y])), DUPS[y], fmt(len(pair_codes((y, y + 1)))) if y < 2024 else ''] for y in YEARS]))
W('2018->2020 (skipping 2019): %s plants in both.\n' % fmt(len(pair_codes((2018, 2020)))))

# ---- Q1
W('\n## 1. Columns\n')
W('Layouts: 111 columns (2016-2022) and 169 columns (2023-2024). Positions 0-110 are the same fields in all nine files; 2023-24 rename some of them (listed below) and add positions 111-168. '
  'English readings are the analyst\'s translation of the French header (NOT VERIFIED against the portal). `type`/`unit` come from the portal data dictionary (`fr_sandre_bulk/portal/dico.txt`, 2024 vintage, FILE). '
  'The dictionary gives no code list and no ordering of the treatment-level values.\n')
W('Headers differing between the layouts at the same position (%d): %s.\n' % (len(renamed), ', '.join(str(i) for i in renamed)))
byg = defaultdict(list)
for c in cols: byg[c['group']].append(c)
for g in ['identifiers/administrative', 'location', 'size', 'treatment', 'dates', 'deadlines/zone and conformity dates', 'compliance',
          'measured performance / flows / volumes', 'reuse of treated water', 'collection-system actors', 'sludge and by-products', 'network (dry weather)', 'administrative regime']:
    rows = []
    for c in byg[g]:
        h = c['header_111_layout'] if c['idx'] < 111 else None
        hh = c['header_169_layout']
        hdr = ('%s' % hh) if (h is None or h == hh) else '%s  [169: %s]' % (h, hh)
        rows.append([c['idx'], hdr.replace('|', '/'), c['english'], '%s / %s' % (c['dict_type'], c['dict_unit']), 'both' if c['idx'] < 111 else '169 only'])
    W('\n### %s\n' % g)
    W(md_table(['idx', 'header (111-layout, 2016 file; 169-layout header in brackets if different)', 'English reading', 'dictionary type / unit', 'layouts'], rows))
W('\nPlace of the requested items:\n')
W('* Plant coordinates: cols 39-40 (X, Y) in the projection named in col 41 (Lambert 93 for most rows; UTM overseas; in 2019-2024 col 41 also holds the words Estimées/Mesurées/Relevées/Inconnu), WGS84 lat/long cols 43-44. Discharge-point coordinates: cols 95-96 (X, Y) and 97-98 (WGS84). Receiving water: col 92 name, col 93 type, col 94 catchment, cols 108-109 water-body code and name.\n')
W('* Sensitive zone: col 100 name, 101 code, 102 nitrogen sensitivity (Oui/Non), 103 date of nitrogen zone order, 104 phosphorus sensitivity, 105 date of phosphorus zone order. Required UWWTD levels: cols 54, 57, 60, each with a deadline (55, 58, 61) and a conformity date (56, 59, 62).\n')
W('* Size: col 15 agglomeration size, col 16 size band, col 17 maximum incoming pollution of agglomeration, col 18 sum of nominal capacities, col 45 plant capacity (PE), col 46 (kg BOD5/d), col 48 maximum incoming load (PE).\n')
W('* Treatment: col 50 main water line (25 labels), col 51 sludge line, existing levels cols 64 (biological), 65 (nitrogen), 66 (phosphorus), 67 (disinfection).\n')
W('* Dates: col 33 commissioning, col 34 closure, col 53 authorisation, col 91 last plant modification (a record date), col 23 agglomeration update date. No "date of last works" field.\n')
W('* Compliance: agglomeration cols 19 (equipment), 20 (performance), 21 (collection), 22 (global); plant cols 63 (equipment), 70-73 (BOD5, COD, NGL, PT) and 74 (overall performance). 169 layout: also 147, 150-153, 156-159 (agglomeration repeats), 115/117/119/161/163/165 (rain-time conformity). No field holds a first non-compliance date.\n')
W('* Fields that exist only in the 169 layout: columns 111-168 (58 columns; marked "169 only" in the tables above): percentile-flow repeat (111-112), mean annual BOD5 flux (113), rain-time overflow indicators and conformity (114-123, 148-155, 160-168), treated volume and reuse volumes/percentages (123-136), collection-system owner and operator addresses (137-146), appropriate-discharge conformity (147), and agglomeration regulatory conformity repeats (156-159). Several are repeats: col 111 = col 47; 160-166 repeat 114-120; 156-159 repeat the renamed 19-22; 167-168 repeat 121-122; 151 repeats 150 (equal-row counts in the JSON `duplicate_looking_columns_equal_rows`).\n')

# ---- Q2
W('\n## 2. Treatment-level events (plants present in both years of a pair)\n')
W('Codes (FILE): existing biological: "Traitement secondaire", "Traitement approprié"; existing nitrogen: "Nitrification", "Dénitrification", "Dénitrification plus poussée"; existing phosphorus: "Déphosphatation", "Déphosphatation plus poussée"; '
  'required nitrogen/phosphorus: only the non-"Nitrification" values; blank = no value recorded (meaning of blank NOT VERIFIED). **The portal dictionary and the files document no order of these codes**, so no transition below is ranked up or down: "changed value" means value A to value B, every combination is listed. '
  'Flag rule (analyst, descriptive): count >= 30 and >= 3x the median of the other seven consecutive pairs. The 2019 file is a short file (Q8), so pairs 2018->19 and 2019->20 cover only plants present in 2019.\n')
def q2_block(sname, label, fname):
    d = Q2[sname][fname]
    rows = []
    for p in PAIRS:
        t = d['by_pair'][pk(p)]
        fl = d['recoding_flags']['any_change'][pk(p)]
        rows.append([pk(p), fmt(t['n_plants_in_both']), fmt(t['blank_to_value']), fmt(t['value_to_blank']), fmt(t['value_to_other_value']),
                     fmt(t['blank_to_value'] + t['value_to_blank'] + t['value_to_other_value']), fl['ratio'], 'FLAG' if fl['flagged'] else ''])
    t = d['by_pair'][pk((2018, 2020))]
    rows.append(['2018->2020 (skip)', fmt(t['n_plants_in_both']), fmt(t['blank_to_value']), fmt(t['value_to_blank']), fmt(t['value_to_other_value']),
                 fmt(t['blank_to_value'] + t['value_to_blank'] + t['value_to_other_value']), '', ''])
    s = md_table(['pair', 'plants in both', 'blank->value', 'value->blank', 'value->other value', 'all changes', 'ratio to median of other pairs', 'flag'], rows)
    # flags for individual kinds
    fk = []
    for kind in ('blank_to_value', 'value_to_blank', 'value_to_other_value'):
        fl = [k for k, x in d['recoding_flags'][kind].items() if x['flagged']]
        fk.append('%s: %s' % (kind, ', '.join(fl) if fl else 'none'))
    return s + '\nPairs flagged by kind: ' + '; '.join(fk) + '\n'
for sname, label in (('nitrogen_existing', 'Existing nitrogen level (col 65)'), ('phosphorus_existing', 'Existing phosphorus level (col 66)'),
                     ('biological_existing', 'Existing biological level (col 64)'), ('main_water_line', 'Main water treatment line (col 50)'),
                     ('disinfection_existing', 'Existing disinfection level (col 67)')):
    for fname, fl in (('all', 'all plants'), ('ge2000_band', 'size band 2,000 PE and more')):
        W('\n### %s, %s\n' % (label, fl))
        W(q2_block(sname, label, fname))
    for fname, fl in (('all', 'all plants'), ('ge2000_band', '2,000 PE and more')):
        cf = Q2[sname][fname]['combo_flags']
        W('\nSingle from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), %s: ' % fl + ('; '.join('%s in %s: %d (median elsewhere %s)' % (e['combo'], e['pair'], e['count'], e['median_of_other_pairs']) for e in cf) if cf else 'none') + '\n')
    cs = Q2[sname]['ge2000_band']['combos_summed_8_pairs']
    W('\nMost frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: ' + '; '.join('%s: %s' % (k, fmt(n)) for k, n in list(cs.items())[:10]) + '\n')
    cs = Q2[sname]['all']['combos_summed_8_pairs']
    W('All plants, top 10: ' + '; '.join('%s: %s' % (k, fmt(n)) for k, n in list(cs.items())[:10]) + '\n')
# combos by pair for N and P (2000+, value->value only)
for sname, label in (('nitrogen_existing', 'nitrogen'), ('phosphorus_existing', 'phosphorus')):
    W('\n### From->to combinations by year pair, existing %s, size band 2,000 PE and more (all combinations, unranked)\n' % label)
    allk = []
    for p in PAIRS:
        for k in Q2[sname]['ge2000_band']['by_pair'][pk(p)]['combos']:
            if k not in allk: allk.append(k)
    rows = [[k] + [Q2[sname]['ge2000_band']['by_pair'][pk(p)]['combos'].get(k, 0) for p in PAIRS] for k in allk]
    W(md_table(['from->to'] + [pk(p) for p in PAIRS], rows))
    W('\nSame, all plants:\n')
    allk = []
    for p in PAIRS:
        for k in Q2[sname]['all']['by_pair'][pk(p)]['combos']:
            if k not in allk: allk.append(k)
    rows = [[k] + [Q2[sname]['all']['by_pair'][pk(p)]['combos'].get(k, 0) for p in PAIRS] for k in allk]
    W(md_table(['from->to'] + [pk(p) for p in PAIRS], rows))
W('\n### Existing biological level, from->to combinations by year pair, all plants\n')
allk = []
for p in PAIRS:
    for k in Q2['biological_existing']['all']['by_pair'][pk(p)]['combos']:
        if k not in allk: allk.append(k)
W(md_table(['from->to'] + [pk(p) for p in PAIRS], [[k] + [Q2['biological_existing']['all']['by_pair'][pk(p)]['combos'].get(k, 0) for p in PAIRS] for k in allk]))
W('\n### Main water line: number of distinct from->to combinations and the largest ones per year pair, all plants\n')
rows = []
for p in PAIRS:
    cb = Q2['main_water_line']['all']['by_pair'][pk(p)]['combos']
    rows.append([pk(p), len(cb), '; '.join('%s: %d' % (k, n) for k, n in list(cb.items())[:4])])
W(md_table(['pair', 'distinct combos', 'largest four'], rows))
W('\nVocabulary by year (counts per code, FILE) is in the JSON key `q2_level_vocabulary_by_year`; existing-value counts are also listed in section 3.\n')

# ---- Q3
W('\n## 3. Required versus existing level\n')
W('Required levels exist for biological (col 54; "Traitement approprié" or "Traitement secondaire", blank for 3-154 plants a year), nitrogen (col 57: "Dénitrification" or "Dénitrification plus poussée") and phosphorus (col 60). '
  'Existing levels are cols 64-66. No order of codes is documented. Two counts are given: (a) strict = required level present and existing level blank (needs no order); (b) named order (assumption from the words): Nitrification < Dénitrification < Dénitrification plus poussée; Déphosphatation < Déphosphatation plus poussée; blank lowest. '
  '"Reached" = first later export in which the plant has a non-blank existing level (a) or a level at or above the required one at the start year (b). The portal does not state whether a blank existing level means none or unknown (NOT VERIFIED).\n')
for nut in ('nitrogen', 'phosphorus'):
    for fname, fl in (('all', 'all plants'), ('ge2000_band', 'size band 2,000 PE and more')):
        W('\n### %s, %s\n' % (nut, fl))
        sh = Q3[nut][fname]['shortfall_by_year']
        rows = []
        for y in YEARS:
            e = sh[str(y)]
            rs = e.get('strict_reach_existing_nonblank')
            rn = e.get('named_order_reach_existing_rank_ge_required_at_t')
            rows.append([y, fmt(e['n_required_nonblank']), fmt(e['n_strict_existing_blank']),
                         ('%s (%s)' % (fmt(rs['n_reached']), ', '.join('%s:%d' % (k, n) for k, n in rs['reached_first_observed_in'].items()))) if rs else '',
                         fmt(e['n_named_order_existing_below_required']),
                         ('%s (%s)' % (fmt(rn['n_reached']), ', '.join('%s:%d' % (k, n) for k, n in rn['reached_first_observed_in'].items()))) if rn else ''])
        W(md_table(['year', 'required level present', '(a) required present, existing blank', '(a) reached later (first year: n)', '(b) existing below required, named order', '(b) reached later (first year: n)'], rows))
W('\n### biological, cross-tabulation required x existing, all plants (counts per year; order of codes not documented)\n')
keys = sorted({k for y in YEARS for k in Q3['biological']['all']['crosstab_required_by_existing'][str(y)]})
W(md_table(['required | existing'] + [str(y) for y in YEARS], [[k] + [Q3['biological']['all']['crosstab_required_by_existing'][str(y)].get(k, 0) for y in YEARS] for k in keys]))
W('\nBiological required "Traitement secondaire" with existing blank or "Traitement approprié", size band 2,000 PE and more, by year:\n')
keys = sorted({k for y in YEARS for k in Q3['biological']['ge2000_band']['crosstab_required_by_existing'][str(y)]})
W(md_table(['required | existing'] + [str(y) for y in YEARS], [[k] + [Q3['biological']['ge2000_band']['crosstab_required_by_existing'][str(y)].get(k, 0) for y in YEARS] for k in keys]))
for nut in ('nitrogen', 'phosphorus'):
    W('\n### %s cross-tabulation required x existing, size band 2,000 PE and more\n' % nut)
    keys = sorted({k for y in YEARS for k in Q3[nut]['ge2000_band']['crosstab_required_by_existing'][str(y)]})
    W(md_table(['required | existing'] + [str(y) for y in YEARS], [[k] + [Q3[nut]['ge2000_band']['crosstab_required_by_existing'][str(y)].get(k, 0) for y in YEARS] for k in keys]))
    W('\nSensitive-zone flag against presence of a required level (all plants / 2,000+):\n')
    keys = sorted({k for y in YEARS for k in Q3[nut]['sensitivity_by_year']['all'][str(y)]})
    W(md_table(['sensitivity | required level'] + [str(y) for y in YEARS], [[k] + ['%d / %d' % (Q3[nut]['sensitivity_by_year']['all'][str(y)].get(k, 0), Q3[nut]['sensitivity_by_year']['ge2000_band'][str(y)].get(k, 0)) for y in YEARS] for k in keys]))

# ---- Q4
W('\n## 4. Compliance transitions\n')
W('Compliant = "Oui", non-compliant = "Non"; every other code (Inc, N/A, Enc, blank, space) is neither. The portal dictionary says indicators before 2023 follow national prescriptions and from 2023 the wider "regulatory" conformity (so the 2022->2023 pair spans a definition change). Counts of codes by year (Oui / Non / Inc / N/A+blank+other) are below; full vocabulary in the JSON `q4_compliance_vocabulary_by_year`. '
  'Coincidence rule (order-free): a level event = an existing bio/N/P level changed between two exports with the later value non-blank; a commissioning event = column 33 differs between two exports (later non-blank); window = the pair itself or the pair before it. '
  'Plants whose previous pair is not observable (absent from the earlier export) count as no event.\n')
rows = []
for cname in COMP:
    for y in YEARS:
        pass
    rows.append([cname] + ['%d / %d / %d / %d' % (OUT['q4_compliance_vocabulary_by_year'][cname][y].get('Oui', 0), OUT['q4_compliance_vocabulary_by_year'][cname][y].get('Non', 0), OUT['q4_compliance_vocabulary_by_year'][cname][y].get('Inc', 0),
                   sum(n for k, n in OUT['q4_compliance_vocabulary_by_year'][cname][y].items() if k not in ('Oui', 'Non', 'Inc'))) for y in YEARS])
W(md_table(['field (Oui / Non / Inc / other)'] + [str(y) for y in YEARS], rows))
for cname, lab in (('plant_performance_overall_col74', 'Plant overall performance conformity (col 74)'), ('plant_equipment_col63', 'Plant equipment conformity (col 63)'),
                   ('agglo_performance_col20', 'Agglomeration performance conformity (col 20)'), ('agglo_equipment_col19', 'Agglomeration equipment conformity (col 19)')):
    W('\n### %s\n' % lab)
    rows = []
    for p in PAIRS + PAIRS_EXTRA:
        a = Q4[cname]['all'][pk(p)]; b = Q4[cname]['ge2000_band'][pk(p)]
        row = [pk(p) + (' (skip)' if p in PAIRS_EXTRA else ''), fmt(a['noncompliant_to_compliant']), fmt(a['compliant_to_noncompliant']),
               fmt(b['n_plants_in_both']), fmt(b['noncompliant_to_compliant']), fmt(b['compliant_to_noncompliant'])]
        co = b.get('coincidence_of_noncompliant_to_compliant')
        if co:
            x = co['level_any|comm_export_change']
            row += ['%d / %d / %d / %d' % (x['level_only'], x['commissioning_only'], x['both'], x['neither'])]
        else: row += ['']
        rows.append(row)
    W(md_table(['pair', 'all: Non->Oui', 'all: Oui->Non', '2,000+: plants in both', '2,000+: Non->Oui', '2,000+: Oui->Non', '2,000+ Non->Oui coinciding with: level only / commissioning only / both / neither'], rows))
    W('\nSame coincidence, all plants (level only / commissioning only / both / neither): ' + '; '.join(
        '%s: %d / %d / %d / %d' % (pk(p), *[Q4[cname]['all'][pk(p)]['coincidence_of_noncompliant_to_compliant']['level_any|comm_export_change'][k] for k in ('level_only', 'commissioning_only', 'both', 'neither')]) for p in PAIRS) + '\n')
    W('\nWith the strict level event (blank->value only) and the commissioning-date-year rule, 2,000+ (level only / commissioning only / both / neither): ' + '; '.join(
        '%s: %d / %d / %d / %d' % (pk(p), *[Q4[cname]['ge2000_band'][pk(p)]['coincidence_of_noncompliant_to_compliant']['level_blank_to_value|comm_date_year'][k] for k in ('level_only', 'commissioning_only', 'both', 'neither')]) for p in PAIRS) + '\n')
    W('\nTransitions involving the other codes, 2,000+ (Non->other code / other code->Oui / Oui->other code): ' + '; '.join(
        '%s: %d / %d / %d' % (pk(p), Q4[cname]['ge2000_band'][pk(p)]['non_to_other_code'], Q4[cname]['ge2000_band'][pk(p)]['other_code_to_oui'], Q4[cname]['ge2000_band'][pk(p)]['oui_to_other_code']) for p in PAIRS) + '\n')

# ---- Q5
W('\n## 5. Dates\n')
W('### Commissioning dates (col 33) of plants first appearing in each export (2016 = the whole starting stock)\n')
rows = []
for y in YEARS:
    pr = Q5['commissioning_first_appearing_in_export'][str(y)]
    yrs = pr['commissioning_year_counts']
    recent = ', '.join('%s:%d' % (k, n) for k, n in yrs.items() if int(k) >= y - 3)
    rows.append([y, fmt(pr['n']), fmt(pr['on_1_january']), fmt(pr['on_31_december']), pr['blank'], sum(pr['sentinel_or_unparsable'].values()),
                 pr['later_than_file_year'], recent])
W(md_table(['export', 'plants first appearing', 'on 1 Jan', 'on 31 Dec', 'blank', 'sentinel/unparsable', 'dated after export year', 'commissioning years y-3..y (year:n)'], rows))
W('\nYears between commissioning year and the export of first appearance (capped at 10; -1 = dated after the export year):\n')
allk = sorted({k for y in YEARS for k in Q5['commissioning_first_appearing_in_export'][str(y)]['years_between_commissioning_year_and_file_year_capped']}, key=int)
W(md_table(['lag'] + [str(y) for y in YEARS], [[k] + [Q5['commissioning_first_appearing_in_export'][str(y)]['years_between_commissioning_year_and_file_year_capped'].get(k, 0) for y in YEARS] for k in allk]))
W('\nMonth of commissioning date for first-appearing plants (excluding 1 Jan and 31 Dec, which are shown above):\n')
W(md_table(['month'] + [str(y) for y in YEARS], [[m] + [Q5['commissioning_first_appearing_in_export'][str(y)]['dayofyear_excluding_jan1_and_dec31_by_month'].get(str(m), 0) for y in YEARS] for m in range(1, 13)]))
W('\nMost common days of the year (day-of-year: n), first-appearing plants: ' + '; '.join('%d: %s' % (y, ', '.join('%d:%d' % tuple(x) for x in Q5['commissioning_first_appearing_in_export'][str(y)]['dayofyear_top10'][:4])) for y in YEARS) + '\n')
W('\nAll plants of each export: placeholder-looking dates\n')
W(md_table(['export', 'plants', '2006-01-01', 'any 1 Jan', 'sentinel (1899-12-30, 1900-01-01)'],
           [[y, fmt(len(PLANTS[y])), Q5['placeholder_counts_by_export'][str(y)]['c_2006_01_01'], fmt(Q5['placeholder_counts_by_export'][str(y)]['on_1_january']), Q5['placeholder_counts_by_export'][str(y)]['sentinels']] for y in YEARS]))
W('\nCommissioning year of all plants in the 2024 export, by decade (FILE): ')
yc = Q5['commissioning_all_plants_by_export']['2024']['commissioning_year_counts']
dec = Counter()
for k, n in yc.items(): dec[ybucket(k) if int(k) < 2000 else '%ds' % (int(k) // 10 * 10)] += n
W(', '.join('%s: %s' % (k, fmt(n)) for k, n in sorted(dec.items(), key=lambda kv: ykey(kv[0]))) + '; 2015-2025 by year: ' + ', '.join('%s:%d' % (k, n) for k, n in yc.items() if int(k) >= 2015) + '\n')
W('\n### Closure dates (col 34) and status\n')
rows = []
for y in YEARS:
    c = Q5['closure'][str(y)]
    rows.append([y, c['counts'].get('blank', 0), sum(n for k, n in c['counts'].items() if k.startswith('sentinel')), c['counts'].get('real_date', 0),
                 ', '.join('%s:%d' % (k, n) for k, n in c['real_closure_date_year_counts'].items()), json.dumps(c['plant_status_values'], ensure_ascii=False),
                 json.dumps(c['agglomeration_status_values'], ensure_ascii=False)])
W(md_table(['export', 'blank', 'sentinel', 'real date', 'real closure date year: n', 'plant status col 32', 'agglomeration status col 10'], rows))
W('\n### Entries and exits between consecutive exports (plant codes)\n')
W(md_table(['pair', 'in first only', 'in second only', 'exits whose name + INSEE match exactly one entrant', 'exits with a real closure date'],
           [[k, fmt(e['in_a_not_b']), fmt(e['in_b_not_a']), e['exits_whose_name_and_INSEE_match_exactly_one_entrant'], e['exits_with_closure_date_real_in_a']] for k, e in Q5['exits_and_entries_by_pair'].items()]))
W('\n### Commissioning date changing between exports (same plant code)\n')
rows = []
for p in PAIRS + PAIRS_EXTRA:
    e = Q5['commissioning_date_changes_between_exports'][pk(p)]
    rows.append([pk(p), fmt(e['n_plants_in_both']), e.get('value_to_other_value', 0), e.get('blank_to_value', 0), e.get('value_to_blank', 0),
                 json.dumps(e['magnitude']), json.dumps(e['direction']), e.get('from_a_1_january', 0), e.get('to_a_1_january', 0), e.get('involving_2006-01-01', 0)])
W(md_table(['pair', 'plants in both', 'value->other value', 'blank->value', 'value->blank', 'size of change', 'direction', 'from a 1 Jan', 'to a 1 Jan', 'involving 2006-01-01'], rows))
w = Q5['commissioning_date_changes_whole_period']
W('\nWhole period: %s plant codes in at least two exports; %s of them carry two or more distinct non-blank commissioning dates (of %s codes in total).\n' % (fmt(w['plants_in_at_least_two_exports']), fmt(w['plants_with_two_or_more_distinct_nonblank_dates']), fmt(w['plants_total_distinct_codes'])))
W('\n### Record dates (vintage of the export)\n')
W('Year of "Date de mise à jour agglo" (col 23) by export: ' + '; '.join('%d: %s' % (y, ', '.join('%s:%d' % (k, n) for k, n in Q5['record_update_date_by_export'][str(y)].items())) for y in YEARS) + '\n')
W('\nCommissioning date equal to the conformity-with-required-treatment date (cols 56 / 59 / 62), by export (bio / N / P): ' + '; '.join('%d: %d / %d / %d' % ((y,) + tuple(Q5['conformity_date_equals_commissioning_date_by_export'][str(y)].values())) for y in YEARS) + '\n')

# ---- Q6
W('\n## 6. Deadlines and designation dates\n')
W('Fields that record a regulatory date (FILE): required-treatment deadline for biological (55), nitrogen (58), phosphorus (61), and the date the requirement was met (56, 59, 62); sensitive-zone order dates for nitrogen (103) and phosphorus (105); date collection brought into conformity (27); in the 169 layout also the date of validation of the rain-time criterion (149). '
  'There is no field for a formal notice (mise en demeure), no deadline attached to a size class (col 16 is a band only), and no first-non-compliance date.\n')
rows = []
for nm in DL:
    e = Q6[nm]
    rows.append([nm] + ['%s / %s' % (fmt(e[str(y)]['nonblank']), fmt(e[str(y)]['nonblank_ge2000_band'])) if str(y) in e else '' for y in YEARS])
W('Non-blank counts by export (all plants / size band 2,000+):\n')
W(md_table(['field'] + [str(y) for y in YEARS], rows))
for nm in ('deadline_required_bio_col55', 'deadline_required_N_col58', 'deadline_required_P_col61', 'sensitive_zone_order_N_col103', 'sensitive_zone_order_P_col105'):
    e = Q6[nm]['2024']
    yc = e['year_counts']
    dec = Counter()
    for k, n in yc.items(): dec[ybucket(k)] += n
    W('\n%s, 2024 export, year of the date (years before 2000 pooled by decade): %s; blank-like/unparsable values: %s; later than export year: %s\n' % (nm, ', '.join('%s:%d' % (k, n) for k, n in sorted(dec.items(), key=lambda kv: ykey(kv[0]))), e['sentinel_or_unparsable'], e['later_than_export_year']))
W('\nDeadline year minus zone-order year (capped at -5 and 15), plants with both dates:\n')
for k, e in lag6.items(): W('* %s: n=%d; %s\n' % (k, e['n_with_both'], ', '.join('%s:%d' % (a, b) for a, b in e['deadline_year_minus_zone_order_year_capped_m5_to_15'].items())))
W('\nChanges of the deadline or order date between consecutive exports (same plant; same / blank->value / value->blank / value->other value):\n')
rows = []
for nm in dchg:
    rows.append([nm] + ['%d/%d/%d/%d' % (dchg[nm][pk(p)].get('same', 0), dchg[nm][pk(p)].get('blank_to_value', 0), dchg[nm][pk(p)].get('value_to_blank', 0), dchg[nm][pk(p)].get('value_to_other_value', 0)) for p in PAIRS])
W(md_table(['field'] + [pk(p) for p in PAIRS], rows))

# ---- Q7
W('\n## 7. Measured-performance fields\n')
W('No field holds a yearly effluent concentration, a removal yield, or a number of self-monitoring samples (header keyword scan of both layouts, JSON `q7_header_keyword_scan`; the only "mesure" field is col 120 "number of years of measurement", a storm-overflow field). '
  'Performance is recorded as Oui/Non conformity codes (cols 70-74), as a flow/load description (cols 46-49) and, in the 169 layout, as annual flux and volume fields. Counts of non-blank (and of non-blank and non-zero) values; the unit is the one printed in the portal dictionary (shown even where it looks mis-assigned: col 114 "m3" for a percentage, cols 154-155 "kg DBO5" for a count; cols 121-122 hold Oui/Non text although the headers say m3). Col 47 is headed "Débit de référence" in 2016-17 and "Percentile95" from 2018. Nothing else about the values is reported.\n')
rows = []
for i in MEAS:
    e = Q7[str(i)]
    rows.append([i, e['header'][:60], e['dictionary_unit']] + ['%s / %s' % (fmt(e['by_year'][str(y)]['nonblank']), fmt(e['by_year'][str(y)]['nonblank_and_nonzero'])) if str(y) in e['by_year'] else '' for y in YEARS])
W('Non-blank / non-blank and non-zero, all rows:\n')
W(md_table(['col', 'header', 'unit'] + [str(y) for y in YEARS], rows))
W('\nRows with the plant performance conformity codes filled with Oui/Non (excluding blank, Inc, N/A), cols 70 (BOD5), 71 (COD), 72 (NGL), 73 (PT), 74 (overall): ' + '; '.join('%d: %s' % (y, '/'.join(fmt(OUT['q7_measured_performance']['plant_performance_conformity_fill'][str(y)][str(k)]) for k in (70, 71, 72, 73, 74))) for y in YEARS) + '\n')
W('\nCoordinates and receiving-water fields (plants with a value): ' + '; '.join('%s: %s' % (k, ', '.join('%s:%s' % (y, fmt(n)) for y, n in v_.items())) for k, v_ in OUT['coordinate_fields'].items() if isinstance(v_, dict) and k.endswith('nonblank')) + '\n')

# ---- Q8
W('\n## 8. The 2019 file\n')
q = Q8
W('Rows: 2018 %s, 2019 %s, 2020 %s. Plant codes in the 2018-2020 union: %s; present in 2019: %s; missing from 2019: %s (of which in both 2018 and 2020: %s; in 2018 only: %s; in 2020 only: %s). Codes in 2019 but in neither 2018 nor 2020: %s. Shortfall of rows against 2018: %s, against 2020: %s.\n' % (
    fmt(q['rows_2018']), fmt(q['rows_2019']), fmt(q['rows_2020']), fmt(q['union_2018_2020']), fmt(len(present)), fmt(q['missing_from_2019_of_union']), fmt(q['missing_from_2019_of_both']),
    fmt(q['in_2018_only_missing_2019']), fmt(q['in_2020_only_missing_2019']), q['in_2019_not_in_2018_or_2020'], fmt(q['shortfall_vs_2018']), fmt(q['shortfall_vs_2020'])))
def cov_table(d, label):
    return md_table([label, 'universe (2018 or 2020)', 'present in 2019', 'missing', 'coverage'], [[k, fmt(e['universe']), fmt(e['present_2019']), fmt(e['missing']), e['coverage']] for k, e in d.items()])
W('\nBy size band (band from the 2020 row, else 2018):\n'); W(cov_table(q['by_size_band'], 'band'))
W('\nBy basin (Rhône-Méditerranée and Corse merged, because 2016-2018 files use one combined label and 2019+ files split them):\n'); W(cov_table(q['by_basin_harmonised'], 'basin'))
W('\nBy basin label as in the reference row (2020 labels split Corse from Rhône-Méditerranée; 2018-only plants keep the combined label):\n'); W(cov_table(q['by_basin_label_as_in_reference_file'], 'basin label'))
W('\nBasin labels present in the 2019 file: %s\n' % json.dumps(q['2019_basin_labels'], ensure_ascii=False))
W('\nBasin x size (2,000 PE and more / below):\n'); W(cov_table(q['by_basin_and_band_ge2000'], 'basin | size'))
W('\nBy region:\n'); W(cov_table(q['by_region'], 'region'))
W('\nDepartments: %d in the union; %d with no plant in 2019; %d with full coverage; departments with coverage below 50%%: %s\n' % (
    q['n_departments'], q['n_departments_zero_coverage'], q['n_departments_full_coverage'], ', '.join('%s (%d of %d)' % (k, e['present_2019'], e['universe']) for k, e in q['departments_with_coverage_below_50pct'].items())))

W('\n## 9. What is not in the files (FILE: header scan, both layouts)\n')
W('* No effluent concentration, removal yield or number-of-samples field; no date of last works or of a treatment upgrade (only col 91, a record-modification date, and the date of conformity with the required treatment, cols 56/59/62); no formal notice or size-class deadline; no predecessor/successor plant link; no water-quality values; no first-non-compliance date.\n'
  '* The dictionary documents no code list or order of the treatment levels; meaning of blank levels, "Inc", "Enc", "N/A" is not defined (NOT VERIFIED).\n'
  '* Whether each yearly file is a contemporaneous snapshot or a later re-extraction is not stated; the agglomeration update dates (section 5) show 2016 files carry 2017 dates, 2019-2022 files carry 2024 dates and 2023-24 files carry 2025 dates.\n')
os.makedirs(os.path.dirname(OUT_NOTES), exist_ok=True)
with open(OUT_NOTES, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L).replace('\n\n\n', '\n\n'))
print('written', OUT_JSON, OUT_NOTES)
