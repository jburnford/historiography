"""Independent replication base (claims ledger, 2026-12-04). Builds rep.duckdb (git-ignored) from build/graph.
Tables:
  th   : thesis work key, diss id, country, institution, eligibility, in_analysis, year (graph), csv_year, en flag
  thp  : distinct (thesis, person) from cites rows whose source contains 'thesis', author role only
  thpa : same, any role (author + volume-editor)
  ar   : JSTOR-parsed articles: key, journal, year
  arp  : distinct (article, person) from cites rows whose source contains 'jstor', author role only
"""
import duckdb
G = '/home/jic823/historiography/build/graph'
D = '/home/jic823/historiography/data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb')
db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute(f"""create or replace table th as
 select w.key, d.id, d.country, d.institution, d.eligibility, d.in_analysis, w.year, d.year csv_year,
   (d.country in ('US','GB') or (d.country='CA' and d.institution not in ('laval','montreal','uqam','sherbrooke','uqtr','uqac','uqar'))) en,
   (d.country='CA' and d.institution in ('laval','montreal','uqam','sherbrooke','uqtr','uqac','uqar')) qc
 from read_csv('{D}', all_varchar=true) d join (select key, year, unnest(anchors) a from '{G}/work.parquet' where kind='thesis') w
   on w.a = 'diss-thesis:'||d.id""")
db.execute(f"""create or replace table thp as select distinct c."from" item, au."from" person
 from '{G}/cites.parquet' c join '{G}/authored.parquet' au on au."to"=c."to" and au.role='author'
 where c.source like '%thesis%' and c."from" in (select key from th)""")
db.execute(f"""create or replace table thpa as select distinct c."from" item, au."from" person
 from '{G}/cites.parquet' c join '{G}/authored.parquet' au on au."to"=c."to"
 where c.source like '%thesis%' and c."from" in (select key from th)""")
db.execute(f"""create or replace table ar as select w.key, w.journal, w.year from '{G}/work.parquet' w
 where w.kind='article' and w.key in (select "from" from '{G}/cites.parquet' where source like '%jstor%')""")
db.execute(f"""create or replace table arp as select distinct c."from" item, au."from" person
 from '{G}/cites.parquet' c join '{G}/authored.parquet' au on au."to"=c."to" and au.role='author'
 where c.source like '%jstor%' and c."from" in (select key from ar)""")
for t in ['th', 'thp', 'thpa', 'ar', 'arp']:
    print(t, db.execute(f'select count(*) from {t}').fetchone())
print(db.execute("select count(*), count(distinct key), count(distinct id) from th").fetchall())
print(db.execute("select journal, count(*) n, min(year), max(year) from ar group by 1 order by 2 desc").fetchall())
