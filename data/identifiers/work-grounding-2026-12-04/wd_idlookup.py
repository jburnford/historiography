"""Step 1c: exact-identifier lookup on Wikidata for the LCCNs our work keys hold (P1144 = LCCN bibliographic).
This is an exact identifier match, not a name or title search; it is used only to see who Wikidata says wrote an
edition we hold (namesake / mis-credit check). Cached in cache/wd/. Usage: python3 wd_idlookup.py <max_rank>"""
import sys, duckdb
from wd_fetch import run, short, PFX
maxr = int(sys.argv[1])
G = '/home/jic823/historiography/build/graph'
db = duckdb.connect('cache/base.duckdb'); db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute("create table if not exists wd_idl(item varchar, idtype varchar, idval varchar, authors varchar, p629 varchar)")
db.execute("create table if not exists wd_idl_done(idval varchar)")
lccns = [r[0] for r in db.execute(f"""
  with k as (select distinct wkey from pw where person in (select person from top where rnk<=?)),
  a as (select unnest(anchors) an from '{G}/work.parquet' where key in (select wkey from k))
  select distinct lower(substr(an, 6)) from a where an like 'lccn:%'
  except select idval from wd_idl_done order by 1""", [maxr]).fetchall()]
print(len(lccns), 'LCCNs to look up', file=sys.stderr)
for i in range(0, len(lccns), 200):
    b = lccns[i:i + 200]
    v = ' '.join('"%s"' % x.replace('"', '') for x in b)
    q = f"""{PFX} SELECT ?item ?v (GROUP_CONCAT(DISTINCT STR(?a); separator=" ") AS ?authors) (GROUP_CONCAT(DISTINCT STR(?wa); separator=" ") AS ?wauthors) (SAMPLE(?w) AS ?work) WHERE {{
      VALUES ?v {{ {v} }} ?item wdt:P1144 ?v .
      OPTIONAL {{ ?item wdt:P50 ?a }} OPTIONAL {{ ?item wdt:P629 ?w . OPTIONAL {{ ?w wdt:P50 ?wa }} }} }} GROUP BY ?item ?v"""
    data, _ = run(q)
    rows = [(short(x['item']), 'lccn', x['v']['value'].lower(),
             ' '.join(s.rsplit('/', 1)[-1] for s in (x.get('authors', {}).get('value', '') + ' ' + x.get('wauthors', {}).get('value', '')).split()),
             short(x['work']) if 'work' in x else None) for x in data['results']['bindings']]
    if rows: db.executemany("insert into wd_idl values (?,?,?,?,?)", rows)
    db.executemany("insert into wd_idl_done values (?)", [(x,) for x in b])
    if i % 4000 == 0: print(i, len(rows), file=sys.stderr, flush=True)
print(db.execute("select count(*), count(distinct item), sum((authors='')::int) from wd_idl").fetchall())
