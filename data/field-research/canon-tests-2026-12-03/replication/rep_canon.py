"""Independent check of sheet 06 (claims ledger 2026-12-04). Own design, not the rebuild's:
 - list = top 100 people by depth-weighted citing count in a random half of the window's items (pick half);
 - measured on the other half as the item-weighted mean of (list people / people cited) = expected share at any random cut depth;
 - 50 random splits; interval = 2.5-97.5 percentiles.
Articles: JSTOR-parsed (source contains 'jstor'), items with >=10 keyed people, panel = journals (exact string) with >=15 such
articles in every decade 1960s-2010s. Picks weighted by min(1, 10/L) (depth 10). Equal n per decade (smallest decade).
Theses: English (US, GB, CA outside Quebec), >=10 keyed people, 2000-04 vs 2010-14 vs 2020-25; country-equal weights in picking and measuring,
equal n per country per window (smallest cell); picks weighted by min(1, 25/L) and at full depth."""
import duckdb, numpy as np, collections
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
rng = np.random.default_rng(20261204)
def load(q):
    d = collections.defaultdict(set); g = {}
    for item, grp, person in db.execute(q).fetchall():
        d[item].add(person); g[item] = grp
    return {k: v for k, v in d.items() if len(v) >= 10}, g
def topk(items, P, D, K=100, strata=None):
    sc = collections.Counter()
    if strata is None: strata = {None: items}
    for s, its in strata.items():
        tmp = collections.Counter()
        for i in its:
            L = len(P[i]); w = 1.0 if D is None else min(1.0, D / L)
            for p in P[i]: tmp[p] += w
        for p, v in tmp.items(): sc[p] += v / len(its)
    keys = list(sc); vals = np.array([sc[k] for k in keys]) + rng.random(len(keys)) * 1e-9
    return set(keys[j] for j in np.argsort(-vals)[:K])
def share(items, P, lst, strata=None):
    if strata is None: return np.mean([len(P[i] & lst) / len(P[i]) for i in items])
    return np.mean([np.mean([len(P[i] & lst) / len(P[i]) for i in its]) for its in strata.values()])
# ---------- articles
P, J = load("""select a.item, ar.journal||'|'||cast(floor(ar.year/10)*10 as int), a.person from arp a join ar on ar.key=a.item where ar.year between 1960 and 2019 and ar.journal is not null""")
dec = collections.defaultdict(lambda: collections.Counter())
for i, g in J.items():
    if i in P: j, d = g.rsplit('|', 1); dec[j][d] += 1
panel = [j for j, c in dec.items() if all(c[str(d)] >= 15 for d in range(1960, 2020, 10))]
print('article panel journals', len(panel))
by = collections.defaultdict(list)
for i in P:
    j, d = J[i].rsplit('|', 1)
    if j in panel: by[d].append(i)
n = min(len(v) for v in by.values()); print('articles per decade', {d: len(v) for d, v in sorted(by.items())}, 'equal n', n)
res = collections.defaultdict(list)
for s in range(50):
    lists, hold = {}, {}
    for d, its in by.items():
        x = list(rng.permutation(its)[:n]); h = len(x) // 2
        lists[d] = topk(x[:h], P, 10); hold[d] = x[h:]
    for d in by: res[d].append(share(hold[d], P, lists[d]))
    res['60to00'].append(res['2000'][-1] - res['1960'][-1]); res['00to10'].append(res['2010'][-1] - res['2000'][-1])
for k in ['1960', '1970', '1980', '1990', '2000', '2010', '60to00', '00to10']:
    v = 100 * np.array(res[k]); print('articles D10', k, round(v.mean(), 2), np.round(np.percentile(v, [2.5, 97.5]), 2))
# ---------- theses
P, C = load("""select t.item, th.country||'|'||case when th.year between 2000 and 2004 then 'a' when th.year between 2010 and 2014 then 'b' when th.year between 2020 and 2025 then 'c' end, t.person
   from thp t join th on th.key=t.item where th.en and (th.year between 2000 and 2004 or th.year between 2010 and 2014 or th.year between 2020 and 2025)""")
cell = collections.defaultdict(list)
for i in P: cell[C[i]].append(i)
print('thesis cells (>=10 people)', {k: len(v) for k, v in sorted(cell.items())})
n = min(len(v) for v in cell.values()); print('equal n per country-window', n)
for D in (None, 25):
    res = collections.defaultdict(list)
    for s in range(50):
        for w in 'abc':
            pick, hold = {}, {}
            for c in ('US', 'GB', 'CA'):
                x = list(rng.permutation(cell[f'{c}|{w}'])[:n]); h = len(x) // 2; pick[c] = x[:h]; hold[c] = x[h:]
            lst = topk(None, P, D, strata=pick)
            res[w].append(share(None, P, lst, strata=hold))
        res['ratio c/a'].append(res['c'][-1] / res['a'][-1]); res['diff c-b'].append(res['c'][-1] - res['b'][-1])
    for k in ['a', 'b', 'c', 'ratio c/a', 'diff c-b']:
        v = np.array(res[k]) * (1 if k.startswith('ratio') else 100)
        print('theses', 'full' if D is None else f'D{D} pick', k, round(v.mean(), 3), np.round(np.percentile(v, [2.5, 97.5]), 3))
