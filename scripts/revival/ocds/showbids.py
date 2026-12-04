import sys,json
k=0
for line in sys.stdin:
    r=json.loads(line); r=r.get('compiledRelease',r)
    b=r.get('bids')
    if isinstance(b,dict) and (b.get('details') or b.get('statistics')):
        k+=1
        if k in (5,50):
            print(json.dumps({'bids':b,'ntend':(r.get('tender')or{}).get('numberOfTenderers'),'tenderers':len((r.get('tender')or{}).get('tenderers')or[]),'lots':len((r.get('tender')or{}).get('lots')or[]),'pmd':(r.get('tender')or{}).get('procurementMethodDetails')},ensure_ascii=False)[:1500]); print('---')
    if k>50: break
