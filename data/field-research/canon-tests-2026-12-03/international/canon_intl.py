"""Shared and national canons by country, split-resampled (2026-12-03). Reads theses.parquet / hits.parquet
(build_base.py) and ../people-classes/people.csv. Counts only.

Usable thesis: >= 10 distinct keyed people cited (>= 25 in mode d25). In every resample r and for every
country c in the design:
  pick_c   = P random usable theses of c (P equal across countries)
  half2_c  = another P theses of c, disjoint from pick_c (within-country ceiling only)
  held_c   = all usable theses of c not in pick_c
  list_c   = top K (100) people by number of pick_c theses citing them, random tie-breaks
Mode d25: every thesis is cut to 25 random people (fresh draw each resample), in pick and held-out alike.
Outputs ({tag}-*.csv; intervals = 2.5 / 97.5 percentiles over resamples):
  overlap   |list_a & list_b| for every pair; the diagonal rows are the ceiling |list_c & list(half2_c)|
  lists     per country and person: share of resamples in the top K, mean rank when in
  core      per person: share of resamples in every country's top K
  reach     list of country a measured on held_b: reach (share of theses citing >= 1 member),
            mean members cited per thesis, share of the thesis's people that are members
  overrep   people over-represented in c: selected per resample on pick halves by reach ratio
            (c reach / mean reach of the other countries, +0.5 pseudo-count on every count) among people
            cited by >= MINSHARE of pick_c; the ratio is then measured on held-out halves only
  home      share of the held-out (thesis, person) pairs to list_c going to people by career country
            (people.csv): home / other anglophone / francophone / German-language / Ibero-American / other /
            not coded
  python3 canon_intl.py --tag main6 --groups US,GB,CA_EN,BR,FR,DE [--P 0] [--mode full] [--R 200]
"""
import argparse
import csv
from pathlib import Path
import duckdb
import numpy as np

OUT = Path(__file__).resolve().parent
PEOPLE = OUT.parent / 'people-classes/people.csv'
ap = argparse.ArgumentParser()
ap.add_argument('--tag', required=True)
ap.add_argument('--groups', required=True)
ap.add_argument('--P', type=int, default=0, help='pick size; 0 = half of the smallest country')
ap.add_argument('--mode', default='full', choices=['full', 'd25'])
ap.add_argument('--R', type=int, default=200)
ap.add_argument('--K', type=int, default=100)
ap.add_argument('--minshare', type=float, default=0.02)
ap.add_argument('--seed', type=int, default=20261203)
a = ap.parse_args()
GR = a.groups.split(',')
MIND = 25 if a.mode == 'd25' else 10
rng = np.random.default_rng(a.seed)

db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
th = db.execute(f"""select key, grp from '{OUT}/theses.parquet' where n_people >= {MIND}
                    and grp in ({','.join("'" + g + "'" for g in GR)}) order by key""").fetchall()
tidx = {k: i for i, (k, _) in enumerate(th)}
tgrp = np.array([GR.index(g) for _, g in th])
h = db.execute(f"""select h.item, h.person from '{OUT}/hits.parquet' h join '{OUT}/theses.parquet' t on t.key=h.item
                   where t.n_people >= {MIND} and t.grp in ({','.join("'" + g + "'" for g in GR)})
                   order by h.item, h.person""").fetchall()
from merges import MERGE
h = sorted({(i, MERGE.get(p, p)) for i, p in h})
pkeys = sorted({p for _, p in h}); pidx = {p: i for i, p in enumerate(pkeys)}
NP = len(pkeys)
it = np.array([tidx[i] for i, _ in h], dtype=np.int32)
pe = np.array([pidx[p] for _, p in h], dtype=np.int32)
del h
order = np.argsort(it, kind='stable'); it, pe = it[order], pe[order]
starts = np.searchsorted(it, np.arange(len(th) + 1))
labels = dict(db.execute(f"select key, label from '{OUT}/plabel.parquet'").fetchall())
NT = len(th)
members = {c: np.where(tgrp == ci)[0] for ci, c in enumerate(GR)}
P = a.P or min(len(v) for v in members.values()) // 2
print('usable theses:', {c: len(v) for c, v in members.items()}, 'P =', P, 'people', NP, 'mode', a.mode)

# career-country classes
career = {}
for r in csv.DictReader(open(PEOPLE, newline='', encoding='utf-8')):
    career[r['key']] = r['career_country'].strip()
for r in csv.DictReader(open(OUT / 'career-supplement.csv', newline='', encoding='utf-8')):
    career.setdefault(r['key'], r['career_country'].strip())   # hand-coded here for QC/DE/GB/CA_EN list members missing from people.csv
ANG = {'US', 'GB', 'CA', 'AU', 'NZ', 'IE'}
FRA = {'FR', 'BE', 'CH'}
GER = {'DE', 'AT'}
IBA = {'BR', 'PT', 'ES', 'MX', 'AR', 'CR'}
HOME = {'US': 'US', 'GB': 'GB', 'CA_EN': 'CA', 'QC': 'CA', 'BR': 'BR', 'FR': 'FR', 'DE': 'DE', 'MX': 'MX', 'SE': 'SE'}
CLS = ['home', 'anglophone', 'francophone', 'german', 'ibero', 'other', 'not_coded']


def cls_of(person, c):
    cc = career.get(person)
    if not cc:
        return 6
    if cc == HOME[c]:
        return 0
    if cc in ANG:
        return 1
    if cc in FRA:
        return 2
    if cc in GER:
        return 3
    if cc in IBA:
        return 4
    return 5


pclass = {c: np.array([cls_of(p, c) for p in pkeys], dtype=np.int8) for c in GR}

# fixed per-entry thesis index (for reduceat-style sums)
ent_t = it


def draw_mask():
    """boolean mask over entries: kept entries for this resample (d25 cut or all)"""
    if a.mode == 'full':
        return np.ones(len(pe), bool)
    r = rng.random(len(pe))
    o = np.lexsort((r, ent_t))           # within thesis random order
    rank = np.empty(len(pe), np.int64)
    pos = np.arange(len(pe)) - starts[ent_t[o]]
    rank[o] = pos
    return rank < 25


def counts(theses, keep):
    sel = np.zeros(NT, bool); sel[theses] = True
    m = keep & sel[ent_t]
    return np.bincount(pe[m], minlength=NP)


def topk(cnt):
    noise = rng.random(NP)
    o = np.lexsort((noise, -cnt))
    return o[:a.K]


def measure(lmask, theses, keep):
    """reach, mean members per thesis, share of people that are members, on the given theses"""
    sel = np.zeros(NT, bool); sel[theses] = True
    m = keep & sel[ent_t]
    hit = np.bincount(ent_t[m], weights=lmask[pe[m]], minlength=NT)[theses]
    tot = np.bincount(ent_t[m], minlength=NT)[theses]
    return (hit > 0).mean(), hit.mean(), (hit / np.maximum(tot, 1)).mean()


G_ = len(GR)
ov = np.zeros((a.R, G_, G_)); ceil = np.zeros((a.R, G_))
inlist = np.zeros((G_, NP), np.int32); ranksum = np.zeros((G_, NP))
core = np.zeros(NP, np.int32)
reach = np.zeros((a.R, G_, G_, 3))
home = np.zeros((a.R, G_, len(CLS)))
# over-representation: candidate people = cited by >= minshare of the country's usable theses (all data)
full_keep = np.ones(len(pe), bool)
fullcnt = {c: counts(members[c], full_keep) for c in GR}
cand = {c: np.where(fullcnt[c] >= max(5, a.minshare * len(members[c])))[0] for c in GR}
osel = {c: np.zeros(len(cand[c]), np.int32) for c in GR}
oratio = {c: np.full((a.R, len(cand[c])), np.nan) for c in GR}
for r in range(a.R):
    keep = draw_mask()
    picks, helds, lists = {}, {}, {}
    pc, hc = {}, {}
    for ci, c in enumerate(GR):
        perm = rng.permutation(members[c])
        picks[c] = perm[:P]; helds[c] = perm[P:]
        pc[c] = counts(picks[c], keep)
        lists[c] = topk(pc[c])
        l2 = topk(counts(perm[P:2 * P], keep))
        ceil[r, ci] = len(np.intersect1d(lists[c], l2))
        inlist[ci, lists[c]] += 1; ranksum[ci, lists[c]] += np.arange(1, a.K + 1)
        hc[c] = counts(helds[c], keep)
    allin = np.ones(NP, bool)
    for c in GR:
        m = np.zeros(NP, bool); m[lists[c]] = True; allin &= m
    core += allin
    for i, ca in enumerate(GR):
        lm = np.zeros(NP); lm[lists[ca]] = 1
        for j, cb in enumerate(GR):
            ov[r, i, j] = len(np.intersect1d(lists[ca], lists[cb]))
            reach[r, i, j] = measure(lm, helds[cb], keep)
        # home bias on held-out pairs to the own list
        w = hc[ca][lists[ca]]
        home[r, i] = np.bincount(pclass[ca][lists[ca]], weights=w, minlength=len(CLS)) / max(w.sum(), 1)
        # over-representation
        others = [cb for cb in GR if cb != ca]
        pr_c = (pc[ca] + 0.5) / (P + 1)
        pr_o = np.mean([(pc[cb] + 0.5) / (P + 1) for cb in others], axis=0)
        ratio = pr_c / pr_o
        elig = pc[ca] >= max(3, a.minshare * P)
        ratio = np.where(elig, ratio, -1)
        top = np.argsort(-ratio)[:30]
        pos = np.searchsorted(cand[ca], top)
        ok = (pos < len(cand[ca])) & (cand[ca][np.minimum(pos, len(cand[ca]) - 1)] == top)
        osel[ca][pos[ok]] += 1
        hr_c = (hc[ca][cand[ca]] + 0.5) / (len(helds[ca]) + 1)
        hr_o = np.mean([(hc[cb][cand[ca]] + 0.5) / (len(helds[cb]) + 1) for cb in others], axis=0)
        oratio[ca][r] = hr_c / hr_o
    if r % 25 == 0:
        print('resample', r, flush=True)


def q(x):
    return np.mean(x), np.percentile(x, 2.5), np.percentile(x, 97.5)


tag = a.tag
with open(OUT / f'{tag}-overlap.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['a', 'b', 'mean', 'lo', 'hi', 'P', 'K', 'mode'])
    for i, ca in enumerate(GR):
        w.writerow([ca, ca + '(ceiling)'] + [round(x, 1) for x in q(ceil[:, i])] + [P, a.K, a.mode])
        for j, cb in enumerate(GR):
            if j != i:
                w.writerow([ca, cb] + [round(x, 1) for x in q(ov[:, i, j])] + [P, a.K, a.mode])
    # overlap relative to the geometric mean of the two ceilings, per resample
    for i, ca in enumerate(GR):
        for j, cb in enumerate(GR):
            if j > i:
                rel = ov[:, i, j] / np.sqrt(np.maximum(ceil[:, i] * ceil[:, j], 1))
                w.writerow([ca, cb + '(rel. to ceilings)'] + [round(x, 3) for x in q(rel)] + [P, a.K, a.mode])
with open(OUT / f'{tag}-lists.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['country', 'person', 'label', 'freq_in_top', 'mean_rank', 'reach_all_theses', 'career_country'])
    for i, c in enumerate(GR):
        idx = np.where(inlist[i] > 0)[0]
        idx = idx[np.argsort(-inlist[i][idx] - 1e-6 * ranksum[i][idx] / np.maximum(inlist[i][idx], 1))]
        for k in idx:
            w.writerow([c, pkeys[k], labels.get(pkeys[k], ''), round(inlist[i][k] / a.R, 3),
                        round(ranksum[i][k] / inlist[i][k], 1), round(fullcnt[c][k] / len(members[c]), 4), career.get(pkeys[k], '')])
with open(OUT / f'{tag}-core.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['person', 'label', 'freq_in_all_lists', 'career_country'] + [f'reach_{c}' for c in GR] + [f'freq_top_{c}' for c in GR])
    idx = np.where(core > 0)[0]; idx = idx[np.argsort(-core[idx])]
    for k in idx:
        w.writerow([pkeys[k], labels.get(pkeys[k], ''), round(core[k] / a.R, 3), career.get(pkeys[k], '')] +
                   [round(fullcnt[c][k] / len(members[c]), 4) for c in GR] + [round(inlist[i][k] / a.R, 3) for i in range(G_)])
    print('people in all lists in >=50% of resamples:', int((core >= a.R / 2).sum()))
with open(OUT / f'{tag}-reach.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['list_of', 'measured_in', 'metric', 'mean', 'lo', 'hi', 'P', 'mode'])
    for i, ca in enumerate(GR):
        for j, cb in enumerate(GR):
            for m, name in enumerate(['reach', 'members_per_thesis', 'share_of_people']):
                w.writerow([ca, cb, name] + [round(x, 4) for x in q(reach[:, i, j, m])] + [P, a.mode])
    # asymmetry: reach(list a in b) - reach(list b in a), per resample, members per thesis and reach
    for i, ca in enumerate(GR):
        for j, cb in enumerate(GR):
            if j > i:
                for m, name in enumerate(['reach', 'members_per_thesis', 'share_of_people']):
                    d = reach[:, i, j, m] - reach[:, j, i, m]
                    w.writerow([ca, cb, 'asym_' + name + '(a_in_b - b_in_a)'] + [round(x, 4) for x in q(d)] + [P, a.mode])
                # normalised by the measured country's own list (removes how canon-heavy a country's recovered
                # bibliographies are): reach(a in b)/reach(b in b) - reach(b in a)/reach(a in a)
                for m, name in ((0, 'reach'), (1, 'members_per_thesis')):
                    na = reach[:, i, j, m] / reach[:, j, j, m]; nb = reach[:, j, i, m] / reach[:, i, i, m]
                    w.writerow([ca, cb, 'norm_' + name + '(a_in_b/b_own)'] + [round(x, 4) for x in q(na)] + [P, a.mode])
                    w.writerow([cb, ca, 'norm_' + name + '(a_in_b/b_own)'] + [round(x, 4) for x in q(nb)] + [P, a.mode])
                    w.writerow([ca, cb, 'asym_norm_' + name] + [round(x, 4) for x in q(na - nb)] + [P, a.mode])
with open(OUT / f'{tag}-home.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['country', 'class', 'mean', 'lo', 'hi', 'P', 'mode'])
    for i, c in enumerate(GR):
        for k, cl in enumerate(CLS):
            w.writerow([c, cl] + [round(x, 4) for x in q(home[:, i, k])] + [P, a.mode])
with open(OUT / f'{tag}-overrep.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['country', 'rank', 'person', 'label', 'sel_freq', 'heldout_ratio_median', 'lo', 'hi',
                                   'theses_citing_' + 'own', 'reach_own'] + [f'reach_{c}' for c in GR] + ['career_country'])
    for c in GR:
        o = np.lexsort((-np.nanmedian(oratio[c], axis=0), -osel[c]))[:30]
        for rk, j in enumerate(o, 1):
            k = cand[c][j]
            rr = oratio[c][:, j]
            w.writerow([c, rk, pkeys[k], labels.get(pkeys[k], ''), round(osel[c][j] / a.R, 3), round(float(np.nanmedian(rr)), 2),
                        round(float(np.nanpercentile(rr, 2.5)), 2), round(float(np.nanpercentile(rr, 97.5)), 2),
                        int(fullcnt[c][k]), round(fullcnt[c][k] / len(members[c]), 4)] +
                       [round(fullcnt[cb][k] / len(members[cb]), 4) for cb in GR] + [career.get(pkeys[k], '')])
with open(OUT / f'{tag}-meta.txt', 'w') as f:
    f.write(f"groups={GR} P={P} K={a.K} mode={a.mode} R={a.R} seed={a.seed} minshare={a.minshare}\n")
    f.write('usable theses: ' + str({c: len(v) for c, v in members.items()}) + '\n')
print('done', tag)
