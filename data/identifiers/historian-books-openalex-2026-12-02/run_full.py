"""Full OpenAlex run over the historian-books queue Q1 (31,960 books), 2026-12-02. Classify only: nothing is loaded,
the key log, data/graph and build/graph are only read.

Same rules as the pilot (../historian-books-openalex-pilot-2026-12-02/pilot.py: name_match, classify, the
dated-C2 variant). Person keys are resolved against the current key log: the read-only SQLite snapshot
build/keylog-state.sqlite, after checking that its seq equals the log's last event. Merged keys follow replaced_by;
the graph facts of the build key and the resolved key are pooled.

    python3 run_full.py books BOOKS_BY_CLASS.csv.gz      # the Q1 pool -> build/openalex-books-2026-12-02/books.json
    python3 run_full.py resolve                          # build key -> current key, label, ORCID anchors
    python3 run_full.py facts PROBE_AFFILS.parquet       # graph facts (build/graph Parquet, read-only)
    python3 run_full.py fetch                            # OpenAlex; resumable; stops near 8,900 daily credits
    python3 run_full.py classify                         # classified.csv.gz, report.json, orcid-anchor-conflicts.csv
    python3 run_full.py draw                             # fresh hand-check draw (not the pilot's 200)

API key: read from the git-ignored openalex-api-key.txt, sent only as an Authorization header; never printed,
logged or cached. /rate-limit is not called. Only 200 and 404 responses are cached; any refusal (401/402/403, or 429
after retries) stops the run cleanly, and a re-run resumes from the cache.
"""
import csv
import gzip
import hashlib
import importlib.util
import json
import random
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GRAPH = ROOT / 'build' / 'graph'
WORK = ROOT / 'build' / 'openalex-books-2026-12-02'
CACHE = WORK / 'cache'
PILOT_CACHE = ROOT / 'build' / 'openalex-books-pilot-2026-12-02' / 'cache'
CREDIT_STOP = 8900
CREDITS_BEFORE = int(__import__('os').environ.get('OPENALEX_CREDITS_BEFORE', '0'))   # paid requests made earlier today
spec = importlib.util.spec_from_file_location('pilot', HERE.parent / 'historian-books-openalex-pilot-2026-12-02' / 'pilot.py')
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
STRATUM_ORDER = ['unique-no-fact', 'career-publisher-only', 'old-phd-only']


def stratum(b):
    return 'old-phd-only' if b['phd_only'] else 'career-publisher-only' if b['any_support'] else 'unique-no-fact'


# ---------------------------------------------------------------- the pool
def cmd_books(path):
    keep = ('doi', 'title', 'subtitle', 'year', 'type', 'publisher', 'printed', 'crole', 'key', 'confidence')
    books = []
    for b in csv.DictReader(gzip.open(path, 'rt', encoding='utf-8')):
        for k in ('lastweek', 'strong_support', 'rare_name', 'phd_only', 'any_support'):
            b[k] = P.truthy(b[k])
        if (b['nclass'] == 'full' and b['cls'] == 'a' and not b['lastweek'] and not b['strong_support']
                and not (b['rare_name'] and not b['phd_only'] and b['career'] != 'out')):
            books.append(dict({k: b[k] for k in keep}, stratum=stratum(b)))
    # 2026-12-03: (book, key) pairs this probe has refuted (OpenAlex main rule + hand checks) never re-enter a queue
    refuted = ROOT / 'data' / 'graph' / 'crossref-historian-books-refuted.csv.gz'
    if refuted.exists():
        gone = {(r['doi'][4:].lower(), k) for r in csv.DictReader(gzip.open(refuted, 'rt', encoding='utf-8'))
                for k in (r['person'], r['probe_key'])}
        n = len(books)
        books = [b for b in books if (b['doi'].lower(), b['key']) not in gone]
        print('refuted pairs left out:', n - len(books))
    books.sort(key=lambda b: (STRATUM_ORDER.index(b['stratum']), b['doi'].lower()))
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'books.json').write_text(json.dumps(books))
    print(len(books), Counter(b['stratum'] for b in books))


# ---------------------------------------------------------------- key log (read-only snapshot)
def cmd_resolve():
    sys.path.insert(0, str(ROOT / 'scripts'))
    import keylog_snapshot as K
    books = json.loads((WORK / 'books.json').read_text())
    con = sqlite3.connect(f'file:{ROOT}/build/keylog-state.sqlite?mode=ro', uri=True)
    seq = int(con.execute("select v from meta where k='seq'").fetchone()[0])
    log_seq = K.last_seq(K.I.DEFAULT_DIR)
    if seq != log_seq:
        sys.exit(f'key-log snapshot at seq {seq}, log at {log_seq}: rebuild the snapshot first')
    res = {}
    for k in sorted({b['key'] for b in books}):
        cur, path = k, [k]
        while True:
            row = con.execute('select status, replaced_by, label, anchors from keys where key=?', (cur,)).fetchone()
            if row is None:
                res[k] = dict(key=None, status='missing', path=path)
                break
            status, rep, label, anchors = row
            rep = json.loads(rep or '[]')
            if status == 'merged' and len(rep) == 1 and len(path) < 10:
                cur = rep[0]
                path.append(cur)
                continue
            res[k] = dict(key=cur, status=status, label=label, path=path,
                          orcids=sorted(a[6:] for a in json.loads(anchors or '[]') if a.startswith('orcid:')),
                          replaced_by=rep if status != 'active' else [])
            break
    (WORK / 'resolve.json').write_text(json.dumps(dict(seq=seq, keys=res)))
    print('log seq', seq, Counter(v['status'] for v in res.values()),
          sum(v.get('key') not in (None, k) for k, v in res.items()), 'resolved to another key')


# ---------------------------------------------------------------- graph facts
def cmd_facts(affils):
    import duckdb
    rs = json.loads((WORK / 'resolve.json').read_text())['keys']
    keys = sorted({k for k in rs} | {v['key'] for v in rs.values() if v.get('key')})
    db = duckdb.connect()
    db.execute("SET memory_limit='1500MB'; SET threads=2")
    db.execute("CREATE TEMP TABLE k AS SELECT unnest(?::VARCHAR[]) AS key", [keys])
    F = {k: dict(orcids=set(), insts=[], dois=set(), wids=set(), wid_year={}, label=None, birth=None, death=None, phd=None)
         for k in keys}
    for k, lab, anchors, orc in db.execute(f"SELECT p.key, p.label, p.anchors, p.orcid FROM '{GRAPH}/person.parquet' p JOIN k USING (key)").fetchall():
        F[k]['label'] = lab
        F[k]['orcids'] |= {a[6:] for a in anchors or [] if a.startswith('orcid:')} | ({orc} if orc else set())
    for k, b, d in db.execute(f"SELECT key, birth, death FROM read_csv('{ROOT}/data/person-facts/life-years.csv.gz') JOIN k USING (key)").fetchall():
        F[k]['birth'], F[k]['death'] = b, d
    for k, lab, ror, src, kind, fy, ly in db.execute(f"""
            SELECT a."from", i.label, i.ror, a.source, a.kind, a.first_year, a.last_year FROM '{GRAPH}/affiliated_with.parquet' a
            JOIN k ON k.key = a."from" JOIN '{GRAPH}/institution.parquet' i ON i.key = a."to" """).fetchall():
        F[k]['insts'].append(dict(label=lab, ror=ror, source=src, kind=kind, first=fy, last=ly))
    for k, lab, ror, yr in db.execute(f"""
            SELECT au."from", i.label, i.ror, w.year FROM '{GRAPH}/authored.parquet' au JOIN k ON k.key = au."from"
            JOIN '{GRAPH}/awarded_by.parquet' ab ON ab."from" = au."to" JOIN '{GRAPH}/institution.parquet' i ON i.key = ab."to"
            JOIN '{GRAPH}/work.parquet' w ON w.key = au."to" """).fetchall():
        F[k]['insts'].append(dict(label=lab, ror=ror, source='thesis', kind='education', first=yr, last=yr))
        F[k]['phd'] = min(F[k]['phd'] or 9999, yr or 9999)
    for k, anchors, wy in db.execute(f"""
            SELECT e."from", w.anchors, w.year FROM (SELECT "from", "to" FROM '{GRAPH}/authored.parquet'
            UNION ALL SELECT "from", "to" FROM '{GRAPH}/edited.parquet') e
            JOIN k ON k.key = e."from" JOIN '{GRAPH}/work.parquet' w ON w.key = e."to" """).fetchall():
        for a in anchors or []:
            if a.startswith('doi:'):
                F[k]['dois'].add(a[4:].lower())
            elif a.startswith('openalex:'):
                x = a.split(':', 1)[1].rsplit('/', 1)[-1].upper()
                F[k]['wids'].add(x)
                F[k]['wid_year'][x] = wy
    for k, inst in db.execute(f"SELECT a.key, a.inst FROM '{affils}' a JOIN k USING (key)").fetchall():
        F[k]['insts'].append(dict(label=inst, ror=None, source='probe-affils', kind=None, first=None, last=None))
    # pool the build key's and the resolved key's facts; label and ORCID anchors from the current key log
    out = {}
    for k, v in rs.items():
        f = {x: (set(y) if isinstance(y, set) else (dict(y) if isinstance(y, dict) else (list(y) if isinstance(y, list) else y)))
             for x, y in F[k].items()}
        r = v.get('key')
        if r and r != k and r in F:
            g = F[r]
            f['orcids'] |= g['orcids']
            f['insts'] += g['insts']
            f['dois'] |= g['dois']
            f['wids'] |= g['wids']
            f['wid_year'].update(g['wid_year'])
        if v.get('label'):
            f['label'] = v['label']
        f['orcids'] = sorted(f['orcids'] | set(v.get('orcids') or []))
        f['dois'], f['wids'] = sorted(f['dois']), sorted(f['wids'])
        f['resolved'] = r
        f['status'] = v['status']
        out[k] = f
    (WORK / 'facts.json').write_text(json.dumps(out, default=str))
    print(len(out), 'build keys;', sum(bool(f['orcids']) for f in out.values()), 'with ORCID;',
          sum(bool(f['dois'] or f['wids']) for f in out.values()), 'with credited works;',
          sum(bool(f['insts']) for f in out.values()), 'with institutions')


# ---------------------------------------------------------------- OpenAlex client (resumable, stops on refusal)
class Stop(Exception):
    pass


class Client:
    def __init__(self):
        self._key = (ROOT / 'openalex-api-key.txt').read_text().strip()
        self.requests = self.hits = 0
        self.cost_usd = 0.0
        self.credits_seen = None
        self.last = 0.0
        self.by_kind = Counter()

    def get(self, path, params=None, kind='singleton'):
        q = urllib.parse.urlencode(sorted((params or {}).items()))
        rel = path + ('?' + q if q else '')
        name = hashlib.sha256(rel.encode()).hexdigest() + '.json'
        for c in (CACHE / name, PILOT_CACHE / name):
            if c.exists():
                self.hits += 1
                return json.loads(c.read_text())
        # the credits header read 0 during the run, so the run's own paid-request count (from the cost header,
        # $0.0001 each) plus CREDITS_BEFORE (paid requests already made today) is the stop counter as well
        paid = round(self.cost_usd / 0.0001) + CREDITS_BEFORE
        if kind == 'key-works' and max(self.credits_seen or 0, paid) >= CREDIT_STOP:
            raise Stop(f'paid requests today ~{max(self.credits_seen or 0, paid)} >= {CREDIT_STOP}')
        url = 'https://api.openalex.org/' + rel
        hdr = {'User-Agent': P.UA, 'Authorization': 'Bearer ' + self._key}
        status = None
        for attempt in range(6):
            wait = 0.25 - (time.time() - self.last)          # <= 4 requests / second
            if wait > 0:
                time.sleep(wait)
            self.last = time.time()
            self.requests += 1
            self.by_kind[kind] += 1
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=40) as r:
                    body = json.load(r)
                    h = {a.lower(): b for a, b in r.headers.items()}
                status = 200
            except urllib.error.HTTPError as e:
                status = e.code
                h = {a.lower(): b for a, b in e.headers.items()}
                e.close()
                body = None
                if status in (429, 500, 502, 503, 504) and attempt < 5:
                    time.sleep(min(60, 2 ** (attempt + 1)))
                    continue
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == 5:
                    raise Stop(f'network failure ({kind}); URL withheld') from None
                time.sleep(2 ** attempt)
                continue
            if 'x-ratelimit-credits-used' in h:
                try:
                    self.credits_seen = int(h['x-ratelimit-credits-used'])
                except ValueError:
                    pass
            cost = float(h.get('x-ratelimit-cost-usd') or 0)
            self.cost_usd += cost
            if status not in (200, 404):
                raise Stop(f'OpenAlex refused: HTTP {status} ({kind}); URL withheld')
            rec = dict(request=rel, status=status, retrieved=datetime.now(timezone.utc).isoformat(), cost_usd=cost,
                       credits_used_header=h.get('x-ratelimit-credits-used'), body=body)
            CACHE.mkdir(parents=True, exist_ok=True)
            (CACHE / name).write_text(json.dumps(rec))
            return rec
        raise Stop(f'OpenAlex HTTP {status} after retries ({kind}); URL withheld')


def fetch_one(cl, b, f):
    """the pilot's per-book lookups (same requests, same parsing)"""
    wid, name_match = P.wid, P.name_match
    doi = b['doi'].lower()
    rec = cl.get('works/doi:' + urllib.parse.quote(doi, safe='/:'),
                 dict(select='id,doi,title,publication_year,type,authorships'), 'work-doi')
    res = dict(status=rec['status'])
    w = rec['body'] if rec['status'] == 200 else None
    if w:
        res['oa_work'] = wid(w['id'])
        auths = [a for a in w.get('authorships') or [] if name_match(a, f['label'], b['printed'])]
        res['n_authorships'] = len(w.get('authorships') or [])
        if auths:
            a = auths[0]
            aid = wid((a.get('author') or {}).get('id'))
            res.update(raw_orcid=(a.get('raw_orcid') or '').rsplit('/', 1)[-1], author=aid,
                       orcid=((a.get('author') or {}).get('orcid') or a.get('raw_orcid') or '').rsplit('/', 1)[-1],
                       insts=[dict(name=x.get('display_name'), ror=(x.get('ror') or '').rsplit('/', 1)[-1]) for x in a.get('institutions') or []],
                       raw_aff=a.get('raw_affiliation_strings') or [])
            if aid:
                prof = cl.get('authors/' + aid, dict(select='id,display_name,orcid,works_count,affiliations,last_known_institutions'), 'author')
                if prof['status'] == 200:
                    p = prof['body']
                    res['profile'] = dict(orcid=(p.get('orcid') or '').rsplit('/', 1)[-1], works_count=p.get('works_count'),
                                          affs=[dict(name=x['institution'].get('display_name'),
                                                     ror=(x['institution'].get('ror') or '').rsplit('/', 1)[-1],
                                                     years=x.get('years') or []) for x in p.get('affiliations') or []])
    ids = [x for x in f['wids'] if x != res.get('oa_work')][:100]
    kw = None
    if ids:
        kw = cl.get('works', dict(filter='openalex:' + '|'.join(ids), select='id,doi,authorships', per_page=100), 'key-works')
    else:
        dois = [x for x in f['dois'] if x != doi][:100]
        if dois:
            kw = cl.get('works', dict(filter='doi:' + '|'.join(dois), select='id,doi,authorships', per_page=100), 'key-works')
    if kw and kw['status'] == 200:
        held = []
        lab = f['label'] or ''
        for w2 in kw['body'].get('results') or []:
            for a in w2.get('authorships') or []:
                if name_match(a, lab, lab.split(',')[-1].strip() if ',' in lab else lab):
                    held.append(dict(work=wid(w2['id']), author=wid((a.get('author') or {}).get('id')),
                                     orcid=((a.get('author') or {}).get('orcid') or '').rsplit('/', 1)[-1],
                                     raw_orcid=(a.get('raw_orcid') or '').rsplit('/', 1)[-1]))
        res['key_works_found'] = len(kw['body'].get('results') or [])
        res['key_works_held'] = held
    return res


def cmd_fetch():
    books = json.loads((WORK / 'books.json').read_text())
    facts = json.loads((WORK / 'facts.json').read_text())
    done_path = WORK / 'results.jsonl'
    done = set()
    if done_path.exists():
        for line in done_path.read_text().splitlines():
            if line.strip():
                done.add(json.loads(line)['doi'])
    cl = Client()
    t0 = time.time()
    stopped = None
    n = 0
    with open(done_path, 'a') as out:
        for b in books:
            if b['doi'] in done:
                continue
            try:
                res = fetch_one(cl, b, facts[b['key']])
            except Stop as e:
                stopped = str(e)
                break
            out.write(json.dumps(dict(doi=b['doi'], res=res)) + '\n')
            out.flush()
            n += 1
            if n % 500 == 0:
                print(f'{len(done) + n} / {len(books)} books; {cl.requests} requests ({dict(cl.by_kind)}); '
                      f'{cl.hits} cache hits; credits used today {cl.credits_seen}; ${cl.cost_usd:.4f}; '
                      f'{(time.time() - t0) / 3600:.2f} h', flush=True)
    run = dict(at=datetime.now(timezone.utc).isoformat(), books_this_run=n, books_done=len(done) + n, books=len(books),
               requests=cl.requests, by_kind=dict(cl.by_kind), cache_hits=cl.hits, cost_usd_headers=round(cl.cost_usd, 4),
               credits_used_today_last_header=cl.credits_seen, hours=round((time.time() - t0) / 3600, 2), stopped=stopped)
    with open(WORK / 'runs.jsonl', 'a') as fh:
        fh.write(json.dumps(run) + '\n')
    print(json.dumps(run))


# ---------------------------------------------------------------- classify
def evidence(b, f, r):
    """the facts the rule looked at, for the table: ORCIDs, shared works with years, matching institution with years"""
    yr = int(b['year'])
    borc = sorted({x for x in (r.get('orcid'), (r.get('profile') or {}).get('orcid')) if x})
    held = r.get('key_works_held') or []
    same = [h for h in held if r.get('author') and h['author'] == r['author'] and h['work'] != r.get('oa_work')]
    shared = ';'.join(f"{h['work']}({f['wid_year'].get(h['work']) or '?'})" for h in same[:10])
    inst = ''
    oa = [dict(x, years=[yr], where='book') for x in r.get('insts') or []]
    oa += [dict(x, where='profile') for x in (r.get('profile') or {}).get('affs') or [] if any(abs(y - yr) <= 3 for y in x['years'])]
    for oi in oa:
        for gi in f['insts']:
            if P.inst_match(oi, gi):
                ys = oi['years']
                inst = (f"{oi['name']} ({oi['where']} {min(ys)}-{max(ys)}) = key {gi['label']} "
                        f"({gi['source']} {gi['first'] or '?'}-{gi['last'] or '?'})")
                break
        if inst:
            break
    return dict(oa_author=r.get('author', ''), oa_orcid=';'.join(borc), key_orcid=';'.join(f['orcids']),
                key_works_orcids=';'.join(sorted({h['orcid'] for h in held if h.get('orcid')})),
                shared_works=shared, institution_match=inst,
                oa_institutions_on_book='; '.join(x['name'] or '' for x in r.get('insts') or []))


def cmd_classify():
    books = json.loads((WORK / 'books.json').read_text())
    facts = json.loads((WORK / 'facts.json').read_text())
    results = {}
    for line in (WORK / 'results.jsonl').read_text().splitlines():
        if line.strip():
            x = json.loads(line)
            results[x['doi']] = x['res']
    roles = {}
    with gzip.open(ROOT / 'data/person-facts/person-roles.csv.gz', 'rt', encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            roles[row['key']] = row.get('role', '')
    rows, conflicts = [], {}
    for b in books:
        r = results.get(b['doi'])
        f = facts[b['key']]
        if r is None:
            cls = cls2 = 'not fetched'
            basis = basis2 = []
            ev = {}
        else:
            cls, basis, _ = P.classify(b, f, r)
            cls2, basis2, _ = P.classify(b, f, r, strict=True)
            ev = evidence(b, f, r)
            # Rembis class: the key's ORCID anchor differs from the ORCID on the OpenAlex profile(s) holding its works
            held_prof = {h['orcid'] for h in r.get('key_works_held') or [] if h.get('orcid')}
            if f['orcids'] and held_prof and not (held_prof & set(f['orcids'])):
                c = conflicts.setdefault(b['key'], dict(
                    build_key=b['key'], key=f['resolved'] or '', label=f['label'], key_orcids=';'.join(f['orcids']),
                    openalex_orcids_on_key_works=';'.join(sorted(held_prof)),
                    openalex_author_ids=';'.join(sorted({h['author'] for h in r['key_works_held'] if h.get('orcid') in held_prof})),
                    key_works_found=r.get('key_works_found', 0), books_in_pool=0))
                c['books_in_pool'] += 1
        rows.append(dict(doi=b['doi'], title=(b['title'] or '')[:200], subtitle=(b['subtitle'] or '')[:120], year=b['year'],
                         type=b['type'], publisher=b['publisher'], printed=b['printed'], printed_role=b['crole'],
                         build_key=b['key'], key=f['resolved'] or '', key_status=f['status'], key_label=f['label'],
                         key_role=roles.get(f['resolved'] or b['key'], roles.get(b['key'], '')), stratum=b['stratum'],
                         in_openalex='' if r is None else r['status'] == 200, oa_work=(r or {}).get('oa_work', ''),
                         cls=cls, cls_dated_c2=cls2, basis=' | '.join(basis), basis_dated_c2=' | '.join(basis2), **ev))
    cols = ['doi', 'title', 'subtitle', 'year', 'type', 'publisher', 'printed', 'printed_role', 'build_key', 'key',
            'key_status', 'key_label', 'key_role', 'stratum', 'in_openalex', 'oa_work', 'cls', 'cls_dated_c2', 'basis',
            'basis_dated_c2', 'oa_author', 'oa_orcid', 'key_orcid', 'key_works_orcids', 'shared_works',
            'institution_match', 'oa_institutions_on_book']
    with gzip.open(HERE / 'classified.csv.gz', 'wt', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    cc = sorted(conflicts.values(), key=lambda c: -c['books_in_pool'])
    with open(HERE / 'orcid-anchor-conflicts.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(cc[0]) if cc else ['build_key'])
        w.writeheader()
        w.writerows(cc)
    C = Counter
    rep = {'pool': len(rows), 'books fetched': sum(r['cls'] != 'not fetched' for r in rows),
           'key log seq used': json.loads((WORK / 'resolve.json').read_text())['seq'],
           'build keys -> current key status': dict(C(r['key_status'] for r in {x['build_key']: x for x in rows}.values())),
           'build keys resolved to another key': len({r['build_key'] for r in rows if r['key'] and r['key'] != r['build_key']}),
           'in OpenAlex': dict(C(str(r['in_openalex']) for r in rows))}
    for col, nm in (('cls', 'main rule'), ('cls_dated_c2', 'dated-C2 variant')):
        rep[f'class, {nm}'] = dict(C(r[col] for r in rows))
        rep[f'class x stratum, {nm}'] = {s: dict(C(r[col] for r in rows if r['stratum'] == s)) for s in STRATUM_ORDER}
        rep[f'class x stratum x year, {nm}'] = {
            s: {y: dict(C(r[col] for r in rows if r['stratum'] == s and str(r['year']) == y))
                for y in sorted({str(r['year']) for r in rows})} for s in STRATUM_ORDER}
        rep[f'confirmed by year, {nm}'] = dict(sorted(C(str(r['year']) for r in rows if r[col] == 'confirmed').items()))
        rep[f'confirmed by year without old-PhD-only keys, {nm}'] = dict(sorted(C(
            str(r['year']) for r in rows if r[col] == 'confirmed' and r['stratum'] != 'old-phd-only').items()))
    rep['main-rule basis (first fact)'] = dict(C(r['basis'].split(':')[0].split(' |')[0].split(' (')[0] for r in rows))
    rep['ORCID-anchor conflicts (Rembis class): keys / books'] = [len(cc), sum(c['books_in_pool'] for c in cc)]
    rep['runs'] = [json.loads(x) for x in (WORK / 'runs.jsonl').read_text().splitlines() if x.strip()]
    old = (HERE / 'report.json')
    if old.exists():
        prev = json.loads(old.read_text())
        for k in prev:
            if k.startswith('hand check'):
                rep[k] = prev[k]
    old.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in rep.items() if 'x year' not in k}, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- fresh hand-check draw
def cmd_draw():
    pilot = {r['doi'] for r in csv.DictReader(open(HERE.parent / 'historian-books-openalex-pilot-2026-12-02' / 'sample.csv', encoding='utf-8'))}
    rows = [r for r in csv.DictReader(gzip.open(HERE / 'classified.csv.gz', 'rt', encoding='utf-8')) if r['doi'] not in pilot]
    rnd = random.Random(2026120205)
    conf = [r for r in rows if r['cls'] == 'confirmed']
    dropped = [r for r in conf if r['cls_dated_c2'] != 'confirmed']
    kept = [r for r in conf if r['cls_dated_c2'] == 'confirmed']
    nd = min(20, len(dropped))
    draw = [dict(r, draw='confirmed, dropped by dated-C2') for r in rnd.sample(dropped, nd)]
    draw += [dict(r, draw='confirmed by both') for r in rnd.sample(kept, 40 - nd)]
    ref = [r for r in rows if r['cls'] == 'refuted']
    draw += [dict(r, draw='refuted') for r in rnd.sample(ref, min(20, len(ref)))]
    cols = ['draw', 'doi', 'year', 'title', 'subtitle', 'publisher', 'type', 'printed', 'printed_role', 'key', 'key_label',
            'key_role', 'stratum', 'cls', 'cls_dated_c2', 'basis', 'oa_orcid', 'key_orcid', 'shared_works',
            'institution_match', 'oa_institutions_on_book']
    with open(WORK / 'handcheck-draw.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(draw)
    print(len(draw), Counter(r['draw'] for r in draw), 'pools: confirmed', len(conf), 'dropped', len(dropped), 'refuted', len(ref))


# Fresh hand check (2026-12-02/03), draw from cmd_draw (seed 2026120205, no pilot DOIs). y = the key's person,
# n = someone else, u = could not tell. 'web' = an open publisher / catalogue / repository page found by web search;
# 'graph' = the key's credited works, life years and affiliations against the book's subject and author.
HAND2 = {
    '10.4324/9780203790755': ('u', 'web (bookseller listing): the book is Wilton S. Dillon\'s; whether Parsons contributed (foreword) not confirmed'),
    '10.1515/9781400880010': ('y', 'graph: reissue of Burr\'s 1961 Princeton bibliography'),
    '10.2307/j.ctvx0777z': ('y', 'graph: Merleau-Ponty course notes'),
    '10.7208/chicago/9780226623054.001.0001': ('y', 'graph: Foucault lectures'),
    '10.14375/np.9791037016669': ('y', 'graph: Bachelard reissue'),
    '10.14375/np.9782070132683': ('y', 'graph: Heidegger translation'),
    '10.1071/9781486312603': ('n', 'graph: bird book illustrated by Frank Knight; key is the economist Frank H. Knight (pooled OpenAlex id)'),
    '10.1093/med/9780190607555.003.0013': ('n', 'graph: neurology chapter; key is the colonial South Carolina historian (PhD 1954)'),
    '10.15358/9783800660841': ('n', 'graph: civil-law textbook (law professor Jens Petersen); key is the historian of Italy (b. 1934)'),
    '10.1515/9781474472760': ('y', 'web (degruyterbrill.com / catalogues): Alan Spence version with Angus Calder credited'),
    '10.1007/978-981-19-6573-9': ('y', 'graph: historian of economic thought, same subject as the key\'s credited work'),
    '10.1093/oso/9780190601294.003.0010': ('y', 'graph: Leopoldo Zea translation'),
    '10.1108/9781803823638': ('y', 'graph: Helen Jefferson Lenskyj, sport and gender'),
    '10.1515/9781474497008': ('y', 'graph: W. Montgomery Watt reissue'),
    '10.2307/j.ctvk8w1rz': ('n', 'graph: trade-law scholar Chantal Thomas; key is the French writer-historian (b. 1945)'),
    '10.1007/978-981-16-5598-2': ('y', 'graph: Paula Banerjee, migration and gender, Calcutta'),
    '10.14375/np.9782073046871': ('y', 'graph: Ran Halevi, Gallimard'),
    '10.33675/978-3-8253-7938-4': ('n', 'graph: Germanist (Moerike); key is the Latin Americanist historian Barbara Potthast'),
    '10.4324/9781315524337': ('n', 'graph: welfare-law scholar; key is the medieval Scotland historian Kenneth Veitch'),
    '10.5771/9789564072692': ('y', 'graph: Belloc translation'),
    '10.1093/actrade/9780190454791.001.0001': ('y', 'graph: Guelzo, Gettysburg'),
    '10.7722/dusm3625': ('y', 'graph: Tyler Fleming, Louisville, South African history'),
    '10.3726/b12082': ('y', 'graph: K. David Jackson, Yale, Portuguese literature'),
    '10.5406/illinois/9780252037559.003.0002': ('y', 'graph: James J. Lorence, labor history'),
    '10.35468/6157': ('y', 'graph: Ingrid Lohmann, history of education'),
    '10.1093/oso/9780198789468.003.0005': ('y', 'graph: Andrew Hadfield, Sussex'),
    '10.30965/9783846758830': ('y', 'graph: Christian Wiese, Frankfurt, Jewish history'),
    '10.1007/978-3-031-01991-3': ('y', 'graph: ORCID match, Toyin Falola'),
    '10.2307/j.ctv31vqp9q': ('y', 'graph: Dora Barrancos, CONICET'),
    '10.14375/np.9782841626397': ('y', 'graph: Elliot R. Wolfson, UCSB'),
    '10.30965/9783770563906': ('y', 'graph: Katharina Gerstenberger, Utah, German studies'),
    '10.1163/9789004537996': ('y', 'graph: Lorenzo DiTommaso, Concordia, apocalypticism'),
    '10.1007/978-3-319-64888-0': ('y', 'graph: Norman Pollack, Michigan State'),
    '10.1525/california/9780520294134.003.0006': ('y', 'graph: Waleed Ziad, Yale thesis'),
    '10.1093/oso/9780198738619.003.0007': ('y', 'graph: Breandan Mac Suibhne, Irish history'),
    '10.5040/9781474239714': ('y', 'graph: Paul Greenhalgh, decorative arts'),
    '10.1017/9781108626224': ('y', 'graph: Jason Taliadoros, legal historian / law (Deakin)'),
    '10.4324/9781003550938': ('y', 'graph: the key\'s credited works include Unknown London (same set)'),
    '10.1093/acrefore/9780190846626.013.268': ('y', 'graph: Cathie Carmichael, East Anglia'),
    '10.4324/9780203705643': ('y', 'graph: Gregory D. Smithers, VCU'),
    '10.4324/9781003037743': ('n', 'graph: housing textbook; key is the Melbourne musicologist Sarah Kirby'),
    '10.1071/9781486307197': ('n', 'graph: Tasmanian devil biologist; key is the historian Samantha Fox'),
    '10.1007/978-981-19-9553-8': ('n', 'graph: higher-education book; key is Jonathan Green (North Dakota, printing history)'),
    '10.53288/0506.1.00': ('n', 'graph: performance-writing collective book; key is the cultural historian Peter Burke'),
    '10.1007/978-3-319-77054-3': ('n', 'graph: topology monograph; key is the historian Robert McCoy'),
    '10.31012/978-65-5016-267-2': ('n', 'graph: social-policy volume by another Ana Soares'),
    '10.15332/dt.inv.2020.02803': ('n', 'graph: ecology thesis; key is the historian Carlos Perez'),
    '10.15641/1-7758-2048-2': ('n', 'graph: GM-crop scientist memoir; key is the environmental historian Jennifer Thomson'),
    '10.31560/pimentacultural/978-65-5939-953-6': ('n', 'graph: science-communication volume; different Pedro Oliveira'),
    '10.31046/atlaopenpress.39': ('n', 'graph: theological librarianship; key is the Reformation historian James M. Estes (b. 1934)'),
    '10.4324/9781315538174': ('n', 'graph: technical communication (Purdue); key is the civil-rights historian Patricia Sullivan'),
    '10.7764/cedeus.si.28': ('n', 'graph: urban-planning report; different Sebastian Rodriguez'),
    '10.1142/14576': ('n', 'graph: combat-simulation engineering; key is the historian Tao Wang'),
    '10.22533/at.ed.502242905': ('n', 'graph: engineering volume; different Leonardo da Silva'),
    '10.21832/9781783097272': ('n', 'graph: bilingual-assessment book; key is a Warwick/Essex researcher (b. 1989)'),
    '10.29327/5340773': ('n', 'graph: Paulo Freire forum proceedings; different Ana Rodrigues'),
    '10.1007/978-3-476-04472-3': ('y', 'web (boris-portal.unibe.ch + review): Matthias N. Lorenz of Bern wrote it; the OpenAlex ORCID differs from the key\'s, refute is wrong'),
    '10.1007/978-94-024-0832-4': ('n', 'graph: biologist-philosopher Andreas Weber; key is the Leiden historian of science'),
    '10.14315/9783641219901': ('n', 'graph: ancient Near Eastern texts volume; key is the Giessen historian (SPD)'),
    '10.1007/978-3-319-27511-6': ('n', 'graph: muscle biology; key is the early modern British historian Jason White'),
}


def cmd_handcheck():
    """handcheck.csv (tracked) + precision in report.json, weighting the two confirmed strata by their pool sizes"""
    rows = list(csv.DictReader(open(WORK / 'handcheck-draw.csv', encoding='utf-8')))
    for r in rows:
        r['check_person'], r['check_note'] = HAND2[r['doi']]
    cols = list(rows[0])
    with open(HERE / 'handcheck.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    pilot = {r['doi'] for r in csv.DictReader(open(HERE.parent / 'historian-books-openalex-pilot-2026-12-02' / 'sample.csv', encoding='utf-8'))}
    allr = [r for r in csv.DictReader(gzip.open(HERE / 'classified.csv.gz', 'rt', encoding='utf-8')) if r['doi'] not in pilot]
    n_kept = sum(r['cls'] == 'confirmed' and r['cls_dated_c2'] == 'confirmed' for r in allr)
    n_drop = sum(r['cls'] == 'confirmed' and r['cls_dated_c2'] != 'confirmed' for r in allr)
    C = Counter
    tab = {d: dict(C(r['check_person'] for r in rows if r['draw'] == d)) for d in sorted({r['draw'] for r in rows})}

    def prec(d):
        t = tab[d]
        return t.get('y', 0) / max(1, t.get('y', 0) + t.get('n', 0))
    pk, pd = prec('confirmed by both'), prec('confirmed, dropped by dated-C2')
    rep = json.loads((HERE / 'report.json').read_text())
    rep['hand check (fresh, seed 2026120205): verdicts by draw'] = tab
    rep['hand check: confirmed pool outside the pilot (kept by both / dropped by dated-C2)'] = [n_kept, n_drop]
    rep['hand check: precision, main rule (strata weighted by pool)'] = round((n_kept * pk + n_drop * pd) / (n_kept + n_drop), 3)
    rep['hand check: precision, dated-C2 variant'] = round(pk, 3)
    rep['hand check: precision of the books the dated variant drops'] = round(pd, 3)
    rep['hand check: refuted right (n / n+y)'] = round(tab['refuted'].get('n', 0) / max(1, tab['refuted'].get('n', 0) + tab['refuted'].get('y', 0)), 3)
    rep['hand check: sources'] = dict(C(r['check_note'].split(' (')[0].split(':')[0] for r in rows))
    (HERE / 'report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in rep.items() if k.startswith('hand check')}, indent=1))


if __name__ == '__main__':
    {'books': lambda: cmd_books(sys.argv[2]), 'resolve': cmd_resolve, 'facts': lambda: cmd_facts(sys.argv[2]),
     'fetch': cmd_fetch, 'classify': cmd_classify, 'draw': cmd_draw, 'handcheck': cmd_handcheck}[sys.argv[1]]()
