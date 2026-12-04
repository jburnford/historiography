"""Task 2, last part (2026-12-03): share of thesis pairs that cite at least one common top-100 name, for pairs in the
same vs different subject (cf. ../pairwise_sharing.py).

Population as canon_cells.py (English-language History PhDs, US/GB/CA outside Quebec, 2010-2025, thesis citations
only, >= D cited keyed people). Per resample (REPS): theses split at random into halves A and B; every thesis cut to
D cited people drawn at random; top 100 = people with the widest reach in half A; measured on half B (capped at CAP
theses): share of pairs of B theses sharing at least one top-100 person, and at least one person of any kind,
grouped by whether the pair has the same primary subfield / shares any subfield code / shares a period code / shares
a region code / same country. Codes from ../thesis-topics/topics.csv ('not_determinable' never shared).
usage: pair_share.py [D=25]   writes pair-share-D{D}.json
"""
import sys, os, json
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from codes import load_topics

D = int(sys.argv[1]) if len(sys.argv) > 1 else 25
TOP, REPS, CAP = 100, 20, 2500
pp = pd.read_parquet(HERE + '/_work/people.parquet')
cnt = pp.groupby('item').person.size(); pp = pp[pp.item.isin(cnt[cnt >= D].index)]
items = sorted(pp.item.unique()); ix = {k: n for n, k in enumerate(items)}
persons = sorted(pp.person.unique()); px = {k: n for n, k in enumerate(persons)}
cited = [[] for _ in items]
for it, p in zip(pp.item.map(ix).values, pp.person.map(px).values): cited[it].append(p)
cited = [np.array(c) for c in cited]
meta = pp.groupby('item')[['diss', 'country']].first().loc[items]
top, _ = load_topics(); top = top.set_index('id').loc[meta.diss.values]
PM, RM, SM, PRIM = top.pmask.values, top.rmask.values, top.smask.values, top.prim.values
CTRY = pd.factorize(meta.country)[0]

res = []
for seed in range(REPS):
    rs = np.random.default_rng(seed)
    perm = rs.permutation(len(items)); half = len(items) // 2
    A, B = perm[:half], perm[half:][:CAP]
    samp = {t: rs.choice(cited[t], D, replace=False) for t in np.concatenate([A, B])}
    reachA = np.bincount(np.concatenate([samp[t] for t in A]), minlength=len(persons))
    canon = np.lexsort((rs.random(len(persons)), -reachA))[:TOP]
    r = np.repeat(np.arange(len(B)), D); c = np.concatenate([samp[t] for t in B])
    Mb = sp.csr_matrix((np.ones(len(r), np.float32), (r, c)), shape=(len(B), len(persons)))
    cm = np.zeros(len(persons), bool); cm[canon] = True
    Sc = (Mb[:, cm] @ Mb[:, cm].T).toarray() > 0
    Sa = (Mb @ Mb.T).toarray() > 0
    iu = np.triu_indices(len(B), 1)
    a_, b_ = B[iu[0]], B[iu[1]]
    sc, sa = Sc[iu], Sa[iu]; del Sc, Sa
    G = {'same primary subfield': (PRIM[a_] == PRIM[b_]) & (PRIM[a_] >= 0),
         'share any subfield code': (SM[a_] & SM[b_]) != 0,
         'share a period code': (PM[a_] & PM[b_]) != 0,
         'share a region code': (RM[a_] & RM[b_]) != 0,
         'same country': CTRY[a_] == CTRY[b_]}
    G['period + region + any subfield'] = G['share any subfield code'] & G['share a period code'] & G['share a region code']
    nsh = G['share any subfield code'].astype(int) + G['share a period code'] + G['share a region code']
    row = {'all_canon': sc.mean(), 'all_any': sa.mean()}
    for g, m in G.items():
        row[g + '|yes|canon'] = sc[m].mean(); row[g + '|no|canon'] = sc[~m].mean()
        row[g + '|yes|any'] = sa[m].mean(); row[g + '|no|any'] = sa[~m].mean(); row[g + '|yes|share_of_pairs'] = m.mean()
    sc_ = G['same country']
    for g in ('same primary subfield', 'share any subfield code', 'share a period code', 'share a region code'):
        m = G[g]
        row[g + ' (same-country pairs)|yes|canon'] = sc[m & sc_].mean(); row[g + ' (same-country pairs)|no|canon'] = sc[~m & sc_].mean()
    for k in range(4):
        row[f'facets shared={k}|canon'] = sc[nsh == k].mean(); row[f'facets shared={k}|any'] = sa[nsh == k].mean()
        row[f'facets shared={k}|share_of_pairs'] = (nsh == k).mean()
    res.append(row); print(seed, round(row['all_canon'], 4), file=sys.stderr)
df = pd.DataFrame(res)
out = {'D': D, 'theses': len(items), 'reps': REPS, 'B_cap': CAP}
for col in df.columns:
    v = df[col].values
    out[col] = [round(float(v.mean()), 5), round(float(np.percentile(v, 2.5)), 5), round(float(np.percentile(v, 97.5)), 5)]
for g in ('same primary subfield', 'share any subfield code', 'share a period code', 'share a region code', 'same country',
          'period + region + any subfield', 'same primary subfield (same-country pairs)', 'share any subfield code (same-country pairs)',
          'share a period code (same-country pairs)', 'share a region code (same-country pairs)'):
    v = df[g + '|yes|canon'] / df[g + '|no|canon']
    out[g + '|ratio canon'] = [round(float(v.mean()), 3), round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
json.dump(out, open(HERE + f'/pair-share-D{D}.json', 'w'), indent=1)
print('done', file=sys.stderr)
