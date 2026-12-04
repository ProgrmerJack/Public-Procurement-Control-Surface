from pypdf import PdfReader
import re, sys, collections, csv
D=lambda s: ''.join(chr(ord(c)+29) if (ord(c)<=93 and c not in ' \n') else c for c in s)
r=PdfReader(sys.argv[1]); rows={}
pat=re.compile(r'(?<![\d.])(\d{1,4}) {1,3}\n?\s*([A-Z][A-Za-z\-\' \n]{2,30}?) {2,}\n?([A-Z][A-Za-z\-\'\. \n]{1,40}?) {2,}\n?([^\n]{2,60}?) {2,}S\.A\.')
for p in r.pages[8:]:
    t=D(p.extract_text() or '')
    for m in pat.finditer(t):
        i=int(m.group(1)); g=[re.sub(r'\s+',' ',x).strip() for x in m.groups()[1:]]
        rows.setdefault(i,g)
ids=set(rows); mx=max(ids); miss=sorted(set(range(1,mx+1))-ids)
print('rows',len(rows),'max',mx,'missing',len(miss),miss[:30])
key=lambda s: re.sub(r'[^A-Z]','',s.upper())
c=collections.Counter((key(a),key(b),key(m)) for a,b,m in rows.values())
print('comuni',len(c)); print(collections.Counter(k[0] for k in c).most_common())
w=csv.writer(open(sys.argv[2],'w')); w.writerow(['region','province','comune_key','n_canteens'])
for k,v in sorted(c.items()): w.writerow([*k,v])
