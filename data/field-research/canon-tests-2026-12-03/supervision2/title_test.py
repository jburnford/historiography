"""Supervision test with a citation-independent topic control: thesis titles (2026-12-03).

Reads the pair table from pairs.py. Each unordered sibling pair counts once. Two designs:

A. Stratified (exact matching on cells): a sibling pair's control value is the mean over all non-sibling pairs in
   the same cell (country x title language x year-gap bin x depth-band pair x title-similarity bin [x same
   institution]). Cells with fewer than 5 control pairs are dropped (coverage reported).
B. "At least as close by title": for each sibling pair (i, j) and each end i, controls are non-siblings c of i in
   the same country and language, within 5 years of i, in j's depth band, whose title similarity to i is >= that of
   j (optionally also at i's institution); the pair's control value is the mean of the two ends' control means.

Outcomes: cosine over cited works (all works cited by >= 2 theses; rare works cited by 2-5 theses), and whether
the pair shares any rare work. Intervals: 1,000 bootstrap resamples of supervisors (the pair's first shared
supervisor), pair-weighted and supervisor-equal. usage: title_test.py <work_dir> <out_dir>
"""
import sys, os, json, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import boot, T_COARSE_LAB

W, OUT = sys.argv[1], sys.argv[2]
pairs = pd.read_parquet(W + '/pairs.parquet'); th = pd.read_parquet(W + '/theses.parquet')
flags = json.load(open(W + '/supervisors.json'))
pairs['any_rare'] = (pairs.n_rare_shared > 0).astype(np.float32)
sups = [set(s.split('|')) if s else set() for s in th.sups]
sib = pairs[pairs.sib].copy()
shared = [sups[i] & sups[j] for i, j in zip(sib.i, sib.j)]
sib['clus'] = [min(s) for s in shared]
sib['flagged'] = [any(flags[p]['flagged'] for p in s) for s in shared]
# looser sensitivity flag: span > 30 years or >= 3 institutions
sib['flagged_loose'] = [any(flags[p]['span'] > 30 or flags[p]['institutions'] >= 3 for p in s) for s in shared]
inst = pd.factorize(th.inst)[0].astype(np.int32)
pairs['inst_key'] = np.where(pairs.same_inst, inst[pairs.i], -1).astype(np.int32)
sib['inst_key'] = np.where(sib.same_inst, inst[sib.i], -1).astype(np.int32)
en = pairs.lang == 'en'
if 'esim' in pairs:
    q = pairs.loc[en, 'esim'].quantile(np.linspace(0, 1, 21)[1:-1]).values
    pairs['ebin'] = np.where(en, np.digitize(pairs.esim.fillna(0), q), -1)
    sib['ebin'] = pairs.loc[sib.index, 'ebin']
    q5 = pairs.loc[en, 'esim'].quantile([.2, .4, .6, .8]).values
    sib['e5'] = np.where(sib.lang == 'en', np.digitize(sib.esim.fillna(0), q5), -1)
OUTC = ['cos_all', 'cos_rare', 'any_rare']


def strat(keys, sel=None, ctl_filter=None, min_ctl=5, by=None):
    c = pairs[~pairs.sib] if ctl_filter is None else pairs[~pairs.sib & ctl_filter]
    g = c.groupby(keys, observed=True)[OUTC].agg(['mean', 'count'])
    g.columns = [a + '_' + b for a, b in g.columns]
    s = sib if sel is None else sib[sel]
    m = s.join(g, on=keys, how='left')
    ok = m['cos_all_count'] >= min_ctl
    res = {'sibling_pairs': int(len(s)), 'kept': int(ok.sum()), 'coverage': round(float(ok.mean()), 3) if len(s) else None}
    m = m[ok]
    def one(mm):
        return {o: boot(mm[o], mm[o + '_mean'], mm.clus) for o in OUTC}
    if by is None: res.update(one(m))
    else: res['by'] = {str(k): dict(n=int(len(v)), **one(v)) for k, v in m.groupby(by)}
    return res


base = ['country', 'lang', 'dybin']
title = base + ['dpair', 'tfine']
d5 = sib.dy <= 5
R = {}
R['S0 no topic control (country, language, year gap)'] = strat(base, d5)
R['S0b no topic control, same institution flag'] = strat(base + ['same_inst'], d5)
R['S1 title tf-idf bins + depth bands'] = strat(title, d5)
R['S2 title + depth + same institution flag'] = strat(title + ['same_inst'], d5)
R['S2b S2, controls only pairs where both theses have a recorded supervisor'] = strat(title + ['same_inst'], d5, ctl_filter=pairs.both_sup)
R['S2c S2 without flagged supervisors (span > 45 y or > 3 institutions)'] = strat(title + ['same_inst'], d5 & ~sib.flagged)
R['S2d S2 without loosely flagged supervisors (span > 30 y or >= 3 institutions)'] = strat(title + ['same_inst'], d5 & ~sib.flagged_loose)
R['S3 title (coarse) + named institution'] = strat(['country', 'lang', 'dybin', 'inst_key', 'tcoarse'], d5)
if 'ebin' in pairs:
    R['S4 English titles: embedding (20 bins) + tf-idf (coarse) + depth + same institution'] = strat(
        ['country', 'dybin', 'dpair', 'ebin', 'tcoarse', 'same_inst'], d5 & (sib.lang == 'en'), ctl_filter=en)
    R['S4b English titles: embedding + tf-idf + named institution'] = strat(
        ['country', 'dybin', 'ebin', 'tcoarse', 'inst_key'], d5 & (sib.lang == 'en'), ctl_filter=en)
    R['S4c S4 without flagged supervisors'] = strat(
        ['country', 'dybin', 'dpair', 'ebin', 'tcoarse', 'same_inst'], d5 & (sib.lang == 'en') & ~sib.flagged, ctl_filter=en)
# dose-response by title similarity of the sibling pair (cells include that band, so controls are equally close)
sib['tband'] = [T_COARSE_LAB[k] for k in sib.tcoarse]
R['D1 by tf-idf title band (S2 cells)'] = strat(title + ['same_inst'], d5, by='tband')
if 'ebin' in pairs:
    R['D2 by embedding quintile, English (S4 cells)'] = strat(['country', 'dybin', 'dpair', 'ebin', 'tcoarse', 'same_inst'],
                                                             d5 & (sib.lang == 'en'), ctl_filter=en, by='e5')
if 'esim' in pairs:
    qf = pairs.loc[en, 'esim'].quantile([.5, .8, .9, .95, .98, .99, .995]).values
    pairs['efine'] = np.where(en, np.digitize(pairs.esim.fillna(0), qf), -1)
    sib['efine'] = pairs.loc[sib.index, 'efine']
    labf = {0: '<p50', 1: 'p50-80', 2: 'p80-90', 3: 'p90-95', 4: 'p95-98', 5: 'p98-99', 6: 'p99-99.5', 7: '>=p99.5'}
    sib['eflab'] = sib.efine.map(labf)
    R['D3 by fine embedding percentile (of all English same-country pairs), cells use the same bins + tf-idf coarse + depth + same institution'] = strat(
        ['country', 'dybin', 'dpair', 'efine', 'tcoarse', 'same_inst'], d5 & (sib.lang == 'en'), ctl_filter=en, by='eflab')
    R['D3b same, named institution instead of depth'] = strat(
        ['country', 'dybin', 'efine', 'tcoarse', 'inst_key'], d5 & (sib.lang == 'en'), ctl_filter=en, by='eflab')
# timing, co-supervision, country (S2 cells)
lab = {0: '0-1', 1: '2-3', 2: '4-5', 3: '6-8', 4: '9-12', 5: '13-20', 6: '21-30'}
sib['dylab'] = sib.dybin.map(lab)
R['TIME by year gap between siblings (S2 cells, all gaps <= 30)'] = strat(title + ['same_inst'], None, by='dylab')
R['TIME by year gap, without flagged supervisors'] = strat(title + ['same_inst'], ~sib.flagged, by='dylab')
sib['cosup_lab'] = np.where(sib.nshared_sup >= 2, 'share 2+ supervisors', np.where(sib.cosup, 'one shared, a thesis co-supervised', 'both single-supervised'))
R['COSUP (S2 cells)'] = strat(title + ['same_inst'], d5, by='cosup_lab')
R['COUNTRY (S2 cells)'] = strat(title + ['same_inst'], d5, by='country')
R['COUNTRY without flagged supervisors (S2 cells)'] = strat(title + ['same_inst'], d5 & ~sib.flagged, by='country')

# share of sibling pairs that are topically close by title, against same-institution non-siblings
c5 = pairs[(pairs.dy <= 5)]
R['title similarity distribution'] = {
    lab_: {'mean_tsim': round(float(x.tsim.mean()), 4), 'share_tsim_0': round(float((x.tsim == 0).mean()), 3),
           'share_tsim_ge_.2': round(float((x.tsim >= .2).mean()), 3), 'pairs': int(len(x))}
    for lab_, x in [('siblings', c5[c5.sib]), ('same institution non-siblings', c5[~c5.sib & c5.same_inst]),
                    ('other institution non-siblings', c5[~c5.sib & ~c5.same_inst])]}

# Design B: at least as close by title
dband = th.dband.values; rs = np.random.RandomState(11)
c = pairs[(~pairs.sib) & (pairs.dy <= 5)][['i', 'j', 'tsim', 'esim', 'same_inst'] + OUTC]
dirn = pd.concat([c.rename(columns={'i': 'f', 'j': 'o'}), c.rename(columns={'j': 'f', 'i': 'o'})], ignore_index=True)
dirn = dirn.sort_values('f', kind='stable'); fv = dirn.f.values
starts = np.searchsorted(fv, np.arange(len(th))); ends = np.searchsorted(fv, np.arange(len(th)), side='right')
o_v = dirn.o.values; t_v = dirn.tsim.values; e_v = dirn.esim.values; si_v = dirn.same_inst.values; Y = {o: dirn[o].values for o in OUTC}
rowsB = []; ctl_pairs = []
for (i, j, ts, es, lg, cl, fl), idx in zip(sib.loc[d5, ['i', 'j', 'tsim', 'esim', 'lang', 'clus', 'flagged']].itertuples(index=False), sib.index[d5]):
    rec = {'clus': cl, 'flagged': fl, 'en': lg == 'en', 'flagged_loose': sib.at[idx, 'flagged_loose'], 'country': sib.at[idx, 'country']}
    for inst_only in (False, True, 2, 3):   # 2/3 = English: embedding and tf-idf both at least as close (3: same institution)
        vals = {o: [] for o in OUTC}
        for f_, other in ((i, j), (j, i)):
            s_, e_ = starts[f_], ends[f_]
            k = (t_v[s_:e_] >= ts) & (dband[o_v[s_:e_]] == dband[other])
            if inst_only in (2, 3):
                if lg != 'en': continue
                k &= (e_v[s_:e_] >= es)
            if inst_only is True or inst_only == 3: k &= si_v[s_:e_]
            if k.sum() == 0: continue
            for o in OUTC: vals[o].append(Y[o][s_:e_][k].mean())
            if inst_only is False:
                pick = s_ + rs.choice(np.where(k)[0]); ctl_pairs.append((f_, int(o_v[pick]), int(idx)))
        for o in OUTC:
            rec[f'ctl{int(inst_only)}_{o}'] = np.mean(vals[o]) if vals[o] else np.nan
    for o in OUTC: rec[o] = pairs.at[idx, o]
    rowsB.append(rec)
B = pd.DataFrame(rowsB)
for inst_only in (False, True, 2, 3):
    for flg in (False, True, 'loose'):
        name = 'B at-least-as-close ' + ('title (tf-idf)' if inst_only in (False, True) else 'title, English: embedding AND tf-idf') + \
               (', same institution' if inst_only in (True, 3) else '') + (', without flagged supervisors' if flg is True else (', without loosely flagged supervisors' if flg == 'loose' else ''))
        res = {}
        for o in OUTC:
            k = B[f'ctl{int(inst_only)}_{o}'].notna() & (~B.flagged if flg is True else (~B.flagged_loose if flg == 'loose' else True))
            res[o] = boot(B.loc[k, o], B.loc[k, f'ctl{int(inst_only)}_{o}'], B.loc[k, 'clus'])
        if flg is False:
            k = B[f'ctl{int(inst_only)}_cos_all'].notna()
            res['by_country'] = {cc: {o: boot(B.loc[k & (B.country == cc), o], B.loc[k & (B.country == cc), f'ctl{int(inst_only)}_{o}'],
                                              B.loc[k & (B.country == cc), 'clus']) for o in OUTC} for cc in ('US', 'CA', 'GB', 'BR', 'FR')}
        res['coverage'] = round(float(B[f'ctl{int(inst_only)}_cos_all'].notna().mean() if inst_only in (False, True) else B.loc[B.en, f'ctl{int(inst_only)}_cos_all'].notna().mean()), 3)
        R[name] = res
pd.DataFrame(ctl_pairs, columns=['i', 'c', 'sib_row']).to_parquet(W + '/control_pairs.parquet', index=False)
sib[['i', 'j', 'clus', 'flagged', 'dy', 'tsim', 'same_inst']].to_parquet(W + '/sibling_pairs.parquet')
fl = [p for p, v in flags.items() if v['flagged']]
R['flagged supervisors'] = {'loose_flag_sibling_pairs': int(sib.flagged_loose.sum()), 'supervisors_with_students_here': len(flags), 'flagged': len(fl),
                            'sibling_pairs_with_a_flagged_shared_supervisor': int(sib.flagged.sum()), 'sibling_pairs': int(len(sib))}
R['sibling pairs by country (all gaps)'] = sib.country.value_counts().to_dict()
json.dump(R, open(OUT + '/title-test.json', 'w'), indent=1, default=str)
print(json.dumps({k: (v.get('cos_all') if isinstance(v, dict) and 'cos_all' in v else None) for k, v in R.items()}, indent=0, default=str))
