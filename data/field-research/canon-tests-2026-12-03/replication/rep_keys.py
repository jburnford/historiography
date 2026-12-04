"""Key-defect checks for named people (claims ledger 2026-12-04): theses citing a person only through a multi-author forum piece;
Walter Johnson's top works (namesake check); size gradient in rebuild/ego-null.csv (sheet 09)."""
import duckdb
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
G = '/home/jic823/historiography/build/graph'
for key in ['p-1330', 'p-1400', 'p-1244', 'p-994', 'p-1078']:
    r = db.execute(f"""with tw as (select c."from" item, w.key, lower(w.label) lab from '{G}/cites.parquet' c
        join '{G}/authored.parquet' a on a."to"=c."to" and a."from"='{key}' and a.role='author'
        join '{G}/work.parquet' w on w.key=c."to" join th on th.key=c."from"
        where c.source like '%thesis%' and th.en and th.year between 2015 and 2025)
      select (select count(distinct item) from tw),
             (select count(*) from (select item from tw group by 1 having bool_and(lab like '%conversation%' or lab like '%interchange%' or lab like '%forum%' or lab like '%roundtable%')))""").fetchone()
    print(key, 'English theses 2015-25 citing:', r[0], '| only via forum/conversation/interchange/roundtable pieces:', r[1])
print('Walter Johnson top works', db.execute(f"""select w.label, w.year, count(distinct c."from") n from '{G}/authored.parquet' a join '{G}/work.parquet' w on w.key=a."to"
   join '{G}/cites.parquet' c on c."to"=w.key and c.source like '%thesis%' where a."from"='p-1400' group by all order by n desc limit 10""").fetchall())
print('ego-null: corr(log citers, inside), corr(log citers, cohesion), n',
      db.execute("select corr(ln(citers), inside), corr(ln(citers), cohesion), count(*) from read_csv_auto('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/rebuild/ego-null.csv')").fetchall())
