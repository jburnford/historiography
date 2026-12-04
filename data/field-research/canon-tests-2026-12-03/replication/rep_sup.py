"""Independent check of sheet 07 (claims ledger 2026-12-04). Own simplified design, not supervision2's code.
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
# ---------- selection by title codes
ND = 'not_determinable'
tp = {}
for row in csv.DictReader(open('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/thesis-topics/topics.csv')):
    sp_ = lambda s: {x for x in s.split('|') if x and x != ND}
    tp[row['id']] = (sp_(row['periods']), sp_(row['regions']), sp_(row['primary']) | sp_(row['secondaries']), row['primary'])
codes = [tp.get(th[k][3]) for k in keep]
def three(i, j):
    a, b = codes[i], codes[j]
    if a is None or b is None: return None
    return bool(a[0] & b[0]) and bool(a[1] & b[1]) and bool(a[2] & b[2])
def prim(i, j):
    a, b = codes[i], codes[j]
    if a is None or b is None: return None
    return a[3] == b[3] and a[3] not in ('', ND)
v = [three(i, j) for i, j in S5]; v = [x for x in v if x is not None]
vp = [prim(i, j) for i, j in S5]; vp = [x for x in vp if x is not None]
print('siblings (<=5y) coded', len(v), 'share all three', round(100 * np.mean(v), 1), 'n', sum(v), '| same primary', round(100 * np.mean(vp), 1))
# same institution non-siblings within 5 years (sample)
byi = collections.defaultdict(list)
for j, k in enumerate(keep): byi[(cty[j], ins[j])].append(j)
cnt = []; cntp = []
for g, L in byi.items():
    L = np.array(L)
    if len(L) < 2: continue
    m = min(2000, len(L) * (len(L) - 1) // 2)
    a = rng.choice(L, m); b = rng.choice(L, m)
    for i, j in zip(a, b):
        if i == j or abs(yr[i] - yr[j]) > 5: continue
        i, j = (i, j) if i < j else (j, i)
        if (i, j) in sibset: continue
        t3 = three(i, j); tp_ = prim(i, j)
        if t3 is not None: cnt.append(t3); cntp.append(tp_)
print('same-institution non-sibling (<=5y, sampled, institution-weighted by min(2000,pairs))', len(cnt), 'all three', round(100 * np.mean(cnt), 1), 'same primary', round(100 * np.mean(cntp), 1))
# ---------- scale: people overlap, English 2010-25
pp = collections.defaultdict(set)
for it, p in db.execute("select item, person from thp").fetchall(): pp[it].add(p)
E = [k for k in th if th[k][4] and th[k][2] is not None and 2010 <= th[k][2] <= 2025]
for k in E: pp[k] -= excl[k]
E = [k for k in E if len(pp[k]) >= 25]
print('English 2010-25 theses with >=25 people after removal', len(E))
Ei = {k: j for j, k in enumerate(E)}
def per100(a, b):
    A, B = pp[a], pp[b]; n = len(A & B); return 50 * (n / len(A) + n / len(B))
cE = [tp.get(th[k][3]) for k in E]
def three2(i, j):
    a, b = cE[i], cE[j]
    if a is None or b is None: return False
    return bool(a[0] & b[0]) and bool(a[1] & b[1]) and bool(a[2] & b[2])
ra = rng.integers(0, len(E), 400000); rb = rng.integers(0, len(E), 400000)
allv = []; threev = []
for i, j in zip(ra, rb):
    if i == j: continue
    x = per100(E[i], E[j]); allv.append(x)
    if three2(i, j): threev.append(x)
print('random pairs per100', round(np.mean(allv), 2), '| all-three pairs (from random draws, n=%d)' % len(threev), round(np.mean(threev), 2))
sE = set()
for s, L in bysup.items(): pass
bysupE = collections.defaultdict(list)
for k in E:
    for s in sup[k]: bysupE[s].append(Ei[k])
sibE = set()
for s, L in bysupE.items():
    for a in range(len(L)):
        for b in range(a + 1, len(L)): sibE.add(tuple(sorted((L[a], L[b]))))
sv = [per100(E[i], E[j]) for i, j in sibE]; s3 = [per100(E[i], E[j]) for i, j in sibE if three2(i, j)]
print('sibling pairs (English 2010-25, any gap)', len(sv), 'per100', round(np.mean(sv), 2), '| all three', len(s3), round(np.mean(s3), 2))
insE = np.array([th[k][1] for k in E]); byiE = collections.defaultdict(list)
for j in range(len(E)): byiE[insE[j]].append(j)
dv = []
for g, L in byiE.items():
    if len(L) < 2: continue
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            i, j = L[a], L[b]
            if (min(i, j), max(i, j)) in sibE: continue
            if three2(i, j): dv.append(per100(E[i], E[j]))
print('same institution, not siblings, all three facets', len(dv), round(np.mean(dv), 2))
