"""OpenAlex pilot for the historian-books probe's labelling queue Q1 (2026-12-02). Measuring only: nothing is written to
the key log, data/graph or the build graph.

Q1 = full-name class-(a) books (printed name matches exactly one person key with historian evidence, no namesake of any
role) with no strong fact, minus the L2 rare-name rule; 31,960 books, from the probe's books-by-class.csv.gz.

    python3 pilot.py sample BOOKS_BY_CLASS.csv.gz      # seeded stratified draw -> build/<cache>/sample-base.json
    python3 pilot.py facts PROBE_AFFILS.parquet        # graph facts for the sampled keys (read-only Parquet)
    python3 pilot.py fetch                             # OpenAlex lookups, cached raw under build/ (git-ignored)
    python3 pilot.py classify                          # sample.csv (hand-check verdicts from HAND)
    python3 pilot.py handdraw                          # the 40-book hand-check draw (seed 2026120204)
    python3 pilot.py report BOOKS_BY_CLASS.csv.gz      # report.json

The API key is read from the git-ignored openalex-api-key.txt and sent only as an Authorization header. It is never
printed, logged, cached or written; error messages carry the HTTP status only.
"""
import csv
import gzip
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GRAPH = ROOT / 'build' / 'graph'
WORK = ROOT / 'build' / 'openalex-books-pilot-2026-12-02'
CACHE = WORK / 'cache'
SEED = 2026120203
STRATA = {  # stratum -> (n, filter over a Q1 book)
    'unique-no-fact': (120, lambda b: not b['phd_only'] and not b['any_support']),
    'career-publisher-only': (50, lambda b: not b['phd_only'] and b['any_support']),
    'old-phd-only': (30, lambda b: b['phd_only']),
}
UA = 'HistoriographyTeachingGraph/0.1'   # generic client name, no contact details


def truthy(x):
    return str(x).strip().lower() == 'true'


def fold(x):
    x = unicodedata.normalize('NFKD', x or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r"[^a-z ]+", ' ', x.replace('.', ' ').replace("'", '').replace('-', ' ')).split()


def inst_norm(x):
    t = [w for w in fold(x) if w not in {'the', 'of', 'at', 'and', 'de', 'la', 'di', 'der', 'des', 'du'}]
    return ' '.join(t)


# ---------------------------------------------------------------- sample
def cmd_sample(path):
    rows = list(csv.DictReader(gzip.open(path, 'rt', encoding='utf-8')))
    for b in rows:
        for k in ('lastweek', 'strong_support', 'rare_name', 'phd_only', 'any_support', 'orcid_other',
                  'ev_orcid', 'ev_aff', 'ev_career', 'ev_pub', 'ev_rare'):
            b[k] = truthy(b[k])
    q1 = [b for b in rows if b['nclass'] == 'full' and b['cls'] == 'a' and not b['lastweek'] and not b['strong_support']
          and not (b['rare_name'] and not b['phd_only'] and b['career'] != 'out')]
    q1.sort(key=lambda b: b['doi'].lower())
    rnd = random.Random(SEED)
    out, sizes = [], {}
    for name, (n, f) in STRATA.items():
        pool = [b for b in q1 if f(b)]
        sizes[name] = len(pool)
        for b in rnd.sample(pool, n):
            out.append(dict(b, stratum=name))
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'sample-base.json').write_text(json.dumps(dict(q1=len(q1), strata=sizes, books=out), indent=1))
    print(len(q1), sizes, len(out))


# ---------------------------------------------------------------- graph facts (read-only)
def cmd_facts():
    import duckdb
    base = json.loads((WORK / 'sample-base.json').read_text())
    keys = sorted({b['key'] for b in base['books']})
    db = duckdb.connect()
    db.execute("SET memory_limit='1500MB'; SET threads=2")
    db.execute("CREATE TEMP TABLE k AS SELECT unnest(?::VARCHAR[]) AS key", [keys])
    facts = {k: dict(orcids=set(), insts=[], dois=set(), wids=set(), wid_year={}, label=None, birth=None, death=None, phd=None)
             for k in keys}
    for k, lab, anchors, orc in db.execute(f"""SELECT p.key, p.label, p.anchors, p.orcid FROM '{GRAPH}/person.parquet' p
                                               JOIN k USING (key)""").fetchall():
        facts[k]['label'] = lab
        for a in anchors or []:
            if a.startswith('orcid:'):
                facts[k]['orcids'].add(a[6:])
        if orc:
            facts[k]['orcids'].add(orc)
    for k, b, d in db.execute(f"""SELECT key, birth, death FROM read_csv('{ROOT}/data/person-facts/life-years.csv.gz')
                                  JOIN k USING (key)""").fetchall():
        facts[k]['birth'], facts[k]['death'] = b, d
    # institutions: dated affiliation edges, plus the thesis institution (AUTHORED thesis -> awarded_by)
    for k, lab, ror, src, kind, fy, ly in db.execute(f"""
            SELECT a."from", i.label, i.ror, a.source, a.kind, a.first_year, a.last_year
            FROM '{GRAPH}/affiliated_with.parquet' a JOIN k ON k.key = a."from" JOIN '{GRAPH}/institution.parquet' i ON i.key = a."to"
            """).fetchall():
        facts[k]['insts'].append(dict(label=lab, ror=ror, source=src, kind=kind, first=fy, last=ly))
    for k, lab, ror, yr in db.execute(f"""
            SELECT au."from", i.label, i.ror, w.year
            FROM '{GRAPH}/authored.parquet' au JOIN k ON k.key = au."from"
            JOIN '{GRAPH}/awarded_by.parquet' ab ON ab."from" = au."to"
            JOIN '{GRAPH}/institution.parquet' i ON i.key = ab."to"
            JOIN '{GRAPH}/work.parquet' w ON w.key = au."to" """).fetchall():
        facts[k]['insts'].append(dict(label=lab, ror=ror, source='thesis', kind='education', first=yr, last=yr))
        facts[k]['phd'] = min(facts[k]['phd'] or 9999, yr or 9999)
    # works already credited to the key (AUTHORED / EDITED, any state): DOI and OpenAlex work anchors
    for k, anchors, wy in db.execute(f"""
            SELECT e."from", w.anchors, w.year FROM (SELECT "from", "to" FROM '{GRAPH}/authored.parquet'
                                              UNION ALL SELECT "from", "to" FROM '{GRAPH}/edited.parquet') e
            JOIN k ON k.key = e."from" JOIN '{GRAPH}/work.parquet' w ON w.key = e."to" """).fetchall():
        for a in anchors or []:
            if a.startswith('doi:'):
                facts[k]['dois'].add(a[4:].lower())
            elif a.startswith('openalex:'):
                facts[k]['wids'].add(a.split(':', 1)[1].rsplit('/', 1)[-1].upper())
                facts[k]['wid_year'][a.split(':', 1)[1].rsplit('/', 1)[-1].upper()] = wy
    # probe's affiliation labels (person-facts export) as a further undated institution list
    for k, inst in db.execute(f"""SELECT a.key, a.inst FROM '{sys.argv[2]}' a JOIN k USING (key)""").fetchall() \
            if len(sys.argv) > 2 else []:
        facts[k]['insts'].append(dict(label=inst, ror=None, source='probe-affils', kind=None, first=None, last=None))
    for f in facts.values():
        f['orcids'], f['dois'], f['wids'] = sorted(f['orcids']), sorted(f['dois']), sorted(f['wids'])
    (WORK / 'facts.json').write_text(json.dumps(facts, indent=1, default=str))
    print(len(facts), 'keys;', sum(bool(f['orcids']) for f in facts.values()), 'with ORCID;',
          sum(bool(f['dois'] or f['wids']) for f in facts.values()), 'with credited DOI/OpenAlex works;',
          sum(bool(f['insts']) for f in facts.values()), 'with institutions')


# ---------------------------------------------------------------- OpenAlex client
class Client:
    def __init__(self):
        kf = ROOT / 'openalex-api-key.txt'
        self._key = kf.read_text().strip()
        self.requests = self.hits = 0
        self.cost_usd = 0.0
        self.credits = 0
        self.last = 0.0
        self.by_kind = Counter()

    def get(self, path, params=None, kind='singleton'):
        q = urllib.parse.urlencode(sorted((params or {}).items()))
        rel = path + ('?' + q if q else '')
        cp = CACHE / (hashlib.sha256(rel.encode()).hexdigest() + '.json')
        if cp.exists():
            self.hits += 1
            return json.loads(cp.read_text())
        url = 'https://api.openalex.org/' + rel
        hdr = {'User-Agent': UA, 'Authorization': 'Bearer ' + self._key}
        for attempt in range(5):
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
                if status in (429, 500, 502, 503, 504) and attempt < 4:
                    time.sleep(min(30, 2 ** attempt))
                    continue
            except (urllib.error.URLError, TimeoutError):
                if attempt == 4:
                    raise RuntimeError(f'OpenAlex request failed ({kind}); URL withheld') from None
                time.sleep(2 ** attempt)
                continue
            cost = float(h.get('x-ratelimit-cost-usd') or 0)
            self.cost_usd += cost
            rec = dict(request=rel, status=status, retrieved=datetime.now(timezone.utc).isoformat(),
                       cost_usd=cost, credits_used_header=h.get('x-ratelimit-credits-used'), body=body)
            CACHE.mkdir(parents=True, exist_ok=True)
            cp.write_text(json.dumps(rec))
            return rec
        raise RuntimeError(f'OpenAlex returned HTTP {status} ({kind}); URL withheld')

    def budget(self):
        """Rate-limit status without the (masked) key echo."""
        r = urllib.request.urlopen(urllib.request.Request('https://api.openalex.org/rate-limit',
                                   headers={'User-Agent': UA, 'Authorization': 'Bearer ' + self._key}), timeout=30)
        rl = json.load(r).get('rate_limit', {})
        r.close()
        return {k: rl.get(k) for k in ('daily_budget_usd', 'daily_used_usd', 'daily_remaining_usd', 'prepaid_remaining_usd',
                                       'credits_used', 'credits_remaining', 'endpoint_costs_usd')}


def wid(x):
    return (x or '').rsplit('/', 1)[-1].upper()


def name_match(auth, label, printed):
    """the authorship whose printed name has the key's family name and the printed first initial"""
    pt = fold(printed)
    lab = label or ''
    fam = fold(lab.split(',')[0]) if ',' in lab else fold(re.sub(r'\(.*?\)', '', lab))[-1:]
    fam = [t for t in fam if t not in {'jr', 'sr', 'ii', 'iii'}]
    if not fam or not pt:
        return False
    for nm in (auth.get('raw_author_name'), (auth.get('author') or {}).get('display_name')):
        if nm and ',' in nm:                       # 'Family, Given' order
            nm = nm.split(',', 1)[1] + ' ' + nm.split(',', 1)[0]
        t = fold(nm)
        if t and fam[-1] in t and t[0][0] == pt[0][0]:
            return True
    return False


def cmd_fetch():
    base = json.loads((WORK / 'sample-base.json').read_text())
    facts = json.loads((WORK / 'facts.json').read_text())
    cl = Client()
    before = cl.budget()
    out = {}
    for i, b in enumerate(base['books'], 1):
        f = facts[b['key']]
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
                res.update(raw_orcid=(a.get('raw_orcid') or '').rsplit('/', 1)[-1], author=aid, orcid=((a.get('author') or {}).get('orcid') or a.get('raw_orcid') or '').rsplit('/', 1)[-1],
                           insts=[dict(name=x.get('display_name'), ror=(x.get('ror') or '').rsplit('/', 1)[-1])
                                  for x in a.get('institutions') or []],
                           raw_aff=a.get('raw_affiliation_strings') or [])
                if aid:
                    prof = cl.get('authors/' + aid, dict(select='id,display_name,orcid,works_count,affiliations,last_known_institutions'),
                                  'author')
                    if prof['status'] == 200:
                        p = prof['body']
                        res['profile'] = dict(orcid=(p.get('orcid') or '').rsplit('/', 1)[-1], works_count=p.get('works_count'),
                                              affs=[dict(name=x['institution'].get('display_name'),
                                                         ror=(x['institution'].get('ror') or '').rsplit('/', 1)[-1],
                                                         years=x.get('years') or []) for x in p.get('affiliations') or []])
        # the key's credited works in OpenAlex (one list request): which OpenAlex author holds them
        ids = [x for x in f['wids'] if x != res.get('oa_work')][:100]
        if ids:
            kw = cl.get('works', dict(filter='openalex:' + '|'.join(ids), select='id,doi,authorships', per_page=100), 'key-works')
        else:
            dois = [x for x in f['dois'] if x != doi][:100]
            kw = cl.get('works', dict(filter='doi:' + '|'.join(dois), select='id,doi,authorships', per_page=100),
                        'key-works') if dois else None
        if kw and kw['status'] == 200:
            held = []
            for w2 in kw['body'].get('results') or []:
                for a in w2.get('authorships') or []:
                    if name_match(a, f['label'], f['label'].split(',')[-1].strip() if ',' in (f['label'] or '') else f['label']):
                        held.append(dict(work=wid(w2['id']), author=wid((a.get('author') or {}).get('id')),
                                         orcid=((a.get('author') or {}).get('orcid') or '').rsplit('/', 1)[-1],
                                         raw_orcid=(a.get('raw_orcid') or '').rsplit('/', 1)[-1]))
            res['key_works_found'] = len(kw['body'].get('results') or [])
            res['key_works_held'] = held
        out[b['doi']] = res
        if i % 20 == 0:
            print(i, 'books;', cl.requests, 'requests;', cl.hits, 'cache hits', flush=True)
    after = cl.budget()
    (WORK / 'fetched.json').write_text(json.dumps(dict(results=out, requests=cl.requests, cache_hits=cl.hits,
                                                       by_kind=cl.by_kind, cost_usd_headers=cl.cost_usd,
                                                       budget_before=before, budget_after=after), indent=1))
    print('requests', cl.requests, dict(cl.by_kind), 'cache hits', cl.hits, 'cost (headers) $%.4f' % cl.cost_usd)


# ---------------------------------------------------------------- classify
def inst_match(oa, gi):
    if oa.get('ror') and gi.get('ror') and oa['ror'] == gi['ror']:
        return True
    a, b = inst_norm(oa.get('name')), inst_norm(gi.get('label'))
    return bool(a) and a == b


def classify(b, f, r, strict=False):
    """returns (class, basis list, evidence dict). Rule (in order):
    not in OpenAlex -> no record; no authorship under the name -> no usable evidence.
    confirmed  C1: book-author ORCID (authorship or profile) = a key ORCID.
               C1b: the ORCID deposited on the book (raw_orcid) = an ORCID deposited on one of the key's own credited
                    works in OpenAlex (added after the hand
                    check: Rembis's key carries an ORCID that OpenAlex does not use for any of his works).
    refuted    R1: book-author ORCID present, key has ORCID(s), none equal.
                   Not counted when the key's own works sit under the book author's ORCID'd OpenAlex profile (then the
                   key's ORCID anchor is what disagrees: Rembis).
               R2: the key has no ORCID; the OpenAlex profiles holding the key's own credited works carry ORCID(s), the
                   book author's profile carries another.
    confirmed  C2: one of the key's credited works (not the book) sits under the same OpenAlex author id (shared works).
               C3: an institution on the book's authorship, or a profile affiliation whose years reach within 3 years
                   of the book year, matches a key institution (ROR or normalised name) whose dated span (if dated)
                   reaches within 5 years of the book year. Undated key institutions count, flagged 'undated'.
    refuted    R3: the key has a dated employment covering the book year (+-1), the book authorship names an
                   institution, and neither the authorship nor any profile affiliation matches any key institution.
    else no usable evidence."""
    if r['status'] == 404:
        return 'not in OpenAlex', [], {}
    if r['status'] != 200:
        return 'no usable evidence', ['http-%s' % r['status']], {}
    if 'author' not in r:
        return 'no usable evidence', ['no-authorship-under-name'], {}
    yr = int(b['year'])
    korc = set(f['orcids'])
    borc = {x for x in (r.get('orcid'), (r.get('profile') or {}).get('orcid')) if x}
    braw = {r['raw_orcid']} if r.get('raw_orcid') else set()      # ORCID deposited on the book itself
    held = r.get('key_works_held') or []
    # ORCIDs deposited on the key's own works (raw_orcid, per authorship) confirm; the OpenAlex profile ORCID of the
    # author ids holding the key's works (held_prof) can be spread over a namesake's works by a pooled id, so it is
    # used only to refute (two different ORCID'd profiles) and to stop R1 when OpenAlex is consistent with itself
    held_orc = {h.get('raw_orcid') for h in held if h.get('raw_orcid')}
    held_prof = {h['orcid'] for h in held if h.get('orcid')}
    same_author = [h for h in held if r['author'] and h['author'] == r['author'] and h['work'] != r.get('oa_work')]
    basis = []
    old_shared = ''
    if borc & korc:
        return 'confirmed', ['C1-orcid'], {}
    if braw & held_orc:
        # C1b: the ORCID deposited on the book is an ORCID deposited on the key's own credited works
        return 'confirmed', ['C1b-orcid-on-key-works' + (' (key ORCID anchor differs: check it)' if korc else '')], {}
    if borc and korc:
        if borc <= held_prof:
            # the key's own works sit under the book author's ORCID'd profile: the key's ORCID anchor, not the
            # name match, is in question (Rembis) -> not a refutation
            return 'no usable evidence', ['R1-suppressed:key-ORCID-anchor-disagrees-with-OpenAlex (check the anchor)'], {}
        basis.append('R1-orcid-conflict')
    elif borc and held_prof and not (borc & held_prof):
        basis.append('R2-orcid-on-key-works-differs')
    if basis:
        if same_author:
            basis.append('(shared-works author id overruled by ORCID)')
        return 'refuted', basis, {}
    if same_author:
        # strict variant (dated shared works): OpenAlex pools namesakes, so a shared work only counts when it was
        # published within 15 years before the book (undated shared works count); main rule: any shared work counts
        recent = [h for h in same_author if not strict or (f['wid_year'].get(h['work']) or 9999) >= yr - 15]
        if recent:
            basis.append('C2-shared-works:%d' % len(recent))
        else:
            old_shared = 'C2-old-shared-works-only:%d (not counted)' % len(same_author)
    oa_insts = [dict(x, years=[yr]) for x in r.get('insts') or []]
    oa_insts += [x for x in (r.get('profile') or {}).get('affs') or [] if any(abs(y - yr) <= 3 for y in x['years'])]
    hit = None
    for oi in oa_insts:
        for gi in f['insts']:
            if not inst_match(oi, gi):
                continue
            if gi['first'] or gi['last']:
                lo, hi = int(gi['first'] or gi['last']), int(gi['last'] or 2026)
                if lo - 5 <= yr <= hi + 5:
                    hit = 'C3-institution-dated:' + (gi['label'] or '')
                    break
            elif not hit:
                hit = 'C3-institution-undated:' + (gi['label'] or '')
        if hit and 'dated:' in hit and 'undated' not in hit:
            break
    if hit:
        basis.append(hit)
    if basis:
        return 'confirmed', basis + ([old_shared] if old_shared else []), {}
    covering = [gi for gi in f['insts'] if gi['kind'] == 'employment' and gi['first']
                and int(gi['first']) - 1 <= yr <= int(gi['last'] or 2026) + 1]
    if covering and r.get('insts'):
        allp = (r.get('insts') or []) + ((r.get('profile') or {}).get('affs') or [])
        if not any(inst_match(oi, gi) for oi in allp for gi in f['insts']):
            return 'refuted', ['R3-dated-employment-elsewhere:%s vs %s' % (
                covering[0]['label'], '; '.join(x['name'] or '' for x in r['insts']))], {}
    return 'no usable evidence', [old_shared or ('author-id-only' if r.get('author') else 'authorship-without-author-id')], {}


# Hand check (2026-12-02): 40 books drawn by cmd_handdraw (seed 2026120204) from the main-rule classes: 20 confirmed,
# all 8 refuted (fewer than the 20 asked for), 12 'no usable evidence'. check_person: y = the key's person, n = someone
# else, u = could not tell. 'web' = checked on a publisher / catalogue / institutional page found by web search;
# 'graph' = judged from the key's credited works and affiliations in the graph plus the book's subject.
HAND = {
    '10.1628/978-3-16-168781-5': ('y', 'graph: Hayek collected works reissue (Mohr Siebeck); key = F. A. Hayek'),
    '10.5040/9781350162587': ('n', 'graph: Otto von Busch (b. 1975, design, The New School), not Otto Buesch (1928-1994); OpenAlex author id pools the Buesch works the graph credits correctly'),
    '10.4324/9781003549963': ('y', 'web (routledge.com): Charlotte J. Macdonald edits the New Zealand volume of the series'),
    '10.18778/8142-286-4': ('y', 'graph: ORCID match; University of Cyprus'),
    '10.1628/978-3-16-159270-6': ('y', 'graph: Max Weber Gesamtausgabe letters volume'),
    '10.4324/9781351107877': ('y', 'graph: same literary-historical oeuvre as the key (Imagining culture, Breath & dust)'),
    '10.1163/9789004316539': ('y', 'graph: key = reviewer credited at University of Richmond; book editor at Richmond law'),
    '10.1628/978-3-16-166844-9': ('y', 'graph: Boudon translation / reissue (Mohr Siebeck)'),
    '10.1163/9789004413412': ('y', 'graph: key = Ovamir Anjum (Taymiyyan moment); Islamic thought text'),
    '10.1007/978-981-96-2556-7': ('y', 'web (link.springer.com): author at Manipal, postdoc at Ghent; key reviewed Buddhism book credited at Ghent'),
    '10.3139/9783446457386': ('n', 'web (econbiz.de): TU Graz business-organisation professor, not the Swiss social historian; OpenAlex pools both'),
    '10.1093/med/9780190881191.003.0011': ('y', 'graph: ORCID match; history of psychiatry'),
    '10.12907/978-3-593-44400-0': ('y', 'graph: key wrote on theory/method and conceptual history in political-science venues; same political scientist'),
    '10.1093/actrade/9780197760154.001.0001': ('y', 'graph: key = Antulio Echevarria, military strategy (US Army War College)'),
    '10.36019/9780813584256': ('y', 'graph: key reviewed performance/solidarity book credited at McGill; same performance scholar'),
    '10.1515/9783110676631': ('y', 'graph: ORCID match'),
    '10.1007/978-3-031-41904-1': ('y', 'graph: key = Claudia Baldoli, Italian fascism / bombing'),
    '10.5040/9780755639458': ('y', 'graph: key = Fatma Muege Goecek, Ottoman/Turkish sociology'),
    '10.7591/9781501748776': ('y', 'graph: key reviewed US foreign-policy books (Register of the Kentucky Historical Society); Evansville'),
    '10.1017/9781009636186': ('y', 'web (cambridge.org): Thomas Nygren, Uppsala, professor of history and civics education'),
    '10.1575/1912/25606': ('n', 'graph: whale-video dataset by Maria Clara Iruzun Martins; key is the Brazilian historian Maria Cristina Bohn Martins'),
    '10.1007/978-981-10-6635-1': ('n', 'graph: database-query book (Zhejiang); key is a 2023 Wisconsin history PhD'),
    '10.1201/9781003531951': ('n', 'graph: vegetable-grafting book; key is the Delhi Sultanate historian Sunil Kumar (d. 2021)'),
    '10.1007/978-3-319-53616-3': ('n', 'graph: casting-powders metallurgist (Imperial College); key is the Andean colonial historian'),
    '10.3139/9783446465398': ('n', 'graph: AI business book (Hanser); key is the Holocaust historian Tim Cole (Bristol)'),
    '10.11606/9788588848221': ('n', 'graph: USP extension-project history; key is the US historian Jessica Ann Levy (Selling Atlanta)'),
    '10.1093/he/9780191842832.003.0028': ('n', 'graph: law-casebook chapter (Lancaster law); key is the animal-history Thomas Webb (Liverpool, Coventry)'),
    '10.5040/9798400640971': ('y', 'web (researchconnect.buffalo.edu): Rembis, UB historian, wrote it; the ORCID conflict is an error on one side, refute is wrong'),
    '10.1515/9783839476352': ('y', 'graph: the key\'s own credited thesis has this title (published dissertation)'),
    '10.14325/mississippi/9781496824721.001.0001': ('n', 'graph: YA-literature scholar; key is the mythologist Joseph Campbell (d. 1987)'),
    '10.5749/j.ctv1rnpjtw': ('y', 'graph: key wrote The Unreal Estate guide to Detroit; same architecture historian'),
    '10.52517/9781789183412': ('n', 'graph: equine psychology; key is a BYU history PhD on Elbert D. Thomas and the Holocaust'),
    '10.1007/978-981-99-3181-1': ('y', 'graph: key reviewed a courts-and-federalism book; Alan Fenna, Australian federalism'),
    '10.5040/9781350160323': ('n', 'graph: Belgian film scholar Steven Jacobs; key is Steven L. Jacobs (Alabama, Holocaust studies)'),
    '10.1007/978-1-4939-7190-9': ('n', 'graph: statistician; key is Sir James H. Ramsay (1832-1925)'),
    '10.1007/978-3-319-47229-4': ('u', 'web (uvu.edu): Eric J. Russell, UVU emergency services; no record links him to the 2006 Saint Louis history PhD'),
    '10.5771/9783828867994': ('u', 'web: no record found for the Simenon book; key reviewed a book on deportations to the Baltic'),
    '10.1515/9783839474785': ('y', 'graph: key reviewed an intersectionality book; diversity / cultural policy, Vienna'),
    '10.5151/9788521227830': ('y', 'graph: Freud translation'),
    '10.1093/oso/9780197587355.001.0001': ('y', 'graph: key reviewed a Zen koan book; Dale S. Wright, Buddhist philosophy'),
}
HAND = {k: dict(check_person=v[0], check_note=v[1]) for k, v in HAND.items()}


def cmd_handdraw():
    rows = list(csv.DictReader(open(HERE / 'sample.csv', encoding='utf-8')))
    rnd = random.Random(2026120204)
    conf = [r for r in rows if r['cls'] == 'confirmed']
    ref = [r for r in rows if r['cls'] == 'refuted']
    nu = [r for r in rows if r['cls'] == 'no usable evidence']
    draw = rnd.sample(conf, 20) + ref + rnd.sample(nu, 40 - 20 - len(ref))
    for r in draw:
        print(r['cls'], r['doi'], r['printed'], '|', r['key_label'], '|', r['title'][:60])


def cmd_classify():
    base = json.loads((WORK / 'sample-base.json').read_text())
    facts = json.loads((WORK / 'facts.json').read_text())
    fx = json.loads((WORK / 'fetched.json').read_text())
    rows = []
    for b in base['books']:
        f, r = facts[b['key']], fx['results'][b['doi']]
        cls, basis, _ = classify(b, f, r)
        cls_strict, basis_strict, _ = classify(b, f, r, strict=True)
        prof = r.get('profile') or {}
        rows.append(dict(
            doi=b['doi'], title=(b['title'] or '')[:200], subtitle=(b['subtitle'] or '')[:120], year=b['year'],
            publisher=b['publisher'], printed=b['printed'], crole=b['crole'], key=b['key'], key_label=f['label'],
            stratum=b['stratum'], key_has_orcid=bool(f['orcids']), key_credited_works=len(set(f['dois']) | set(f['wids'])),
            key_institutions=len(f['insts']), in_openalex=r['status'] == 200, oa_work=r.get('oa_work', ''),
            oa_author=r.get('author', ''), oa_author_works=prof.get('works_count', ''),
            oa_orcid=r.get('orcid') or prof.get('orcid') or '',
            oa_institutions='; '.join(x['name'] or '' for x in r.get('insts') or []),
            oa_profile_affiliations='; '.join(f"{x['name']} ({min(x['years'])}-{max(x['years'])})" if x['years'] else x['name']
                                              for x in prof.get('affs') or [])[:400],
            key_works_in_openalex=r.get('key_works_found', ''),
            key_works_same_author=sum(bool(r.get('author')) and h['author'] == r.get('author') for h in r.get('key_works_held') or []),
            cls=cls, basis=' | '.join(basis), cls_dated_c2=cls_strict,
            basis_dated_c2=' | '.join(basis_strict) if basis_strict != basis else '',
            **HAND.get(b['doi'], dict(check_person='', check_note=''))))
    cols = list(rows[0])
    with open(HERE / 'sample.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print(Counter(r['cls'] for r in rows), Counter(r['cls_dated_c2'] for r in rows))
    print(Counter((r['stratum'], r['cls']) for r in rows))
    return rows


# ---------------------------------------------------------------- report
def cmd_report(src):
    """report.json from sample.csv, fetched.json, runs.jsonl and the Q1 year table (books-by-class.csv.gz)."""
    import duckdb
    rows = list(csv.DictReader(open(HERE / 'sample.csv', encoding='utf-8')))
    base = json.loads((WORK / 'sample-base.json').read_text())
    res = json.loads((WORK / 'fetched.json').read_text())['results']
    runs = [json.loads(x) for x in (WORK / 'runs.jsonl').read_text().splitlines() if x.strip()]
    strata = base['strata']
    C = Counter
    rep = {'Q1 pool (probe labelling queue)': base['q1'], 'strata: pool size': strata,
           'strata: drawn': {k: v[0] for k, v in STRATA.items()}, 'seed': SEED,
           '(a) coverage: DOIs found in OpenAlex (of 200)': sum(r['in_openalex'] == 'True' for r in rows)}
    works = sorted(int(r['oa_author_works']) for r in rows if r['oa_author_works'])
    rep['(b) evidence OpenAlex gives for the printed author (of 200)'] = dict(
        authorship_under_the_printed_name=sum('author' in x for x in res.values()),
        authorship_with_openalex_author_id=sum(bool(x.get('author')) for x in res.values()),
        orcid_deposited_on_the_book=sum(bool(x.get('raw_orcid')) for x in res.values()),
        orcid_on_author_profile_or_authorship=sum(bool(x.get('orcid') or (x.get('profile') or {}).get('orcid')) for x in res.values()),
        institution_on_the_book_authorship=sum(bool(x.get('insts')) for x in res.values()),
        author_profile_with_dated_affiliations=sum(bool((x.get('profile') or {}).get('affs')) for x in res.values()),
        author_profile_works_count_median=works[len(works) // 2])
    rep['graph side (sampled keys)'] = dict(
        keys=len({r['key'] for r in rows}), with_orcid_anchor=len({r['key'] for r in rows if r['key_has_orcid'] == 'True'}),
        with_credited_works_carrying_doi_or_openalex_id=len({r['key'] for r in rows if r['key_credited_works'] != '0'}),
        with_institution_facts=len({r['key'] for r in rows if r['key_institutions'] != '0'}),
        books_whose_key_works_were_found_in_openalex=sum(r['key_works_in_openalex'] not in ('', '0') for r in rows))
    for col, name in (('cls', 'main rule'), ('cls_dated_c2', 'dated-C2 variant')):
        rep[f'(c) classes, {name}'] = dict(C(r[col] for r in rows))
        rep[f'(c) classes by stratum, {name}'] = {s: dict(C(r[col] for r in rows if r['stratum'] == s)) for s in STRATA}
    rep['(c) main-rule basis (first fact)'] = dict(C(r['basis'].split(':')[0].split(' |')[0].split(' (')[0] for r in rows))
    hc = [r for r in rows if r['check_person']]
    rep['hand check (40): main-rule class / person'] = {f'{a}/{b}': n for (a, b), n in sorted(C((r['cls'], r['check_person']) for r in hc).items())}
    rep['hand check (40): dated-C2 class / person'] = {f'{a}/{b}': n for (a, b), n in sorted(C((r['cls_dated_c2'], r['check_person']) for r in hc).items())}
    rep['hand check: web page / graph facts'] = dict(C(r['check_note'].split(' (')[0].split(':')[0] for r in hc))
    rep['requests: runs'] = runs
    db = duckdb.connect()
    db.execute("SET memory_limit='1GB'; SET threads=2")
    q1 = "nclass='full' and cls='a' and not lastweek and not strong_support and not (rare_name and not phd_only and career<>'out')"
    st = "case when phd_only then 'old-phd-only' when any_support then 'career-publisher-only' else 'unique-no-fact' end"
    yr = db.execute(f"select {st}, year, count(*) from read_csv('{src}') where {q1} group by all").fetchall()
    nkeys = db.execute(f"select count(distinct key), count(distinct key) filter (where not phd_only) from read_csv('{src}') where {q1}").fetchone()
    est = {}
    for col in ('cls', 'cls_dated_c2'):
        rate = {s: sum(r[col] == 'confirmed' for r in rows if r['stratum'] == s) / STRATA[s][0] for s in STRATA}
        ref = {s: sum(r[col] == 'refuted' for r in rows if r['stratum'] == s) / STRATA[s][0] for s in STRATA}
        by, byx = C(), C()
        for s, y, n in yr:
            by[y] += n * rate[s]
            if s != 'old-phd-only':
                byx[y] += n * rate[s]
        est[col] = dict(confirm_rate_by_stratum=rate, refute_rate_by_stratum=ref,
                        confirmed_all_q1=round(sum(by.values())), confirmed_without_old_phd_keys=round(sum(byx.values())),
                        refuted_all_q1=round(sum(n * ref[s] for s, y, n in yr)),
                        confirmed_by_year_all_q1={int(y): round(v) for y, v in sorted(by.items())},
                        confirmed_by_year_without_old_phd_keys={int(y): round(v) for y, v in sorted(byx.items())})
    per_book = {k: v / len(rows) for k, v in runs[0]['by_kind'].items()}
    lists_per_key = runs[0]['by_kind']['key-works'] / len({r['key'] for r in rows})
    full = {}
    for name, books, keys in (('all Q1', base['q1'], nkeys[0]),
                              ('Q1 without old-PhD-only keys', base['q1'] - strata['old-phd-only'], nkeys[1])):
        singles = round(books * (per_book['work-doi'] + per_book['author']))
        lists = round(keys * lists_per_key)
        full[name] = dict(books=books, distinct_keys=keys, singleton_requests=singles, list_requests=lists,
                          credits=lists, cost_usd=round(lists * 0.0001, 2),
                          hours_at_4_per_second=round((singles + lists) / 4 / 3600, 1))
    rep['full-run estimate: requests and cost'] = full
    rep['full-run estimate: note'] = ('singletons (work by DOI, author profile) cost 0; the key-works check is one list '
                                      'request per key with credited works (1 credit = $0.0001); daily allowance 10,000 '
                                      'credits = $1; per-book and per-key request rates from the pilot')
    rep['full-run estimate: yield'] = est
    (HERE / 'report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    {'sample': lambda: cmd_sample(sys.argv[2]), 'facts': cmd_facts, 'fetch': cmd_fetch, 'classify': cmd_classify,
     'handdraw': cmd_handdraw, 'report': lambda: cmd_report(sys.argv[2])}[sys.argv[1]]()
