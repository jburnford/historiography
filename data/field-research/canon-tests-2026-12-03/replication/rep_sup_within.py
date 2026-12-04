"""Within-subject sibling ratios, independent simplified version of by-subject section 1b (claims ledger 2026-12-04).
Same base as rep_sup.py. Controls for end i of sibling pair (i,j): non-siblings k of i, same country, within 5 years of i, same
bibliography-size band as j (log2 bins), such that (i,k) meets the condition. Pair control = mean of the two ends.
Original docstring of rep_sup.py follows. Independent check of sheet 07 (claims ledger 2026-12-04). Own simplified design, not supervision2's code.
Works side: theses (any country) with >=20 cited works after removing works authored (any role) by the thesis's own author(s) or its
recorded supervisor(s); works cited by >=2 kept theses; binary cosine. Siblings = share a supervisor (supervised.parquet).
Control = non-sibling pairs in the same country within 5 years (all-country ratio reweighted to the siblings' country x gap mix),
and the same with same institution.
Selection: share of pairs sharing period+region+subfield codes (title codes; not_determinable excluded).
Scale: English theses 2010-2025 with >=25 keyed people after removing own author(s)/supervisor(s); per-100 overlap of people."""
import duckdb, numpy as np, scipy.sparse as sp, collections, csv
from sklearn.preprocessing import normalize
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
G = '/home/jic823/historiography/build/graph'
rng = np.random.default_rng(7)
th = {k: (c, inst, int(y) if y is not None else None, i, en) for k, i, c, inst, y, en in db.execute("select key, id, country, institution, year, en from th").fetchall()}
own = collections.defaultdict(set)
for p, w in db.execute(f"""select "from", "to" from '{G}/authored.parquet' where "to" in (select key from th)""").fetchall(): own[w].add(p)
sup = collections.defaultdict(set)
for p, w in db.execute(f"""select "from", "to" from '{G}/supervised.parquet' where "to" in (select key from th)""").fetchall(): sup[w].add(p)
excl = {w: own[w] | sup[w] for w in th}
cw = collections.defaultdict(set)
for f, t, a in db.execute(f"""select c."from", c."to", list(distinct au."from") from '{G}/cites.parquet' c left join '{G}/authored.parquet' au on au."to"=c."to"
    where c.source like '%thesis%' and c."from" in (select key from th) group by all""").fetchall():
    if not (set(a or []) & excl[f]): cw[f].add(t)
keep = [k for k in th if len(cw[k]) >= 20 and th[k][2] is not None]
print('theses with >=20 cited works after removal', len(keep), collections.Counter(th[k][0] for k in keep).most_common(6))
wc = collections.Counter(w for k in keep for w in cw[k]); works = [w for w, n in wc.items() if n >= 2]; wi = {w: j for j, w in enumerate(works)}
ki = {k: j for j, k in enumerate(keep)}
r = []; c = []
for k in keep:
    for w in cw[k]:
        if w in wi: r.append(ki[k]); c.append(wi[w])
X = normalize(sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(len(keep), len(works))))
cty = np.array([th[k][0] for k in keep]); yr = np.array([th[k][2] for k in keep]); ins = np.array([th[k][1] for k in keep])
# siblings
bysup = collections.defaultdict(list)
for k in keep:
    for s in sup[k]: bysup[s].append(ki[k])
sib = set()
for s, L in bysup.items():
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            i, j = sorted((L[a], L[b]))
            if cty[i] == cty[j]: sib.add((i, j))
sib = np.array(sorted(sib)); gap = np.abs(yr[sib[:, 0]] - yr[sib[:, 1]])
print('sibling pairs same country', len(sib), 'within 5 years', int((gap <= 5).sum()), 'within 30', int((gap <= 30).sum()))
S5 = sib[gap <= 5]
cos = lambda P: np.asarray(X[P[:, 0]].multiply(X[P[:, 1]]).sum(1)).ravel()
sc = cos(S5)
sibset = set(map(tuple, S5.tolist()))
def ctrl(same_inst):
    vals = {}
    for c0 in np.unique(cty[S5[:, 0]]):
        idx = np.where(cty == c0)[0]
        if len(idx) < 3: continue
        a = rng.choice(idx, 400000); b = rng.choice(idx, 400000)
        m = (a != b) & (np.abs(yr[a] - yr[b]) <= 5)
        if same_inst: m &= ins[a] == ins[b]
        P = np.sort(np.c_[a[m], b[m]], 1)
        P = np.array([p for p in P.tolist() if tuple(p) not in sibset])
        if len(P): vals[c0] = cos(P).mean()
    w = collections.Counter(cty[S5[:, 0]])
    tot = sum(w[c0] for c0 in vals)
    return sum(vals[c0] * w[c0] for c0 in vals) / tot, sum(sc[cty[S5[:, 0]] == c0].sum() for c0 in vals) / tot
for si in (False, True):
    cm, sm = ctrl(si)
    print('sibling/control cosine ratio', 'same institution' if si else 'same country+5y', round(sm / cm, 2), 'sib', round(sm, 4), 'ctrl', round(cm, 4))

ND = 'not_determinable'
tp = {}
for row in csv.DictReader(open('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/thesis-topics/topics.csv')):
    s_ = lambda s: [x for x in s.split('|') if x and x != ND]
    tp[row['id']] = (s_(row['periods']), s_(row['regions']), s_(row['primary']) + s_(row['secondaries']), row['primary'])
voc = [sorted({c for v in tp.values() for c in v[f]}) for f in range(3)]
ix = [{c: n for n, c in enumerate(v)} for v in voc]
M = np.zeros((len(keep), 3), np.int64); PR = np.full(len(keep), -1); coded = np.zeros(len(keep), bool)
for n, k in enumerate(keep):
    t = tp.get(th[k][3])
    if t is None: continue
    coded[n] = True
    for f in range(3): M[n, f] = sum(1 << ix[f][c] for c in set(t[f]))
    PR[n] = ix[2].get(t[3], -1)
size = np.array([len(cw[k]) for k in keep]); band = np.floor(np.log2(size)).astype(int)
sibs_of = collections.defaultdict(set)
for i, j in sib.tolist(): sibs_of[i].add(j); sibs_of[j].add(i)
def meets(i, K, cond, shared=None):
    ok = np.all((M[K] & M[i]) != 0, axis=1)
    if cond in ('b', 'c'): ok &= (PR[K] == PR[i]) & (PR[i] >= 0)
    if cond == 'c': ok &= ins[K] == ins[i]
    if shared is not None: ok &= np.all((M[K] & shared) == shared, axis=1)
    return ok
res = {}
for cond in ('a', 'a+inst', 'a+codes', 'b+codes', 'c+codes'):
    base = cond.split('+')[0]; c2 = 'c' if base == 'c' else base
    s_vals = []; c_vals = []; npairs = 0
    for i, j in S5.tolist():
        if not (coded[i] and coded[j]): continue
        if not meets(i, np.array([j]), c2)[0]: continue
        if cond == 'a+inst' and ins[i] != ins[j]: continue
        shared = (M[i] & M[j]) if 'codes' in cond else None
        ends = []
        for a, b in ((i, j), (j, i)):
            K = np.where((cty == cty[a]) & (np.abs(yr - yr[a]) <= 5) & (band == band[b]) & coded)[0]
            K = K[(K != a) & (K != b)]
            K = np.array([k for k in K if k not in sibs_of[a]], dtype=int)
            if len(K) == 0: continue
            m = meets(a, K, c2, shared)
            if cond == 'a+inst': m &= ins[K] == ins[a]
            K = K[m]
            if len(K) == 0: continue
            ends.append(np.asarray(X[K] @ X[a].T.toarray()).ravel().mean())
        if not ends: continue
        npairs += 1; s_vals.append(float(X[i].multiply(X[j]).sum())); c_vals.append(np.mean(ends))
    s_vals = np.array(s_vals); c_vals = np.array(c_vals)
    bs = []
    for _ in range(300):
        q = rng.integers(0, len(s_vals), len(s_vals)); bs.append(s_vals[q].sum() / c_vals[q].sum())
    print(cond, 'pairs', npairs, 'ratio', round(s_vals.sum() / c_vals.sum(), 2), np.round(np.percentile(bs, [2.5, 97.5]), 2), flush=True)
