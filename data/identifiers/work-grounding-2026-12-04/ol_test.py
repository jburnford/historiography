"""Step 6b: hand test of a second public work route (Open Library works) on 30 clusters, by exact identifier only
(LCCN or ISBN of a member key -> Open Library edition -> its work -> that work's editions and languages).
No title search. Cached in cache/ol/. Usage: python3 ol_test.py <N>"""
import csv, sys, json, os, time, random, hashlib, urllib.request, duckdb
N = int(sys.argv[1]); SUF = '' if N == 300 else f'-{N}'
G = '/home/jic823/historiography/build/graph'; UA = 'work-grounding-research-client/0.1'
os.makedirs('cache/ol', exist_ok=True)
def get(url):
    f = 'cache/ol/' + hashlib.sha1(url.encode()).hexdigest()[:20] + '.json'
    if os.path.exists(f): return json.load(open(f))
    time.sleep(1.0)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as r: d = json.load(r)
    except Exception as e: d = {'_error': str(e)}
    json.dump(d, open(f, 'w')); return d
cl = list(csv.DictReader(open(f'work-clusters{SUF}.csv')))
mem = {}
for m in csv.DictReader(open(f'cluster-members{SUF}.csv')): mem.setdefault(m['cluster_id'], []).append(m)
books = [c for c in cl if any(m['kind'] == 'book' for m in mem[c['cluster_id']])]
rng = random.Random(30)
pick = [c for c in books if c['wikidata_work']][:10] + [c for c in books if not c['wikidata_work']][:10] + rng.sample(books[1000:], 10)
db = duckdb.connect('cache/base.duckdb', read_only=True)
rows = []
for c in pick:
    ks = [m['key'] for m in mem[c['cluster_id']]]
    an = db.execute(f"select key, anchors, isbn from '{G}/work.parquet' where list_contains(?, key)", [ks]).fetchall()
    ids = [('LCCN', a[5:]) for _, A, _ in an for a in (A or []) if a.startswith('lccn:')] + \
          [('ISBN', a[5:]) for _, A, _ in an for a in (A or []) if a.startswith('isbn:')] + [('ISBN', i) for _, _, i in an if i]
    ol_works, langs, n_ed, tried = set(), set(), 0, 0
    for typ, v in ids[:4]:
        tried += 1
        d = get(f'https://openlibrary.org/api/books?bibkeys={typ}:{v}&format=json&jscmd=details')
        for rec in d.values() if isinstance(d, dict) else []:
            if not isinstance(rec, dict): continue
            for w in rec.get('details', {}).get('works', []): ol_works.add(w['key'])
    for w in sorted(ol_works)[:3]:
        e = get(f'https://openlibrary.org{w}/editions.json?limit=200')
        n_ed += e.get('size', 0) if isinstance(e, dict) else 0
        for ed in e.get('entries', []) if isinstance(e, dict) else []:
            for l in ed.get('languages', []): langs.add(l['key'].rsplit('/', 1)[-1])
    rows.append(dict(cluster_id=c['cluster_id'], original_title=c['original_title'][:80], original_language=c['original_language'],
                     wikidata_work=c['wikidata_work'], member_keys=c['n_member_keys'], identifiers_tried=tried,
                     openlibrary_works=' '.join(sorted(ol_works)), openlibrary_editions=n_ed, openlibrary_languages=' '.join(sorted(langs))))
with open(f'openlibrary-hand-test{SUF}.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r['original_title'][:40], r['original_language'], r['wikidata_work'], r['identifiers_tried'], r['openlibrary_works'], r['openlibrary_editions'], r['openlibrary_languages'])
