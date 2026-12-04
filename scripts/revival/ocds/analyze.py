import csv, collections, sys
D = '/home/user/zdata/ocds'
MINN = 200
LAST_FULL = 2025
# usable bidder-count series and full-year windows (data starts/ends mid-year are excluded)
WIN = {
 'DOM_DGCP': (2016, 2025), 'PRY_DNCP': (2013, 2025), 'ECU_SERCOP': (2015, 2025),
 'PER_OSCE': (2005, 2025), 'PER_OSCE_pre2014': (2005, 2013), 'GTM_Guatecompras': (2020, 2025), 'RWA_RPPA': (2017, 2025),
 'CAN_Quebec_SCT': (2009, 2025), 'CHL_ChileCompra_hist': (2013, 2021), 'CHL_ChileCompra_API': (2022, 2025),
 'GEO_SPA': (2011, 2018), 'XKX_PPRC': (2017, 2025), 'GBR_FTS': (2021, 2025), 'NGA_BPP': (2018, 2024),
 'PAN_DGCP': (2020, 2022),
}
rows = [r for r in csv.DictReader(open(D + '/ocds_country_year.csv')) if r['category'] == 'all']
S = collections.defaultdict(dict)
for r in rows:
    p = r['publisher']; y = int(r['year'])
    if p in WIN and WIN[p][0] <= y <= WIN[p][1] and int(r['n_with_bidcount']) >= MINN:
        S[p][y] = (float(r['sb_share']), int(r['n_with_bidcount']), float(r['mean_bidders']), r['noncompetitive_share'])
print('publisher | years | N(bidcount) | SB first3 | SB last3 | diff pp | own slope pp/yr')
def slope(pts):
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    return sum((x - mx) * (y - my) for x, y in pts) / sxx if sxx else float('nan')
for p, d in sorted(S.items()):
    ys = sorted(d)
    f3 = ys[:3]; l3 = ys[-3:]
    a = sum(d[y][0] * d[y][1] for y in f3) / sum(d[y][1] for y in f3)
    b = sum(d[y][0] * d[y][1] for y in l3) / sum(d[y][1] for y in l3)
    print(f"{p} | {ys[0]}-{ys[-1]} ({len(ys)}) | {sum(v[1] for v in d.values()):,} | {a*100:.1f} ({f3[0]}-{f3[-1]}) | {b*100:.1f} ({l3[0]}-{l3[-1]}) | {100*(b-a):+.1f} | {100*slope([(y, d[y][0]) for y in ys]):+.2f}")
def pooled(series, label, window=None):
    # within-series (FE) OLS slope of SB share (pp) on year; unweighted and equal-weight-per-series
    pts = []
    for p, d in series.items():
        ys = [y for y in d if (window is None or window[0] <= y <= window[1])]
        if len(ys) < 3: continue
        m = sum(d[y][0] for y in ys) / len(ys); my = sum(ys) / len(ys)
        pts += [(y - my, d[y][0] - m, p) for y in ys]
    b = sum(x * y for x, y, _ in pts) / sum(x * x for x, _, _ in pts)
    # cluster-robust-ish: jackknife over series
    ps = sorted({p for *_, p in pts}); jk = []
    for q in ps:
        sub = [(x, y) for x, y, p in pts if p != q]
        jk.append(sum(x * y for x, y in sub) / sum(x * x for x, _ in sub))
    mj = sum(jk) / len(jk); se = ((len(jk) - 1) / len(jk) * sum((j - mj) ** 2 for j in jk)) ** 0.5
    print(f"{label}: {100*b:+.3f} pp/yr (jackknife SE {100*se:.3f}; series={len(ps)}, obs={len(pts)}); leave-one-out range {100*min(jk):+.2f}..{100*max(jk):+.2f}")
print()
segs = dict(S)
# Peru: split at 2016 law/data change; Chile: two publishers already separate
pe = segs.pop('PER_OSCE')
segs['PER_OSCE_pre2014'] = {y: v for y, v in pe.items() if y <= 2013}
pooled(segs, 'Pooled within-series trend, all usable series (Peru only old-SEACE 2005-2013; post-2014 counts are not comparable)')
pooled({k: v for k, v in segs.items() if not k.startswith('PER')}, 'Excluding Peru')
pooled({k: v for k, v in S.items()}, 'Peru unsplit (break-contaminated)')
pooled(segs, 'Window 2012-2023 (EU comparison window)', (2012, 2023))
core = {k: v for k, v in segs.items() if k in ('DOM_DGCP', 'PRY_DNCP', 'ECU_SERCOP', 'GTM_Guatecompras', 'RWA_RPPA', 'CAN_Quebec_SCT', 'XKX_PPRC', 'PER_OSCE_pre2014', 'CHL_ChileCompra_hist', 'GEO_SPA')}
pooled(core, 'Core national series with >=6 full years, no known breaks inside window')

# ---- composition-adjusted: within publisher x procurementMethodDetails cells (competitive methods only)
print()
md = list(csv.DictReader(open(D + '/ocds_method_details_by_year.csv')))
cell = collections.defaultdict(dict)
for r in md:
    p = r['publisher']; y = int(r['year'])
    if p == 'PER_OSCE' and y > 2013: continue
    if p not in WIN or not (WIN[p][0] <= y <= WIN[p][1]): continue
    if r['procurementMethod'] not in ('open', 'selective'): continue
    n = int(r['n_with_bidcount'] or 0)
    if n < 100: continue
    cell[(p, r['procurementMethodDetails'])][y] = (float(r['sb_share']), n)
cell = {k: v for k, v in cell.items() if len(v) >= 4}
def fe_slope(series, weighted):
    num = den = 0.0
    for d in series.values():
        ys = list(d); w = [d[y][1] if weighted else 1 for y in ys]; W = sum(w)
        my = sum(wi * y for wi, y in zip(w, ys)) / W; ms = sum(wi * d[y][0] for wi, y in zip(w, ys)) / W
        for wi, y in zip(w, ys):
            num += wi * (y - my) * (d[y][0] - ms); den += wi * (y - my) ** 2
    return num / den if den else float('nan')
print('Composition-adjusted (within procedure-type) slopes, pp/yr:  unweighted | n-weighted | #procedure cells')
pubs = sorted({k[0] for k in cell})
for p in pubs:
    sub = {k: v for k, v in cell.items() if k[0] == p}
    print(f"  {p}: {100*fe_slope(sub, False):+.2f} | {100*fe_slope(sub, True):+.2f} | {len(sub)}")
print(f"  POOLED all: {100*fe_slope(cell, False):+.3f} | {100*fe_slope(cell, True):+.3f} | {len(cell)}")
# equal weight per publisher: mean of publisher slopes
ps = [fe_slope({k: v for k, v in cell.items() if k[0] == p}, True) for p in pubs]
print(f"  Mean of publisher n-weighted slopes (equal weight per publisher): {100*sum(ps)/len(ps):+.3f}; median {100*sorted(ps)[len(ps)//2]:+.3f}; #neg={sum(x<0 for x in ps)}/{len(ps)}")
