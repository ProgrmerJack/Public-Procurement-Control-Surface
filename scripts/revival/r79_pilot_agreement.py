"""R79 pilot: agreement between coder A and coder B on the double-coded laws; pilot bars P1-P5.
Plan: results/revival/R79_CLIMATE_LAW_BINDINGNESS_PLAN.md"""
import csv, json, collections
N='research_notes/Climate law bindingness pilot/'
A={r['n']:r for r in csv.DictReader(open(N+'coderA_codes.csv'))}
B={r['n']:r for r in csv.DictReader(open(N+'coderB_codes.csv'))}
S={r['n']:r for r in csv.DictReader(open(N+'sample_30.csv'))}
L=['L1_instrument','L2_obligation','L3_number','L4_deadline','L5_responsible_body','L6_consequence']
def norm(v):
    v=(v or '').strip().lower()
    if v.startswith('not ') or v in ('', 'n/a', 'na'): return 'blank'  # 'not retrieved' / 'not coded' are not codes
    return 'yes' if v.startswith('yes') else 'no' if v == 'no' or v.startswith('no ') or v.startswith('no;') or v.startswith('no,') or v.startswith('no(') else 'cannot tell' if v.startswith('cannot') else 'blank'
both=[n for n in B if n in A and norm(A[n][L[0]])!='blank' and norm(B[n][L[0]])!='blank' and B[n].get('is_the_sampled_law','yes').strip().lower().startswith('y')]
def kappa(xs,ys):
    n=len(xs); po=sum(x==y for x,y in zip(xs,ys))/n
    ca,cb=collections.Counter(xs),collections.Counter(ys); pe=sum(ca[k]*cb.get(k,0) for k in ca)/n/n
    return po,(None if pe==1 else (po-pe)/(1-pe))
res={'double_coded':sorted(both,key=int),'n_double_coded':len(both),'layers':{}}
for l in L:
    xs=[norm(A[n][l]) for n in both]; ys=[norm(B[n][l]) for n in both]
    po,k=kappa(xs,ys)
    res['layers'][l]={'raw_agreement':round(po,3),'kappa':None if k is None else round(k,3),
        'disagreements':[{'n':n,'country':S[n]['country'],'A':norm(A[n][l]),'B':norm(B[n][l])} for n in both if norm(A[n][l])!=norm(B[n][l])],
        'A_counts':dict(collections.Counter(xs)),'B_counts':dict(collections.Counter(ys))}
def subtype(v): return (v or '').split('(')[0].strip().lower()
xs=[subtype(A[n]['instrument_type']) for n in both]; ys=[subtype(B[n]['instrument_type']) for n in both]
res['instrument_type']={'raw_agreement':round(sum(x==y for x,y in zip(xs,ys))/len(both),3),'pairs':[(n,x,y) for n,x,y in zip(both,xs,ys) if x!=y]}
xs=[norm(A[n]['L6_subcode'])[:2] for n in both]; ys=[norm(B[n]['L6_subcode'])[:2] for n in both]
res['L6_subcode']={'raw_agreement':round(sum(x==y for x,y in zip(xs,ys))/len(both),3),'pairs':[(n,x,y) for n,x,y in zip(both,xs,ys) if x!=y]}
eng=[n for n in both if S[n]['language']=='English']; oth=[n for n in both if n not in eng]
def agr(ns,l): return None if not ns else round(sum(norm(A[n][l])==norm(B[n][l]) for n in ns)/len(ns),3)
res['by_language']={'english_n':len(eng),'other_n':len(oth),**{l:{'english':agr(eng,l),'other':agr(oth,l)} for l in ['L2_obligation','L3_number','L6_consequence']}}
# coder A, all coded laws
codedA=[n for n in A if norm(A[n][L[0]])!='blank']
res['coderA_all']={'coded':len(codedA),'non_english_coded':sum(S[n]['language']!='English' for n in codedA),
    'all_layers_yes_or_no':sum(all(norm(A[n][l]) in ('yes','no') for l in L) for n in codedA),
    'counts':{l:dict(collections.Counter(norm(A[n][l]) for n in codedA)) for l in L}}
res['framework_flag_check']=[{'n':n,'country':S[n]['country'],'flag':S[n]['framework_flag'],'A_type':A[n]['instrument_type'][:50] if n in A else None,'B_type':B[n]['instrument_type'][:50] if n in B else None} for n in S if S[n]['framework_flag']]
json.dump(res,open('results/revival/r79_pilot_agreement.json','w'),indent=1)
print(json.dumps({k:res[k] for k in ['n_double_coded','by_language','coderA_all','framework_flag_check','instrument_type','L6_subcode']},indent=1)[:2600])
for l in L: print(l,res['layers'][l]['raw_agreement'],res['layers'][l]['kappa'],res['layers'][l]['disagreements'])
