import re,sys,html,glob,os,csv
d=sys.argv[1]
rows=[]
for f in sorted(glob.glob(os.path.join(d,'pub_*.html')),key=lambda x:int(re.findall(r'\d+',os.path.basename(x))[0])):
    pid=re.findall(r'\d+',os.path.basename(f))[0]
    t=open(f,encoding='utf-8').read()
    t2=re.sub(r'<script.*?</script>','',t,flags=re.S); t2=re.sub(r'<style.*?</style>','',t2,flags=re.S)
    s=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t2)))
    title=s.split('|')[0].strip()
    dr=re.search(r'aria-label="Information about the data date range"> (.*?) Update frequency',s)
    dr=dr.group(1) if dr else ''
    def cnt(lbl):
        m=re.search(lbl+r': ([\d,]+)',s); return m.group(1).replace(',','') if m else ''
    jl=re.findall(r'download\?name=([^"&]+\.jsonl\.gz)',t)
    years=sorted({x.split('.')[0] for x in jl if x[:4].isdigit()})
    # sizes of JSON section
    js=re.search(r'JSON Each contracting process(.*?)(Excel Each|CSV Each|Do you have)',s)
    sizes=js.group(1) if js else ''
    m=re.search(r'All time ([\d,\.]+ [KMG]B)',sizes); allsz=m.group(1) if m else ''
    bids='bids' in s.lower() or 'Bid statistics' in s
    rows.append(dict(id=pid,title=title,date_range=dr,tenders=cnt('Count of tenders'),tenderers=cnt('Count of tenderers'),awards=cnt('Count of awards'),bids_mention=int(bids),years=';'.join(years),all_json=allsz))
w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]));w.writeheader();[w.writerow(r) for r in rows]
