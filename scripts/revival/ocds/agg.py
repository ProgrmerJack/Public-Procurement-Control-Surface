# usage: gunzip -c FILE | python3 -I agg.py <bidsource> <out.json>
# bidsource: ntend | tenderers | bidstat | biddetails | none
import sys, json, collections, re
src, out = sys.argv[1], sys.argv[2]
CAT = {'goods':'goods','works':'works','services':'services','product':'goods','work':'works','service':'services','consultService':'services','consultingServices':'services'}
BAD_AWARD = {'cancelled','unsuccessful','pending'}
# key -> [n_total, n_with_method, n_noncomp, n_comp, n_bid, n_single, sum_bidders, n_bid_noncomp, n_single_noncomp]
A = collections.defaultdict(lambda: [0]*9)
C = collections.defaultdict(lambda: [0,0])       # (year, scheme, code2) -> [n_bid, n_single] (competitive)
P = collections.defaultdict(lambda: [0,0,0,0])    # (year, method, pmd) -> [n_awarded, n_bid, n_single, sum_bidders_capped]
YS = collections.Counter()
nl = 0; bad = 0
def yr(d):
    if isinstance(d, str) and len(d) >= 4 and d[:4].isdigit(): return int(d[:4])
    return None
def toint(x):
    try:
        if isinstance(x, dict): x = x.get('$numberLong', x.get('$numberInt'))
        return int(float(x))
    except Exception: return None
def code2(cl):
    if not isinstance(cl, dict): return None, None
    sch = str(cl.get('scheme') or '').strip(); cid = re.sub(r'\D', '', str(cl.get('id') or ''))
    s = sch.upper()
    if s.startswith('CPV'):
        if len(cid) >= 8: return 'CPV', cid[:2]
    elif s in ('UNSPSC', 'CUBSO', 'CATALOGONIVEL5DNCP'):
        if len(cid) >= 6 and 10 <= int(cid[:2]) <= 95:
            return ('UNSPSC' if s == 'UNSPSC' else 'UNSPSC(' + sch + ')'), cid[:2]
    elif s == 'CPC':
        if len(cid) >= 2: return 'CPC', cid[:2]
    return None, None
for line in sys.stdin:
    nl += 1
    try: r = json.loads(line)
    except Exception: bad += 1; continue
    if 'compiledRelease' in r: r = r['compiledRelease']
    t = r.get('tender') or {}
    if not isinstance(t, dict): t = {}
    awards = [a for a in (r.get('awards') or r.get('award') or []) if isinstance(a, dict) and a.get('status') not in BAD_AWARD]
    if not awards: continue
    ys = [yr(a.get('date')) for a in awards if yr(a.get('date'))]
    if ys: y = min(ys); YS['award'] += 1
    else:
        ys = [yr(c.get('dateSigned')) for c in (r.get('contracts') or []) if isinstance(c, dict) and yr(c.get('dateSigned'))]
        if ys: y = min(ys); YS['contract'] += 1
        else:
            y = yr(t.get('datePublished')) or yr((t.get('tenderPeriod') or {}).get('startDate')) or yr(t.get('date'))
            if y: YS['tender'] += 1
            else: y = yr(r.get('date')); YS['release'] += 1
    if not y: continue
    meth = t.get('procurementMethod')
    cat = CAT.get(t.get('mainProcurementCategory'), 'unknown')
    noncomp = meth in ('limited', 'direct')
    comp = meth in ('open', 'selective')
    nb = None
    if src == 'ntend':
        nb = toint(t.get('numberOfTenderers')) if 'numberOfTenderers' in t else None
    elif src == 'tenderers':
        tl = t.get('tenderers')
        if isinstance(tl, list) and tl:
            nb = len({(x.get('id') or x.get('name')) for x in tl if isinstance(x, dict)})
    elif src == 'bidstat':
        b = r.get('bids') or {}
        st = b.get('statistics') if isinstance(b, dict) else None
        if st:
            vals = [toint(s.get('value')) for s in st if isinstance(s, dict) and s.get('measure') == 'bids' and toint(s.get('value')) is not None]
            tot = [toint(s.get('value')) for s in st if isinstance(s, dict) and s.get('measure') == 'bids' and not s.get('relatedLot') and toint(s.get('value')) is not None]
            if tot: nb = max(tot)
            elif vals: nb = max(vals)
    elif src == 'biddetails':
        b = r.get('bids') or {}
        d = b.get('details') if isinstance(b, dict) else None
        if d: nb = len([x for x in d if isinstance(x, dict) and x.get('status') not in ('withdrawn', 'disqualified')]) or None
    hasb = nb is not None and nb >= 1
    sch, c2 = None, None
    for it in (t.get('items') or []):
        if isinstance(it, dict):
            sch, c2 = code2(it.get('classification'))
            if sch: break
    if not sch:
        sch, c2 = code2(t.get('classification'))
    if not sch:
        for a in awards:
            for it in (a.get('items') or []):
                if isinstance(it, dict):
                    sch, c2 = code2(it.get('classification'))
                    if sch: break
            if sch: break
    nbc = min(nb, 100) if hasb else 0
    pv = P[(y, str(meth), str(t.get('procurementMethodDetails'))[:60])]
    pv[0] += 1
    if hasb: pv[1] += 1; pv[2] += (nb == 1); pv[3] += nbc
    for c in (cat, 'all'):
        v = A[(y, c)]
        v[0] += 1
        if meth: v[1] += 1
        if noncomp: v[2] += 1
        if comp:
            v[3] += 1
            if hasb:
                v[4] += 1; v[5] += (nb == 1); v[6] += nbc
        elif noncomp and hasb:
            v[7] += 1; v[8] += (nb == 1)
    if comp and hasb and sch:
        w = C[(y, sch, c2)]; w[0] += 1; w[1] += (nb == 1)
json.dump({'lines': nl, 'bad': bad, 'yearsrc': YS,
           'A': [[k[0], k[1]] + v for k, v in A.items()],
           'C': [[k[0], k[1], k[2]] + v for k, v in C.items()],
           'P': [[k[0], k[1], k[2]] + v for k, v in P.items()]}, open(out, 'w'))
