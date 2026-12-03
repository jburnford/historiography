"""Travel of named people (2026-12-03). Reach = share of usable theses (>= 10 keyed people) citing >= 1 work
authored by any key in the person's key set, by country and window (2010-14, 2015-19, 2020-25) and over 2010-25.
Interval: 2.5-97.5 percentiles over 200 bootstrap resamples of the cell's theses. Also a depth-matched version
(theses with >= 25 people, each cut to 25 random people, 200 draws): the D25 reach is the mean over draws, with
draw-and-bootstrap interval. Key sets were fixed by hand from names-candidates.csv (see README).
Writes names-reach.csv."""
import csv
from pathlib import Path
import duckdb
import numpy as np

OUT = Path(__file__).resolve().parent
GR = ['US', 'GB', 'CA_EN', 'QC', 'BR', 'FR', 'DE']
KEYS = {}   # filled below
exec(open(OUT / 'names_keys.py').read())
rng = np.random.default_rng(20261203)
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
th = db.execute(f"""select key, grp, case when year<=2014 then '2010-14' when year<=2019 then '2015-19' else '2020-25' end, n_people
   from '{OUT}/theses.parquet' where n_people>=10 and grp in ({','.join(repr(g) for g in GR)}) order by key""").fetchall()
ti = {k: i for i, (k, *_) in enumerate(th)}
grp = np.array([g for _, g, _, _ in th]); win = np.array([w for _, _, w, _ in th]); npl = np.array([n for *_, n in th])
allkeys = sorted({k for v in KEYS.values() for k in v})
db.execute("create table ks(k varchar)"); db.executemany("insert into ks values (?)", [(k,) for k in allkeys])
hits = db.execute(f"select item, person from '{OUT}/hits.parquet' where person in (select k from ks)").fetchall()
# full per-thesis people arrays only needed for D25: draw 25 of n_people; P(person kept) handled by exact draw
# of positions: a thesis citing m of the set's keys (as distinct people) keeps >=1 of them in a 25-draw with
# prob 1 - C(n-m,25)/C(n,25). We use that probability directly (exact expectation over draws).
pk = {}
for it, p in hits:
    if it in ti:
        pk.setdefault(it, set()).add(p)
rows = []
for name, keys in KEYS.items():
    ks = set(keys)
    m = np.zeros(len(th), int)
    for it, ps in pk.items():
        m[ti[it]] = len(ps & ks)
    cited = m > 0
    # D25 keep probability
    from math import comb
    p25 = np.array([0.0 if (n < 25 or mm == 0) else 1 - comb(n - mm, 25) / comb(n, 25) for n, mm in zip(npl, m)])
    for g in GR:
        for w in ['2010-14', '2015-19', '2020-25', '2010-25']:
            sel = (grp == g) & ((win == w) if w != '2010-25' else True)
            idx = np.where(sel)[0]
            if len(idx) == 0:
                continue
            x = cited[idx].astype(float)
            bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(200)]
            idx25 = idx[npl[idx] >= 25]
            y = p25[idx25]
            bs25 = [y[rng.integers(0, len(y), len(y))].mean() for _ in range(200)] if len(y) else [np.nan]
            rows.append([name, '+'.join(keys), g, w, len(idx), int(x.sum()), round(x.mean(), 4),
                         round(np.percentile(bs, 2.5), 4), round(np.percentile(bs, 97.5), 4),
                         len(idx25), round(float(y.mean()), 4) if len(y) else '', round(float(np.nanpercentile(bs25, 2.5)), 4) if len(y) else '',
                         round(float(np.nanpercentile(bs25, 97.5)), 4) if len(y) else ''])
with open(OUT / 'names-reach.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['name', 'keys', 'country', 'window', 'theses', 'citing', 'reach', 'lo', 'hi', 'theses_25plus', 'reach_d25', 'lo_d25', 'hi_d25'])
    w.writerows(rows)
print('rows', len(rows))
