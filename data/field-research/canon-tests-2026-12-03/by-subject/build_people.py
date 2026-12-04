"""Tasks 2-3 base table (2026-12-03). Read-only from build/graph and dissertations.csv; writes _work/people.parquet
and _work/own.parquet.

people.parquet: one row per distinct (thesis, cited keyed person) for English-language History PhDs (US, GB, and CA
outside Quebec), thesis year 2010-2025, citations whose cites.source contains 'thesis', persons via authored.parquet
(as in ../rebuild/build_hits.py). Columns: item (work key), diss (dissertations.csv id), country, inst, year, person.
own.parquet: (item, person) for the thesis's own author(s) and recorded supervisor(s), removed in task 3.
"""
import csv, os, duckdb
HERE = os.path.dirname(os.path.abspath(__file__))
G = '/home/jic823/historiography/build/graph'
DISS = '/home/jic823/historiography/data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
db = duckdb.connect(); db.execute("SET memory_limit='4GB'; SET threads=4")
rows = [('diss-thesis:' + r['id'], r['id'], r['country'], r['institution']) for r in csv.DictReader(open(DISS, encoding='utf-8'))
        if r['country'] in ('GB', 'US') or (r['country'] == 'CA' and r['institution'] not in QC)]
db.execute("create table dl(anchor varchar, diss varchar, country varchar, inst varchar)")
db.executemany("insert into dl values (?,?,?,?)", rows)
db.execute(f"""create table th as select w.key item, any_value(dl.diss) diss, any_value(dl.country) country,
  any_value(dl.inst) inst, w.year from '{G}/work.parquet' w join dl on list_contains(w.anchors, dl.anchor)
  where w.kind='thesis' and w.year between 2010 and 2025 group by w.key, w.year""")
os.makedirs(HERE + '/_work', exist_ok=True)
db.execute(f"""copy (select distinct t.item, t.diss, t.country, t.inst, t.year, au."from" person
  from th t join '{G}/cites.parquet' c on c."from"=t.item join '{G}/authored.parquet' au on au."to"=c."to"
  where c.source like '%thesis%') to '{HERE}/_work/people.parquet' (format parquet)""")
db.execute(f"""copy (select distinct t.item, a."from" person from th t join '{G}/authored.parquet' a on a."to"=t.item
  union select distinct t.item, s."from" from th t join '{G}/supervised.parquet' s on s."to"=t.item)
  to '{HERE}/_work/own.parquet' (format parquet)""")
print(db.execute(f"select country, count(distinct item), count(*) from '{HERE}/_work/people.parquet' group by 1").fetchall())
print(db.execute(f"select count(distinct item), count(*) from '{HERE}/_work/own.parquet'").fetchall())
