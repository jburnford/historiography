"""Step 1a: Wikidata items by person QID (author P50, editor P98, about P921) plus their editions/translations
(P629 / P747), then selected properties and labels in all languages for those items. SPARQL by QID only (QLever),
one request at a time (<= ~3/s), every response cached in cache/wd/.
Usage: python3 wd_fetch.py <max_rank> [persons_per_request]"""
import sys, json, time, hashlib, urllib.request, urllib.parse, os, duckdb
EP = 'https://qlever.dev/api/wikidata'; UA = 'work-grounding-research-client/0.1'
os.makedirs('cache/wd', exist_ok=True)
PROPS = 'wdt:P31 wdt:P629 wdt:P747 wdt:P577 wdt:P407 wdt:P1476 wdt:P1144 wdt:P212 wdt:P957 wdt:P243 wdt:P356 wdt:P648 wdt:P214 wdt:P50 wdt:P98 rdfs:label'
PFX = """PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>"""
def q_items(qids):
    v = ' '.join('wd:' + q for q in qids)
    return f"""{PFX} SELECT DISTINCT ?person ?item ?role WHERE {{
  VALUES ?person {{ {v} }}
  {{ ?item wdt:P50 ?person BIND("author" AS ?role) }} UNION {{ ?item wdt:P98 ?person BIND("editor" AS ?role) }}
  UNION {{ ?item wdt:P921 ?person BIND("about" AS ?role) }}
  UNION {{ ?w wdt:P50 ?person . ?item wdt:P629 ?w BIND("edition" AS ?role) }}
  UNION {{ ?w wdt:P50 ?person . ?w wdt:P747 ?item BIND("edition" AS ?role) }} }}"""
def q_props(items):
    v = ' '.join('wd:' + q for q in items)
    return f"""{PFX} SELECT ?item ?p ?o WHERE {{ VALUES ?item {{ {v} }} VALUES ?p {{ {PROPS} }} ?item ?p ?o }}"""
last = [0.0]
def run(query):
    h = hashlib.sha1(query.encode()).hexdigest()[:20]; f = f'cache/wd/{h}.json'
    if os.path.exists(f): return json.load(open(f)), True
    for attempt in range(7):
        wait = 0.35 - (time.time() - last[0])
        if wait > 0: time.sleep(wait)
        try:
            req = urllib.request.Request(EP, data=urllib.parse.urlencode({'query': query}).encode(),
                                         headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
            with urllib.request.urlopen(req, timeout=300) as r: data = json.load(r)
            last[0] = time.time(); json.dump(data, open(f, 'w')); return data, False
        except Exception as e:
            print('retry', attempt, e, file=sys.stderr); time.sleep(10 * (attempt + 1)); last[0] = time.time()
    raise RuntimeError('failed')
def short(v): return v['value'].rsplit('/', 1)[-1] if v['type'] == 'uri' and 'wikidata.org/entity/' in v['value'] else v['value']
if __name__ == '__main__':
    maxr = int(sys.argv[1]); bs = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    db = duckdb.connect('cache/base.duckdb'); db.execute("SET memory_limit='4GB'; SET threads=4")
    qids = [r[0] for r in db.execute("select distinct wd from top where rnk<=? and wd is not null order by 1", [maxr]).fetchall()]
    db.execute("create table if not exists wd_items(person varchar, item varchar, role varchar)")
    db.execute("create table if not exists wd_props(item varchar, p varchar, o varchar, lang varchar)")
    db.execute("create table if not exists wd_qdone(qid varchar)")
    db.execute("create table if not exists wd_pdone(item varchar)")
    done = {r[0] for r in db.execute("select qid from wd_qdone").fetchall()}
    todo = [q for q in qids if q not in done]; print(len(qids), 'qids;', len(todo), 'to do', file=sys.stderr)
    for i in range(0, len(todo), bs):
        b = todo[i:i + bs]
        try:
            data, cached = run(q_items(b))
        except RuntimeError:  # split a failing batch into single persons
            data = {'results': {'bindings': []}}
            for q in b:
                d, _ = run(q_items([q])); data['results']['bindings'] += d['results']['bindings']
        rows = [(short(x['person']), short(x['item']), x['role']['value']) for x in data['results']['bindings']]
        if rows: db.executemany("insert into wd_items values (?,?,?)", rows)
        db.executemany("insert into wd_qdone values (?)", [(q,) for q in b])
        if i % 100 == 0: print('items', i, len(rows), file=sys.stderr, flush=True)
    items = [r[0] for r in db.execute("select distinct item from wd_items where item not in (select item from wd_pdone) and regexp_matches(item, '^Q[0-9]+$') order by 1").fetchall()]
    print(len(items), 'items need properties', file=sys.stderr)
    for i in range(0, len(items), 250):
        b = items[i:i + 250]
        data, cached = run(q_props(b))
        rows = [(short(x['item']), x['p']['value'].rsplit('/', 1)[-1].replace('rdf-schema#', ''), short(x['o']), x['o'].get('xml:lang'))
                for x in data['results']['bindings']]
        if rows: db.executemany("insert into wd_props values (?,?,?,?)", rows)
        db.executemany("insert into wd_pdone values (?)", [(q,) for q in b])
        if i % 5000 == 0: print('props', i, len(rows), file=sys.stderr, flush=True)
    print(db.execute("select role, count(*), count(distinct item), count(distinct person) from wd_items group by 1").fetchall())
    print(db.execute("select count(*), count(distinct item) from wd_props").fetchall())
