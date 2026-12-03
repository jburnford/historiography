"""Name-route cross-check for the flagged same-author/different-book cases (2026-12-03). Independent of graph
work keys, edition edges and person keys: dissertations.csv -> strict-citations.csv.gz -> authored.csv.gz.
For each flagged person, corpus name keys = '<surname>|<first initial>...' (surname from the graph label, accents
stripped; 'de certeau' and 'certeau' both tried). Lists, per country (2010-25 in_analysis theses, any number of
citations), the 6 corpus titles cited by most theses. Corpus titles are normalised strings (no accents/punctuation);
translations are separate titles here, so this shows what the printed bibliographies say before any edition joining.
Writes works-nameroute.csv."""
import csv
import gzip
import re
import unicodedata
from pathlib import Path

ROOT = Path('/home/jic823/historiography')
C = ROOT / 'data/field-research/dissertation-citations-2026-10-11'
OUT = Path(__file__).resolve().parent
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
GR = ['US', 'GB', 'CA_EN', 'QC', 'BR', 'FR', 'DE']


def norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


flag = [(r['person'], r['label']) for r in csv.DictReader(open(OUT / 'works-flags.csv'))]
pref = {}
for k, lab in flag:
    lab = norm(lab)
    if ',' in lab:
        sur, giv = lab.split(',', 1)
    else:
        parts = lab.replace('.', ' ').split()
        sur, giv = parts[-1], parts[0]
        if parts[-2:-1] and parts[-2] in ('de', 'le', 'van', 'von'):
            sur = parts[-2] + ' ' + parts[-1]
    sur = sur.strip(); ini = giv.strip()[:1]
    keys = {f'{sur}|{ini}'}
    if ' ' in sur:
        keys.add(f"{sur.split(' ', 1)[1]}|{ini}")
    if sur == 'holanda':
        keys = {'holanda|s', 'buarque de holanda|s', 'holanda|sergio'}
    pref[k] = (lab, keys)
th = {}
for r in csv.DictReader(open(C / 'dissertations.csv', newline='', encoding='utf-8')):
    if r['in_analysis'] != 'True' or r['country'] not in ('US', 'GB', 'CA', 'BR', 'FR', 'DE'):
        continue
    try:
        y = int(r['year'])
    except ValueError:
        continue
    if 2010 <= y <= 2025:
        th[r['id']] = r['country'] if r['country'] != 'CA' else ('QC' if r['institution'] in QC else 'CA_EN')
sur2 = {}
for k, (lab, keys) in pref.items():
    for x in keys:
        s, _, ini = x.partition('|')
        sur2.setdefault(s, []).append((k, ini))
who = {}
with gzip.open(C / 'authored.csv.gz', 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        s, _, g = r['person_key'].partition('|')
        for k, ini in sur2.get(s, ()):
            if g.startswith(ini):
                who.setdefault(r['work_id'], set()).add(k)
cnt = {}
with gzip.open(C / 'strict-citations.csv.gz', 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        g = th.get(r['dissertation_id'])
        if not g:
            continue
        for k in who.get(r['work_id'], ()):
            cnt.setdefault((k, g, r['work_id']), set()).add(r['dissertation_id'])
rows = []
for k, (lab, keys) in pref.items():
    for g in GR:
        items = sorted(((len(v), w) for (kk, gg, w), v in cnt.items() if kk == k and gg == g), reverse=True)[:6]
        rows.append([k, lab, '/'.join(sorted(keys)), g] + [f'{w.split("|", 1)[-1][:70]} [{n}]' for n, w in items])
with open(OUT / 'works-nameroute.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['person', 'label', 'name_keys', 'country', 't1', 't2', 't3', 't4', 't5', 't6']); w.writerows(rows)
print(len(rows))
