"""Journal-balanced citation shares per cited person and window (2026-12-03), from build/canon-ego-hits.parquet
(written by ego_fields.py). Citation depth per article changes by journal and year (JSTOR notes vs Crossref
deposits), so raw reach is not comparable across windows. Here:
  art  = mean over the constant panel of English-language journals (each journal weighted equally) of
         [citations to the person / all citations to keyed people in that journal and window], per 10,000
  th   = citations to the person / all citations to keyed people in English-language theses of the window, per 10,000
A 'citation' is a distinct (citing item, cited person) pair. Output: person-window-share.csv.gz.
"""
import duckdb, sys
from pathlib import Path
OUT = Path(__file__).resolve().parent
db = duckdb.connect(str(OUT / 'shares.duckdb')) if '--keep' in sys.argv else duckdb.connect()
G = '/home/jic823/historiography/build/graph'
db.execute(f"""create or replace table h as select x.*, w.journal, case when x.year<=2004 then 0 when x.year<=2009 then 1 when x.year<=2014 then 2 when x.year<=2019 then 3 else 4 end w
  from '/home/jic823/historiography/build/canon-ego-hits.parquet' x join '{G}/work.parquet' w on w.key=x.item""")
# Articles whose citations were parsed from the JSTOR full-text notes ('js') are comparable across windows; articles known
# only from publisher reference deposits (Crossref) carry ~8 keyed people against ~20 and far fewer old works, and they
# go from 25% of panel articles in 2000-04 to 71% in 2020-25. The article series therefore uses parsed articles only,
# in journals with 15+ parsed articles in every window. `panel` is redefined to mean exactly that set.
db.execute(f"""create or replace table src as select "from" k, bool_or(source like '%jstor%') js from '{G}/cites.parquet' group by 1""")
db.execute("create or replace table h0 as select h.* exclude(panel), coalesce(src.js,false) js from h left join src on src.k=h.item")
db.execute("""create or replace table pj as select journal from (select journal,w,count(distinct item) n from h0 where kind='article' and js group by all) group by 1 having count(*)=5 and min(n)>=15""")
db.execute("create or replace table h as select h0.*, (kind='article' and js and journal in (select journal from pj)) panel from h0")
db.execute("drop table h0")
db.execute("create or replace table jt as select journal,w,count(*) pairs,count(distinct item) items from h where kind='article' and panel group by all")
db.execute("create or replace table nj as select w,count(*) nj from jt group by 1")
db.execute("""create or replace table art as select person,w, sum(s)/any_value(nj)*1e4 art, sum(r)/any_value(nj)*100 art_reach, sum(n) art_n from
  (select person,journal,w,count(*) n, count(*)*1.0/any_value(jt.pairs) s, count(*)*1.0/any_value(jt.items) r from h join jt using(journal,w) where kind='article' and panel group by all) join nj using(w) group by all""")
db.execute("create or replace table tt as select w,count(*) pairs,count(distinct item) items from h where kind='thesis' group by 1")
db.execute("""create or replace table th as select person,w,n th_n, n*1e4/pairs th, n*100.0/items th_reach from
  (select person,w,count(*) n from h where kind='thesis' group by all) join tt using(w)""")
db.execute(f"""create or replace table s as select coalesce(a.person,t.person) person, coalesce(a.w,t.w) w, coalesce(art,0) art, coalesce(art_reach,0) art_reach, coalesce(art_n,0) art_n,
  coalesce(th,0) th, coalesce(th_reach,0) th_reach, coalesce(th_n,0) th_n from art a full join th t on a.person=t.person and a.w=t.w""")
db.execute(f"""copy (select s.w "window", s.person, p.label, round(art,3) art_share, round(art_reach,3) art_reach_pct, art_n, round(th,3) thesis_share, round(th_reach,3) thesis_reach_pct, th_n
  from s join '{G}/person.parquet' p on p.key=s.person where art_n+th_n>=3 order by 1,4 desc) to '{OUT}/person-window-share.csv.gz' (header)""")
print(db.execute("select w,count(distinct journal),sum(items),sum(pairs) from jt group by 1 order by 1").fetchall())
print(db.execute("select w,count(distinct item),count(*) from h where kind='thesis' group by 1 order by 1").fetchall())
