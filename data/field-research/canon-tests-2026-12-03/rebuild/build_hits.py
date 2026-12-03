"""Base table for the rebuild (2026-12-03). Read-only from build/graph; writes rebuild/hits.parquet.

One row per distinct (citing item, cited keyed person).
  theses  : English-language History PhDs (US, GB, CA outside Quebec) via dissertations.csv anchors,
            2000-2025, citations whose cites.source contains 'thesis'.
  articles: English-language journals (jlang), 1960-2022, citations whose cites.source contains 'jstor'
            (parsed JSTOR notes). Rows whose source is only 'crossref' (publisher deposits) never enter.
Columns: item, kind, year, grp (country for theses, journal for articles), mrate (thesis match rate =
cited_works_in_graph / bibliography_entries; null for articles), person. Counts and edges only.
    flock build/.heavy.lock python3 build_hits.py
"""
import csv, sys, duckdb
from pathlib import Path
sys.path.insert(0, '/home/jic823/historiography/data/field-research/jstor-fulltext-2026-11-06')
from canon_compare import jlang, DISS
G = '/home/jic823/historiography/build/graph'; OUT = Path(__file__).resolve().parent
db = duckdb.connect(); db.execute("SET memory_limit='5GB'; SET threads=4")
db.create_function('jlang', jlang, ['VARCHAR'], 'VARCHAR')
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
rows = []
for r in csv.DictReader(open(DISS)):
    if r['country'] in ('GB', 'US') or (r['country'] == 'CA' and r['institution'] not in QC):
        try: m = int(r['cited_works_in_graph']) / int(r['bibliography_entries'])
        except (ValueError, ZeroDivisionError): m = None
        rows.append(('diss-thesis:' + r['id'], r['country'], m))
db.execute("create table dl(anchor varchar, country varchar, mrate double)"); db.executemany("insert into dl values (?,?,?)", rows)
db.execute(f"""create table th as select w.key, w.year, any_value(dl.country) grp, any_value(dl.mrate) mrate
  from '{G}/work.parquet' w join dl on list_contains(w.anchors, dl.anchor)
  where w.kind='thesis' and w.year between 2000 and 2025 group by 1,2""")
db.execute(f"""create table ar as select key, year, journal grp, null::double mrate from '{G}/work.parquet'
  where kind='article' and year between 1960 and 2022 and journal is not null and jlang(journal)='en'""")
db.execute(f"""copy (
  select distinct t.key item, 'thesis' kind, t.year, t.grp, t.mrate, au."from" person
    from th t join '{G}/cites.parquet' c on c."from"=t.key join '{G}/authored.parquet' au on au."to"=c."to" where c.source like '%thesis%'
  union
  select distinct a.key, 'article', a.year, a.grp, a.mrate, au."from"
    from ar a join '{G}/cites.parquet' c on c."from"=a.key join '{G}/authored.parquet' au on au."to"=c."to" where c.source like '%jstor%'
) to '{OUT}/hits.parquet' (format parquet)""")
print(db.execute(f"select kind, count(distinct item), count(*) from '{OUT}/hits.parquet' group by 1").fetchall())
# Variant for the bundling test: one person per cited work (the lowest person key among its authors), so that
# co-authors of a single cited work cannot appear as a 'bundle'. hits-onework.parquet, same columns.
db.execute(f"""copy (
  select distinct item, kind, year, grp, mrate, person from (
    select t.key item, 'thesis' kind, t.year, t.grp, t.mrate, min(au."from") person
      from th t join '{G}/cites.parquet' c on c."from"=t.key join '{G}/authored.parquet' au on au."to"=c."to" where c.source like '%thesis%' group by t.key, t.year, t.grp, t.mrate, c."to"
    union all
    select a.key, 'article', a.year, a.grp, a.mrate, min(au."from")
      from ar a join '{G}/cites.parquet' c on c."from"=a.key join '{G}/authored.parquet' au on au."to"=c."to" where c.source like '%jstor%' group by a.key, a.year, a.grp, a.mrate, c."to")
) to '{OUT}/hits-onework.parquet' (format parquet)""")
print(db.execute(f"select kind, count(distinct item), count(*) from '{OUT}/hits-onework.parquet' group by 1").fetchall())
