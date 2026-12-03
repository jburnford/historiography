"""Time-symmetric held-out canon check on English-language theses (table in README).
A top 100 is picked on 165 theses of one window and measured on the held-out rest of that window
and on the other windows. Reads build/canon-ego-hits.parquet (written by canon-ego-fields ego_fields.py)."""
import duckdb, numpy as np, collections
r = duckdb.sql("select item,year,person from '/home/jic823/historiography/build/canon-ego-hits.parquet' where kind='thesis'").fetchall()
W = {'2000-04': (2000, 2004), '2010-14': (2010, 2014), '2020-25': (2020, 2025)}
it = {k: collections.defaultdict(list) for k in W}
for i, y, p in r:
    for k, (a, b) in W.items():
        if a <= y <= b: it[k][i].append(p)
share = lambda items, canon, pool: np.mean([sum(p in canon for p in pool[i]) / len(pool[i]) for i in items])
for src in W:
    res = collections.defaultdict(list)
    for s in range(100):
        rng = np.random.default_rng(s); ks = list(it[src]); rng.shuffle(ks); A, B = ks[:len(ks) // 2][:165], ks[len(ks) // 2:]
        c = collections.Counter(p for i in A for p in it[src][i]); canon = {p for p, _ in c.most_common(100)}
        res['train'].append(share(A, canon, it[src])); res['held out, same window'].append(share(B, canon, it[src]))
        for o in W:
            if o != src: res[o].append(share(list(it[o]), canon, it[o]))
    print(src, len(it[src]), {k: round(100 * float(np.mean(v)), 2) for k, v in res.items()})
