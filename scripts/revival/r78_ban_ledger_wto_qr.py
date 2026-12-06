"""R78: trade-bans ledger, stage A re-run on the WTO quantitative-restrictions register exported by the author.
Counts only; no trade data. Definitions: results/revival/R78_TRADE_BANS_LEDGER_RERUN_PLAN.md"""
import json, re, collections, hashlib, csv, datetime, openpyxl
D = '/home/user/zdata/targets_ledger/z6_cpr_download_user/x/'
OUT = 'results/revival/'
wb = openpyxl.load_workbook(D + 'wto-qr-qrs.xlsx', read_only=True, data_only=True)
rows = list(wb.worksheets[0].iter_rows(values_only=True))
H = [str(x) for x in rows[0]]; recs = [dict(zip(H, r)) for r in rows[1:]]
def s(x): return '' if x is None or str(x) == 'None' else str(x)
EU = {'European Union', 'European Communities'}
TREATY = [('montreal', 'ozone and refrigerant gases'), ('basel', 'waste and scrap'), ('endangered species', 'wildlife'),
          ('cites', 'wildlife'), ('rotterdam', 'chemicals'), ('stockholm', 'chemicals'), ('minamata', 'mercury and asbestos')]
WASTE = ['2618', '2619', '2620', '2621', '271091', '271099', '300692', '3825', '3915', '4004', '4707', '5505', '6310',
         '7001', '7204', '7404', '7503', '7602', '7802', '7902', '8002', '854810', '8549']
def domain(desc, nonwto, lines):
    d = desc.lower(); n = nonwto.lower()
    if re.search(r'narcotic|psychotropic|precursor|weapon|explosive|firearm', d): return 'other'
    for k, v in TREATY:
        if k in n: return v
    def anyp(prefs): return any(l.startswith(p) for l in lines for p in prefs)
    if anyp(['280540', '2852', '2524', '6811', '6812', '6813']): return 'mercury and asbestos'
    if anyp(['2903', '38247', '3827']): return 'ozone and refrigerant gases'
    if anyp(WASTE): return 'waste and scrap'
    if anyp(['44']): return 'timber'
    if anyp(['4012', '6309']) or re.search(r'\bused\b|second-hand|second hand|secondhand|\bworn\b|retread|refurbish', d): return 'used goods'
    if anyp(['3923', '3924']) or re.search(r'plastic bag|single-use plastic|single use plastic', d): return 'plastics'
    if anyp(['28', '29', '38']): return 'chemicals'
    return 'other'
led = []
for r in recs:
    meas = [m.strip() for m in re.split(r'[,;]', s(r['Measures'])) if m.strip()]
    lines = [l.strip() for l in s(r['Tariff lines']).split(',') if re.fullmatch(r'\d{6,}', l.strip())]
    lines6 = sorted({l[:6] for l in lines})
    just = s(r['WTO justifications']); nonwto = s(r['Non-WTO commitments']); desc = s(r['General description'])
    dt = r['In force from']
    if isinstance(dt, str):
        try: dt = datetime.datetime.fromisoformat(dt)
        except Exception: dt = None
    proh = any(m in ('P', 'P-X') for m in meas)
    partial = (not proh) and any(m.startswith('CP') for m in meas)
    grounds = bool(re.search(r'XX:\(b\)|XX:\(g\)', just)) or any(k in nonwto.lower() for k, _ in TREATY)
    period_start = bool(dt) and dt.month == 10 and dt.day == 1 and dt.year % 2 == 0
    dom = domain(desc, nonwto, lines6)
    actor = 'European Union' if s(r['Reporting member']) in EU else s(r['Reporting member'])
    direction = 'export' if ('P-X' in meas and 'P' not in meas) else ('import' if 'P' in meas and 'P-X' not in meas else ('both' if proh else ''))
    flags = []
    if not proh: flags.append('partial' if partial else 'not a prohibition')
    if not grounds: flags.append('grounds')
    if not dt: flags.append('no date')
    elif not (2010 <= dt.year <= 2020): flags.append('outside 2010-2020')
    if period_start: flags.append('period start')
    if not lines6: flags.append('no six-digit code')
    if dom == 'other': flags.append('domain other')
    led.append(dict(qr=s(r['QR number']), actor=actor, notified_in=s(r['Notified in']), in_force=dt.date().isoformat() if dt else '',
                    end=s(r['End date'])[:10], measures=' '.join(meas), direction=direction, domain=dom, n_lines=len(lines6),
                    legal_basis=s(r['National legal basis'])[:120].replace('\n', ' '), description=desc[:120].replace('\n', ' '),
                    justification=just[:60], treaty=nonwto[:80], flags=';'.join(flags), counts=int(not flags)))
with open(OUT + 'r78_ban_ledger.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(led[0].keys())); w.writeheader(); w.writerows(led)
sha = hashlib.sha256(open(OUT + 'r78_ban_ledger.csv', 'rb').read()).hexdigest()
open(OUT + 'r78_ban_ledger.sha256', 'w').write(sha + '\n')
C = collections.Counter
cnt = [x for x in led if x['counts']]
def tab(xs, k): return dict(C(x[k] for x in xs).most_common())
proh = [x for x in led if 'not a prohibition' not in x['flags'] and 'partial' not in x['flags']]
excl = C()
for x in led:
    for fl in x['flags'].split(';'):
        if fl: excl[fl] += 1
years = C(x['in_force'][:4] for x in cnt)
inst = C((x['actor'], x['legal_basis']) for x in cnt)
relaxed = [x for x in led if set(x['flags'].split(';')) <= {'period start', ''} and x['flags']]
only_ps_or_window = [x for x in led if x['flags'] and set(x['flags'].split(';')) <= {'period start', 'outside 2010-2020'}]
res = dict(plan='results/revival/R78_TRADE_BANS_LEDGER_RERUN_PLAN.md', run_date='2026-12-06', ledger_sha256=sha,
           register_rows=len(led), reporting_members=len({x['actor'] for x in led}),
           prohibitions_P_or_PX=len(proh), conditional_only=sum('partial' in x['flags'] for x in led),
           exclusion_flag_counts_non_exclusive=dict(excl),
           prohibitions_by_domain_before_other_filters=tab(proh, 'domain'),
           counted=dict(total=len(cnt), actors=len({x['actor'] for x in cnt}), by_domain=tab(cnt, 'domain'), by_actor=tab(cnt, 'actor'),
                        by_direction=tab(cnt, 'direction'), by_year=dict(sorted(years.items())),
                        years_with_15_or_more=sum(v >= 15 for v in years.values()),
                        domains_with_30_or_more=sum(v >= 30 for v in C(x['domain'] for x in cnt).values()),
                        largest_instrument_share=(max(inst.values()) / len(cnt)) if cnt else None,
                        largest_instruments=[dict(actor=a, legal_basis=b, n=n) for (a, b), n in inst.most_common(8)]),
           not_part_of_bar=dict(would_count_if_period_start_dates_accepted=len(relaxed),
                                by_domain=tab(relaxed, 'domain'), actors=len({x['actor'] for x in relaxed}),
                                would_count_if_period_start_and_any_year=len(only_ps_or_window)))
c = res['counted']
res['bar_A'] = {'300 environmental bans': (c['total'], c['total'] >= 300), '60 actors': (c['actors'], c['actors'] >= 60),
                '4 domains with 30 or more': (c['domains_with_30_or_more'], c['domains_with_30_or_more'] >= 4),
                'no instrument above 25%': (c['largest_instrument_share'], bool(cnt) and c['largest_instrument_share'] <= 0.25),
                '8 years with 15 or more': (c['years_with_15_or_more'], c['years_with_15_or_more'] >= 8)}
json.dump(res, open(OUT + 'r78_ban_ledger.json', 'w'), indent=1)
print(json.dumps({k: res[k] for k in ['register_rows', 'reporting_members', 'prohibitions_P_or_PX', 'conditional_only',
      'exclusion_flag_counts_non_exclusive', 'prohibitions_by_domain_before_other_filters', 'bar_A', 'not_part_of_bar']}, indent=1))
print('counted by domain', c['by_domain']); print('by year', c['by_year']); print('by actor', c['by_actor']); print('direction', c['by_direction'])
