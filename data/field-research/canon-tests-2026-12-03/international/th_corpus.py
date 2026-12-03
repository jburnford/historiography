"""Name-route cross-check for Thompson and Hobsbawm books (2026-12-03). Independent of graph matching and person
keys: dissertations.csv -> strict-citations.csv.gz (dissertation id, corpus work id) -> authored.csv.gz (parsed
name key). Every corpus work whose name key is shaped like Thompson's or Hobsbawm's is grouped by the same title
rules as thompson_hobsbawm.py, applied to the title part of the corpus work id ('W:name|title'). For Thompson
only titles that hit a named rule count (the 'thompson|e' key pools other E. Thompsons); for Hobsbawm unmatched
titles go to 'Other'. Denominator: in_analysis theses 2000-25 with >= 30 parsed corpus citations (no graph key
needed, so French theses without a graph key are included).
Writes th-corpus-books.csv and th-corpus-titles.csv (every title with counts, to check the grouping)."""
import csv
import gzip
import re
from pathlib import Path
import importlib.util

ROOT = Path('/home/jic823/historiography')
C = ROOT / 'data/field-research/dissertation-citations-2026-10-11'
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('thr', OUT / 'th_rules.py'); thr = importlib.util.module_from_spec(spec); spec.loader.exec_module(thr)
RULES = thr.RULES
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
th = {}
for r in csv.DictReader(open(C / 'dissertations.csv', newline='', encoding='utf-8')):
    if r['in_analysis'] != 'True' or r['country'] not in ('US', 'GB', 'CA', 'BR', 'FR', 'DE'):
        continue
    try:
        y = int(r['year'])
    except ValueError:
        continue
    if not 2000 <= y <= 2025:
        continue
    g = r['country'] if r['country'] != 'CA' else ('QC' if r['institution'] in QC else 'CA_EN')
    th[r['id']] = (g, '2000-09' if y <= 2009 else '2010-14' if y <= 2014 else '2015-19' if y <= 2019 else '2020-25')
who = {}
with gzip.open(C / 'authored.csv.gz', 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        k = r['person_key']
        if k.startswith('hobsbaw'):
            who.setdefault(r['work_id'], set()).add('p-384')
        elif re.match(r'thompson\|(e|e p|edward p|edward palmer|ep)$', k):
            who.setdefault(r['work_id'], set()).add('p-380')
ncit, hits = {}, {}
with gzip.open(C / 'strict-citations.csv.gz', 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        d = r['dissertation_id']
        if d not in th:
            continue
        ncit[d] = ncit.get(d, 0) + 1
        for p in who.get(r['work_id'], ()):
            hits.setdefault((p, r['work_id']), set()).add(d)
use = {d for d, n in ncit.items() if n >= 30}
den = {}
for d in use:
    g, w = th[d]
    den[(g, w)] = den.get((g, w), 0) + 1


def group(p, wid):
    t = wid.split('|', 1)[-1].lower()
    for name, rx in RULES[p][:-1]:
        if re.search(rx, t):
            return name
    return None if p == 'p-380' else RULES[p][-1][0]


cells, titles = {}, []
GRPS = ['US', 'GB', 'CA_EN', 'QC', 'BR', 'FR', 'DE']
for (p, wid), ds in hits.items():
    gr = group(p, wid)
    ds = ds & use
    if not ds:
        continue
    byc = {}
    for d in ds:
        g, w = th[d]
        byc[g] = byc.get(g, 0) + 1
        if gr:
            for key in ((p, gr, g, w), (p, '(any listed work)', g, w)):
                cells.setdefault(key, set()).add(d)
    titles.append([p, gr or '(not counted)', wid, len(ds)] + [byc.get(g, 0) for g in GRPS])
NAMES = {'p-380': 'E. P. Thompson', 'p-384': 'Eric Hobsbawm'}
with open(OUT / 'th-corpus-books.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['person', 'book_group', 'country', 'window', 'theses_30plus_citations', 'citing', 'share'])
    for p in NAMES:
        for gr in ['(any listed work)'] + [n for n, _ in RULES[p]]:
            for g in GRPS:
                for w in ['2000-09', '2010-14', '2015-19', '2020-25']:
                    n = den.get((g, w), 0); k = len(cells.get((p, gr, g, w), ()))
                    wr.writerow([NAMES[p], gr, g, w, n, k, round(k / n, 4) if n else ''])
with open(OUT / 'th-corpus-titles.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['person', 'book_group', 'corpus_work_id', 'theses'] + GRPS)
    wr.writerows(sorted(titles, key=lambda x: -x[3]))
print(sorted(den.items()))
