"""Part 2b: ego fields, held out and against size-matched random citer sets (2026-12-03).

Items: English-language theses 2015-2025 and parsed-JSTOR English articles 2015-2022 (hits.parquet), with >= 5 keyed
people (as ego_fields.py). Columns: people cited by >= 3 items. Ego: every person cited by >= 40 items.
For an ego, its citers are split at random into halves A and B (SPLITS times):
  companions  chosen on A only: the 25 people ranked on share-of-A-citing x log(lift), lift against the base rate
              in all items outside B; the top 10 define the field
  inside      share of B citers citing 2+ of the top-10 companions (held out)
  cohesion    mean pairwise cosine similarity of B citers' TF-IDF profiles (ego removed), over the same for 3,000
              random items (as ego_fields.py; held out because the profiles are only B's)
Null: NULL random item sets with the ego's exact number of theses and of articles, drawn from the same window,
put through the same split / companion / inside / cohesion steps (no column removed). Observed = mean over SPLITS
splits; each null draw uses one split, so the null sd includes split noise and |z| is conservative.
Peer percentile: the ego's held-out value among all egos with 0.8x-1.25x as many citers. resid_z: residual of
the held-out value on log(citers) and thesis share (OLS over all egos), divided by the residual sd.
Output: ego-null.csv (every ego), ego-null-named.csv (the named people).
    flock build/.heavy.lock python3 ego_null.py [NULL] [SPLITS]
"""
import sys, csv, collections, numpy as np, scipy.sparse as sp, duckdb
from pathlib import Path
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import normalize
OUT = Path(__file__).resolve().parent; G = '/home/jic823/historiography/build/graph'
NULL = int(sys.argv[1]) if len(sys.argv) > 1 else 50; SPLITS = int(sys.argv[2]) if len(sys.argv) > 2 else 10; MIN = 40
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
h = db.execute(f"""select item, kind, person from '{OUT}/hits.parquet' where year >= 2015
  and item in (select item from '{OUT}/hits.parquet' where year >= 2015 group by 1 having count(*) >= 5)""").fetchall()
names = dict(db.execute(f"select key, label from '{G}/person.parquet'").fetchall())
pc = collections.Counter(p for _, _, p in h)
items = sorted({i for i, _, _ in h}); ii = {i: k for k, i in enumerate(items)}
people = [p for p, n in pc.items() if n >= 3]; pi = {p: k for k, p in enumerate(people)}
kind = {}; r = []; c = []
for i, k, p in h:
    kind[i] = k
    if p in pi: r.append(ii[i]); c.append(pi[p])
N = len(items); M = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(N, len(people))); M.data[:] = 1
X = normalize(TfidfTransformer(sublinear_tf=True).fit_transform(M)).tocsr(); Mc = M.tocsc()
th = np.array([kind[i] == 'thesis' for i in items]); TH = np.flatnonzero(th); AR = np.flatnonzero(~th)
tot = np.asarray(M.sum(0)).ravel()
rs = np.random.RandomState(0); idx = rs.choice(N, 3000, replace=False); s = np.asarray(X[idx].sum(0)).ravel(); BASE = (s @ s - 3000) / (3000 * 2999)
print('items', N, 'theses', len(TH), 'articles', len(AR), 'people', len(people), file=sys.stderr)

def held(rows, t, rng):
    """one split: rows = citer row indices; t = ego column or None. returns (inside_B, cohesion_B)"""
    rows = rng.permutation(rows); A, B = rows[:len(rows) // 2], rows[len(rows) // 2:]
    coA = np.asarray(M[A].sum(0)).ravel(); totB = np.asarray(M[B].sum(0)).ravel()
    base = (tot - totB - coA) / (N - len(B) - len(A))      # base rate outside the citer set
    sh = coA / len(A)
    if t is not None: sh[t] = 0
    score = sh * np.log(np.maximum(sh / np.maximum(base, 1e-9), 1e-9))
    top = np.argpartition(-score, 25)[:25]; top = top[np.argsort(-score[top])][:10]
    inside = (np.asarray(M[B][:, top].sum(1)).ravel() >= 2).mean()
    XB = X[B]; s = np.asarray(XB.sum(0)).ravel()
    if t is not None:
        xt = XB[:, t].toarray().ravel(); s[t] = 0; n2 = 1 - xt ** 2
    else: n2 = np.ones(len(B))
    n = len(B); coh = (s @ s - n2.sum()) / (n * (n - 1)) / n2.mean() / BASE
    return inside, coh

egos = np.flatnonzero(tot >= MIN); out = []
for e, t in enumerate(egos):
    rows = Mc[:, t].indices; nt = int(th[rows].sum()); na = len(rows) - nt
    rng = np.random.default_rng(int(t))
    ob = np.array([held(rows, t, rng) for _ in range(SPLITS)]).mean(0)
    nl = np.array([held(np.concatenate([rng.choice(TH, nt, replace=False), rng.choice(AR, na, replace=False)]), None, rng) for _ in range(NULL)])
    m, sd = nl.mean(0), nl.std(0)
    out.append(dict(person=people[t], label=names.get(people[t], ''), citers=len(rows), theses=nt, articles=na,
                    inside=round(ob[0], 3), inside_null=round(m[0], 3), inside_null_sd=round(sd[0], 3), inside_z=round((ob[0] - m[0]) / sd[0], 2),
                    cohesion=round(ob[1], 2), cohesion_null=round(m[1], 2), cohesion_null_sd=round(sd[1], 2), cohesion_z=round((ob[1] - m[1]) / sd[1], 2)))
    if e % 100 == 0: print(e, len(egos), out[-1], file=sys.stderr, flush=True)
n = np.array([o['citers'] for o in out])
# size residual: OLS of the held-out value on log(citers) and thesis share across all egos; resid_z = residual / sd
Z = np.column_stack([np.ones(len(out)), np.log(n), np.array([o['theses'] / o['citers'] for o in out])])
for k in ('inside', 'cohesion'):
    v = np.array([o[k] for o in out], float); beta = np.linalg.lstsq(Z, v, rcond=None)[0]; res = v - Z @ beta
    for j, o in enumerate(out): o[k + '_resid_z'] = round(float(res[j] / res.std()), 2)
for k in ('inside', 'cohesion', 'inside_z', 'cohesion_z'):
    v = np.array([o[k] for o in out])
    for j, o in enumerate(out):
        peer = (n >= 0.8 * n[j]) & (n <= 1.25 * n[j]); o[k + '_peer_pct'] = round(float((v[peer] < v[j]).mean() * 100), 1); o['peers'] = int(peer.sum())
with open(OUT / 'ego-null.csv', 'w', newline='') as f:
    W = csv.DictWriter(f, fieldnames=list(out[0])); W.writeheader(); W.writerows(sorted(out, key=lambda o: -o['citers']))
NAMED = ['Patrick Wolfe', 'Saidiya Hartman', 'Sven Beckert', 'Dipesh Chakrabarty', '%Moyn%', '%Baptist, Edward%|Edward E. Baptist|Edward Baptist',
         '%Hinton, Elizabeth%|Elizabeth Hinton', 'George Chauncey', 'Ann Laura Stoler', 'James C. Scott', 'Michel Foucault', 'William M. Reddy',
         'Barbara H. Rosenwein', 'William Cronon', 'Glen Sean Coulthard']
byk = {o['person']: o for o in out}
with open(OUT / 'ego-null-named.csv', 'w', newline='') as f:
    W = csv.DictWriter(f, fieldnames=['query'] + list(out[0]) + ['other_keys']); W.writeheader()
    for q in NAMED:
        pats = q.split('|')
        cand = sorted({p for p in names if any((pt.strip('%').lower() in names[p].lower()) if '%' in pt else names[p] == pt for pt in pats)}, key=lambda p: -pc.get(p, 0))
        cand = [p for p in cand if pc.get(p, 0) > 0]
        if not cand: W.writerow({'query': q}); continue
        best = cand[0]; o = byk.get(best, {'person': best, 'label': names[best], 'citers': pc[best]})
        W.writerow({'query': q, **o, 'other_keys': '; '.join(f'{p} {names[p]} ({pc[p]})' for p in cand[1:4])})
