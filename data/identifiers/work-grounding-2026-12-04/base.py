"""Step 0: thesis table, the 300 person keys with the widest thesis reach, and their thesis-cited work keys.
Writes cache/base.duckdb (disposable). Reads build/graph parquet and dissertations.csv (metadata only)."""
import csv, sys, duckdb
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; SUF = '' if N == 300 else f'-{N}'
G = '/home/jic823/historiography/build/graph'
DISS = '/home/jic823/historiography/data/field-research/dissertation-citations-2026-10-11/dissertations.csv'
QC = {'laval', 'montreal', 'uqam', 'sherbrooke', 'uqtr', 'uqac', 'uqar'}
db = duckdb.connect('cache/base.duckdb'); db.execute("SET memory_limit='4GB'; SET threads=4")
rows = []
for r in csv.DictReader(open(DISS)):
    c = r['country']
    grp = 'EN' if c in ('GB', 'US') or (c == 'CA' and r['institution'] not in QC) else \
          'BR' if c == 'BR' else 'FR' if c == 'FR' else 'DE' if c == 'DE' else 'other'
    y = int(r['year']) if (r['year'] or '').isdigit() else None
    rows.append(('diss-thesis:' + r['id'], c, r['institution'], y, grp))
db.execute("create or replace table dl(anchor varchar, country varchar, institution varchar, dyear int, grp varchar)")
db.executemany("insert into dl values (?,?,?,?,?)", rows)
db.execute(f"""create or replace table tc as select distinct "from" thesis, "to" wkey, source from '{G}/cites.parquet' where source like '%thesis%'""")
db.execute(f"""create or replace table thesis as
  with tk as (select distinct thesis from tc),
  a as (select w.key thesis, unnest(w.anchors) anchor, w.year wyear from '{G}/work.parquet' w where w.key in (select thesis from tk))
  select a.thesis, any_value(dl.country) country, any_value(dl.grp) grp, coalesce(any_value(dl.dyear), any_value(a.wyear)) tyear
  from a left join dl using(anchor) group by a.thesis""")
db.execute(f"""create or replace table keyedcount as select thesis, count(distinct wkey) n from tc where wkey like 'w-%' group by 1""")
db.execute(f"""create or replace table reach as select au."from" person, count(distinct tc.thesis) theses
  from tc join '{G}/authored.parquet' au on au."to"=tc.wkey group by 1""")
db.execute(f"""create or replace table top as select row_number() over (order by r.theses desc, r.person) rnk, r.person, r.theses, p.label, p.wd, p.lcnaf, p.viaf
  from reach r join '{G}/person.parquet' p on p.key=r.person order by r.theses desc, r.person limit 3000""")
db.execute(f"""create or replace table pw as select distinct au."from" person, au."to" wkey, au.role, au.role_basis, au.source au_source, au.evidence
  from '{G}/authored.parquet' au where au."from" in (select person from top) and au."to" in (select distinct wkey from tc)""")
print(db.execute("select count(*), count(distinct country), sum((grp is null)::int) from thesis").fetchall())
print(db.execute("select grp, count(*) from thesis group by 1 order by 2 desc").fetchall())
print(db.execute("select rnk<=300, count(*), sum((wd is not null)::int), sum((lcnaf is not null)::int), min(theses), max(theses) from top group by 1").fetchall())
print(db.execute("select count(distinct wkey) from pw where person in (select person from top where rnk<=300)").fetchall())
print(db.execute("select count(distinct wkey) from pw").fetchall())
print(db.execute("select (select count(*) from tc where wkey in (select wkey from pw)), (select count(*) from tc)").fetchall())
print(db.execute("select role, count(*) from pw group by 1 order by 2 desc").fetchall())
print(db.execute("select label, theses from top limit 25").fetchall())
