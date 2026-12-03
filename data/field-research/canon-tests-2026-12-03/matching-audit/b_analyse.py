"""Part B analysis: join Sol's judgements (sol/out-*.json) with the sample (b-sample.csv); for Sol-named first
authors/editors, check person.parquet for a person with that name (a missed link to an existing key, or a
namesake). Name test, on accent-folded lower-case tokens: 'full' = surname and the full first given name equal to a
person label's last and first tokens; 'initial' = surname and first initial equal. Writes b-judged.csv, b-summary.csv.
"""
import csv
import glob
import json
import re
import unicodedata
import collections
from common import G, OUT, connect

db = connect()


def fold(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z ]+', ' ', s).split()


people_full, people_init = collections.Counter(), collections.Counter()
for (lab,) in db.execute(f"select label from '{G}/person.parquet' where label is not null").fetchall():
    t = fold(lab)
    if len(t) >= 2:
        people_full[(t[-1], t[0])] += 1
        people_init[(t[-1], t[0][0])] += 1

judg = {}
for f in sorted(glob.glob(str(OUT / 'sol/out-*.json'))):
    txt = open(f).read().strip()
    txt = re.sub(r'^```(json)?|```$', '', txt).strip()
    for r in json.loads(txt):
        judg[r['item']] = r
rows = []
for s in csv.DictReader(open(OUT / 'b-sample.csv', newline='')):
    j = judg.get(s['item'])
    if not j:
        continue
    first = (j.get('author') or '').split(';')[0].strip()
    match = ''
    if first and j.get('author_role') in ('author', 'editor'):
        if ',' in first:
            sur, giv = first.split(',', 1)
        else:
            parts = first.split(); sur, giv = (parts[-1], ' '.join(parts[:-1])) if parts else ('', '')
        st, gt = fold(sur), fold(giv)
        if st and gt:
            key = (st[-1], gt[0])
            match = 'full' if people_full[key] else ('initial' if people_init[(st[-1], gt[0][0])] else 'none')
    rows.append({**{k: s[k] for k in ('item', 'win', 'country', 'kind', 'year', 'citing_theses_in_cell')},
                 'sol_type': j.get('type'), 'sol_author': j.get('author'), 'author_role': j.get('author_role'),
                 'secondary': j.get('secondary'), 'prominent': j.get('prominent'), 'person_name_match': match,
                 'basis': j.get('basis'), 'url': j.get('url')})
with open(OUT / 'b-judged.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

out = []
for win in ('2000-04', '2020-25'):
    R = [r for r in rows if r['win'] == win]; n = len(R)
    add = lambda m, k: out.append([win, m, k, round(k / n, 3) if n else '', n])
    for t, k in collections.Counter(r['sol_type'] for r in R).most_common():
        add('type: ' + str(t), k)
    sec_ind = [r for r in R if r['secondary'] is True and r['author_role'] in ('author', 'editor')]
    add('secondary by an identifiable scholar', len(sec_ind))
    add('secondary, prominent = yes', sum(r['prominent'] == 'yes' for r in sec_ind))
    add('secondary, prominent = unsure', sum(r['prominent'] == 'unsure' for r in sec_ind))
    add('identifiable individual author/editor (any type)', sum(r['author_role'] in ('author', 'editor') for r in R))
    add('person key with same surname + first given name exists', sum(r['person_name_match'] == 'full' for r in R))
    add('  of which secondary', sum(r['person_name_match'] == 'full' and r['secondary'] is True for r in R))
    add('  of which secondary + prominent', sum(r['person_name_match'] == 'full' and r['prominent'] == 'yes' for r in R))
    add('person key with same surname + initial only', sum(r['person_name_match'] == 'initial' for r in R))
    add('no person key with that name', sum(r['person_name_match'] == 'none' for r in R))
with open(OUT / 'b-summary.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['win', 'measure', 'items', 'share', 'judged']); w.writerows(out)
for r in out:
    print(r)
