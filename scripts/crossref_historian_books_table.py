"""Recent Crossref books by keys with historian evidence, found by the printed name (2026-12-02) -> one linked-layer table.

The historian-books probe (data/identifiers/historian-books-probe-2026-12-02) matched the printed authors / editors of
2016-2026 Crossref books the graph lacked to person keys whose role is historian. The owner approved two classes
(2026-12-02):
  L1  full first given name + whole family name equal to exactly ONE person key of any role (that key historian-role),
      and a strong fact: the key's ORCID on the record, one of the key's institutions in the printed affiliation, or a
      rare title word (<= 30 Crossref book titles of 2016+) shared with the key's pre-2016 titles;          1,399 books
  L2  the same unique full-name match, the name rare in Crossref (<= 10 works of 2016+, <= 1 ORCID), no strong fact;
      the key not 'thin, history-PhD only'; the book year not outside the key's career window;               2,065 books
Each book carries one credit: its best printed name (the probe's best pair).

Inputs (round folder data/identifiers/historian-name-books-2026-12-02):
  selected.csv.gz             the probe's per-book rows of the two classes (probe key, printed name, role, evidence)
  spark-books.csv.gz          cluster, representative DOI, year, all DOIs, ISBNs (extract_spark.py on spark)
  spark-records.csv.gz        title / subtitle / publisher / type of every record of those books
  spark-contributors.csv.gz   every printed author / editor of every record (ORCID, affiliation as printed)
Checks made here, against the CURRENT state:
  - the probe key is resolved through the key log (build/keylog-state.sqlite, read only; merges followed). A key that
    was split, withdrawn or retyped, or that no longer resolves to one person key, drops the book;
  - the surviving key must still be historian-role in data/person-facts/person-roles.csv.gz and not thin with
    history-phd as its only signal;
  - a book is dropped if any of its DOIs or ISBNs is an anchor in the key log, is on a work node of the last build
    (build/graph/work.parquet), is in data/graph/crossref-recent-books.csv.gz (DOI, alternates, ISBNs), or appears in
    any other git-tracked data/graph table of loaded rows (not held / excluded / sample / audit / report / wrong /
    candidate tables); or if its main title (+-1 year, 2014 on) or full title (5+ words, any year) is that of a graph
    book / other node. Recent-books nodes are not title twins: same Crossref clustering, so a same title there is by
    other people (the probe's rule).
  This layer's own rows (`doi:` keys written here, and the output file) never count as twins of themselves on reruns.

    python3 scripts/crossref_historian_books_table.py
"""
import csv
import gzip
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
ROUND = ROOT / 'data/identifiers/historian-name-books-2026-12-02'
ROUND_NAME = 'historian-name-books-2026-12-02'
SOURCE = 'crossref-2026-03-data-file'
OUT = ROOT / 'data/graph/crossref-historian-books.csv.gz'
RECENT = ROOT / 'data/graph/crossref-recent-books.csv.gz'
SNAP = ROOT / 'build/keylog-state.sqlite'
WORK = ROOT / 'build/graph/work.parquet'
ROLES = ROOT / 'data/person-facts/person-roles.csv.gz'
AFFILS = ROOT / 'build/graph/affiliated_with.parquet'
INSTS = ROOT / 'build/graph/institution.parquet'
COLS = ['doi', 'title', 'subtitle', 'year', 'publisher', 'type', 'isbns', 'contributors', 'person', 'role', 'class',
        'fact', 'printed', 'person_label', 'probe_key', 'alternates', 'source', 'round']
RETIRED = {'merged', 'split', 'retyped', 'withdrawn'}
ARTICLES = {'the', 'a', 'an', 'le', 'la', 'les', 'l', 'der', 'die', 'das', 'el', 'il', 'lo', 'los', 'las', 'un', 'une'}
ISBN_RE = re.compile(r'97[89]\d{10}')
DOI_RE = re.compile(r'10\.\d{4,9}/[^\s,;|"\']+', re.I)


def rows(path):
    with gzip.open(path, 'rt', newline='', encoding='utf-8') as fh:
        yield from csv.DictReader(fh)


def writecsv(path, data, cols):
    with gzip.open(path, 'wt', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(data)


def ctitle(t):
    return ' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(t or '')).split())


def title_key(t):                       # = crossref_recent_books_table.title_key
    t = re.sub(r"['’‘ʼ]", '', t or '')
    t = re.sub(r'\s*&\s*', ' and ', t)
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    w = re.sub(r'[^a-z0-9 ]+', ' ', t).split()
    while w and w[0] in ARTICLES:
        w = w[1:]
    return ' '.join(w[:10])


def mainpart(t):
    return re.split(r'\s*[:;/]\s*|\s+[-–—]\s+|\.\s+', t or '')[0]


def fold(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).split())


def orcid_of(x):
    m = re.search(r'([0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9xX])', x or '')
    return m.group(1).lower() if m else ''


class KeyLog:
    """Read-only lookups in the key-log cache (scripts/keylog_snapshot.py); the cache must be at the log's end."""

    def __init__(self, path):
        self.con = sqlite3.connect(f'file:{path}?mode=ro', uri=True, timeout=60)

    def rec(self, key):
        r = self.con.execute('SELECT type, label, status, anchors, replaced_by FROM keys WHERE key = ?', (key,)).fetchone()
        return None if r is None else dict(type=r[0], label=r[1], status=r[2], anchors=json.loads(r[3]),
                                           replaced_by=json.loads(r[4]))

    def current(self, key):
        """identifiers.State.lookup for a key: follow retirements to the live key(s); also the path's statuses"""
        out, todo, seen, how = [], [key], set(), []
        while todo:
            k = todo.pop()
            if k in seen:
                continue
            seen.add(k)
            r = self.rec(k)
            if r is None:
                how.append('unknown')
                continue
            if r['status'] in RETIRED:
                how.append(r['status'])
                todo.extend(r['replaced_by'])
            else:
                out.append(k)
        return sorted(out), how

    def anchor(self, a):
        r = self.con.execute('SELECT key FROM anchor WHERE anchor = ?', (a,)).fetchone()
        return r[0] if r else None


def main():
    report = Counter()
    sel = {r['cluster']: r for r in rows(ROUND / 'selected.csv.gz')}
    books = {r['cluster']: r for r in rows(ROUND / 'spark-books.csv.gz')}
    recs = defaultdict(list)
    for r in rows(ROUND / 'spark-records.csv.gz'):
        recs[r['cluster']].append(r)
    contrib = defaultdict(list)
    for r in rows(ROUND / 'spark-contributors.csv.gz'):
        contrib[r['doi']].append(r)
    report['books in the approved classes (probe)'] = len(sel)
    for c in sel.values():
        report[f"probe class {c['load_class']}"] += 1
    assert set(sel) == set(books), 'spark extract does not cover the selection'

    drop = {}                                   # cluster -> first reason

    def out_(c, why):
        if c not in drop:
            drop[c] = why

    # ---- 1. person keys against the current key log ----
    st = subprocess.run([sys.executable, str(ROOT / 'scripts/keylog_snapshot.py'), 'status'], capture_output=True, text=True).stdout
    m = re.search(r'at (\[.*?\]); .* log ends at (\[.*?\])', st)
    if not m or json.loads(m.group(1).replace("'", '"')) != json.loads(m.group(2).replace("'", '"')):
        raise SystemExit(f'key-log cache is behind the log: {st.strip()}')
    kl = KeyLog(SNAP)
    roles = {}
    for r in rows(ROLES):
        roles[r['key']] = (r['role'], r['confidence'], r['signals'])
    person = {}
    for c, s in sel.items():
        cur, how = kl.current(s['key'])
        if how:
            report['probe keys retired since the probe: ' + '/'.join(sorted(set(how)))] += 1
        if len(cur) != 1:
            out_(c, f"probe key {s['key']} no longer resolves to one key ({'/'.join(how) or 'none'})")
            continue
        r = kl.rec(cur[0])
        if r['type'] != 'person':
            out_(c, f"probe key {s['key']} now resolves to a {r['type']} key")
            continue
        role, conf, sig = roles.get(cur[0], ('', '', ''))
        if role != 'historian':
            out_(c, f'current key {cur[0]} is not historian-role ({role or "no role row"})')
            continue
        if s['load_class'] == 'L2' and conf == 'thin' and sig == 'history-phd':
            out_(c, f'current key {cur[0]} is thin, history-PhD only')
            continue
        if cur[0] != s['key']:
            report['probe keys replaced by their merge successor'] += 1
        person[c] = (cur[0], r['label'], r['anchors'])

    # ---- 2. already in the graph or in the recent-books layer ----
    own = {f"doi:{b['rep'].lower()}" for b in books.values()}
    dois = {c: {d.lower() for d in b['dois'].split(';') if d} | {b['rep'].lower()} for c, b in books.items()}
    isbns = {c: {x for x in b['isbns'].split(';') if x} for c, b in books.items()}
    by_doi = defaultdict(set)
    for c, ds in dois.items():
        for d in ds:
            by_doi[d].add(c)
    by_isbn = defaultdict(set)
    for c, xs in isbns.items():
        for x in xs:
            by_isbn[x].add(c)
    # (a) key-log anchors
    for c in books:
        for d in sorted(dois[c]):
            k = kl.anchor(f'doi:{d}')
            if k:
                out_(c, f'DOI {d} is an anchor of {k} in the key log')
        for x in sorted(isbns[c]):
            k = kl.anchor(f'isbn:{x}')
            if k:
                out_(c, f'ISBN {x} is an anchor of {k} in the key log')
    # (b) the recent-books layer (DOI, alternates, ISBNs). Not titles: its books come from the same Crossref clustering,
    # which already joined records of one title and one family name, so a same-title book there is by other people
    # (probe rule of 2026-12-02: "last week's layer is not counted as a twin")
    rb_keys = set()
    for r in rows(RECENT):
        rb_keys.add(r['doi'])
        for d in [r['doi']] + (r['alternates'] or '').split(';'):
            for c in by_doi.get(d[4:].lower(), ()):
                out_(c, f'DOI {d[4:]} is in crossref-recent-books ({r["doi"]})')
        for x in (r['isbns'] or '').split(';'):
            for c in by_isbn.get(x, ()):
                out_(c, f'ISBN {x} is in crossref-recent-books ({r["doi"]})')
    # (c) work nodes of the last build (this layer's own nodes left out)
    db = duckdb.connect()
    db.execute("SET memory_limit='2GB'; SET threads=2")
    db.execute('CREATE TEMP TABLE own(key VARCHAR)')
    db.executemany('INSERT INTO own VALUES (?)', [(k,) for k in sorted(own)])
    db.execute('CREATE TEMP TABLE rbk(key VARCHAR)')
    db.executemany('INSERT INTO rbk VALUES (?)', [(k,) for k in sorted(rb_keys)])
    db.execute('CREATE TEMP TABLE d(doi VARCHAR)')
    db.executemany('INSERT INTO d VALUES (?)', [(f'doi:{x}',) for x in sorted(by_doi)])
    for key, a in db.execute(f"""SELECT w.key, x.a FROM (SELECT key, unnest(anchors) a FROM '{WORK}'
                                 WHERE key NOT IN (SELECT key FROM own)) x JOIN d ON lower(x.a) = d.doi
                                 JOIN '{WORK}' w ON w.key = x.key""").fetchall():
        for c in by_doi[a[4:].lower()]:
            out_(c, f'DOI {a[4:]} is on graph node {key}')
    db.execute('CREATE TEMP TABLE i(isbn VARCHAR)')
    db.executemany('INSERT INTO i VALUES (?)', [(x,) for x in sorted(by_isbn)])
    for key, x in db.execute(f"""SELECT key, x FROM (SELECT key, unnest(regexp_extract_all(isbn, '97[89][0-9]{{10}}')) x FROM '{WORK}'
                                 WHERE isbn IS NOT NULL AND key NOT IN (SELECT key FROM own)) SEMI JOIN i ON i.isbn = x""").fetchall():
        for c in by_isbn[x]:
            out_(c, f'ISBN {x} is on graph node {key}')
    # (d) any other tracked data/graph table naming one of the DOIs (another layer's node or edge). Tables of rows that
    # are NOT loaded (held, excluded, samples, audits, reports, wrong credits, candidates) do not put a book in the graph.
    not_loaded = re.compile(r'held|excluded|sample|audit|report|wrong|candidates')
    fd, pats = tempfile.mkstemp(suffix='.txt')
    pats = Path(pats)
    os.close(fd)
    pats.write_text('\n'.join(sorted(by_doi)) + '\n')
    try:
        files = [f for f in subprocess.run(['git', 'ls-files', 'data/graph'], cwd=ROOT, capture_output=True, text=True,
                                           check=True).stdout.split()
                 if f.endswith(('.csv', '.csv.gz', '.json', '.jsonl', '.jsonl.gz')) and not not_loaded.search(f)
                 and f not in (str(OUT.relative_to(ROOT)), str(RECENT.relative_to(ROOT)))]
        for f in files:
            p = subprocess.run(['zgrep', '-F', '-i', '-f', str(pats), str(ROOT / f)], capture_output=True, text=True)
            for line in p.stdout.splitlines():
                for d in DOI_RE.findall(line):
                    d = d.lower().rstrip('.)')
                    for c in by_doi.get(d, ()):
                        out_(c, f'DOI {d} is in {f}')
    finally:
        pats.unlink()
    # (e) title twins: graph book / other nodes; this layer's own nodes and the recent-books layer's left out (see (b))
    reps = {}
    for c, b in books.items():
        rep = next((r for r in recs[c] if r['doi'].lower() == b['rep'].lower()), recs[c][0])
        t, s = ctitle(rep['title']), ctitle(rep['subtitle'])
        mk = title_key(mainpart(t))
        fk = title_key(t + ' ' + s) if s and not t.lower().startswith(s.lower()) else title_key(t)
        reps[c] = (rep, mk, fk)
    want_m = {v[1] for v in reps.values() if v[1]}
    want_f = {v[2] for v in reps.values() if len(v[2].split()) >= 5}
    gt, gf = defaultdict(set), {}
    cur = db.execute(f"""SELECT key, label, year FROM '{WORK}' WHERE kind IN ('book', 'other') AND label IS NOT NULL
                         AND key NOT IN (SELECT key FROM own) AND key NOT IN (SELECT key FROM rbk)""")
    while batch := cur.fetchmany(100000):
        for key, lab, y in batch:
            t = lab.split(' / ')[0]
            if y is not None and y >= 2014:
                mk = title_key(mainpart(t))
                if mk in want_m:
                    gt[mk].add((y, key))
            fk = title_key(t)
            if fk in want_f:
                gf[fk] = key
    for c, (rep, mk, fk) in reps.items():
        y = int(books[c]['year'])
        hit = next((k for gy, k in sorted(gt.get(mk, ())) if abs(gy - y) <= 1), None) if mk else None
        if hit:
            out_(c, f'main title +-1 year = graph node {hit}')
        elif fk in gf:
            out_(c, f'full title = graph node {gf[fk]}')

    # ---- 3. the supporting fact, rows ----
    affs = defaultdict(set)
    for k, lab in db.execute(f"""SELECT DISTINCT a."from", i.label FROM '{AFFILS}' a JOIN '{INSTS}' i ON i.key = a."to"
                                 WHERE i.label IS NOT NULL""").fetchall():
        if len(fold(lab)) >= 6:
            affs[k].add(lab)
    out, excluded = [], []
    for c in sorted(sel, key=int):
        s, b = sel[c], books[c]
        if c in drop:
            excluded.append(dict(cluster=c, doi=f"doi:{b['rep']}", year=b['year'], load_class=s['load_class'],
                                 probe_key=s['key'], printed=s['printed'], title=s['title'], reason=drop[c]))
            why = drop[c]
            why = (re.sub(r'^(DOI|ISBN) \S+ is in (\S+).*', r'\1 in \2', why) if ' is in ' in why else
                   re.sub(r'^(DOI|ISBN) \S+ is (an anchor of|on graph node) .*', r'\1 \2 another key / node', why))
            why = re.sub(r' (graph node|crossref-recent-books) \S+$', r' \1', why)
            why = re.sub(r'(probe|current) key \S+', r'\1 key', why)
            report[f"excluded ({s['load_class']}): {why}"] += 1
            continue
        key, label, anchors = person[c]
        rep = reps[c][0]
        recd = [r['doi'] for r in recs[c]]
        people = contrib.get(rep['doi']) or next((contrib[d] for d in recd if contrib.get(d)), [])
        people = sorted(people, key=lambda p: (p['role'] != 'author', int(p['seq'] or 0)))
        cells = []
        for p in people:
            nm = ' '.join(' '.join(x for x in (p['given'], p['family'] or p['name']) if x).split())
            cells.append(f"{p['role']}|{nm}|{orcid_of(p['orcid'])}")
        # the printed name of the credit, on every record of the book
        mine = [p for d in recd for p in contrib.get(d, []) if p['role'] == s['crole']
                and fold(' '.join(x for x in (p['given'], p['family']) if x)) == fold(s['printed'])]
        facts = []
        if s['load_class'] == 'L1':
            korc = {a[6:].lower() for a in anchors if a.startswith('orcid:')}
            o = sorted({orcid_of(p['orcid']) for p in mine} & korc)
            if o:
                facts.append(f'orcid:{o[0]}')
            elif s['ev_orcid'] == 'True':
                facts.append('orcid (probe; key ORCID at the 2026-11-27 build)')
            pa = [fold(p['affiliation']) for p in mine if p['affiliation']]
            inst = sorted(i for i in affs.get(key, set()) | affs.get(s['key'], set()) if any(fold(i) in a for a in pa))
            if inst:
                facts.append(f'affiliation:{inst[0]}')
            elif s['ev_aff'] == 'True':
                facts.append('affiliation (probe)')
            if s['rare_words']:
                facts.append(f"title words:{s['rare_words']}")
            if not facts:
                raise SystemExit(f'L1 book without a fact: {c}')
        else:
            facts.append(f"rare name: {s['works16']} Crossref works 2016+, {s['orcids16']} ORCID")
        for f in facts:
            report[f"{s['load_class']} fact {f.split(':')[0].split(' (')[0]}"] += 1
        alts = sorted(f'doi:{d}' for d in dois[c] if d != b['rep'].lower())
        out.append(dict(doi=f"doi:{b['rep']}", title=ctitle(rep['title']), subtitle=ctitle(rep['subtitle']), year=b['year'],
                        publisher=ctitle(rep['publisher']), type=rep['type'], isbns=b['isbns'], contributors='; '.join(cells),
                        person=key, role='editor' if s['crole'] == 'editor' else 'author', **{'class': s['load_class']},
                        fact='; '.join(facts), printed=s['printed'], person_label=label, probe_key=s['key'],
                        alternates=';'.join(alts), source=SOURCE, round=ROUND_NAME))
        report[f"written {s['load_class']}"] += 1
        report[f"written {s['load_class']} {'editor' if s['crole'] == 'editor' else 'author'}"] += 1
        report[f"written by year {b['year']} {s['load_class']}"] += 1
    keys = Counter(r['doi'] for r in out)
    assert max(keys.values()) == 1, 'one row per book'
    writecsv(OUT, out, COLS)
    writecsv(ROUND / 'excluded.csv.gz', excluded, ['cluster', 'doi', 'year', 'load_class', 'probe_key', 'printed', 'title', 'reason'])
    report['books written'] = len(out)
    report['distinct person keys credited'] = len({r['person'] for r in out})
    rep = {k: report[k] for k in sorted(report)}
    (ROUND / 'report.json').write_text(json.dumps(rep, indent=1) + '\n')
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    sys.exit(main())
