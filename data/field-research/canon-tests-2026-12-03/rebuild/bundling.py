"""Part 2a: are people read in bundles beyond journal / country? Degree-preserving null (2026-12-03).

Groups: theses country x window (items with >= 10 keyed people; groups over 600 items are subsampled to 600
once, seed 0); articles journal x decade for the 18 panel journals, 1960s-2010s (all items with >= 10 people).
Within a group, the item x person 0/1 matrix is randomised by the curveball algorithm (Strona et al. 2014),
which keeps every item's depth (row sum) and every person's reach within the group (column sum) exactly.
Burn-in 20 sweeps, then a sample every 2 sweeps (sweep = n_items/2 trades), NULL samples.
Statistics over all item pairs in the group:
  p_any   share of pairs sharing >= 1 person
  p_two   share of pairs sharing >= 2 people
  mean    mean shared people per pair  -- identical in every null sample (sum_j c_j(c_j-1)/2 is fixed by the
          column sums), so it cannot test bundling; reported to show that
  var     variance across pairs of shared people. Bundling (people co-cited with each other more than their
          reaches imply) puts the overlap into fewer pairs: var up, p_any down at fixed mean.
z = (observed - null mean) / null sd. Output: bundling.csv (per group), bundling-summary.csv.
    flock build/.heavy.lock python3 bundling.py [NULL] [onework]
"""
import sys, csv, collections, numpy as np, scipy.sparse as sp, duckdb
from pathlib import Path
OUT = Path(__file__).resolve().parent
NULL = int(sys.argv[1]) if len(sys.argv) > 1 else 100
VAR = sys.argv[2] if len(sys.argv) > 2 else ''   # 'onework': one person per cited work (hits-onework.parquet)
SUF = '-onework' if VAR == 'onework' else ''
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
PANEL = eval('[' + [l.split('[', 1)[1] for l in open(OUT / 'canon-designs.txt') if l.startswith('article panel')][0])
TW = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025))
rows = db.execute(f"""select item, kind, year, grp, list(person) from '{OUT}/hits{SUF}.parquet' group by all having count(*) >= 10""").fetchall()
groups = collections.defaultdict(list)
for i, k, y, g, ps in rows:
    if k == 'thesis': groups[('thesis', g, next(f'{a}-{str(b)[2:]}' for a, b in TW if a <= y <= b))].append(ps)
    elif y <= 2019 and g in PANEL: groups[('article', g, f'{y // 10 * 10}s')].append(ps)

def stats(R, ncol):
    r = np.repeat(np.arange(len(R)), [len(x) for x in R]); c = np.concatenate(R)
    M = sp.csr_matrix((np.ones(len(c), np.float32), (r, c)), shape=(len(R), ncol))
    S = (M @ M.T).toarray(); iu = np.triu_indices(len(R), 1); v = S[iu]
    return dict(p_any=(v >= 1).mean(), p_two=(v >= 2).mean(), mean=v.mean(), var=v.var())

def curveball(R, rng, trades):
    n = len(R)
    for _ in range(trades):
        a, b = rng.choice(n, 2, replace=False); A, B = R[a], R[b]
        sh = A & B; ao = A - sh; bo = B - sh
        if not ao or not bo: continue
        pool = list(ao | bo); rng.shuffle(pool); k = len(ao)
        R[a] = sh | set(pool[:k]); R[b] = sh | set(pool[k:])

out = []; F = ['genre', 'group', 'window', 'items', 'mean_depth']
for (genre, g, w), its in sorted(groups.items()):
    rng = np.random.default_rng(0)
    if len(its) > 600: its = [its[j] for j in rng.choice(len(its), 600, replace=False)]
    if len(its) < 15: continue
    pid = {}; R = [np.array([pid.setdefault(p, len(pid)) for p in ps], np.int64) for ps in its]
    obs = stats(R, len(pid)); sets = [set(x.tolist()) for x in R]; n = len(sets); sw = max(n // 2, 1)
    curveball(sets, rng, 20 * sw); nul = collections.defaultdict(list)
    for s in range(NULL):
        curveball(sets, rng, 2 * sw)
        for k, v in stats([np.fromiter(x, np.int64) for x in sets], len(pid)).items(): nul[k].append(v)
    row = dict(genre=genre, group=g, window=w, items=n, mean_depth=round(float(np.mean([len(x) for x in R])), 1))
    for k in obs:
        m, sd = float(np.mean(nul[k])), float(np.std(nul[k]))
        row[k] = round(obs[k], 5); row[k + '_null'] = round(m, 5); row[k + '_null_sd'] = round(sd, 6)
        row[k + '_z'] = round((obs[k] - m) / sd, 2) if sd > 0 else None
    row['var_ratio'] = round(obs['var'] / row['var_null'], 3); row['p_any_ratio'] = round(obs['p_any'] / row['p_any_null'], 3)
    out.append(row); print(row['genre'], g[:30], w, n, 'p_any z', row['p_any_z'], 'var ratio', row['var_ratio'], 'var z', row['var_z'], flush=True)
with open(OUT / f'bundling{SUF}.csv', 'w', newline='') as f:
    W = csv.DictWriter(f, fieldnames=list(out[0])); W.writeheader(); W.writerows(out)
with open(OUT / f'bundling{SUF}-summary.csv', 'w', newline='') as f:
    W = csv.writer(f); W.writerow('genre window groups items p_any_obs p_any_null median_p_any_z groups_p_any_z_below_-2 median_var_ratio median_var_z groups_var_z_above_2'.split())
    keys = sorted({(r['genre'], r['window']) for r in out}) + sorted({(r['genre'], 'all') for r in out})
    for ge, w in keys:
        rs = [r for r in out if r['genre'] == ge and (w == 'all' or r['window'] == w)]
        W.writerow([ge, w, len(rs), sum(r['items'] for r in rs), round(np.mean([r['p_any'] for r in rs]), 4), round(np.mean([r['p_any_null'] for r in rs]), 4),
                    np.median([r['p_any_z'] for r in rs]), sum(r['p_any_z'] < -2 for r in rs), np.median([r['var_ratio'] for r in rs]),
                    np.median([r['var_z'] for r in rs]), sum(r['var_z'] > 2 for r in rs)])
