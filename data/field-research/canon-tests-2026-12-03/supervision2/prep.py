"""Supervision test, second round (2026-12-03): data preparation.

Reads only graph tables (build/graph/*.parquet), dissertations.csv (metadata), the corpus citation table
(strict-citations.csv.gz: dissertation id -> corpus work id) and the 2026-10-23 public release tables
(citations.csv.gz: section_side and kind per citation; works.csv.gz: corpus work kind/year).
No thesis text, no entries.jsonl / graph.json / graphml.

Writes two pickles (argv[1] and argv[1] with -corpus) with everything the analysis scripts need.
"""
import csv, gzip, json, sys, re, collections, pickle, unicodedata
import numpy as np, duckdb

R = '/home/jic823/historiography'; G = R + '/build/graph'
C = R + '/data/field-research/dissertation-citations-2026-10-11'
OUT = sys.argv[1]
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
q = lambda s: db.execute(s).fetchall()

diss = {r['id']: r for r in csv.DictReader(open(C + '/dissertations.csv', encoding='utf-8'))}
# thesis works with a corpus record
T = {}
for k, y, an, lab in q(f"select key,year,anchors,label from '{G}/work.parquet' where kind='thesis'"):
    ds = [a.split(':', 1)[1] for a in (an or []) if a.startswith('diss-thesis:') and a.split(':', 1)[1] in diss]
    if not ds: continue
    d = diss[ds[0]]
    yy = y if y is not None else (int(d['year']) if d['year'].isdigit() else None)
    if yy is None: continue
    T[k] = dict(year=int(yy), country=d['country'], inst=d['institution'], diss=ds[0],
                title=(d['title'] or lab or ''), label=lab or '')
print('theses with corpus record', len(T), file=sys.stderr)

sup = collections.defaultdict(set)
sup_all = collections.defaultdict(set)           # person -> all supervised thesis works (any record)
for p, w in q(f"select \"from\",\"to\" from '{G}/supervised.parquet'"):
    sup_all[p].add(w)
    if w in T: sup[w].add(p)
# years / institutions of every supervised thesis, for span flags
wyear = dict(q(f"select key,year from '{G}/work.parquet' where kind='thesis' and key in (select \"to\" from '{G}/supervised.parquet')"))
own = collections.defaultdict(set)
for t in ('authored', 'linked_authored', 'edited', 'linked_edited'):
    for p, w in q(f"select \"from\",\"to\" from '{G}/{t}.parquet'"): own[p].add(w)
auth = collections.defaultdict(set)
for p, w in q(f"select \"from\",\"to\" from '{G}/authored.parquet' where \"to\" in (select key from '{G}/work.parquet' where kind='thesis')"):
    if w in T: auth[w].add(p)
bib = collections.defaultdict(set)
for f, t in q(f"select \"from\",\"to\" from '{G}/cites.parquet'"):
    if f in T: bib[f].add(t)
# work metadata for all cited works
cited = set().union(*bib.values())
import pandas as pd
cwdf = pd.DataFrame({'k': sorted(cited)}); db.register('cwdf', cwdf)
wmeta = {k: (kind, y) for k, kind, y in q(f"select w.key,w.kind,coalesce(w.first_year,w.year) from '{G}/work.parquet' w join cwdf on cwdf.k=w.key")}
keyed_author = {k for (k,) in q(f"""select distinct a."to" from (select "from","to" from '{G}/authored.parquet' union all
    select "from","to" from '{G}/linked_authored.parquet' union all select "from","to" from '{G}/edited.parquet') a join cwdf on cwdf.k=a."to" """)}
advisor = collections.defaultdict(set)
for a, s in q(f"select \"from\",\"to\" from '{G}/advised.parquet'"): advisor[s].add(a)

# exclusions per thesis: works written or edited by the author or any supervisor
excl = {}
for t in T:
    ps = sup[t] | auth[t]
    excl[t] = set().union(*[own[p] for p in ps]) if ps else set()

# corpus-level citations (all parsed entries incl. unkeyed archival items) for the theses we use
dset = {v['diss'] for v in T.values()}
corpus = collections.defaultdict(set)
with gzip.open(C + '/strict-citations.csv.gz', 'rt', encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['dissertation_id'] in dset: corpus[r['dissertation_id']].add(r['work_id'])
REL = C + '/release/2026-10-23'
side = {}; rkind = {}
with gzip.open(REL + '/citations.csv.gz', 'rt', encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['dissertation_id'] in dset:
            side[(r['dissertation_id'], r['work_id'])] = r['section_side']; rkind[r['work_id']] = r['kind']
# corpus work id -> graph key (book / article crosswalks), to drop supervisor/author own works at corpus level
xw = {}
import glob
for path in sorted(glob.glob(R + '/data/identifiers/*/crosswalk.csv.gz'), reverse=True):
    try:
        with gzip.open(path, 'rt', encoding='utf-8', newline='') as f:
            rd = csv.DictReader(f)
            if 'work_id' not in rd.fieldnames or 'key' not in rd.fieldnames: continue
            for r in rd:
                if r['work_id'].startswith('W:'): xw.setdefault(r['work_id'], r['key'])
    except Exception as e:
        print('skip', path, e, file=sys.stderr)
print('crosswalk W ids', len(xw), file=sys.stderr)

pickle.dump(dict(T=T, sup=dict(sup), sup_all={p: s for p, s in sup_all.items()}, wyear=wyear, auth=dict(auth),
                 bib=dict(bib), excl=excl, wmeta=wmeta, keyed_author=keyed_author, advisor=dict(advisor),
                 diss_inst={d: r['institution'] for d, r in diss.items()}), open(OUT, 'wb'))
pickle.dump(dict(corpus=dict(corpus), side=side, rkind=rkind, xw=xw), open(OUT.replace('.pkl', '-corpus.pkl'), 'wb'))
print('done', file=sys.stderr)
