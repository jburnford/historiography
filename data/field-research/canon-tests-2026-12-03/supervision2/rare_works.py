"""What are the rare works siblings share? (2026-12-03). Counts only.

Sibling pairs (gap <= 5) against the control pairs drawn by title_test.py (design B: for each end of a sibling pair,
one random non-sibling within 5 years, same depth band, title at least as close). Two levels:
- graph: cited works in the graph (keyed or catalogue-matched works), rare = cited by 2-5 theses; works by either
  author or any supervisor removed. Tabulated by work kind, keyed author, publication year, and whether a work's
  author is a doctoral student of one of the pair's supervisors.
- corpus: every parsed bibliography entry id in the corpus citation table (includes unmatched archival and primary
  items), rare = cited by 2-5 corpus theses; tabulated by the 2026-10-23 release's entry kind and section_side
  (primary / secondary / unspecified, from the bibliography's own headings). Own works removed where the corpus id
  maps to a graph key through the crosswalks.
usage: rare_works.py <prep.pkl> <work_dir> <out_dir>
"""
import sys, os, json, collections
import numpy as np, pandas as pd, duckdb
sys.path.insert(0, os.path.dirname(__file__))
from common import load

d = load(sys.argv[1]); W, OUT = sys.argv[2], sys.argv[3]
G = '/home/jic823/historiography/build/graph'
T, bib, excl, sup = d['T'], d['bib'], d['excl'], d['sup']
th = pd.read_parquet(W + '/theses.parquet'); ids = list(th.key)
sibp = pd.read_parquet(W + '/sibling_pairs.parquet'); sibp = sibp[sibp.dy <= 5]
ctl = pd.read_parquet(W + '/control_pairs.parquet')
SP = list(zip(sibp.i, sibp.j)); CP = list(zip(ctl.i, ctl.c))
wc = collections.Counter(w for t in T for w in bib.get(t, ()))
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
wauth = collections.defaultdict(set)
for p, w in db.execute(f"select \"from\",\"to\" from '{G}/authored.parquet'").fetchall(): wauth[w].add(p)
students = collections.defaultdict(set)          # supervisor -> authors of all their supervised theses
for p, ws in d['sup_all'].items():
    for w in ws: students[p] |= wauth.get(w, set())


def yb(y):
    if y is None: return 'unknown'
    for lim, lab in ((1800, '<1800'), (1900, '1800-99'), (1950, '1900-49'), (1980, '1950-79'), (2000, '1980-99'), (2010, '2000-09')):
        if y < lim: return lab
    return '2010+'


def graph_level(PP):
    tab = collections.defaultdict(collections.Counter); per = []
    for a, b in PP:
        ta, tb = ids[a], ids[b]
        sh = [w for w in (bib[ta] - excl[ta]) & (bib[tb] - excl[tb]) if 2 <= wc[w] <= 5]
        per.append(len(sh))
        lineage = set().union(*[students[p] for p in sup.get(ta, set()) | sup.get(tb, set())]) if (sup.get(ta) or sup.get(tb)) else set()
        for w in sh:
            kind, y = d['wmeta'].get(w, ('missing', None))
            tab['kind'][kind] += 1; tab['publication year'][yb(y)] += 1
            tab['keyed author'][w in d['keyed_author']] += 1
            tab['author is a doctoral student of one of the pair\'s supervisors'][bool(wauth.get(w, set()) & lineage)] += 1
            ty = min(T[ta]['year'], T[tb]['year'])
            tab['published within 10 years before the earlier thesis or later'][bool(y and y >= ty - 10)] += 1
    per = np.array(per)
    srt = np.sort(per)[::-1]; top = srt[:max(1, len(per) // 20)].sum()
    dist = collections.Counter(np.digitize(per, [1, 2, 3, 6, 11]))
    labs = ['0', '1', '2', '3-5', '6-10', '11+']
    return dict(pairs=len(PP), shared_rare_total=int(per.sum()), mean_per_pair=round(float(per.mean()), 3),
                share_pairs_any=round(float((per > 0).mean()), 3),
                share_of_shared_in_top5pct_pairs=round(float(top / max(per.sum(), 1)), 3),
                mean_per_pair_capped_at_3=round(float(np.minimum(per, 3).mean()), 3),
                pairs_by_count={labs[k]: int(v) for k, v in sorted(dist.items())},
                **{k: {str(a): b for a, b in v.most_common()} for k, v in tab.items()})


dc = load(sys.argv[1].replace('.pkl', '-corpus.pkl')); corpus, side, rkind, xw = dc['corpus'], dc['side'], dc['rkind'], dc['xw']
cwc = collections.Counter(w for t in T for w in corpus.get(T[t]['diss'], ()))


def corpus_level(PP):
    tab = collections.defaultdict(collections.Counter); per = []
    for a, b in PP:
        ta, tb = ids[a], ids[b]; da, db_ = T[ta]['diss'], T[tb]['diss']
        ex = excl[ta] | excl[tb]
        sh = [w for w in corpus.get(da, set()) & corpus.get(db_, set()) if 2 <= cwc[w] <= 5 and xw.get(w) not in ex]
        per.append(len(sh))
        for w in sh:
            tab['entry kind (release 2026-10-23)'][rkind.get(w, 'not in release')] += 1
            sa, sb = side.get((da, w)), side.get((db_, w))
            if sa is None or sb is None: k = 'no side recorded (thesis or entry not in release)'
            else:
                s = sorted([sa, sb])
                k = {('primary', 'primary'): 'both primary', ('secondary', 'secondary'): 'both secondary',
                     ('primary', 'secondary'): 'one primary, one secondary'}.get(tuple(s), 'one or both unspecified')
            tab['section side'][k] += 1
            tab['matched to a graph work'][w in xw] += 1
    per = np.array(per)
    return dict(pairs=len(PP), shared_rare_total=int(per.sum()), mean_per_pair=round(float(per.mean()), 3),
                share_pairs_any=round(float((per > 0).mean()), 3),
                share_of_shared_in_top5pct_pairs=round(float(np.sort(per)[::-1][:max(1, len(per) // 20)].sum() / max(per.sum(), 1)), 3),
                **{k: {str(a): b for a, b in v.most_common()} for k, v in tab.items()})


R = {'graph level': {'siblings': graph_level(SP), 'controls': graph_level(CP)},
     'corpus level': {'siblings': corpus_level(SP), 'controls': corpus_level(CP)}}
json.dump(R, open(OUT + '/rare-works.json', 'w'), indent=1)
print(json.dumps(R, indent=1))
