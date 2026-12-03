"""Part 1: cross-window canon table with equal pick sizes, time-symmetric, split-resampled (2026-12-03).

Input: rebuild/hits.parquet (build_hits.py). Unit: the set of distinct keyed people an item cites.
Item populations: items with >= 10 keyed people (modes 'full' and 'D10'); >= 25 (mode 'D25').
  full : the whole recovered set of people; D10 / D25 : each item cut to 10 / 25 people at random (re-drawn
         every resample, for the picking and the measuring half alike).
Design (one per row of DESIGNS): each window has one or more strata (country, journal, or all). Per resample:
  1. draw n items per stratum without replacement (n = the smallest stratum over the compared windows: equal-n);
  2. draw the pick set: P items, split equally over the strata;  the rest is the held-out set;
  3. canon = top K people by number of picking items citing them (random tie-break), K in 25, 100, 400;
  4. every window's list is measured on every window's held-out set (time-symmetric), after a bootstrap
     (with replacement) of that held-out set.
Measures on held-out items:  reach = share citing >= 1 canon member; mean = canon members cited per item;
  share = canon citations / all citations (pooled over items).
Output: canon-<design>.npz (per-resample arrays), canon-summary.csv (mean, 2.5%, 97.5% per cell).
    flock build/.heavy.lock python3 canon_table.py [REPS]
"""
import sys, csv, collections, numpy as np, duckdb
from pathlib import Path
OUT = Path(__file__).resolve().parent
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
KS = (25, 100, 400); METRICS = ('reach', 'mean', 'share')
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
rows = db.execute(f"select item, kind, year, grp, mrate, person from '{OUT}/hits.parquet' order by item").fetchall()
pid = {}; per = collections.defaultdict(list); meta = {}
for i, k, y, g, m, p in rows:
    per[i].append(pid.setdefault(p, len(pid))); meta[i] = (k, y, g, m)
NP = len(pid)
items = list(per); arr = {i: np.array(per[i], dtype=np.int32) for i in items}
depth = {i: len(arr[i]) for i in items}
del rows, per
TW = ((2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2025))
twin = lambda y: next((f'{a}-{str(b)[2:]}' for a, b in TW if a <= y <= b), None)
TWIN = [f'{a}-{str(b)[2:]}' for a, b in TW]
DEC = [f'{d}s' for d in range(1960, 2020, 10)]
dec = lambda y: f'{y // 10 * 10}s' if y < 2020 else None
band = lambda m: None if m is None else ('<0.6' if m < 0.6 else '0.6-0.8' if m < 0.8 else '>=0.8')

def pool(kind, mind):
    return [i for i in items if meta[i][0] == kind and depth[i] >= mind]

# article panel: journals with 15+ items having >= 10 keyed people in every decade 1960s-2010s
jd = collections.Counter((meta[i][2], dec(meta[i][1])) for i in pool('article', 10) if meta[i][1] <= 2019)
PANEL = sorted(j for j in {g for g, _ in jd} if all(jd[(j, d)] >= 15 for d in DEC))

def strata(design, mind):
    """window -> {stratum: [items]}"""
    S = collections.defaultdict(lambda: collections.defaultdict(list))
    if design.startswith('th'):
        for i in pool('thesis', mind):
            k, y, g, m = meta[i]; w = twin(y)
            if design == 'th_pooled': S[w][g].append(i)
            elif design.startswith('th_country_'):
                if g == design[-2:]: S[w]['all'].append(i)
            elif design.startswith('th_band_'):
                if band(m) == design[len('th_band_'):]: S[w]['all'].append(i)
    else:
        for i in pool('article', mind):
            k, y, g, m = meta[i]; d = dec(y)
            if d is None or g not in PANEL: continue
            S[d][g if design == 'ar_journal' else 'all'].append(i)
    return S

# design name, pick size P, modes
DESIGNS = [('th_pooled', 90, ('full', 'D10', 'D25')),
           ('th_country_US', 30, ('full', 'D10', 'D25')), ('th_country_GB', 30, ('full', 'D10', 'D25')),
           ('th_country_CA', 30, ('full', 'D10', 'D25')),
           ('th_band_<0.6', 30, ('full', 'D10')), ('th_band_0.6-0.8', 30, ('full', 'D10')), ('th_band_>=0.8', 30, ('full', 'D10')),
           ('ar_equal', 30, ('full', 'D10', 'D25')), ('ar_equal', 90, ('full', 'D10', 'D25')), ('ar_equal', 400, ('full', 'D10')),
           ('ar_journal', 90, ('full', 'D10'))]
MIND = {'full': 10, 'D10': 10, 'D25': 25}
summ = open(OUT / 'canon-summary.csv', 'w', newline=''); SW = csv.writer(summ)
SW.writerow('design P mode K pick_window measure_window metric mean lo hi n_per_window hold_min'.split())
info = open(OUT / 'canon-designs.txt', 'w')
print('article panel (%d journals, 15+ items with 10+ keyed people in every decade 1960s-2010s):' % len(PANEL), PANEL, file=info)
for design, P, modes in DESIGNS:
    for mode in modes:
        S = strata(design, MIND[mode])
        wins = [w for w in (TWIN if design.startswith('th') else DEC) if w in S]
        if design == 'ar_journal':
            wins = [w for w in wins if all(len(S[w][j]) >= 1 for j in PANEL)]
            k = min(len(S[w][j]) for w in wins for j in PANEL); n = {w: {j: k for j in PANEL} for w in wins}
            if k * len(PANEL) < P + 30: continue
        elif design == 'th_pooled':
            k = min(len(S[w][c]) for w in wins for c in ('US', 'GB', 'CA')); n = {w: {c: k for c in ('US', 'GB', 'CA')} for w in wins}
        else:
            wins = [w for w in wins if len(S[w]['all']) >= P + 30]
            if len(wins) < 2: continue
            k = min(len(S[w]['all']) for w in wins); n = {w: {'all': k} for w in wins}
        if sum(next(iter(n.values())).values()) < P + 30: print('skip', design, P, mode, file=info); continue
        D = None if mode == 'full' else int(mode[1:])
        nW = len(wins); res = np.zeros((REPS, nW, nW, len(KS), 3))
        for r in range(REPS):
            rng = np.random.default_rng(1000 * r + 7)
            lists = []; holds = []
            for w in wins:
                st = list(n[w]); pick, hold = [], []
                for s in st:
                    sub = list(rng.choice(S[w][s], n[w][s], replace=False))
                    q = P // len(st) + (1 if st.index(s) < P % len(st) else 0)
                    pick += sub[:q]; hold += sub[q:]
                cut = lambda i: arr[i] if D is None else rng.choice(arr[i], D, replace=False)
                cnt = np.bincount(np.concatenate([cut(i) for i in pick]), minlength=NP)
                nz = np.flatnonzero(cnt); o = nz[np.lexsort((rng.random(len(nz)), -cnt[nz]))]
                mem = []
                for K in KS:
                    m = np.zeros(NP, bool); m[o[:K]] = True; mem.append(m)
                lists.append(mem)
                hb = rng.choice(len(hold), len(hold), replace=True)
                hc = [cut(hold[j]) for j in hb]
                holds.append((np.concatenate(hc), np.repeat(np.arange(len(hc)), [len(x) for x in hc]), len(hc)))
            for a in range(nW):
                for b in range(nW):
                    ps, ix, nh = holds[b]; tot = len(ps)
                    for kk in range(len(KS)):
                        c = np.bincount(ix, weights=lists[a][kk][ps], minlength=nh)
                        res[r, a, b, kk] = ((c > 0).mean(), c.mean(), c.sum() / tot)
        tag = f'{design}_P{P}_{mode}'
        np.savez_compressed(OUT / f'canon-{tag}.npz', res=res, wins=np.array(wins), ks=np.array(KS))
        hmin = sum(next(iter(n.values())).values()) - P
        print(tag, 'windows', wins, 'items per window', {w: sum(n[w].values()) for w in wins}, 'held out', hmin, file=info, flush=True)
        for a in range(nW):
            for b in range(nW):
                for kk, K in enumerate(KS):
                    for mi, mt in enumerate(METRICS):
                        v = res[:, a, b, kk, mi]
                        SW.writerow([design, P, mode, K, wins[a], wins[b], mt, round(v.mean(), 5),
                                     round(np.percentile(v, 2.5), 5), round(np.percentile(v, 97.5), 5), sum(n[wins[a]].values()), hmin])
        summ.flush(); print(tag, 'done', flush=True)
