"""Independent checks (claims ledger 2026-12-04) for sheets 08, 10 and 12. Own code over rep.duckdb (author-role keyed people,
thesis-source citations). Hand codes for roles come from people-classes/people.csv (input, not recomputed).
 08: other-discipline share of top-400 citation pairs and reach (English theses by window, own top-400 lists).
 10: international top-100 core: per resample, P=436 random theses per country (US, GB, CA_EN, BR, FR; 2010-25, >=10 people),
     top 100 by theses citing; names present in all five lists; pairwise overlaps; within-country ceiling (two disjoint halves).
     Bourdieu's second key p-261141 merged into p-1129 (as the sheet's source does).
 12: English 2010-25 theses with >=25 people: share citing per primary subfield / period / region cell (cells >=100 theses);
     list transfer at depth 25 (own implementation: 100 resamples, 40 theses per cell in pick and measure halves)."""
import duckdb, numpy as np, collections, csv, sys
ONLY_TRANSFER = '--transfer-only' in sys.argv
from scipy.special import gammaln
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
rng = np.random.default_rng(42)
PC = '/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/people-classes/people.csv'
role = {r['key']: (r['role'], r['theory'] == 'yes') for r in csv.DictReader(open(PC))}
th = {k: (c, y, i, en, qc) for k, c, y, i, en, qc in db.execute("select key, country, year, id, en, qc from th").fetchall()}
pp = collections.defaultdict(set)
for it, p in db.execute("select item, person from thp").fetchall(): pp[it].add('p-1129' if p == 'p-261141' else p)
print('== 08')
for a, b in ([] if ONLY_TRANSFER else  ((2000, 2004), (2010, 2014), (2020, 2025))):
    its = [k for k in pp if th[k][3] and th[k][1] is not None and a <= th[k][1] <= b]
    cnt = collections.Counter(p for k in its for p in pp[k])
    top = [p for p, _ in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:400]]
    T = set(top); unc = [p for p in top if p not in role]
    pairs = sum(cnt[p] for p in top); oth = sum(cnt[p] for p in top if role.get(p, ('',))[0] == 'other discipline')
    reach_o = np.mean([any(role.get(p, ('',))[0] == 'other discipline' for p in pp[k] & T) for k in its])
    reach_t = np.mean([any(role.get(p, ('', False))[0] != 'historian' and role.get(p, ('', False))[1] for p in pp[k] & T) for k in its])
    print(a, b, 'theses', len(its), 'top400 uncoded', len(unc), 'other-discipline share of top-400 pairs %.1f' % (100 * oth / pairs),
          'reach other %.1f' % (100 * reach_o), 'reach theory non-historian %.1f' % (100 * reach_t))
print('== 10')
grp = collections.defaultdict(list)
for k in pp:
    c, y, _, en, qc = th[k]
    if y is None or not (2010 <= y <= 2025) or len(pp[k]) < 10: continue
    g = 'CA_EN' if (c == 'CA' and en) else ('QC' if qc else c)
    if g in ('US', 'GB', 'CA_EN', 'BR', 'FR'): grp[g].append(k)
print({g: len(v) for g, v in grp.items()})
P = 436; C5 = ['US', 'GB', 'CA_EN', 'BR', 'FR']
def top100(its):
    cnt = collections.Counter(p for k in its for p in pp[k])
    keys = list(cnt); v = np.array([cnt[x] for x in keys]) + rng.random(len(keys)) * 0.5
    return set(keys[j] for j in np.argsort(-v)[:100])
core = collections.Counter(); ov = collections.defaultdict(list); ceil = collections.defaultdict(list)
R = 0 if ONLY_TRANSFER else 50
for s in range(R):
    L = {}
    for g in C5:
        x = rng.permutation(grp[g]); L[g] = top100(x[:P]); L2 = top100(x[P:2 * P]) if len(x) >= 2 * P else None
        if L2 is not None: ceil[g].append(len(L[g] & L2))
    for p in set.intersection(*L.values()): core[p] += 1
    for a in range(5):
        for b in range(a + 1, 5): ov[(C5[a], C5[b])].append(len(L[C5[a]] & L[C5[b]]))
lab = dict(db.execute("select key, label from '/home/jic823/historiography/build/graph/person.parquet' where key in (select unnest(?))", [list(core)]).fetchall())
if R: print('in all five lists (share of resamples):', [(lab.get(p, p), round(n / R, 2)) for p, n in core.most_common(12)])
print('overlaps:', {f'{a}-{b}': round(np.mean(v), 1) for (a, b), v in ov.items()})
print('ceilings (two disjoint halves of P):', {g: round(np.mean(v), 1) for g, v in ceil.items()})
print('== 12')
ND = 'not_determinable'; tp = {}
for row in csv.DictReader(open('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/thesis-topics/topics.csv')):
    s_ = lambda s: [x for x in s.split('|') if x and x != ND]
    tp[row['id']] = (s_(row['periods']), s_(row['regions']), row['primary'])
E = [k for k in pp if th[k][3] and th[k][1] is not None and 2010 <= th[k][1] <= 2025 and len(pp[k]) >= 25]
print('English 2010-25 theses >=25 people', len(E), collections.Counter(th[k][0] for k in E))
cells = {'sub': collections.defaultdict(list), 'per': collections.defaultdict(list), 'reg': collections.defaultdict(list)}
for k in E:
    t = tp.get(th[k][2])
    if not t: continue
    if t[2] and t[2] != ND: cells['sub'][t[2]].append(k)
    for c in t[0]: cells['per'][c].append(k)
    for c in t[1]: cells['reg'][c].append(k)
cells = {f: {c: v for c, v in d.items() if len(v) >= 100} for f, d in cells.items()}
print('cells >=100:', {f: len(d) for f, d in cells.items()})
names = {'Foucault': 'p-422', 'JCScott': 'p-636', 'Anderson': 'p-131', 'Thompson': 'p-380', 'Said': 'p-353', 'Cooper': 'p-445', 'Hobsbawm': 'p-384',
         'Bourdieu(merged)': 'p-1129', 'Stoler': 'p-78', 'Cronon': 'p-1415', 'JoanScott': 'p-709', 'Shapin': 'p-1317'}
for nm, key in ({} if ONLY_TRANSFER else names).items():
    ov_ = np.mean([key in pp[k] for k in E])
    out = [nm, round(100 * ov_, 1)]
    for f in ('sub', 'per', 'reg'):
        sh = {c: np.mean([key in pp[k] for k in v]) for c, v in cells[f].items()}
        out.append(sum(x >= 0.05 for x in sh.values()))
        if f == 'sub': out.append((round(100 * min(sh.values()), 1), round(100 * max(sh.values()), 1)))
    print(out)
# top-100 by overall reach: how many clear 5% in <=5 subfields
cnt = collections.Counter(p for k in E for p in pp[k])
top = [p for p, _ in cnt.most_common(100)]
nsub = [sum(np.mean([p in pp[k] for k in v]) >= 0.05 for v in cells['sub'].values()) for p in top]
print('top-100 (full sample): clearing 5% in <=5 subfields', sum(x <= 5 for x in nsub), '; in >=20', sum(x >= 20 for x in nsub))
def lc(n, k): return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)
def keep1(k, lst, D=25):
    L = len(pp[k]); m = len(pp[k] & lst)
    if m == 0: return 0.0
    if L <= D: return 1.0
    if L - m < D: return 1.0
    return 1 - np.exp(lc(L - m, D) - lc(L, D))
def pick(its, K=25):
    sc = collections.Counter()
    for k in its:
        w = min(1.0, 25 / len(pp[k]))
        for p in pp[k]: sc[p] += w
    keys = list(sc); v = np.array([sc[x] for x in keys]) + rng.random(len(keys)) * 1e-6
    return set(keys[j] for j in np.argsort(-v)[:K])
for f in ('sub', 'reg', 'per'):
    home = []; other = []; gen40 = []; genall = []
    cl = list(cells[f])
    for s in range(30):
        A = {}; B = {}
        perm = {k: rng.random() for k in E}
        halfA = [k for k in E if perm[k] < 0.5]; halfB = set(E) - set(halfA)
        for c in cl:
            a = [k for k in cells[f][c] if k in set(halfA)]; b = [k for k in cells[f][c] if k in halfB]
            A[c] = pick(list(rng.choice(a, 40, replace=len(a) < 40))); B[c] = list(rng.choice(b, 40, replace=len(b) < 40))  # with replacement only if a half has <40
        g40 = pick(list(rng.choice(halfA, 40, replace=False))); gall = pick(halfA)
        for c in cl:
            home.append(np.mean([keep1(k, A[c]) for k in B[c]]))
            other.append(np.mean([np.mean([keep1(k, A[d]) for k in B[c]]) for d in cl if d != c]))
            gen40.append(np.mean([keep1(k, g40) for k in B[c]])); genall.append(np.mean([keep1(k, gall) for k in B[c]]))
    print(f, 'home %.1f other %.1f general40 %.1f generalHalf %.1f' % tuple(100 * np.mean(x) for x in (home, other, gen40, genall)), flush=True)
