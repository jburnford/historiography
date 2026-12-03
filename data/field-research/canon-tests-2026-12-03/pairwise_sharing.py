"""Shared reading between two random items, at matched depth, against chance.

Unit: the set of distinct keyed people an item cites. Each item is cut to D=10 people drawn at
random (items with fewer are dropped), so depth cannot drive anything. For each period and genre,
REPS times: items are split into halves A and B; the canon is the 100 people with the widest reach
in A; everything is measured in B (out of sample, so no winner's curse):
  canon_share   share of B's sampled citations that go to the canon
  none          share of B items citing nobody in the canon
  pair_canon    share of B pairs sharing at least one canon person (observed)
  pair_canon_x  the same expected if items chose independently with B's reaches: 1 - prod(1 - c_j(c_j-1)/(n(n-1)))
  pair_any      share of B pairs sharing at least one person of any kind;  pair_any_x likewise
Articles: JSTOR-parsed notes only (no publisher deposits), English journals. 'panel' = journals with
15+ usable articles in every decade 1960s-2010s. Theses: English-language (US, GB, CA outside Quebec).
Counts only.
"""
import csv, json, sys, collections, numpy as np, scipy.sparse as sp, duckdb
from pathlib import Path
sys.path.insert(0, '/home/jic823/historiography/data/field-research/jstor-fulltext-2026-11-06')
from canon_compare import jlang, DISS
G = '/home/jic823/historiography/build/graph'; OUT = Path(__file__).resolve().parent
D = int(sys.argv[1]) if len(sys.argv) > 1 else 10; TOP, REPS, CAP = 100, 20, 2500
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
db.create_function('jlang', jlang, ['VARCHAR'], 'VARCHAR')
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
rows = [('diss-thesis:' + r['id'], r['country']) for r in csv.DictReader(open(DISS))
        if r['country'] in ('GB', 'US') or (r['country'] == 'CA' and r['institution'] not in QC)]
db.execute("create table dl(anchor varchar, country varchar)"); db.executemany("insert into dl values (?,?)", rows)
db.execute(f"""create table items as
  select w.key, w.kind, w.year, case when w.kind='thesis' then (select any_value(country) from dl where list_contains(w.anchors, dl.anchor)) else w.journal end grp
  from '{G}/work.parquet' w where w.year between 1960 and 2025
    and ((w.kind='article' and w.journal is not null and jlang(w.journal)='en')
      or (w.kind='thesis' and exists (select 1 from dl where list_contains(w.anchors, dl.anchor))))""")
db.execute(f"""create table hits as select distinct it.key item, au."from" person
  from items it join '{G}/cites.parquet' c on c."from"=it.key join '{G}/authored.parquet' au on au."to"=c."to"
  where (it.kind='thesis' and c.source like '%thesis%') or (it.kind='article' and c.source like '%jstor%')""")
meta = {k: (kind, y, g) for k, kind, y, g in db.execute("select key,kind,year,grp from items where key in (select item from hits group by 1 having count(*)>=?)", [D]).fetchall()}
cited = collections.defaultdict(list)
for i, p in db.execute("select item, person from hits").fetchall():
    if i in meta: cited[i].append(p)
dec = lambda y: f'{y//10*10}s' if y < 2020 else '2020-22'
WIN = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025))
win = lambda y: next(f'{a}-{str(b)[2:]}' for a, b in WIN if a <= y <= b)
jd = collections.Counter((g, dec(y)) for k, (kind, y, g) in meta.items() if kind == 'article' and y <= 2019)
decs = [f'{d}s' for d in range(1960, 2020, 10)]
panel = {j for j in {g for g, _ in jd} if all(jd[(j, d)] >= 15 for d in decs)}
print('constant journal panel 1960s-2010s:', len(panel), file=sys.stderr)

def measure(keys, rng, groups=None, cross=None):
    """one rep. groups: item -> group label; cross=True counts only pairs from different groups, False only same-group pairs."""
    keys = list(keys); rng.shuffle(keys); keys = keys[:2 * CAP]
    samp = {k: rng.choice(len(cited[k]), D, replace=False) for k in keys}
    pid = {}; rowsA = collections.Counter(); half = len(keys) // 2; A, B = keys[:half], keys[half:]
    for k in A:
        for j in samp[k]: rowsA[cited[k][j]] += 1
    canon = {p for p, _ in rowsA.most_common(TOP)}
    r, c = [], []
    for n, k in enumerate(B):
        for j in samp[k]:
            p = cited[k][j]; r.append(n); c.append(pid.setdefault(p, len(pid)))
    M = sp.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)), shape=(len(B), len(pid)))
    cm = np.zeros(len(pid), bool); cm[[pid[p] for p in canon if p in pid]] = True
    Mc = M[:, cm]; nB = len(B)
    mask = ~np.eye(nB, dtype=bool)
    if groups is not None:
        g = np.array([groups[k] for k in B]); same = g[:, None] == g[None, :]
        mask &= ~same if cross else same
    def pair(X):
        S = (X @ X.T).toarray() > 0; c = np.asarray(X.sum(0)).ravel()
        return S[mask].mean(), 1 - np.exp(np.log1p(-c * (c - 1) / (nB * (nB - 1))).sum())
    pc, pcx = pair(Mc); pa, pax = pair(M); per = np.asarray(Mc.sum(1)).ravel()
    return dict(canon_share=per.mean() / D, none=(per == 0).mean(), pair_canon=pc, pair_canon_x=pcx, pair_any=pa, pair_any_x=pax)

def run(label, keys, **kw):
    keys = list(keys)
    if len(keys) < 120: return
    res = [measure(keys, np.random.default_rng(s), **kw) for s in range(REPS)]
    row = dict(set=label, items=len(keys))
    for f in res[0]:
        v = np.array([x[f] for x in res]); row[f] = round(float(v.mean()), 4); row[f + '_sd'] = round(float(v.std()), 4)
    row['canon_ratio'] = round(row['pair_canon'] / row['pair_canon_x'], 2); row['any_ratio'] = round(row['pair_any'] / row['pair_any_x'], 2)
    out.append(row); print(json.dumps(row), file=sys.stderr)

out = []
th = {k: v for k, v in meta.items() if v[0] == 'thesis' and v[1] >= 2000}; ar = {k: v for k, v in meta.items() if v[0] == 'article' and v[1] <= 2022}
for w in [f'{a}-{str(b)[2:]}' for a, b in WIN]:
    run(f'theses {w}', [k for k, v in th.items() if win(v[1]) == w])
grp = {k: v[2] for k, v in meta.items()}
late = [k for k, v in th.items() if v[1] >= 2010]
for cc in ('US', 'CA', 'GB'): run(f'theses 2010-25 {cc}', [k for k in late if grp[k] == cc])
run('theses 2010-25 pairs in the same country', late, groups=grp, cross=False)
run('theses 2010-25 pairs across countries', late, groups=grp, cross=True)
for d in decs + ['2020-22']:
    run(f'articles {d} all journals', [k for k, v in ar.items() if dec(v[1]) == d])
for d in decs:
    ks = [k for k, v in ar.items() if dec(v[1]) == d and v[2] in panel]
    run(f'articles {d} panel', ks)
    run(f'articles {d} panel, pairs in different journals', ks, groups=grp, cross=True)
    run(f'articles {d} panel, pairs in the same journal', ks, groups=grp, cross=False)
with open(OUT / f'pairwise-sharing-D{D}.csv', 'w', newline='') as f:
    W = csv.DictWriter(f, fieldnames=list(out[0])); W.writeheader(); W.writerows(out)
json.dump(sorted(panel), open(OUT / f'pairwise-panel-journals-D{D}.json', 'w'), indent=1)
