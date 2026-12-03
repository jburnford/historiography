"""International comparison, base tables (2026-12-03). Read-only from build/graph and dissertations.csv.

Theses: dissertations.csv rows with in_analysis True, year (dissertations.csv) 2010-2025, country in
US, GB, CA, BR, FR, DE, MX, SE, and a graph thesis work carrying anchor diss-thesis:<id> (one id per key,
first in file order). CA is split: QC = laval, montreal, uqam, sherbrooke, uqtr, uqac, uqar; CA_EN = the rest.
Only cites edges whose source contains 'thesis'. Keyed = the cited graph work has an AUTHORED person.

Writes (counts, keys and catalogue labels only):
  theses.parquet  key, id, grp, year, bib, corpus_n, n_graph_works, n_keyed_works, n_edition_cites, n_people
  hits.parquet    item, person              (distinct keyed people a thesis cites)
  workhits.parquet item, wk (cited work), cited_as, edition, person   (keyed citation edges, one row per author)
  plabel.parquet  key, label for every person in hits
    flock build/.heavy.lock bash -c '... python3 build_base.py'
"""
import csv
import duckdb
from pathlib import Path

ROOT = Path('/home/jic823/historiography')
G = ROOT / 'build/graph'
DISS = ROOT / 'data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
OUT = Path(__file__).resolve().parent
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
KEEP = {'US', 'GB', 'CA', 'BR', 'FR', 'DE', 'MX', 'SE'}

db = duckdb.connect()
db.execute("SET memory_limit='4GB'; SET threads=4")
rows = []
for i, r in enumerate(csv.DictReader(open(DISS, newline='', encoding='utf-8'))):
    if r['in_analysis'] != 'True' or r['country'] not in KEEP:
        continue
    try:
        y = int(r['year'])
    except ValueError:
        continue
    if not 2010 <= y <= 2025:
        continue
    g = r['country']
    if g == 'CA':
        g = 'QC' if r['institution'] in QC else 'CA_EN'
    def num(x):
        try:
            return int(x)
        except ValueError:
            return None
    rows.append((r['id'], g, y, num(r['bibliography_entries']), num(r['cited_works_in_graph']), i))
db.execute("create table d0(id varchar, grp varchar, year int, bib int, corpus_n int, ord int)")
db.executemany("insert into d0 values (?,?,?,?,?,?)", rows)
print('csv rows kept:', db.execute("select grp, count(*) from d0 group by 1 order by 1").fetchall())
db.execute(f"""create table tk as select key, substr(a, 13) id from
    (select key, unnest(anchors) a from '{G}/work.parquet' where kind='thesis') where a like 'diss-thesis:%'""")
db.execute("""create table th as select key, id, grp, year, bib, corpus_n from (
    select d0.*, tk.key, row_number() over (partition by tk.key order by d0.ord) rn from d0 join tk using (id)) where rn=1""")
db.execute(f"""create table ce as select c."from" item, c."to" wk, c.cited_as, c.edition
    from '{G}/cites.parquet' c where c.source like '%thesis%' and c."from" in (select key from th)""")
db.execute(f"""create table wh as select distinct ce.item, ce.wk, ce.cited_as, ce.edition, a."from" person
    from ce join '{G}/authored.parquet' a on a."to"=ce.wk""")
db.execute(f"copy wh to '{OUT}/workhits.parquet' (format parquet)")
db.execute(f"copy (select distinct item, person from wh) to '{OUT}/hits.parquet' (format parquet)")
db.execute("""create table a1 as select item, count(distinct wk) n_graph_works, sum(edition::int) n_edition_cites
   from ce group by 1""")
db.execute("create table a2 as select item, count(distinct wk) n_keyed_works, count(distinct person) n_people from wh group by 1")
db.execute(f"""copy (select th.*, coalesce(a1.n_graph_works,0) n_graph_works, coalesce(a2.n_keyed_works,0) n_keyed_works,
     coalesce(a1.n_edition_cites,0) n_edition_cites, coalesce(a2.n_people,0) n_people
   from th left join a1 on a1.item=th.key left join a2 on a2.item=th.key) to '{OUT}/theses.parquet' (format parquet)""")
db.execute(f"""copy (select p.key, p.label from '{G}/person.parquet' p
   where p.key in (select distinct person from wh)) to '{OUT}/plabel.parquet' (format parquet)""")
print(db.execute(f"""select grp, count(*), sum((n_people>=1)::int), sum((n_people>=10)::int), sum((n_people>=25)::int)
   from '{OUT}/theses.parquet' group by 1 order by 1""").fetchall())
print(db.execute(f"select count(*) from '{OUT}/workhits.parquet'").fetchone(),
      db.execute(f"select count(*) from '{OUT}/hits.parquet'").fetchone())
