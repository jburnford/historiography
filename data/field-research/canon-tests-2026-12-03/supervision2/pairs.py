"""Build the thesis-pair table for the second supervision test (2026-12-03).

Theses: graph thesis works with a corpus record and >= 20 cited works (as in ../supervision_test.py).
Pairs: every unordered pair of such theses in the same country, same title language, at most 30 years apart.
Per pair: sibling flag (share a recorded supervisor), title similarity (TF-IDF within country; MiniLM embedding
cosine for English titles when the model is cached locally), citation similarity on all works (cited by >= 2
theses) and on rare works (cited by 2-5 theses), with works written or edited by either author or any of either
thesis's supervisors removed, plus year gap, same institution, depth bands.

usage: pairs.py <prep.pkl> <out_dir>   (writes pairs.parquet, theses.parquet, supervisors.json to out_dir)
"""
import sys, os, json, collections, itertools
import numpy as np, pandas as pd, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
sys.path.insert(0, os.path.dirname(__file__))
from common import *

d = load(sys.argv[1]); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
T, sup, bib, excl = d['T'], d['sup'], d['bib'], d['excl']
ids = sorted(t for t in T if len(bib.get(t, ())) >= 20)
ix = {t: i for i, t in enumerate(ids)}
wc = collections.Counter(w for t in T for w in bib.get(t, ()))      # corpus-wide citing-thesis counts
B = {t: bib[t] - excl[t] for t in ids}
year = np.array([T[t]['year'] for t in ids]); ctry = np.array([T[t]['country'] for t in ids])
inst = np.array([T[t]['inst'] for t in ids]); lang = np.array([lang_of(T[t]['title']) for t in ids])
depth = np.array([len(B[t]) for t in ids]); dband = np.digitize(depth, DEPTH_EDGES) - 1
nsup = np.array([len(sup.get(t, ())) for t in ids])
M_all, _ = binary_matrix(B, ix, lambda w: wc[w] >= 2)
M_rare, _ = binary_matrix(B, ix, lambda w: 2 <= wc[w] <= 5)
n_all = np.sqrt(np.asarray(M_all.sum(1)).ravel()); n_all[n_all == 0] = 1
n_rare = np.sqrt(np.asarray(M_rare.sum(1)).ravel()); n_rare[n_rare == 0] = 1
# supervisor incidence
pl = sorted({p for t in ids for p in sup.get(t, ())}); pix = {p: k for k, p in enumerate(pl)}
r = [ix[t] for t in ids for p in sup.get(t, ())]; c = [pix[p] for t in ids for p in sup.get(t, ())]
P = sp.csr_matrix((np.ones(len(r), np.float32), (r, c)), shape=(len(ids), len(pl)))

# supervisor plausibility flags: span of all their supervised theses' years, institutions of their theses here
flag = {}
for p in pl:
    ys = [d['wyear'].get(w) for w in d['sup_all'].get(p, ()) if d['wyear'].get(w)]
    ins = {T[w]['inst'] for w in d['sup_all'].get(p, ()) if w in T}
    span = (max(ys) - min(ys)) if ys else 0
    flag[p] = dict(span=span, institutions=len(ins), flagged=bool(span > 45 or len(ins) > 3),
                   students_here=int(P[:, pix[p]].sum()))

# embeddings for English titles, computed by embed.py (torch is kept out of this process)
emb = np.load(OUT + '/emb.npy') if os.path.exists(OUT + '/emb.npy') else None
if emb is not None: assert emb.shape[0] == len(ids)
frames = []
for cc in sorted(set(ctry)):
    m = np.where(ctry == cc)[0]
    if len(m) < 30: continue
    vec = TfidfVectorizer(analyzer=lambda s: s, sublinear_tf=True, min_df=2)
    X = vec.fit_transform([tokens(T[ids[i]]['title'], lang[i]) for i in m])
    Tt = (X @ X.T).toarray().astype(np.float32)
    Sa = ((M_all[m] @ M_all[m].T).toarray() / np.outer(n_all[m], n_all[m])).astype(np.float32)
    Cr = (M_rare[m] @ M_rare[m].T).toarray().astype(np.float32)
    Sr = (Cr / np.outer(n_rare[m], n_rare[m])).astype(np.float32)
    Sib = (P[m] @ P[m].T).toarray()
    a, b = np.triu_indices(len(m), 1)
    dy = np.abs(year[m][a] - year[m][b])
    k = (dy <= 30) & (lang[m][a] == lang[m][b]) & (lang[m][a] != 'xx')
    a, b, dy = a[k], b[k], dy[k]
    f = pd.DataFrame(dict(i=m[a].astype(np.int32), j=m[b].astype(np.int32), country=cc, lang=lang[m][a],
                          dy=dy.astype(np.int16), same_inst=(inst[m][a] == inst[m][b]),
                          tsim=Tt[a, b], cos_all=Sa[a, b], cos_rare=Sr[a, b], n_rare_shared=Cr[a, b].astype(np.int16),
                          nshared_sup=Sib[a, b].astype(np.int8)))
    if emb is not None:
        es = np.full(len(a), np.nan, np.float32); en_ = (lang[m][a] == 'en')
        Em = emb[m] @ emb[m].T                      # country block, small
        es[en_] = Em[a[en_], b[en_]]; del Em
        f['esim'] = es
    frames.append(f); print(cc, len(m), len(f), int((f.nshared_sup > 0).sum()), file=sys.stderr)
pairs = pd.concat(frames, ignore_index=True)
pairs['sib'] = pairs.nshared_sup > 0
pairs['both_sup'] = (nsup[pairs.i] > 0) & (nsup[pairs.j] > 0)
pairs['cosup'] = (nsup[pairs.i] > 1) | (nsup[pairs.j] > 1)
lo = np.minimum(dband[pairs.i], dband[pairs.j]); hi = np.maximum(dband[pairs.i], dband[pairs.j])
pairs['dpair'] = (lo * 4 + hi).astype(np.int8)
pairs['dybin'] = (np.digitize(pairs.dy, DY_EDGES) - 1).astype(np.int8)
pairs['tfine'] = (np.digitize(pairs.tsim, T_FINE) - 1).astype(np.int8)
pairs['tcoarse'] = (np.digitize(pairs.tsim, T_COARSE) - 1).astype(np.int8)
pairs.to_parquet(OUT + '/pairs.parquet', index=False)
th = pd.DataFrame(dict(key=ids, diss=[T[t]['diss'] for t in ids], year=year, country=ctry, inst=inst, lang=lang,
                       depth=depth, dband=dband, nsup=nsup, sups=['|'.join(sorted(sup.get(t, ()))) for t in ids]))
th.to_parquet(OUT + '/theses.parquet', index=False)
json.dump(flag, open(OUT + '/supervisors.json', 'w'))
print(json.dumps(dict(theses=len(ids), pairs=len(pairs), sibling_pairs=int(pairs.sib.sum()),
                      langs=collections.Counter(lang).most_common(10))), file=sys.stderr)
