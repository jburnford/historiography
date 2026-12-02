"""Historian-books probe (2026-12-02), local side: counts from spark's pairs.csv.gz (book x printed name x historian-role
key). Writes report.json, books-by-class.csv and the hand-check draws (seed 20261202). Light: plain Python, no graph.

    python3 analyse.py PAIRS.csv.gz TRACKED.txt IN NAMES.csv.gz
"""
import csv
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
pairs_path, tracked_path = sys.argv[1:3]
tracked = {x[4:].lower() for x in Path(tracked_path).read_text().split()}
RANK = {'strong': 0, 'supported': 1, 'thin': 2, '': 3, None: 3}

IN = Path(sys.argv[3])
NAMES = Path(sys.argv[4])          # spark: cluster, crole, given, family of every printed name of a matched book
import re
import unicodedata
import duckdb
db = duckdb.connect()
db.execute("SET memory_limit='1GB'; SET threads=1")
SUFFIX = {'jr', 'sr', 'ii', 'iii', 'iv'}
PART = {'de', 'da', 'do', 'dos', 'das', 'del', 'della', 'di', 'du', 'des', 'la', 'le', 'van', 'von', 'der', 'den', 'ten',
        'ter', 'zu', 'y', 'e', 'i', 'd', 'l'}


def fold(x):
    x = unicodedata.normalize('NFKD', x or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r"[^a-z\- ]+", ' ', x.replace('.', ' ').replace("'", '')).split()


def key_parts(label):
    """(given tokens, family tokens or None when the label is 'Given Family' and the split is unknown, all tokens)"""
    label = (label or '').strip()
    m = re.search(r'\(([^)]*[A-Za-z]{2,}[^)]*)\)', label)
    if ',' in label:
        fam, rest = label.split(',', 1)
        return fold(m.group(1) if m else rest.split(',')[0]), [t for t in fold(fam) if t not in SUFFIX], None
    toks = [t for t in fold(re.sub(r'\(.*?\)', '', label)) if t not in SUFFIX]
    return None, None, toks


def strict(given, family, label, initial):
    """Project name rule, tightened after the first sample: the WHOLE printed family name (not only its last word) is the
    key's family name, particles aside; the first given name agrees (in full, or by initial in the initial class); a
    second given name or initial, when both sides print one, agrees by its initial."""
    cg = fold(given)
    cf = [t for t in fold(family) if t not in SUFFIX]
    if not cg or not cf:
        return False
    kg, kf, toks = key_parts(label)
    if kf is None:
        if len(toks) <= len(cf) or toks[-len(cf):] != cf:
            # 'Given Family' label: the printed family must close the label
            if [t for t in toks[-len(cf):] if t not in PART] != [t for t in cf if t not in PART]:
                return False
        kg = toks[:-len(cf)]
    elif [t for t in kf if t not in PART] != [t for t in cf if t not in PART]:
        return False
    if not kg:
        return False
    if initial:
        if cg[0][0] != kg[0][0]:
            return False
    elif cg[0] != kg[0]:
        return False
    if len(cg) > 1 and len(kg) > 1 and cg[1][0] != kg[1][0]:
        return False
    return True


SIG = {k: (c, sg) for k, c, sg in db.execute(
    f"SELECT key, confidence, signals FROM read_csv('{HERE.parents[2]}/data/person-facts/person-roles.csv.gz')").fetchall()}
people = {}
byg, byi = defaultdict(list), defaultdict(list)
for k, lab, role, conf, gk, ik in db.execute(f"SELECT key, label, role, confidence, gk, ik FROM '{IN}/persons.parquet'").fetchall():
    people[k] = (lab, role)
    if gk:
        byg[gk].append(k)
    if ik:
        byi[ik].append(k)
gf = {}
for r in csv.DictReader(gzip.open(NAMES, 'rt', encoding='utf-8')):
    gf[(r['cluster'], r['crole'], f"{r['given']} {r['family']}")] = (r['given'], r['family'])

names = defaultdict(lambda: defaultdict(list))      # cluster -> (nclass, printed) -> pairs
meta = {}
loose = Counter()
for r in csv.DictReader(gzip.open(pairs_path, 'rt', encoding='utf-8')):
    cl = r['cluster']
    meta[cl] = r
    loose[(r['nclass'], cl)] += 1
    given, family = gf[(cl, r['crole'], r['printed'])]
    ini = r['nclass'] == 'initial'
    if not strict(given, family, people[r['key']][0], ini):
        continue
    g1 = fold(given)[0]
    fam = [t for t in fold(family) if t not in SUFFIX][-1]
    cands = byi[f'{g1[0]}|{fam}'] if ini else byg[f'{g1}|{fam}']
    ok = [k for k in cands if strict(given, family, people[k][0], ini)]
    r['n_all'] = len(ok)
    r['n_hist'] = sum(people[k][1] == 'historian' for k in ok)
    names[cl][(r['nclass'], r['printed'].lower())].append(r)
LOOSE_BOOKS = {n: len({c for (k, c) in loose if k == n}) for n in ('full', 'initial')}
STRICT_BOOKS = {n: len({c for c, nm in names.items() for (k, _) in nm if k == n}) for n in ('full', 'initial')}


def sup(p):
    return dict(orcid=p['ev_orcid'] == 'True', aff=p['ev_aff'] == 'True', career=p['career'] == 'ok',
                pub=p['ev_pub'] == 'True', rare=bool(p['rare_words']))


def name_class(ps):
    n_hist, n_all = int(ps[0]['n_hist']), int(ps[0]['n_all'])
    return 'a' if n_hist == 1 and n_all == 1 else 'b' if n_hist == 1 else 'c'


books = []
for cl, nm in names.items():
    best = None
    for (ncl, printed), ps in nm.items():
        k = name_class(ps)
        ps = sorted(ps, key=lambda p: (-sum(sup(p).values()), RANK.get(p['confidence'], 3)))
        score = (0 if ncl == 'full' else 1, k, -sum(sup(ps[0]).values()))
        if best is None or score < best[0]:
            best = (score, ncl, k, ps)
    _, ncl, k, ps = best
    p = ps[0]
    s = sup(p)
    m = meta[cl]
    w16, o16 = int(p['works16']), int(p['orcids16'])
    books.append(dict(cluster=cl, doi=m['doi'], year=int(m['year']), nclass=ncl, cls=k, key=p['key'],
                      keys=';'.join(sorted({q['key'] for q in ps})), confidence=p['confidence'] or 'none',
                      printed=p['printed'], crole=p['crole'], title=m['title'], subtitle=m['subtitle'],
                      publisher=m['publisher'], type=m['type'], works16=w16, orcids16=o16,
                      rare_name=w16 <= 10 and o16 <= 1, any_support=any(s.values()),
                      strong_support=s['orcid'] or s['aff'] or s['rare'], orcid_other=p['orcid_other'] == 'True',
                      career=p['career'], rare_words=p['rare_words'], lastweek=m['lastweek'] == 'True',
                      tracked=m['doi'].lower() in tracked,
                      phd_only=SIG.get(p['key'], ('', ''))[0] == 'thin' and SIG.get(p['key'], ('', ''))[1] == 'history-phd', **{f'ev_{x}': v for x, v in s.items()}))

rep = {}
rep['books with a historian-role match: first-run name rule (family = last word) / strict rule (whole family name, second initial)'] = [LOOSE_BOOKS, STRICT_BOOKS]
C = Counter
rep['books with a historian-role name match'] = len(books)
rep['by name class (full / initial) x class (a/b/c)'] = {f'{b}/{a}': n for (a, b), n in sorted(C((x['cls'], x['nclass']) for x in books).items())}
for ncl in ('full', 'initial'):
    sub = [x for x in books if x['nclass'] == ncl]
    rep[f'{ncl}: class x confidence'] = {f'{a}/{b}': n for (a, b), n in sorted(C((x['cls'], x['confidence']) for x in sub).items())}
    rep[f'{ncl}: class x year'] = {f'{a}/{b}': n for (a, b), n in sorted(C((x['cls'], x['year']) for x in sub).items())}
    rep[f'{ncl}: class x last week (written 11,337)'] = {f'{a}/{b}': n for (a, b), n in sorted(C((x['cls'], x['lastweek']) for x in sub).items())}
    rep[f'{ncl}: class x tracked name-only (3,772 recomputed)'] = {f'{a}/{b}': n for (a, b), n in sorted(C((x['cls'], x['tracked']) for x in sub).items())}


def bucket_w(n):
    return '0' if n == 0 else '1' if n == 1 else '2-5' if n <= 5 else '6-20' if n <= 20 else '21-100' if n <= 100 else '>100'


def bucket_o(n):
    return '0' if n == 0 else '1' if n == 1 else '2-5' if n <= 5 else '>5'


for k in ('a', 'b', 'c'):
    sub = [x for x in books if x['nclass'] == 'full' and x['cls'] == k]
    rep[f'full {k}: crossref 2016+ works under the name'] = dict(sorted(C(bucket_w(x['works16']) for x in sub).items()))
    rep[f'full {k}: distinct ORCIDs under the name'] = dict(sorted(C(bucket_o(x['orcids16']) for x in sub).items()))
    rep[f'full {k}: rare name (<=10 works, <=1 ORCID)'] = sum(x['rare_name'] for x in sub)
    rep[f'full {k}: evidence'] = {e: sum(x[f'ev_{e}'] for x in sub) for e in ('orcid', 'aff', 'career', 'pub', 'rare')}
    rep[f'full {k}: career out of window'] = sum(x['career'] == 'out' for x in sub)
    rep[f'full {k}: career unknown'] = sum(x['career'] == 'unknown' for x in sub)
    rep[f'full {k}: ORCID on the record, not the key\'s'] = sum(x['orcid_other'] for x in sub)
    rep[f'full {k}: any support / strong support (ORCID, affiliation or rare shared title word)'] = [
        sum(x['any_support'] for x in sub), sum(x['strong_support'] for x in sub)]
    rep[f'full {k}: rare name x any support'] = {f'{a}/{b}': n for (a, b), n in sorted(C((x['rare_name'], x['any_support']) for x in sub).items())}
# options: books per year (new books only, i.e. not last week's layer)
def fa_(x, k='a'):
    return x['nclass'] == 'full' and x['cls'] == k and not x['lastweek']
OPT = {
    'O1 full a + strong fact (ORCID / affiliation / rare shared title word)': lambda x: fa_(x) and x['strong_support'],
    'O2 full a + rare name (<=10 works, <=1 ORCID), no strong fact': lambda x: fa_(x) and x['rare_name'] and not x['strong_support'],
    'O3 full a, the rest (no strong fact, common name)': lambda x: fa_(x) and not x['rare_name'] and not x['strong_support'],
    'O4 full b': lambda x: fa_(x, 'b'),
    'O5 full c': lambda x: fa_(x, 'c'),
    'O6 initials (a/b/c)': lambda x: x['nclass'] == 'initial' and not x['lastweek'],
}
for name, f in OPT.items():
    sub = [x for x in books if f(x)]
    rep[f'{name}: books'] = len(sub)
    rep[f'{name}: by year'] = dict(sorted(C(x['year'] for x in sub).items()))
    rep[f'{name}: without a strong fact, distinct DOIs (OpenAlex lookups)'] = len({x['doi'] for x in sub if not x['strong_support']})
    rep[f'{name}: career out of window'] = sum(x['career'] == 'out' for x in sub)
# recommended split (after the hand check): L = load now, Q = labelling queue
OPT2 = {
    'L1 load: full a + strong fact': lambda x: fa_(x) and x['strong_support'],
    'L2 load: full a + rare name, no strong fact, key not thin-PhD-only, career not out': lambda x: (
        fa_(x) and not x['strong_support'] and x['rare_name'] and not x['phd_only'] and x['career'] != 'out'),
    'Q1 queue: full a, the rest': lambda x: fa_(x) and not x['strong_support'] and not (
        x['rare_name'] and not x['phd_only'] and x['career'] != 'out'),
    'Q1 of which key is thin with history-phd as its only signal': lambda x: fa_(x) and not x['strong_support'] and x['phd_only'],
}
for name, f in OPT2.items():
    sub = [x for x in books if f(x)]
    rep[f'{name}: books'] = len(sub)
    rep[f'{name}: by year'] = dict(sorted(C(x['year'] for x in sub).items()))
    rep[f'{name}: distinct DOIs without a strong fact (OpenAlex lookups)'] = len({x['doi'] for x in sub if not x['strong_support']})
rep['last week overlap: books in last week\'s 11,337 with a historian name match, by class'] = dict(sorted(C(f"{x['nclass']}/{x['cls']}" for x in books if x['lastweek']).items()))
rep['tracked 3,772 overlap, by class'] = dict(sorted(C(f"{x['nclass']}/{x['cls']}" for x in books if x['tracked']).items()))
(HERE / 'report.json').write_text(json.dumps(rep, indent=1) + '\n')
cols = list(books[0])
with gzip.open('/tmp/claude-1000/-home-jic823-historiography/d3abee1e-2938-4bf9-afec-f3685cadff31/scratchpad/books-by-class.csv.gz', 'wt', newline='') as fh:
    w = csv.DictWriter(fh, cols)
    w.writeheader()
    w.writerows(books)

rnd = random.Random(20261202)
fa = [x for x in books if x['nclass'] == 'full']
weak = [x for x in fa if x['cls'] == 'a' and x['any_support'] and not x['strong_support']]
draw = (rnd.sample([x for x in fa if x['cls'] == 'a' and x['strong_support']], 30) + rnd.sample(weak, 30)
        + rnd.sample([x for x in fa if x['cls'] == 'a' and not x['any_support']], 40)
        + rnd.sample([x for x in fa if x['cls'] == 'b'], 40))
labs = dict(rnd=0)
keys = sorted({x['key'] for x in draw})
person = {k: dict(key_label=l, signals=sg, life=f"{b or ''}-{d or ''}", phd=ph or '') for k, l, sg, b, d, ph in db.execute(
    f"""SELECT p.key, p.label, r.signals, p.birth, p.death, p.phd_year FROM '{IN}/persons.parquet' p
        LEFT JOIN read_csv('{HERE.parents[2]}/data/person-facts/person-roles.csv.gz') r USING (key) WHERE p.key IN ?""", [keys]).fetchall()}
for k, ts in db.execute(f"""SELECT key, list(title ORDER BY length(title))[1:4] FROM '{IN}/ptitles.parquet'
                           WHERE key IN ? GROUP BY 1""", [keys]).fetchall():
    person[k]['earlier_titles'] = ' || '.join(t[:90] for t in ts)
SC = ['row', 'draw', 'year', 'printed', 'crole', 'key', 'key_label', 'signals', 'life', 'phd', 'earlier_titles', 'confidence', 'title', 'subtitle', 'publisher', 'type', 'works16',
      'orcids16', 'ev_orcid', 'ev_aff', 'ev_career', 'ev_pub', 'ev_rare', 'rare_words', 'career', 'orcid_other', 'doi']
with open(HERE / 'sample-draw.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, SC, extrasaction='ignore')
    w.writeheader()
    for i, x in enumerate(draw, 1):
        w.writerow(dict(x, row=i, draw='a+strong' if i <= 30 else 'a+weak' if i <= 60 else 'a-none' if i <= 100 else 'b',
                        **person.get(x['key'], {})))
print(json.dumps(rep, indent=1))
