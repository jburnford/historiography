"""Markdown tables for README.md from canon-*.npz (canon_table.py) and concentration.csv (conc.py).
Differences are taken resample by resample; intervals are 2.5-97.5 percentiles over the 200 resamples."""
import numpy as np, csv, collections
from pathlib import Path
OUT = Path(__file__).resolve().parent
KS = [25, 100, 400]; MET = ['reach', 'mean', 'share']
def load(tag):
    z = np.load(OUT / f'canon-{tag}.npz'); return z['res'], list(z['wins'])
def fmt(v, m):
    s = 1 if m == 'mean' else 100; d = 2 if m == 'mean' else 1
    return f"{v.mean() * s:.{d}f} [{np.percentile(v, 2.5) * s:.{d}f}, {np.percentile(v, 97.5) * s:.{d}f}]"
def own(tag, K=100, m='share'):
    r, w = load(tag); k = KS.index(K); mi = MET.index(m)
    return w, [r[:, i, i, k, mi] for i in range(len(w))]

print('## A. Own-window held-out canon (top 100), mean [95% interval]; share/reach in %, mean in people per item\n')
rows = [('Theses pooled, equal n per country', 'th_pooled_P90'), ('Theses US', 'th_country_US_P30'), ('Theses GB', 'th_country_GB_P30'),
        ('Theses CA (outside Quebec)', 'th_country_CA_P30'), ('Theses match rate <0.6', 'th_band_<0.6_P30'),
        ('Theses match rate 0.6-0.8', 'th_band_0.6-0.8_P30'), ('Theses match rate >=0.8', 'th_band_>=0.8_P30'),
        ('Articles, panel, equal n', 'ar_equal_P30'), ('Articles, panel, equal n', 'ar_equal_P90'), ('Articles, panel, equal n', 'ar_equal_P400'),
        ('Articles, panel, equal journal weight', 'ar_journal_P90')]
for mode in ('full', 'D10', 'D25'):
    for m in MET:
        print(f'\n### {mode}, {m}\n')
        hdr = None
        for lab, base in rows:
            tag = f'{base}_{mode}'
            if not (OUT / f'canon-{tag}.npz').exists(): continue
            w, vals = own(tag, 100, m)
            if hdr != tuple(w):
                hdr = tuple(w); print('| set | P | ' + ' | '.join(w) + ' |'); print('|---|---|' + '---|' * len(w))
            print(f"| {lab} | {base.split('_P')[1]} | " + ' | '.join(fmt(v, m) for v in vals) + ' |')

print('\n## B. Contrasts (later minus earlier, own-window held-out, top 100), percentage points / people per item\n')
print('| set | mode | contrast | share | reach | mean |\n|---|---|---|---|---|---|')
CON = {'th': [('2000-04', '2010-14'), ('2010-14', '2015-19'), ('2010-14', '2020-25')], 'ar': [('1960s', '2000s'), ('1990s', '2000s'), ('2000s', '2010s')]}
for lab, base in rows:
    for mode in ('full', 'D10', 'D25'):
        tag = f'{base}_{mode}'
        if not (OUT / f'canon-{tag}.npz').exists(): continue
        r, w = load(tag); k = KS.index(100)
        for a, b in CON[base[:2]]:
            if a not in w or b not in w: continue
            ia, ib = w.index(a), w.index(b)
            cells = []
            for m in ('share', 'reach', 'mean'):
                mi = MET.index(m); d = r[:, ib, ib, k, mi] - r[:, ia, ia, k, mi]
                cells.append(fmt(d, m) + (' *' if (np.percentile(d, 2.5) > 0 or np.percentile(d, 97.5) < 0) else ''))
            print(f"| {lab} P{base.split('_P')[1]} | {mode} | {a} -> {b} | " + ' | '.join(cells) + ' |')

print('\n## C. Top 25 / 100 / 400, own-window held-out share (%)\n')
print('| set | mode | K | ' + 'windows |\n|---|---|---|---|')
for lab, base in [('Theses pooled', 'th_pooled_P90'), ('Articles equal n', 'ar_equal_P90')]:
    for mode in ('full', 'D10', 'D25'):
        tag = f'{base}_{mode}'
        if not (OUT / f'canon-{tag}.npz').exists(): continue
        for K in KS:
            w, vals = own(tag, K, 'share')
            print(f'| {lab} P90 | {mode} | {K} | ' + '; '.join(f'{x}: {fmt(v, "share")}' for x, v in zip(w, vals)) + ' |')

print('\n## D. Time-symmetric: list picked in row window (held-out pick of P items), share (%) measured in column window\n')
for lab, tag in [('Theses pooled P90 full', 'th_pooled_P90_full'), ('Theses pooled P90 D25', 'th_pooled_P90_D25'),
                 ('Theses pooled P90 D10', 'th_pooled_P90_D10'), ('Articles equal n P90 D10', 'ar_equal_P90_D10'), ('Articles equal n P90 full', 'ar_equal_P90_full')]:
    r, w = load(tag); k = KS.index(100); mi = MET.index('share')
    print(f'\n{lab}\n\n| picked in | ' + ' | '.join(w) + ' |\n|---|' + '---|' * len(w))
    for a in range(len(w)):
        print(f'| {w[a]} | ' + ' | '.join(('**' if a == b else '') + fmt(r[:, a, b, k, mi], 'share') + ('**' if a == b else '') for b in range(len(w))) + ' |')

print('\n## E. Articles heavier than theses at equal depth and pick size (top 100, share %, own window held out)\n')
print('| depth, P | thesis windows | article windows | articles minus theses |\n|---|---|---|---|')
for mode in ('full', 'D10', 'D25'):
    for P, th in ((90, 'th_pooled_P90'), (30, None)):
        ths = [f'{th}_{mode}'] if th else [f'th_country_{c}_P30_{mode}' for c in ('US', 'GB', 'CA')]
        at = f'ar_equal_P{P}_{mode}'
        if not (OUT / f'canon-{at}.npz').exists(): continue
        for twin, awin in ((['2000-04', '2005-09'], '2000s'), (['2010-14', '2015-19'], '2010s')):
            tv = []
            for t in ths:
                w, vals = own(t, 100, 'share'); tv.append(np.mean([vals[w.index(x)] for x in twin], 0))
            tv = np.mean(tv, 0); w, av = own(at, 100, 'share'); av = av[w.index(awin)]
            lab = 'pooled' if th else 'mean of US, GB, CA'
            print(f'| {mode}, P{P} ({lab}) | {"+".join(twin)}: {fmt(tv, "share")} | {awin}: {fmt(av, "share")} | {fmt(av - tv, "share")} |')

print('\n## F. Field size versus concentration at a fixed number of sampled citations (concentration.csv)\n')
c = collections.defaultdict(dict)
for x in csv.DictReader(open(OUT / 'concentration.csv')):
    c[(x['design'], x['M'], x['metric'])][x['window']] = f"{float(x['mean']):.{1 if 'distinct' in x['metric'] else 3}f} [{float(x['lo']):.{1 if 'distinct' in x['metric'] else 3}f}, {float(x['hi']):.{1 if 'distinct' in x['metric'] else 3}f}]"
for d in ('th_pooled', 'th_US', 'th_GB', 'th_CA', 'thband_<0.6', 'thband_0.6-0.8', 'thband_>=0.8', 'ar_uniform', 'ar_journal'):
    for M in sorted({k[1] for k in c if k[0] == d}, key=int):
        for m in ('distinct', 'top1pct', 'top50', 'gini', 'singles'):
            if (d, M, m) in c:
                v = c[(d, M, m)]; print(f'| {d} | M={M} | {m} | ' + ' | '.join(f'{k}: {s}' for k, s in sorted(v.items())) + ' |')
