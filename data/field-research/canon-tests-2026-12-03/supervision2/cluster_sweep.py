"""Citation-cluster control, swept (2026-12-03): K = 50, 100, 200, 300, 500 at seed 0, and seeds 0-4 at K = 100.

Same split design as ../supervision_test.py (clusters from the people cited in half A of each bibliography, outcome =
cosine on half B, author/supervisor works removed), but every sibling pair is kept: a pair's control value is the
mean over non-sibling pairs in the same country whose two theses fall in the same two clusters (same cluster for
same-cluster siblings, the same cluster pair for cross-cluster siblings), within the same year-gap bin (gap <= 8).
The seed sets both the A/B split and the clustering; the K sweep holds the seed (so the split and SVD) fixed.
usage: cluster_sweep.py <prep.pkl> <work_dir> <out_dir>
"""
import sys, os, json, collections
import numpy as np, pandas as pd, scipy.sparse as sp, duckdb
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import KMeans
from sklearn.preprocessing import normalize
sys.path.insert(0, os.path.dirname(__file__))
from common import load, boot

d = load(sys.argv[1]); W, OUT = sys.argv[2], sys.argv[3]
G = '/home/jic823/historiography/build/graph'
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
wp = collections.defaultdict(list)
for p, w in db.execute(f"select \"from\",\"to\" from '{G}/authored.parquet'").fetchall(): wp[w].append(p)
T, bib, excl = d['T'], d['bib'], d['excl']
th = pd.read_parquet(W + '/theses.parquet'); ids = list(th.key); n = len(ids)
pairs = pd.read_parquet(W + '/pairs.parquet', columns=['i', 'j', 'country', 'dy', 'dybin', 'same_inst', 'tcoarse', 'sib'])
pairs = pairs[pairs.dy <= 8].reset_index(drop=True)
sups = [set(s.split('|')) if s else set() for s in th.sups]
flags = json.load(open(W + '/supervisors.json'))
sibm = pairs.sib.values
clus = np.array([min(sups[i] & sups[j]) if s else '' for i, j, s in zip(pairs.i, pairs.j, sibm)], dtype=object)
flagged = np.array([s and any(flags[p]['flagged'] for p in sups[i] & sups[j]) for i, j, s in zip(pairs.i, pairs.j, sibm)])
wc = collections.Counter(w for t in T for w in bib.get(t, ()))
ctry = th.country.values


def split(seed):
    rs = np.random.RandomState(seed); A = {}; Bh = {}
    for t in ids:
        ws = sorted(bib[t] - excl[t]); m = rs.rand(len(ws)) < 0.5
        A[t] = [w for w, x in zip(ws, m) if x]; Bh[t] = [w for w, x in zip(ws, m) if not x]
    pidx = {}; r = []; c = []
    for i, t in enumerate(ids):
        for w in A[t]:
            for p in wp.get(w, ()):
                r.append(i); c.append(pidx.setdefault(p, len(pidx)))
    MA = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(n, len(pidx))); MA.data[:] = 1
    MA = MA[:, np.asarray(MA.sum(0)).ravel() >= 3]
    Z = normalize(TruncatedSVD(120, random_state=seed).fit_transform(normalize(TfidfTransformer(sublinear_tf=True).fit_transform(MA))))
    widx = {}; r = []; c = []
    for i, t in enumerate(ids):
        for w in Bh[t]:
            if wc[w] >= 2: r.append(i); c.append(widx.setdefault(w, len(widx)))
    MB = sp.csr_matrix((np.ones(len(r), np.float32), (r, c)), shape=(n, len(widx))); MB.data[:] = 1
    nb = np.sqrt(np.asarray(MB.sum(1)).ravel()); nb[nb == 0] = 1
    sim = np.zeros(len(pairs), np.float32)
    for cc in np.unique(ctry):
        m = np.where(ctry == cc)[0]; k = (pairs.country == cc).values
        if not k.any(): continue
        loc = -np.ones(n, int); loc[m] = np.arange(len(m))
        S = (MB[m] @ MB[m].T).toarray() / np.outer(nb[m], nb[m])
        sim[k] = S[loc[pairs.i.values[k]], loc[pairs.j.values[k]]]
    return Z, sim


def run(K, seed, Z, sim, extra=False):
    lab = KMeans(K, n_init=3, random_state=seed).fit(Z).labels_
    li, lj = lab[pairs.i.values], lab[pairs.j.values]
    df = pd.DataFrame(dict(country=pairs.country.values, dybin=pairs.dybin.values, same_inst=pairs.same_inst.values,
                           tcoarse=pairs.tcoarse.values, ca=np.minimum(li, lj), cb=np.maximum(li, lj), sim=sim, sib=sibm,
                           clus=clus, flagged=flagged, same_cl=(li == lj)))
    out = {'K': K, 'seed': seed}
    s = df[df.sib]
    out['sibling_pairs'] = int(len(s))
    out['share_same_cluster'] = {'siblings': round(float(s.same_cl.mean()), 3),
                                 'same-institution non-siblings': round(float(df[~df.sib & df.same_inst].same_cl.mean()), 3),
                                 'other-institution non-siblings, same country': round(float(df[~df.sib & ~df.same_inst].same_cl.mean()), 3)}
    specs = {'cluster pair': ['country', 'ca', 'cb', 'dybin'], 'cluster pair + same institution': ['country', 'ca', 'cb', 'dybin', 'same_inst']}
    if extra: specs['cluster pair + title band + same institution'] = ['country', 'ca', 'cb', 'dybin', 'tcoarse', 'same_inst']
    for name, keys in specs.items():
        g = df[~df.sib].groupby(keys, observed=True).sim.agg(['mean', 'count'])
        m = s.join(g, on=keys, how='left'); ok = m['count'] >= 5
        m = m[ok]
        out[name] = dict(coverage=round(float(ok.mean()), 3), all=boot(m.sim, m['mean'], m.clus),
                         same_cluster_siblings=boot(m[m.same_cl].sim, m[m.same_cl]['mean'], m[m.same_cl].clus),
                         cross_cluster_siblings=boot(m[~m.same_cl].sim, m[~m.same_cl]['mean'], m[~m.same_cl].clus),
                         without_flagged=boot(m[~m.flagged].sim, m[~m.flagged]['mean'], m[~m.flagged].clus))
    print(json.dumps({'K': K, 'seed': seed, 'r': out['cluster pair + same institution']['all']['ratio']}), file=sys.stderr, flush=True)
    return out


res = []
Z, sim = split(0)
# no-cluster reference on the same half-B outcome
df0 = pd.DataFrame(dict(country=pairs.country.values, dybin=pairs.dybin.values, same_inst=pairs.same_inst.values, sim=sim, sib=sibm, clus=clus))
g = df0[~df0.sib].groupby(['country', 'dybin', 'same_inst']).sim.mean()
m = df0[df0.sib].join(g.rename('ctl'), on=['country', 'dybin', 'same_inst'])
ref = {'half-B outcome, no cluster control (country, gap, same institution)': boot(m.sim, m.ctl, m.clus)}
for K in (50, 100, 200, 300, 500): res.append(run(K, 0, Z, sim, extra=(K in (100, 300))))
for seed in (1, 2, 3, 4):
    Z, sim = split(seed); res.append(run(100, seed, Z, sim))
json.dump({'reference': ref, 'runs': res}, open(OUT + '/cluster-sweep.json', 'w'), indent=1)
