import json, glob, os, collections, csv, sys
D = '/home/user/zdata/ocds'
PUB = {
 '22': ('DOM_DGCP', 'DOM'), '63': ('PRY_DNCP', 'PRY'), '110': ('ECU_SERCOP', 'ECU'), '135': ('PER_OSCE', 'PER'),
 '142': ('GTM_Guatecompras', 'GTM'), '145': ('RWA_RPPA', 'RWA'), '79': ('CAN_Quebec_SCT', 'CAN'), '120': ('PAN_DGCP', 'PAN'),
 '3': ('ZMB_ZPPA', 'ZMB'), '85': ('GHA_PPA', 'GHA'), '64': ('NGA_BPP', 'NGA'), '10': ('CHL_ChileCompra_hist', 'CHL'),
 '144': ('CHL_ChileCompra_API', 'CHL'), '24': ('GEO_SPA', 'GEO'), '41': ('GBR_FTS', 'GBR'), '130': ('UGA_PPDA', 'UGA'),
 '19': ('AUS_AusTender', 'AUS'), '147': ('KEN_PPRA', 'KEN'), '115': ('XKX_PPRC', 'XKX')}
A = collections.defaultdict(lambda: [0]*9); C = collections.defaultdict(lambda: [0, 0]); P = collections.defaultdict(lambda: [0,0,0,0]); meta = collections.defaultdict(collections.Counter)
for f in glob.glob(D + '/parts/*.json'):
    pid = os.path.basename(f).split('_')[0]
    d = json.load(open(f))
    meta[pid]['lines'] += d['lines']; meta[pid]['bad'] += d['bad']
    for k, v in d['yearsrc'].items(): meta[pid]['ys_' + k] += v
    d['A'] = [x for x in d['A'] if 2000 <= x[0] <= 2026]; d['C'] = [x for x in d['C'] if 2000 <= x[0] <= 2026]; d['P'] = [x for x in d['P'] if 2000 <= x[0] <= 2026]
    for row in d['A']:
        v = A[(pid, row[0], row[1])]
        for i in range(9): v[i] += row[2 + i]
    for row in d['C']:
        w = C[(pid, row[0], row[1], row[2])]; w[0] += row[3]; w[1] += row[4]
    for row in d['P']:
        pv = P[(pid, row[0], row[1], row[2])]
        for i in range(4): pv[i] += row[3 + i]
with open(D + '/ocds_country_year.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['publisher', 'pub_id', 'country_iso3', 'year', 'category', 'n_with_bidcount', 'n_single', 'sb_share', 'mean_bidders', 'noncompetitive_share', 'n_total', 'n_with_method', 'n_noncompetitive', 'n_competitive'])
    for (pid, y, c), v in sorted(A.items(), key=lambda x: (PUB[x[0][0]][0], x[0][1], x[0][2])):
        n_total, n_meth, n_nc, n_comp, n_bid, n_sing, s_b = v[:7]
        w.writerow([PUB[pid][0], pid, PUB[pid][1], y, c, n_bid, n_sing, round(n_sing / n_bid, 4) if n_bid else '', round(s_b / n_bid, 3) if n_bid else '',
                    round(n_nc / n_meth, 4) if n_meth else '', n_total, n_meth, n_nc, n_comp])
with open(D + '/ocds_country_year_code.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['publisher', 'pub_id', 'country', 'year', 'scheme', 'code2', 'n', 'n_single', 'sb_share'])
    for (pid, y, s, c2), v in sorted(C.items(), key=lambda x: (PUB[x[0][0]][0], x[0][1], x[0][2], x[0][3])):
        w.writerow([PUB[pid][0], pid, PUB[pid][1], y, s, c2, v[0], v[1], round(v[1] / v[0], 4) if v[0] else ''])
with open(D + '/ocds_method_details_by_year.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['publisher', 'pub_id', 'year', 'procurementMethod', 'procurementMethodDetails', 'n_awarded', 'n_with_bidcount', 'sb_share', 'mean_bidders_capped100'])
    for (pid, y, m, pmd), v in sorted(P.items(), key=lambda x: (PUB[x[0][0]][0], x[0][1], -x[1][0])):
        w.writerow([PUB[pid][0], pid, y, m, pmd, v[0], v[1], round(v[2]/v[1],4) if v[1] else '', round(v[3]/v[1],3) if v[1] else ''])
json.dump({PUB[k][0]: v for k, v in meta.items()}, open(D + '/ocds_processing_meta.json', 'w'), indent=1)
print('ok', len(A), len(C))
