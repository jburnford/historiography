"""Small independent checks (claims ledger 2026-12-04): Thompson books by country (sheet 03); key defects for named people
(Bourdieu split, Beckert/Hinton/Richard White works); ego-null size gradient (sheet 09, read from the output file)."""
import duckdb, numpy as np
db = duckdb.connect('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/replication/rep.duckdb', read_only=True)
db.execute("SET memory_limit='4GB'; SET threads=4")
G = '/home/jic823/historiography/build/graph'
def books(pat):
    return f"""select w.key from '{G}/work.parquet' w join '{G}/authored.parquet' a on a."to"=w.key and a."from"='p-380'
      where ({' or '.join(f"lower(w.label) like '%{p}%' or list_has_any(list_transform(coalesce(w.variant_titles, []), x->lower(x) like '%{p}%'), [true])" for p in pat)})"""
for nm, pat in (('Customs', ['customs in common', 'costumes em comum']), ('Making', ['making of the english working class', 'formação da classe operária', 'formacao da classe operaria'])):
    print(nm, db.execute(f"""select case when th.country='CA' and th.en then 'CA_EN' else th.country end g, count(distinct t.item)
      from thp t join th on th.key=t.item join '{G}/cites.parquet' c on c."from"=t.item and c.source like '%thesis%'
      where c."to" in ({books(pat)}) and th.year between 2010 and 2025 and t.person='p-380' and th.country in ('BR','US','GB','CA','FR')
      group by 1 order by 1""").fetchall())
print('Bourdieu keys in English theses 2010-25:', db.execute("""select person, count(distinct item) from thp join th on th.key=thp.item
   where th.en and th.year between 2010 and 2025 and person in ('p-1129','p-261141') group by 1""").fetchall(),
   'union', db.execute("""select count(distinct item) from thp join th on th.key=thp.item where th.en and th.year between 2010 and 2025 and person in ('p-1129','p-261141')""").fetchone())
for key in ('p-1330', 'p-2514', 'p-1078'):
    print(key, db.execute(f"""select w.label, w.year, count(distinct c."from") n from '{G}/authored.parquet' a join '{G}/work.parquet' w on w.key=a."to"
       join '{G}/cites.parquet' c on c."to"=w.key and c.source like '%thesis%' where a."from"='{key}' and a.role='author' group by all order by n desc limit 6""").fetchall())
print('Richard White keys:', db.execute(f"""select p.key, p.label, count(distinct t.item) from '{G}/person.parquet' p join thp t on t.person=p.key
   where p.label ilike '%richard white%' or p.label ilike 'white, richard%' group by all order by 3 desc limit 5""").fetchall())
rw = db.execute(f"""select key from '{G}/person.parquet' where label='Richard White' limit 1""").fetchone()
if rw: print('Richard White top works:', db.execute(f"""select w.label, w.year, count(distinct c."from") n from '{G}/authored.parquet' a join '{G}/work.parquet' w on w.key=a."to"
       join '{G}/cites.parquet' c on c."to"=w.key and c.source like '%thesis%' where a."from"='{rw[0]}' group by all order by n desc limit 8""").fetchall())
e = db.execute("select * from read_csv_auto('/home/jic823/historiography/data/field-research/canon-tests-2026-12-03/rebuild/ego-null.csv') limit 1").description
print('ego-null columns', [d[0] for d in e])
