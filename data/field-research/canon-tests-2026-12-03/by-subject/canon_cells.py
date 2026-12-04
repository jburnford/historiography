"""Task 2 (2026-12-03): is there a shared canon across subjects?

Population: English-language History PhDs (US, GB, CA outside Quebec), 2010-2025, thesis citations only
(_work/people.parquet from build_people.py), theses with >= D cited keyed people. Subject cells from the title codes
(../thesis-topics/topics.csv): primary subfield; each period code; each region code ('not_determinable' excluded);
only cells with >= MINCELL theses.

Equal bibliography depth: a thesis citing L people contributes D/L to each person it cites, which is the chance
that the person survives if the bibliography is cut to D people at random. 'Reach at depth D' of a person in a set
of theses = mean of that quantity (the share of theses that would cite the person with D-name bibliographies).
Full-depth reach (share of theses citing the person at all) is reported beside it.

Part A, named people (one split, seed 0, then the halves swapped as a check):
  the top N people by reach at depth D are picked in half A (all theses, pooled); every measure is taken in half B.
  Per cell, reach at depth D and full-depth reach. Equal thesis numbers: REPS draws of NEQ theses per cell from
  half B; per draw, a person's minimum cell reach, number of cells at or above thresholds, share of the person's
  summed cell reach held by the top cell, and effective number of cells (1 / sum of squared shares). The null
  draws NEQ random half-B theses per 'cell' (same number of cells), so the null has the same thesis numbers and no
  subject structure.
Part B, list transfer at equal pick size: per resample, a new random split; in half A each cell's top K list is
  picked on exactly P theses of that cell, and a pooled list on P theses drawn from all of half A; each list is
  measured on NEQ theses of every cell in half B. A second pooled list is picked on the whole of half A (about 2,600
  theses; unequal pick size, an upper benchmark for a general list). Measures: share of a thesis's cited people on the list (%), and
  reach at depth D (chance a D-name cut keeps at least one list member, exact).

usage: canon_cells.py [D=25] [P=40]   writes canon-cells-D{D}-P{P}.json, canon-names-D{D}.csv,
       canon-names-cells-D{D}.csv, _work/transfer-D{D}-P{P}.npz
"""
import sys, os, json, collections
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.special import gammaln
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from codes import load_topics

D = int(sys.argv[1]) if len(sys.argv) > 1 else 25
P = int(sys.argv[2]) if len(sys.argv) > 2 else 40
NEQ = P; MINCELL = 2 * P + 20 if P > 40 else 100
TOPN, K, REPS_A, REPS_B = 100, 25, 200, 200
THRESH = [0.01, 0.02, 0.04]

pp = pd.read_parquet(HERE + '/_work/people.parquet')
cnt = pp.groupby('item').person.size()
pp = pp[pp.item.isin(cnt[cnt >= D].index)]
items = sorted(pp.item.unique()); ix = {k: n for n, k in enumerate(items)}
persons = sorted(pp.person.unique()); px = {k: n for n, k in enumerate(persons)}
M = sp.csr_matrix((np.ones(len(pp), np.float32), (pp.item.map(ix).values, pp.person.map(px).values)),
                  shape=(len(items), len(persons)))
L = np.asarray(M.sum(1)).ravel()
Wx = sp.diags((D / L).astype(np.float32)) @ M            # expected inclusion at depth D
Wx = Wx.tocsr()
meta = pp.groupby('item')[['diss', 'country', 'year']].first().loc[items]
top, vocab = load_topics(); top = top.set_index('id').loc[meta.diss.values]
ND = 'not_determinable'
def labels(col, multi):
    return [[c for c in (s.split('|') if multi else [s]) if c and c != ND] for s in top[col].values]
DIMS = {'subfield': labels('primary', False), 'period': labels('periods', True), 'region': labels('regions', True)}
CELLS = {}
for dim, labs in DIMS.items():
    m = collections.defaultdict(list)
    for t, ls in enumerate(labs):
        for c in ls: m[c].append(t)
    CELLS[dim] = {c: np.array(v) for c, v in sorted(m.items()) if len(v) >= MINCELL}
print('theses', len(items), 'people', len(persons), {d: len(v) for d, v in CELLS.items()}, file=sys.stderr)
names = pd.read_parquet('/home/jic823/historiography/build/graph/person.parquet', columns=['key', 'label']).set_index('key').label


def lchoose(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


def reach_list(rows, lst_mask):
    """per thesis: share of cited people on the list, and chance a D-name cut keeps >= 1 list member."""
    sub = M[rows]
    k = np.asarray(sub[:, lst_mask].sum(1)).ravel(); Lr = L[rows]
    share = k / Lr
    miss = np.where(Lr - k >= D, np.exp(lchoose(Lr - k, D) - lchoose(Lr, D)), 0.0)
    return share, 1 - miss


out = {'D': D, 'P': P, 'NEQ': NEQ, 'MINCELL': MINCELL, 'theses': len(items), 'people': len(persons),
       'by_country': meta.country.value_counts().to_dict(),
       'cells': {d: {c: int(len(v)) for c, v in cs.items()} for d, cs in CELLS.items()}}

# ---------------- Part A: named people ----------------
def part_a(seed, swap=False):
    rs = np.random.RandomState(seed)
    perm = rs.permutation(len(items)); A, B = np.sort(perm[: len(items) // 2]), np.sort(perm[len(items) // 2:])
    if swap: A, B = B, A
    rA = np.asarray(Wx[A].mean(0)).ravel()
    order = np.lexsort((rs.rand(len(rA)), -rA))[:TOPN]
    inB = np.zeros(len(items), bool); inB[B] = True
    WB = Wx[:, order].toarray(); MB = M[:, order].toarray()   # n_items x TOPN, small
    rows, cellrows = [], []
    res = {'top': [persons[o] for o in order]}
    for dim, cs in CELLS.items():
        cl = [c for c, v in cs.items() if inB[v].sum() >= NEQ]
        mem = {c: cs[c][inB[cs[c]]] for c in cl}
        for c in cl:
            for r, o in enumerate(order):
                cellrows.append(dict(dim=dim, cell=c, n_theses_halfB=int(len(mem[c])), person=persons[o],
                                     reach_D=round(float(WB[mem[c], r].mean()), 5), reach_full=round(float(MB[mem[c], r].mean()), 5)))
        Bidx = np.where(inB)[0]
        stats = {k: [] for k in ('min', 'eff', 'topshare', 'null_min', 'null_eff', 'null_topshare')}
        for t in THRESH: stats[f'ge{t}'] = []; stats[f'null_ge{t}'] = []
        for rep in range(REPS_A):
            R = np.stack([WB[rs.choice(mem[c], NEQ, replace=False)].mean(0) for c in cl])       # cells x TOPN
            N0 = np.stack([WB[rs.choice(Bidx, NEQ, replace=False)].mean(0) for c in cl])
            for pre, X in (('', R), ('null_', N0)):
                tot = X.sum(0); s = X / np.where(tot > 0, tot, np.nan)      # a person unseen in every cell of a draw -> nan
                stats[pre + 'min'].append(X.min(0)); stats[pre + 'eff'].append(1 / (s ** 2).sum(0)); stats[pre + 'topshare'].append(s.max(0))
                for t in THRESH: stats[pre + f'ge{t}'].append((X >= t).mean(0))
        st = {k: np.array(v) for k, v in stats.items()}
        for r, o in enumerate(order):
            cr = {c: float(WB[mem[c], r].mean()) for c in cl}
            best = max(cr, key=cr.get); worst = min(cr, key=cr.get)
            d_ = dict(dim=dim, person=persons[o], label=names.get(persons[o], ''), rank=r + 1,
                      reach_D_pickhalf=round(float(rA[o]), 5), reach_D=round(float(WB[B, r].mean()), 5),
                      reach_full=round(float(MB[B, r].mean()), 4), n_cells=len(cl),
                      best_cell=best, best=round(cr[best], 5), worst_cell=worst, worst=round(cr[worst], 5),
                      median_cell=round(float(np.median(list(cr.values()))), 5))
            for k, v in st.items(): d_[k] = round(float(np.nanmean(v[:, r])), 4)
            d_['eff_share_of_cells'] = round(d_['eff'] / len(cl), 3); d_['null_eff_share_of_cells'] = round(d_['null_eff'] / len(cl), 3)
            rows.append(d_)
        res[dim] = {'cells_used': cl}
    return pd.DataFrame(rows), pd.DataFrame(cellrows), res


dfA, cellA, resA = part_a(0)
dfA2, _, resA2 = part_a(0, swap=True)
ov = len(set(resA['top']) & set(resA2['top']))
out['named'] = {'top_overlap_between_halves': ov,
                'cells_used': {d: resA[d]['cells_used'] for d in CELLS}}
dfA.to_csv(HERE + f'/canon-names-D{D}.csv', index=False)
cellA.to_csv(HERE + f'/canon-names-cells-D{D}.csv', index=False)
dfA2.to_csv(HERE + f'/_work/canon-names-D{D}-swapped.csv', index=False)
# stability of the breadth measure between the two directions, for names in both lists
mm = dfA.merge(dfA2, on=['dim', 'person'], suffixes=('', '_sw'))
out['named']['breadth_corr_between_directions'] = {d: round(float(np.corrcoef(g.eff, g.eff_sw)[0, 1]), 3) for d, g in mm.groupby('dim')}

# ---------------- Part B: list transfer at equal pick size ----------------
TR = {}
for dim, cs in CELLS.items():
    cl = list(cs); nc = len(cl)
    share = np.full((REPS_B, nc + 2, nc), np.nan, np.float32); reach = np.full_like(share, np.nan)
    rs = np.random.RandomState(100 + list(CELLS).index(dim))
    for rep in range(REPS_B):
        perm = rs.permutation(len(items)); inA = np.zeros(len(items), bool); inA[perm[: len(items) // 2]] = True
        lists = []
        for c in cl + ['__pooled__']:
            pool = np.where(inA)[0] if c == '__pooled__' else cs[c][inA[cs[c]]]
            if len(pool) < P: lists.append(None); continue
            pick = rs.choice(pool, P, replace=False)
            sc = np.asarray(Wx[pick].sum(0)).ravel()
            o = np.lexsort((rs.rand(len(sc)), -sc))[:K]
            mk = np.zeros(len(persons), bool); mk[o] = True; lists.append(mk)
        lists = [lists[-1]] + lists[:-1]            # index 0 = pooled list (P theses), 1..nc = cell lists
        sc = np.asarray(Wx[np.where(inA)[0]].sum(0)).ravel()        # index nc+1 = pooled list on the whole of half A
        o = np.lexsort((rs.rand(len(sc)), -sc))[:K]; mk = np.zeros(len(persons), bool); mk[o] = True; lists.append(mk)
        for j, c in enumerate(cl):
            pool = cs[c][~inA[cs[c]]]
            if len(pool) < NEQ: continue
            mrows = rs.choice(pool, NEQ, replace=False)
            for i, mk in enumerate(lists):
                if mk is None: continue
                s_, r_ = reach_list(mrows, mk); share[rep, i, j] = s_.mean() * 100; reach[rep, i, j] = r_.mean() * 100
    np.savez_compressed(HERE + f'/_work/transfer-{dim}-D{D}-P{P}.npz', share=share, reach=reach, cells=np.array(cl))
    def summ(X):
        own = np.array([X[:, 1 + j, j] for j in range(nc)]).T                   # reps x cells
        other = np.array([np.nanmean(np.delete(X[:, 1 + j, :], j, axis=1), axis=1) for j in range(nc)]).T  # list j measured elsewhere
        pooled = X[:, 0, :]; pfull = X[:, nc + 1, :]
        # contrasts per resample, averaged over cells
        f = lambda v: [round(float(np.nanpercentile(v, 2.5)), 3), round(float(np.nanpercentile(v, 97.5)), 3)]
        d = {'own_mean': round(float(np.nanmean(own)), 3), 'own_ci': f(np.nanmean(own, 1)),
             'elsewhere_mean': round(float(np.nanmean(other)), 3), 'elsewhere_ci': f(np.nanmean(other, 1)),
             'pooled_mean': round(float(np.nanmean(pooled)), 3), 'pooled_ci': f(np.nanmean(pooled, 1)),
             'own_over_elsewhere': round(float(np.nanmean(own) / np.nanmean(other)), 2),
             'own_over_elsewhere_ci': f(np.nanmean(own, 1) / np.nanmean(other, 1)),
             'pooled_over_own': round(float(np.nanmean(pooled) / np.nanmean(own)), 2),
             'pooled_over_own_ci': f(np.nanmean(pooled, 1) / np.nanmean(own, 1)),
             'pooled_wholehalf_mean': round(float(np.nanmean(pfull)), 3), 'pooled_wholehalf_ci': f(np.nanmean(pfull, 1)),
             'pooled_wholehalf_over_own': round(float(np.nanmean(pfull) / np.nanmean(own)), 2),
             'pooled_wholehalf_over_own_ci': f(np.nanmean(pfull, 1) / np.nanmean(own, 1))}
        d['per_cell'] = {c: {'own': round(float(np.nanmean(own[:, j])), 3), 'list_elsewhere': round(float(np.nanmean(other[:, j])), 3),
                             'pooled_here': round(float(np.nanmean(pooled[:, j])), 3), 'pooled_wholehalf_here': round(float(np.nanmean(pfull[:, j])), 3),
                             'others_lists_here': round(float(np.nanmean(np.delete(X[:, 1:nc + 1, j], j, axis=1))), 3)} for j, c in enumerate(cl)}
        return d
    TR[dim] = {'cells': cl, 'share_pct': summ(share), 'reach_pct': summ(reach)}
    print(dim, TR[dim]['share_pct']['own_mean'], TR[dim]['share_pct']['elsewhere_mean'], TR[dim]['share_pct']['pooled_mean'], file=sys.stderr)
out['transfer'] = TR
json.dump(out, open(HERE + f'/canon-cells-D{D}-P{P}.json', 'w'), indent=1, default=str)
print('done', file=sys.stderr)
