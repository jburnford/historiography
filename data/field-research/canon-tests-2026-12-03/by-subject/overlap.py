"""Task 3 (2026-12-03): how much of who-cites-whom do the title codes explain?

Population as canon_cells.py: English-language History PhDs (US, GB, CA outside Quebec), 2010-2025, thesis citations
only, >= 25 cited keyed people. Each thesis's own author(s) and recorded supervisor(s) are removed from its list.
For pairs of theses, overlap of cited people:
  full  = of every 100 people one thesis cites, how many the other also cites (mean of the two directions)
  D25   = the same if each bibliography is cut at random to 25 people (expected value, exact): 100*25*shared/(La*Lb)
  any   = share of pairs citing at least one person in common
Groups: random pairs by number of facets shared (period code, region code, any subfield code; 0-3), same for the
stricter 'same primary subfield + period + region', the same within same-country pairs; and for scale: pairs of
students of the same supervisor (siblings) and same-institution non-sibling pairs. Up to NS pairs sampled per group
(seed 0). Intervals: 200 Poisson bootstrap reweightings of theses (pair weight = product of its two theses' weights).
usage: overlap.py   writes overlap.json
"""
import sys, os, json, collections
import numpy as np, pandas as pd, scipy.sparse as sp, duckdb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from codes import load_topics

MIN, NS, BOOT = 25, 150_000, 200
G = '/home/jic823/historiography/build/graph'
pp = pd.read_parquet(HERE + '/_work/people.parquet'); own = pd.read_parquet(HERE + '/_work/own.parquet')
pp = pp.merge(own.assign(own=True), on=['item', 'person'], how='left'); pp = pp[pp.own.isna()].drop(columns='own')
cnt = pp.groupby('item').person.size(); pp = pp[pp.item.isin(cnt[cnt >= MIN].index)]
items = sorted(pp.item.unique()); ix = {k: n for n, k in enumerate(items)}; n = len(items)
persons = sorted(pp.person.unique()); px = {k: m for m, k in enumerate(persons)}
M = sp.csr_matrix((np.ones(len(pp), np.float32), (pp.item.map(ix).values, pp.person.map(px).values)), shape=(n, len(persons)))
L = np.asarray(M.sum(1)).ravel()
meta = pp.groupby('item')[['diss', 'country', 'inst', 'year']].first().loc[items]
top, _ = load_topics(); top = top.set_index('id').loc[meta.diss.values]
PM, RM, SM, PRIM = top.pmask.values, top.rmask.values, top.smask.values, top.prim.values
CTRY = pd.factorize(meta.country)[0]; INST = pd.factorize(meta.inst)[0]
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
sup = collections.defaultdict(set)
for p, w in db.execute(f"""select "from","to" from '{G}/supervised.parquet'""").fetchall():
    if w in ix: sup[ix[w]].add(p)

stud = collections.defaultdict(set)
for t, ps in sup.items():
    for p in ps: stud[p].add(t)
sibs_of = collections.defaultdict(set)
for p, ts in stud.items():
    for t in ts: sibs_of[t] |= ts - {t}
sibs_of = {t: np.array(sorted(v)) for t, v in sibs_of.items() if v}
# enumerate all pairs in row blocks, classify, reservoir-free sampling via per-group random keys
rs = np.random.default_rng(0)
groups = collections.defaultdict(list)
def add(name, a, b, cap=NS):
    groups[name].append((a, b))
for i in range(n - 1):
    j = np.arange(i + 1, n)
    sp_ = (PM[i] & PM[j]) != 0; sr = (RM[i] & RM[j]) != 0; ss = (SM[i] & SM[j]) != 0
    k = sp_.astype(np.int8) + sr + ss
    same_c = CTRY[j] == CTRY[i]
    strict = sp_ & sr & (PRIM[j] == PRIM[i]) & (PRIM[i] >= 0)
    sib = np.isin(j, sibs_of[i]) if i in sibs_of else np.zeros(len(j), bool)
    for kk in range(4):
        add(f'facets shared={kk}', i, j[k == kk])
        add(f'facets shared={kk}, same country', i, j[(k == kk) & same_c])
    add('same primary + period + region', i, j[strict])
    add('all pairs', i, j)
    add('siblings (share a recorded supervisor)', i, j[sib])
    add('same institution, not siblings', i, j[(INST[j] == INST[i]) & ~sib])
    add('same institution, not siblings, facets shared=3', i, j[(INST[j] == INST[i]) & ~sib & (k == 3)])
    add('siblings, facets shared=3', i, j[sib & (k == 3)])


def measure(a, b):
    inter = np.empty(len(a), np.float32)
    for s in range(0, len(a), 50_000):
        inter[s:s + 50_000] = np.asarray(M[a[s:s + 50_000]].multiply(M[b[s:s + 50_000]]).sum(1)).ravel()
    full = 50 * (inter / L[a] + inter / L[b]); d25 = 100 * 25 * inter / (L[a] * L[b]); anyp = (inter > 0).astype(np.float32)
    return full, d25, anyp


Wb = rs.poisson(1.0, size=(BOOT, n)).astype(np.float32)
out = {'theses': n, 'by_country': meta.country.value_counts().to_dict(), 'mean_people_per_thesis': round(float(L.mean()), 1)}
for name, lst in groups.items():
    a = np.concatenate([np.full(len(jj), i, np.int32) for i, jj in lst]); b = np.concatenate([jj for _, jj in lst]).astype(np.int32)
    tot = len(a)
    if tot > NS:
        k = rs.choice(tot, NS, replace=False); a, b = a[k], b[k]
    full, d25, anyp = measure(a, b)
    rec = {'pairs_total': int(tot), 'pairs_used': int(len(a)), 'mean_depth': round(float((L[a] + L[b]).mean() / 2), 1)}
    for lab, v in (('full', full), ('D25', d25), ('any', anyp)):
        w = Wb[:, a] * Wb[:, b]
        bs = (w @ v) / w.sum(1)
        rec[lab] = [round(float(v.mean()), 4), round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]
    out[name] = rec; print(name, rec, file=sys.stderr)
json.dump(out, open(HERE + '/overlap.json', 'w'), indent=1)
print('done', file=sys.stderr)
