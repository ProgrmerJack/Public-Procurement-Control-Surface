#!/usr/bin/env python3
"""R77 Stage A: ledger of trade bans from public registers (no trade-flow data are read).

Run:  python3 -I scripts/revival/r77a_ban_ledger.py
Reads downloads under /home/user/zdata/trade_bans/ (untrusted data; parsed only, never executed).
Writes results/revival/r77a_ban_ledger.{json,csv,sha256}.

Definitions follow results/revival/R77_TRADE_BANS_GATE_PLAN.md, section "Amendment after review".
The accepted-value lists and the domain table below are fixed BEFORE any count is made, and are
written verbatim into the JSON output.
"""
import csv, collections, glob, hashlib, json, os, re, sys, html

import openpyxl
import xlrd

ROOT = '/home/user/zdata/trade_bans/'
OUT = '/home/user/Public-Procurement-Control-Surface/results/revival/'
WINDOW = (2010, 2020)

# ----------------------------------------------------------------------------------------------
# 1. FIXED LISTS (declared before counting)
# ----------------------------------------------------------------------------------------------

# 1a. measure-type values accepted as a PROHIBITION (full). Matching is on a lower-cased, whitespace-
#     collapsed element of the register's measure-type field (elements split on ';' and newlines).
ACCEPT_PROHIBITION = [
    'p: prohibition', 'p-x: prohibition for exportation', 'p -x: prohibition for exportation',
    'import ban', 'ban', 'import prohibition', 'ban/prohibition', 'ban/ prohibition', 'export prohibition',
    'prohibition', 'imports prohibition', 'exports prohibition', 'total ban',
    'imports and exports prohibition', 'imports and export prohibitions', 'import and export prohibition',
    'export and logging prohibition',
]
# also accepted as prohibition: the register's harmonised category field 'Category of type of measure'
# (WTO EDB) containing the value 'Ban/Prohibition'; the WTO EDB TPR field value 'Ban/Prohibition';
# Rotterdam decision 'No consent to import' (final decision); Basel ERS 'nature of the restriction' free text
# containing the word ban/banned/prohibit*; Basel Ban Amendment party record (register's agreement name
# is 'Ban Amendment ...').
# values accepted as PARTIAL (prohibition conditional on content/age/permission; counted separately, not toward bar):
PARTIAL_VALUES = [
    'cp: prohibition except under defined conditions', 'cp-x: prohibition except under defined conditions for exportation',
    'prohibition except under defined conditions', 'conditional exports prohibition', 'conditional imports prohibition',
    'export prohibition except under defined conditions', 'import and export prohibition except under defined conditions',
    'consent to import only subject to specified conditions',
]
# values containing these words are never prohibitions (lifts, exceptions)
REJECT_WORDS = re.compile(r'\blift|exception|licen[cs]', re.I)

# 1b. grounds accepted as environmental or health.
#     (i) WTO EDB harmonised field 'Category of environment-related objective': every listed category below.
GROUNDS_CATEGORIES_ACCEPTED = [
    'Energy conservation and efficiency', 'Chemical, toxic and hazardous substances management', 'Plant protection',
    'Water management', 'Biodiversity and ecosystem', 'Alternative and renewable energy',
    'MEAs implementation and compliance', 'Sustainable agriculture management', 'Animal protection', 'Soil management',
    'Waste management and recycling', 'Climate change mitigation', 'Environmental protection from pests and diseases',
    'Air pollution reduction', 'General environmental protection', 'Sustainable fisheries management',
    'Natural resources conservation', 'Sustainable forestry management', 'Ozone layer protection',
    'Sustainable and environmentally friendly production', 'Environmental goods and services promotion',
    'Afforestation/reforestation', 'Sustainable mining management', 'Climate change mitigation and adaptation',
    'Other environmental risks mitigation', 'Environmentally friendly consumption',
    'Sustainable fisheries management (aquaculture)', 'Energy efficiency and conservation',
]  # 'Unspecified environmental objective' is NOT accepted.
#     (ii) WTO EDB free-text field 'Environment-related objective': accepted if it matches one of these words.
GROUNDS_TEXT_REGEX = re.compile(
    r'environment|health|ozone|pollut|waste|toxic|hazard|conserv|endangered|species|wildlife|ecosystem|biodivers|'
    r'forest|climate|emission|stockholm|basel|rotterdam|montreal|minamata|cites|asbestos|mercury|radioactive|'
    r'pest|disease|life or health|exhaustible|cetacean|fauna|flora', re.I)
#     (iii) registers with no grounds field (Rotterdam import responses, Basel ERS and Ban Amendment, rosters):
#           grounds 'not stated' -> NOT accepted.

# 1c. domain table (instrument and product chapter -> domain). Applied in this order.
DOMAINS = ['waste and scrap', 'hazardous chemicals and pesticides', 'ozone-depleting substances and refrigerant gases',
           'mercury and asbestos', 'timber and logs', 'wildlife products', 'used goods (vehicles, electronics, tyres)',
           'plastics other than waste', 'other']
DOMAIN_BY_INSTRUMENT = {   # treaty instruments
    'Rotterdam Convention (Annex III import response)': 'hazardous chemicals and pesticides',
    'Basel Convention (Ban Amendment)': 'waste and scrap',
    'Basel Convention (ERS Q3 restrictions report)': 'waste and scrap',
    'Montreal Protocol': 'ozone-depleting substances and refrigerant gases',
    'Minamata Convention': 'mercury and asbestos',
    'CITES': 'wildlife products',
}
DOMAIN_BY_HEADING_OR_SUBHEADING = [   # national instruments; matched on the leading digits of the six-digit code
    ('2524', 'mercury and asbestos'), ('6811', 'mercury and asbestos'), ('6812', 'mercury and asbestos'),
    ('6813', 'mercury and asbestos'), ('280540', 'mercury and asbestos'),
    ('2903', 'ozone-depleting substances and refrigerant gases'), ('38247', 'ozone-depleting substances and refrigerant gases'),
    ('3915', 'waste and scrap'), ('4004', 'waste and scrap'), ('4707', 'waste and scrap'), ('7001', 'waste and scrap'),
    ('7204', 'waste and scrap'), ('7404', 'waste and scrap'), ('7503', 'waste and scrap'), ('7602', 'waste and scrap'),
    ('7802', 'waste and scrap'), ('7902', 'waste and scrap'), ('8002', 'waste and scrap'), ('8548', 'waste and scrap'),
    ('2620', 'waste and scrap'), ('2621', 'waste and scrap'), ('3825', 'waste and scrap'),
    ('4012', 'used goods (vehicles, electronics, tyres)'), ('6309', 'used goods (vehicles, electronics, tyres)'),
]
DOMAIN_BY_CHAPTER = {   # then by chapter
    '44': 'timber and logs',
    '28': 'hazardous chemicals and pesticides', '29': 'hazardous chemicals and pesticides',
    '31': 'hazardous chemicals and pesticides', '38': 'hazardous chemicals and pesticides',
    '39': 'plastics other than waste',
    '87': 'used goods (vehicles, electronics, tyres)',
}
# every other chapter (including 01, 03, 05, 41, 43, which are 'wildlife products' ONLY under the CITES instrument),
# and every ban with no usable code under a non-treaty instrument -> 'other'.
# A ban with several codes takes the most frequent domain among its codes (ties: first listed).

# 1d. instrument = treaty for treaty registers; for WTO EDB records the notification document symbol
#     (one notified national measure). 'instrument_family' = treaty, or WTO agreement named in the record.

# ----------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august',
                                          'september', 'october', 'november', 'december'])}
MON_RE = '(' + '|'.join(MONTHS) + ')'
FORCE_RE = re.compile(r'force|effect|appl(y|ied|ies|icable|ication)|implement|enter|start|commenc', re.I)
EU_NAMES = re.compile(r'^(european union|european communities|european community|eu)$', re.I)


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(str(s)) if s is not None else '').strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def parse_date(text):
    """Return (iso-like string, precision) for the first date in text if text carries a force/effect keyword."""
    t = clean(text)
    if not t or not FORCE_RE.search(t):
        return None, None
    m = re.search(r'(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?' + MON_RE + r'[a-z]*\.?,?\s+(\d{4})', t, re.I)
    if m:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(2).lower()], int(m.group(1))), 'day'
    m = re.search(MON_RE + r'[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})', t, re.I)
    if m:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(1).lower()], int(m.group(2))), 'day'
    m = re.search(r'(\d{1,2})[./](\d{1,2})[./](\d{4})', t)
    if m:
        return '%s-%02d-%02d' % (m.group(3), int(m.group(2)), int(m.group(1))), 'day'
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', t)
    if m:
        return m.group(0), 'day'
    m = re.search(MON_RE + r'[a-z]*\.?,?\s+(\d{4})', t, re.I)
    if m:
        return '%s-%02d' % (m.group(2), MONTHS[m.group(1).lower()]), 'month'
    m = re.search(r'\b(19[89]\d|20[0-3]\d)\b', t)
    if m:
        return m.group(1), 'year'
    return None, None


def parse_hs(field):
    """Parse labelled HS codes from an 'ICS - HS code' field. Returns list of digit strings (unlabelled/ICS ignored)."""
    out = []
    if not field:
        return out
    mode = None
    for seg in re.split(r'[;\n]', str(field)):
        has_hs = re.search(r'\bHS\b', seg, re.I)
        has_ics = re.search(r'\bICS\b', seg, re.I)
        if has_hs:
            mode = 'HS'
            body = re.split(r'\bHS\b[:\s]*', seg, flags=re.I)[-1]
            if has_ics:
                body = re.split(r'\bICS\b', body, flags=re.I)[0]
        elif has_ics:
            mode = 'ICS'
            continue
        else:
            if mode != 'HS':
                continue
            body = seg
        for tok in re.split(r'[,/&]|\band\b|[-–—]', body):
            d = re.sub(r'[^\d]', '', tok)
            if len(d) >= 2 and re.fullmatch(r'[\d\.\s]+', tok.strip() or 'x'):
                out.append(d)
    return out


def code_info(digits_list):
    levels = collections.Counter()
    c6 = []
    exact6 = False
    for d in digits_list:
        n = len(d)
        levels['2' if n == 2 else '4' if n == 4 else '6' if n == 6 else '8+' if n >= 8 else 'other(%d)' % n] += 1
        if n >= 6:
            c6.append(d[:6])
            if n == 6:
                exact6 = True
    c6 = sorted(set(c6))
    return c6, dict(levels), exact6


def actor_name(raw, eu_flag=False):
    r = clean(raw)
    if eu_flag or EU_NAMES.match(r):
        return 'EU'
    return r


def domain_for(instrument, codes6):
    if instrument in DOMAIN_BY_INSTRUMENT:
        return DOMAIN_BY_INSTRUMENT[instrument]
    if not codes6:
        return 'other'
    votes = []
    for c in codes6:
        dom = None
        for pre, d in DOMAIN_BY_HEADING_OR_SUBHEADING:
            if c.startswith(pre):
                dom = d
                break
        if dom is None:
            dom = DOMAIN_BY_CHAPTER.get(c[:2], 'other')
        votes.append(dom)
    cnt = collections.Counter(votes)
    best = max(cnt.values())
    for v in votes:
        if cnt[v] == best:
            return v


def norm_val(v):
    return re.sub(r'\s+', ' ', v.strip().lower())


def classify_measure_type(type_text, category_text=''):
    """Return ('full'|'partial'|None, matched value)."""
    elems = [norm_val(e) for e in re.split(r'[;\n]', str(type_text or '')) if e.strip()]
    for e in elems:
        if e in PARTIAL_VALUES:
            return 'partial', e
    for e in elems:
        if e in ACCEPT_PROHIBITION and not REJECT_WORDS.search(e):
            return 'full', e
    cats = [norm_val(e) for e in re.split(r'[;\n]', str(category_text or '')) if e.strip()]
    if 'ban/prohibition' in cats and not any(REJECT_WORDS.search(e) for e in elems):
        return 'full', 'category: ban/prohibition'
    return None, None


def direction_from(text, agreement='', desc=''):
    t = norm_val(str(text))
    imp, exp = 'import' in t, ('export' in t or re.search(r'(^|\W)p -?x:|-x:', t) is not None)
    if imp and exp:
        return 'import and export'
    if exp:
        return 'export'
    if imp:
        return 'import'
    if t.startswith('p:') or t.startswith('cp:'):
        return 'import'
    d = norm_val(str(desc))
    i2, e2 = bool(re.search(r'\bimport', d)), bool(re.search(r'\bexport', d))
    if i2 and e2:
        return 'import and export (from description)'
    if i2:
        return 'import (from description)'
    if e2:
        return 'export (from description)'
    return 'not stated'


# ----------------------------------------------------------------------------------------------
# 2. LOAD SOURCES
# ----------------------------------------------------------------------------------------------
records = []   # ban-stating records (full or partial) -> ledger rows
source_summary = {}
non_ban_counts = collections.Counter()   # rows that state no prohibition, by source


def sheet_rows(path, name):
    if path.endswith('.xls'):
        wb = xlrd.open_workbook(path)
        s = wb.sheet_by_name(name)
        return [[c.value for c in s.row(i)] for i in range(s.nrows)]
    wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
    return [list(r) for r in wb[name].iter_rows(values_only=True)]


# ---- 2a. WTO EDB annexes (notifications sheet and TPR sheet), 2009-2016 files --------------------
edb_files = sorted(glob.glob(ROOT + 'wto_edb_annexes/*.xls*'))
edb_rows = 0
edb_type_vals = collections.Counter()
edb_cat_vals = collections.Counter()
edb_date_filled = 0
edb_impl_nonempty = 0
edb_hs_any = 0
edb_hs_levels = collections.Counter()
edb_hs6_present = 0
edb_obj_filled = 0
edb_obj_cat_filled = 0
edb_agree = collections.Counter()
edb_fields = None
edb_years = collections.Counter()
tpr_rows = 0
tpr_fields = set()
tpr_ban_rows = 0
tpr_type_vals = collections.Counter()
for path in edb_files:
    rows = sheet_rows(path, 'Notifications')
    hdr = [clean(x) for x in rows[0]]
    edb_fields = [h for h in hdr if h]
    for n, x in enumerate(rows[1:], start=1):
        d = dict(zip(hdr, x))
        if not (d.get('Agreement') or d.get('Notifying Member')):
            continue   # blank formula-filled rows
        edb_rows += 1
        edb_agree[clean(d.get('Agreement'))] += 1
        yr = d.get('Year')
        edb_years[int(yr) if isinstance(yr, (int, float)) else str(yr)] += 1
        for v in re.split(r'[;\n]', str(d.get('Type of measure') or '')):
            if v.strip():
                edb_type_vals[norm_val(v)[:80]] += 1
        for v in re.split(r'[;\n]', str(d.get('Category of type of measure') or '')):
            if v.strip():
                edb_cat_vals[norm_val(v)] += 1
        if clean(d.get('Implementation period')):
            edb_impl_nonempty += 1
        if d.get('Implementation period'):
            if parse_date(d.get('Implementation period'))[0]:
                edb_date_filled += 1
        digs = parse_hs(d.get('ICS - HS code'))
        if digs:
            edb_hs_any += 1
        c6, lv, ex6 = code_info(digs)
        for k, v in lv.items():
            edb_hs_levels[k] += v
        if c6:
            edb_hs6_present += 1
        if clean(d.get('Environment-related objective')):
            edb_obj_filled += 1
        if clean(d.get('Category of environment-related objective')):
            edb_obj_cat_filled += 1
        kind, matched = classify_measure_type(d.get('Type of measure'), d.get('Category of type of measure'))
        if kind is None:
            non_ban_counts['WTO EDB notifications (annex files 2009-2016)'] += 1
            continue
        eif, prec = parse_date(d.get('Implementation period'))
        obj = clean(d.get('Environment-related objective'))
        objcat = clean(d.get('Category of environment-related objective'))
        cats = [norm_val(c) for c in objcat.split(';') if c.strip()]
        acc_cats = [norm_val(c) for c in GROUNDS_CATEGORIES_ACCEPTED]
        grounds_ok = any(c in acc_cats for c in cats) or bool(GROUNDS_TEXT_REGEX.search(obj))
        sym = clean(d.get('Document symbol')) or ('EDB-%s-row%d' % (os.path.basename(path), n))
        agr = clean(d.get('Agreement'))
        actor_raw = clean(d.get('Notifying Member'))
        mt = clean(d.get('Type of measure'))
        records.append(dict(
            source='WTO EDB notifications (annex files 2009-2016)', file=os.path.basename(path), actor_raw=actor_raw,
            actor=actor_name(actor_raw), instrument=sym, instrument_family='WTO ' + agr,
            direction=direction_from(mt, agr, clean(d.get('Measure description')) + ' ' + clean(d.get('Coverage of the measure'))),
            eif_date=eif, eif_precision=prec, eif_raw=clean(d.get('Implementation period'))[:120],
            measure_type=mt[:160] + (' || category: ' + clean(d.get('Category of type of measure'))[:80] if d.get('Category of type of measure') else ''),
            prohibition_kind=kind, grounds=(obj[:200] or '(blank)') + (' || category: ' + objcat[:100] if objcat else ''),
            grounds_ok=grounds_ok, hs_raw=clean(d.get('ICS - HS code'))[:150], digs=digs, notif_year=yr))

    # TPR sheet
    try:
        trows = sheet_rows(path, 'TPRs')
    except Exception:
        trows = []
    if trows:
        th = [clean(x) for x in trows[0]]
        tpr_fields.update(h for h in th if h)
        tcol = [h for h in th if h.startswith('Type of measures')]
        for x in trows[1:]:
            d = dict(zip(th, x))
            if not (d.get('Member') or d.get('Document symbol')):
                continue
            tpr_rows += 1
            tv = clean(d.get(tcol[0])) if tcol else ''
            for v in re.split(r'[;]', tv):
                if v.strip():
                    tpr_type_vals[v.strip()] += 1
            if re.search(r'ban/\s*prohibition', tv, re.I):
                tpr_ban_rows += 1
                txt = clean(d.get('Relevant Information'))
                actor_raw = clean(d.get('Member'))
                records.append(dict(
                    source='WTO EDB TPR entries (annex files 2009-2016)', file=os.path.basename(path), actor_raw=actor_raw,
                    actor=actor_name(actor_raw), instrument='TPR ' + clean(d.get('Document symbol')) + ' ' + clean(d.get('Document reference')),
                    instrument_family='WTO Trade Policy Review', direction=direction_from('', '', txt), eif_date=None, eif_precision=None,
                    eif_raw='', measure_type=tv[:160] + ' || ' + txt[:100], prohibition_kind='full',
                    grounds=clean(d.get('Keywords'))[:200] or '(blank)',
                    grounds_ok=bool(GROUNDS_TEXT_REGEX.search(clean(d.get('Keywords')))), hs_raw='', digs=[],
                    notif_year=d.get('Year of publication')))
            else:
                non_ban_counts['WTO EDB TPR entries (annex files 2009-2016)'] += 1

source_summary['WTO EDB annex files'] = dict(
    notification_rows=edb_rows, tpr_rows=tpr_rows, files=[os.path.basename(p) for p in edb_files],
    notification_fields=edb_fields, tpr_fields=sorted(tpr_fields),
    agreements=dict(edb_agree.most_common()), notification_year_counts={str(k): v for k, v in sorted(edb_years.items(), key=lambda kv: str(kv[0]))},
    measure_type_field='Type of measure (free text, elements split on ; and newline); harmonised: Category of type of measure',
    measure_type_top_values=edb_type_vals.most_common(25),
    category_of_type_values=edb_cat_vals.most_common(15),
    entry_into_force_field='Implementation period (free text; a date is read only where the text carries a force/effect/apply/implement keyword)',
    entry_into_force_field_nonempty=edb_impl_nonempty, entry_into_force_filled_with_date=edb_date_filled,
    product_code_field='ICS - HS code (free text; only HS-labelled codes read)',
    rows_with_any_hs_code=edb_hs_any, hs_code_levels_tokens=dict(edb_hs_levels), rows_with_6plus_digit_code=edb_hs6_present,
    grounds_field='Environment-related objective (free text) and harmonised Category of environment-related objective',
    objective_text_filled=edb_obj_filled, objective_category_filled=edb_obj_cat_filled,
    tpr_ban_prohibition_rows=tpr_ban_rows, tpr_type_values_top=tpr_type_vals.most_common(12))

# ---- 2b. Rotterdam import responses ----------------------------------------------------------------
rot = json.load(open(ROOT + 'rotterdam_import_responses/asbGetRcIR_listed5.json'))['value']
rot_dec = collections.Counter(x['Decision_en'] for x in rot)
rot_dt = collections.Counter(x['DecisionType_en'] for x in rot)
for x in rot:
    full = x['Decision_en'] == 'No consent to import' and x['DecisionType_en'] == 'Final decision'
    part = x['Decision_en'] == 'Consent to import only subject to specified conditions'
    interim_no = x['Decision_en'] == 'No consent to import' and x['DecisionType_en'] != 'Final decision'
    if not (full or part):
        if interim_no:
            pass
        else:
            non_ban_counts['Rotterdam import responses'] += 1
            continue
    kind = 'full' if full else 'partial'
    eu = (x.get('Eu_member') == 'European Union' and x.get('country') != 'GB')
    records.append(dict(
        source='Rotterdam import responses', file='asbGetRcIR_listed5.json', actor_raw=x['CountryName_en'],
        actor=actor_name(x['CountryName_en'], eu), instrument='Rotterdam Convention (Annex III import response)',
        instrument_family='Rotterdam Convention', direction='import', eif_date=None, eif_precision=None,
        eif_raw='(no entry-into-force field; PIC circular date %s is a publication date)' % (x['PIC_circular_date'] or '')[:10],
        measure_type=x['Decision_en'] + ' / ' + x['DecisionType_en'] + ' [%s, CAS %s]' % (x['ChemicalName_en'], x['CAS']),
        prohibition_kind=kind if not interim_no else 'partial', grounds='(no grounds field in register)', grounds_ok=False,
        hs_raw='(no HS field in register)', digs=[], notif_year=(x['PIC_circular_date'] or '')[:4]))
source_summary['Rotterdam import responses'] = dict(
    rows=len(rot), fields=list(rot[0].keys()), decision_values=dict(rot_dec), decision_type_values=dict(rot_dt),
    parties=len(set(x['country'] for x in rot)), chemicals=len(set(x['Fk_Chemical'] for x in rot)),
    date_field='PIC_circular_date (publication date; filled %d of %d); date_revised filled %d; no entry-into-force field' % (
        sum(1 for x in rot if x['PIC_circular_date']), len(rot), sum(1 for x in rot if x['date_revised'])),
    product_code_field='none (CAS number only; HS codes for Annex III chemicals are in a separate PDF list, not in this register)',
    grounds_field='none')

# ---- 2c. Basel ERS Q3 (restrictions) --------------------------------------------------------------
years = {x['SurveyID']: int(x['Year']) for x in json.load(open(ROOT + 'basel_ers_q3/vw_Basel_years.json'))['value']}
q3 = []
for f in sorted(glob.glob(ROOT + 'basel_ers_q3/q3_survey_*.json')):
    q3 += json.load(open(f))['value']
byvoter = collections.defaultdict(lambda: collections.defaultdict(list))   # (voter, survey) -> scq -> rows
for r in q3:
    byvoter[(r['Voter'], r['SurveyId'])][r['SCQ']].append(r)
BASEL_Q = {'BC-3B': ('export', 'final disposal'), 'BC-3C': ('export', 'recovery'),
           'BC-3D': ('import', 'final disposal'), 'BC-3E': ('import', 'recovery')}
latest = {}
for (voter, sid), qs in byvoter.items():
    for q, (dr, purpose) in BASEL_Q.items():
        if q in qs:
            ans = [r['AnswerText'] for r in qs[q] if r['AnswerText']]
            if ans:
                key = (voter, q)
                if key not in latest or years[sid] > latest[key][0]:
                    latest[key] = (years[sid], sid, ans[0])
basel_yes = 0
basel_nature_text = 0
basel_eif = 0
for (voter, q), (yr, sid, ans) in latest.items():
    if ans != 'Yes':
        non_ban_counts['Basel ERS Q3 restrictions report'] += 1
        continue
    basel_yes += 1
    qs = byvoter[(voter, sid)]
    nature = ' '.join(clean(r['AnswerText']) for k, rs in qs.items() if k.startswith(q + '-1') for r in rs
                      if r['AnswerText'] and r['AnswerTypeId'] is not None and len(clean(r['AnswerText'])) > 12)
    eif_txt = ' '.join(clean(r['AnswerText']) for k, rs in qs.items() if k.startswith(q + '-4') for r in rs if r['AnswerText'])
    if nature:
        basel_nature_text += 1
    eif, prec = parse_date(eif_txt)
    if eif:
        basel_eif += 1
    if re.search(r'\b(ban|banned|prohibit\w*)\b', nature, re.I):
        kind = 'partial' if re.search(r'except|unless|permit|consent|licen|condition|subject to', nature, re.I) else 'full'
    else:
        non_ban_counts['Basel ERS Q3 restrictions report'] += 1
        continue
    records.append(dict(
        source='Basel ERS Q3 restrictions report', file='q3_survey_%d.json' % sid, actor_raw=voter, actor=voter,
        instrument='Basel Convention (ERS Q3 restrictions report)', instrument_family='Basel Convention',
        direction=BASEL_Q[q][0], eif_date=eif, eif_precision=prec, eif_raw=eif_txt[:120],
        measure_type='Yes (%s, %s) || nature: %s' % (BASEL_Q[q][0], BASEL_Q[q][1], nature[:120]), prohibition_kind=kind,
        grounds='(no grounds field in register)', grounds_ok=False, hs_raw='(none; wastes described by Basel Annex/OECD list)', digs=[],
        notif_year=yr))
source_summary['Basel ERS Q3'] = dict(
    survey_years=sorted(years.values()), answer_rows=len(q3), parties=len(set(r['Voter'] for r in q3)),
    fields=list(q3[0].keys()),
    party_question_pairs_latest_answer=len(latest), answered_yes_latest=basel_yes,
    yes_with_nature_text=basel_nature_text, yes_with_dateable_entry_into_force_text=basel_eif,
    measure_type_field='answer Yes/No/In preparation to "any restrictions on import/export (final disposal / recovery)" plus free-text "nature of the restriction"; the question asks about restrictions, not prohibitions',
    product_code_field='none (wastes covered given as Annex VIII BC / Annex II BC / Amber List / free text)',
    grounds_field='none')

# ---- 2d. Basel Ban Amendment parties -----------------------------------------------------------------
ban = json.load(open(ROOT + 'basel_ban_amendment/ban_amendment_parties.json'))['value']
for x in ban:
    eif = x.get('brs_entryintoforce')
    iso = None
    prec = None
    if eif:
        dd, mm, yy = eif.split('/')
        iso, prec = '%s-%s-%s' % (yy, mm, dd), 'day'
    iso2 = x['brs_iso2a']
    eu_member = False   # EU is itself a party; member states each listed -> handled below
    records.append(dict(
        source='Basel Ban Amendment party list', file='ban_amendment_parties.json', actor_raw=x['name'], actor=actor_name(x['name']),
        instrument='Basel Convention (Ban Amendment)', instrument_family='Basel Convention', direction='export',
        eif_date=iso, eif_precision=prec, eif_raw='brs_entryintoforce (Date of effect) ' + (eif or ''),
        measure_type=clean(x['agreement_name'])[:120], prohibition_kind='full', grounds='(no grounds field in register)',
        grounds_ok=False, hs_raw='(none)', digs=[], notif_year=(eif or '')[-4:], iso2=iso2))
source_summary['Basel Ban Amendment party list'] = dict(
    rows=len(ban), fields=list(ban[0].keys()), date_field='brs_entryintoforce (Date of effect): filled %d of %d' % (sum(1 for x in ban if x['brs_entryintoforce']), len(ban)),
    date_year_counts=dict(collections.Counter((x['brs_entryintoforce'] or 'none')[-4:] for x in ban)),
    measure_type_field='agreement_name = "Ban Amendment to the Basel Convention ..." (single value)',
    product_code_field='none', grounds_field='none')

# ---- 2e. Montreal ratifications roster ----------------------------------------------------------------
mt = open(ROOT + 'montreal_ratifications/all-ratifications.html', errors='replace').read()
mrows = re.findall(r'<tr.*?</tr>', re.search(r'<table.*?</table>', mt, re.S).group(0), re.S)
mcols = ['Country', 'Signature Vienna Convention', 'Signature Montreal Protocol', 'Vienna Convention', 'Montreal Protocol',
         'London Amendment', 'Copenhagen Amendment', 'Montreal Amendment', 'Beijing Amendment', 'Kigali Amendment']
mont_cells = collections.Counter()
mont_parties = 0
for r in mrows[2:]:
    cells = [clean(re.sub(r'<[^>]+>', ' ', c)) for c in re.findall(r'<td.*?</td>', r, re.S)]
    if len(cells) < 10:
        continue
    mont_parties += 1
    for i in range(3, 10):
        if cells[i]:
            mont_cells[mcols[i]] += 1
            non_ban_counts['Montreal ratification roster'] += 1
source_summary['Montreal Protocol ratification roster (ozone.unep.org/all-ratifications)'] = dict(
    parties_rows=mont_parties, ratification_cells_by_instrument=dict(mont_cells), fields=mcols,
    measure_type_field='none (roster of signature and ratification dates; states no prohibition)',
    product_code_field='none', grounds_field='none',
    note='dates are ratification/acceptance dates, not entry-into-force dates; no import/export prohibition, product code or licensing record is on this page')

# ---- 2f. Minamata parties roster ------------------------------------------------------------------------
mi = open(ROOT + 'minamata_parties/parties.html', errors='replace').read()
mi_text = clean(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', mi, flags=re.S))
mi_status = collections.Counter(re.findall(r'\b(Ratification|Accession|Acceptance|Approval|Signature)\s+(?:\d{2}/\d{2}/\d{4})?', mi_text[mi_text.find('Participant Signature Status Date'):]))
mi_hdr = re.search(r'Number of Signatories: (\d+) Number of Parties: (\d+)', mi_text)
non_ban_counts['Minamata parties roster'] += int(mi_hdr.group(2)) if mi_hdr else 0
source_summary['Minamata parties and signatories (minamataconvention.org/en/parties)'] = dict(
    stated_signatories=int(mi_hdr.group(1)) if mi_hdr else None, stated_parties=int(mi_hdr.group(2)) if mi_hdr else None,
    fields=['Participant', 'Signature (date)', 'Status (Ratification/Accession/Acceptance/Approval)', 'Date'],
    status_tokens=dict(mi_status), measure_type_field='none (roster; states no prohibition)', product_code_field='none',
    grounds_field='none', note='dates are ratification/accession dates; party-level product bans are in Annex A/B of the treaty text, not in this register')

# ----------------------------------------------------------------------------------------------
# 3. FLAGS AND CASCADE
# ----------------------------------------------------------------------------------------------
for r in records:
    c6, lv, ex6 = code_info(r['digs'])
    r['codes6'] = c6
    r['code_levels'] = lv
    r['exact6'] = ex6
    r['domain'] = domain_for(r['instrument'], c6)
    yr = int(r['eif_date'][:4]) if r['eif_date'] else None
    r['eif_year'] = yr
    r['flag_partial'] = r['prohibition_kind'] == 'partial'
    r['flag_no_code'] = not c6
    r['flag_no_date'] = yr is None
    r['flag_grounds'] = not r['grounds_ok']
    r['flag_window'] = (yr is not None) and not (WINDOW[0] <= yr <= WINDOW[1])
# duplicates: same actor, direction, instrument and six-digit code set (first occurrence kept).
# Only records that carry a six-digit code can be matched; records without one are never called duplicates.
for i, r in enumerate(records):
    r['rec_id'] = i + 1
first_id = {}
for r in records:
    r['dup_of'] = None
    if r['codes6']:
        key = (r['actor'], r['direction'], r['instrument'], tuple(r['codes6']))
        if key in first_id:
            r['dup_of'] = first_id[key]
        else:
            first_id[key] = r['rec_id']


CASCADE = ['partial (conditional prohibition)', 'duplicate', 'grounds not environmental or health', 'no entry-into-force date',
           'outside 2010-2020', 'no usable six-digit code']


def first_reason(r, exact_only=False):
    if r['flag_partial']:
        return CASCADE[0]
    if r['dup_of']:
        return CASCADE[1]
    if r['flag_grounds']:
        return CASCADE[2]
    if r['flag_no_date']:
        return CASCADE[3]
    if r['flag_window']:
        return CASCADE[4]
    if (not r['codes6']) or (exact_only and not r['exact6']):
        return CASCADE[5]
    return None


for r in records:
    r['reason'] = first_reason(r)
    r['counts'] = r['reason'] is None
    r['counts_exact6_only'] = first_reason(r, True) is None

# ----------------------------------------------------------------------------------------------
# 4. TABLES
# ----------------------------------------------------------------------------------------------
def tabulate(recs):
    n = len(recs)
    by_actor = collections.Counter(r['actor'] for r in recs)
    by_domain = collections.Counter(r['domain'] for r in recs)
    by_instr = collections.Counter(r['instrument'] for r in recs)
    by_family = collections.Counter(r['instrument_family'] for r in recs)
    by_dir = collections.Counter(r['direction'] for r in recs)
    by_year = collections.Counter(r['eif_year'] for r in recs)
    by_source = collections.Counter(r['source'] for r in recs)
    years_15 = sorted(y for y, c in by_year.items() if y is not None and WINDOW[0] <= y <= WINDOW[1] and c >= 15)
    dom_30 = sorted(d for d, c in by_domain.items() if d != 'other' and c >= 30)
    top_share = (by_instr.most_common(1)[0][1] / n) if n else None
    top_fam_share = (by_family.most_common(1)[0][1] / n) if n else None
    return dict(
        total=n, actors=len(by_actor), by_actor=dict(by_actor.most_common()), by_domain=dict(by_domain.most_common()),
        by_instrument_top20=[(k, v, round(v / n, 4)) for k, v in by_instr.most_common(20)] if n else [],
        instruments_distinct=len(by_instr), max_instrument_share=top_share,
        by_instrument_family=[(k, v, round(v / n, 4)) for k, v in by_family.most_common()] if n else [],
        max_family_share=top_fam_share, by_direction=dict(by_dir), by_year={str(k): v for k, v in sorted(by_year.items(), key=lambda kv: (kv[0] is None, kv[0]))},
        by_source=dict(by_source), years_with_15_or_more=years_15, n_years_15=len(years_15),
        domains_with_30_or_more=dom_30, n_domains_30=len(dom_30))


def bar_a(t):
    return {
        'bans >= 300': dict(value=t['total'], met=t['total'] >= 300),
        'actors >= 60': dict(value=t['actors'], met=t['actors'] >= 60),
        'domains (excluding other) with >= 30 bans, need >= 4': dict(value=t['n_domains_30'], domains=t['domains_with_30_or_more'], met=t['n_domains_30'] >= 4),
        'no instrument above 25% of total': dict(value=t['max_instrument_share'], met=(t['max_instrument_share'] is not None and t['max_instrument_share'] <= 0.25)),
        'years (2010-2020) with >= 15 bans, need >= 8': dict(value=t['n_years_15'], years=t['years_with_15_or_more'], met=t['n_years_15'] >= 8),
    }


counted = [r for r in records if r['counts']]
counted_ex6 = [r for r in records if r['counts_exact6_only']]
T = tabulate(counted)
T_ex6 = tabulate(counted_ex6)
T['bar_a'] = bar_a(T)
T['bar_a_all_met'] = all(v['met'] for v in T['bar_a'].values())
T_ex6['bar_a'] = bar_a(T_ex6)
T_ex6['bar_a_all_met'] = all(v['met'] for v in T_ex6['bar_a'].values())
T['instrument_family_share_sensitivity_max'] = T['max_family_share']

# records by source before filtering
rows_by_source = {
    'WTO EDB notifications (annex files 2009-2016)': edb_rows,
    'WTO EDB TPR entries (annex files 2009-2016)': tpr_rows,
    'Rotterdam import responses': len(rot),
    'Basel ERS Q3 restrictions report': len(latest),
    'Basel Ban Amendment party list': len(ban),
    'Montreal ratification roster': sum(mont_cells.values()),
    'Minamata parties roster': int(mi_hdr.group(2)) if mi_hdr else 0,
}
ban_stating = collections.Counter(r['source'] for r in records)
stage = collections.OrderedDict()
for s, n in rows_by_source.items():
    stage[s] = dict(rows_before_filtering=n, no_prohibition_stated=non_ban_counts[s], ban_stating_records=ban_stating.get(s, 0),
                    partial=sum(1 for r in records if r['source'] == s and r['flag_partial']),
                    counted_toward_bar_a=sum(1 for r in counted if r['source'] == s))
cascade_counts = collections.Counter(r['reason'] or 'COUNTED' for r in records)
flag_counts = dict(
    partial=sum(r['flag_partial'] for r in records), no_usable_code=sum(r['flag_no_code'] for r in records),
    no_date=sum(r['flag_no_date'] for r in records), grounds_not_env_or_health=sum(r['flag_grounds'] for r in records),
    outside_2010_2020=sum(r['flag_window'] for r in records), duplicate=sum(1 for r in records if r['dup_of']))
# reasons by source (cascade)
reason_by_source = {s: dict(collections.Counter(r['reason'] or 'COUNTED' for r in records if r['source'] == s)) for s in rows_by_source}

# prohibition-stating records, by source x year and by year (before code/date filters)
ban_by_source_year = {s: dict(sorted(collections.Counter(str(r['eif_year']) for r in records if r['source'] == s).items())) for s in rows_by_source}
ban_all_by_year = dict(sorted(collections.Counter(str(r['eif_year']) for r in records).items()))
all_instr = collections.Counter(r['instrument'] for r in records)
all_instr_top20 = all_instr.most_common(20)
# full prohibitions only, with direction and any code
full = [r for r in records if not r['flag_partial']]
extra = dict(
    full_prohibition_records=len(full), full_with_6plus_digit_code=sum(1 for r in full if r['codes6']),
    full_with_date=sum(1 for r in full if not r['flag_no_date']),
    full_with_date_and_6plus_code=sum(1 for r in full if not r['flag_no_date'] and r['codes6']),
    full_with_date_in_window=sum(1 for r in full if r['eif_year'] and WINDOW[0] <= r['eif_year'] <= WINDOW[1]),
    full_with_date_in_window_and_code=sum(1 for r in full if r['eif_year'] and WINDOW[0] <= r['eif_year'] <= WINDOW[1] and r['codes6']),
    full_with_date_window_code_grounds=sum(1 for r in full if r['eif_year'] and WINDOW[0] <= r['eif_year'] <= WINDOW[1] and r['codes6'] and r['grounds_ok']),
    code_levels_among_ban_records=dict(sum((collections.Counter(r['code_levels']) for r in records), collections.Counter())),
    ban_records_by_code_digit_level_max={lvl: sum(1 for r in records if lvl in r['code_levels']) for lvl in ['2', '4', '6', '8+']},
    ban_records_with_exact_six_digit=sum(1 for r in records if r['exact6']),
    ban_records_direction=dict(collections.Counter(r['direction'] for r in records)),
    measure_type_values_matched=dict(collections.Counter(r['measure_type'].split(' || ')[0][:60] for r in records if r['source'].startswith('WTO EDB notif')).most_common(25)),
    grounds_accepted_by_source={'%s | accepted=%s' % k: v for k, v in collections.Counter((r['source'], r['grounds_ok']) for r in records).items()},
)

fill_by_source = {}
for sname in rows_by_source:
    rs = [r for r in records if r['source'] == sname]
    fill_by_source[sname] = dict(
        ban_stating=len(rs), with_entry_into_force_date=sum(1 for r in rs if not r['flag_no_date']),
        with_any_product_code=sum(1 for r in rs if r['code_levels']), with_six_digit_or_longer_code=sum(1 for r in rs if r['codes6']),
        with_exact_six_digit_code=sum(1 for r in rs if r['exact6']),
        code_digit_level_records={lvl: sum(1 for r in rs if lvl in r['code_levels']) for lvl in ['2', '4', '6', '8+']},
        grounds_accepted=sum(1 for r in rs if r['grounds_ok']),
        measure_type_values=dict(collections.Counter(r['measure_type'].split(' || ')[0][:70] for r in rs).most_common(12)),
        direction=dict(collections.Counter(r['direction'] for r in rs)))
# ----------------------------------------------------------------------------------------------
# 5. OUTPUT FILES
# ----------------------------------------------------------------------------------------------
os.makedirs(OUT, exist_ok=True)
csv_path = OUT + 'r77a_ban_ledger.csv'
cols = ['rec_id', 'actor', 'actor_as_recorded', 'instrument', 'instrument_family', 'direction', 'entry_into_force_date', 'date_precision',
        'source', 'measure_type_as_recorded', 'prohibition_kind', 'grounds_as_recorded', 'grounds_accepted', 'six_digit_codes_supplied',
        'code_digit_levels_in_register', 'domain', 'flag_partial', 'flag_no_usable_code', 'flag_no_date', 'flag_grounds_not_env_or_health',
        'flag_outside_2010_2020', 'duplicate_of_rec_id', 'first_exclusion_reason', 'counts_toward_bar_a']
with open(csv_path, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in records:
        w.writerow([r['rec_id'], r['actor'], r['actor_raw'], r['instrument'], r['instrument_family'], r['direction'], r['eif_date'] or '',
                    r['eif_precision'] or '', r['source'], r['measure_type'], r['prohibition_kind'], r['grounds'], int(r['grounds_ok']),
                    ' '.join(r['codes6']), json.dumps(r['code_levels']) if r['code_levels'] else '', r['domain'], int(r['flag_partial']),
                    int(r['flag_no_code']), int(r['flag_no_date']), int(r['flag_grounds']), int(r['flag_window']), r['dup_of'] or '',
                    r['reason'] or '', int(r['counts'])])
csv_sha = sha256(csv_path)
open(OUT + 'r77a_ban_ledger.sha256', 'w').write('%s  r77a_ban_ledger.csv\n' % csv_sha)


def example_rows(recs, n=30):
    if not recs:
        return dict(rule='no rows', rows=[])
    k = max(1, len(recs) // n)
    pick = recs[k - 1::k][:n]
    return dict(rule='every %d-th row of %d rows in ledger order (rec_id)' % (k, len(recs)),
                rows=[dict(rec_id=r['rec_id'], actor=r['actor'], instrument=r['instrument'][:70], direction=r['direction'], date=r['eif_date'],
                           measure_type=r['measure_type'][:110], grounds=r['grounds'][:110], codes=r['codes6'][:6], domain=r['domain'],
                           first_exclusion_reason=r['reason'], counts=r['counts']) for r in pick])


out = dict(
    stage='R77 Stage A (registers only; no trade-flow data opened)', window=WINDOW,
    declared_before_counting=dict(
        accepted_prohibition_measure_type_values=ACCEPT_PROHIBITION,
        also_accepted_as_prohibition=['WTO EDB harmonised category value "Ban/Prohibition"', 'WTO EDB TPR field value "Ban/Prohibition"',
                                      'Rotterdam: Decision "No consent to import" with DecisionType "Final decision"',
                                      'Basel ERS Q3: answer Yes and free-text nature of restriction containing ban/banned/prohibit*',
                                      'Basel Ban Amendment: party record (agreement name "Ban Amendment ...")'],
        partial_values_not_counted=PARTIAL_VALUES + ['Basel ERS nature text containing ban/prohibit* AND except/unless/permit/consent/licen/condition/subject to',
                                                      'Rotterdam: "No consent to import" with DecisionType other than Final decision (interim)'],
        rejected_words=REJECT_WORDS.pattern,
        accepted_grounds=dict(harmonised_categories_accepted=GROUNDS_CATEGORIES_ACCEPTED, free_text_regex=GROUNDS_TEXT_REGEX.pattern,
                              not_accepted='Unspecified environmental objective; blank; registers with no grounds field (Rotterdam, Basel ERS, Basel Ban Amendment)'),
        domain_table=dict(domains=DOMAINS, by_treaty_instrument=DOMAIN_BY_INSTRUMENT,
                          by_heading_or_subheading_prefix_of_six_digit_code_first_match=DOMAIN_BY_HEADING_OR_SUBHEADING,
                          by_chapter=DOMAIN_BY_CHAPTER,
                          otherwise='other (includes chapters 01,03,05,41,43 under any non-CITES instrument and any ban with no usable code under a non-treaty instrument); several codes: most frequent domain, ties first listed'),
        six_digit_code_rule='a code in the register counts if it has 6 digits or more (first six digits used); "exact-six-digit" sensitivity counts only codes of exactly six digits; 2- and 4-digit codes, ICS codes and unlabelled numbers do not count',
        date_rule='Implementation period text read as entry into force only where it carries a force/effect/apply/implement/enter/start/commence keyword and a date; Rotterdam PIC circular dates and Montreal/Minamata ratification dates are not entry-into-force dates',
        instrument_rule='treaty for treaty registers; notification document symbol for WTO EDB notifications; "TPR <symbol>" for TPR entries',
        duplicate_rule='same actor, direction, instrument and six-digit code set as an earlier record that carries a six-digit code (date not part of the key, per the amendment); first kept; records without a six-digit code cannot be matched',
        exclusion_cascade_order=CASCADE),
    access_status=dict(
        wto_edb_bulk_spreadsheet_data_wto_org='dataset page (data.wto.org/dataset/ext_edb) read via WebFetch; plain curl to data.wto.org returned HTTP 403 (Azure gateway / Cloudflare). The listed file edb.wto.org/sites/default/files/WTO_EDB_Export_notification_65f69e3eea529a74f8c43a33b657320ca1511bf6.xlsx returned HTTP 404. Not obtained.',
        wto_edb_search_export='edb.wto.org/index.php/search/export-csv redirects to a Drupal batch page ("Exporting data to CSV") that is advanced by page JavaScript with a session; noscript refresh path not followed (would emulate a browser session). Not obtainable by plain request.',
        wto_edb_documents_page='edb.wto.org/documents lists static Excel annexes for years 2009-2016 (EDB9A1-02 ... EDB16A1-02); all 8 downloaded (HTTP 200). Data since 2017 is only in the interactive application.',
        wto_qr_register='qr.wto.org is a Livewire/Filament JavaScript application (2420 results shown; "Export QRs" is a Livewire action, not a link); data.wto.org lists notifications.wto.org/export/quantitative-restrictions which returns HTTP 403 {"message":"Forbidden"}. Not obtainable by plain request.',
        rotterdam_import_responses='page tabid/1370 has no embedded table; its script reads an open JSON feed (informea.pops.int/asbCountryProfiles/asbRcIrFra.svc/asbGetRcIR) that loaded by plain GET (HTTP 200, 22.5 MB).',
        basel_restrictions='basel.int page embeds ers.basel.int KendoQ3Report; its OData feed (WcfERS_OdataService.svc GetControlTool_Q3) loaded by plain GET for 25 survey years; Ban Amendment party list from informea.pops.int/RatificationWebProd BRS_Parties.svc (plain GET, 105 parties).',
        montreal='ozone.unep.org/all-ratifications loaded (HTML table). No import/export prohibition or licensing register found at ozone.unep.org (countries/data-table holds consumption data and was not opened).',
        minamata='minamataconvention.org/en/parties loaded (HTML roster).',
        cites_suspensions='cites.org returned HTTP 403 with a Cloudflare "Just a moment" challenge (also via WebFetch); not bypassed. Species+ (speciesplus.net) loads only as a JavaScript application with login; no static suspension list found. The CITES trade database was not opened.'),
    source_summary=source_summary,
    records_by_source_before_filtering=stage,
    ban_stating_fill_by_source=fill_by_source,
    ban_stating_records=len(records), flag_counts_nonexclusive=flag_counts, exclusion_cascade_counts=dict(cascade_counts),
    exclusion_cascade_by_source=reason_by_source, extra_counts=extra,
    ban_stating_records_by_year=ban_all_by_year, ban_stating_records_by_source_and_year=ban_by_source_year,
    twenty_largest_instruments_all_ban_stating_records=all_instr_top20,
    counted_toward_bar_a=T, bar_a_sensitivity_exact_six_digit_codes_only=T_ex6,
    duplicates_removed=sum(1 for r in records if r['dup_of']),
    examples_counted=example_rows(counted), examples_all_ban_stating_records=example_rows(records),
    ledger_csv_sha256=csv_sha)
json.dump(out, open(OUT + 'r77a_ban_ledger.json', 'w'), indent=1, default=str)
print('records', len(records), 'counted', len(counted), 'sha', csv_sha)
print(json.dumps(dict(stage=stage, cascade=dict(cascade_counts), flags=flag_counts, bar=T['bar_a']), indent=1, default=str))
