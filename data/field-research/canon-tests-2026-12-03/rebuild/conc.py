"""Part 1 (end): 'the field grew' versus 'concentration fell', at a fixed number of sampled citations (2026-12-03).

A citation = one distinct (citing item, cited keyed person) pair; items with >= 10 keyed people (as canon_table.py).
Per window and resample, items are first drawn without replacement in equal numbers per stratum across the
compared windows (as in canon_table.py: 76 theses per country pooled; 76 US, 76 GB, 112 CA; 740 panel articles
per decade; 18 per panel journal per decade), because the number of items behind a citation sample changes its
diversity. Then M citations are drawn without replacement from those items:
  th_pooled   : M/3 from each of US, GB, CA theses of the window
  th_<cc>     : M from one country's theses
  thband_<b>  : M from theses in one match-rate band (countries pooled; 60, 87, 117 theses per window)
  ar_uniform  : M uniformly from the 18 panel journals' citations (decade)
  ar_journal  : M/18 from each panel journal (equal journal weight)
Measures on the sample: distinct = distinct people; top1pct = share of the M citations going to the top 1% of the
distinct people in the sample (ceil); top50 = share to the 50 most cited in the sample; gini = Gini over the
people in the sample; singles = share of the distinct people cited once. 200 resamples; mean and 2.5/97.5 pct.
Output: concentration.csv
"""
import sys, csv, collections, numpy as np, duckdb
from pathlib import Path
OUT = Path(__file__).resolve().parent
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
db.execute(f"create table h as select * from '{OUT}/hits.parquet' where item in (select item from '{OUT}/hits.parquet' group by 1 having count(*)>=10)")
PANEL = [l.split('[', 1)[1] for l in open(OUT / 'canon-designs.txt') if l.startswith('article panel')][0]
PANEL = eval('[' + PANEL)
pid = {}
def P(p): return pid.setdefault(p, len(pid))
TW = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025))
pools = collections.defaultdict(lambda: collections.defaultdict(list))   # (design, window) -> stratum -> [item person arrays]
for item, kind, y, g, mr, ps in db.execute("select item, kind, year, grp, mrate, list(person) from h group by all").fetchall():
    a = np.array([P(p) for p in ps], dtype=np.int32)
    if kind == 'thesis':
        w = next(f'{a_}-{str(b)[2:]}' for a_, b in TW if a_ <= y <= b)
        pools[('th_pooled', w)][g].append(a); pools[(f'th_{g}', w)]['all'].append(a)
        if mr is not None: pools[('thband_' + ('<0.6' if mr < 0.6 else '0.6-0.8' if mr < 0.8 else '>=0.8'), w)]['all'].append(a)
    elif y <= 2019 and g in PANEL:
        w = f'{y // 10 * 10}s'
        pools[('ar_uniform', w)]['all'].append(a); pools[('ar_journal', w)][g].append(a)
NI = {}   # items per stratum: smallest stratum over the windows of the design
for (design, w), st in pools.items():
    NI[design] = min(NI.get(design, 10 ** 9), min(len(v) for v in st.values()))

def gini(c):
    c = np.sort(c); n = len(c); return (2 * np.arange(1, n + 1) - n - 1) @ c / (n * c.sum())

W = csv.writer(open(OUT / 'concentration.csv', 'w', newline=''))
W.writerow('design window items_per_stratum M metric mean lo hi'.split())
for (design, w), st in sorted(pools.items()):
    for M in (1000, 4000):
        q = M // len(st); res = collections.defaultdict(list); short = False
        for r in range(REPS):
            rng = np.random.default_rng(r); parts = []
            for v in st.values():
                c_ = np.concatenate([v[j] for j in rng.choice(len(v), NI[design], replace=False)])
                if len(c_) < q: short = True; break
                parts.append(rng.choice(c_, q, replace=False))
            if short: break
            s = np.concatenate(parts)
            _, c = np.unique(s, return_counts=True); c = np.sort(c)[::-1]; m = len(s)
            res['distinct'].append(len(c)); res['distinct_per_1000'].append(len(c) * 1000 / m)
            res['top1pct'].append(c[:int(np.ceil(0.01 * len(c)))].sum() / m); res['top50'].append(c[:50].sum() / m)
            res['gini'].append(gini(c)); res['singles'].append((c == 1).mean())
        if short: print('skip (too few citations)', design, w, M); continue
        for k, v in res.items():
            v = np.array(v); W.writerow([design, w, NI[design], q * len(st), k, round(v.mean(), 4), round(np.percentile(v, 2.5), 4), round(np.percentile(v, 97.5), 4)])
        print(design, w, M, round(np.mean(res['distinct_per_1000']), 1), round(np.mean(res['top1pct']), 4), flush=True)
