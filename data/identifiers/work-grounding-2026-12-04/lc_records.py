"""Step 1d: LC 2016 bibliographic records (already on E:, no new harvest) for the LCCNs our work keys hold:
title, year, language and 100 main heading. Table lc_rec in cache/base.duckdb. Usage: python3 lc_records.py <max_rank>"""
import sys, duckdb
maxr = int(sys.argv[1])
G = '/home/jic823/historiography/build/graph'; IX = '/mnt/e/lc-bib-2016/index'
db = duckdb.connect('cache/base.duckdb'); db.execute("SET memory_limit='4GB'; SET threads=4")
db.execute(f"""create or replace temp table want as
  with k as (select distinct wkey from pw where person in (select person from top where rnk<=?)),
  a as (select unnest(anchors) an from '{G}/work.parquet' where key in (select wkey from k))
  select distinct lower(substr(an, 6)) lccn from a where an like 'lccn:%'""", [maxr])
db.execute(f"""create or replace table lc_rec as
  select lower(replace(trim(coalesce(nullif(r.lccn,''), r.control)),' ','')) lccn, any_value(r.title) title, any_value(try_cast(r.date1 as int)) AS "year",
         any_value(r.lang) lang, string_agg(distinct h.heading, ' ; ') heading, null::varchar uniform
  from read_parquet('{IX}/records-*.parquet') r
  left join read_parquet('{IX}/headings-*.parquet') h on h.control = r.control and h.tag in ('100','110','111')
  where lower(replace(trim(coalesce(nullif(r.lccn,''), r.control)),' ','')) in (select lccn from want)
  group by 1""")
print(db.execute("select (select count(*) from want), count(*), sum((heading is not null)::int) from lc_rec").fetchall())
