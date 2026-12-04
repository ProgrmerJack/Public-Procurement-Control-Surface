# usage: curl ... | gunzip | head -n N | python3 -I profile.py
import sys,json,collections
c=collections.Counter(); PMD=collections.Counter(); CODES=collections.Counter(); n=0; meth=collections.Counter(); cat=collections.Counter(); schemes=collections.Counter(); ntv=collections.Counter(); st=collections.Counter()
for line in sys.stdin:
    try: r=json.loads(line)
    except Exception: continue
    n+=1
    if 'compiledRelease' in r: r=r['compiledRelease']
    t=r.get('tender') or {}
    if 'numberOfTenderers' in t: c['tender.numberOfTenderers']+=1; ntv[min(int(t['numberOfTenderers']) if str(t['numberOfTenderers']).isdigit() else -1,5)]+=1
    if t.get('tenderers'): c['tender.tenderers']+=1
    b=r.get('bids') or {}
    if isinstance(b,dict):
        if b.get('statistics'): c['bids.statistics']+=1; [c.__setitem__('bstat:'+str(s.get('measure')),c['bstat:'+str(s.get('measure'))]+1) for s in b['statistics'][:10]]
        if b.get('details'): c['bids.details']+=1
    if r.get('awards'): c['awards']+=1
    if any(a.get('date') for a in r.get('awards') or []): c['awards.date']+=1
    if t.get('datePublished') or (t.get('tenderPeriod') or {}).get('startDate'): c['tender.date']+=1
    meth[t.get('procurementMethod')]+=1; PMD[str(t.get('procurementMethodDetails'))[:40]]+=1; CODES[str((((t.get('items') or [{}])[0]).get('classification') or {}).get('id'))[:10]]+=1; cat[t.get('mainProcurementCategory')]+=1; st[t.get('status')]+=1
    for it in (t.get('items') or [])[:1]:
        schemes[(it.get('classification') or {}).get('scheme')]+=1
pmd=collections.Counter()
print("n",n); print(dict(c)); print('ntenderers',dict(ntv)); print('method',meth.most_common(6)); print('cat',cat.most_common(6)); print('status',st.most_common(6)); print('scheme',schemes.most_common(4))
print('pmd',PMD.most_common(8)); print('codes',CODES.most_common(5))
