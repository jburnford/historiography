"""Task 1 (2026-12-03): same-supervisor test with controls matched on thesis title CODES (period, region, subfield).

Reuses the pair table of ../supervision2 (pairs.py -> _work/pairs.parquet, theses.parquet): every unordered pair
of the 11,131 theses (>= 20 cited works) in the same country and title language, <= 30 years apart, with cosine
similarity over all works cited by >= 2 theses (cos_all), over rare works cited by 2-5 theses (cos_rare), number of
rare works shared, after removing every work written or edited by either author or any supervisor of either thesis.

Matching conditions on a pair (codes from ../thesis-topics/topics.csv; 'not_determinable' never matches):
  a  = share >= 1 period code AND >= 1 region code AND >= 1 subfield code (primary or secondary)
  b  = a AND same primary subfield
  c  = b AND same institution
  (also a_inst = a AND same institution, and strict 'codes' variants below)

Design X (anchor, main): for each sibling pair (i, j) within 5 years that itself meets the condition, and each end i,
  controls are non-siblings k of i: same country and language (pair table), within 5 years of i, in j's
  bibliography-depth band, and the pair (i, k) meets the same condition. Strict variant '+codes': k also carries every
  period, region and subfield code that i and j share. Pair control = mean of its two ends' control means.
Design S (stratified, check): sibling pairs meeting the condition vs the mean of non-sibling pairs meeting it in the
  same cell (country x language x year-gap bin x depth-band pair [x same institution]); for b, cells also by the
  primary subfield code.
Selection side: share of pairs meeting each condition, siblings vs non-siblings (same / other institution), <= 5 years.
Intervals: 1,000 bootstrap resamples of supervisors (pair -> its first shared supervisor), pair-weighted and
supervisor-equal (common.boot from ../supervision2).

usage: sup_codes.py   (writes sup-codes.json beside this file)
"""
import sys, os, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'supervision2'))
from codes import load_topics, popcount
from common import boot

W = os.path.join(HERE, '..', 'supervision2', '_work')
cols = ['i', 'j', 'country', 'lang', 'dy', 'same_inst', 'tsim', 'esim', 'cos_all', 'cos_rare', 'n_rare_shared', 'nshared_sup',
        'sib', 'both_sup', 'dpair', 'dybin']
pairs = pd.read_parquet(W + '/pairs.parquet', columns=cols)
pairs = pairs[pairs.dy <= 5].reset_index(drop=True)
th = pd.read_parquet(W + '/theses.parquet')
top, vocab = load_topics()
top = top.set_index('id').loc[th.diss]
PM, RM, SM = top.pmask.values, top.rmask.values, top.smask.values
PRIM, HIGH, FLAG = top.prim.values, top.high.values, top.flagged.values
INST = pd.factorize(th.inst)[0]
dband = th.dband.values
i, j = pairs.i.values, pairs.j.values
sp_ = (PM[i] & PM[j]) != 0; sr = (RM[i] & RM[j]) != 0; ss = (SM[i] & SM[j]) != 0
pairs['a'] = sp_ & sr & ss
pairs['b'] = pairs.a & (PRIM[i] == PRIM[j]) & (PRIM[i] >= 0)
pairs['c'] = pairs.b & pairs.same_inst
pairs['a_inst'] = pairs.a & pairs.same_inst
pairs['sp'] = sp_; pairs['sr'] = sr; pairs['ss'] = ss
pairs['sameprim'] = (PRIM[i] == PRIM[j]) & (PRIM[i] >= 0)
pairs['nshared'] = sp_.astype(np.int8) + sr + ss
pairs['bothhigh'] = HIGH[i] & HIGH[j]
pairs['noflag'] = ~FLAG[i] & ~FLAG[j]
pairs['any_rare'] = (pairs.n_rare_shared > 0).astype(np.float32)
OUTC = ['cos_all', 'cos_rare', 'any_rare']
sups = [set(s.split('|')) if s else set() for s in th.sups]
sib = pairs[pairs.sib].copy()
sib['clus'] = [min(sups[a] & sups[b]) for a, b in zip(sib.i, sib.j)]
print('pairs <=5y', len(pairs), 'sibling pairs', len(sib), file=sys.stderr)
R = {'n_pairs_within_5y': int(len(pairs)), 'n_sibling_pairs_within_5y': int(len(sib)),
     'n_supervisors': int(sib.clus.nunique())}

# ---------------- selection side: how often pairs meet each condition ----------------
def shares(df):
    return {k: round(float(df[k].mean()), 4) for k in ('sp', 'sr', 'ss', 'sameprim', 'a', 'b', 'a_inst', 'c')} | {'pairs': int(len(df))}
nons = pairs[~pairs.sib]
sel = {'siblings': shares(sib), 'non-siblings, same institution': shares(nons[nons.same_inst]),
       'non-siblings, other institution': shares(nons[~nons.same_inst])}
# bootstrap the sibling shares over supervisors, ratio to same-institution non-sibling share
for k in ('sp', 'sr', 'ss', 'sameprim', 'a', 'b'):
    base = float(nons.loc[nons.same_inst, k].mean())
    b_ = boot(sib[k].astype(float), np.full(len(sib), base), sib.clus)
    sel['siblings'][k + '_ci'] = [round(x * base, 4) for x in b_['ci']]
    sel['siblings'][k + '_ratio_to_same_inst'] = b_['ratio']
    sel['siblings'][k + '_ratio_to_same_inst_ci'] = b_['ci']
    sel['siblings'][k + '_eq'] = round(b_['ratio_sup_equal'] * base, 4)
# by country
sel['by_country'] = {cc: {'siblings': shares(sib[sib.country == cc]),
                          'same_inst_nonsib': shares(nons[(nons.country == cc) & nons.same_inst])} for cc in ('US', 'CA', 'GB', 'BR', 'FR')}
sel['siblings_high_confidence_both'] = shares(sib[sib.bothhigh])
sel['same_inst_nonsib_high_confidence_both'] = shares(nons[nons.same_inst & nons.bothhigh])
R['selection'] = sel

# ---------------- design X: anchor controls ----------------
c = nons[['i', 'j', 'tsim', 'esim', 'same_inst', 'a', 'b', 'c', 'a_inst'] + OUTC]
dirn = pd.concat([c.rename(columns={'i': 'f', 'j': 'o'}), c.rename(columns={'j': 'f', 'i': 'o'})], ignore_index=True)
dirn = dirn.sort_values('f', kind='stable'); fv = dirn.f.values
n = len(th)
starts = np.searchsorted(fv, np.arange(n)); ends = np.searchsorted(fv, np.arange(n), side='right')
o_v = dirn.o.values; Y = {o: dirn[o].values for o in OUTC}
CV = {k: dirn[k].values for k in ('a', 'b', 'c', 'a_inst', 'same_inst')}
t_v = dirn.tsim.values; e_v = dirn.esim.values
del dirn, c

# designs: name -> (pair condition column for sibling and controls, strict codes?, extra)
DES = [('a', 'a', False, None), ('a_inst', 'a_inst', False, None), ('b', 'b', False, None), ('c', 'c', False, None),
       ('a+codes', 'a', True, None), ('b+codes', 'b', True, None), ('c+codes', 'c', True, None),
       ('c+tfidf', 'c', False, 'tfidf'), ('c+codes+tfidf', 'c', True, 'tfidf'),
       ('c+codes+tfidf+emb (English)', 'c', True, 'emb')]
rows = []
for idx, (a_, b_, lg, cl, cc, dy) in zip(sib.index, sib[['i', 'j', 'lang', 'clus', 'country', 'dy']].itertuples(index=False)):
    rec = {'idx': idx, 'clus': cl, 'country': cc, 'lang': lg}
    shP = PM[a_] & PM[b_]; shR = RM[a_] & RM[b_]; shS = SM[a_] & SM[b_]
    ts = sib.at[idx, 'tsim']; es = sib.at[idx, 'esim']
    for name, cond, strict, extra in DES:
        if not sib.at[idx, cond] or (extra == 'emb' and lg != 'en'):
            continue
        vals = {o: [] for o in OUTC}; nctl = []
        for f_, other in ((a_, b_), (b_, a_)):
            s_, e_ = starts[f_], ends[f_]
            if e_ <= s_: continue
            oo = o_v[s_:e_]
            k = CV[cond][s_:e_] & (dband[oo] == dband[other])
            if strict:
                k &= ((PM[oo] & shP) == shP) & ((RM[oo] & shR) == shR) & ((SM[oo] & shS) == shS)
            if extra in ('tfidf', 'emb'): k &= t_v[s_:e_] >= ts
            if extra == 'emb': k &= e_v[s_:e_] >= es
            if not k.any(): continue
            nctl.append(int(k.sum()))
            for o in OUTC: vals[o].append(Y[o][s_:e_][k].mean())
        for o in OUTC: rec[f'{name}|{o}'] = np.mean(vals[o]) if vals[o] else np.nan
        rec[f'{name}|nctl'] = np.mean(nctl) if nctl else np.nan
    rows.append(rec)
X = pd.DataFrame(rows).set_index('idx')
for o in OUTC: X[o] = sib.loc[X.index, o].values
for k in ('bothhigh', 'noflag', 'same_inst', 'dy'): X[k] = sib.loc[X.index, k].values


def run(name, sel=None):
    k = X[f'{name}|cos_all'].notna()
    if sel is not None: k &= sel
    if k.sum() < 30: return None
    res = {o: boot(X.loc[k, o], X.loc[k, f'{name}|{o}'], X.loc[k, 'clus']) for o in OUTC}
    cond = dict((d[0], d[1]) for d in DES)[name]
    elig = sib[cond] if 'emb' not in name else (sib[cond] & (sib.lang == 'en'))
    res['sibling_pairs_meeting_condition'] = int(elig.sum())
    res['with_controls'] = int(k.sum())
    res['median_controls_per_end'] = float(X.loc[k, f'{name}|nctl'].median())
    return res


RX = {}
for name, *_ in DES:
    RX[name] = run(name)
    if RX[name] is None:
        RX[name] = {'too_few_pairs_with_controls': int(X[f'{name}|cos_all'].notna().sum())}; continue
    RX[name]['by_country'] = {cc: run(name, X.country == cc) for cc in ('US', 'CA', 'GB', 'BR', 'FR', 'DE', 'MX', 'SE')}
    RX[name]['English titles'] = run(name, X.lang == 'en')
    RX[name]['both high confidence'] = run(name, X.bothhigh)
    RX[name]['no not-history/uninformative flag'] = run(name, X.noflag)
R['design_X_anchor'] = RX

# ---------------- design S: stratified cells ----------------
def strat(keys, cond, min_ctl=5):
    cc_ = pairs[~pairs.sib & pairs[cond]]
    g = cc_.groupby(keys, observed=True)[OUTC].agg(['mean', 'count'])
    g.columns = [a + '_' + b for a, b in g.columns]
    s = sib[sib[cond]]
    m = s.join(g, on=keys, how='left'); ok = m['cos_all_count'] >= min_ctl
    res = {'sibling_pairs': int(len(s)), 'kept': int(ok.sum())}
    m = m[ok]
    res.update({o: boot(m[o], m[o + '_mean'], m.clus) for o in OUTC})
    return res
pairs['primkey'] = np.where(pairs.b, PRIM[pairs.i.values], -1); sib['primkey'] = pairs.loc[sib.index, 'primkey']
base = ['country', 'lang', 'dybin', 'dpair']
R['design_S_stratified'] = {
    'a':strat(base, 'a'), 'a + same institution': strat(base + ['same_inst'], 'a'),
    'b (cells by primary code)': strat(base + ['primkey'], 'b'),
    'c (cells by primary code, same institution)': strat(base + ['primkey', 'same_inst'], 'c')}
pairs['true_'] = True; sib['true_'] = True
R['design_S_stratified']['none (country, language, gap, depth)'] = strat(base, 'true_')
R['design_S_stratified']['none + same institution'] = strat(base + ['same_inst'], 'true_')

# ---------------- dose: number of shared facets (0-3), same institution, stratified ----------------
dose = {}
for kf in range(4):
    pairs['_k'] = pairs.nshared == kf; sib['_k'] = sib.nshared == kf
    dose[str(kf)] = strat(base + ['same_inst'], '_k')
R['dose_shared_facets_stratified'] = dose

json.dump(R, open(os.path.join(HERE, 'sup-codes.json'), 'w'), indent=1, default=str)
print('done', file=sys.stderr)
