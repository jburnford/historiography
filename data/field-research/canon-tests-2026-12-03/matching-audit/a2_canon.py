"""Part A.2: the canon comparison on the keyed route and on the name route, computed the same way.

For each route, list window S and REPS split-resamples:
- pooled: S theses shuffled; the list (top 100 people by number of theses citing) is picked on the first 130
  (PICK); the rest of S is the held-out set for S. Other windows are measured in full. In every rep each
  measured set is bootstrap-resampled within country, and measures are country-equal-weighted means
  (CA, GB, US count one third each), so country mix does not drive the comparison.
- by country: the same within one country, with the list picked on PICK_C = 39 theses (half of the smallest
  cell, US 2000-04 = 79) and measured in that country only.
Measures per thesis (then averaged):
  reach        mean share of the measured theses citing a list person (= list people cited per thesis / 100)
  canon_works  cited works with >= 1 list author per thesis (route's own works)
  share_people list people / distinct people cited (the measure of the time-symmetric table in ../README.md)
  share_works  canon_works / cited works with >= 1 person on the route
  d10_share    each thesis cut to 10 people at random (theses with < 10 dropped); the list is picked on the
               pick theses' 10-person samples; share of the measured 10-person samples in the list
Intervals: 2.5-97.5 percentiles over the REPS split-resamples (pick, held-out split and bootstrap together).
Writes a2-canon-routes.csv and a2-thinning.csv.
"""
import collections
import csv
import sys
import numpy as np
from common import OUT, WIN, COUNTRIES
from routes import load

REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
PICK, PICK_C, TOP, D = 130, 39, 100, 10
meta, R, db = load()
W = list(WIN)
win, ctry = meta['win'], meta['country']


def per_thesis(rt, canon_vec, rows):
    M, Wm, A = rt['M'][rows], rt['W'][rows], rt['A']
    cp = np.asarray(M @ canon_vec).ravel()
    cw_works = (np.asarray(A @ canon_vec).ravel() > 0).astype(np.float32)
    cw = np.asarray(Wm @ cw_works).ravel()
    npl, nat = rt['n_people'][rows], rt['n_attrib'][rows]
    return {'reach': cp / TOP, 'canon_works': cw, 'share_people': cp / np.maximum(npl, 1),
            'share_works': cw / np.maximum(nat, 1)}


def d10_samples(rt, rng):
    """rows x D array of sampled person indices; -1 rows for theses with fewer than D people"""
    M = rt['M']; n = M.shape[0]; out = np.full((n, D), -1, dtype=np.int64)
    key = rng.random(len(M.indices))
    for i in range(n):
        s, e = M.indptr[i], M.indptr[i + 1]
        if e - s >= D:
            out[i] = M.indices[s:e][np.argpartition(key[s:e], D - 1)[:D]]
    return out


def pick(rt, rows, rng, d10):
    cnt = np.asarray(rt['M'][rows].sum(0)).ravel()
    # top 100, ties broken at random
    order = np.lexsort((rng.random(len(cnt)), -cnt))[:TOP]
    v = np.zeros(len(cnt), dtype=np.float32); v[order] = 1
    x = d10[rows]; x = x[x[:, 0] >= 0].ravel()
    c10 = np.bincount(x, minlength=len(cnt)).astype(float)
    top10 = np.zeros(len(cnt), dtype=bool); top10[np.lexsort((rng.random(len(cnt)), -c10))[:TOP]] = True
    return v, order, top10


def measure(rt, v, top10, rows_by_c, rng, d10):
    """rows_by_c: country -> array of row indices; bootstrap within country; country-equal-weighted mean"""
    res = collections.defaultdict(list)
    for c, rows in rows_by_c.items():
        if len(rows) == 0:
            continue
        b = rng.choice(rows, len(rows), replace=True)
        pt = per_thesis(rt, v, b)
        for k, x in pt.items():
            res[k].append(x.mean())
        x = d10[b]; x = x[x[:, 0] >= 0]
        res['d10_share'].append(top10[x].mean() if len(x) else np.nan)
    return {k: float(np.nanmean(x)) for k, x in res.items()}


rows_all = np.arange(len(win))
results = []      # (route, scope, list_win, target, rep, measure, value)
for route, rt in R.items():
    for rep in range(REPS):
        d10 = d10_samples(rt, np.random.default_rng(rep))
        for scope in ('pooled',) + COUNTRIES:
            for S in W:
                rng = np.random.default_rng(1000 * rep + 10 * W.index(S) + (('pooled',) + COUNTRIES).index(scope))
                if scope == 'pooled':
                    s_rows = rows_all[win == S].copy(); rng.shuffle(s_rows)
                    A_rows, B_rows = s_rows[:PICK], s_rows[PICK:]
                    cs = COUNTRIES
                else:
                    s_rows = rows_all[(win == S) & (ctry == scope)].copy(); rng.shuffle(s_rows)
                    A_rows, B_rows = s_rows[:PICK_C], s_rows[PICK_C:]
                    cs = (scope,)
                v, order, top10 = pick(rt, A_rows, rng, d10)
                for T in W:
                    rows_by_c = {c: (B_rows[ctry[B_rows] == c] if T == S else rows_all[(win == T) & (ctry == c)]) for c in cs}
                    m = measure(rt, v, top10, rows_by_c, rng, d10)
                    for k, x in m.items():
                        results.append((route, scope, S, T, rep, k, x))
        if rep % 20 == 0:
            print(route, rep, 'done', file=sys.stderr, flush=True)

agg = collections.defaultdict(list)
for route, scope, S, T, rep, k, x in results:
    agg[(route, scope, S, T, k)].append(x)
with open(OUT / 'a2-canon-routes.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['route', 'scope', 'list_window', 'measured_in', 'held_out', 'measure', 'mean', 'lo95', 'hi95', 'reps'])
    for (route, scope, S, T, k), xs in sorted(agg.items()):
        xs = np.array(xs)
        w.writerow([route, scope, S, T, S == T, k, round(float(np.nanmean(xs)), 5),
                    round(float(np.nanpercentile(xs, 2.5)), 5), round(float(np.nanpercentile(xs, 97.5)), 5), len(xs)])

# thinning contrasts, per rep: own-window held-out 2020-25 / 2000-04, and fixed 2000-04 list forward / held out
with open(OUT / 'a2-thinning.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['route', 'scope', 'measure', 'contrast', 'ratio_mean', 'lo95', 'hi95'])
    for route in R:
        for scope in ('pooled',) + COUNTRIES:
            for k in ('reach', 'canon_works', 'share_people', 'share_works', 'd10_share'):
                g = lambda S, T: np.array(agg[(route, scope, S, T, k)])
                for name, num, den in (
                        ('own list held out: 2020-25 / 2000-04', g('2020-25', '2020-25'), g('2000-04', '2000-04')),
                        ('own list held out: 2010-14 / 2000-04', g('2010-14', '2010-14'), g('2000-04', '2000-04')),
                        ('2000-04 list: in 2020-25 / held out 2000-04', g('2000-04', '2020-25'), g('2000-04', '2000-04')),
                        ('2020-25 list: in 2000-04 / held out 2020-25', g('2020-25', '2000-04'), g('2020-25', '2020-25'))):
                    r = num / den
                    w.writerow([route, scope, k, name, round(float(np.nanmean(r)), 4),
                                round(float(np.nanpercentile(r, 2.5)), 4), round(float(np.nanpercentile(r, 97.5)), 4)])
print('written', file=sys.stderr)
